"""Base-year household population (2026), drawn from published tables.

Steps: draw a large pool of families (type, ages, children), give each adult a job, a wage or a
pension and each household its wealth, then draw the requested number of records from each income
group. The pool over-draws people who may be rich, so the top groups are drawn from many
different households rather than from copies.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, fields, replace
from functools import lru_cache
from statistics import NormalDist

import numpy as np

from france_2040.adapters import PublishedTablesAdapter
from france_2040.config import START_YEAR
from france_2040.panel.generator import (
    _calibrate_rental_income,
    _norm_cdf,
    _norm_ppf,
    _split_real_estate_and_financial_wealth,
)

from . import tables as T
from . import work_path as W
from .strata import DEFAULT_STRATA, IncomeStratum, check_strata, rank, restratify

MAX_CHILDREN = 5
NONE = -1  # age of a partner or child who does not exist

# How strongly traits go together (correlations). Provisional: no French table was read.
PARTNER_SKILL = 0.45
PARENT_CHILD_SKILL = 0.45
SKILL_IN_WAGE = 0.80  # the rest of the wage rank is luck and job history
# Income and wealth, two settings, each on published joint figures (docs/HOUSEHOLD_POPULATION.md):
# - rank of wealth against income per consumption unit, within an age group: loose for most people, closer at
#   the top. Loose, because 36, 53, 69 and 82 % of households own their home from the poorest to the richest
#   quarter by standard of living (Insee, 2015 survey); closer, because 5.3 % of households are both in the top
#   tenth by wealth and in the top tenth by standard of living (Insee, France portrait social 2025, 2021 survey).
#   One close link for everybody (0.80, 27 to 29 December 2026) left 15 % of owners in the poorest quarter
# - rank of property against wealth, among owners: 6,900 tax units are in the top 0.1 % (40,700) both by income and by
#   property, and the 40,700 with the highest income pay 15 % of the property wealth tax (National Assembly,
#   report n° 3056, 2026, p. 144: DGFiP, 2022). No value gives both here: this one lies in between
INCOME_IN_WEALTH = 0.30
MORE_AT_THE_TOP = (
    1.5  # added slope above the place below, in standard deviations (the richest quarter)
)
TOP_FROM = 0.7
# Couples' lead in the order of wealth, in standard deviations. Raised from 0.35 with the closer link at the top,
# which reduced couples in the top 0.1 % of incomes from 80 to 75 % (Insee, 2022: 82 %)
COUPLE_IN_WEALTH = 0.60
WEALTH_IN_PROPERTY = 0.60
SKILL_IN_JOB = 0.35
# Survivor's pension a year, men and women: 381 and 780 € a month at the end of 2020 for those living in France
# (DREES, Les retraités et les retraites 2025, sheet 5, table 3), raised by 15 % to 2026 as pensions were
SURVIVOR_PENSION_EUR = np.array([5_260.0, 10_760.0])
# Unemployment insurance pays 2.6 million people at any time, half of whom also work (Unédic, third
# quarter 2025). Paid here: these shares of jobseekers and of others who work part of the year: 1.9 million at
# any time in the months without work, 4.2 over the year.
# Rights run out: fewer of those out of work all year are paid (provisional).
PAID_JOBSEEKERS = 0.88
PAID_LONG_TERM = 0.35
PAID_PART_YEAR = 0.58
# Jobseekers who do not work at all in the calendar year. Those looking for a year or more are 23 %
# (Insee, 2024: 1.7 % of the labour force out of 7.4 %); shorter spells also fill a whole year.
# Provisional.
IDLE_JOBSEEKERS = 0.40
# People neither at work nor looking at a given date who work at some point in the year, share of
# their age group: many of the young (holiday and student jobs), few of the others. Provisional.
# Together with the rates above, 32 million people work in the year, as on tax returns (30.4
# million boxes for wages in 2024, plus the self-employed).
PART_YEAR_FROM_AGE = (0, 18, 20, 25, 50, 60)
PART_YEAR = (0.0, 0.30, 0.15, 0.06, 0.04, 0.0)
STUDENT_JOB_PAY = 0.12  # pay of a child at home who works part of the year, share of the mean
# Average share of the year they work, and how many of the people employed at a given date they are:
# the average over the year is the published employment rate
PART_YEAR_WORKED = (0.3, 0.3, 0.3, 0.6, 0.6, 0.6)
# How far they fall in the wage ranking: fixed part, part for months off. Among private employees of 24 to 62
# in 2019 (Insee-Dares, Emploi, chômage, revenus du travail 2024, dossier 3, table 1), 29 % worked part of the
# year. Of those who worked 1 to 4, 4 to 8 and 8 to 12 months, 75, 66 and 22 % were in the lowest fifth of yearly
# pay for two years, and 9 % of the others [calculated]. Here, everyone at work, public and self-employed
# included: 20 % work part of the year; 69, 57 and 33 % of them are in the lowest fifth, and 12 % of the others
PART_YEAR_LOSS = (0.0, 2.2)
CHILD_PAY = 0.5  # pay of a working child of 25 or more at home, share of the mean; provisional
# The same from 18 to 24: brings the mean of all under 25 near Insee's 0.41 (``T.PAY_BY_AGE``)
CHILD_PAY_UNDER_25 = 0.4
MINOR_PAY = 0.2  # the same under 18, apprentices above all; provisional
CAPITAL_NOISE = 0.8  # spread of returns between households with the same wealth; provisional
UNEMPLOYMENT_BENEFITS_MD = 37.2  # policyengine-fr, calibration_targets_fr.json, 2025


@dataclass
class Population:
    """One row per simulated household; ``*_a`` is the reference person, ``*_b`` the partner."""

    year: int
    weight: np.ndarray
    woman_a: np.ndarray
    woman_b: np.ndarray
    age_a: np.ndarray
    age_b: np.ndarray  # NONE without partner
    children: np.ndarray  # ages, shape (n, MAX_CHILDREN), NONE when empty
    unmarried: np.ndarray  # couple taxed as two units
    unrelated: np.ndarray  # two adults who are not a couple
    widowed: np.ndarray
    # Lasting traits, standard normal: skill, attachment to work, luck in pay
    skill_a: np.ndarray
    skill_b: np.ndarray
    work_a: np.ndarray
    work_b: np.ndarray
    luck_a: np.ndarray
    luck_b: np.ndarray
    retired_a: np.ndarray
    retired_b: np.ndarray
    # Yearly amounts, EUR
    wage_a: np.ndarray
    wage_b: np.ndarray
    pension_a: np.ndarray
    pension_b: np.ndarray
    wage_children: np.ndarray  # adult children living at home, shape as ``children``
    jobless_a: np.ndarray  # unemployment benefit
    jobless_b: np.ndarray
    months_a: np.ndarray  # months worked in the year
    months_b: np.ndarray
    wealth: np.ndarray
    property_share: np.ndarray  # share of wealth held in property
    land_per_property: np.ndarray
    capital_yield: np.ndarray  # taxed capital income per euro of financial wealth
    rent_yield: np.ndarray  # rent received per euro of wealth
    return_luck: np.ndarray  # lasting difference in returns (logarithm): what savings are held in
    owner: np.ndarray
    social_tenant: np.ndarray
    zone: np.ndarray  # housing-benefit zone, 1 to 3
    # Place, 0 to 1, in the order in which a generation completes its career (``retirement``)
    career_a: np.ndarray
    career_b: np.ndarray
    # Loan on the main home (``loans``): yearly payment, year of purchase and last year, NONE without a loan
    repayment: np.ndarray
    bought: np.ndarray
    loan_until: np.ndarray

    @property
    def n(self) -> int:
        return int(self.weight.size)

    @property
    def has_partner(self) -> np.ndarray:
        return self.age_b >= 0

    @property
    def n_children(self) -> np.ndarray:
        return np.sum(self.children >= 0, axis=1)

    @property
    def persons(self) -> np.ndarray:
        return 1 + self.has_partner + self.n_children

    @property
    def uc(self) -> np.ndarray:
        """Consumption units: 1, plus 0.5 for each other person aged 14 or over, 0.3 below."""
        young = np.sum((self.children >= 0) & (self.children < 14), axis=1)
        return 0.5 + 0.5 * (self.persons - young) + 0.3 * young

    @property
    def property_value(self) -> np.ndarray:
        return self.wealth * self.property_share

    @property
    def land(self) -> np.ndarray:
        return self.property_value * self.land_per_property

    @property
    def capital_income(self) -> np.ndarray:
        return self.wealth * (1.0 - self.property_share) * self.capital_yield

    @property
    def rents(self) -> np.ndarray:
        return self.wealth * self.rent_yield

    @property
    def income(self) -> np.ndarray:
        """Gross income: wages, pensions, unemployment benefit, taxed capital income, rents."""
        return (
            self.wage_a
            + self.wage_b
            + self.wage_children.sum(axis=1)
            + self.pension_a
            + self.pension_b
            + self.jobless_a
            + self.jobless_b
            + self.capital_income
            + self.rents
        )

    def total(self, x: np.ndarray) -> float:
        return float(np.sum(self.weight * x))

    def take(self, rows: np.ndarray, weight: np.ndarray | None = None) -> Population:
        new = {f.name: getattr(self, f.name)[rows].copy() for f in fields(self) if f.name != "year"}
        if weight is not None:
            new["weight"] = np.asarray(weight, dtype=np.float64).copy()
        return replace(self, **new)

    def ages_and_weights(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Every person: age, whether a woman (NaN for children), weight."""
        ages = np.concatenate([self.age_a, self.age_b, self.children.ravel()])
        women = np.concatenate(
            [self.woman_a, self.woman_b, np.full(self.children.size, np.nan)]
        ).astype(np.float64)
        w = np.concatenate([self.weight, self.weight, np.repeat(self.weight, MAX_CHILDREN)])
        m = ages >= 0
        return ages[m], women[m], w[m]


def concat(parts: Sequence[Population]) -> Population:
    new = {
        f.name: np.concatenate([getattr(p, f.name) for p in parts])
        for f in fields(Population)
        if f.name != "year"
    }
    return replace(parts[0], **new)


def living_standard_rank(pop: Population) -> np.ndarray:
    """Share of people whose gross income per consumption unit is lower. Gross income stands in
    for disposable income, which would need the tax law every year."""
    return rank(pop.income / pop.uc, pop.weight * pop.persons)


def sort_key(pop: Population) -> np.ndarray:
    """Order that keeps the mix of family types, sexes and ages when a group is redrawn."""
    kind = 10 * pop.has_partner + 2 * np.minimum(pop.n_children, 4) + pop.woman_a
    band = np.minimum(pop.age_a // 5, 19)
    return 100.0 * kind + 5.0 * band + 4.5 * rank(pop.income, pop.weight)


def much_property(pop: Population) -> np.ndarray:
    """1, 2 or 3 for the 1, 0.1 and 0.01 % of households with the most property, 0 for the others: they
    get records of their own (``restratify``)."""
    return np.searchsorted(
        (0.99, 0.999, 0.9999), rank(pop.property_value, pop.weight), side="right"
    )


# --- wages, pensions, wealth ---------------------------------------------------------------------


def _wage_curve(p: np.ndarray, bend: float) -> np.ndarray:
    """Relative to the median. ``bend`` spreads pay further apart between the median and the 99th
    percentile, the ninth decile staying at Insee's distance from the median."""
    alpha = 1.0 / (1.0 - np.log(T.WAGE_SHARE_TOP_1 / T.WAGE_SHARE_TOP_0_1) / np.log(10.0))
    # Nobody at work earns less than the 2nd percentile, about 2 % of the median
    z = _norm_ppf(np.clip(p, 0.02, 0.99))
    z9 = _norm_ppf(np.array([0.9]))[0]
    slope = np.log(T.WAGE_D9_TO_MEDIAN) / z9
    # Below the median: same slope at the median, first decile at Insee's distance
    slope0 = slope - bend * z9
    fall = (np.log(T.WAGE_MEDIAN_TO_D1) - slope0 * z9) / z9**2
    body = np.exp(np.where(z < 0.0, slope0 * z - fall * z**2, slope * z + bend * z * (z - z9)))
    return body * np.where(p > 0.99, (0.01 / np.maximum(1.0 - p, 1e-9)) ** (1.0 / alpha), 1.0)


@lru_cache(maxsize=1)
def _wage_parameters() -> tuple[float, float]:
    """Bend that gives the top 1 % Insee's share, and the mean of the curve."""
    # Fine grid, finer still near the top
    edges = np.concatenate([np.linspace(0.0, 0.99, 20_001), 1.0 - np.geomspace(0.01, 1e-9, 4_001)])
    mid, width = 0.5 * (edges[1:] + edges[:-1]), np.diff(edges)
    lo, hi = -0.1, 0.5
    for _ in range(50):
        bend = 0.5 * (lo + hi)
        mass = _wage_curve(mid, bend) * width
        lo, hi = (
            (bend, hi) if mass[mid > 0.99].sum() / mass.sum() < T.WAGE_SHARE_TOP_1 else (lo, bend)
        )
    return bend, float(mass.sum())


def wage_shape(p: np.ndarray) -> np.ndarray:
    """Wage at rank ``p`` among people in work, mean 1: Insee's first and ninth deciles relative
    to the median, then Pareto for the top 1 %, with Insee's shares for the top 1 % and 0.1 %."""
    bend, mean = _wage_parameters()
    return _wage_curve(p, bend) / mean


def wealth_at(p: np.ndarray, alpha: float) -> np.ndarray:
    """Net wealth at rank ``p``: Insee's thresholds, then Pareto above the 99th percentile."""
    probs, eur = T.value("wealth_probs"), T.value("wealth_net_eur")
    x = np.concatenate([[0.0], probs])
    y = np.concatenate([[np.log(300.0)], np.log(eur)])
    body = np.exp(np.interp(np.minimum(p, probs[-1]), x, y))
    tail = eur[-1] * ((1.0 - probs[-1]) / np.maximum(1.0 - p, 1e-9)) ** (1.0 / alpha)
    return np.where(p <= probs[-1], body, tail)


def by_age(age: np.ndarray, starts: Sequence[int], values: np.ndarray) -> np.ndarray:
    return values[np.clip(np.searchsorted(starts, age, side="right") - 1, 0, len(values) - 1)]


_JOB_AGES = (15, 25, 50, 55, 60, 65, 70)


# 44.4 % of people aged 60-64 work (Insee 2025) and about 58 % are not retired. Before 65 retired
# people do not work in this version.
JOB_RATE_NOT_RETIRED_60_PLUS = 0.77
JOBLESS_RATE_NOT_RETIRED_60_PLUS = 0.045


def employment_rate(age: np.ndarray, woman: np.ndarray) -> np.ndarray:
    gap = float(T.value("employment_gap_men_women")[0])
    base = by_age(age, _JOB_AGES, T.value("employment_pct"))
    base = base * _under_25(age, T.EMPLOYMENT_UNDER_25)
    return np.clip((base + np.where(woman, -0.5, 0.5) * gap * (age < 65)) / 100.0, 0.0, 0.99)


def _under_25(age: np.ndarray, profile: np.ndarray) -> np.ndarray:
    return np.where(np.asarray(age) < 25, by_age(age, T.UNDER_25, profile), 1.0)


def part_year_rate(age: np.ndarray) -> np.ndarray:
    return _by_part_year_age(age, PART_YEAR)


def _by_part_year_age(age: np.ndarray, values: Sequence[float]) -> np.ndarray:
    group = np.searchsorted(PART_YEAR_FROM_AGE, np.maximum(age, 0), side="right") - 1
    return np.array(values)[group]


def jobless_rate(age: np.ndarray) -> np.ndarray:
    base = by_age(age, _JOB_AGES, T.value("unemployed_pct")) / 100.0
    return base * _under_25(age, T.UNEMPLOYED_UNDER_25)


def _family_cell(pop: Population) -> np.ndarray:
    """Position in ``T.FAMILY_CELLS``, -1 without a child under 25 at home."""
    kids = (pop.children >= 0) & (pop.children < 25)
    small = np.any((pop.children >= 0) & (pop.children < 3), axis=1)
    n = np.minimum(kids.sum(axis=1), 3)
    return np.where(n > 0, 2 * (n - 1) + ~small, -1)


# Link between the work of two parents of children under 18, both 25 to 59 (correlation), and change in the work of lone
# parents of children under 25 against what the table by family says (it covers 25-49 only, in 2020, and mixes two children with three or more). Both set on
# children whose parents have no job (Insee, France portrait social 2020, labour force survey): 6.2 % of those who live
# with a couple in 2019, 35.4 % of those who live with one parent. Taken to 2025 as the share moved with employment from 2015 to
# 2019: 5.0 and 33 % [calculated]. By number of children, 12.3, 8.3 and 17.8 % in 2019: taken to 2025 in proportion, 11.4,
# 7.7 and 16.5. One, two, three children or more:
PARENTS_WORK_LINK = 0.35
LONE_PARENT_WORK_SHIFT = (-0.05, 0.03, -0.17)


def _work_within_family(pop: Population, side: str) -> np.ndarray:
    """Attachment to work compared with people in the same family situation, at 25-59.

    Insee's rates by family already hold the effect of diploma, and parents of large families
    have lower diplomas here: without this, it would count twice."""
    age, woman = getattr(pop, f"age_{side}"), getattr(pop, f"woman_{side}").astype(bool)
    work = getattr(pop, f"work_{side}").copy()
    couple = pop.has_partner & ~pop.unrelated.astype(bool)
    group = 100 * woman + 10 * couple + _family_cell(pop) + 1
    adult = (age >= 25) & (age < 60)
    for g in np.unique(group[adult]):
        m = adult & (group == g)
        work[m] -= np.average(work[m], weights=pop.weight[m])
    if side == "b":
        # Parents of children under 18: out of work together more often than by chance
        linked = couple & adult & (_pay_group(pop) > 0)
        other = _work_within_family(pop, "a")[linked]
        work[linked] = (
            PARENTS_WORK_LINK * other + np.sqrt(1.0 - PARENTS_WORK_LINK**2) * work[linked]
        )
    return work


def _pay_group(pop: Population) -> np.ndarray:
    """Children under 18 at home: 0, 1, 2, 3 or more."""
    return np.minimum(np.sum((pop.children >= 0) & (pop.children < 18), axis=1), 3)


def family_work(
    pop: Population, age: np.ndarray, woman: np.ndarray, exists: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Effect of family on the chance of a job (shift) and on that of looking for one (ratio).

    Zero on average for each sex at 25-49 and at 50-59, so that Insee's rates by age and sex
    stay. Under 25 (few parents) it is not centred."""
    couple = pop.has_partner & ~pop.unrelated.astype(bool)
    cell = _family_cell(pop)
    job, look = np.empty(pop.n), np.empty(pop.n)

    def rates(active: float, jobless: float) -> tuple[float, float]:
        return active * (1.0 - jobless / 100.0) / 100.0, active * jobless / 1e4

    for sex, is_sex in (("woman", woman), ("man", ~woman)):
        job0, look0 = rates(*T.WORK_ALL[sex])
        alone = (T.ALONE_WOMAN if sex == "woman" else T.ALONE_MAN) / 100.0
        job[is_sex], look[is_sex] = alone, 1.0
        a, b = rates(*T.WORK_COUPLE_WITHOUT_CHILD[sex])
        m = is_sex & couple
        job[m], look[m] = a - job0, b / look0
        for name, who in (("couple", couple), ("alone", ~pop.has_partner)):
            for k, line in enumerate(T.WORK_BY_FAMILY[f"{sex}_{name}"]):
                a, b = rates(*line)
                m = is_sex & who & (cell == k)
                shift = LONE_PARENT_WORK_SHIFT[k // 2] if name == "alone" else 0.0
                job[m], look[m] = a - job0 + shift, b / look0
        for lo, hi in ((25, 50), (50, 60)):
            m = is_sex & exists & (age >= lo) & (age < hi)
            if m.any():
                job[m] -= np.average(job[m], weights=pop.weight[m])
                look[m] /= np.average(look[m], weights=pop.weight[m])
    young = (age < 25) & (cell < 0)
    job = np.where(young | (age >= 60), 0.0, job)
    return job, np.where(young | (age >= 60), 1.0, look)


# Place in the pay ranking of women, standard deviations, by number of children under 18 (0, 1, 2, 3 or
# more); men with as many children are at zero. Set so that the gap in yearly pay is
# ``T.PAY_GAP_BY_CHILDREN``; checked by a test.
WOMEN_PAY_SHIFT = (-0.23, -0.33, -0.49, -0.80)


# Place in the pay ranking by age, standard deviations. Set so that mean yearly pay by age is that of
# employees in 2023 (``T.PAY_BY_AGE``): it falls after 55, when many work less or stop during the year
PAY_BY_AGE_SCORE = ((18, 25, 32, 45, 52, 60), (0.0, 0.50, 0.80, 1.02, 1.05, 0.85))


def wage_rank_score(
    age: np.ndarray,
    woman: np.ndarray,
    skill: np.ndarray,
    luck: np.ndarray,
    minors: np.ndarray,
) -> np.ndarray:
    profile = np.interp(age, *PAY_BY_AGE_SCORE)
    shift = np.where(woman, np.array(WOMEN_PAY_SHIFT)[minors], 0.0)
    return SKILL_IN_WAGE * skill + np.sqrt(1 - SKILL_IN_WAGE**2) * luck + profile + shift


# Lognormal spread of one sex's pensions; gives DREES's split of the money between brackets
PENSION_SIGMA = 0.48


def new_pension(
    woman: np.ndarray,
    skill: np.ndarray,
    luck: np.ndarray,
    mean_eur: float,
    sigma: np.ndarray | float = PENSION_SIGMA,
) -> np.ndarray:
    """Yearly pension, before what depends on the career (``mean_eur``: both sexes)."""
    ratio = T.PENSION_WOMEN_TO_MEN
    men = mean_eur / (0.47 + 0.53 * ratio)  # women: 53 % of pensioners
    mean = np.where(woman, ratio * men, men)
    z = 0.8 * skill + 0.6 * luck
    return mean * np.exp(sigma * z - sigma**2 / 2.0)


# Pensions in payment at the end of 2020, people living in France, gross euros a month (DREES, Les retraités et
# les retraites 2025, sheet 5): share under 1,000 and over 3,000. Under 500, DREES's open data count people living
# abroad too (24.4 % of women, 9.8 % of men): 21 and 4 % without them [calculated, provisional: 1.1 million
# abroad, two thirds of them men, three quarters under 500].
# The shape is kept and raised to the national total of pensions, which gives about a tenth more a head than
# DREES's mean with the legal rises since 2020. So 42 % of women and 13 % of men are under those 1,000 euros here.
# and 19 and 5 % over the 3,000. Putting the whole excess on large pensions was tried: the small ones are then
# right, 7 % of women are over 3,000, and mean income by tenth moves away from tax returns
SMALL_PENSIONS = {"man": (0.04, 0.15, 0.14), "woman": (0.21, 0.49, 0.03)}
PENSION_RISES_SINCE_2020 = 1.004 * 1.011 * 1.040 * 1.008 * 1.053 * 1.022 * 1.009


@lru_cache(maxsize=2)
def _pension_curve(woman: bool) -> tuple[float, float, float, float]:
    """Place (in standard deviations) of 1,000 euros, slopes of log pension below and above, mean."""
    inverse = NormalDist().inv_cdf
    under_500, under_1000, over_3000 = SMALL_PENSIONS["woman" if woman else "man"]
    z = inverse(under_1000)
    low = np.log(2.0) / (z - inverse(under_500))
    high = np.log(3.0) / (inverse(1.0 - over_3000) - z)
    place = _norm_ppf((np.arange(20_000) + 0.5) / 20_000) - z
    return z, low, high, float(np.mean(np.exp(np.where(place < 0.0, low, high) * place)))


# Divorced and single against married: 1,550 and 1,330 euros a month for women, 1,650 and 2,160 for men (IPP,
# Le système de retraite doit-il tenir compte du couple ?, pensions begun in 2020; men: two thirds divorced).
# Moves their place among the pensioners of their sex; widowed people were married
ALONE_PENSION_SHIFT = {"man": -0.50, "woman": 0.26}
# Men have a wife with a small pension almost as often whatever their own (COR, October 2026): a woman's small
# pension comes from a short career, drawn with this weight only on ``skill``, which partners share
SKILL_IN_SHORT_CAREER = 0.25


def pension_in_payment(pop: Population, side: str, mean_eur: float) -> np.ndarray:
    """Yearly own pension of those already retired in the base year. Against ``new_pension``: many more very small
    ones, above all among women; divorced and single women have larger ones than married women, men smaller."""
    woman = getattr(pop, f"woman_{side}").astype(bool)
    retired = getattr(pop, f"retired_{side}")
    alone = ~pop.has_partner & ~pop.widowed
    skill, luck = getattr(pop, f"skill_{side}"), getattr(pop, f"luck_{side}")
    z = 0.8 * skill + 0.6 * luck
    out = np.zeros(pop.n)
    for sex in (False, True):
        m = retired & (woman == sex)
        if not m.any():
            continue
        shift = ALONE_PENSION_SHIFT["woman" if sex else "man"] * alone[m]
        w, score = pop.weight[m], z[m] + shift
        p = rank(score, w)
        if sex:
            under = SMALL_PENSIONS["woman"][1]
            k = SKILL_IN_SHORT_CAREER
            short = rank(k * skill[m] + np.sqrt(1.0 - k**2) * luck[m] + shift, w)
            long = short >= under
            p = short.copy()
            p[long] = under + (1.0 - under) * rank(score[long], w[long])
        mean = float(new_pension(np.array([sex]), np.zeros(1), np.zeros(1), mean_eur, 0.0)[0])
        at, low, high, average = _pension_curve(sex)
        place = _norm_ppf(p) - at
        out[m] = mean * np.exp(np.where(place < 0.0, low, high) * place) / average
    return out


def pension_mean_eur() -> float:
    """Own pension a year, survivors' part aside."""
    women = T.WOMEN_AMONG_SURVIVORS
    survivors = T.SURVIVORS_DESCRIBED * float(np.dot([1.0 - women, women], SURVIVOR_PENSION_EUR))
    return (T.PENSIONS_DESCRIBED_MD * 1e9 - survivors) / T.PENSIONERS_DESCRIBED


def _retired_at_work(
    pop: Population, share_not_retired: np.ndarray, target: np.ndarray, side: str
) -> np.ndarray:
    """Chance that a retired person of 65 or over works. Insee's rate is that of all people of the
    age: what those not yet retired already make of it is taken off, by five-year age group."""
    age = np.concatenate([pop.age_a, pop.age_b])
    free = np.concatenate([~pop.retired_a.astype(bool), ~pop.retired_b.astype(bool)])
    w = np.concatenate([pop.weight, pop.weight])
    out = np.zeros(pop.n)
    own = getattr(pop, f"age_{side}")
    for lo, hi in ((65, 70), (70, 200)):
        m, mine = (age >= lo) & (age < hi), (own >= lo) & (own < hi)
        if m.any() and mine.any():
            still = np.average(free[m], weights=w[m])
            rest = target[mine] - still * share_not_retired[mine]
            out[mine] = np.maximum(rest, 0.0) / max(1.0 - still, 1e-9)
    return out


def set_work(
    pop: Population,
    *,
    wage_bill_eur: float | None,
    mean_wage_eur: float | None,
    path: str | None = None,
    from_60: np.ndarray | None = None,
) -> None:
    """Who works, who looks for a job and for how much, in place. Give the wage bill (base year)
    or the mean wage per job (later years). ``path``: how rates by age move after the base year
    (``work_path``); without it, those of the base year. ``from_60``: shares at work and looking for
    work among people not yet retired, at 60-64 then from 65; without it, those of the base year."""
    if from_60 is None:
        from_60 = np.tile([JOB_RATE_NOT_RETIRED_60_PLUS, JOBLESS_RATE_NOT_RETIRED_60_PLUS], (2, 1))
    looking, old_ratio = 1.0, 1.0
    if path is not None:
        looking = W.jobseekers_ratio(pop.year, path)
        old_ratio = W.old_workers_ratio(pop.year)
    sides = []
    minors = _pay_group(pop)
    parent = ~pop.has_partner & (_family_cell(pop) >= 0)
    for s in ("a", "b"):
        age, woman = getattr(pop, f"age_{s}"), getattr(pop, f"woman_{s}").astype(bool)
        exists = age >= 18
        free = exists & ~getattr(pop, f"retired_{s}")
        # From 60, rates among people not yet retired: a later retirement age means more work
        late = (age >= 65).astype(int)
        job = np.where(age < 60, employment_rate(age, woman), from_60[late, 0])
        look = np.where(age < 60, jobless_rate(age), from_60[late, 1])
        job, look = job + (1.0 - looking) * look, looking * look
        if path is not None:
            job = job + W.labour_force_change(pop.year, age, woman)
        # The partner of a single parent does not exist: ``free`` is false for them
        shift, ratio = family_work(pop, age, woman, exists)
        job = np.clip(job + shift, 0.0, 0.99)
        look = np.minimum(look * ratio, 1.0 - job)
        u = 1.0 - _norm_cdf(_work_within_family(pop, s))
        looks = free & (u >= job) & (u < job + look)
        idle = looks & (_fixed_draw(pop, s, 1) < IDLE_JOBSEEKERS)  # no work this year
        # People who work part of the year: the others above the employment rate, and as many below
        # it as needed for the average over the year to be that rate
        more = (1.0 - IDLE_JOBSEEKERS) * look + part_year_rate(age)
        share = _by_part_year_age(age, PART_YEAR_WORKED)
        first = np.maximum(job + more - more / (1.0 - share), 0.0)
        part = free & (u >= first) & (u < job + look + part_year_rate(age)) & ~idle
        # From 65, Insee's employment rate is that of all people, most of them retired
        after = exists & ~free & (age >= 65)
        after &= u < _retired_at_work(pop, job, old_ratio * employment_rate(age, woman), s)
        works = (free & (u < job)) | part | after
        # Months worked: 1 to 11 around the average share
        spread = np.minimum(share, 1.0 - share) * (2.0 * _fixed_draw(pop, s, 3) - 1.0)
        months = np.where(part, np.clip(np.round(12.0 * (share + spread)), 1, 11), 12.0)
        months = np.where(works, months, 0.0)
        skill, luck = getattr(pop, f"skill_{s}"), getattr(pop, f"luck_{s}")
        score = wage_rank_score(age, woman, skill, luck, minors)
        if s == "a":
            score = score + np.where(parent, T.LONE_PARENT_PAY_SHIFT, 0.0)
        chance = np.select(
            [idle, looks, part & (age >= 25)],
            [PAID_LONG_TERM, PAID_JOBSEEKERS, PAID_PART_YEAR],
            default=0.0,
        )
        # Benefit for the months without work
        paid = np.where(_fixed_draw(pop, s, 2) < chance, 1.0 - months / 12.0, 0.0)
        fixed, by_month = PART_YEAR_LOSS
        loss = np.where(part, fixed + by_month * (1.0 - months / 12.0), 2.2 * after)
        setattr(pop, f"months_{s}", months)
        sides.append((works, paid, score, score - loss))
    works = np.concatenate([x[0] for x in sides])
    paid = np.concatenate([x[1] for x in sides])  # share of the year on unemployment benefit
    full_score, score = (np.concatenate([x[k] for x in sides]) for k in (2, 3))
    w = np.concatenate([pop.weight, pop.weight])
    order = np.argsort(score[works], kind="stable")
    ws = w[works][order]
    mid = (np.cumsum(ws) - 0.5 * ws) / ws.sum()
    wage = np.where(works, wage_shape(np.interp(score, score[works][order], mid)), 0.0)
    # Jobseekers: place their wage would have had they worked all year
    potential = wage_shape(np.interp(full_score, score[works][order], mid))
    # Children at home, from 15: low pay that follows the parents' skill; others work a few weeks
    kids, draw = pop.children, _child_draw(pop)
    kids_job = child_job_rate(kids, looking)
    kids_work = draw < kids_job + part_year_rate(kids)
    full = np.select([kids < 18, kids < 25], [MINOR_PAY, CHILD_PAY_UNDER_25], CHILD_PAY)
    kids_pay = np.where(draw < kids_job, full, STUDENT_JOB_PAY)
    kids_wage = kids_work * kids_pay * np.exp(0.25 * pop.skill_a)[:, None]
    mass = float(np.sum(w * wage)) + float(np.sum(pop.weight[:, None] * kids_wage))
    if wage_bill_eur is not None:
        unit = wage_bill_eur / mass
    elif mean_wage_eur is not None:
        jobs = float(ws.sum()) + float(np.sum(pop.weight[:, None] * kids_work))
        unit = mean_wage_eur * jobs / mass
    else:
        raise ValueError("give wage_bill_eur or mean_wage_eur")
    wage *= unit
    pop.wage_children = kids_wage * unit
    # 57 % of the former wage, with a ceiling
    benefit = paid * 0.57 * np.minimum(potential * unit, 4.0 * unit)
    pop.wage_a, pop.wage_b = wage[: pop.n], wage[pop.n :]
    pop.jobless_a, pop.jobless_b = benefit[: pop.n], benefit[pop.n :]


def _fixed_draw(pop: Population, side: str, use: int) -> np.ndarray:
    """A fixed number in (0, 1) per adult, unrelated to pay in practice. Give each decision its own
    ``use``: two decisions read from the same number would go together."""
    seed = np.abs(getattr(pop, f"luck_{side}") * 9.71 + getattr(pop, f"work_{side}") * 5.3)
    return np.mod(seed * 78.233 * (1.0 + 0.6180339887 * use) + 0.37 * use, 1.0)


def career_draw(pop: Population, side: str) -> np.ndarray:
    """Place in the order in which a generation completes its career, unrelated to pay: the pensions
    of each route show little difference in pay once years are allowed for (``retirement``)."""
    return _fixed_draw(pop, side, 11)


def child_job_rate(kids: np.ndarray, looking: float) -> np.ndarray:
    """Chance that a child at home has a job at a given date, 0 under 15. ``looking``: number of
    jobseekers relative to the base year."""
    rate = employment_rate(kids, np.zeros_like(kids)) + (1.0 - looking) * jobless_rate(kids)
    rate = rate + np.where(kids >= 25, T.CHILD_AT_HOME_OVER_25 / 100.0, 0.0)
    return np.where(kids >= 15, np.maximum(rate, 0.0), 0.0)


def _child_draw(pop: Population) -> np.ndarray:
    """A fixed number in (0, 1) per child, so that a child keeps the same job status over time."""
    seed = np.abs(pop.luck_a[:, None] * 7.13 + pop.work_a[:, None] * 3.7 + np.arange(MAX_CHILDREN))
    return np.mod(seed * 12.9898, 1.0)


def _retired_share(age: np.ndarray) -> np.ndarray:
    r = T.value("retired_by_age")
    return np.where(age < 60, 0.0, r[np.clip(age - 60, 0, r.size - 1)])


# --- the pool ------------------------------------------------------------------------------------

_TYPE_ALONE, _TYPE_COUPLE, _TYPE_FAMILY, _TYPE_PARENT, _TYPE_OTHER = range(5)


def _draw_ages(share: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    band = rng.choice(len(T.AGE_BANDS), size=n, p=share / share.sum())
    lo, hi = np.array(T.AGE_BANDS)[band].T
    u = rng.random(n)
    # Above 80, numbers fall fast with age; elsewhere they are even within a band
    old = 80 + np.minimum(-6.0 * np.log(1.0 - u * (1.0 - np.exp(-20.0 / 6.0))), 20.0)
    return np.where(band == len(T.AGE_BANDS) - 1, old, lo + u * (hi - lo + 1)).astype(np.int64)


def _child_at_home(age: np.ndarray) -> np.ndarray:
    """Share of people of this age who live with a parent."""
    place = T.people_by_place_2026()
    share = place["child"] / sum(place.values())
    return np.where(age < 18, 1.0, share[np.searchsorted(T.PLACE_AGES[1:], age, side="right")])


def _children_ages(
    mother_age: np.ndarray, n_children: np.ndarray, rng: np.random.Generator
) -> np.ndarray:
    """Ages of the children at home. One child of each family is drawn among those that women of the mother's
    age had, year by year (births by age of the mother), in proportion to those still at home; its brothers and
    sisters are 1 to 4.5 years apart, on either side."""
    age = np.arange(0, T.OLDEST + 1)
    births = T.births_by_mother_age(START_YEAR - 1 - age) * _child_at_home(age)[:, None]
    oldest_age = int(mother_age.max(initial=0))
    first = np.zeros(mother_age.size)
    for m in range(15, oldest_age + 1):
        rows = np.flatnonzero(mother_age == m)
        if rows.size:
            at = m - age  # the mother's age at the birth of a child who is now ``age``
            p = np.where(at >= 0, births[age, np.maximum(at, 0)], 0.0)
            if p.sum() <= 0.0:
                p = (age == 0).astype(float)
            first[rows] = rng.choice(age, size=rows.size, p=p / p.sum())
    n = mother_age.size
    ages = np.full((n, MAX_CHILDREN), -1.0)
    ages[:, 0] = first
    older, younger = first.copy(), first.copy()
    for j in range(1, MAX_CHILDREN):
        up, down = older + rng.uniform(1.0, 4.5, n), younger - rng.uniform(1.0, 4.5, n)
        can_up = mother_age - up >= 16.0
        can_down = (down >= 0.0) & (mother_age - down <= 47.0)
        take_up = np.where(can_up & can_down, rng.random(n) < 0.5, can_up)
        # Neither fits: a twin of the last
        up, down = np.where(can_up, up, older), np.where(can_down, down, younger)
        ages[:, j] = np.where(take_up, up, down)
        older, younger = np.where(take_up, up, older), np.where(take_up, younger, down)
    ages[np.arange(MAX_CHILDREN) >= n_children[:, None]] = -1.0
    ages = -np.sort(-ages, axis=1)  # the eldest first
    return np.where(ages < 0.0, NONE, np.floor(ages)).astype(np.int64)


# Mother's age at birth: under 25, 25-29, 30-34, 35-39, 40 and over
_BIRTH_AGES = np.array([25, 30, 35, 40])


def _mothers_age(age_a: np.ndarray, age_b: np.ndarray, woman_a: np.ndarray) -> np.ndarray:
    """Age of the mother; for a father alone, two years less than his."""
    return np.where(woman_a, age_a, np.where(age_b >= 0, age_b, age_a - 2))


def _family_pool(n: int, rng: np.random.Generator) -> dict[str, np.ndarray]:
    goal = T.households_2026()
    parents = goal["single_father"] + goal["single_mother"]
    alone = goal["man_alone"] + goal["woman_alone"]
    with_kids = T.value("couples_with_children_by_age")
    ages = [
        alone,
        goal["couple"] * (1.0 - with_kids),
        goal["couple"] * with_kids,
        parents,
        goal["several_people_no_family"],
    ]
    totals = np.array([x.sum() for x in ages])
    kind = rng.choice(5, size=n, p=totals / totals.sum())
    age = np.empty(n, dtype=np.int64)
    for k, share in enumerate(ages):
        m = kind == k
        age[m] = _draw_ages(share, int(m.sum()), rng)
    band = np.searchsorted([lo for lo, _ in T.AGE_BANDS], age, side="right") - 1
    two = np.isin(kind, (_TYPE_COUPLE, _TYPE_FAMILY, _TYPE_OTHER))
    # In couples the man is 2.3 years older on average and the elder is the reference person
    gap = rng.normal(2.3, 4.0, n)
    woman_a = np.select(
        [kind == _TYPE_ALONE, kind == _TYPE_PARENT],
        [
            rng.random(n) < (goal["woman_alone"] / alone)[band],
            rng.random(n) < (goal["single_mother"] / parents)[band],
        ],
        default=gap < 0.0,
    )
    age_b = np.where(two, np.maximum(np.rint(age - np.abs(gap)), 18), NONE).astype(np.int64)
    n_kids = np.zeros(n, dtype=np.int64)
    for k, name in ((_TYPE_FAMILY, "couple_with_children"), (_TYPE_PARENT, "single_parent")):
        m = kind == k
        n_kids[m] = rng.choice([1, 2, 3, 4], size=int(m.sum()), p=T.mix_of_children(name))
    mother = np.maximum(_mothers_age(age, age_b, woman_a), 15)
    return {
        "age_a": age,
        "age_b": age_b,
        "woman_a": woman_a,
        "woman_b": two & ~woman_a,
        "children": _children_ages(mother, n_kids, rng),
        "unrelated": kind == _TYPE_OTHER,
    }


def _calibrate(w: np.ndarray, x: np.ndarray, goal: np.ndarray) -> np.ndarray:
    """Weights closest to ``w`` whose totals of the columns of ``x`` equal ``goal`` (raking)."""
    lam = np.zeros(goal.size)
    x_scaled = x / goal.astype(np.float32)
    # By blocks, to spare memory: the table has some 100 columns and 800,000 lines
    blocks = [slice(i, i + 50_000) for i in range(0, w.size, 50_000)]
    for _ in range(60):
        new = w * np.exp(np.clip(x_scaled @ lam, -4.0, 4.0))
        total, jac = np.zeros(goal.size), np.zeros((goal.size, goal.size))
        for part in blocks:
            weighted = x_scaled[part] * new[part, None]
            total += weighted.sum(axis=0)
            jac += weighted.T @ x_scaled[part]
        gap = total - 1.0
        if np.max(np.abs(gap)) < 1e-6:
            return new
        step = np.linalg.solve(jac + 1e-9 * np.trace(jac) * np.eye(goal.size), gap)
        lam -= step * min(1.0, 2.0 / float(np.max(np.abs(x_scaled @ step))))
    raise RuntimeError(f"family tables cannot be matched together (gap {np.max(np.abs(gap)):.3f})")


def _adults_by_place(
    goal: dict[str, np.ndarray],
) -> tuple[dict[str, np.ndarray], dict[str, dict[str, np.ndarray]]]:
    """People by place in the household and age (``T.PLACE_AGES``), brought to the totals of the
    households described: relatives hosted by a family are left out, one adult "with others" in three.
    Then those in a couple, alone or single parents, by sex."""
    place = {k: v.copy() for k, v in T.people_by_place_2026().items()}
    band = np.searchsorted([lo for lo, _ in T.AGE_BANDS], T.PLACE_AGES, side="right") - 1
    by_sex = {}
    for sex, people in T.people_by_sex_and_place_2026().items():
        alone, parent = ("woman", "mother") if sex == "women" else ("man", "father")
        own = {"couple": people["couple"] * goal["couple"].sum() / people["couple"].sum()}
        for name, total in (
            ("alone", goal[f"{alone}_alone"]),
            ("single_parent", goal[f"single_{parent}"]),
        ):
            now = np.bincount(band, people[name], len(T.AGE_BANDS))
            own[name] = people[name] * (total / np.maximum(now, 1.0))[band]
        by_sex[sex] = own
    for name in ("couple", "alone", "single_parent"):
        place[name] = by_sex["women"][name] + by_sex["men"][name]
    place["other"] *= 2.0 * goal["several_people_no_family"].sum() / place["other"].sum()
    return place, by_sex


# Single parents of each sex are matched by five-year group, wider where they are few
PARENT_AGES = (18, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80)
# Partners' diplomas go together: with the full effect of both, it would count twice
BOTH_PARENTS = 0.8


def _size_by_diploma(fam: dict[str, np.ndarray], sa: np.ndarray, sb: np.ndarray) -> np.ndarray:
    """How much more often than others parents of this diploma have this number of children."""
    kids = fam["children"]
    minor = np.any((kids >= 0) & (kids < 18), axis=1)
    n = np.clip(np.sum(kids >= 0, axis=1), 1, 4) - 1
    couple = (fam["age_b"] >= 0) & ~fam["unrelated"]
    out = np.ones(sa.size)
    for skill, woman, exists in (
        (sa, fam["woman_a"], np.ones(sa.size, dtype=bool)),
        (sb, fam["woman_b"], couple),
    ):
        for sex, is_sex in (("woman", woman), ("man", ~woman)):
            table = np.array(T.CHILDREN_BY_DIPLOMA[sex])
            share, sizes = table[:, 0] / table[:, 0].sum(), table[:, 1:]
            ratio = sizes / (share @ sizes)
            level = np.searchsorted(_norm_ppf(np.cumsum(share)[:-1]), skill)
            tilt = ratio[level, n] ** np.where(couple, BOTH_PARENTS, 1.0)
            out = np.where(minor & exists & is_sex, out * tilt, out)
    return out


def _match_families(w: np.ndarray, fam: dict[str, np.ndarray]) -> np.ndarray:
    """Weights that give Insee's households by type and age, children by age, and age pyramid."""
    goal = T.households_2026()
    partner, kids = fam["age_b"] >= 0, fam["children"] >= 0
    any_kid, woman = kids.any(axis=1), fam["woman_a"]
    couple = partner & ~fam["unrelated"]
    alone, parent = ~partner & ~any_kid, ~partner & any_kid
    cols, goals = [], []

    def add(mask: np.ndarray, total: float) -> None:
        cols.append(mask)
        goals.append(total)

    # Each sex by five-year age group. Couples by the age of each partner only: Insee's reference person is
    # the older of those who work
    place, by_sex = _adults_by_place(goal)
    ends = (*T.PLACE_AGES[1:], 200)
    for sex, is_a, is_b in (
        ("women", woman, fam["woman_b"]),
        ("men", ~woman, partner & ~fam["woman_b"]),
    ):
        for lo, hi, in_couple, single in zip(
            T.PLACE_AGES, ends, by_sex[sex]["couple"], by_sex[sex]["alone"]
        ):
            a, b = ((x >= lo) & (x < hi) for x in (fam["age_a"], fam["age_b"]))
            add(couple & ((is_a & a) | (is_b & b)), in_couple)
            add(alone & is_a & a, single)
        first = np.searchsorted(T.PLACE_AGES, PARENT_AGES)
        parents = np.add.reduceat(by_sex[sex]["single_parent"], first)
        for lo, hi, total in zip(PARENT_AGES, (*PARENT_AGES[1:], 200), parents):
            add(parent & is_a & (fam["age_a"] >= lo) & (fam["age_a"] < hi), total)

    def adults(who: np.ndarray, lo: int, hi: int) -> np.ndarray:
        """Reference persons and partners of these ages, by household."""
        return who * sum(((x >= lo) & (x < hi)).astype(float) for x in (fam["age_a"], fam["age_b"]))

    # Two adults who are not a couple: wide age groups
    for lo, hi in ((18, 25), (25, 40), (40, 65), (65, 200)):
        m = (T.PLACE_AGES >= lo) & (T.PLACE_AGES < hi)
        add(adults(fam["unrelated"], lo, hi), place["other"][m].sum())
    families = T.INSEE["families_2023_by_children_under_25"]
    share = families["couple_with_children"][5] / (
        families["couple_with_children"][5] + families["couple_without_child"][5]
    )
    n_children = kids.sum(axis=1)
    mix = T.mix_of_children("couple_with_children") * share * goal["couple"].sum()
    for k in range(4):
        add(couple & (n_children == k + 1), mix[k])
    children = T.children_at_home_2026()
    # Families with a child under 18, by number of children at home.
    minor = np.any((fam["children"] >= 0) & (fam["children"] < 18), axis=1)
    since_2022 = children[:3].sum() / (T.MINORS_2022 * 1000.0)
    for kind, who in (("couple", couple), ("single_parent", parent)):
        total = T.FAMILIES_WITH_MINOR[kind] * 1000.0 * since_2022
        for k, part in enumerate(T.SIZE_WITH_MINOR[kind]):
            size = n_children == k + 1 if k < 3 else n_children > 3
            add(who & minor & size, total * part)
    n_minors = np.sum((fam["children"] >= 0) & (fam["children"] < 18), axis=1)
    families = sum(T.FAMILIES_WITH_MINOR.values()) * 1000.0 * since_2022
    add(n_minors > 2, T.THREE_MINORS_OR_MORE * families)
    for (lo, hi), total in zip(T.CHILD_AGES, children):
        # Minors year by year of age, in proportion to Insee's population
        ages = np.arange(lo, hi + 1) if hi < 18 else None
        if ages is None:
            add(np.sum((fam["children"] >= lo) & (fam["children"] <= hi), axis=1), total)
            continue
        people = T.insee_population(START_YEAR)[ages]
        for a, share in zip(ages, people / people.sum()):
            add(np.sum(fam["children"] == a, axis=1), total * share)
    # Children by the mother's age at their birth, year of birth by year of birth
    mother = _mothers_age(fam["age_a"], fam["age_b"], woman)[:, None]
    at_birth = np.searchsorted(_BIRTH_AGES, mother - fam["children"], side="right")
    every = np.arange(0, 40)
    births = T.births_by_mother_age(START_YEAR - 1 - every)
    by_group = np.add.reduceat(births, [0, *_BIRTH_AGES], axis=1) / births.sum(axis=1)[:, None]
    people = T.insee_population(START_YEAR)[every] * _child_at_home(every)
    for (lo, hi), total in zip(T.CHILD_AGES[:-1], children):
        m = slice(lo, hi + 1)
        share = people[m] @ by_group[m] / people[m].sum()
        of_age = (fam["children"] >= lo) & (fam["children"] <= hi)
        for g in range(_BIRTH_AGES.size):  # the last follows from the total
            add(np.sum(of_age & (at_birth == g), axis=1), total * share[g])
    # Adult children again, by finer age: the others follow from the totals above
    for lo, k in ((20, 1), (25, 2), (30, 3), (40, 5), (45, 6), (50, 7)):
        add(np.sum((fam["children"] >= lo) & (fam["children"] < lo + 5), axis=1), place["child"][k])
    # Everyone by age. From 80, the published total is split by finer age: Insee's population less
    # people living elsewhere
    people = sum(place.values())
    everyone = np.column_stack([fam["age_a"], fam["age_b"], fam["children"]])
    old = np.add.reduceat(T.insee_population(START_YEAR)[80:], [0, 5, 10])
    away = old * T.value("elsewhere_from_80")
    old = old - away * (old.sum() - people[-1]) / away.sum()
    for lo, hi, total in zip(
        (*T.PLACE_AGES, 85, 90), (*T.PLACE_AGES[1:], 85, 90, 200), (*people[:-1], *old)
    ):
        add(np.sum((everyone >= lo) & (everyone < hi), axis=1), total)
    add(adults(couple, 85, 200), T.COUPLES_FROM_85 * old[1:].sum())
    return _calibrate(
        w, np.column_stack([np.asarray(c, dtype=np.float32) for c in cols]), np.array(goals)
    )


def _pool(n_candidates: int, n_common: int, rng: np.random.Generator) -> tuple[np.ndarray, ...]:
    """Lasting traits and weights: all candidates who may be rich, a thinned sample of the rest."""
    sa, sb, la, lb, wn = rng.standard_normal((5, n_candidates), dtype=np.float32)
    sb = PARTNER_SKILL * sa + np.sqrt(1 - PARTNER_SKILL**2) * sb
    pay = SKILL_IN_WAGE * np.stack([sa, sb]) + np.sqrt(1 - SKILL_IN_WAGE**2) * np.stack([la, lb])
    wealth = _income_and_luck(pay.max(axis=0), wn)
    maybe_rich = (pay.max(axis=0) > 2.0) | (wealth > 2.0)
    rest = np.flatnonzero(~maybe_rich)
    common = rest[: min(n_common, rest.size)]  # draws are independent: the first are a sample
    keep = np.concatenate([np.flatnonzero(maybe_rich), common])
    w = np.where(maybe_rich[keep], 1.0, rest.size / common.size)
    w = w * (float(T.households_2026()["all"].sum()) / float(np.sum(w)))
    return tuple(np.asarray(x[keep], dtype=np.float64) for x in (sa, sb, la, lb, wn)) + (w,)


def build_population(
    seed: int = 20261226,
    strata: Sequence[IncomeStratum] = DEFAULT_STRATA,
    *,
    n_candidates: int = 6_000_000,
    n_common: int = 400_000,
) -> Population:
    """The 2026 population with the number of records asked for in each income group."""
    check_strata(strata)
    rng = np.random.default_rng(seed)
    adapter = PublishedTablesAdapter().load_tables()
    goal = adapter.macro_targets_2026
    sa, sb, la, lb, luck_in_wealth, w = _pool(n_candidates, n_common, rng)
    n = w.size
    fam = _family_pool(n, rng)
    w = _match_families(w * _size_by_diploma(fam, sa, sb), fam)
    age_a, age_b = fam["age_a"], fam["age_b"]
    noise = np.sqrt(1 - SKILL_IN_JOB**2)
    retired = [rng.random(n) < _retired_share(x) for x in (age_a, age_b)]
    alone = (age_b < 0) & (age_a >= 55)
    p_widow = by_age(age_a, (55, 65, 80), np.array([0.12, 0.42, 0.85])) * np.where(
        fam["woman_a"], 1.0, 0.45
    )
    zeros = np.zeros(n)
    pop = Population(
        year=START_YEAR,
        weight=w,
        **fam,
        unmarried=(age_b >= 0) & ~fam["unrelated"] & (rng.random(n) < _unmarried_share(age_a)),
        widowed=alone & (rng.random(n) < p_widow),
        skill_a=sa,
        skill_b=sb,
        work_a=SKILL_IN_JOB * sa + noise * rng.standard_normal(n),
        work_b=SKILL_IN_JOB * sb + noise * rng.standard_normal(n),
        luck_a=la,
        luck_b=lb,
        retired_a=retired[0],
        retired_b=retired[1] & (age_b >= 0),
        wage_a=zeros,
        wage_b=zeros,
        pension_a=zeros,
        wage_children=np.zeros((n, MAX_CHILDREN)),
        pension_b=zeros,
        jobless_a=zeros,
        jobless_b=zeros,
        months_a=zeros,
        months_b=zeros,
        wealth=zeros,
        property_share=zeros,
        land_per_property=zeros,
        capital_yield=zeros,
        rent_yield=zeros,
        return_luck=zeros,
        owner=np.zeros(n, dtype=bool),
        social_tenant=np.zeros(n, dtype=bool),
        zone=rng.choice([1, 2, 3], size=n, p=[0.25, 0.50, 0.25]),
        career_a=zeros,
        career_b=zeros,
        repayment=zeros,
        bought=np.full(n, NONE),
        loan_until=np.full(n, NONE),
    )
    set_work(
        pop,
        wage_bill_eur=goal["salaires_bruts_meur"] * 1e6,
        mean_wage_eur=None,
    )
    benefits = pop.total(pop.jobless_a + pop.jobless_b)
    for s in ("a", "b"):
        ratio = UNEMPLOYMENT_BENEFITS_MD * 1e9 / benefits
        setattr(pop, f"jobless_{s}", getattr(pop, f"jobless_{s}") * ratio)
        own = pension_in_payment(pop, s, pension_mean_eur())
        setattr(pop, f"pension_{s}", np.where(getattr(pop, f"retired_{s}"), own, 0.0))
    survivor = SURVIVOR_PENSION_EUR[pop.woman_a.astype(int)]
    pop.pension_a = pop.pension_a + np.where(pop.widowed, survivor, 0.0)
    _set_wealth(pop, luck_in_wealth, adapter, rng)
    rows, weight = restratify(
        pop.income, pop.weight, sort_key(pop), rng, strata, force=True, apart=much_property(pop)
    )
    pop = pop.take(rows, weight)
    # Last, and without a draw from ``rng``: the exported base year does not depend on them
    from .loans import start_loans
    from .retirement import start_careers

    start_careers(pop)
    start_loans(pop)
    return pop


def _unmarried_share(age: np.ndarray) -> np.ndarray:
    """Share of couples neither married nor in a civil union: 17 % overall, falling with age."""
    return by_age(age, (18, 30, 40, 50, 65), np.array([0.60, 0.33, 0.20, 0.13, 0.05]))


_WEALTH_AGES = (18, 30, 40, 50, 60, 70)
# Shift of the wealth rank by age, set so that mean wealth by age follows Insee's survey
_WEALTH_AGE_SHIFT = np.array([-1.05, -0.30, 0.08, 0.28, 0.25, 0.16])


def home_type(pop: Population) -> np.ndarray:
    """Position in ``T.HOME_TYPES``, -1 for unrelated adults."""
    couple = pop.has_partner & ~pop.unrelated.astype(bool)
    n, old = pop.n_children, pop.age_a >= 65
    cases = [
        old & ~pop.has_partner,
        old & couple,
        ~pop.has_partner & (n == 0),
        ~pop.has_partner,
        couple & (n == 0),
        couple & (n < 3),
        couple,
    ]
    return np.select(cases, [5, 6, 0, 1, 2, 3, 4], default=-1)


# Ages of Insee's survey, with the sixties cut in two. Homes by type of household are published apart under and
# over 65: with one group from 60 to 69, owners jumped from 59 % at 60-64 to 83 % at 65-69
HOME_AGES = (18, 25, 30, 40, 50, 60, 65, 70, 80)


def _split_the_sixties(by_ten_years: np.ndarray) -> np.ndarray:
    """Shares at 60-64 and 65-69 in line with the groups before and after, and the published mean."""
    before, sixties, after = by_ten_years[4:7]
    slope = (after - before) / 20.0
    return np.concatenate(
        [by_ten_years[:5], [sixties - 2.5 * slope, sixties + 2.5 * slope], by_ten_years[6:]]
    )


def _choose_owners(
    likely: np.ndarray, w: np.ndarray, band: np.ndarray, home: np.ndarray, by_age_: np.ndarray
) -> np.ndarray:
    """Owners: in each age group, those with the highest score, shifted by type of household so that
    each type has its published share. The two surveys differ by a point or two: ages come last."""
    kinds = range(len(T.HOME_TYPES))
    total = np.sum(w * by_age_[band])
    # Unrelated adults: none published, left at their level
    known = sum(w[home == k].sum() * T.OWNERS_BY_TYPE[k] / 100.0 for k in kinds)
    known += np.sum((w * by_age_[band])[home < 0])
    goal = [T.OWNERS_BY_TYPE[k] / 100.0 * total / known for k in kinds]
    shift = np.zeros(len(goal) + 1)
    for _ in range(40):
        score = likely + shift[home]
        owner = np.zeros(w.size, dtype=bool)
        for b in range(by_age_.size):
            idx = np.flatnonzero(band == b)
            owner[idx] = rank(score[idx], w[idx]) > 1.0 - by_age_[b]
        gaps = [goal[k] - np.average(owner[home == k], weights=w[home == k]) for k in kinds]
        if max(abs(g) for g in gaps) < 2e-3:
            break
        shift[: len(goal)] += 2.0 * np.array(gaps)
    return owner


def _social_chance(
    likely: np.ndarray,
    w: np.ndarray,
    band: np.ndarray,
    home: np.ndarray,
    by_age_: np.ndarray,
    tenant: np.ndarray,
) -> np.ndarray:
    """Chance of social housing: among the poorer 70 % of tenants of each type of household, more or
    less often by age and type. Published by age and, under 65, by type; types come last."""
    poorer = np.zeros(w.size, dtype=bool)
    for k in np.unique(home):
        idx = np.flatnonzero((home == k) & tenant)
        poorer[idx] = rank(likely[idx], w[idx]) < 0.7
    chance = np.where(poorer, 0.5, 0.0)
    for _ in range(60):
        for group, goal in (
            (band, by_age_ * 100.0),
            (home, np.array(T.SOCIAL_BY_TYPE, dtype=float)),
        ):
            for k, x in enumerate(goal):
                m = group == k
                now = np.average(chance[m], weights=w[m]) if m.any() else 0.0
                if np.isfinite(x) and now > 0.0:
                    chance[m] = np.minimum(chance[m] * x / 100.0 / now, 0.95)
    return chance


def _normal_rank(x: np.ndarray, w: np.ndarray) -> np.ndarray:
    return _norm_ppf(np.clip(rank(x, w), 1e-9, 1.0 - 1e-9))


def _income_and_luck(place: np.ndarray, luck: np.ndarray) -> np.ndarray:
    """Part of the order of wealth that follows income (``place``: its normal score), and the rest."""
    link = INCOME_IN_WEALTH * place + MORE_AT_THE_TOP * np.maximum(place - TOP_FROM, 0.0)
    return link + np.sqrt(1.0 - INCOME_IN_WEALTH**2) * luck


def _wealth_score(pop: Population, luck: np.ndarray) -> np.ndarray:
    """Order of wealth: income per consumption unit among people of the same age, luck, age, couple."""
    income = pop.income / pop.uc  # capital income is still zero here
    place = np.empty(pop.n)
    group = np.searchsorted(_WEALTH_AGES, pop.age_a, side="right")
    for g in np.unique(group):
        m = group == g
        place[m] = _normal_rank(income[m], pop.weight[m])
    return (
        _income_and_luck(place, luck)
        + by_age(pop.age_a, _WEALTH_AGES, _WEALTH_AGE_SHIFT)
        + COUPLE_IN_WEALTH * pop.has_partner
    )


def _share_out_property(
    prop: np.ndarray, fin: np.ndarray, w: np.ndarray, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """Property and financial wealth of owners, no longer in the same order.

    Property given as a share of wealth put the largest properties and the largest portfolios, whose
    income makes the highest incomes, in the same hands. Here the same amounts of property change hands:
    their distribution does not move. Financial wealth is then adjusted so that total wealth keeps
    Insee's distribution as well as possible."""
    amounts, places = np.sort(prop), np.sort(rank(prop, w))
    score = WEALTH_IN_PROPERTY * _normal_rank(prop, w)
    score += np.sqrt(1.0 - WEALTH_IN_PROPERTY**2) * rng.standard_normal(w.size)
    total = prop + fin
    totals, total_places = np.sort(total), np.sort(rank(total, w))
    new = np.interp(rank(score, w), places, amounts)
    other = fin
    for _ in range(8):
        wanted = np.interp(rank(new + other, w), total_places, totals)
        other = np.maximum(wanted - new, 0.02 * new)
    return new, other * (np.sum(w * fin) / np.sum(w * other))


def _set_wealth(pop: Population, luck: np.ndarray, adapter, rng: np.random.Generator) -> None:
    goal, w = adapter.macro_targets_2026, pop.weight
    score = _wealth_score(pop, luck)
    pop.wealth = wealth_at(rank(score, w), adapter.wealth_pareto_alpha)
    band = np.searchsorted(HOME_AGES, pop.age_a, side="right") - 1
    owners, social = (
        _split_the_sixties(T.value(k) / 100.0) for k in ("owners_pct", "social_tenants_pct")
    )
    likely = score + 0.35 * rng.standard_normal(pop.n)
    home = home_type(pop)
    pop.owner[:] = _choose_owners(likely, w, band, home, owners)
    pop.social_tenant[:] = rng.random(pop.n) < _social_chance(
        likely, w, band, home, social, ~pop.owner.astype(bool)
    )
    prop, fin = _split_real_estate_and_financial_wealth(pop.wealth, pop.owner)
    own = pop.owner.astype(bool)
    prop[own], fin[own] = _share_out_property(prop[own], fin[own], w[own], rng)
    pop.wealth = prop + fin
    pop.property_share = prop / pop.wealth
    land = goal["sol_menages_meur"] * 1e6 / pop.total(prop)
    pop.land_per_property = np.full(pop.n, land)
    rents = _calibrate_rental_income(
        prop,
        w,
        total_eur=goal["revenus_fonciers_meur"] * 1e6,
        top_mean_eur=goal["revenus_fonciers_moyen_foyers_ifi_eur"],
        top_share=goal["foyers_ifi"] / adapter.n_households,
    )
    pop.rent_yield = rents / pop.wealth
    pop.return_luck = rng.normal(0.0, CAPITAL_NOISE, pop.n)
    pop.capital_yield = (
        _capital_income(
            fin * np.exp(pop.return_luck),
            pop.income,  # capital yield is still zero here
            w,
            total_eur=goal["revenus_capital_meur"] * 1e6,
            top_share=goal["revenus_capital_part_top_0_1"],
        )
        / fin
    )


def _capital_income(
    base: np.ndarray, other: np.ndarray, w: np.ndarray, *, total_eur: float, top_share: float
) -> np.ndarray:
    """Taxed capital income = c * (base - floor), zero below the floor. Small savings are mostly in
    tax-free accounts, hence the floor. It is set by the share of the 0.1 % of households with
    the highest income (capital income included), and c by the declared total."""

    def spread(floor: float) -> tuple[np.ndarray, float]:
        cap = np.maximum(base - floor, 0.0)
        cap *= total_eur / float(np.sum(w * cap))
        top = rank(other + cap, w) >= 0.999
        return cap, float(np.sum(w[top] * cap[top])) / total_eur

    lo, hi = 0.0, 5e6
    if not spread(lo)[1] <= top_share <= spread(hi)[1]:
        raise ValueError("capital income concentration out of reach")
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if spread(mid)[1] < top_share else (lo, mid)
    return spread(0.5 * (lo + hi))[0]
