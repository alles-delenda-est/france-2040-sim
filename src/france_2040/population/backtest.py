"""Backtest: start in 2015, run the yearly rules to 2023 and compare with what happened.

    python -m france_2040.population.backtest [--draws 10] [--out docs/backtest.json]
    python -m france_2040.population.backtest --tables-only   # rewrite the tables of docs/BACKTEST.md

The rules are those of ``dynamics.py``, unchanged. Only their inputs are replaced, for the time of the
run, by those of 2015 (``world_of_2015``): start population, law on retirement by generation, projections of the
labour force and of unemployment published by June 2015. Two variants:

- ``known_in_2015``: deaths, births and migration as someone could extend them in January 2015;
- ``observed_flows``: death rates, fertility and net arrivals as they turned out. What remains is
  the error of the rules. Jobs follow the paths known in 2015 here too: giving the observed employment rates to the
  model would test nothing.

Several rules were corrected after a first run of this test (``docs/backtest-before.json``). The test is
therefore no longer blind.

See docs/BACKTEST.md. ``import_backtest.py`` builds the data file from published tables.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, replace
from importlib import resources
from pathlib import Path

import numpy as np

from france_2040.adapters import PublishedTablesAdapter

from . import dynamics as D
from . import households as H
from . import living as L
from . import retirement as R
from . import tables as T
from . import work_path as W
from .strata import rank

START, END, PAST = 2015, 2023, 2010
VARIANTS = ("known_in_2015", "observed_flows")
# As the first one, but unemployment does not fall: the COR tested a rate kept at 10 % in June 2015
NO_FALL = "unemployment_stays"
JOB_ITEMS = ("in_work", "job_15_24", "job_25_49", "job_50_64", "job_60_64")
DATA: dict = json.loads(
    (resources.files("france_2040") / "data" / "backtest-2015.json").read_text("utf-8")
)

# --- figures typed in -------------------------------------------------------------------------------

# Employment rate (%) at 50-54, 55-59, 60-64, 65-69, 70-74 (Eurostat, lfsa_ergan, read 27 December 2026).
# The 2015 values come before the revision of the survey: Insee's revised series is 1.1 points
# higher at 50-64 (60.6 for 59.5), added here to the first three groups.
EUROSTAT_2015 = (79.5, 68.9, 27.7, 5.9, 2.3)
EUROSTAT_REVISION = 1.1
EUROSTAT_60_64 = {"2010": 17.8 + 1.0, "2015": 27.7 + EUROSTAT_REVISION, "2023": 38.9}
# Activity rate less employment rate, 2015 (Insee, Tableaux de l'économie française 2017, 2569336, less
# Eurostat): 15-24, 25-49, 50-64; the split at 55 and over is assumed
UNEMPLOYED_2015 = (9.4, 8.8, 4.7, 4.7, 2.0, 0.3, 0.0)
# Owners (%) by age, housing survey 2013 (Insee, 3197283): 25-29, 30-39 and "about 70" from 60 are
# read; the others are those of 2020. All are then scaled to the share of owners in 2015.
OWNERS_2013 = (7.1, 20.3, 46.2, 57.1, 64.2, 70.0, 70.0, 70.0)
# Yearly pay of employees, euros: first decile, median, ninth decile (Insee, 3646128 for 2015 and
# 8733097 for 2023), and mean of both years in 2023 euros (8733097), which gives the change in prices
PAY = {"2015": (2_470.0, 18_370.0, 37_160.0), "2023": (3_470.0, 22_270.0, 44_590.0)}
MEAN_PAY_2015 = (20_540.0, 24_161.0)  # in 2015 euros, in 2023 euros
# The law known in January 2015 (2010 reform sped up in 2011, 2012 decree on long careers, 2014 law), by generation.
# It held until 2023. Legal age: 1951 and later rise by 4 then 5 months. Quarters required: table of the
# 2014 law. Not modelled: 65 to 66 years and 7 months, not 67, for a full pension without penalty before
# the generation of 1955. ``retirement`` counts its quarters from the first value, that of 1960.
_LAW_OF_2015 = (  # generation, legal age, quarters
    *((1900, 60.0, 167.0), (1948, 60.0, 160.0), (1949, 60.0, 161.0), (1950, 60.0, 162.0)),
    *((1951, 60 + 1 / 6, 163.0), (1952, 60.75, 164.0), (1953, 61 + 1 / 6, 165.0)),
    *((1954, 61 + 7 / 12, 165.0), (1955, 62.0, 166.0), (1957, 62.0, 166.0), (1958, 62.0, 167.0)),
    *((1960, 62.0, 167.0), (1961, 62.0, 168.0), (1963, 62.0, 168.0), (1964, 62.0, 169.0)),
)
GENERATIONS, LEGAL, QUARTERS = (np.array(x) for x in zip(*_LAW_OF_2015, strict=True))

# Jobs as projected in 2015. Labour force: Insee Première n° 1345 (April 2011), workbook ip1345.xls. Sheet
# "graphique 3": activity rates (%) by five-year age group from 15 to 59, in 2010 and projected for 2060. Sheet
# "graphique 2": rate at 15-69 projected for 2015, 2020, 2023 and 2060, which gives the pace.
ACTIVITY_WOMEN = np.array(
    [
        [12.3, 58.0, 82.2, 81.9, 84.7, 85.8, 86.2, 81.2, 61.2],
        [12.7, 58.6, 82.0, 81.5, 84.1, 85.5, 91.9, 88.2, 76.9],
    ]
)
ACTIVITY_MEN = np.array(
    [
        [19.6, 66.1, 93.2, 95.6, 95.3, 95.3, 94.3, 91.4, 68.9],
        [19.4, 69.4, 93.1, 95.9, 95.8, 95.4, 93.2, 90.1, 80.3],
    ]
)
ACTIVITY_15_69 = {2015: 66.3, 2020: 67.7, 2023: 68.4, 2060: 69.7}
OLD_2060 = (13.0 + 18.1) / 2.0  # 65-69, both sexes
# Reached in 2015 (Eurostat, lfsa_argan): women and men at 55-59, both at 65-69
ACTIVITY_55_59_2015 = (70.9 + EUROSTAT_REVISION, 78.5 + EUROSTAT_REVISION)
ACTIVITY_65_69_2015 = (4.9 + 7.5) / 2.0
# COR, annual report of June 2015, section 1.2 and figure 1.10: 10.1 % at the end of 2014, 7 % reached in 2025 in
# the middle scenario (C). The path between the two is only drawn: a straight line is assumed.
UNEMPLOYMENT_YEARS, UNEMPLOYMENT = (2015, 2025), (10.1, 7.0)

OLDEST = T.OLDEST
AGE_STARTS = np.arange(0, 85, 5)  # five-year groups of the census, the last is 80 and over


def _both(name: str, year: int) -> np.ndarray:
    return np.asarray(DATA[f"{name}_women"][str(year)], float) + DATA[f"{name}_men"][str(year)]


def _pension_shares_2022() -> tuple[np.ndarray, np.ndarray]:
    """Ages 50 to 90, and the share of each with a pension of its own at the end of 2022 (DREES)."""
    ages = np.arange(50, 91)
    n = DATA["pensioners_by_age_2022_thousands"]
    return ages, np.array([n[str(a)] for a in ages]) * 1000.0 / _both("population", END)[ages]


def retired_share_2015() -> tuple[np.ndarray, float, float]:
    """Share with a pension of their own at 60 to 70 on 1 January 2015, how many years earlier than
    at the end of 2022 people had left, and pensioners under 60 (thousands).

    DREES's open files give pensioners by age for the end of 2022, not of 2014. The profile of 2022 is
    moved by the number of years that gives the published total of 2014."""
    ages, share = _pension_shares_2022()
    people, old = _both("population", START), np.arange(50, OLDEST + 1)

    def at(age: np.ndarray, shift: float) -> np.ndarray:
        # The move fades out from 67 to 70: later, the share no longer depends on the law
        return np.interp(age + shift * np.clip((70.0 - age) / 3.0, 0.0, 1.0), ages, share)

    goal = DATA["pensioners_thousands_31_december"]["2014"] * 1000.0
    lo, hi = -2.0, 5.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if np.sum(at(old, mid) * people[old]) < goal else (lo, mid)
    shift = 0.5 * (lo + hi)
    young = float(np.sum(at(old[:10], shift) * people[50:60])) / 1000.0
    return np.maximum.accumulate(at(np.arange(60, 71), shift)), shift, young


# --- the inputs of 2015 -----------------------------------------------------------------------------


def _children_2015() -> np.ndarray:
    then = DATA["children_at_home_thousands"]
    w = (START - 2012) / 5.0
    return 1000.0 * ((1 - w) * np.asarray(then["2012"]) + w * np.asarray(then["2017"]))


def _families_with_minor(
    then: dict[str, list[int]],
) -> tuple[dict[str, float], dict[str, tuple[float, ...]]]:
    """Families with a child under 18 (thousands) and their split by number of children at home: the
    families of each size in the census of the time, times the share of them that have a child under 18
    in the model of 2026. A calculation: no table for 2015 was found."""
    since = T.children_at_home_2026()[:3].sum() / (T.MINORS_2022 * 1000.0)
    now = T.INSEE["families_2023_by_children_under_25"]
    totals, sizes = {}, {}
    for kind, key in (("couple", "couple_with_children"), ("single_parent", "single_parent")):
        with_minor = T.FAMILIES_WITH_MINOR[kind] * since * np.array(T.SIZE_WITH_MINOR[kind])
        share = with_minor * 1000.0 / (T.mix_of_children(key) * now[key][5])
        older, *n = then[key][:5]
        families = share * np.array([older + n[0], *n[1:]]) / 1000.0
        totals[kind] = float(families.sum())
        sizes[kind] = tuple(families / families.sum())
    return totals, sizes


def _jobs_known_in_2015(unemployment: tuple[float, float] = UNEMPLOYMENT) -> dict[str, object]:
    """``work_path`` with the projections of 2015 instead of those of 2026.

    Under 55, one fiftieth a year of the change projected from 2010 to 2060. At 55-59 and 65-69, where
    half of the way had been covered in five years, from the level of 2015 to that of 2060, at
    the pace of the rate projected for all people of 15-69."""
    years = (2015, 2020, 2023)
    a = ACTIVITY_15_69
    pace = np.array([(a[y] - a[2015]) / (a[2060] - a[2015]) for y in years])

    def table(rates: np.ndarray, at_55_59: float) -> np.ndarray:
        out = rates[0] + np.outer((np.array(years) - 2015) / 50.0, rates[1] - rates[0])
        out[:, -1] = at_55_59 + pace * (rates[1, -1] - at_55_59)
        return out

    return {
        "BASE_YEAR": START,
        "_YEARS": years,
        "WOMEN": table(ACTIVITY_WOMEN, ACTIVITY_55_59_2015[0]),
        "MEN": table(ACTIVITY_MEN, ACTIVITY_55_59_2015[1]),
        "OLD": ACTIVITY_65_69_2015 + pace * (OLD_2060 - ACTIVITY_65_69_2015),
        "UNEMPLOYMENT_YEARS": UNEMPLOYMENT_YEARS,
        "UNEMPLOYMENT": dict.fromkeys(("central", "low", "high"), unemployment),
    }


def _place(people: dict[str, list[int]], children: np.ndarray) -> dict[str, np.ndarray]:
    """People by place in the household in a census, as ``T.people_by_place_2026``."""
    out = {k: np.asarray(v, float) for k, v in people.items()}
    out["child"][0] = children[3] - out["child"][1]
    out["child"][2:5] *= children[4] / out["child"][2:5].sum()
    out["child"][5:] *= children[5] / out["child"][5:].sum()
    return out


def _extended_deaths(
    published: dict[str, list[float]], start: int, end: int
) -> dict[str, list[float]]:
    """Death rates for ``start`` to ``end`` - 1 from those of the ten years before: log-linear trend by
    ten-year group of age, applied to the average age profile of the last three years."""
    years = np.arange(start - 10, start)
    rates = np.array([published[str(y)] for y in years])
    group = np.minimum(np.arange(rates.shape[1]) // 10, 9)
    out = {}
    slope = np.array(
        [np.polyfit(years, np.log(rates[:, group == g].mean(axis=1)), 1)[0] for g in range(10)]
    )
    for y in range(start, end):
        ahead = y - years[-3:].mean()
        out[str(y)] = (rates[-3:].mean(axis=0) * np.exp(slope[group] * ahead)).tolist()
    return out


def _flows(variant: str) -> dict:
    """Death rates, fertility and net arrivals by age for each year from 2015 to 2022."""
    years = [str(y) for y in range(START, END)]
    if variant == "observed_flows":
        return {
            "deaths_women": {y: DATA["deaths_per_100000_women"][y] for y in years},
            "deaths_men": {y: DATA["deaths_per_100000_men"][y] for y in years},
            "births": {y: DATA["births_per_10000_women_15_50"][y] for y in years},
            "arrivals": {y: _both("net_arrivals", int(y)).tolist() for y in years},
        }
    if variant not in ("known_in_2015", NO_FALL):
        raise ValueError(f"unknown variant {variant!r}")
    # 2013 is left out: Mayotte enters the population of France that year
    arrivals = np.mean([_both("net_arrivals", y) for y in (2010, 2011, 2012, 2014)], axis=0)
    return {
        "deaths_women": _extended_deaths(DATA["deaths_per_100000_women"], START, END),
        "deaths_men": _extended_deaths(DATA["deaths_per_100000_men"], START, END),
        "births": {y: DATA["births_per_10000_women_15_50"]["2014"] for y in years},
        "arrivals": {y: arrivals.tolist() for y in years},
    }


def _amounts() -> tuple[float, float]:
    """Earnings and pensions of 2015 relative to 2023 (tax returns). The model's amounts of 2026
    are multiplied by them: only their proportions matter here, not their level."""
    then, now = DATA["tax_units"]["2015"], DATA["tax_units"]["2023"]
    return tuple(then[k] / now[k] for k in ("wages_meur", "pensions_meur"))


def _adapter(ratio: float) -> type[PublishedTablesAdapter]:
    """The totals of 2026, all amounts multiplied by ``ratio``."""

    class Adapter(PublishedTablesAdapter):
        def load_tables(self):
            tables = super().load_tables()
            same = (
                "menages_total",
                "salaires_part_top_0_1",
                "revenus_capital_part_top_0_1",
                "foyers_ifi",
            )
            goal = {
                k: v if k in same or "part_" in k else v * ratio
                for k, v in tables.macro_targets_2026.items()
            }
            return replace(tables, macro_targets_2026=goal)

    return Adapter


@contextmanager
def _swapped(*changes: tuple[object, dict[str, object]]) -> Iterator[None]:
    before = [(m, {k: getattr(m, k) for k in new}) for m, new in changes]
    caches = (D.death_rates, D._death_ratios, H._wage_parameters, R._factor_mean)
    try:
        for module, new in changes:
            for k, v in new.items():
                setattr(module, k, v)
        for f in caches:
            f.cache_clear()
        yield
    finally:
        for module, old in before:
            for k, v in old.items():
                setattr(module, k, v)
        for f in caches:
            f.cache_clear()


@contextmanager
def world_of_2015(variant: str) -> Iterator[dict[str, list[float]]]:
    """Give the model the inputs of 2015 instead of those of 2026. No rule changes. Yields net
    arrivals by year, to be put in ``T.INSEE["net_migration"]``."""
    # Calculated once, from the censuses of 2010 and 2015, before the tables are replaced
    L.yearly_chances("women"), L.yearly_chances("men"), L.yearly_chances(), L._daughters()
    flows = _flows(variant)
    census = {k: np.asarray(v[:-1], float) for k, v in DATA["households_2015_by_age"].items()}
    pay, pensions = _amounts()
    retired, _, _ = retired_share_2015()
    job = np.array(EUROSTAT_2015) + EUROSTAT_REVISION * np.array([1, 1, 1, 0, 0])
    rate = DATA["employment_rate_pct"]["2015"]
    families, sizes = _families_with_minor(DATA["families_2015_by_children_under_25"])
    insee = T.INSEE | {
        "population_women": {str(START): DATA["population_women"][str(START)]},
        "population_men": {str(START): DATA["population_men"][str(START)]},
        "deaths_per_100000_women": flows["deaths_women"],
        "deaths_per_100000_men": flows["deaths_men"],
        "births_per_10000_women_15_50": flows["births"],
        "net_migration": flows["arrivals"][str(START)],
        "families_2023_by_children_under_25": DATA["families_2015_by_children_under_25"],
    }
    new = {
        "retired_by_age": retired,
        "employment_pct": (rate["15_24"], rate["25_49"], *job[:4], 1.5),
        "unemployed_pct": UNEMPLOYED_2015,
        "employment_gap_men_women": (rate["men_15_64"] - rate["women_15_64"],),
        "owners_pct": _owners_by_age(OWNERS_2013, DATA["owners_pct"]["2015"], census["all"]),
        "wealth_net_eur": T.value("wealth_net_eur") * pay,
    }
    tables = T.TABLES | {
        k: T.Table(np.asarray(v, float), "backtest", "inputs of 2015, docs/BACKTEST.md")
        for k, v in new.items()
    }
    in_tables = {
        "INSEE": insee,
        "TABLES": tables,
        "households_2026": lambda: census,
        "children_at_home_2026": _children_2015,
        "people_by_place_2026": lambda: _place(T.INSEE["people_2015_by_place"], _children_2015()),
        "people_by_sex_and_place_2026": lambda: {
            sex: {k: np.asarray(v, float) for k, v in T.INSEE[f"{sex}_2015_by_place"].items()}
            for sex in ("women", "men")
        },
        # Published for 2018, with its change a year
        "COUPLES_FROM_85": 0.321 - 3 * 0.0023,
        "FAMILIES_WITH_MINOR": families,
        "SIZE_WITH_MINOR": sizes,
        "MINORS_2022": _children_2015()[:3].sum() / 1000.0,
        "WAGE_MEDIAN_TO_D1": PAY["2015"][1] / PAY["2015"][0],
        "PENSIONS_DESCRIBED_MD": T.PENSIONS_DESCRIBED_MD * pensions,
        "PENSIONERS_DESCRIBED": T.PENSIONERS_DESCRIBED
        * DATA["pensioners_thousands_31_december"]["2014"]
        * 1000.0
        / T.PENSIONERS_IN_FRANCE,
    }
    in_households = {
        "START_YEAR": START,
        "PublishedTablesAdapter": _adapter(pay),
        "SURVIVOR_PENSION_EUR": H.SURVIVOR_PENSION_EUR * pensions,
        # In proportion to jobseekers at 25-49
        "UNEMPLOYMENT_BENEFITS_MD": H.UNEMPLOYMENT_BENEFITS_MD
        * pay
        * UNEMPLOYED_2015[1]
        / T.value("unemployed_pct")[1],
        "JOB_RATE_NOT_RETIRED_60_PLUS": job[2] / 100.0 / float(np.mean(1.0 - retired[:5])),
    }
    law = {"_GENERATIONS": GENERATIONS, "_LEGAL": LEGAL, "_QUARTERS": QUARTERS}
    law |= {"_LONG": np.minimum(LEGAL, 60.0), "START_YEAR": START}
    with _swapped(
        (T, in_tables),
        (H, in_households),
        (D, {"START_YEAR": START}),
        (R, law),
        (W, _jobs_known_in_2015((10.1, 10.1) if variant == NO_FALL else UNEMPLOYMENT)),
    ):
        yield flows["arrivals"]


def _owners_by_age(survey: Sequence[float], goal_pct: float, households: np.ndarray) -> np.ndarray:
    """Owners by age in a ``survey``, times one number, so that they are as many as published."""
    # Census groups (under 20, 20-24, 25-39, 40-54, 55-64, 65-79, 80 and over) by mean of the survey's
    o = np.array(survey)
    mean = np.array([o[0], o[0], (o[1] + 2 * o[2]) / 3, (2 * o[3] + o[4]) / 3])
    mean = np.append(mean, [(o[4] + o[5]) / 2, (o[5] + 2 * o[6]) / 3, o[7]])
    now = float(np.average(mean, weights=households))
    return o * goal_pct / now


# --- measures ---------------------------------------------------------------------------------------

LIVING = ("child", "couple_no_child", "couple_child", "lone_parent", "other", "alone")


def ways_of_living(pop: H.Population) -> dict[str, np.ndarray]:
    """People by way of living and five-year age group, as in the census."""
    couple = pop.has_partner & ~pop.unrelated.astype(bool)
    kids = pop.n_children > 0
    kinds = {
        "couple_no_child": couple & ~kids,
        "couple_child": couple & kids,
        "lone_parent": ~pop.has_partner & kids,
        "other": pop.unrelated.astype(bool),
        "alone": ~pop.has_partner & ~kids,
    }

    def count(age: np.ndarray, w: np.ndarray) -> np.ndarray:
        m = age >= 0
        return np.bincount(np.minimum(age[m] // 5, 16), w[m], 17)

    out = {
        k: count(pop.age_a[m], pop.weight[m]) + count(pop.age_b[m], pop.weight[m])
        for k, m in kinds.items()
    }
    out["child"] = count(pop.children.ravel(), np.repeat(pop.weight, pop.children.shape[1]))
    return out


def _from_ways_of_living(x: dict[str, np.ndarray]) -> dict[str, float]:
    """Items of the comparison that come from this table, for the model and for the census alike."""
    everyone = sum(x[k] for k in LIVING)
    n = everyone.sum()

    def ages(a: np.ndarray, lo: int, hi: int = 200) -> float:
        return float(a[(lo <= AGE_STARTS) & (hi > AGE_STARTS)].sum())

    return {
        "people": n,
        "under_20": 100 * ages(everyone, 0, 20) / n,
        "aged_65": 100 * ages(everyone, 65) / n,
        "aged_75": 100 * ages(everyone, 75) / n,
        "aged_80": 100 * ages(everyone, 80) / n,
        "alone": float(x["alone"].sum()),
        "alone_under_40": ages(x["alone"], 0, 40),
        "alone_40_64": ages(x["alone"], 40, 65),
        "alone_65_79": ages(x["alone"], 65, 80),
        "alone_80": ages(x["alone"], 80),
        "couples_no_child": float(x["couple_no_child"].sum()) / 2.0,
        "couples_child": float(x["couple_child"].sum()) / 2.0,
        "single_parents": float(x["lone_parent"].sum()),
        "at_parents_20_24": 100 * ages(x["child"], 20, 25) / ages(everyone, 20, 25),
        "at_parents_25_34": 100 * ages(x["child"], 25, 35) / ages(everyone, 25, 35),
    }


def _at_work(pop: H.Population) -> dict[str, float]:
    """People at work at a given date: months worked over twelve; young adults at their parents' by
    the chance they are given."""
    draw, kids = H._child_draw(pop), pop.children
    rate = H.child_job_rate(kids, W.jobseekers_ratio(pop.year))
    age = np.concatenate([pop.age_a, pop.age_b, kids.ravel()])
    works = np.concatenate([pop.months_a / 12.0, pop.months_b / 12.0, (draw < rate).ravel()])
    w = np.concatenate([pop.weight, pop.weight, np.repeat(pop.weight, kids.shape[1])])

    def share(lo: int, hi: int) -> float:
        m = (age >= lo) & (age < hi)
        return 100.0 * float(np.sum(w[m] * works[m]) / np.sum(w[m]))

    m = age >= 15
    return {
        "in_work": float(np.sum(w[m] * works[m])),
        "job_15_24": share(15, 25),
        "job_25_49": share(25, 50),
        "job_50_64": share(50, 65),
        "job_60_64": share(60, 65),
    }


def _taxed_shares(pop: H.Population) -> dict[str, float]:
    """Share of all reference income received by the tax units with the highest one, as many units as
    1 % (10 %) of households: the number of tax units with no income changed after 2020."""
    split = (pop.unmarried.astype(bool) | pop.unrelated.astype(bool)) & pop.has_partner
    capital = pop.capital_income + pop.rents
    grown = pop.children >= 18
    per_wage = PublishedTablesAdapter().load_tables().macro_targets_2026
    gross = per_wage["salaires_bruts_meur"] / per_wage["salaires_declares_meur"]

    def taxed(s: str) -> np.ndarray:
        pension, jobless = getattr(pop, f"pension_{s}"), getattr(pop, f"jobless_{s}")
        return 0.9 * (getattr(pop, f"wage_{s}") / gross + pension + jobless)

    a, b = taxed("a"), taxed("b")
    income = np.concatenate(
        [
            (a + b + capital)[~split],
            (a + capital / 2.0)[split],
            (b + capital / 2.0)[split],
            0.9 * pop.wage_children[grown] / gross,
        ]
    )
    kids = np.repeat(pop.weight[:, None], pop.children.shape[1], axis=1)[grown]
    w = np.concatenate([pop.weight[~split], pop.weight[split], pop.weight[split], kids])
    order = np.argsort(-income)
    units, money = np.cumsum(w[order]), np.cumsum((w * income)[order])
    n = pop.weight.sum()
    return {f"top_{p}": 100.0 * np.interp(p / 100.0 * n, units, money) / money[-1] for p in (10, 1)}


def _published_shares(units: dict, households: float) -> dict[str, float]:
    """The same from the tax tables: the amount above a bracket is a power of the number of units
    between two edges (Pareto), and beyond the last edge of 2010 with the last two."""
    table = np.array(units["units_and_income_meur_above"])
    n, money = np.log(table[:, 1]), np.log(table[:, 2])
    out = {}
    for p in (10, 1):
        x = np.log(p / 100.0 * households)
        k = int(np.clip(np.searchsorted(n, x), 1, n.size - 1))
        y = money[k - 1] + (money[k] - money[k - 1]) * (x - n[k - 1]) / (n[k] - n[k - 1])
        out[f"top_{p}"] = 100.0 * float(np.exp(y)) / units["total"][1]
    return out


def measure(pop: H.Population) -> dict[str, float]:
    """The items compared, in the simulated population."""
    out = _from_ways_of_living(ways_of_living(pop)) | _at_work(pop) | _taxed_shares(pop)
    out["households"] = float(pop.weight.sum())
    out["people_per_household"] = out["people"] / out["households"]
    out["sharers"] = pop.total(pop.unrelated)
    out["pensioners"] = pop.total(
        pop.retired_a * (pop.age_a >= 60) + 1.0 * pop.retired_b * (pop.age_b >= 60)
    )
    out["owners"] = 100.0 * float(np.average(pop.owner, weights=pop.weight))
    pay = np.concatenate([pop.wage_a, pop.wage_b, pop.wage_children.ravel()])
    w = np.concatenate([pop.weight, pop.weight, np.repeat(pop.weight, pop.wage_children.shape[1])])[
        pay > 0
    ]
    pay = pay[pay > 0]
    d1, d5, d9 = np.interp((0.1, 0.5, 0.9), np.sort(r := rank(pay, w)), pay[np.argsort(r)])
    return out | {"median_pay": d5, "pay_d9_d5": d9 / d5, "pay_d5_d1": d5 / d1}


def published(year: int) -> dict[str, float | None]:
    """The same items as published. ``None``: not found for that year (2010 only)."""
    y = str(year)
    out: dict[str, float | None] = dict.fromkeys(ITEMS)
    if year == PAST:
        h = DATA["households_2010"]
        everyone = _both("population", year)
        n = everyone.sum()
        out |= {
            "people": h["people"],
            "households": sum(v for k, v in h.items() if k != "people"),
            "alone": h["alone"],
            "couples_no_child": h["couple_no_child"],
            "couples_child": h["couple_child"],
            "single_parents": h["single_parent"],
            # Whole population: used for the trend only
            "under_20": 100 * everyone[:20].sum() / n,
            "aged_65": 100 * everyone[65:].sum() / n,
            "aged_75": 100 * everyone[75:].sum() / n,
            "aged_80": 100 * everyone[80:].sum() / n,
            "sharers": h["several_people_no_family"],
        }
    else:
        living = {k: np.asarray(v, float) for k, v in DATA[f"people_{y}_by_way_of_living"].items()}
        out |= _from_ways_of_living(living)
        households = DATA[f"households_{y}_by_age"]
        out["households"] = households["all"][-1]
        out["sharers"] = households["several_people_no_family"][-1]
        d1, d5, d9 = PAY[y]
        prices = 1.0 if year == END else MEAN_PAY_2015[1] / MEAN_PAY_2015[0]
        out |= {"median_pay": d5 * prices, "pay_d9_d5": d9 / d5, "pay_d5_d1": d5 / d1}
    out["people_per_household"] = out["people"] / out["households"]
    rate = DATA["employment_rate_pct"][y]
    out |= {"in_work": DATA["people_in_work_thousands"][y] * 1000.0, "job_60_64": EUROSTAT_60_64[y]}
    out |= {
        "job_15_24": rate["15_24"],
        "job_25_49": rate["25_49"],
        "job_50_64": rate["50_64"],
        "owners": DATA["owners_pct"][y],
    }
    total = DATA["pensioners_thousands_31_december"]
    if year == END:
        by_age = DATA["pensioners_by_age_2022_thousands"]
        # Under 50: 49.8 thousand, same table
        young = 49.8 + sum(v for a, v in by_age.items() if int(a) < 60)
        out["pensioners"] = (total["2022"] - young) * 1000.0
    else:
        young = retired_share_2015()[2]
        out["pensioners"] = (total[str(year - 1)] - young) * 1000.0
    return out | _published_shares(DATA["tax_units"][str(year)], out["households"])


@dataclass(frozen=True)
class Item:
    label: str
    share: bool = False  # percentage or ratio: the simulated change is added, not multiplied
    unit: str = ""
    # Set by construction, so that the model cannot do better than "no change"
    fixed: bool = False


ITEMS: dict[str, Item] = {
    "people": Item("People in households", unit="million"),
    "households": Item("Households", unit="million"),
    "people_per_household": Item("People per household", True),
    "under_20": Item("Aged under 20", True, "%"),
    "aged_65": Item("Aged 65 and over", True, "%"),
    "aged_75": Item("Aged 75 and over", True, "%"),
    "aged_80": Item("Aged 80 and over", True, "%"),
    "alone": Item("People living alone", unit="million"),
    "alone_under_40": Item("- under 40", unit="million"),
    "alone_40_64": Item("- 40 to 64", unit="million"),
    "alone_65_79": Item("- 65 to 79", unit="million"),
    "alone_80": Item("- 80 and over", unit="million"),
    "couples_no_child": Item("Couples without a child at home", unit="million"),
    "couples_child": Item("Couples with a child at home", unit="million"),
    "single_parents": Item("Single parents", unit="million"),
    "sharers": Item("Households of people who are not a family", unit="million"),
    "at_parents_20_24": Item("Living with their parents, 20-24", True, "%"),
    "at_parents_25_34": Item("Living with their parents, 25-34", True, "%"),
    "in_work": Item("People in work", unit="million"),
    "job_15_24": Item("Employment rate, 15-24", True, "%"),
    "job_25_49": Item("Employment rate, 25-49", True, "%"),
    "job_50_64": Item("Employment rate, 50-64", True, "%"),
    "job_60_64": Item("Employment rate, 60-64", True, "%"),
    "pensioners": Item("People aged 60 and over with a pension", unit="million"),
    "owners": Item("Home owners", True, "%"),
    "median_pay": Item("Median yearly pay, 2023 euros", unit="EUR"),
    "pay_d9_d5": Item("Pay: ninth decile / median", True, fixed=True),
    "pay_d5_d1": Item("Pay: median / first decile", True, fixed=True),
    "top_10": Item("Share of taxable income, top 10 %", True, "%"),
    "top_1": Item("Share of taxable income, top 1 %", True, "%"),
}


# --- running ----------------------------------------------------------------------------------------


# A third of the usual pool: the number of simulated households drawn from it, 10,500, is the same
POOL = {"n_candidates": 2_000_000, "n_common": 200_000}


def start_population(seed: int, **size: int) -> H.Population:
    with world_of_2015(VARIANTS[0]):
        return H.build_population(seed, **(POOL | size))


def run(pop: H.Population, variant: str, seed: int) -> tuple[H.Population, dict[str, float]]:
    """The population of 2023, and births and deaths added over the eight years."""
    with world_of_2015(variant) as arrivals:
        base, homes = D.Anchors.of(pop), D.start_care_homes(pop)
        flows = {"births": 0.0, "deaths": 0.0}
        while pop.year < END:
            T.INSEE["net_migration"] = arrivals[str(pop.year)]
            pop, events = D.step_year(
                pop, base, np.random.default_rng([seed, pop.year]), homes=homes
            )
            flows["births"] += events["naissances"]
            flows["deaths"] += events["deces"] + events["deces_ehpa"]
            flows["deaths"] += events["deces_hors_menages"]
        return pop, flows


def _measure(pop: H.Population, variant: str = VARIANTS[0]) -> dict[str, float]:
    with world_of_2015(variant):
        return measure(pop)


def simulate_draws(draws: int, variants: Sequence[str] = VARIANTS, **size: int) -> dict:
    """``start`` and each variant: {item: one value per draw}."""
    out: dict = {"start": [], **{v: [] for v in variants}}
    for seed in range(1, draws + 1):
        pop = start_population(seed, **size)
        out["start"].append(_measure(pop))
        for v in variants:
            end, flows = run(pop, v, seed)
            out[v].append(_measure(end, v) | flows)
    return {k: {i: np.array([r[i] for r in rows]) for i in rows[0]} for k, rows in out.items()}


def forecast(item: str, start: np.ndarray, end: np.ndarray) -> np.ndarray:
    """What a forecaster using the model would have published: the figure observed in 2015 moved by the
    simulated change. The start population misses some targets a little; that is not an error of
    the yearly rules, and is shown on its own."""
    seen = published(START)[item]
    return seen + end - start if ITEMS[item].share else seen * end / start


def _verdict(error: float, naive: float, noise: float) -> str:
    """``noise``: standard error of the mean over the draws."""
    gain = abs(naive) - abs(error)
    return "better" if gain > 2 * noise else "worse" if gain < -2 * noise else "same"


def compare(results: dict) -> list[dict]:
    then, now, past = published(START), published(END), published(PAST)
    rows = []
    for item, about in ITEMS.items():
        row: dict = {"item": item, "label": about.label, "unit": about.unit, "fixed": about.fixed}
        row |= {"start": then[item], "start_in_model": float(results["start"][item].mean())}
        row |= {"observed": now[item], "error_no_change": then[item] - now[item]}
        if past[item] is None:
            row["trend"] = row["error_trend"] = None
        else:
            slope = (then[item] - past[item]) / (START - PAST)
            row["trend"] = then[item] + slope * (END - START)
            row["error_trend"] = row["trend"] - now[item]
        for v in VARIANTS:
            x = forecast(item, results["start"][item], results[v][item])
            error, spread = float(x.mean() - now[item]), float(x.std(ddof=1))
            noise = spread / np.sqrt(x.size)
            row[v] = {
                "model": float(x.mean()),
                "error": error,
                "spread_of_one_draw": spread,
                "against_no_change": _verdict(error, row["error_no_change"], noise),
            }
            # Without the correction for the start: what the simulated population shows
            raw = float(results[v][item].mean() - now[item])
            row[v]["error_uncorrected"] = raw
            if row["error_trend"] is not None:
                row[v]["against_trend"] = _verdict(error, row["error_trend"], noise)
        rows.append(row)
    return rows


def _rounded(x):
    if isinstance(x, dict):
        return {k: _rounded(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_rounded(v) for v in x]
    return float(f"{x:.5g}") if isinstance(x, (float, np.floating)) else x


def report(draws: int) -> dict:
    results = simulate_draws(draws, (*VARIANTS, NO_FALL))
    share, shift, young = retired_share_2015()
    seen = {k: sum(DATA[k].values()) for k in ("births", "deaths")}
    return _rounded(
        {
            "from": START,
            "to": END,
            "draws": draws,
            "items": compare(results),
            "error_if_unemployment_had_stayed": {
                i: float(forecast(i, results["start"][i], results[NO_FALL][i]).mean())
                - published(END)[i]
                for i in JOB_ITEMS
            },
            "flows_2015_2022": {
                k: {"observed_whole_population": n}
                | {v: float(results[v][k].mean()) for v in VARIANTS}
                for k, n in seen.items()
            },
            "retired_share_2015_from_60": share.tolist(),
            "retired_shift_years_2014_2022": shift,
            "pensioners_under_60_thousands": young,
        }
    )


# --- the tables of docs/BACKTEST.md -----------------------------------------------------------------

DOCS = Path(__file__).resolve().parents[3] / "docs"
BEFORE: dict = json.loads((DOCS / "backtest-before.json").read_text("utf-8"))
_WORDS = {"better": "yes", "worse": "**no**", "same": "same"}


def _show(x: float | None, unit: str, sign: bool = False) -> str:
    if x is None:
        return "-"
    x = x / 1e6 if unit == "million" else x
    digits = {"EUR": 0, "%": 1}.get(unit, 2)
    return f"{x:{'+' if sign else ''},.{digits}f}"


def _label(item: str) -> str:
    about = ITEMS[item]
    return f"{about.label} ({about.unit})" if about.unit in ("million", "%") else about.label


def _table(head: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(x) + " |" for x in lines)


def variant_table(data: dict, variant: str) -> str:
    head = ("", "2015", "Before", "Now", "Observed 2023", "Error now (± one draw)")
    head = (*head, "Error: no change", "Error: trend", "Better than no change / trend?")
    rows = []
    for r in data["items"]:
        v, u, old = r[variant], r["unit"], BEFORE[variant].get(r["item"], {})
        verdicts = [_WORDS[v[k]] if k in v else "-" for k in ("against_no_change", "against_trend")]
        rows.append(
            [
                _label(r["item"]) + (" (set)" if r["fixed"] else ""),
                *(_show(x, u) for x in (r["start"], old.get("model"), v["model"], r["observed"])),
                f"{_show(v['error'], u, True)} (± {_show(v['spread_of_one_draw'], u)})",
                _show(r["error_no_change"], u, True),
                _show(r["error_trend"], u, True),
                " / ".join(verdicts),
            ]
        )
    return _table(head, rows)


def start_table(data: dict) -> str:
    """Items whose start value in the simulation is more than 2 % (or one point) from the
    published one."""
    rows = []
    for r in data["items"]:
        gap = r["start_in_model"] - r["start"]
        if (
            abs(gap) > (1.0 if r["unit"] == "%" else 0.02 * r["start"])
            and r["item"] != "median_pay"
        ):
            u = r["unit"]
            both = [_show(r[v]["error_uncorrected"], u, True) for v in VARIANTS]
            rows.append(
                [_label(r["item"]), _show(r["start"], u), _show(r["start_in_model"], u), *both]
            )
    head = ("", "Published 2015", "Simulated 2015", "Uncorrected error 2023, known in 2015")
    return _table((*head, "same, observed flows"), rows)


def score(data: dict, variant: str) -> str:
    """How many items beat each naive forecast, before the corrections and now."""
    items = [r for r in data["items"] if not r["fixed"]]
    out = []
    for when, row in (
        ("Before", lambda r: BEFORE[variant].get(r["item"], {})),
        ("Now", lambda r: r[variant]),
    ):
        parts = []
        for k, name in (("against_no_change", "no change"), ("against_trend", "the trend")):
            got = [row(r)[k] for r in items if k in row(r)]
            n = {w: got.count(w) for w in ("better", "same", "worse")}
            parts.append(
                f"against {name}, better on {n['better']}, same on {n['same']}, worse on"
                f" {n['worse']} of {len(got)}"
            )
        out.append(f"{when}: {'; '.join(parts)}.")
    # Work at 15-24 was not followed in the first run
    known = [r for r in items if r["item"] in BEFORE[variant]]
    pairs = [(abs(BEFORE[variant][r["item"]]["error"]), r) for r in known]
    noise = [2.0 * r[variant]["spread_of_one_draw"] / np.sqrt(data["draws"]) for _, r in pairs]
    change = [old - abs(r[variant]["error"]) for old, r in pairs]
    less = sum(c > e for c, e in zip(change, noise, strict=True))
    more = sum(c < -e for c, e in zip(change, noise, strict=True))
    out.append(f"The error fell on {less} items and rose on {more}.")
    return "  \n".join(out)


def tables(data: dict) -> dict[str, str]:
    out = {v: f"{score(data, v)}\n\n{variant_table(data, v)}" for v in VARIANTS}
    return out | {"start": start_table(data)}


def put_tables(text: str, tables: dict[str, str]) -> str:
    """Put the tables between their marks, ``<!-- table: NAME -->`` and ``<!-- end -->``."""
    for name, table in tables.items():
        mark = f"<!-- table: {name} -->"
        before, rest = text.split(mark)
        after = rest.split("<!-- end -->", 1)[1]
        text = f"{before}{mark}\n{table}\n<!-- end -->{after}"
    return text


def fill(text: str, data: dict) -> str:
    return put_tables(text, tables(data))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--draws", type=int, default=10)
    parser.add_argument("--out", type=Path, default=DOCS / "backtest.json")
    parser.add_argument("--tables-only", action="store_true")
    args = parser.parse_args()
    if not args.tables_only:
        text = json.dumps(report(args.draws), indent=1)
        args.out.write_text(text + "\n", "utf-8")
    data = json.loads(args.out.read_text("utf-8"))
    for name, table in tables(data).items():
        print(f"\n{name}\n{table}")
    doc = DOCS / "BACKTEST.md"
    if args.out.resolve() == DOCS / "backtest.json" and doc.exists():
        doc.write_text(fill(doc.read_text("utf-8"), data), "utf-8")


if __name__ == "__main__":
    main()
