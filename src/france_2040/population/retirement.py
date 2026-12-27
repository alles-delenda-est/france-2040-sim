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

from france_2040.panel.generator import _norm_ppf

from .households import (
    PENSION_SIGMA,
    Population,
    _pay_group,
    career_draw,
    new_pension,
    pension_mean_eur,
    wage_rank_score,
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
FIRST_GENERATION = 1965  # first one a new legal age applies to
RAMP_GENERATIONS = 5  # it is reached in five generations, as 64 is under current law
# Quarters validated by 30, by generation (DREES, EIC): the later the start, the later the end
_Q30_YEARS = np.arange(1954, 1983, 2)
_Q30 = np.array(
    [41.99, 41.33, 40.37, 39.32, 38.0, 37.0, 35.22, 34.94, 34.03, 33.14, 31.75, 31.64]
    + [31.63, 32.47, 32.19]
)
CATCH_UP = 0.5  # share of the later start made up afterwards; checked against COR's projection


def legal_age(generation: np.ndarray) -> np.ndarray:
    """Current law, by year of birth."""
    return np.interp(generation, _GENERATIONS, _LEGAL)


def _phase(generation: np.ndarray, ramp: int) -> np.ndarray:
    return np.clip((np.asarray(generation) - FIRST_GENERATION + 1.0) / ramp, 0.0, 1.0)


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


WOMEN = Behaviour(0.035, 0.161, 62.25, 3.15, 1.09, 0.32, 0.65, 1.63, 0.23, 0.71)
MEN = Behaviour(0.059, 0.135, 61.14, 2.57, 0.77, 0.55, 0.70, 1.91, 0.17, 0.63)


def _spread(u: np.ndarray, k: float) -> np.ndarray:
    """A second number in (0, 1), evenly spread whatever the slice of ``u``."""
    return np.mod(u * k, 1.0)


def birthday(u: np.ndarray) -> np.ndarray:
    """Share of a year since the last birthday on 1 January."""
    return _spread(u, 173.2050808)


def complete_career_age(u: np.ndarray, woman: np.ndarray, generation: np.ndarray) -> np.ndarray:
    """Age at which the person has the years required, if they go on validating four quarters a year."""
    z = _norm_ppf(np.clip(u, 1e-4, 1 - 1e-4))
    out = np.empty(np.shape(z))
    for b, m in ((WOMEN, woman), (MEN, ~woman)):
        out[m] = b.middle + b.spread * z[m] * (1.0 + b.tail * np.maximum(z[m], 0.0))
    g = np.asarray(generation, dtype=float)
    later_start = np.interp(1960, _Q30_YEARS, _Q30) - np.interp(g, _Q30_YEARS, _Q30)
    more = np.interp(g, _GENERATIONS, _QUARTERS) - _QUARTERS[0]
    return out + ((1.0 - CATCH_UP) * later_start + more) / 4.0


def retirement(
    u: np.ndarray,
    woman: np.ndarray,
    generation: np.ndarray,
    new_legal_age: float = REFERENCE_LEGAL_AGE,
    *,
    long_careers_move: bool = True,
    ramp: int = RAMP_GENERATIONS,
) -> tuple[np.ndarray, np.ndarray]:
    """Age of retirement and route of each person. ``new_legal_age`` replaces 64."""
    u, woman = np.asarray(u, dtype=float), np.asarray(woman).astype(bool)
    g = np.asarray(generation, dtype=float)
    now = legal_age(g)
    gap = (new_legal_age - REFERENCE_LEGAL_AGE) * _phase(g, ramp)
    new = now + gap
    early = np.interp(g, _GENERATIONS, _LONG)
    if long_careers_move:
        early = np.maximum(early + gap, 58.0)
    early = np.minimum(early, new)
    done = complete_career_age(u, woman, g)

    def by_sex(name: str) -> np.ndarray:
        return np.where(woman, getattr(WOMEN, name), getattr(MEN, name))

    status, long_, stay, late = (
        _spread(u, k) for k in (37.6180340, 61.4142136, 97.7320508, 139.2360680)
    )
    p_early, p_unfit = by_sex("early"), by_sex("unfit")
    # Regular careers. People choose from their situation under current law: whoever stays on after
    # the legal age for reasons of their own is only caught by a new one above that age
    waits = stay < by_sex("wait")
    delay = -by_sex("wait_years") * np.log(1.0 - np.clip(stay / by_sex("wait"), 0.0, 0.98))
    wish = np.where(waits, np.maximum(now, done) + delay, 0.0)
    complete = done <= np.maximum(now, new)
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
                career[m] = (np.cumsum(w) - 0.5 * w) / w.sum()
    pop.career_a, pop.career_b = career[: pop.n].copy(), career[pop.n :].copy()


def start_careers(pop: Population) -> None:
    """Careers of the base year, in place. Whether each person is already retired comes from the base
    year's own table: people swap careers within their age and sex until those of the retired are
    complete as often as possible. Nothing else is touched."""
    for s in ("a", "b"):
        setattr(pop, f"career_{s}", career_draw(pop, s))
    even_out_careers(pop, np.arange(55, 75))
    age = np.concatenate([pop.age_a, pop.age_b])
    woman = np.concatenate([pop.woman_a, pop.woman_b]).astype(bool)
    career = np.concatenate([pop.career_a, pop.career_b])
    retired = np.concatenate([pop.retired_a, pop.retired_b]).astype(bool)
    leaves, _ = retirement(career, woman, pop.year - 1 - age)
    ready = leaves <= age + birthday(career)
    for a in range(60, 75):
        for sex in (woman, ~woman):
            m = (age == a) & sex
            i, j = np.flatnonzero(m & retired & ~ready), np.flatnonzero(m & ~retired & ready)
            k = min(i.size, j.size)
            career[i[:k]], career[j[:k]] = career[j[:k]], career[i[:k]]
    pop.career_a, pop.career_b = career[: pop.n].copy(), career[pop.n :].copy()


# --- pensions --------------------------------------------------------------------------------------

PENALTY_PER_YEAR = 0.05  # 1.25 % a quarter, for at most five years; the same for the bonus
# A year more for someone with a complete career: only Agirc-Arrco points, 1/43 of the 43 % of the
# pension that comes from supplementary schemes (DREES, EIR 2020). Calculation.
MORE_PER_YEAR_COMPLETE = 0.010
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


@lru_cache(maxsize=2)
def _factor_scale(woman: bool) -> tuple[float, float]:
    """Mean of the factor for the generation of 1960, and the spread of pay left beside it."""
    u = (np.arange(4_000) + 0.5) / 4_000
    w, g = np.full(u.size, woman), np.full(u.size, 1960)
    age, route = retirement(u, w, g)
    f = pension_factor(age, route, complete_career_age(u, w, g), g, legal_age(g))
    return float(f.mean()), float(np.sqrt(max(PENSION_SIGMA**2 - np.var(np.log(f)), 0.04)))


def first_pension(pop: Population, side: str, factor: np.ndarray, mean_eur: float) -> np.ndarray:
    """Yearly pension on leaving: DREES's mean by sex and spread between people, part of it from
    careers (``factor``) and the rest from pay."""
    woman = getattr(pop, f"woman_{side}").astype(bool)
    scale, sigma = (
        np.where(woman, a, b) for a, b in zip(_factor_scale(True), _factor_scale(False))
    )
    pay = new_pension(
        woman, getattr(pop, f"skill_{side}"), getattr(pop, f"luck_{side}"), mean_eur, sigma
    )
    return pay * factor / scale


@dataclass(frozen=True)
class Situation:
    """Where the adults of one side stand on 1 January under one law."""

    age: np.ndarray  # of retirement
    gone: np.ndarray  # that age is reached
    factor: np.ndarray  # of the pension
    early_start: np.ndarray  # leaves early for a long career or a hazardous job


def situation(
    pop: Population,
    side: str,
    target: float = REFERENCE_LEGAL_AGE,
    long_careers_move: bool = True,
    ramp: int = RAMP_GENERATIONS,
) -> Situation:
    u, woman = getattr(pop, f"career_{side}"), getattr(pop, f"woman_{side}").astype(bool)
    now = getattr(pop, f"age_{side}")
    g = pop.year - 1 - now
    age, route = retirement(u, woman, g, target, long_careers_move=long_careers_move, ramp=ramp)
    law = legal_age(g) + (target - REFERENCE_LEGAL_AGE) * _phase(g, ramp)
    factor = pension_factor(age, route, complete_career_age(u, woman, g), g, law)
    gone = (now >= 0) & (age <= now + birthday(u))
    return Situation(age, gone, factor, np.isin(route, (EARLY, LONG_CAREER)))


def new_pension_mean(year: int, real_wage_growth: float, follows_wages: float) -> float:
    return pension_mean_eur() * (1.0 + real_wage_growth) ** (follows_wages * (year - 2026))


# --- another legal age -----------------------------------------------------------------------------

# What people do in the year, in ``LegalAgeChange.status_*``
UNCHANGED, WORK, UNEMPLOYED, OTHER_BENEFIT, NO_INCOME, RETIRED = range(6)
STATUS = ("unchanged", "work", "unemployed", "other_benefit", "no_income", "retired")

# What people held back do: at work, unemployed, on sickness, disability or minimum income, nothing.
# "legal": people who leave at the legal age or later. Central: what those born in 1954 who left at the
# legal age did the year before (DREES 2026, sheet 21, table 1: 41, 19, 24, 15), without the 38 % unfit
# for work, who keep 62. Low: only the sick are taken out. High: women, 2010 reform (Dubois and Koubi,
# Insee Analyses 30: 16 points at work, 6 unemployed). "long": careers begun early, same table (93, 4,
# 1, 2); low: everyone born in 1954. The 5 % on other benefits are an assumption.
HELD_BACK = {
    "legal": {
        "low": (0.54, 0.25, 0.05, 0.16),
        "central": (0.66, 0.18, 0.05, 0.11),
        "high": (0.73, 0.27, 0.0, 0.0),
    },
    "long": {
        "low": (0.71, 0.10, 0.07, 0.12),
        "central": (0.93, 0.04, 0.01, 0.02),
        "high": (0.93, 0.04, 0.01, 0.02),
    },
}
# Disability pension, category 2: half of former pay up to the social security ceiling of 2026
DISABILITY_SHARE, CEILING_EUR = 0.5, 48_060.0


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


def _pay_if_at_work(pop: Population, side: str) -> np.ndarray:
    """Full-year pay each adult would have: that of people at work with the same place in the ranking."""
    minors = _pay_group(pop)
    score, wage = [], []
    for s in ("a", "b"):
        x = wage_rank_score(
            getattr(pop, f"age_{s}"),
            getattr(pop, f"woman_{s}").astype(bool),
            getattr(pop, f"skill_{s}"),
            getattr(pop, f"luck_{s}"),
            minors,
        )
        if s == side:
            own = x
        m = (getattr(pop, f"months_{s}") == 12) & (getattr(pop, f"age_{s}") < 65)
        score.append(x[m])
        wage.append(getattr(pop, f"wage_{s}")[m])
    score, wage = np.concatenate(score), np.concatenate(wage)
    order = np.argsort(score, kind="stable")
    # Same ranking for both, so that a few single parents do not make the curve go down
    return np.interp(own, score[order], np.sort(wage))


def _benefit_per_euro(pop: Population) -> float:
    """Unemployment benefit for a full year, per euro of full-year pay (median of those paid)."""
    ratios = []
    for s in ("a", "b"):
        m = getattr(pop, f"jobless_{s}") > 0.0
        off = 1.0 - getattr(pop, f"months_{s}")[m] / 12.0
        ratios.append(getattr(pop, f"jobless_{s}")[m] / off / _pay_if_at_work(pop, s)[m])
    all_ = np.concatenate(ratios)
    return float(np.median(all_)) if all_.size else 0.57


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
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Status, pay, unemployment benefit and other benefit of people held back by a legal age."""
    status = np.full(pop.n, UNCHANGED)
    key = getattr(pop, f"work_{side}") + 0.5 * rng.standard_normal(pop.n)
    for name, who in (("long", held & early_start), ("legal", held & ~early_start)):
        if who.any():
            status[who] = _split(HELD_BACK[name][case], key[who], pop.weight[who])
    pay = _pay_if_at_work(pop, side)
    other = DISABILITY_SHARE * np.minimum(pay, CEILING_EUR)
    return (
        status,
        np.where(status == WORK, pay, 0.0),
        np.where(status == UNEMPLOYED, _benefit_per_euro(pop) * pay, 0.0),
        np.where(status == OTHER_BENEFIT, other, 0.0),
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
) -> LegalAgeChange:
    """What a legal age of ``legal_age_target`` instead of 64 changes in ``pop``, a population that
    lived under current law. It applies from people born in 1965 and is reached in ``ramp`` generations.

    ``case``: "low", "central" or "high" number of people held back who work. ``rng_seed`` only
    changes who, among people held back, does what. With 64, nothing changes."""
    if case not in ("low", "central", "high"):
        raise ValueError(f"unknown case {case!r}")
    rng = np.random.default_rng([rng_seed, pop.year])
    mean = new_pension_mean(pop.year, real_wage_growth, new_pension_follows_wages)
    out: dict[str, np.ndarray] = {}
    for s in ("a", "b"):
        was, here = getattr(pop, f"retired_{s}").astype(bool), getattr(pop, f"age_{s}") >= 0
        law = situation(pop, s)
        new = situation(pop, s, legal_age_target, long_careers_move, ramp)
        moved = new.age != law.age
        held, freed = was & law.gone & ~new.gone, here & ~was & new.gone & ~law.gone
        pension = getattr(pop, f"pension_{s}")
        first = first_pension(pop, s, new.factor, mean)
        # A survivor's part does not depend on one's own career: only the rest changes
        own = np.where(pop.widowed.astype(bool) & (s == "a"), np.minimum(pension, first), pension)
        after = pension + np.where(was & moved, own * (new.factor / law.factor - 1.0), 0.0)
        after = np.where(held, pension - own, np.where(freed, pension + first, after))
        status = np.where(freed, RETIRED, UNCHANGED)
        wage, jobless, months = (
            getattr(pop, f"{f}_{s}").astype(float).copy() for f in ("wage", "jobless", "months")
        )
        other = np.zeros(pop.n)
        for x in (wage, jobless, months):
            x[freed] = 0.0
        if held.any():
            code, pay, paid, sick = work_of_held_back(pop, s, held, law.early_start, case, rng)
            status = np.where(held, code, status)
            wage, jobless, other = (
                np.where(held, x, y) for x, y in ((pay, wage), (paid, jobless), (sick, other))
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
