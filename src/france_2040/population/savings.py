"""How the wealth of each household moves: saving, gifts, inheritance, and the income it brings.

The national total follows output and the number of adults (``dynamics._wealth``): what is modelled is
who holds it. Every rate is published, by age; none is set on the result. In particular the old do NOT
run down their savings: in France they save more than others (Insee, 2017). What takes wealth away
from them is gifts to the next generation, then death.
Sources and checks: docs/HOUSEHOLD_POPULATION.md, "Savings, gifts and inheritance".
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from france_2040.panel.generator import _norm_ppf

from .draws import happens, pair
from .households import Population, concat, living_standard_rank
from .strata import rank

# Saving, share of disposable income, 2017, imputed rents included (Insee Première n° 1815, 2020: 1 less
# spending over income per consumption unit; by fifth of living standard, figure on saving rates).
# Applied to gross income here: over all households the two are of similar size (about 1,800 Md€ in
# 2026: imputed rents and family benefits make up for taxes). An assumption for each household.
SAVING_AGES = (18, 30, 40, 50, 60, 70)
SAVING_BY_AGE = np.array([0.084, 0.089, 0.114, 0.178, 0.179, 0.252])
SAVING_BY_FIFTH = np.array([0.027, 0.050, 0.097, 0.112, 0.284])

# What these flows leave out, a year, at each age: homes bought on credit that gain value, firms, what children
# receive when the first parent dies. Set so that wealth follows generations as in Insee's surveys
# (``COHORTS``), and on nothing else. Rebuild: tools/fit_wealth_by_age.py
DRIFT_AGES = np.array([28.0, 36.0, 41.0, 51.0, 61.0, 71.0, 78.0])
DRIFT = np.array([0.150, 0.024, 0.012, -0.023, -0.068, -0.038, -0.057])
# Mean wealth of the generations aged 25-34, 30-39, 40-49, 50-59, 60-69 and 70-79 relative to everyone's, change
# in logarithm a year: means of 1998-2010 and 2010-2021. Our calculation from Insee, wealth surveys, mean gross
# wealth by single year of age (Les revenus et le patrimoine des ménages 2024, overview, figure 6). First figure:
# the level of the 25-34 themselves, about half of the mean in all three surveys (0.45, 0.50, 0.50).
COHORTS = (25, 30, 40, 50, 60, 70)
COHORT_GROWTH = np.array([0.0, 0.060, 0.042, 0.013, -0.010, -0.013, -0.012])

# Who receives and who gives, % by age, adults only, dwellings changing hands in 2018-2023 (Insee Analyses
# n° 125, 2026, figures 2a and 2b). Other wealth is taken as passed on at the same ages.
AGES = (18, 30, 40, 50, 60, 70, 80)
HEIRS = np.array([5.6, 10.7, 17.4, 28.5, 25.1, 8.8, 3.9])
RECEIVERS_OF_GIFTS = np.array([12.1, 19.9, 22.5, 19.1, 13.2, 7.6, 5.6])
GIVERS = np.array([4.6, 6.6, 9.3, 17.7, 25.2, 18.3, 18.3])
# Dwellings given for each one inherited: 183,000 a year against 519,000 (same source, figure 1). Taken
# as the ratio for all wealth, both in number and in euros.
GIFTS_TO_ESTATES = 183.0 / 519.0
# Three givers in four are richer than the median household (Insee, wealth survey 2023-2024: first quartile of
# givers' net wealth 216,200 EUR, median of everyone 148,100). Drawn here in the richer half of their age.
PARTS = 2.0  # heirs of one estate, receivers of one gift. Assumption: two children
# The rich leave more to people who are already better off. Our calculation: parent and child skill (0.45)
# times skill and wealth (0.45); provisional like them.
PARENTS_IN_WEALTH = 0.20


def _means(x: np.ndarray, group: np.ndarray, w: np.ndarray, n: int) -> np.ndarray:
    return np.bincount(group, w * x, n) / np.maximum(np.bincount(group, w, n), 1e-9)


def _saving_groups(pop: Population) -> tuple[np.ndarray, np.ndarray]:
    age = np.searchsorted(SAVING_AGES, pop.age_a, side="right") - 1
    return np.maximum(age, 0), np.minimum((5.0 * living_standard_rank(pop)).astype(int), 4)


def saving_rates(pop: Population) -> tuple[np.ndarray, np.ndarray]:
    """Factors by age and by fifth whose product gives both published tables in this population."""
    age, fifth = _saving_groups(pop)
    w = pop.weight * pop.income
    a, f = SAVING_BY_AGE.copy(), np.ones(5)
    for _ in range(50):
        f *= SAVING_BY_FIFTH / _means(a[age] * f[fifth], fifth, w, 5)
        a *= SAVING_BY_AGE / _means(a[age] * f[fifth], age, w, a.size)
    return a, f


def save(pop: Population, rates: tuple[np.ndarray, np.ndarray]) -> None:
    age, fifth = _saving_groups(pop)
    drift = np.exp(np.interp(pop.age_a, DRIFT_AGES, DRIFT))
    pop.wealth = pop.wealth * drift + rates[0][age] * rates[1][fifth] * pop.income


def _age_group(pop: Population) -> np.ndarray:
    return np.maximum(np.searchsorted(AGES, pop.age_a, side="right") - 1, 0)


def receive(
    pop: Population,
    weight: np.ndarray,
    amount: np.ndarray,
    ages: np.ndarray,
    rng: np.random.Generator,
) -> Population:
    """Hand each amount, in ``PARTS`` equal parts, to households of the published ages.

    One estate goes to its own heirs: sharing the total between everyone who inherits in the year
    would dissolve large fortunes. Records do not stand for the same number of households: heirs are
    cut where needed (``pair``), as couples are."""
    real = (weight > 0.0) & (amount > 0.0)
    weight, amount = weight[real] * PARTS, amount[real] / PARTS
    if weight.size == 0:
        return pop
    group = _age_group(pop)
    here = np.bincount(group, pop.weight, len(AGES))
    goal = np.where(here > 0.0, ages, 0.0)
    p = np.minimum(weight.sum() * goal / goal.sum() / np.maximum(here, 1e-9), 0.9)[group]
    # A margin, so that the last estates find someone; whoever is left over receives nothing
    heirs = np.flatnonzero(happens(np.minimum(1.02 * p, 1.0), pop.weight, rng))
    if heirs.size == 0:
        return pop
    spread = np.sqrt(1.0 - PARENTS_IN_WEALTH**2)
    order = np.argsort(
        -PARENTS_IN_WEALTH * pop.skill_a[heirs] - spread * rng.standard_normal(heirs.size)
    )
    heirs = heirs[order]
    rich = np.argsort(-amount, kind="stable")
    place = np.empty(rich.size)
    cum = np.cumsum(weight[rich])
    place[rich] = _norm_ppf(np.clip(1.0 - (cum - 0.5 * weight[rich]) / cum[-1], 1e-6, 1.0 - 1e-6))
    # Heirs are in order of skill, blurred; estates in order of size: only their link is kept
    estate = np.argsort(-PARENTS_IN_WEALTH * place - spread * rng.standard_normal(place.size))
    row, gift, size = pair(pop.weight[heirs], weight[estate])
    richer = pop.take(heirs[row], size)
    richer.wealth = richer.wealth + amount[estate][gift] * weight.sum() / size.sum()
    left = pop.weight.copy()
    np.subtract.at(left, heirs[row], size)
    rest = np.flatnonzero(left > 1e-9 * pop.weight)
    return concat([pop.take(rest, left[rest]), richer])


def give(
    pop: Population, estates: np.ndarray, amount: np.ndarray, rng: np.random.Generator
) -> tuple[Population, float]:
    """Gifts between the living, in proportion to the estates of the year. Returns their total."""
    total = GIFTS_TO_ESTATES * float(np.sum(estates * amount))
    number = GIFTS_TO_ESTATES * float(estates.sum())
    if total <= 0.0:
        return pop, 0.0
    group = _age_group(pop)
    able = np.zeros(pop.n, bool)
    for g in np.unique(group):
        m = np.flatnonzero(group == g)
        able[m] = rank(pop.wealth[m], pop.weight[m]) > 0.5
    here = np.bincount(group, pop.weight * able, len(AGES))
    p = able * np.minimum(number * GIVERS / GIVERS.sum() / np.maximum(here, 1e-9), 1.0)[group]
    givers = np.flatnonzero(happens(p, pop.weight, rng))
    owned = float(np.sum(pop.weight[givers] * pop.wealth[givers]))
    if owned <= 0.0:
        return pop, 0.0
    # The same share of their wealth for all of them, half at most
    share = min(total / owned, 0.5)
    given = share * pop.wealth[givers]
    weight = pop.weight[givers].copy()
    pop.wealth[givers] -= given
    return receive(pop, weight, given, RECEIVERS_OF_GIFTS, rng), float(np.sum(weight * given))


@dataclass(frozen=True)
class Shape:
    """How unequal wealth is, read from the base year and kept, as is done for pay: each year decides who
    holds which place, not how far apart the places are. Without it the share of the top 1 % fell from
    20 to 12 % by 2056, since saving out of taxed income says nothing of what large fortunes earn. In
    Insee's surveys that share hardly moves. An assumption for the future."""

    places: np.ndarray
    wealth: np.ndarray  # relative to the mean

    @classmethod
    def of(cls, pop: Population) -> Shape:
        order = np.argsort(pop.wealth, kind="stable")
        mean = pop.total(pop.wealth) / pop.weight.sum()
        return cls(rank(pop.wealth, pop.weight)[order], pop.wealth[order] / mean)

    def apply(self, pop: Population, total: float) -> None:
        pop.wealth = np.interp(rank(pop.wealth, pop.weight), self.places, self.wealth)
        pop.wealth *= total / pop.total(pop.wealth)


@dataclass(frozen=True)
class Returns:
    """How income follows wealth, read from the base year. Taxed capital income is proportional to
    financial wealth above a floor (small savings are in tax-free accounts), rents to a power of
    property. Kept as rules, not as a yield fixed for life: a yield would stay with the people who
    were rich in 2026 and grow old with them, and those who save later would never receive any.

    The floor moves so that the 1 % of households with the highest income keep their share of capital
    income. Left alone, high incomes and large portfolios drift apart in the simulation: over 2015-2023 the
    share of the top 1 % in all income fell when it rose (docs/BACKTEST.md). Nothing makes it rise."""

    floor: float  # EUR, in the first year
    rent_power: float
    top_share: float  # of capital income, received by the 1 % of households with the highest income

    @classmethod
    def of(cls, pop: Population) -> Returns:
        base = _taxable_wealth(pop)
        paid = pop.capital_income > 0.0
        slope, start = np.polyfit(base[paid], pop.capital_income[paid], 1)
        lets = (pop.rents > 0.0) & (pop.property_value > 1.0)
        power = np.polyfit(np.log(pop.property_value[lets]), np.log(pop.rents[lets]), 1)[0]
        return cls(float(-start / slope), float(power), _top_share(pop, pop.capital_income))

    def apply(self, pop: Population, growth: float, capital: float, rents: float) -> None:
        """Income of the year, in place; national totals are given, the floor keeps the top 1 %'s share."""
        let = np.where(pop.owner, np.maximum(pop.property_value, 0.0), 0.0) ** self.rent_power
        pop.rent_yield = let * (rents / pop.total(let)) / pop.wealth
        fin, base = pop.wealth * (1.0 - pop.property_share), _taxable_wealth(pop)

        def spread(floor: float) -> np.ndarray:
            above = np.maximum(base - floor, 0.0)
            return above * (capital / pop.total(above))

        # A higher floor leaves more to the top; under the largest fortune, or nobody would be paid.
        low, high = 0.0, min(20.0 * self.floor * growth, 0.999 * float(base.max()))
        if not _top_share(pop, spread(high)) >= self.top_share:
            raise ValueError("no floor leaves the top 1 % its share of income from capital")
        for _ in range(30):
            floor = 0.5 * (low + high)
            if _top_share(pop, spread(floor)) < self.top_share:
                low = floor
            else:
                high = floor
        pop.capital_yield = spread(floor) / np.maximum(fin, 1.0)


def _top_share(pop: Population, capital: np.ndarray) -> float:
    """Share of ``capital`` income received by the 1 % of households with the highest income, it included."""
    income = pop.income - pop.capital_income + capital
    return pop.total(capital * (rank(income, pop.weight) >= 0.99)) / pop.total(capital)


def _taxable_wealth(pop: Population) -> np.ndarray:
    return pop.wealth * (1.0 - pop.property_share) * np.exp(pop.return_luck)


# Households by age of the reference person, 25-34 to 85-90, 2026: the same mix is used for Insee's surveys and
# for the model, so that ageing alone does not move the mean
_MIX = np.array([0.132, 0.174, 0.185, 0.187, 0.159, 0.123, 0.040])


def _relative_wealth(pop: Population, starts: list[int]) -> np.ndarray:
    """Mean wealth of ten-year age groups, relative to all households aged 25 to 90."""

    def mean(low: int, high: int) -> float:
        m = (pop.age_a >= low) & (pop.age_a < high)
        return float(np.average(pop.wealth[m], weights=pop.weight[m]))

    everyone = np.dot(_MIX, [mean(a, min(a + 10, 91)) for a in range(25, 95, 10)]) / _MIX.sum()
    return np.array([mean(a, a + 10) for a in starts]) / everyone


def cohort_growth(before: Population, after: Population) -> np.ndarray:
    """What ``COHORT_GROWTH`` measures, between two years of the simulation."""
    years = after.year - before.year
    then = _relative_wealth(before, [25, *COHORTS])
    now = _relative_wealth(after, [25, *(a + years for a in COHORTS)])
    return np.log(now / then) / years
