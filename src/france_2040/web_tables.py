"""Figures of the two sections « Et si… » and « Et sans réforme ? » of the Atlas.

    python -m france_2040.web_tables

Writes ``web/public/data/uncertainty.json`` (from ``docs/uncertainty.json``) and
``web/public/data/no_reform.json`` (from ``orderly_adjustment`` and ``crisis_cost``), with the central
run of the published export beside them. Nothing is typed by hand: run it again after
a new export (``python -m france_2040.uncertainty_report`` runs it too). ``tests/test_web_tables.py`` fails when
the files are out of date.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, get_args

from france_2040.config import GDP_2026_MD, HOUSEHOLDS_2026, START_YEAR
from france_2040.macro.crisis_cost import KINDS, CrisisSize, profile_pct
from france_2040.macro.household_feedback import published
from france_2040.macro.orderly_adjustment import (
    PHASE_IN_YEARS,
    package_effort_pct,
    same_effort,
    stabilised,
)
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import SimulationRequest, run_simulation
from france_2040.uncertainty_report import orderly_payload

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "docs/uncertainty.json"
EXPORT = ROOT / "web/public/data/atlas-export.json"
UNCERTAINTY = ROOT / "web/public/data/uncertainty.json"
NO_REFORM = ROOT / "web/public/data/no_reform.json"

GOALS = {
    "no_restructuring": "Pas de restructuration de la dette d'ici 2056",
    "no_restructuring_if_panic": "Pas de restructuration, même si les marchés paniquent",
    "debt_below_today_2040": "Dette de 2040 plus basse que fin 2025",
    "deficit_under_3_in_2030": "Déficit de 3 % du PIB au plus en 2030",
    "deficit_under_3_in_2040": "Déficit de 3 % du PIB au plus en 2040",
    "deficit_under_3_in_2056": "Déficit de 3 % du PIB au plus en 2056",
    "debt_stabilised": "Dette stabilisée ou en baisse en 2056",
    "gdp_gain_2040": "PIB par habitant de 2040 plus haut que sans réforme",
    "germany_today_2040": "PIB par habitant de 2040 au niveau de l'Allemagne de 2025",
    "employment_78_2040": "78 % des 20-64 ans en emploi en 2040",
}
CAUSES = {
    "productivity": "la productivité",
    "new_debt_rate": "le taux d'intérêt des nouveaux emprunts",
    "premium_slope": "la prime demandée par les prêteurs quand la dette monte",
    "health_ageing": "le coût de la santé et de la dépendance",
    "other_spending": "la hausse des autres dépenses publiques",
    "tax_thresholds": "la règle de hausse des seuils des impôts",
    "tax_take": "les impôts tirés de la croissance",
    "multiplier": "le coût passager des économies pour l'activité",
    "recessions": "les récessions",
    "budget_shocks": "les surprises budgétaires ordinaires",
    "savings_share": "la part des économies vraiment faites",
    "labour_supply": "la réaction des heures travaillées aux impôts",
    "labour_tax_jobs": "la réaction de l'emploi aux impôts sur le travail",
}
SENSITIVITY = {
    "cycle_060": "Les récessions coûtent aux comptes publics autant que les bonnes années leur rapportent",
    "education": "Les dépenses d'éducation baissent avec le nombre d'élèves",
    "savings_100": "Toutes les économies prévues sont faites",
    "savings_50": "La moitié des économies est faite",
    "savings_0": "Aucune économie n'est faite",
    "rates_up": "Taux d'intérêt plus haut d'un point",
}
SHOWN_CAUSES = 4
SHOWN_LOW_HIGH = 7
COMPARED_IN = 2040  # reforms and orderly effort are both complete
CRISIS_SERIES = ("gdp", "jobs", "real_wage", "pension")
CRISIS_YEARS = (3, 10)


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text("utf-8"))


def uncertainty_payload() -> dict[str, Any]:
    study, export = _load(STUDY), _load(EXPORT)
    savings = next(i for i in study["inputs"] if i["id"] == "savings_share")

    def package(name: str, p: dict[str, Any]) -> dict[str, Any]:
        run = export["scenarios"][name]["bands"]["central"]
        stop = run["restructuring_year"] or 9999
        return {
            "chances_pct": {g: p["probability_pct"][g] for g in GOALS},
            "debt_percentiles": p["fan"]["debt_pct_gdp"],
            "central_run_debt": [
                r["debt_pct_gdp"] if r["year"] < stop else None for r in run["apu_rows"]
            ],
            "draws_below_central_2040_pct": p["published_central_run"]["debt_2040"][
                "draws_lower_pct"
            ],
            "stabilised_in_pct": p["stabilised_in_pct"],
            "debt_below_2026_in_pct": p["debt_below_2026_in_pct"],
            # Chance of a stabilised debt with one input at its 10 %, then at its 90 % value
            "low_to_high": [
                {"label": CAUSES[r["input"]], "p10_pct": r["p10_pct"], "p90_pct": r["p90_pct"]}
                for r in p.get("low_to_high", [])[:SHOWN_LOW_HIGH]
            ],
            "causes": {
                year: [
                    {"label": CAUSES[c["input"]], "share_pct": c["share_pct"]}
                    for c in p["most_important"][year][:SHOWN_CAUSES]
                ]
                for year in ("debt_2040", "debt_2056")
            },
            "if": [
                {
                    "label": label,
                    "stabilised_pct": s["probability_pct"]["debt_stabilised"],
                    "no_restructuring_pct": s["probability_pct"]["no_restructuring"],
                    "median_debt_2040": s["debt_2040"][2],
                }
                for key, label in SENSITIVITY.items()
                if (s := p.get("sensitivity", {}).get(key))
            ],
        }

    return {
        "draws": study["draws"]["main"],
        "percentiles": study["percentiles"],
        "years": study["years"],
        "width_2030": study["debt_width_p10_p90"]["statu_quo"]["2030"],
        "savings_share_pct": [round(100 * savings[k]) for k in ("p10", "p50", "p90")],
        "goals": [{"id": k, "label": v} for k, v in GOALS.items()],
        "packages": {name: package(name, p) for name, p in study["packages"].items()},
    }


def _beside(preset_id: str) -> dict[str, Any]:
    """More on a package and on its own effort without growth effects, central band."""
    p = PRESET_BY_ID[preset_id]
    run = run_simulation(
        SimulationRequest(p.levers, p.financement),
        households=published(p.id),
        age_panel=False,
    )
    same = same_effort(run.apu_rows)
    at = {r.year: r for r in same}
    own_effort = package_effort_pct(run.apu_rows)[COMPARED_IN - START_YEAR] / 100
    after = [r.debt_pct_gdp for r in same if r.year >= COMPARED_IN]
    return {
        "effort_eur_per_household": round(own_effort * GDP_2026_MD * 1e9 / HOUSEHOLDS_2026),
        "package_stabilised": stabilised(run.apu_rows),
        "same_effort_stabilised": stabilised(same),
        "same_effort_debt_2051": round(at[2051].debt_pct_gdp, 1),
        "same_effort_deficit_2056": round(-at[2056].maastricht_balance_pct_gdp, 1),
        # Lowest after 2040 but higher again in 2056
        "same_effort_rises_after_2040": after[-1] > min(after) + 0.5,
    }


def no_reform_payload() -> dict[str, Any]:
    central = {k: s["bands"]["central"] for k, s in _load(EXPORT)["scenarios"].items()}
    base = central["statu_quo"]

    def balance(run: dict[str, Any]) -> float:
        """Balance before interest, % of GDP."""
        row = next(r for r in run["apu_rows"] if r["year"] == COMPARED_IN)
        return row["primary_balance_pct_gdp"]

    def losses(kind: Any, series: Any) -> dict[str, list[float]]:
        """[low, central, high] loss in %, by number of years after the start."""
        sizes = get_args(CrisisSize)
        return {
            str(k): [round(profile_pct(kind, series, s)[k], 1) + 0.0 for s in sizes]
            for k in CRISIS_YEARS
        }

    orderly = orderly_payload()
    for name, row in orderly["same_effort"].items():
        row |= _beside(name)

    return {
        "restructuring_year": base["restructuring_year"],
        "restructuring_year_if_panic": base["restructuring_year_if_panic"],
        "phase_in_years": PHASE_IN_YEARS,
        **orderly,
        "compared_in": COMPARED_IN,
        "packages_pct_gdp": {
            k: round(balance(r) - balance(base), 1) for k, r in central.items() if k != "statu_quo"
        },
        "crisis_sizes": list(get_args(CrisisSize)),
        "crisis": {k: {s: losses(k, s) for s in CRISIS_SERIES} for k in KINDS},
    }


FILES = {UNCERTAINTY: uncertainty_payload, NO_REFORM: no_reform_payload}


def main() -> None:
    for path, payload in FILES.items():
        text = json.dumps(payload(), ensure_ascii=False, separators=(",", ":"))
        path.write_text(text + "\n", encoding="utf-8")
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
