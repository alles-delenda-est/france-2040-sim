"""Run the uncertainty study, write docs/uncertainty.json and fill the tables of docs/UNCERTAINTY.md.

    python -m france_2040.uncertainty_report          # about 7 minutes
    python -m france_2040.uncertainty_report --tables # tables only, from the existing file

Not part of the public Atlas, whose export has no random draws (docs/UNCERTAINTY.md).
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import numpy as np

from france_2040.config import START_YEAR
from france_2040.population.tables import insee_population
from france_2040.presets import PRESET_BY_ID, PRESETS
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
    SEED,
    YEARS,
    Outcome,
    Setting,
    Study,
    central_draw,
    employment_rate_2040,
    fans,
    importance,
    make_draws,
    per_head_vs_germany_today,
    percentiles,
    probabilities,
    real_gdp_index,
    run_draws,
    run_study,
)

ROOT = Path(__file__).resolve().parents[2]
JSON_FILE = ROOT / "docs/uncertainty.json"
DOC_FILE = ROOT / "docs/UNCERTAINTY.md"
NO_REFORM, FLAGSHIP = "statu_quo", "paquet_complet_2040"
CHILE = "paquet_complet_variante_chili"
SHORT_NAMES = {
    "statu_quo": "No reform",
    "consolidation_classique": "Classic consolidation",
    "choc_offre_etat": "Supply shock",
    "paquet_complet_2040": "Full package",
    "paquet_complet_variante_chili": "Full package, Chile variant",
}
Y2040 = 2040 - START_YEAR
N_CHECK = 5  # draws stored one by one, so that a test can see when the model has moved

DEPENDENCE = {
    "independent": ("Every effect drawn on its own", Setting(dependence="independent")),
    "common": (
        "The same luck for every reform effect",
        Setting(dependence="common"),
    ),
}
SENSITIVITY: dict[str, tuple[str, Setting]] = {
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
    "scars": ("A quarter of each recession is never made up", Setting(recession_scar=0.25)),
}


def _published(preset_id: str, out: Outcome) -> dict[str, Any]:
    """The published central run, and the share of the draws that do better than it on debt."""
    p = PRESET_BY_ID[preset_id]
    one = run_draws(p.levers, p.financement, central_draw())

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
    draws = make_draws(N_DRAWS, SEED, MAIN)
    first = type(draws)(
        {k: v[:n] for k, v in draws.values.items()},
        draws.gap_pct[:n],
        draws.scar_pct[:n],
        draws.boost_pct,
        draws.setting,
    )
    return [
        round(float(x), 2) for x in run_draws(p.levers, p.financement, first).debt_pct[:, Y2040]
    ]


def build_payload(
    n: int = N_DRAWS, n_dependence: int = 3000, n_sensitivity: int = 2000
) -> dict[str, Any]:
    main = run_study(n)
    payload: dict[str, Any] = {
        "seed": SEED,
        "draws": {"main": n, "dependence": n_dependence, "sensitivity": n_sensitivity},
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
        "check_debt_2040": check_draws() if n == N_DRAWS else [],
    }
    print("main study done", flush=True)
    for name, (_, setting) in DEPENDENCE.items():
        study = run_study(n_dependence, setting)
        for pid, out in study.outcomes.items():
            target = payload["packages"][pid].setdefault("dependence", {})
            target[name] = {
                "probability_pct": probabilities(out, study.reference, study.draws),
                "debt_2040": fans(out, study.reference)["debt_pct_gdp"][Y2040],
                "gdp_vs_no_reform_2040_pct": fans(out, study.reference)["gdp_vs_no_reform_pct"][
                    Y2040
                ],
            }
        print(f"{name} done", flush=True)
    for name, (_, setting) in SENSITIVITY.items():
        study = run_study(n_sensitivity, setting, presets=(FLAGSHIP, CHILE))
        for pid in (FLAGSHIP, CHILE):
            out = study.outcomes[pid]
            payload["packages"][pid].setdefault("sensitivity", {})[name] = {
                "probability_pct": probabilities(out, study.reference, study.draws),
                "debt_2040": fans(out, study.reference)["debt_pct_gdp"][Y2040],
            }
        print(f"{name} done", flush=True)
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
    data = json.loads(JSON_FILE.read_text("utf-8"))
    DOC_FILE.write_text(update_text(DOC_FILE.read_text("utf-8"), render_tables(data)), "utf-8")
    print(f"Updated {DOC_FILE}")


if __name__ == "__main__":
    main()
