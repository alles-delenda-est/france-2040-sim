"""When each person leaves for retirement, and what another legal age changes, person by person.

One lasting number per adult, ``career`` (their place, from 0 to 1, in the order in which a
generation completes the required number of years), gives the age at which the career is complete.
The rules then decide the age of retirement: long careers, disability at 62, legal age, complete
career later, penalty, 67. ``legal_age_change`` applies two laws to ONE population of a given year:
no second simulation, so the difference carries little noise.
Sources and checks: docs/HOUSEHOLD_POPULATION.md, "Legal age".
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from france_2040.config import START_YEAR
from france_2040.macro.age_indexation import years_added_for_generation
from france_2040.panel.generator import _norm_ppf

from .households import (
    Population,
    career_draw,
    new_pension,
    pension_mean_eur,
)

# --- the law, by generation ------------------------------------------------------------------------

REFERENCE_LEGAL_AGE = 64.0
_GENERATIONS = np.arange(1960, 1971)
# Legal age, age for long careers begun before 20, quarters for a full pension, after the 2026 social
# security budget act (COR, June 2026, tables 1.4 and 1.5; averages of the months of each year)
_LEGAL = np.array([62, 62.08, 62.5, 62.75, 62.75, 62.94, 63.25, 63.5, 63.75, 64, 64])
_LONG = np.array([60, 60, 60, 60.08, 60.25, 60.44, 60.75, 61, 61.25, 61.75, 62])
_QUARTERS = np.array([167, 168.3, 169, 170, 170, 170.75, 172, 172, 172, 172, 172])
UNFIT_AGE = 62.0  # disability and unfitness for work: kept at 62 by the 2023 reform
FULL_RATE_AGE = 67.0
FIRST_EXIT, LAST_EXIT = (
    59,
    70,
)  # nobody leaves before or after; 3 % leave before 59 (DREES, end of 2024)
FIRST_GENERATION = 1965  # first one a new legal age applies to
RAMP_GENERATIONS = 5  # it is reached in five generations, as 64 is under current law
# Quarters validated by 30, by generation (DREES, EIC): the later the start, the later the end
_Q30_YEARS = np.arange(1954, 1983, 2)
_Q30 = np.array(
    [41.99, 41.33, 40.37, 39.32, 38.0, 37.0, 35.22, 34.94, 34.03, 33.14, 31.75, 31.64]
    + [31.63, 32.47, 32.19]
)
# Share of the later start made up afterwards. Between the generations of 1946 and 1972, men validate
# as many quarters from 30 to 49 (about 65): nothing is made up. Women gain 7.9 (55.8 to 63.7), that is
# 3.6 over the 12 generations from 1960, against 5.9 lost before 30 (DREES 2026, sheet 12). Calculation.
CATCH_UP_WOMEN, CATCH_UP_MEN = 0.6, 0.0


# Shares retired by age say who is short of years at 67, not by how much. Set so that people who leave at
# 67 have 57 % of the years required on average (DREES, EIR 2020, born in 1953)
INCOMPLETE = 3.4


def legal_age(generation: np.ndarray) -> np.ndarray:
    """Current law, by year of birth."""
    return np.interp(generation, _GENERATIONS, _LEGAL)


def _phase(generation: np.ndarray, ramp: int) -> np.ndarray:
    return np.clip((np.asarray(generation) - FIRST_GENERATION + 1.0) / ramp, 0.0, 1.0)


def _moved(generation: np.ndarray, target: float, ramp: int, index_share: float) -> np.ndarray:
    """Years that a reform adds to the legal age of each generation: ``target`` instead of 64, reached
    in ``ramp`` generations, then a share of the gains in life expectancy (macro/age_indexation.py)."""
    gap = (target - REFERENCE_LEGAL_AGE) * _phase(generation, ramp)
    if index_share:
        gap = gap + years_added_for_generation(generation, target, index_share)
    return gap


# --- routes to retirement --------------------------------------------------------------------------

EARLY, LONG_CAREER, UNFIT, AT_LEGAL_AGE, LATER, PENALTY, AT_67 = range(7)


@dataclass(frozen=True)
class Behaviour:
    """One sex. ``early`` and ``unfit``: shares of a generation (DREES, EIR 2020, born in 1953). The
    others are set together on the shares retired at each age at the end of 2024 (DREES, Ancètre)."""

    early: float  # military and civil servants in hazardous jobs
    unfit: float  # disability, unfitness for work
    middle: float  # median age at which the career is complete, generation 1960
    spread: float
    tail: float  # how much more spread out above the median
    long_career: float  # share of careers complete before the legal age that open the early exit
    wait: float  # share who stay after the legal age with a complete career
    wait_years: float
    penalty: float  # share of the others who leave at the legal age all the same
    after_67: float


# Fit on 22 shares (59 to 69, end of 2024) and, by sex, five shares of routes (DREES, EIR 2020). The widest
# gap is about 3 points (men at 60). COR's ages by generation and Destinie were not used.
WOMEN = Behaviour(0.035, 0.161, 61.9, 3.30, 1.24, 0.28, 0.53, 1.96, 0.25, 0.68)
MEN = Behaviour(0.059, 0.135, 60.7, 2.69, 0.96, 0.52, 0.61, 2.20, 0.22, 0.58)

_FINE = 1e4  # ``career`` holds two numbers: the place, then a second one in the later decimals


def even_careers(place: np.ndarray, weight: np.ndarray | None = None) -> np.ndarray:
    """``career`` for people whose places are given in order: their second numbers are spread evenly
    whatever the slice, so that a hundred records retire as the whole generation would. Records of the
    richest stand for few people: they are counted apart, so as not to disturb the others."""
    turn = np.arange(place.size)
    if weight is not None and place.size:
        light = weight < 0.25 * np.average(weight, weights=weight)
        turn = np.where(light, np.cumsum(light), np.cumsum(~light))
    second = np.mod(turn * 0.6180339887 + 0.5, 1.0)
    return (np.floor(place * _FINE) + np.clip(second, 1e-6, 1.0 - 1e-6)) / _FINE


def _second(u: np.ndarray, k: int) -> np.ndarray:
    """A number in (0, 1) unrelated to the place; one ``k`` for each use."""
    return np.mod(np.asarray(u) * _FINE * k, 1.0)


def birthday(u: np.ndarray) -> np.ndarray:
    """Share of a year since the last birthday on 1 January."""
    return _second(u, 53)


def complete_career_age(u: np.ndarray, woman: np.ndarray, generation: np.ndarray) -> np.ndarray:
    """Age at which the person has the years required, if they go on validating four quarters a year."""
    z = _norm_ppf(np.clip(u, 1e-4, 1 - 1e-4))
    out = np.empty(np.shape(z))
    for b, m in ((WOMEN, woman), (MEN, ~woman)):
        out[m] = b.middle + b.spread * z[m] * (1.0 + b.tail * np.maximum(z[m], 0.0))
    g = np.asarray(generation, dtype=float)
    later_start = np.interp(1960, _Q30_YEARS, _Q30) - np.interp(g, _Q30_YEARS, _Q30)
    more = np.interp(g, _GENERATIONS, _QUARTERS) - _QUARTERS[0]
    catch_up = np.where(woman, CATCH_UP_WOMEN, CATCH_UP_MEN)
    out = out + ((1.0 - catch_up) * later_start + more) / 4.0
    return np.where(out > FULL_RATE_AGE, FULL_RATE_AGE + INCOMPLETE * (out - FULL_RATE_AGE), out)


def retirement(
    u: np.ndarray,
    woman: np.ndarray,
    generation: np.ndarray,
    new_legal_age: float = REFERENCE_LEGAL_AGE,
    *,
    long_careers_move: bool = True,
    ramp: int = RAMP_GENERATIONS,
    index_share: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Age of retirement and route of each person. ``new_legal_age`` replaces 64; ``index_share`` of
    the gains in life expectancy then adds to it."""
    u, woman = np.asarray(u, dtype=float), np.asarray(woman).astype(bool)
    g = np.asarray(generation, dtype=float)
    now = legal_age(g)
    gap = _moved(g, new_legal_age, ramp, index_share)
    new = now + gap
    early = np.interp(g, _GENERATIONS, _LONG)
    if long_careers_move:
        early = np.maximum(early + gap, 58.0)
    early = np.minimum(early, new)
    done = complete_career_age(u, woman, g)

    def by_sex(name: str) -> np.ndarray:
        return np.where(woman, getattr(WOMEN, name), getattr(MEN, name))

    status, stay, long_, late = (_second(u, k) for k in (1, 7, 19, 31))
    p_early, p_unfit = by_sex("early"), by_sex("unfit")
    # Regular careers. People choose from their situation under current law: whoever stays on after
    # the legal age for reasons of their own is only caught by a new one above that age
    waits = stay < by_sex("wait")
    delay = -by_sex("wait_years") * np.log(1.0 - np.clip(stay / by_sex("wait"), 0.0, 0.98))
    wish = np.where(waits, np.maximum(now, done) + delay, 0.0)
    complete = done <= now
    leaves_anyway = ~complete & (stay > 1.0 - by_sex("penalty"))
    age = np.maximum(
        new, np.where(complete, np.maximum(done, wish), np.minimum(done, FULL_RATE_AGE))
    )
    age = np.where(leaves_anyway, new, age)
    route = np.select(
        [leaves_anyway, ~complete & (done >= FULL_RATE_AGE), age > new + 1e-9],
        [PENALTY, AT_67, LATER],
        AT_LEGAL_AGE,
    )
    tail = (route == AT_67) & (late < by_sex("after_67"))
    used = np.clip(late / by_sex("after_67"), 0.0, 1.0)
    age = np.where(tail, age - 1.5 * np.log(1.0 - 0.95 * used), age)
    # Long careers: fixed on current law, so that the same people keep the right under any other
    long_career = (done <= now) & (long_ < by_sex("long_career"))
    long_exit = np.minimum(np.maximum(early, done), new)
    route = np.where(long_career, LONG_CAREER, route)
    age = np.where(long_career, long_exit, age)
    unfit = status < p_early + p_unfit
    age = np.where(unfit, np.minimum(UNFIT_AGE, new), age)
    route = np.where(unfit, UNFIT, route)
    first = status < p_early
    return np.where(first, 59.0, age), np.where(first, EARLY, route)


# --- the population --------------------------------------------------------------------------------


def even_out_careers(pop: Population, ages: np.ndarray) -> None:
    """Spread ``career`` evenly within each age and sex, in place, keeping the order: each generation
    then retires as the table says, whatever the draw."""
    age = np.concatenate([pop.age_a, pop.age_b])
    woman = np.concatenate([pop.woman_a, pop.woman_b]).astype(bool)
    career = np.concatenate([pop.career_a, pop.career_b])
    weight = np.concatenate([pop.weight, pop.weight])
    for a in ages:
        for sex in (woman, ~woman):
            m = np.flatnonzero((age == a) & sex)
            if m.size:
                m = m[np.argsort(career[m], kind="stable")]
                w = weight[m]
                career[m] = even_careers((np.cumsum(w) - 0.5 * w) / w.sum(), w)
    pop.career_a, pop.career_b = career[: pop.n].copy(), career[pop.n :].copy()


def start_careers(pop: Population) -> None:
    """Careers of the base year, in place. Who is already retired comes from the base year's own
    table: within each age and sex, they get the careers that end first. Nothing else is touched."""
    for s in ("a", "b"):
        setattr(pop, f"career_{s}", career_draw(pop, s))
    age = np.concatenate([pop.age_a, pop.age_b])
    woman = np.concatenate([pop.woman_a, pop.woman_b]).astype(bool)
    career = np.concatenate([pop.career_a, pop.career_b])
    retired = np.concatenate([pop.retired_a, pop.retired_b]).astype(bool)
    weight = np.concatenate([pop.weight, pop.weight])
    grid = even_careers((np.arange(5_000) + 0.5) / 5_000)
    for a in range(60, LAST_EXIT + 1):
        for sex in (True, False):
            leaves, _ = retirement(
                grid, np.full(grid.size, sex), np.full(grid.size, pop.year - 1 - a)
            )
            soonest = grid[np.argsort(leaves - birthday(grid), kind="stable")]
            m = np.flatnonzero((age == a) & (woman == sex))
            if m.size:
                m = m[np.lexsort((career[m], ~retired[m]))]
                place = (np.cumsum(weight[m]) - 0.5 * weight[m]) / weight[m].sum()
                career[m] = soonest[(place * grid.size).astype(int)]
    pop.career_a, pop.career_b = career[: pop.n].copy(), career[pop.n :].copy()


# --- pensions --------------------------------------------------------------------------------------

PENALTY_PER_YEAR = 0.05  # 1.25 % a quarter, for at most five years; the same for the bonus
# One more year for someone whose career is complete. Points of supplementary schemes: 1/43 of the 43 %
# of the pension they pay (DREES, EIR 2020), 1.0 %. A better reference pay: about 0.5 % (assumption: a last
# year a quarter to a half above the worst of the best 25, at work two times in three or more).
MORE_PER_YEAR_COMPLETE = 0.015  # range 0.010 to 0.030
# Pension of each route compared with everyone of the same sex, once years, penalty and bonus are
# taken out: what is left is mostly pay (DREES, EIR 2020, born in 1953). Calculation.
#          early  long  unfit legal later penalty at 67
_LEVEL = np.array([1.25, 1.02, 0.66, 0.98, 1.10, 1.05, 0.90])


def pension_factor(
    age: np.ndarray,
    route: np.ndarray,
    complete: np.ndarray,
    generation: np.ndarray,
    legal: np.ndarray,
) -> np.ndarray:
    """Pension compared with a complete career at the same pay."""
    years = np.interp(generation, _GENERATIONS, _QUARTERS) / 4.0
    short = np.maximum(complete - age, 0.0)
    part = np.clip(1.0 - short / years, 0.15, 1.0)
    regular = np.isin(route, (AT_LEGAL_AGE, LATER, PENALTY))
    minus = PENALTY_PER_YEAR * np.clip(np.minimum(short, FULL_RATE_AGE - age), 0.0, 5.0)
    extra = np.clip(age - np.maximum(complete, legal), 0.0, 8.0)
    beyond = np.clip(age - complete, 0.0, 10.0)
    rate = 1.0 + np.where(regular, PENALTY_PER_YEAR * extra - minus, 0.0)
    return part * rate * (1.0 + MORE_PER_YEAR_COMPLETE * beyond) * _LEVEL[route]


# Spread of pensions between people with the same career (log). With careers, new pensions have a Gini
# of 0.32, a ninth decile 1.97 times the median and 5.0 times the first decile; DREES, born in 1953:
# 0.345, 1.94 and 6.8. Without careers: 0.295, 1.99 and 4.0
PAY_SPREAD = 0.40


@lru_cache(maxsize=2)
def _factor_mean(woman: bool) -> float:
    """Mean of the factor for the generation of 1960: DREES's mean by sex is that of everyone."""
    u = even_careers((np.arange(4_000) + 0.5) / 4_000)
    w, g = np.full(u.size, woman), np.full(u.size, 1960)
    age, route = retirement(u, w, g)
    done = complete_career_age(u, w, g)
    return float(np.mean(pension_factor(age, route, done, g, legal_age(g))))


def first_pension(pop: Population, side: str, factor: np.ndarray, mean_eur: float) -> np.ndarray:
    """Yearly pension on leaving: DREES's mean by sex, a part that comes from the career (``factor``)
    and one that comes from pay."""
    woman = getattr(pop, f"woman_{side}").astype(bool)
    pay = new_pension(
        woman, getattr(pop, f"skill_{side}"), getattr(pop, f"luck_{side}"), mean_eur, PAY_SPREAD
    )
    return pay * factor / np.where(woman, _factor_mean(True), _factor_mean(False))


@dataclass(frozen=True)
class Situation:
    """Where the adults of one side stand on 1 January under one law."""

    age: np.ndarray  # of retirement
    gone: np.ndarray  # that age is reached
    factor: np.ndarray  # of the pension
    level: np.ndarray  # that part of the factor which comes from pay
    early_start: np.ndarray  # leaves early for a long career or a hazardous job


def situation(
    pop: Population,
    side: str,
    target: float = REFERENCE_LEGAL_AGE,
    long_careers_move: bool = True,
    ramp: int = RAMP_GENERATIONS,
    index_share: float = 0.0,
) -> Situation:
    u, woman = getattr(pop, f"career_{side}"), getattr(pop, f"woman_{side}").astype(bool)
    now = getattr(pop, f"age_{side}")
    g = pop.year - 1 - now
    rule = {"long_careers_move": long_careers_move, "ramp": ramp, "index_share": index_share}
    age, _ = retirement(u, woman, g, target, **rule)
    # The route under current law: another law changes when people leave, not what they were paid
    _, route = retirement(u, woman, g)
    law = legal_age(g) + _moved(g, target, ramp, index_share)
    factor = pension_factor(age, route, complete_career_age(u, woman, g), g, law)
    gone = (now >= 0) & (age <= now + birthday(u))
    return Situation(age, gone, factor, _LEVEL[route], np.isin(route, (EARLY, LONG_CAREER)))


def new_pension_mean(year: int, real_wage_growth: float, follows_wages: float) -> float:
    return pension_mean_eur() * (1.0 + real_wage_growth) ** (follows_wages * (year - START_YEAR))


# --- another legal age -----------------------------------------------------------------------------

# What people do in the year, in ``LegalAgeChange.status_*``
UNCHANGED, WORK, UNEMPLOYED, OTHER_BENEFIT, NO_INCOME, RETIRED = range(6)
STATUS = ("unchanged", "work", "unemployed", "other_benefit", "no_income", "retired")

# What people held back do: at work, unemployed, on sickness, disability or minimum income, nothing.
# "legal": people who would have left at the legal age or later.
#   central: those born in 1954 who left at the legal age, the year before: 41, 19, 24, 15 (DREES 2026,
#     sheet 21, table 1), less the unfit for work, 38 % of them, who keep 62. Calculation. The 5 % on
#     other benefits, out of the 16 % neither at work nor unemployed, are an assumption.
#   low: 2010 reform, long careers aside (IPP, report 61, 2025, summary): half at work, a quarter on
#     unemployment benefit. It still holds the unfit. The last quarter is split as in the DREES table.
#   high: women, 2010 reform: 16 points at work, 6 unemployed (Dubois and Koubi, Insee Analyses 30).
# "long": early exits, DREES table: 93, 4, 1, 2. low: everyone born in 1954 (71, 10, 7, 11).
HELD_BACK = {
    "legal": {
        "low": (0.50, 0.25, 0.15, 0.10),
        "central": (0.66, 0.18, 0.05, 0.11),
        "high": (0.73, 0.27, 0.0, 0.0),
    },
    "long": {
        "low": (0.71, 0.10, 0.07, 0.12),
        "central": (0.93, 0.04, 0.01, 0.02),
        "high": (0.93, 0.04, 0.01, 0.02),
    },
}
# Average benefit of those paid because of a later legal age, EUR a year. Studies of a rise from 62 to 64,
# in 2019 euros: 84,000 more people on unemployment benefit for 1.3 Md (Dares, COR document 11, January
# 2022); 260,000 on disability pensions or minimum income for 2.6 Md (DREES, document 10). Raised by 18 %
# (prices, 2019 to 2026, approximate) and, later, with pay.
UNEMPLOYMENT_BENEFIT_EUR = 1.18 * 1.3e9 / 84_000
OTHER_BENEFIT_EUR = 1.18 * 2.63e9 / 260_000


@dataclass(frozen=True)
class LegalAgeChange:
    """One value per household for the reference person (``_a``) and the partner (``_b``).

    ``retired``, ``pension``, ``wage``, ``jobless`` and ``months`` are complete: they can replace the
    population's own (``apply``). ``status`` is ``UNCHANGED`` for those whose retirement does not
    move; the pension of someone already retired can still differ, because they left later or earlier.
    """

    legal_age: float
    case: str
    retired_a: np.ndarray
    retired_b: np.ndarray
    pension_a: np.ndarray
    pension_b: np.ndarray
    status_a: np.ndarray
    status_b: np.ndarray
    wage_a: np.ndarray
    wage_b: np.ndarray
    jobless_a: np.ndarray
    jobless_b: np.ndarray
    months_a: np.ndarray
    months_b: np.ndarray
    # Sickness or disability benefit, EUR a year: ``Population`` has no such income
    other_benefit_a: np.ndarray
    other_benefit_b: np.ndarray

    def apply(self, pop: Population) -> Population:
        """The same households under the other law (other benefits left out)."""
        new = pop.take(np.arange(pop.n))
        for f in ("retired", "pension", "wage", "jobless", "months"):
            for s in ("a", "b"):
                setattr(new, f"{f}_{s}", getattr(self, f"{f}_{s}").copy())
        return new

    def summary(self, pop: Population) -> dict[str, float]:
        """People held back by status, people let go, and yearly change in amounts, EUR."""
        sides = ("a", "b")
        out = {
            name: sum(pop.total(getattr(self, f"status_{s}") == code) for s in sides)
            for code, name in enumerate(STATUS)
            if code != UNCHANGED
        }
        for f in ("pension", "wage", "jobless"):
            out[f"{f}_eur"] = sum(
                pop.total(getattr(self, f"{f}_{s}") - getattr(pop, f"{f}_{s}")) for s in sides
            )
        out["other_benefit_eur"] = pop.total(self.other_benefit_a + self.other_benefit_b)
        return out


# Pay before retirement, from the pension itself. Median net pension with a complete career, 75.4 % of
# net full-time pay before leaving (DREES 2026, sheet 6, born in 1953); net pension 92.4 % of gross (DREES,
# EIR 2020); gross pay 1.32 times net (Insee Première 2132, private sector, 2025). Calculation.
PAY_PER_PENSION = 0.924 / 0.754 * 1.32
# Part-time jobs among those of people held back by the 2010 reform: 7 points of 16 for women, 3 of 17
# for men (Dubois and Koubi, quoted by Dares, COR document 11, January 2022). They work 0.51 / 0.85 of
# the time of full-time employees over a year (Insee, revenu salarial 2023, 8733097)
PART_TIME_WOMEN, PART_TIME_MEN = 7.0 / 16.0, 3.0 / 17.0
PART_TIME_HOURS = 0.60


def last_pay(pop: Population, side: str, law: Situation, pay_index: float) -> np.ndarray:
    """Yearly gross pay of people about to retire, all at full time: what their pension would be with a
    complete career, over the replacement rate. Ranking them among people at work instead gave pay
    40 % too high: it put them all at the top of the age scale and left out part-time work."""
    # Pay follows wages, new pensions only part of them
    return PAY_PER_PENSION * pay_index * first_pension(pop, side, law.level, pension_mean_eur())


def _split(shares: tuple[float, ...], key: np.ndarray, weight: np.ndarray) -> np.ndarray:
    """Give each person one of the statuses, in these shares by weight: the least attached to work get
    the last ones."""
    order = np.argsort(-key, kind="stable")
    w = weight[order]
    place = (np.cumsum(w) - 0.5 * w) / w.sum()
    out = np.empty(key.size, dtype=np.int64)
    out[order] = WORK + np.minimum(np.searchsorted(np.cumsum(shares), place), len(shares) - 1)
    return out


def work_of_held_back(
    pop: Population,
    side: str,
    held: np.ndarray,
    early_start: np.ndarray,
    case: str,
    rng: np.random.Generator,
    pay_index: float,
    pay: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Status, pay, unemployment benefit and other benefit of people held back by a legal age."""
    status = np.full(pop.n, UNCHANGED)
    key = getattr(pop, f"work_{side}") + 0.5 * rng.standard_normal(pop.n)
    for name, who in (("long", held & early_start), ("legal", held & ~early_start)):
        if who.any():
            status[who] = _split(HELD_BACK[name][case], key[who], pop.weight[who])
    paid = status == UNEMPLOYED
    working = np.flatnonzero(status == WORK)
    woman = getattr(pop, f"woman_{side}").astype(bool)
    hours = np.ones(pop.n)
    for sex, share in ((woman, PART_TIME_WOMEN), (~woman, PART_TIME_MEN)):
        who = working[sex[working]]
        if who.size:
            # The same people whatever the law compared, in the published share by weight
            who = who[np.argsort(_second(getattr(pop, f"career_{side}")[who], 73), kind="stable")]
            w = pop.weight[who]
            hours[who[(np.cumsum(w) - 0.5 * w) / w.sum() < share]] = PART_TIME_HOURS
    # In proportion to pay, around the published average
    mean = np.average(pay[paid], weights=pop.weight[paid]) if paid.any() else 1.0
    return (
        status,
        np.where(status == WORK, pay * hours, 0.0),
        np.where(paid, UNEMPLOYMENT_BENEFIT_EUR * pay_index * pay / mean, 0.0),
        np.where(status == OTHER_BENEFIT, OTHER_BENEFIT_EUR * pay_index, 0.0),
    )


def legal_age_change(
    pop: Population,
    legal_age_target: float,
    rng_seed: int = 0,
    *,
    case: str = "central",
    long_careers_move: bool = True,
    ramp: int = RAMP_GENERATIONS,
    real_wage_growth: float = 0.007,
    new_pension_follows_wages: float = 0.5,
    index_share: float = 0.0,
) -> LegalAgeChange:
    """What a legal age of ``legal_age_target`` instead of 64 changes in ``pop``, a population that
    lived under current law. It applies from people born in 1965 and is reached in ``ramp`` generations;
    ``index_share`` of the later gains in life expectancy then adds to it.

    ``case``: "low", "central" or "high" number of people held back who work. ``rng_seed`` only
    changes who, among people held back, does what. With 64 and no index, nothing changes."""
    if case not in ("low", "central", "high"):
        raise ValueError(f"unknown case {case!r}")
    if not 60.0 <= legal_age_target <= 68.0:
        raise ValueError(f"legal age {legal_age_target} is outside 60 to 68")
    rng = np.random.default_rng([rng_seed, pop.year])
    mean = new_pension_mean(pop.year, real_wage_growth, new_pension_follows_wages)
    index = (1.0 + real_wage_growth) ** (pop.year - START_YEAR)
    out: dict[str, np.ndarray] = {}
    for s in ("a", "b"):
        was, here = getattr(pop, f"retired_{s}").astype(bool), getattr(pop, f"age_{s}") >= 0
        law = situation(pop, s)
        new = situation(pop, s, legal_age_target, long_careers_move, ramp, index_share)
        moved = new.age != law.age
        held, freed = was & law.gone & ~new.gone, here & ~was & new.gone & ~law.gone
        pension = getattr(pop, f"pension_{s}")
        first = first_pension(pop, s, new.factor, mean)
        # Someone who leaves a year later also has the pension of a year with higher pay
        later = (1.0 + real_wage_growth) ** (new_pension_follows_wages * (new.age - law.age))
        # A survivor's part does not depend on one's own career: only the rest changes
        own = np.where(pop.widowed.astype(bool) & (s == "a"), np.minimum(pension, first), pension)
        after = pension + np.where(was & moved, own * (new.factor / law.factor * later - 1.0), 0.0)
        after = np.where(held, pension - own, np.where(freed, pension + first, after))
        status = np.where(freed, RETIRED, UNCHANGED)
        wage, jobless, months = (
            getattr(pop, f"{f}_{s}").astype(float).copy() for f in ("wage", "jobless", "months")
        )
        other = np.zeros(pop.n)
        for x in (wage, jobless, months):
            x[freed] = 0.0
        if held.any():
            pay = last_pay(pop, s, law, index)
            code, earned, paid, sick = work_of_held_back(
                pop, s, held, law.early_start, case, rng, index, pay
            )
            status = np.where(held, code, status)
            wage, jobless, other = (
                np.where(held, x, y) for x, y in ((earned, wage), (paid, jobless), (sick, other))
            )
            months = np.where(held, 12.0 * (code == WORK), months)
        out |= {
            f"retired_{s}": (was & ~held) | freed,
            f"pension_{s}": after,
            f"status_{s}": status,
            f"wage_{s}": wage,
            f"jobless_{s}": jobless,
            f"months_{s}": months,
            f"other_benefit_{s}": other,
        }
    return LegalAgeChange(legal_age=float(legal_age_target), case=case, **out)
