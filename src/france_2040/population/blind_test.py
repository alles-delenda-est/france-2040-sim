"""Blind test: start in 2006, run the yearly rules to 2015 and compare with what happened.

    python -m france_2040.population.blind_test [--draws 10]        # with the present rules
    python -m france_2040.population.blind_test --tables-only   # rewrite the tables of docs/BLIND_TEST.md

Same method as ``backtest``, on years that did not serve to set or correct the rules. What is compared and
what counts as a pass were written before the first run (docs/BLIND_TEST.md, commit 0ca1941). Two runs:

- ``known_in_2006``: law, deaths, births, arrivals, labour force and unemployment as seen in 2006;
- ``what_happened``: deaths, births, arrivals, unemployment and the law of 2010 as they turned out. The
  labour force still follows the projection of 2006: giving the observed rates would test nothing.

``docs/blind-test.json`` is the first run, with the rules of commit 84fc902: IT IS NEVER WRITTEN AGAIN. Rules were
corrected after it, so later runs, in ``docs/blind-test-after.json``, are no longer blind.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Iterator
from contextlib import contextmanager
from importlib import resources

import numpy as np

from . import backtest as B
from . import dynamics as D
from . import households as H
from . import living as L
from . import retirement as R
from . import tables as T
from . import work_path as W

START, END, PAST = 2006, 2015, 1999
VARIANTS = ("known_in_2006", "what_happened")
DATA: dict = json.loads(
    (resources.files("france_2040") / "data" / "blind-test-2006.json").read_text("utf-8")
)

# --- figures typed in -------------------------------------------------------------------------------

# Employment rate (%) in 2006 at 50-54, 55-59, 60-64, 65-69 (Eurostat, lfsa_ergan, read 30 December
# 2026). Insee's revised series is 1.0 point higher at 50-64 (54.3 for 53.3), added to the first three
EUROSTAT_2006 = np.array([79.1 + 1.0, 54.7 + 1.0, 14.4 + 1.0, 2.4])
WORK_70_PLUS = 0.7  # 1.1 at 70-74; assumption for all
# Activity rate less employment rate, 2006 (Eurostat, lfsa_argan less lfsa_ergan): 15-24, 25-49, 50-54, 55-59,
# 60-64, 65-69, later
UNEMPLOYED_2006 = (8.1, 6.7, 4.5, 2.9, 0.5, 0.1, 0.0)
# Jobseekers, % of the labour force (Eurostat, une_rt_a, 15-74)
UNEMPLOYMENT_OBSERVED = (8.9, 8.0, 7.4, 9.1, 9.3, 9.2, 9.8, 10.3, 10.3, 10.4)  # 2006 to 2015
UNEMPLOYMENT_COR = 4.5  # in 2015 (COR, March 2006, main scenario); a straight line to it is assumed
# Mean age of retirement at the rates of the year (DREES, tables 3.1-b, end of 2016 and of 2022 editions)
MEAN_AGE_2005, MEAN_AGE_2022 = 60.55, 62.68
# Net arrivals a year in Insee's projections of July 2006 (Économie et Statistique 408-409, 2007)
NET_ARRIVALS_2006 = 100_000.0

# Activity rates (%) in 2006, 2010 and 2015 at 15-19 to 55-59, projected by Insee in July 2006 (working paper
# F0704, graphs A1 to A4): READ ON THE GRAPHS, within about half a point. Only their changes are used
_ACTIVITY_YEARS = (2006, 2010, 2015)
ACTIVITY_WOMEN = np.array(
    [
        [8.6, 51.2, 78.8, 79.2, 81.2, 83.5, 83.4, 78.7, 56.0],
        [8.6, 51.5, 79.0, 79.4, 81.5, 83.8, 85.0, 80.7, 57.0],
        [8.4, 51.3, 79.1, 79.6, 81.8, 84.1, 86.4, 83.1, 59.3],
    ]
)
ACTIVITY_MEN = np.array(
    [
        [15.3, 61.0, 90.5, 95.2, 95.4, 95.4, 94.1, 90.7, 65.2],
        [15.5, 61.0, 90.4, 94.9, 95.2, 95.3, 94.0, 90.2, 67.0],
        [15.0, 61.0, 90.3, 94.7, 95.1, 95.3, 93.9, 90.0, 72.0],
    ]
)
ACTIVITY_65_PLUS = np.array([1.2, 1.1, 1.2])  # same paper, table B

# Law of 2003, by generation: legal age 60, quarters for a full pension. 160 until the generation of 1948,
# one more a year to 164 in 1952, then 167 in 2020 as the COR expected. First value: that of 1960, from which
# ``retirement`` counts
_LAW_OF_2003 = (
    *((1900, 60.0, 167.0), (1901, 60.0, 160.0), (1948, 60.0, 160.0), (1952, 60.0, 164.0)),
    *((1956, 60.0, 166.0), (1960, 60.0, 167.0)),
)
# Age of a full pension without penalty whatever the career, until the generation of June 1951
FULL_RATE_AGE = 65.0

# --- the protocol -----------------------------------------------------------------------------------

BLIND = (
    *("people", "under_20", "aged_65", "aged_75", "aged_80"),
    *("in_work", "job_15_24", "job_25_49", "job_50_64", "job_60_64"),
    *("pensioners", "top_10", "top_1"),
)
AGAINST_NO_CHANGE, AGAINST_TREND, WITHIN = 9, 5, 4
# Allowed error in 2015, run ``what_happened``: a share of the published figure, or points
TOLERANCE = {
    "people": 0.01,
    "aged_65": 0.3,
    "in_work": 0.02,
    "job_60_64": 3.0,
    "pensioners": 0.03,
    "top_1": 0.7,
}
FOR_INFORMATION = {"households": 0.015, "alone": 0.03, "owners": 1.0}
ITEMS = {k: v for k, v in B.ITEMS.items() if "pay" not in k}


# --- the inputs of 2006 -----------------------------------------------------------------------------


def _both(name: str, year: int) -> np.ndarray:
    return np.asarray(DATA[f"{name}_women"][str(year)], float) + DATA[f"{name}_men"][str(year)]


def _retired_share() -> tuple[np.ndarray, float, float]:
    """Share with a pension of their own at 60 to 70 on 1 January 2006, share kept of that of 2022 among the
    oldest, and pensioners under 60 (thousands).

    No table by age was found for 2005. The profile of the end of 2022 is moved by the change in the mean age
    of retirement, 2.13 years; older women had fewer pensions of their own then, so shares from 67 are
    brought down until the published total of 2005 is found. Check: 61 and 74 % at 60 and 61, against 64 and 76 % in
    2010, before the legal age rose (DREES)."""
    ages, share = B._pension_shares_2022()
    old = np.arange(50, B.OLDEST + 1)
    people = _both("population", START)[old]
    moved = MEAN_AGE_2022 - MEAN_AGE_2005
    first = np.interp(old + moved * np.clip((70.0 - old) / 3.0, 0.0, 1.0), ages, share)
    ramp = np.clip((old - 62.0) / 5.0, 0.0, 1.0)
    goal = DATA["pensioners_thousands_31_december"]["2005"] * 1000.0
    kept = 1.0 - (np.sum(first * people) - goal) / np.sum(first * ramp * people)
    out = first * (1.0 - ramp * (1.0 - kept))
    young = float(np.sum((out * people)[:10])) / 1000.0
    return np.maximum.accumulate(out[10:21]), kept, young


def _flows(variant: str) -> dict:
    years = [str(y) for y in range(START, END)]
    if variant == "what_happened":
        arrivals = {y: _both("net_arrivals", int(y)) for y in years}
        # Mayotte enters the figures during 2013
        arrivals["2013"] = (arrivals["2012"] + arrivals["2014"]) / 2.0
        return {
            "deaths_women": {y: DATA["deaths_per_100000_women"][y] for y in years},
            "deaths_men": {y: DATA["deaths_per_100000_men"][y] for y in years},
            "births": {y: DATA["births_per_10000_women_15_50"][y] for y in years},
            "arrivals": {y: x.tolist() for y, x in arrivals.items()},
        }
    if variant != "known_in_2006":
        raise ValueError(f"unknown variant {variant!r}")
    profile = np.mean([_both("net_arrivals", y) for y in range(2001, START)], axis=0)
    arrivals = profile * NET_ARRIVALS_2006 / profile.sum()
    return {
        "deaths_women": B._extended_deaths(DATA["deaths_per_100000_women"], START, END),
        "deaths_men": B._extended_deaths(DATA["deaths_per_100000_men"], START, END),
        "births": {y: DATA["births_per_10000_women_15_50"]["2005"] for y in years},
        "arrivals": {y: arrivals.tolist() for y in years},
    }


def _law(variant: str) -> dict[str, object]:
    if variant == "what_happened":
        generations, legal, quarters = B.GENERATIONS, B.LEGAL, B.QUARTERS
    else:
        generations, legal, quarters = (np.array(x) for x in zip(*_LAW_OF_2003, strict=True))
    return {
        "_GENERATIONS": generations,
        "_LEGAL": legal,
        "_QUARTERS": quarters,
        "_LONG": np.minimum(legal, 60.0),
        "FULL_RATE_AGE": FULL_RATE_AGE,
        "START_YEAR": START,
    }


def _jobs(variant: str) -> dict[str, object]:
    if variant == "what_happened":
        years, rates = tuple(range(START, END + 1)), UNEMPLOYMENT_OBSERVED
    else:
        years, rates = (START, END), (UNEMPLOYMENT_OBSERVED[0], UNEMPLOYMENT_COR)
    return {
        "BASE_YEAR": START,
        "_YEARS": _ACTIVITY_YEARS,
        "WOMEN": ACTIVITY_WOMEN,
        "MEN": ACTIVITY_MEN,
        "OLD": ACTIVITY_65_PLUS,
        "UNEMPLOYMENT_YEARS": years,
        "UNEMPLOYMENT": dict.fromkeys(("central", "low", "high"), rates),
    }


def _owners_survey() -> list[float]:
    """Owners (%) by age for ``backtest``'s groups: under 25, 25-29, then by ten years to 80 and over. The survey
    of 2006 gives under 30, 30, 40, 50-64, 65 and over. Under 30: split as in 2013. 60-69: the mean
    of the two groups it covers."""
    x = DATA["owners_2006_by_age"]
    young, *rest = 100.0 * np.array(x["owners"]) / np.array(x["households"])
    a, b = B.OWNERS_2013[:2]
    scale = young / (0.35 * a + 0.65 * b)  # households under 25 are about 35 % of those under 30
    return [
        scale * a,
        scale * b,
        rest[0],
        rest[1],
        rest[2],
        (rest[2] + rest[3]) / 2.0,
        rest[3],
        rest[3],
    ]


@contextmanager
def world_of_2006(variant: str) -> Iterator[dict[str, list[float]]]:
    """Give the model the inputs of 2006 instead of those of 2026, as ``backtest.world_of_2015``. No rule
    changes. Yields net arrivals by year."""
    L.yearly_chances("women"), L.yearly_chances("men"), L.yearly_chances(), L._daughters()
    flows = _flows(variant)
    census = {k: np.asarray(v[:-1], float) for k, v in DATA["households_2006_by_age"].items()}
    units, now = DATA["tax_units"]["2006"], B.DATA["tax_units"]["2023"]
    pay, pensions = (units[k] / now[k] for k in ("wages_meur", "pensions_meur"))
    retired, _, _ = _retired_share()
    rate = DATA["employment_rate_pct"]["2006"]
    children = 1000.0 * np.asarray(DATA["children_at_home_2007_thousands"], float)
    families, sizes = B._families_with_minor(DATA["families_2006_by_children_under_25"])
    living = {k: np.asarray(v, float)[3:] for k, v in DATA["people_2006_by_way_of_living"].items()}
    people = {k: living[k] for k in ("child", "other", "alone")} | {
        "couple": living["couple_no_child"] + living["couple_child"],
        "single_parent": living["lone_parent"],
    }
    insee = T.INSEE | {
        "population_women": {str(START): DATA["population_women"][str(START)]},
        "population_men": {str(START): DATA["population_men"][str(START)]},
        "deaths_per_100000_women": flows["deaths_women"],
        "deaths_per_100000_men": flows["deaths_men"],
        "births_per_10000_women_15_50": flows["births"],
        "net_migration": flows["arrivals"][str(START)],
        "families_2023_by_children_under_25": DATA["families_2006_by_children_under_25"],
    }
    new = {
        "retired_by_age": retired,
        "employment_pct": (rate["15_24"], rate["25_49"], *EUROSTAT_2006, WORK_70_PLUS),
        "unemployed_pct": UNEMPLOYED_2006,
        "employment_gap_men_women": (rate["men_15_64"] - rate["women_15_64"],),
        "owners_pct": B._owners_by_age(_owners_survey(), DATA["owners_pct"]["2006"], census["all"]),
        "wealth_net_eur": T.value("wealth_net_eur") * pay,
    }
    tables = T.TABLES | {
        k: T.Table(np.asarray(v, float), "backtest", "inputs of 2006, docs/BLIND_TEST.md")
        for k, v in new.items()
    }
    in_tables = {
        "INSEE": insee,
        "TABLES": tables,
        "households_2026": lambda: census,
        "children_at_home_2026": lambda: children.copy(),
        "people_by_place_2026": lambda: B._place(people, children),
        "people_by_sex_and_place_2026": lambda: {
            sex: {k: np.asarray(v, float) for k, v in DATA[f"{sex}_2006_by_place"].items()}
            for sex in ("women", "men")
        },
        # Published for 2018, with its change a year
        "COUPLES_FROM_85": 0.321 - 12 * 0.0023,
        "FAMILIES_WITH_MINOR": families,
        "SIZE_WITH_MINOR": sizes,
        "MINORS_2022": children[:3].sum() / 1000.0,
        # 2015: no figure found for 2006 on the same definition
        "WAGE_MEDIAN_TO_D1": B.PAY["2015"][1] / B.PAY["2015"][0],
        "PENSIONS_DESCRIBED_MD": T.PENSIONS_DESCRIBED_MD * pensions,
        "PENSIONERS_DESCRIBED": T.PENSIONERS_DESCRIBED
        * DATA["pensioners_thousands_31_december"]["2005"]
        * 1000.0
        / T.PENSIONERS_IN_FRANCE,
    }
    in_households = {
        "START_YEAR": START,
        "PublishedTablesAdapter": B._adapter(pay),
        "SURVIVOR_PENSION_EUR": H.SURVIVOR_PENSION_EUR * pensions,
        "UNEMPLOYMENT_BENEFITS_MD": H.UNEMPLOYMENT_BENEFITS_MD
        * pay
        * UNEMPLOYED_2006[1]
        / T.value("unemployed_pct")[1],
        "JOB_RATE_NOT_RETIRED_60_PLUS": EUROSTAT_2006[2]
        / 100.0
        / float(np.mean(1.0 - retired[:5])),
    }
    with B._swapped(
        (T, in_tables),
        (H, in_households),
        (D, {"START_YEAR": START}),
        (R, _law(variant)),
        (W, _jobs(variant)),
    ):
        yield flows["arrivals"]


# --- published figures ------------------------------------------------------------------------------


def published(year: int) -> dict[str, float | None]:
    """The items of ``ITEMS`` as published. ``None``: not found, or not comparable (1999 only)."""
    if year == END:
        return {k: v for k, v in B.published(END).items() if k in ITEMS}
    y = str(year)
    out: dict[str, float | None] = dict.fromkeys(ITEMS)
    if year == PAST:
        h, everyone = DATA["households_1999"], _both("population", year)
        n = everyone.sum()
        out |= {
            "people": h["people"],
            "households": sum(v for k, v in h.items() if k != "people"),
            "alone": h["alone"],
            "couples_no_child": h["couple_no_child"],
            "couples_child": h["couple_child"],
            "single_parents": h["single_parent"],
            "sharers": h["several_people_no_family"],
            # Whole population: used for the trend only
            "under_20": 100 * everyone[:20].sum() / n,
            "aged_65": 100 * everyone[65:].sum() / n,
            "aged_75": 100 * everyone[75:].sum() / n,
            "aged_80": 100 * everyone[80:].sum() / n,
        }
    else:
        living = {k: np.asarray(v, float) for k, v in DATA["people_2006_by_way_of_living"].items()}
        households = DATA["households_2006_by_age"]
        out |= B._from_ways_of_living(living)
        out |= {
            "households": households["all"][-1],
            "sharers": households["several_people_no_family"][-1],
            "job_60_64": float(EUROSTAT_2006[2]),
            "pensioners": 1000.0
            * (DATA["pensioners_thousands_31_december"]["2005"] - _retired_share()[2]),
        }
        out |= B._published_shares(DATA["tax_units"]["2006"], out["households"])
    rate = DATA["employment_rate_pct"][y]
    return out | {
        "people_per_household": out["people"] / out["households"],
        "in_work": DATA["people_in_work_thousands"][y] * 1000.0,
        "job_15_24": rate["15_24"],
        "job_25_49": rate["25_49"],
        "job_50_64": rate["50_64"],
        "owners": DATA["owners_pct"][y],
    }


# --- running ----------------------------------------------------------------------------------------


def start_population(seed: int, **size: int) -> H.Population:
    with world_of_2006(VARIANTS[0]):
        return H.build_population(seed, **(B.POOL | size))


def run(pop: H.Population, variant: str, seed: int) -> dict[str, float]:
    """The items in 2015, and births and deaths added over the nine years."""
    with world_of_2006(variant) as arrivals:
        base, homes = D.Anchors.of(pop), D.start_care_homes(pop)
        flows = {"births": 0.0, "deaths": 0.0}
        while pop.year < END:
            T.INSEE["net_migration"] = arrivals[str(pop.year)]
            rng = np.random.default_rng([seed, pop.year])
            pop, events = D.step_year(pop, base, rng, homes=homes)
            flows["births"] += events["naissances"]
            flows["deaths"] += events["deces"] + events["deces_ehpa"]
            flows["deaths"] += events["deces_hors_menages"]
        return B.measure(pop) | flows


def simulate_draws(draws: int, **size: int) -> dict:
    out: dict = {"start": [], **{v: [] for v in VARIANTS}}
    for seed in range(1, draws + 1):
        pop = start_population(seed, **size)
        with world_of_2006(VARIANTS[0]):
            out["start"].append(B.measure(pop))
        for v in VARIANTS:
            out[v].append(run(pop, v, seed))
    return {k: {i: np.array([r[i] for r in rows]) for i in rows[0]} for k, rows in out.items()}


def compare(results: dict) -> list[dict]:
    """``backtest.compare``, on these years."""
    here = {
        "START": START,
        "END": END,
        "PAST": PAST,
        "VARIANTS": VARIANTS,
        "ITEMS": ITEMS,
        "published": {y: published(y) for y in (PAST, START, END)}.__getitem__,
    }
    with B._swapped((B, here)):
        rows = B.compare(results)
    return [r | {"blind": r["item"] in BLIND} for r in rows]


def verdict(rows: list[dict]) -> dict:
    """What the protocol asks, and whether it is met."""
    by_item = {r["item"]: r for r in rows}
    out: dict = {"against_naive": {}, "errors": {}}
    for v in VARIANTS:
        got = [by_item[i][v] for i in BLIND]
        trend = [x["against_trend"] for x in got if "against_trend" in x]
        beat = sum(x["against_no_change"] == "better" for x in got)
        level = sum(x != "worse" for x in trend)
        out["against_naive"][v] = {
            "better_than_no_change": beat,
            "of": len(got),
            "at_least_as_good_as_trend": level,
            "of_with_trend": len(trend),
            "met": beat >= AGAINST_NO_CHANGE and level >= AGAINST_TREND,
        }
    for item, allowed in (TOLERANCE | FOR_INFORMATION).items():
        r = by_item[item]
        error = r["what_happened"]["error"]
        if not ITEMS[item].share:
            error /= r["observed"]
        out["errors"][item] = {
            "error": error,
            "allowed": allowed,
            "met": bool(abs(error) <= allowed),
            "counts": item in TOLERANCE,
        }
    within = sum(x["met"] for x in out["errors"].values() if x["counts"])
    out["errors_within"] = within
    out["passed"] = within >= WITHIN and all(x["met"] for x in out["against_naive"].values())
    return out


def report(draws: int) -> dict:
    results = simulate_draws(draws)
    rows = compare(results)
    share, kept, young = _retired_share()
    return B._rounded(
        {
            "from": START,
            "to": END,
            "draws": draws,
            "verdict": verdict(rows),
            "items": rows,
            "flows_2006_2014": {
                k: {"observed_whole_population": sum(DATA[k].values())}
                | {v: float(results[v][k].mean()) for v in VARIANTS}
                for k in ("births", "deaths")
            },
            "retired_share_2006_from_60": share.tolist(),
            "retired_share_kept_from_67": kept,
            "pensioners_under_60_thousands": young,
        }
    )


# --- the tables of docs/BLIND_TEST.md ---------------------------------------------------------------


def variant_table(data: dict, variant: str, blind: bool) -> str:
    head = ("", "2006", "Model 2015", "Published 2015", "Error (± one draw)")
    head = (*head, "Error: no change", "Error: trend", "Better than no change / trend?")
    rows = []
    for r in data["items"]:
        if r["blind"] != blind:
            continue
        v, u = r[variant], r["unit"]
        verdicts = [
            B._WORDS[v[k]] if k in v else "-" for k in ("against_no_change", "against_trend")
        ]
        rows.append(
            [
                B._label(r["item"]),
                *(B._show(x, u) for x in (r["start"], v["model"], r["observed"])),
                f"{B._show(v['error'], u, True)} (± {B._show(v['spread_of_one_draw'], u)})",
                B._show(r["error_no_change"], u, True),
                B._show(r["error_trend"], u, True),
                " / ".join(verdicts),
            ]
        )
    return B._table(head, rows)


def verdict_table(data: dict) -> str:
    x = data["verdict"]
    names = {"known_in_2006": "Known in 2006", "what_happened": "What happened"}
    asked = f"better than no change on {AGAINST_NO_CHANGE} of 13, "
    asked += f"not worse than the trend on {AGAINST_TREND} of 9"
    rows = [
        [
            f"Naive forecasts, « {names[v]} »",
            asked,
            f"{y['better_than_no_change']} of 13, {y['at_least_as_good_as_trend']} of 9",
            "yes" if y["met"] else "**no**",
        ]
        for v, y in x["against_naive"].items()
    ]
    for item, y in x["errors"].items():
        points = ITEMS[item].share
        show = (lambda e: f"{e:.1f} point") if points else (lambda e: f"{100 * e:.1f} %")
        about = "" if y["counts"] else " (for information)"
        sign = "+" if y["error"] >= 0 else "-"
        rows.append(
            [
                f"{ITEMS[item].label}{about}",
                f"within {show(y['allowed'])}",
                sign + show(abs(y["error"])),
                "yes" if y["met"] else "**no**",
            ]
        )
    rows.append(
        [
            "**Whole test**",
            f"both runs, and {WITHIN} of the 6 tolerances",
            f"{x['errors_within']} of 6 tolerances",
            "**passed**" if x["passed"] else "**failed**",
        ]
    )
    return B._table(("", "Asked before the run", "Got", "Met?"), rows)


def after_table(first: dict, now: dict) -> str:
    """Errors of the first run and with the present rules, run ``what_happened``."""
    v = "what_happened"
    head = ("", "Published 2015", "Error: first run", "Error: present rules", "Error: no change")
    rows = []
    for r, q in zip(first["items"], now["items"], strict=True):
        u = r["unit"]
        errors = (r[v]["error"], q[v]["error"], r["error_no_change"])
        name = B._label(r["item"]) + (" (blind)" if r["blind"] else "")
        rows.append([name, B._show(r["observed"], u), *(B._show(x, u, True) for x in errors)])
    return B._table(head, rows)


def tables(data: dict, now: dict) -> dict[str, str]:
    out = {"verdict": verdict_table(data), "after": after_table(data, now)}
    for v in VARIANTS:
        out[f"{v}_blind"] = variant_table(data, v, True)
        out[f"{v}_not_blind"] = variant_table(data, v, False)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--draws", type=int, default=10)
    parser.add_argument("--tables-only", action="store_true")
    args = parser.parse_args()
    out, doc = B.DOCS / "blind-test-after.json", B.DOCS / "BLIND_TEST.md"
    if not args.tables_only:
        out.write_text(json.dumps(report(args.draws), indent=1) + "\n", "utf-8")
    first = json.loads((B.DOCS / "blind-test.json").read_text("utf-8"))
    now = json.loads(out.read_text("utf-8"))
    print(verdict_table(now))
    found = tables(first, now)
    print(found["after"])
    doc.write_text(B.put_tables(doc.read_text("utf-8"), found), "utf-8")


if __name__ == "__main__":
    main()
