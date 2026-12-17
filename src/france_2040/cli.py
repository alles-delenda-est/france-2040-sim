"""CLI exporter producing deterministic & side-by-side Prudent/AI=0 Atlas JSON."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from france_2040.config import BANDS
from france_2040.levers import LEVERS, TIER_LABELS
from france_2040.panel.allocation import build_40k_allocation
from france_2040.panel.generator import build_synthetic_panel
from france_2040.presets import PRESETS
from france_2040.simulator import SimulationRequest, run_simulation
from france_2040.tax_benefit.policyengine_bridge import is_policyengine_available


def build_atlas_payload(*, include_policyengine_microsim: bool = True) -> dict[str, object]:
    panel = build_synthetic_panel()
    alloc = build_40k_allocation()

    # Run reference (statu_quo) first so every preset decomposes causes cleanly vs status quo
    ref_req = SimulationRequest(levers={}, financement={}, band="central", ai_enabled=True)
    ref_res = run_simulation(ref_req, panel=panel)

    use_pe = include_policyengine_microsim and is_policyengine_available()
    scenarios_out: dict[str, object] = {}

    for preset in PRESETS:
        bands_out: dict[str, object] = {}
        for band in BANDS:
            res = run_simulation(
                SimulationRequest(
                    levers=preset.levers,
                    financement=preset.financement,
                    band=band,
                    ai_enabled=True,
                    run_policyengine_microsim=(use_pe and band == "central"),
                ),
                panel=panel,
                reference_result=ref_res if preset.id != "statu_quo" else None,
            )
            bands_out[band] = _serialize_result(res)

        floor_res = run_simulation(
            SimulationRequest(
                levers=preset.levers,
                financement=preset.financement,
                band="prudent",
                ai_enabled=False,
                sigma_zero_floor=True,
                run_policyengine_microsim=False,
            ),
            panel=panel,
            reference_result=ref_res if preset.id != "statu_quo" else None,
        )
        scenarios_out[preset.id] = {
            "id": preset.id,
            "label": preset.label,
            "tagline": preset.tagline,
            "levers": preset.levers,
            "financement": preset.financement,
            "bands": bands_out,
            "prudent_ai_zero_floor": _serialize_result(floor_res),
        }

    return {
        "schema_version": "1.0.0",
        "panel_meta": {
            "n_sample": alloc["total_records"],
            "kish_deff": round(float(alloc["kish_deff"]), 3),
            "n_eff": round(float(alloc["n_eff"]), 0),
            "validation": panel.validation_report,
            "policyengine_fr_active": use_pe,
        },
        "tier_labels": {str(k): v for k, v in TIER_LABELS.items()},
        "levers": [
            {
                **asdict(lv),
                "tier_badge": lv.tier_badge,
            }
            for lv in LEVERS
        ],
        "scenarios": scenarios_out,
    }


def _serialize_result(res) -> dict[str, object]:
    return {
        "band": res.band,
        "ai_enabled": res.ai_enabled,
        "is_solvent_2056": res.is_solvent_2056,
        "apu_rows": [asdict(r) for r in res.apu_rows],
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
        help="Skip policyengine-fr household pass (fast macro-only export).",
    )
    args = parser.parse_args()
    payload = build_atlas_payload(include_policyengine_microsim=not args.skip_microsim)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {args.out} ({args.out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
