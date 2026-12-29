"""CLI exporter: deterministic Atlas JSON, with the very pessimistic case beside each result."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from france_2040.config import BANDS, RATE_STAR
from france_2040.levers import LEVERS, TIER_LABELS
from france_2040.macro.ai_productivity import (
    AI_CAPTURE_LABELS,
    AI_CAPTURE_LIFT_MULTIPLIER,
    DEFAULT_AI_CAPTURE,
    ai_capture_scores,
    compute_capture_rate_phi,
)
from france_2040.macro.growth_effects import CORPORATE_EFFECT_LABELS, GAIN_SIZE
from france_2040.macro.reference_path import DEFAULT_REFERENCE_VARIANT, REFERENCE_VARIANTS
from france_2040.macro.risk_premium import (
    BASE_RATE_OPTIONS_PCT,
    DEFAULT_RISK_PREMIUM,
    EMPIRICAL_DEBT_RANGE_MAX,
    RESTRUCTURING_DEBT_PCT,
    RESTRUCTURING_RATE_PCT,
    RISK_PREMIUM_PRESETS,
)
from france_2040.macro.risk_premium import LABELS as RP_LABELS
from france_2040.panel.allocation import build_40k_allocation
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import (
    FLOOR_TIER3_HAIRCUT,
    export_parameter_catalogue,
)
from france_2040.presets import PRESETS
from france_2040.simulator import (
    SimulationRequest,
    reference_key,
    reference_request_for,
    run_simulation,
)
from france_2040.tax_benefit.policyengine_bridge import is_policyengine_available


def build_atlas_payload(*, include_policyengine_microsim: bool = True) -> dict[str, object]:
    panel = build_synthetic_panel()
    alloc = build_40k_allocation()

    # Each scenario is measured against a reference with the SAME reference path, band and
    # AI / floor assumptions (reference_request_for), cached here.
    ref_cache: dict[tuple[object, ...], object] = {}

    def ref_for(req: SimulationRequest):
        rreq = reference_request_for(req)
        key = reference_key(rreq)
        if key not in ref_cache:
            ref_cache[key] = run_simulation(rreq, panel=panel)
        return ref_cache[key]

    def floor_request(
        preset,
        variant: str,
        transition_fin: str,
        *,
        tier3_haircut: float = FLOOR_TIER3_HAIRCUT,
        age_indexation: float | None = None,
    ) -> SimulationRequest:
        return SimulationRequest(
            levers=preset.levers,
            financement=preset.financement,
            band="prudent",
            ai_enabled=False,
            sigma_zero_floor=True,
            tier3_haircut=tier3_haircut,
            reference_variant=variant,
            pension_transition_financement=transition_fin,
            age_indexation=age_indexation,
        )

    def rate_sensitivity(preset, options: dict[str, dict[str, object]]) -> dict[str, object]:
        """Every band (no AI, borrowing) under other assumptions about interest rates, each measured
        against no reform with the SAME assumption."""
        is_ref = preset.id == "statu_quo"

        def headline(band, settings) -> dict[str, object]:
            req = SimulationRequest(
                levers=preset.levers, financement=preset.financement, band=band, **settings
            )
            res = run_simulation(
                req, panel=panel, reference_result=None if is_ref else ref_for(req)
            )
            lived = [r for r in res.apu_rows if not _after_restructuring(res, r.year)]
            beyond = [r.year for r in lived if r.debt_beyond_empirical_range]
            return {
                **_headline(res),
                "max_new_debt_rate_pct": round(100.0 * max(r.i_new for r in lived), 2),
                "first_year_beyond_empirical_range": beyond[0] if beyond else None,
            }

        return {band: {k: headline(band, s) for k, s in options.items()} for band in BANDS}

    premium_options = {p: {"risk_premium": p} for p in RISK_PREMIUM_PRESETS}
    base_rate_options = {f"{r:g}": {"base_rate": r / 100.0} for r in BASE_RATE_OPTIONS_PCT}

    def ai_capture_sensitivity(preset) -> dict[str, object]:
        """Every band (AI switched on, borrowing) under each assumption on how far reforms raise France's
        share of AI gains, each measured against a reference with the SAME assumption."""
        is_ref = preset.id == "statu_quo"
        scores = ai_capture_scores(preset.levers)

        def headline(band, option) -> dict[str, object]:
            req = SimulationRequest(
                levers=preset.levers,
                financement=preset.financement,
                band=band,
                ai_enabled=True,
                ai_capture=option,
            )
            res = run_simulation(
                req, panel=panel, reference_result=None if is_ref else ref_for(req)
            )
            return {
                **_headline(res),
                "capture_rate": compute_capture_rate_phi(**scores, preset=option),
                "ai_gain_2040_pct": res.gdp_channels_2040_pct["ai_tfp_level"],
            }

        return {
            band: {option: headline(band, option) for option in AI_CAPTURE_LIFT_MULTIPLIER}
            for band in BANDS
        }

    def corporate_effect_sensitivity(preset) -> dict[str, object] | None:
        """Every band under each size of the corporate-tax effect on GDP (decision 2026-12-23);
        None when the package does not touch corporate tax. The no-reform path has no such effect,
        so the usual reference applies."""
        if not preset.levers.get("is_impots_prod", 0.0):
            return None

        def headline(band, size) -> dict[str, object]:
            req = SimulationRequest(
                levers=preset.levers,
                financement=preset.financement,
                band=band,
                corporate_effect=size,
            )
            res = run_simulation(req, panel=panel, reference_result=ref_for(req))
            return {
                **_headline(res),
                "gdp_effect_2040_pct": res.gdp_channels_2040_pct["corporate_capital_is"],
            }

        return {
            band: {size: headline(band, size) for size in CORPORATE_EFFECT_LABELS} for band in BANDS
        }

    # Reference paths shown in the warning: very pessimistic case, AI = 0, i.e. no assumption that
    # appears in no official source (this is also what is checked against the sources)
    floor_refs = {v: ref_for(floor_request(PRESETS[0], v, "deficit")) for v in REFERENCE_VARIANTS}

    use_pe = include_policyengine_microsim and is_policyengine_available()
    scenarios_out: dict[str, object] = {}

    def run_set(
        preset, transition_fin: str, with_microsim: bool, *, indexed: bool = True
    ) -> dict[str, object]:
        """All bands, the very pessimistic case and that case under each reference, for one choice of
        how the funded-pension transition is financed. ``indexed``: the legal age follows life
        expectancy, the standard rule of every reform (macro/age_indexation.py)."""
        age_indexation = None if indexed else 0.0
        is_ref = preset.id == "statu_quo"

        def run_bands(*, ai: bool, microsim: bool) -> dict[str, object]:
            out: dict[str, object] = {}
            for band in BANDS:
                req = SimulationRequest(
                    levers=preset.levers,
                    financement=preset.financement,
                    band=band,
                    ai_enabled=ai,
                    run_policyengine_microsim=(microsim and band == "central"),
                    pension_transition_financement=transition_fin,
                    age_indexation=age_indexation,
                )
                ref = None if is_ref else ref_for(req)
                res = run_simulation(req, panel=panel, reference_result=ref)
                out[band] = _serialize_result(res, ref)
            return out

        floor_by_reference = {}
        for v in REFERENCE_VARIANTS:
            freq = floor_request(preset, v, transition_fin, age_indexation=age_indexation)
            floor_by_reference[v] = _headline(
                run_simulation(
                    freq, panel=panel, reference_result=None if is_ref else ref_for(freq)
                )
            )
        usual = (preset, DEFAULT_REFERENCE_VARIANT, transition_fin)
        freq = floor_request(*usual, age_indexation=age_indexation)
        floor_ref = None if is_ref else ref_for(freq)
        floor_res = run_simulation(freq, panel=panel, reference_result=floor_ref)
        sreq = floor_request(*usual, tier3_haircut=0.0, age_indexation=age_indexation)
        stress_ref = None if is_ref else ref_for(sreq)
        stress_res = run_simulation(sreq, panel=panel, reference_result=stress_ref)
        return {
            "bands": run_bands(ai=False, microsim=with_microsim),
            # Same package, with the productivity gains expected from AI: an option of the site
            "bands_with_ai": run_bands(ai=True, microsim=False),
            "prudent_ai_zero_floor": _serialize_result(floor_res, floor_ref),
            "prudent_ai_zero_tier3_zero_stress": _serialize_result(stress_res, stress_ref),
            "prudent_floor_by_reference": floor_by_reference,
        }

    for preset in PRESETS:
        main = run_set(preset, "deficit", use_pe)
        entry: dict[str, object] = {
            "id": preset.id,
            "label": preset.label,
            "tagline": preset.tagline,
            "levers": preset.levers,
            "financement": preset.financement,
            **main,
            "risk_premium_sensitivity": rate_sensitivity(preset, premium_options),
            "base_rate_sensitivity": rate_sensitivity(preset, base_rate_options),
            "ai_capture_sensitivity": ai_capture_sensitivity(preset),
            "corporate_effect_sensitivity": corporate_effect_sensitivity(preset),
        }
        if preset.levers:
            # The switch of the site: the same package with a legal age that stops moving. No second
            # household table: it stands for 2040, when the link has added a few months
            entry["legal_age"] = _legal_ages(preset)
            entry["without_age_indexation"] = run_set(preset, "deficit", False, indexed=False)
        # A funded-pension transition can be financed by borrowing (default), a rise in the
        # standard VAT rate, the removal of the reduced VAT rates (capped: the rest is borrowed)
        # or a CSG rise. They differ in yield, leakage, CPI indexation clawback, long-run supply
        # cost and incidence by decile (macro/tax_financing.py).
        if preset.levers.get("pension_mode", 0.0) == 3.0:
            entry["transition_financing"] = {
                "default": "deficit",
                "options": {
                    "deficit": None,  # the top-level results
                    "tva": run_set(preset, "tva", with_microsim=False),
                    "tva_assiette": run_set(preset, "tva_assiette", with_microsim=False),
                    "csg": run_set(preset, "csg", with_microsim=False),
                },
            }
        scenarios_out[preset.id] = entry

    return {
        "schema_version": "3.0.0",
        "reference_default": DEFAULT_REFERENCE_VARIANT,
        "risk_premium_default": DEFAULT_RISK_PREMIUM,
        "risk_premium_presets": {k: RP_LABELS[k] for k in RISK_PREMIUM_PRESETS},
        "risk_premium_empirical_debt_max_pct": 100.0 * EMPIRICAL_DEBT_RANGE_MAX,
        "base_rate_pct": round(100.0 * RATE_STAR, 2),
        # Interest, balance and debt are null after the year of forced restructuring
        "restructuring_limits": {
            "debt_pct_gdp": RESTRUCTURING_DEBT_PCT,
            "new_debt_rate_pct": RESTRUCTURING_RATE_PCT,
        },
        "ai_capture_default": DEFAULT_AI_CAPTURE,
        "ai_capture_labels": AI_CAPTURE_LABELS,
        "corporate_effect_labels": CORPORATE_EFFECT_LABELS,
        # Row highlighted in the Atlas: the size used for a CUT, as in every published package
        "corporate_effect_default": GAIN_SIZE,
        "floor_tier3_haircut": FLOOR_TIER3_HAIRCUT,
        "reference_paths": {v: _headline(r) for v, r in floor_refs.items()},
        "reference_paths_assumptions": (
            "very pessimistic case: AI = 0, no growth gain from reforms, growth cost of tax rises "
            "at its high value, half of the assumed savings (stress view: none)"
        ),
        "panel_meta": {
            "n_sample": alloc["total_records"],
            "kish_deff": round(float(alloc["kish_deff"]), 3),
            "n_eff": round(float(alloc["n_eff"]), 0),
            "validation": panel.validation_report,
            "policyengine_fr_active": use_pe,
        },
        "tier_labels": {str(k): v for k, v in TIER_LABELS.items()},
        "parameters": export_parameter_catalogue(),
        "levers": [
            {
                **asdict(lv),
                "tier_badge": lv.tier_badge,
            }
            for lv in LEVERS
        ],
        "scenarios": scenarios_out,
    }


def _legal_ages(preset) -> dict[str, object]:
    """The package's legal age, and the one reached when it follows life expectancy."""
    req = SimulationRequest(levers=preset.levers, financement=preset.financement)
    return {
        "fixed": req.legal_age,
        "index_share": round(req.age_index_share, 4),
        "indexed": {
            str(y): round(req.legal_age + req.years_added_in(y), 2) for y in (2040, 2050, 2056)
        },
    }


def _after_restructuring(res, year: int) -> bool:
    return res.restructuring is not None and year > res.restructuring.year


def _restructuring_years(res) -> dict[str, int | None]:
    calm, panic = res.restructuring, res.restructuring_if_panic
    return {
        "restructuring_year": calm.year if calm else None,
        "restructuring_year_if_panic": panic.year if panic else None,
    }


def _headline(res) -> dict[str, object]:
    """Compact year path (balance, primary, interest, debt) for side-by-side display."""
    keep = (2026, 2027, 2028, 2029, 2030, 2035, 2040, 2045, 2050, 2056)

    def lived(r, value: float) -> float | None:
        return None if _after_restructuring(res, r.year) else value

    return {
        "is_solvent_2056": res.is_solvent_2056,
        **_restructuring_years(res),
        "years": [
            {
                "year": r.year,
                "balance_pct_gdp": lived(r, r.maastricht_balance_pct_gdp),
                "primary_pct_gdp": r.primary_balance_pct_gdp,
                "interest_pct_gdp": lived(r, r.interest_pct_gdp),
                "debt_pct_gdp": lived(r, r.debt_pct_gdp),
                "surplus_beyond_zero_debt_md": lived(r, r.surplus_beyond_zero_debt_md),
            }
            for r in res.apu_rows
            if r.year in keep
        ],
    }


# Figures that depend on interest or debt: without meaning once debt has been restructured
_DEBT_FIELDS = (
    "interest_md",
    "maastricht_balance_md",
    "maastricht_balance_pct_gdp",
    "debt_md",
    "debt_pct_gdp",
    "i_new",
    "i_avg",
    "central_balance_md",
    "asso_balance_md",
    "local_balance_md",
    "interest_pct_gdp",
    "surplus_beyond_zero_debt_md",
    "risk_premium_bp",
    "debt_beyond_empirical_range",
)


def _serialize_row(row, res, ref) -> dict[str, object]:
    out = asdict(row)
    if _after_restructuring(res, row.year):
        out |= dict.fromkeys(_DEBT_FIELDS)
    if _after_restructuring(res, row.year) or (ref and _after_restructuring(ref, row.year)):
        out["cause_interest_vs_ref_md"] = None
    return out


def _serialize_result(res, ref=None) -> dict[str, object]:
    """``ref``: the no-reform run it is compared with, whose debt may be restructured earlier."""
    return {
        "band": res.band,
        "ai_enabled": res.ai_enabled,
        "is_solvent_2056": res.is_solvent_2056,
        "restructuring": asdict(res.restructuring) if res.restructuring else None,
        **_restructuring_years(res),
        "apu_rows": [_serialize_row(r, res, ref) for r in res.apu_rows],
        "pension_tail": {
            "debt_2056_md": res.pension_summary.debt_2056_md,
            "capi_2056_md": res.pension_summary.capi_2056_md,
            "peak_debt_md": res.pension_summary.peak_debt_md,
            "peak_debt_year": res.pension_summary.peak_debt_year,
            "debt_free_year": res.pension_summary.debt_free_year,
            "solvency_ratio_2056": res.pension_summary.solvency_ratio_2056,
        },
        "lvt_incremental": asdict(res.lvt_incremental),
        "rent_absorption_2030_tight_pct": res.rent_absorption_2030_tight_pct,
        "tier_breakdown_2040_md": res.tier_breakdown_2040_md,
        "gdp_channels_2040_pct": res.gdp_channels_2040_pct,
        "microsim": asdict(res.microsim) if res.microsim is not None else None,
        "final_panel_summary": res.final_panel_summary,
        "transition_tax": res.transition_tax,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Export France 2040 Campaign Atlas JSON.")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("web/public/data/atlas-export.json"),
        help="Output JSON path.",
    )
    parser.add_argument(
        "--skip-microsim",
        action="store_true",
        help=(
            "Deliberately export WITHOUT the policyengine-fr household pass (macro only). "
            "The Atlas then shows policyengine-fr as 'inactif' and no decile table."
        ),
    )
    args = parser.parse_args()
    if not args.skip_microsim and not is_policyengine_available():
        # A silent macro-only export would drop the published household table while every
        # check still passed. Refuse unless the user asks for it explicitly.
        parser.exit(
            2,
            "error: policyengine-fr is not installed, so the household (decile) table would be "
            "missing from the Atlas.\n"
            '  Install it:  pip install -e ".[microsim]"\n'
            "  Or export macro-only on purpose:  --skip-microsim\n",
        )
    payload = build_atlas_payload(include_policyengine_microsim=not args.skip_microsim)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    active = payload["panel_meta"]["policyengine_fr_active"]
    print(f"Wrote {args.out} ({args.out.stat().st_size:,} bytes)")
    print(f"policyengine-fr: {'actif' if active else 'INACTIF (no household table)'}")


if __name__ == "__main__":
    main()
