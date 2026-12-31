"""How close packages come to the goals of France 2040 (docs/GOALS.md).

The goals were chosen on 28 December 2026. ``SEARCHED`` holds the packages that ``tools/search_packages.py`` found
for two debt targets: the best mix of every reform within the range of the levers. They show what the
model allows. They are not proposals.

``python -m france_2040.dynamic.goals`` measures them and writes docs/goals.json (ten draws, about an hour)."""

from __future__ import annotations

import argparse
import json
import multiprocessing
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from france_2040.config import HOUSEHOLDS_2026, START_YEAR
from france_2040.macro.household_feedback import HouseholdFeedback
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import SimulationRequest
from france_2040.uncertainty import Outcome, make_draws, run_draws

from .law import build_years
from .link import Households, LinkResult, Scenario, interpolate, solve
from .results import income_table, situations
from .sensitivity import _replaced

YEAR = 2040
YEARS = (START_YEAR, 2030, YEAR)
MEDIAN_GOAL_PCT = 15.0  # median living standard against 2026, prices taken out
DEBT_GOAL_PCT = 100.0  # of GDP, and falling
DEBT_GOAL_CHANCE = 2.0 / 3.0  # share of the draws of ``uncertainty``
N_DRAWS = 1500
_POVERTY_LINE = 0.6

_COMMON = {
    "lvt_scenario": 1.0,
    "ir_bareme_delta": -30.0,
    "pfu_delta": 10.0,
    "cotis_patronales_delta": -8.0,
    "travail_assurance_chomage": -20.0,
    "pension_mode": 1.0,
    "age_legal": 67.0,
    "indexation_pensions": -3.0,
    "logement_offre_plu": 1.0,
    "dep_admin_millesfeuille": 15.0,
    "ondam": -4.0,
    "dep_regalien_education": -5.0,
    "is_impots_prod": 5.0,
    "energie_deregulation": 1.0,
    "immigration_selection": 1.0,
    "services_concurrence": 1.0,
    "emploi_jeunes": 1.0,
}
SEARCHED: dict[str, dict[str, float]] = {
    "debt_near_100": _COMMON | {"tva_normal": 2.5},
    "debt_near_108": _COMMON | {"tva_normal": -3.0, "smic_rgdu_slope": 1.0},
}
_BEST = SEARCHED["debt_near_108"]

# Limits agreed by Patrick on 30 December 2026: retirement at 65 (then linked to life expectancy, as in every
# package), administration -8 %, income tax -10 %, employers' contributions -4 points, pensions 1.5 points under prices
# (once, over four years), no cut to health or education. The rest was not specified and is our choice: land tax
# S1, unemployment benefit -10 % as in the supply package, growth levers at full strength, and no rise in VAT,
# corporate or flat tax
MODERATE: dict[str, float] = {
    "lvt_scenario": 1.0,
    "ir_bareme_delta": -10.0,
    "cotis_patronales_delta": -4.0,
    "travail_assurance_chomage": -10.0,
    "age_legal": 65.0,
    "indexation_pensions": -1.5,
    "dep_admin_millesfeuille": 8.0,
    "logement_offre_plu": 1.0,
    "energie_deregulation": 1.0,
    "immigration_selection": 1.0,
    "services_concurrence": 1.0,
}
_HALF_GROWTH = {
    k: 0.5
    for k in (
        "logement_offre_plu",
        "energie_deregulation",
        "immigration_selection",
        "services_concurrence",
    )
}
# What it takes to stop the rise of debt, health and education still untouched: the lighter package of the Atlas
STEADY_DEBT = PRESET_BY_ID["paquet_allege_2040"].levers
_NO_RETURN = {"pass_through": lambda _: 0.0, "PROFIT_TAX_RATE": 0.0}
_NEW_LEVERS = {"services_concurrence": 1.0, "emploi_jeunes": 1.0}
_HALF_SAVINGS = {"dep_admin_millesfeuille": 7.5, "ondam": -2.0, "dep_regalien_education": -2.5}
_CURRENT = PRESET_BY_ID["paquet_complet_2040"]

# id: (label, levers, financing, band, values replaced)
CASES: dict[str, tuple[str, Mapping, Mapping, str, Mapping]] = {
    "no_reform": ("No reform", {}, {}, "central", {}),
    "current": ("Full package, as published", _CURRENT.levers, _CURRENT.financement, "central", {}),
    "current_new_levers": (
        "- with competition in services and work of the under-25s",
        _CURRENT.levers | _NEW_LEVERS,
        _CURRENT.financement,
        "central",
        {},
    ),
    "debt_near_100": (
        "Searched, debt near 100 %",
        SEARCHED["debt_near_100"],
        {},
        "central",
        {},
    ),
    "debt_near_108": ("Searched, debt near 108 %", _BEST, {}, "central", {}),
    "prudent": ("- the same, prudent band", _BEST, {}, "prudent", {}),
    "half_savings": ("- half of the public savings", _BEST | _HALF_SAVINGS, {}, "central", {}),
    "no_return": (
        "- no tax comes back from the cut in contributions",
        _BEST,
        {},
        "central",
        _NO_RETURN,
    ),
    "pensions_and_vat_unchanged": (
        "- pensions indexed as today, VAT unchanged",
        {k: v for k, v in _BEST.items() if k not in ("indexation_pensions", "tva_normal")},
        {},
        "central",
        {},
    ),
    "capital_taxes_unchanged": (
        "- corporate and flat taxes unchanged",
        {k: v for k, v in _BEST.items() if k not in ("is_impots_prod", "pfu_delta")},
        {},
        "central",
        {},
    ),
    "moderate": ("Less extreme package", MODERATE, {}, "central", {}),
    "moderate_prudent": ("- the same, prudent band", MODERATE, {}, "prudent", {}),
    "moderate_no_return": (
        "- no tax comes back from the cut in contributions",
        MODERATE,
        {},
        "central",
        _NO_RETURN,
    ),
    "moderate_half_growth": (
        "- growth levers at half strength",
        MODERATE | _HALF_GROWTH,
        {},
        "central",
        {},
    ),
    "steady_debt": (
        "- with retirement at 67, administration -15 % and Équinoxe 2025 (on the Atlas)",
        STEADY_DEBT,
        {},
        "central",
        {},
    ),
    "steady_debt_vat": (
        "- and VAT +3 points",
        STEADY_DEBT | {"tva_normal": 3.0},
        {},
        "central",
        {},
    ),
}


def measure(r: LinkResult) -> dict[str, float]:
    """The four goals in ``YEAR``, and who loses."""
    e, m, first = r.effects[YEAR], r.mixed[YEAR], r.effects[START_YEAR]
    y, start, pop = e.year, first.year, e.year.law.pop
    table, today = income_table(e, m), income_table(first, r.mixed[START_YEAR])
    known, home = y.weights >= 1.0, pop.ind_to_hh
    before = np.maximum(e.base.income, 1.0)

    def share(who: np.ndarray, reached) -> float:
        """Share of the people of ``who`` for whom the change of income passes the test, in %."""
        here = who & known[home]
        w = np.bincount(home[here], weights=y.weights[home][here], minlength=y.n)
        found = sum(np.sum(w * p * reached(100.0 * d / before)) for p, d in situations(e, m))
        return 100.0 * float(found / w.sum())

    def under(line: float, year, outcomes) -> float:
        """People under a line in 2026 euros, students living alone left out, in %."""
        w = year.weights * year.persons * ((year.weights >= 1.0) & ~year.student)
        poor = sum(np.sum(w * p * (income / year.uc * year.euros < line)) for p, income in outcomes)
        return 100.0 * float(poor / w.sum())

    rent, rent_today = table["after_rent"], today["after_rent"]
    line = _POVERTY_LINE * today["median_ref"]
    adults = pop.age >= 18
    debt = [a.debt_pct_gdp for a in r.accounts.apu_rows]
    i = YEAR - START_YEAR
    return {
        "median_vs_2026_pct": 100.0 * (table["median"] / today["median_ref"] - 1.0),
        "under_40_better_off_pct": share(adults & (pop.age < 40), lambda x: x > 1.0),
        "median_after_rent_pct": 100.0 * (rent["median"] / rent_today["median_ref"] - 1.0),
        "under_40_better_off_after_rent_pct": rent["under_40_better_off_pct"],
        "private_rents_pct": rent["private_rent_change_pct"],
        "lose_pct": table["lose_pct"],
        "lose_under_65_pct": share(pop.age < 65, lambda x: x < -1.0),
        "lose_65_plus_pct": share(pop.age >= 65, lambda x: x < -1.0),
        "poverty_line_2026_now_pct": under(line, start, [(1.0, first.base.income)]),
        "poverty_line_2026_pct": under(
            line, y, [(p, e.base.income + d) for p, d in situations(e, m)]
        ),
        "poverty_fixed_pct": table["poverty_fixed_pct"],
        "debt_pct": debt[i],
        "debt_change_pts": debt[i] - debt[i - 1],
        "gdp_vs_ref_pct": 100.0
        * (r.accounts.apu_rows[i].gdp_md / r.reference.apu_rows[i].gdp_md - 1),
    }


def services_saved_eur(levers: Mapping, financing: Mapping, band: str) -> int:
    """Savings on public services, euros of 2026 a year for each household. What people lose with them is in no
    other figure here: neither in living standards nor in the count of losers."""
    request = SimulationRequest(levers=dict(levers), financement=dict(financing), band=band)
    saved = sum(max(v, 0.0) for v in Scenario(request).services.values())
    return round(saved * 1e9 / HOUSEHOLDS_2026, -1) + 0.0


def debt_goal(out: Outcome) -> dict[str, float]:
    """Share of the draws, in %."""
    i = YEAR - START_YEAR
    sound = out.crisis_year > YEAR
    falling = sound & (out.debt_pct[:, i] < out.debt_pct[:, i - 1])
    low = out.debt_pct[:, i] < DEBT_GOAL_PCT
    return {
        "debt_falling_chance_pct": 100.0 * float(np.mean(falling)),
        "debt_goal_chance_pct": 100.0 * float(np.mean(falling & low)),
    }


def run_case(households: Households, case: str) -> tuple[dict[str, float], HouseholdFeedback]:
    _, levers, financing, band, values = CASES[case]
    request = SimulationRequest(
        levers=dict(levers), financement=dict(financing), band=band, ai_enabled=False
    )
    with _replaced(dict(values)):
        r = solve(request, households)
    households.forget()
    return measure(r), HouseholdFeedback(r.yield_ratios, interpolate(r.receipts_md))


def _mean_feedback(found: Sequence[HouseholdFeedback]) -> HouseholdFeedback:
    ratios = {
        k: np.mean([f.yield_ratio[k] for f in found], axis=0).tolist() for k in found[0].yield_ratio
    }
    return HouseholdFeedback(
        ratios, np.mean([f.growth_receipts_md for f in found], axis=0).tolist()
    )


def _one_seed(seed: int) -> dict[str, tuple[dict[str, float], HouseholdFeedback]]:
    households = Households(build_years(YEARS, seed=seed, with_cases=False))
    out = {case: run_case(households, case) for case in CASES}
    print(f"seed {seed} done", flush=True)
    return out


def build(seeds: Sequence[int] = tuple(range(1, 11)), n_draws: int = N_DRAWS) -> dict[str, object]:
    # One process for each draw: a draw takes up to 4 GB, kept until its process ends
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(1, mp_context=context, max_tasks_per_child=1) as pool:
        by_seed = list(pool.map(_one_seed, seeds))
    found = {case: [x[case] for x in by_seed] for case in CASES}
    draws, out = make_draws(n_draws), {}
    for case, (label, levers, financing, band, values) in CASES.items():
        rows = [x for x, _ in found[case]]
        out[case] = {"label": label} | {
            k: round(float(np.mean([x[k] for x in rows])), 1) + 0.0  # no "-0.0"
            for k in rows[0]
        }
        out[case]["services_saved_eur"] = services_saved_eur(levers, financing, band)
        # One draw of the population to the next: how firm the mean is
        out[case]["median_vs_2026_by_draw"] = [
            round(float(x["median_vs_2026_pct"]), 2) for x in rows
        ]
        if band == "central" and not values:  # the draws hold the bands and the return already
            feedback = _mean_feedback([f for _, f in found[case]])
            chances = debt_goal(run_draws(levers, financing, draws, households=feedback))
            out[case] |= {k: round(v) for k, v in chances.items()}
    return {"year": YEAR, "population_draws": len(seeds), "draws": n_draws, "cases": out}


COLUMNS = {
    "median_vs_2026_pct": "Median against 2026, %",
    "services_saved_eur": "Saved on public services, € a year per household (not in the other columns)",
    "median_after_rent_pct": "Median after rent or loan, %",
    "under_40_better_off_pct": "Under 40 better off, %",
    "under_40_better_off_after_rent_pct": "The same after rent or loan, %",
    "poverty_line_2026_pct": "Under the poverty line of 2026, %",
    "debt_pct": "Debt, % of GDP",
    "debt_change_pts": "Change in the year, points",
    "debt_goal_chance_pct": "Debt under 100 % and falling, % of draws",
    "debt_falling_chance_pct": "Debt falling, % of draws",
    "lose_under_65_pct": "Lose, under 65, %",
    "lose_65_plus_pct": "Lose, 65 and over, %",
    "gdp_vs_ref_pct": "GDP against no reform, %",
}


def _markdown(lines: list[list[str]]) -> str:
    return "\n".join("| " + " | ".join(x) + " |" for x in lines)


def table(data: Mapping) -> str:
    lines = [["Package", *COLUMNS.values()], ["---"] * (len(COLUMNS) + 1)]
    for row in data["cases"].values():
        lines.append([row["label"], *(str(row.get(k, "")) for k in COLUMNS)])
    return _markdown(lines)


# Packages shown draw by draw
FIRM = (
    "current",
    "debt_near_100",
    "debt_near_108",
    "pensions_and_vat_unchanged",
    "moderate",
    "steady_debt",
)


def firm_table(data: Mapping) -> str:
    """Rise of the median from one draw of the population to the next, and its gap with no reform."""
    cases = data["cases"]
    without = np.array(cases["no_reform"]["median_vs_2026_by_draw"])
    head = ["Package", "Mean", "Lowest to highest", "Gap with no reform: mean (from draw to draw)"]
    lines = [head, ["---"] * len(head)]
    for case in ("no_reform", *FIRM):
        x = np.array(cases[case]["median_vs_2026_by_draw"])
        gap = x - without
        shown = "" if case == "no_reform" else f"{gap.mean():+.1f} (± {gap.std(ddof=1):.1f})"
        lines.append(
            [cases[case]["label"], f"{x.mean():.1f}", f"{x.min():.1f} to {x.max():.1f}", shown]
        )
    return _markdown(lines)


DOCS = Path(__file__).resolve().parents[3] / "docs"
_END = "<!-- end -->"


def fill(text: str, data: Mapping) -> str:
    for name, content in (("goals", table(data)), ("firm", firm_table(data))):
        start = f"<!-- table: {name} -->"
        before, rest = text.split(start)
        text = f"{before}{start}\n{content}\n{_END}{rest.split(_END, 1)[1]}"
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--tables-only", action="store_true")
    args = parser.parse_args()
    path = DOCS / "goals.json"
    if not args.tables_only:
        path.write_text(json.dumps(build(), indent=1) + "\n", "utf-8")
    data = json.loads(path.read_text("utf-8"))
    doc = DOCS / "GOALS.md"
    if doc.exists():
        doc.write_text(fill(doc.read_text("utf-8"), data), "utf-8")
    print(table(data))


if __name__ == "__main__":
    main()
