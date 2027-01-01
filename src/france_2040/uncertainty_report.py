"""Run the uncertainty study and update everything that quotes it, in one step.

    python -m france_2040.uncertainty_report          # about 8 minutes
    python -m france_2040.uncertainty_report --tables # texts and tables only, from the existing file

Writes docs/uncertainty.json; the tables and figures of docs/UNCERTAINTY.md and of the orderly effort in
docs/CRISIS_COST.md; and the two files of the Atlas (web_tables.py). After a change to the model, rebuild
the Atlas export first: the Atlas shows its central run beside the draws.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import numpy as np

from france_2040.config import EPS_DEMAND, GDP_2026_MD, HOUSEHOLDS_2026, START_YEAR
from france_2040.macro.apu_e1_e12 import find_restructuring
from france_2040.macro.household_feedback import published
from france_2040.macro.orderly_adjustment import (
    orderly_adjustment,
    package_effort_pct,
    same_effort,
)
from france_2040.population.tables import insee_population
from france_2040.presets import PRESET_BY_ID, PRESETS
from france_2040.simulator import SimulationRequest, run_simulation
from france_2040.uncertainty import (
    DEBT_END_2025,
    FACTOR_LABELS,
    GDP_PER_HEAD_PPS_2025,
    GOALS,
    HOUSEHOLD_GOALS,
    ITEMS,
    MAIN,
    N_DRAWS,
    PERCENTILES,
    POPULATION_2025,
    RECESSION_BALANCE_COST,
    SEED,
    YEARS,
    Draws,
    Outcome,
    Setting,
    Study,
    around_percentile,
    central_draw,
    debt_below_2026_in,
    education_fall_pts,
    employment_rate_2040,
    fans,
    first_draws,
    importance,
    make_draws,
    per_head_vs_germany_today,
    percentiles,
    probabilities,
    real_gdp_index,
    run_draws,
    run_study,
    stabilised_in,
    with_factor_at,
)

ROOT = Path(__file__).resolve().parents[2]
JSON_FILE = ROOT / "docs/uncertainty.json"
DOC_FILE = ROOT / "docs/UNCERTAINTY.md"
CRISIS_DOC = ROOT / "docs/CRISIS_COST.md"
NO_REFORM, FLAGSHIP = "statu_quo", "paquet_complet_2040"
CHILE = "paquet_complet_variante_chili"
SHORT_NAMES = {
    "statu_quo": "No reform",
    "consolidation_classique": "Classic consolidation",
    "choc_offre_etat": "Supply shock",
    "paquet_allege_2040": "Lighter package",
    "paquet_complet_2040": "Full package",
    "paquet_complet_variante_chili": "Full package, Chile variant",
}
DATES = (2036, 2040, 2045, 2050, 2056)
EFFORT_STARTS = (2028, 2033, 2038)
HARSH_MULTIPLIER = 1.5
Y2040 = 2040 - START_YEAR
# Goals shown in the tests of one assumption: those that need no comparison with "no reform"
FINANCE_GOALS = tuple(g for g in GOALS if g.id.startswith(("debt", "no_", "deficit")))
PATHS = ("recessions", "budget_shocks")  # sources of uncertainty that are paths, not one number
N_CHECK = 5  # draws stored one by one, so that a test can see when the model has moved

DEPENDENCE = {
    "independent": ("Every effect drawn on its own", Setting(dependence="independent")),
    "common": (
        "The same luck for every reform effect",
        Setting(dependence="common"),
    ),
}
SENSITIVITY: dict[str, tuple[str, Setting]] = {
    "cycle_060": (
        "Recessions cost 0.60 a point, as good years bring in",
        Setting(recession_cost=EPS_DEMAND),
    ),
    "cycle_083": (
        "Good years bring in 0.83 a point, as recessions cost",
        Setting(good_year_gain=RECESSION_BALANCE_COST),
    ),
    "education": (
        "Education spending falls with the number of pupils, as the Commission expects",
        Setting(education_fall=True),
    ),
    "savings_100": ("All the planned savings happen", Setting(savings_fixed=1.0)),
    "savings_50": ("Half of the planned savings happen", Setting(savings_fixed=0.5)),
    "savings_0": ("None of the planned savings happen", Setting(savings_fixed=0.0)),
    "cor_growth": ("Growth slows as the COR expects", Setting(cor_growth=True)),
    "four_productivities": (
        "Productivity 0.4, 0.7, 1.0 or 1.3 %, equally likely",
        Setting(four_productivities=True),
    ),
    "rates_catalogue": (
        "Rate on new debt from 3.75 to 4.4 % only",
        Setting(rate_range=(3.75, 4.0, 4.4)),
    ),
    "rates_up": ("Rate on new debt one point higher", Setting(rate_shift=1.0)),
    "rates_follow_growth": (
        "Rates move one for one with trend growth",
        Setting(rates_follow_growth=True),
    ),
    "no_recessions": ("No recessions, no good years", Setting(recessions=False)),
    "no_good_years": ("Recessions never made up for", Setting(good_years=False)),
    "no_budget_shocks": ("No ordinary budget surprises", Setting(budget_shocks=False)),
    "scars": ("A quarter of each recession is never made up", Setting(recession_scar=0.25)),
}


def _published(preset_id: str, out: Outcome) -> dict[str, Any]:
    """The published central run, and the share of the draws that do better than it on debt."""
    p = PRESET_BY_ID[preset_id]
    one = run_draws(p.levers, p.financement, central_draw(), households=published(p.id))

    def debt(year: int) -> dict[str, float | None]:
        t = year - START_YEAR
        if one.crisis_year[0] < year:
            return {"value": None, "draws_lower_pct": None}
        lower = (out.debt_pct[:, t] < one.debt_pct[0, t]) & (out.crisis_year >= year)
        return {
            "value": float(one.debt_pct[0, t]),
            "draws_lower_pct": round(100.0 * float(np.mean(lower)), 1),
        }

    return {
        "debt_2040": debt(2040),
        "debt_2056": debt(2056),
        "stabilised": bool(one.stabilised[0]),
    }


def _package(study: Study, preset_id: str) -> dict[str, Any]:
    out, ref, draws = study.outcomes[preset_id], study.reference, study.draws
    gain = 100.0 * (out.gdp_md[:, Y2040] / ref.gdp_md[:, Y2040] - 1.0)
    # After a restructuring, debt is ranked by how early it happened
    late = np.where(out.crisis_year <= 2056, 1e6 - out.crisis_year, out.debt_pct[:, -1])
    return {
        "label": PRESET_BY_ID[preset_id].label,
        "probability_pct": probabilities(out, ref, draws),
        "published_central_run": _published(preset_id, out),
        "restructuring_year": _restructuring(out),
        "stabilised_in_pct": {str(y): _share(stabilised_in(out, y)) for y in DATES},
        "debt_below_2026_in_pct": {str(y): _share(debt_below_2026_in(out, y)) for y in DATES},
        "employment_rate_2040": percentiles(employment_rate_2040(out, draws)),
        "gdp_per_head_2040_vs_germany_2025_pct": percentiles(
            100.0 * per_head_vs_germany_today(out.gdp_md)
        ),
        "fan": fans(out, ref),
        "most_important": {
            "debt_2040": importance(draws, out.debt_pct[:, Y2040], until=2040),
            "debt_2056": importance(draws, late),
            **(
                {}
                if preset_id == NO_REFORM
                else {"gdp_gain_2040": importance(draws, gain, until=2040)}
            ),
        },
    }


def _share(reached: np.ndarray) -> float:
    return round(100.0 * float(np.mean(reached)), 1)


def _chances(out: Outcome, ref: Outcome, draws: Draws) -> dict[str, float]:
    return {g.id: 100.0 * float(np.mean(g.reached(out, ref, draws))) for g in GOALS}


def _debt_2040(out: Outcome) -> list[float | None]:
    return percentiles(np.where(out.crisis_year >= 2040, out.debt_pct[:, Y2040], np.inf))


def _against_main(main: Study, study: Study, pid: str) -> dict[str, Any]:
    """Results of a test run on the first draws only: the main result, plus the difference that the test
    makes on the draws they share. Much more precise than the test's own average."""
    n, out, full = len(study.draws), study.outcomes[pid], main.outcomes[pid]
    ref = study.outcomes.get(NO_REFORM, out)  # not run in every test: see FINANCE_GOALS
    full_ref = main.reference if NO_REFORM in study.outcomes else full
    goals = GOALS if NO_REFORM in study.outcomes else FINANCE_GOALS
    test = _chances(out, ref, study.draws)
    usual = _chances(full, full_ref, main.draws)
    shared = _chances(first_draws(full, n), first_draws(full_ref, n), main.draws.head(n))
    debt = [
        None if None in x else round(x[0] + x[1] - x[2], 1)
        for x in zip(
            _debt_2040(full), _debt_2040(out), _debt_2040(first_draws(full, n)), strict=True
        )
    ]
    return {
        "probability_pct": {
            g.id: round(min(100.0, max(0.0, usual[g.id] + test[g.id] - shared[g.id])), 1)
            for g in goals
        },
        "debt_2040": debt,
    }


def _low_to_high(main: Study, n: int) -> list[dict[str, Any]]:
    """Chance that the full package stabilises debt when one input sits at its 10th, then at its 90th
    percentile, all others being drawn. Largest effect first."""
    p, out = PRESET_BY_ID[FLAGSHIP], main.outcomes[FLAGSHIP]
    draws = main.draws.head(n)
    luck = 100.0 * float(np.mean(out.stabilised) - np.mean(out.stabilised[:n]))  # of these draws
    rows = []
    for factor, series in main.draws.factors().items():
        if factor == "unemployment_2040":  # employment goal only
            continue
        chances = []
        for end, percent in (("low", 10.0), ("high", 90.0)):
            if factor in PATHS:
                chances.append(_share(out.stabilised[around_percentile(series, percent)]))
            else:
                held = with_factor_at(draws, factor, end)
                held_out = run_draws(p.levers, p.financement, held, households=published(p.id))
                chances.append(round(max(0.0, _share(held_out.stabilised) + luck), 1))
        rows.append({"input": factor, "p10_pct": chances[0], "p90_pct": chances[1]})
    return sorted(rows, key=lambda r: -abs(r["p90_pct"] - r["p10_pct"]))


def _cycle_drag(draws: Draws) -> float:
    """What recessions cost the balance beyond what good years bring in: average for 2031-2056, points of
    GDP a year."""
    cost = RECESSION_BALANCE_COST * draws.gap_pct - EPS_DEMAND * draws.boost_pct
    return round(float(cost[:, 5:].mean()), 2)


def _widths(study: Study) -> dict[str, dict[str, float]]:
    """Distance between the 10th and the 90th percentile of debt, points of GDP."""

    def width(out: Outcome, year: int) -> float:
        low, high = np.quantile(out.debt_pct[:, year - START_YEAR], [0.1, 0.9])
        return round(float(high - low), 1)

    return {
        pid: {str(y): width(study.outcomes[pid], y) for y in (2027, 2028, 2029, 2030)}
        for pid in (NO_REFORM, FLAGSHIP)
    }


def orderly_payload() -> dict[str, Any]:
    """The orderly effort by start date, and each package beside the same effort without its growth."""
    education = [education_fall_pts(y) for y in YEARS.tolist()]

    def effort(start: int) -> dict[str, Any]:
        usual = orderly_adjustment(start)
        harsh = orderly_adjustment(start, multiplier=HARSH_MULTIPLIER)
        panic = orderly_adjustment(start, risk_premium_preset="panique")
        pupils = orderly_adjustment(start, windfall_pct=education)
        share = usual.effort_pct_gdp / 100
        return {
            "start": start,
            "pct_gdp": round(usual.effort_pct_gdp, 1),
            "md": round(share * GDP_2026_MD, 1),
            "eur_per_household": round(share * GDP_2026_MD * 1e9 / HOUSEHOLDS_2026),
            "peak_debt_pct_gdp": round(usual.peak_debt_pct_gdp, 1),
            "debt_2040": round(usual.debt_2040_pct_gdp, 1),
            "debt_2056": round(usual.debt_2056_pct_gdp, 1),
            "worst_gdp_pct": [round(usual.worst_gdp_pct, 1), round(harsh.worst_gdp_pct, 1)],
            "if_panic_pct_gdp": round(panic.effort_pct_gdp, 1),
            "if_education_falls_pct_gdp": round(pupils.effort_pct_gdp, 1),
        }

    def beside(preset_id: str) -> dict[str, Any]:
        p = PRESET_BY_ID[preset_id]
        run = run_simulation(
            SimulationRequest(p.levers, p.financement),
            households=published(p.id),
            age_panel=False,
        )

        def debt(rows: Any, year: int) -> float | None:
            crisis = find_restructuring(list(rows))
            if crisis is not None and year > crisis.year:
                return None
            return round(rows[year - START_YEAR].debt_pct_gdp, 1)

        rows, same = run.apu_rows, same_effort(run.apu_rows)
        return {
            "effort_2040_pct_gdp": round(package_effort_pct(rows)[Y2040], 1),
            "package_debt": {str(y): debt(rows, y) for y in (2040, 2056)},
            "same_effort_debt": {str(y): debt(same, y) for y in (2040, 2056)},
        }

    return {
        "efforts": [effort(y) for y in EFFORT_STARTS],
        "same_effort": {p.id: beside(p.id) for p in PRESETS if p.id != NO_REFORM},
    }


def _restructuring(out: Outcome) -> dict[str, float]:
    return {
        f"by_{year}_pct": round(100.0 * float(np.mean(out.crisis_year <= year)), 1)
        for year in (2035, 2040, 2045, 2050, 2056)
    }


def _germany(study: Study) -> dict[str, Any]:
    """What reaching Germany's 2025 GDP per head in 2040 would take."""
    france, germany = GDP_PER_HEAD_PPS_2025["FR"], GDP_PER_HEAD_PPS_2025["DE"]
    people = insee_population(2040).sum() / POPULATION_2025

    def yearly(ratio: float) -> float:
        return round(100.0 * (ratio ** (1.0 / 15.0) - 1.0), 2)

    return {
        "gap_2025_pct": round(100.0 * (germany / france - 1.0), 1),
        "growth_per_head_needed_pct_a_year": yearly(germany / france),
        "median_growth_per_head_pct_a_year": {
            pid: yearly(float(np.median(real_gdp_index(o.gdp_md)[:, Y2040])) / people)
            for pid, o in study.outcomes.items()
        },
    }


def check_draws(n: int = N_CHECK) -> list[float]:
    """Debt in 2040 of the full package for the first draws of the main study."""
    p = PRESET_BY_ID[FLAGSHIP]
    first = make_draws(N_DRAWS, SEED, MAIN).head(n)
    out = run_draws(p.levers, p.financement, first, households=published(p.id))
    return [round(float(x), 2) for x in out.debt_pct[:, Y2040]]


def build_payload(
    n: int = N_DRAWS,
    n_dependence: int = 2000,
    n_sensitivity: int = 1500,
    n_low_high: int = 800,
) -> dict[str, Any]:
    main = run_study(n)
    payload: dict[str, Any] = {
        "seed": SEED,
        "draws": {
            "main": n,
            "dependence": n_dependence,
            "sensitivity": n_sensitivity,
            "low_high": n_low_high,
        },
        "percentiles": list(PERCENTILES),
        "years": YEARS.tolist(),
        "goals": {
            g.id: {"label": g.label, "benchmark": g.benchmark} for g in (*GOALS, *HOUSEHOLD_GOALS)
        },
        "inputs": [
            {
                "id": i.id,
                "moves_with": i.factor,
                "p10": round(i.low, 5),
                "p50": round(i.central, 5),
                "p90": round(i.high, 5),
                "unit": i.unit,
                "source": i.source,
            }
            for i in ITEMS
        ],
        "input_labels": FACTOR_LABELS,
        "germany": _germany(main),
        "packages": {p.id: _package(main, p.id) for p in PRESETS},
        "cycle_drag_pts": _cycle_drag(main.draws),
        "debt_width_p10_p90": _widths(main),
        "check_debt_2040": check_draws() if n == N_DRAWS else [],
    }
    print("main study done", flush=True)
    for name, (_, setting) in DEPENDENCE.items():
        study = run_study(n_dependence, setting, out_of=n)
        for pid, out in study.outcomes.items():
            target = payload["packages"][pid].setdefault("dependence", {})
            target[name] = _against_main(main, study, pid) | {
                "gdp_vs_no_reform_2040_pct": fans(out, study.reference)["gdp_vs_no_reform_pct"][
                    Y2040
                ],
            }
        print(f"{name} done", flush=True)
    for name, (_, setting) in SENSITIVITY.items():
        draws = make_draws(n, setting=setting).head(n_sensitivity)
        runs = {
            pid: run_draws(
                PRESET_BY_ID[pid].levers,
                PRESET_BY_ID[pid].financement,
                draws,
                households=published(pid),
            )
            for pid in (FLAGSHIP, CHILE)
        }
        for pid in runs:
            target = payload["packages"][pid].setdefault("sensitivity", {})
            target[name] = _against_main(main, Study(draws, runs), pid)
        print(f"{name} done", flush=True)
    payload["packages"][FLAGSHIP]["low_to_high"] = _low_to_high(main, n_low_high)
    return payload


# ---------------------------------------------------------------------------------------------
# Tables of docs/UNCERTAINTY.md
# ---------------------------------------------------------------------------------------------
_BLOCK = re.compile(r"(<!-- table:([\w-]+) -->\n)(.*?)(<!-- /table:\2 -->)", re.DOTALL)


def _chance(pct: float | None) -> str:
    if pct is None:
        return "to come"
    if pct < 1.0:
        return "under 1 %"
    return "over 99 %" if pct > 99.0 else f"{pct:.0f} %"


def _number(value: float | None, digits: int = 0) -> str:
    if value is None:
        return "restructured"
    text = f"{abs(value):.{digits}f}"
    return ("−" if value < 0 and float(text) != 0 else "") + text


def _table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(cells) + " |" for cells in (header, *rows)]
    return "\n".join([lines[0], "|" + "---|" * len(header), *lines[1:]]) + "\n"


def _goals_table(data: dict[str, Any]) -> str:
    packages = data["packages"]
    return _table(
        ["Goal", *(SHORT_NAMES[p] for p in packages)],
        [
            [goal["label"], *(_chance(p["probability_pct"][gid]) for p in packages.values())]
            for gid, goal in data["goals"].items()
        ],
    )


def _fan_table(data: dict[str, Any], series: str, digits: int, years: tuple[int, ...]) -> str:
    rows = []
    for pid, p in data["packages"].items():
        if series == "gdp_vs_no_reform_pct" and pid == NO_REFORM:
            continue
        for year in years:
            values = p["fan"][series][data["years"].index(year)]
            rows.append([SHORT_NAMES[pid], str(year), *(_number(v, digits) for v in values)])
    return _table(["Package", "Year", *(f"{q} %" for q in data["percentiles"])], rows)


def _settings_table(
    data: dict[str, Any], pid: str, kind: str, names: dict[str, tuple[str, Setting]]
) -> str:
    goals = (
        "debt_stabilised",
        "no_restructuring",
        "debt_below_today_2040",
        "deficit_under_3_in_2040",
    )
    p = data["packages"][pid]
    t = data["years"].index(2040)

    def row(label: str, chances: dict[str, float], median: float | None) -> list[str]:
        return [label, *(_chance(chances[g]) for g in goals), _number(median)]

    rows = [row("**Main result**", p["probability_pct"], p["fan"]["debt_pct_gdp"][t][2])]
    rows += [
        row(label, p[kind][name]["probability_pct"], p[kind][name]["debt_2040"][2])
        for name, (label, _) in names.items()
    ]
    return _table(
        [
            SHORT_NAMES[pid],
            "Debt stabilised in 2056",
            "Never restructured",
            f"Debt under {DEBT_END_2025:.1f} % in 2040",
            "Deficit 3 % or less in 2040",
            "Median debt in 2040",
        ],
        rows,
    )


def _restructuring_table(data: dict[str, Any]) -> str:
    years = (2040, 2045, 2050, 2056)
    return _table(
        ["Package", *(f"By {y}" for y in years)],
        [
            [
                SHORT_NAMES[pid],
                *(_chance(p["restructuring_year"][f"by_{y}_pct"]) for y in years),
            ]
            for pid, p in data["packages"].items()
        ],
    )


def _gdp_dependence_table(data: dict[str, Any]) -> str:
    t = data["years"].index(2040)
    rows = []
    for pid, p in data["packages"].items():
        if pid == NO_REFORM:
            continue
        cases = [
            ("Main result", p["fan"]["gdp_vs_no_reform_pct"][t], p["probability_pct"]),
            *(
                (
                    label,
                    p["dependence"][k]["gdp_vs_no_reform_2040_pct"],
                    p["dependence"][k]["probability_pct"],
                )
                for k, (label, _) in DEPENDENCE.items()
            ),
        ]
        rows += [
            [
                SHORT_NAMES[pid],
                label,
                *(_number(values[i], 1) for i in (0, 2, 4)),
                _chance(chances["gdp_gain_2040"]),
            ]
            for label, values, chances in cases
        ]
    return _table(["Package", "Draws", "5 %", "50 %", "95 %", "Chance of a gain"], rows)


def _dates_table(data: dict[str, Any]) -> str:
    rows = [
        [f"{SHORT_NAMES[pid]}: {label}", *(_chance(p[key][str(y)]) for y in DATES)]
        for pid, p in data["packages"].items()
        for key, label in (
            ("stabilised_in_pct", "debt stabilised"),
            ("debt_below_2026_in_pct", "debt lower than in 2026"),
        )
    ]
    return _table(["", *(str(y) for y in DATES)], rows)


def _low_to_high_table(data: dict[str, Any]) -> str:
    return _table(
        ["Input", "At its 10 % value", "At its 90 % value"],
        [
            [data["input_labels"][r["input"]], _chance(r["p10_pct"]), _chance(r["p90_pct"])]
            for r in data["packages"][FLAGSHIP]["low_to_high"]
            if abs(r["p90_pct"] - r["p10_pct"]) >= 5.0
        ],
    )


def _importance_table(data: dict[str, Any], outcome: str) -> str:
    rows = []
    for pid, p in data["packages"].items():
        found = p["most_important"].get(outcome)
        if found:
            rows.append(
                [
                    SHORT_NAMES[pid],
                    *(
                        f"{data['input_labels'][f['input']]} ({f['share_pct']:.0f} %)"
                        for f in found[:4]
                    ),
                ]
            )
    return _table(["Package", "First", "Second", "Third", "Fourth"], rows)


def _published_table(data: dict[str, Any]) -> str:
    rows = []
    for pid, p in data["packages"].items():
        run, t = p["published_central_run"], data["years"].index(2040)
        rows.append(
            [
                SHORT_NAMES[pid],
                _number(run["debt_2040"]["value"]),
                _number(p["fan"]["debt_pct_gdp"][t][2]),
                _chance(run["debt_2040"]["draws_lower_pct"]),
            ]
        )
    return _table(
        ["Package", "Published debt in 2040", "Median of the draws", "Draws with lower debt"], rows
    )


def _germany_table(data: dict[str, Any]) -> str:
    g = data["germany"]
    rows = [["Needed", f"{g['growth_per_head_needed_pct_a_year']:.2f} %", "100 %"]]
    for pid, growth in g["median_growth_per_head_pct_a_year"].items():
        level = data["packages"][pid]["gdp_per_head_2040_vs_germany_2025_pct"][2]
        rows.append([SHORT_NAMES[pid], f"{growth:.2f} %", f"{level:.0f} %"])
    return _table(
        ["", "Growth per head a year, 2025-2040", "GDP per head in 2040, Germany 2025 = 100"], rows
    )


def _inputs_table() -> str:
    return _table(
        ["Input", "10 %", "50 %", "90 %", "Unit", "Source"],
        [
            [
                i.id.replace("_", " ").replace(":", ", "),
                *(f"{v:.3g}" for v in (i.low, i.central, i.high)),
                i.unit,
                i.source,
            ]
            for i in ITEMS
        ],
    )


def render_tables(data: dict[str, Any]) -> dict[str, str]:
    return {
        "goals": _goals_table(data),
        "published": _published_table(data),
        "fan-debt": _fan_table(data, "debt_pct_gdp", 0, (2030, 2040, 2056)),
        "fan-balance": _fan_table(data, "balance_pct_gdp", 1, (2030, 2040, 2056)),
        "fan-gdp": _fan_table(data, "gdp_vs_no_reform_pct", 1, (2030, 2040, 2056)),
        "dates": _dates_table(data),
        "low-to-high": _low_to_high_table(data),
        "restructuring": _restructuring_table(data),
        "gdp-dependence": _gdp_dependence_table(data),
        "importance-2040": _importance_table(data, "debt_2040"),
        "importance-2056": _importance_table(data, "debt_2056"),
        "importance-gdp": _importance_table(data, "gdp_gain_2040"),
        "dependence": _settings_table(data, FLAGSHIP, "dependence", DEPENDENCE),
        "sensitivity": _settings_table(data, FLAGSHIP, "sensitivity", SENSITIVITY),
        "sensitivity-chile": _settings_table(data, CHILE, "sensitivity", SENSITIVITY),
        "germany": _germany_table(data),
        "inputs": _inputs_table(),
    }


def _odds(pct: float) -> str:
    return f"about 1 chance in {round(100.0 / pct)}" if pct < 45 else f"{pct:.0f} chances in 100"


def quoted(data: dict[str, Any]) -> dict[str, str]:
    """Figures quoted in the running text of docs/UNCERTAINTY.md, by name."""
    packages = data["packages"]
    full, none, chile = packages[FLAGSHIP], packages[NO_REFORM], packages[CHILE]
    p, tests, t = full["probability_pct"], full["sensitivity"], data["years"].index(2040)
    width = data["debt_width_p10_p90"][NO_REFORM]
    found = {
        "odds": _odds(p["debt_stabilised"]),
        "stabilised": _chance(p["debt_stabilised"]),
        "stabilised-chile": _chance(chile["probability_pct"]["debt_stabilised"]),
        "never": _chance(p["no_restructuring"]),
        "never-none": _chance(none["probability_pct"]["no_restructuring"]),
        "panic": _chance(p["no_restructuring_if_panic"]),
        "deficit-2040": _chance(p["deficit_under_3_in_2040"]),
        "below-today-2040": _chance(p["debt_below_today_2040"]),
        "crisis": _chance(full["restructuring_year"]["by_2056_pct"]),
        "crisis-chile": _chance(chile["restructuring_year"]["by_2056_pct"]),
        "germany": _chance(p["germany_today_2040"]),
        "germany-none": _chance(none["probability_pct"]["germany_today_2040"]),
        "gain-common": _chance(full["dependence"]["common"]["probability_pct"]["gdp_gain_2040"]),
        "median-2040": _number(full["fan"]["debt_pct_gdp"][t][2]),
        "median-2040-all-savings": _number(tests["savings_100"]["debt_2040"][2]),
        "drag": f"{data['cycle_drag_pts']:.1f}",
    }
    found |= {f"width-{y}": _number(v) for y, v in width.items()}
    found |= {f"in-{y}": _chance(v) for y, v in full["stabilised_in_pct"].items()}
    found |= {f"lower-{y}": _chance(v) for y, v in full["debt_below_2026_in_pct"].items()}
    found |= {f"if-{k}": _chance(v["probability_pct"]["debt_stabilised"]) for k, v in tests.items()}
    for r in full["low_to_high"]:
        found[f"span-{r['input']}"] = f"{_chance(r['p10_pct'])} to {_chance(r['p90_pct'])}"
    return found


def _orderly_table(orderly: dict[str, Any]) -> str:
    return _table(
        [
            "Effort starts in",
            "Lasting effort, points of GDP",
            "Highest debt, % of GDP",
            "Debt in 2040",
            "Debt in 2056",
            "Worst passing effect on GDP, % (model's multiplier, 0.45)",
            "Same, multiplier of 1.5",
        ],
        [
            [
                str(e["start"]),
                _number(e["pct_gdp"], 1),
                *(_number(e[k]) for k in ("peak_debt_pct_gdp", "debt_2040", "debt_2056")),
                *(_number(v, 1) for v in e["worst_gdp_pct"]),
            ]
            for e in orderly["efforts"]
        ],
    )


def _same_effort_table(orderly: dict[str, Any]) -> str:
    return _table(
        [
            "Package",
            "Its own effort in 2040, points of GDP",
            "Debt in 2040",
            "Same effort, no effect on growth",
            "Debt in 2056",
            "Same effort, no effect on growth",
        ],
        [
            [
                SHORT_NAMES[pid],
                _number(v["effort_2040_pct_gdp"], 1),
                *(
                    _number(v[k][y])
                    for y in ("2040", "2056")
                    for k in ("package_debt", "same_effort_debt")
                ),
            ]
            for pid, v in orderly["same_effort"].items()
        ],
    )


def crisis_quotes(orderly: dict[str, Any]) -> dict[str, str]:
    """Figures quoted in the running text of docs/CRISIS_COST.md, by name."""
    first, *_, last = orderly["efforts"]
    full = orderly["same_effort"][FLAGSHIP]
    return {
        "effort": _number(first["pct_gdp"], 1),
        "effort-billion": _number(first["md"]),
        "effort-household": f"{round(first['eur_per_household'], -2):,} €",
        "effort-education": _number(first["if_education_falls_pct_gdp"], 1),
        "late-effort": _number(last["pct_gdp"], 1),
        "late-effort-panic": _number(last["if_panic_pct_gdp"], 1),
        "own-effort": _number(full["effort_2040_pct_gdp"], 1),
        "package-2040": _number(full["package_debt"]["2040"]),
        "package-2056": _number(full["package_debt"]["2056"]),
        "same-2040": _number(full["same_effort_debt"]["2040"]),
        "same-2056": _number(full["same_effort_debt"]["2056"]),
    }


_QUOTE = re.compile(r"(<!-- v:([\w-]+) -->)(.*?)(<!-- /v -->)")


def update_quotes(text: str, values: dict[str, str]) -> str:
    """Fill the figures between ``<!-- v:NAME -->`` and ``<!-- /v -->``; an unknown name is an error."""
    unknown = {m[2] for m in _QUOTE.finditer(text)} - set(values)
    if unknown:
        raise ValueError(f"unknown figures: {sorted(unknown)}")
    return _QUOTE.sub(lambda m: m[1] + values[m[2]] + m[4], text)


def documents() -> dict[Path, str]:
    """Both documents as they should be, from the results file and the model."""
    data, orderly = json.loads(JSON_FILE.read_text("utf-8")), orderly_payload()
    study = update_text(DOC_FILE.read_text("utf-8"), render_tables(data))
    crisis = CRISIS_DOC.read_text("utf-8")
    tables = {"orderly": _orderly_table(orderly), "same-effort": _same_effort_table(orderly)}
    for name, table in tables.items():
        before, found, after = crisis.partition(f"<!-- table:{name} -->\n")
        if not found or "<!-- /table -->" not in after:
            raise ValueError(f"{CRISIS_DOC.name}: table {name} is missing")
        crisis = before + found + table + after[after.index("<!-- /table -->") :]
    return {
        DOC_FILE: update_quotes(study, quoted(data)),
        CRISIS_DOC: update_quotes(crisis, crisis_quotes(orderly)),
    }


def update_text(text: str, tables: dict[str, str]) -> str:
    found = [m[2] for m in _BLOCK.finditer(text)]
    if sorted(found) != sorted(tables):
        raise ValueError(f"table markers: expected {sorted(tables)}, found {sorted(found)}")
    return _BLOCK.sub(lambda m: m[1] + tables[m[2]] + m[4], text)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--tables", action="store_true", help="fill the tables only")
    parser.add_argument("--draws", type=int, default=N_DRAWS, help="draws of the main study")
    args = parser.parse_args()
    if not args.tables:
        payload = build_payload(args.draws)
        JSON_FILE.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + "\n")
        print(f"Wrote {JSON_FILE} ({JSON_FILE.stat().st_size:,} bytes)")
    from france_2040 import web_tables  # it reads the results written here

    for path, text in documents().items():
        path.write_text(text, "utf-8")
        print(f"Updated {path}")
    web_tables.main()


if __name__ == "__main__":
    main()
