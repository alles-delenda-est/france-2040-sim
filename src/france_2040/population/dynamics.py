"""One year at a time: deaths, children leaving home, separations, new couples, births, migration,
jobs, pay, retirement and wealth. Amounts stay in 2026 euros.

Couples join people whose records stand for different numbers of households. ``_pair`` lines the two
sides up and cuts them where either side ends, so that every couple has one weight and nobody is
lost. ``restratify`` then brings each income group back to its number of records.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

from france_2040.config import START_YEAR

from . import tables as T
from .households import (
    MAX_CHILDREN,
    NONE,
    PARENT_CHILD_SKILL,
    SKILL_IN_JOB,
    Population,
    by_age,
    concat,
    new_pension,
    pension_mean_eur,
    set_work,
    sort_key,
)
from .strata import DEFAULT_STRATA, IncomeStratum, restratify, stratum_of


@dataclass(frozen=True)
class DynamicsSettings:
    """What can differ between two runs."""

    real_wage_growth: float = 0.007  # a year; the central COR productivity path
    legal_age: float = 64.0  # reached by people retiring from about 2032
    net_migration: float = T.NET_MIGRATION  # persons a year
    fertility: float = T.FERTILITY_TOTAL_2028  # children per woman from 2028
    mortality_fall: float = 0.010  # a year; provisional
    new_pension_follows_wages: float = 0.5  # share of real wage growth passed on; provisional


CURRENT_LAW = DynamicsSettings()

# Yearly chances, provisional except their overall level where stated
_LEAVE_HOME = ((18, 20, 25, 30), np.array([0.10, 0.20, 0.26, 0.12]))
# Couples who separate: 3 % a year overall (Insee, three regional studies)
_SEPARATE = ((18, 30, 40, 50, 65), np.array([0.085, 0.055, 0.040, 0.018, 0.003]))
_PAIR_UP = ((18, 25, 30, 40, 50, 65), np.array([0.14, 0.29, 0.26, 0.16, 0.075, 0.008]))
_PARENTS_PAIR_UP = 0.5  # single parents pair up half as often; keeps their share near today's
_WITH_MOTHER = 0.75  # children after a separation
_LUCK_KEPT, _WORK_KEPT = 0.85, 0.90  # from one year to the next
_SURVIVOR_SHARE = 0.54  # of the late partner's pension
_BUY_HOME = 0.045  # tenants aged 25 to 60 with some savings
_SAVING_BY_GROUP = np.array([0.05, 0.12, 0.15, 0.15, 0.15])  # of gross income


@lru_cache(maxsize=2)
def death_rates(women: bool) -> np.ndarray:
    """Chance of dying within the year at each age 0 to 110. From 70: log-linear through Ined's
    rates; below: slope set so that life expectancy is Ined's (2024: men 80.0, women 85.6)."""
    m = T.value("mortality_women" if women else "mortality_men") / 1000.0
    age = np.arange(111.0)
    old = np.exp(np.interp(age, [74.5, 84.0, 93.5], np.log(m)))
    last = np.log(m[2] / m[1]) / 9.5
    old = np.where(age > 93.5, m[2] * np.exp(last * (age - 93.5)), old)
    goal = 85.6 if women else 80.0
    lo, hi = 0.02, 0.16
    for _ in range(50):
        slope = 0.5 * (lo + hi)
        q = np.where(age < 74.5, m[0] * np.exp(slope * (age - 74.5)), old)
        q[0] = max(q[0], 0.004)
        q = np.minimum(1.0 - np.exp(-q), 1.0)
        expectancy = 0.5 + float(np.sum(np.cumprod(1.0 - q)))
        lo, hi = (slope, hi) if expectancy < goal else (lo, slope)
    return q


def _happens(p: np.ndarray, weight: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Which records an event of chance ``p`` falls on. Draws are spread evenly, so the number of
    events among records of similar weight is the expected one, give or take one: with 2,500
    records for 90 % of households, independent draws would make births jump by 8 % a year."""
    flat = np.clip(np.where(np.isfinite(p), p, 0.0), 0.0, 1.0).ravel()
    w = np.broadcast_to(weight if p.ndim == 1 else weight[:, None], p.shape).ravel()
    order = np.lexsort((rng.random(flat.size), w))
    cum = np.cumsum(flat[order]) + rng.random()
    out = np.zeros(flat.size, bool)
    out[order] = np.floor(cum) > np.floor(cum - flat[order])
    return out.reshape(p.shape)


def _dies(
    age: np.ndarray, woman: np.ndarray, weight: np.ndarray, factor: float, rng: np.random.Generator
) -> np.ndarray:
    a = np.clip(age, 0, 110).astype(int)
    q = np.where(woman, death_rates(True)[a], death_rates(False)[a]) * factor
    return _happens(np.where(age >= 0, q, 0.0), weight, rng)


_SIDE_FIELDS = (
    *("woman", "age", "skill", "work", "luck", "retired"),
    *("wage", "pension", "jobless"),
)


def _partner_to_reference(pop: Population, rows: np.ndarray) -> None:
    for f in _SIDE_FIELDS:
        a, b = getattr(pop, f"{f}_a"), getattr(pop, f"{f}_b")
        a[rows] = b[rows]
    _remove_partner(pop, rows)


def _remove_partner(pop: Population, rows: np.ndarray) -> None:
    pop.age_b[rows] = NONE
    for f in ("wage", "pension", "jobless"):
        getattr(pop, f"{f}_b")[rows] = 0.0
    pop.retired_b[rows] = False
    pop.unmarried[rows] = pop.unrelated[rows] = False


def _deaths(pop: Population, factor: float, rng: np.random.Generator) -> tuple[Population, dict]:
    a = _dies(pop.age_a, pop.woman_a, pop.weight, factor, rng)
    b = _dies(pop.age_b, pop.woman_b, pop.weight, factor, rng)
    kid = _dies(pop.children, np.zeros_like(pop.children, bool), pop.weight, factor, rng)
    n_dead = pop.total(a.astype(float) + b + kid.sum(axis=1))
    pop.children[kid] = NONE
    partner = pop.has_partner
    couple = partner & ~pop.unrelated
    for dead, lives, s in ((a, b, "a"), (b, a, "b")):
        late = getattr(pop, f"pension_{s}").copy()
        other = "b" if s == "a" else "a"
        left = dead & couple & ~lives & (getattr(pop, f"age_{other}") >= 55)
        getattr(pop, f"pension_{other}")[left] += _SURVIVOR_SHARE * late[left]
        pop.widowed[left] = True
    _partner_to_reference(pop, np.flatnonzero(a & partner & ~b))
    _remove_partner(pop, np.flatnonzero(b & ~a))
    # Last adult gone: an adult child living there takes over the home
    gone = a & (~partner | b)
    eldest = np.argmax(pop.children, axis=1)
    heir = gone & (pop.children.max(axis=1) >= 18)
    rows = np.flatnonzero(heir)
    pop.age_a[rows] = pop.children[rows, eldest[rows]]
    pop.children[rows, eldest[rows]] = NONE
    pop.woman_a[rows] = rng.random(rows.size) < 0.5
    pop.retired_a[rows] = pop.widowed[rows] = False
    pop.pension_a[rows] = 0.0
    _remove_partner(pop, rows)
    ends = gone & ~heir
    orphans = pop.total(np.where(ends, pop.n_children, 0))
    estate = pop.total(np.where(ends, pop.wealth, 0.0))
    kept = pop.take(np.flatnonzero(~ends))
    return kept, {"deces": n_dead, "successions_eur": estate, "enfants_perdus": orphans}


def _blank_side_b(pop: Population) -> None:
    _remove_partner(pop, np.arange(pop.n))


def _children_leave(pop: Population, rng: np.random.Generator) -> Population:
    p = np.where(pop.children >= 18, by_age(pop.children, *_LEAVE_HOME), 0.0)
    rows, cols = np.nonzero(_happens(p, pop.weight, rng))
    if rows.size == 0:
        return pop
    new = pop.take(rows)
    new.age_a = pop.children[rows, cols].copy()
    pop.children[rows, cols] = NONE
    k = rows.size
    new.woman_a = rng.random(k) < 0.5
    parents = np.where(new.has_partner, 0.5 * (new.skill_a + new.skill_b) * 1.17, new.skill_a)
    new.skill_a = PARENT_CHILD_SKILL * parents + np.sqrt(
        1.0 - PARENT_CHILD_SKILL**2
    ) * rng.standard_normal(k)
    new.work_a = SKILL_IN_JOB * new.skill_a + np.sqrt(1 - SKILL_IN_JOB**2) * rng.standard_normal(k)
    new.luck_a = rng.standard_normal(k)
    new.retired_a = np.zeros(k, bool)
    new.pension_a = np.zeros(k)
    new.children = np.full((k, MAX_CHILDREN), NONE)
    new.wealth = np.maximum(2_000.0, 0.03 * new.wealth)
    new.property_share, new.rent_yield = np.zeros(k), np.zeros(k)
    new.owner = np.zeros(k, bool)
    new.social_tenant = rng.random(k) < 0.17
    new.widowed = np.zeros(k, bool)
    _blank_side_b(new)
    return concat([pop, new])


def _separations(pop: Population, rng: np.random.Generator) -> tuple[Population, float]:
    p = by_age(pop.age_a, *_SEPARATE) * np.where(pop.unrelated, 6.0, 1.0)
    rows = np.flatnonzero(_happens(p * pop.has_partner, pop.weight, rng))
    n = float(np.sum(pop.weight[rows] * ~pop.unrelated[rows]))
    new = pop.take(rows)
    _partner_to_reference(new, np.arange(new.n))
    # Children stay together, three times in four with the mother
    mother_leaves = new.woman_a
    go = np.where(rng.random(rows.size) < _WITH_MOTHER, mother_leaves, ~mother_leaves)
    new.children[~go] = NONE
    pop.children[rows[go]] = NONE
    _remove_partner(pop, rows)
    pop.wealth[rows] *= 0.5
    new.wealth *= 0.5
    new.owner = np.zeros(new.n, bool)
    new.property_share, new.rent_yield = np.zeros(new.n), np.zeros(new.n)
    new.widowed[:] = False
    return concat([pop, new]), n


def _pair(w_men: np.ndarray, w_women: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Match two ordered lists of weighted people: row in each list and weight of every couple."""
    cm, cw = np.cumsum(w_men), np.cumsum(w_women)
    end = min(cm[-1], cw[-1])
    edges = np.unique(np.concatenate([cm[cm < end], cw[cw < end], [end]]))
    start = np.concatenate([[0.0], edges[:-1]])
    size = edges - start
    keep = size > 1e-9 * end
    mid = (start + 0.5 * size)[keep]
    return (
        np.searchsorted(cm, mid, side="right"),
        np.searchsorted(cw, mid, side="right"),
        size[keep],
    )


def _unions(pop: Population, rng: np.random.Generator) -> tuple[Population, float]:
    single = ~pop.has_partner
    p = np.where(single, by_age(pop.age_a, *_PAIR_UP), 0.0)
    p = p * np.where(pop.n_children > 0, _PARENTS_PAIR_UP, 1.0)
    woman = pop.woman_a.astype(bool)
    expected = [pop.total(p * woman), pop.total(p * ~woman)]
    p = p * np.where(
        woman, min(1.0, expected[1] / expected[0]), min(1.0, expected[0] / expected[1])
    )
    chosen = np.zeros(pop.n, bool)
    for sex in (woman, ~woman):
        chosen |= _happens(p * sex, pop.weight, rng)
    men, women = np.flatnonzero(chosen & ~woman), np.flatnonzero(chosen & woman)
    if men.size == 0 or women.size == 0:
        return pop, 0.0
    # Neighbours in this order become couples: close in age, then in skill
    order_m = np.argsort(pop.age_a[men] - 2.3 + 2.5 * rng.standard_normal(men.size))
    order_w = np.argsort(pop.age_a[women] + 2.5 * rng.standard_normal(women.size))
    men, women = men[order_m], women[order_w]
    for side in (men, women):  # within blocks of similar age, sort by skill
        for block in np.array_split(np.arange(side.size), 12):
            score = pop.skill_a[side[block]] + 1.2 * rng.standard_normal(block.size)
            side[block] = side[block][np.argsort(score)]
    im, iw, size = _pair(pop.weight[men], pop.weight[women])
    m, f = men[im], women[iw]
    both = pop.take(m, size)
    other = pop.take(f, size)
    for field in _SIDE_FIELDS:
        setattr(both, f"{field}_b", getattr(other, f"{field}_a").copy())
    merged = np.sort(np.concatenate([both.children, other.children], axis=1), axis=1)[:, ::-1]
    both.children = merged[:, :MAX_CHILDREN].copy()
    keeps_hers = other.wealth * other.owner > both.wealth * both.owner
    fin = both.wealth * (1 - both.property_share) + other.wealth * (1 - other.property_share)
    home = both.wealth * both.property_share + other.wealth * other.property_share
    rents = both.rents + other.rents
    capital = both.capital_income + other.capital_income
    both.wealth = fin + home
    both.property_share = home / both.wealth
    both.rent_yield = rents / both.wealth
    both.capital_yield = capital / np.maximum(fin, 1.0)
    both.owner = both.owner | other.owner
    both.zone = np.where(keeps_hers, other.zone, both.zone)
    both.social_tenant = both.social_tenant & ~both.owner
    both.unmarried = np.ones(both.n, bool)
    both.widowed = np.zeros(both.n, bool)
    # What is left of each side stays single
    w = pop.weight.copy()
    np.subtract.at(w, m, size)
    np.subtract.at(w, f, size)
    left = np.flatnonzero(w > 1e-9 * pop.weight)
    return concat([pop.take(left, w[left]), both]), float(size.sum())


def _births(pop: Population, fertility: float, rng: np.random.Generator) -> float:
    mother = np.where(pop.woman_a, pop.age_a, np.where(pop.woman_b, pop.age_b, NONE))
    couple = pop.has_partner & ~pop.unrelated
    starts = (15, 25, 30, 35, 40, 50)
    rates = np.append(T.value("fertility_pct") / 100.0, 0.0) * fertility / T.FERTILITY_TOTAL_2025
    group = np.where(mother >= 15, np.searchsorted(starts, mother, side="right") - 1, -1)
    ages, women, w = pop.ages_and_weights()
    # Women still living with their parents count in the published rates but have few children
    at_home = np.isnan(women)
    size = np.array(
        [
            np.sum((w * np.where(at_home, 0.5, women))[(ages >= lo) & (ages < hi)])
            for lo, hi in zip(starts, (*starts[1:], 200))
        ]
    )
    n_children = pop.n_children
    chance = np.where(couple, 1.0, 0.18) * np.array([1.0, 1.1, 0.75, 0.25, 0.15, 0.0])[n_children]
    p = np.zeros(pop.n)
    for g in range(len(starts) - 1):
        m = group == g
        mass = float(np.sum(pop.weight[m] * chance[m]))
        if mass > 0.0:
            p[m] = np.minimum(chance[m] * rates[g] * size[g] / mass, 0.6)
    rows = np.flatnonzero(_happens(p, pop.weight, rng))
    slot = np.argmin(pop.children[rows], axis=1)
    pop.children[rows, slot] = 0
    # Half of the couples marry or register their union around a birth
    pop.unmarried[rows] &= rng.random(rows.size) < 0.5
    return float(np.sum(pop.weight[rows]))


def _arrivals(pop: Population, persons: float, rng: np.random.Generator) -> Population:
    """Net migration as new households aged 20 to 44, like resident ones but with little wealth."""
    if persons <= 0.0:
        return pop
    young = np.flatnonzero((pop.age_a >= 20) & (pop.age_a < 45))
    p = pop.weight[young] / pop.weight[young].sum()
    rows = rng.choice(young, size=40, p=p)
    new = pop.take(rows)
    new.weight = np.full(40, persons / float(new.persons.sum()))
    for s in ("a", "b"):
        setattr(new, f"skill_{s}", rng.standard_normal(40) - 0.2)
        setattr(new, f"luck_{s}", rng.standard_normal(40))
    new.wealth = np.full(40, 5_000.0)
    new.owner = np.zeros(40, bool)
    new.property_share, new.rent_yield = np.zeros(40), np.zeros(40)
    return concat([pop, new])


def retired_share(age: np.ndarray, year: int, legal_age: float) -> np.ndarray:
    """Share already retired at each age. The 2026 table shifts with the legal age: 62 years and
    9 months until 2027, then up to ``legal_age`` over five years."""
    shift = np.clip((year - 2027) / 5.0, 0.0, 1.0) * (legal_age - 62.75)
    r = np.concatenate([[0.0], T.value("retired_by_age")])
    return np.interp(np.asarray(age, dtype=float) - shift, np.arange(59.0, 59.0 + r.size), r)


def _retire(pop: Population, s: DynamicsSettings, rng: np.random.Generator) -> None:
    year = pop.year
    mean = pension_mean_eur() * (1.0 + s.real_wage_growth) ** (
        s.new_pension_follows_wages * (year - START_YEAR)
    )
    for side in ("a", "b"):
        age = getattr(pop, f"age_{side}")
        now, before = (
            retired_share(age, year, s.legal_age),
            retired_share(age - 1, year - 1, s.legal_age),
        )
        p = np.where(age >= 60, np.clip((now - before) / np.maximum(1.0 - before, 0.02), 0, 1), 0)
        new = _happens(p * ~getattr(pop, f"retired_{side}"), pop.weight, rng)
        own = new_pension(
            getattr(pop, f"woman_{side}").astype(bool),
            getattr(pop, f"skill_{side}"),
            getattr(pop, f"luck_{side}"),
            mean,
        )
        getattr(pop, f"pension_{side}")[new] += own[new]
        getattr(pop, f"retired_{side}")[new] = True


def _traits(pop: Population, rng: np.random.Generator) -> None:
    noise = np.sqrt(1.0 - SKILL_IN_JOB**2)
    for s in ("a", "b"):
        luck, skill = getattr(pop, f"luck_{s}"), getattr(pop, f"skill_{s}")
        retired = getattr(pop, f"retired_{s}")
        moved = _LUCK_KEPT * luck + np.sqrt(1 - _LUCK_KEPT**2) * rng.standard_normal(pop.n)
        setattr(pop, f"luck_{s}", np.where(retired, luck, moved))
        own = (getattr(pop, f"work_{s}") - SKILL_IN_JOB * skill) / noise
        own = _WORK_KEPT * own + np.sqrt(1 - _WORK_KEPT**2) * rng.standard_normal(pop.n)
        setattr(pop, f"work_{s}", SKILL_IN_JOB * skill + noise * own)


@dataclass(frozen=True)
class Anchors:
    """Base-year values that later years grow from."""

    mean_wage: float
    benefit_scale: float
    wealth: float
    capital: float
    rents: float
    adults: float

    @classmethod
    def of(cls, pop: Population) -> Anchors:
        jobs = pop.total((pop.wage_a > 0) * 1.0 + (pop.wage_b > 0) + (pop.wage_children > 0).sum(1))
        wages = pop.total(pop.wage_a + pop.wage_b + pop.wage_children.sum(axis=1))
        again = replace(pop)
        set_work(again, wage_bill_eur=None, mean_wage_eur=wages / jobs)
        paid = again.total(again.jobless_a + again.jobless_b)
        return cls(
            mean_wage=wages / jobs,
            benefit_scale=pop.total(pop.jobless_a + pop.jobless_b) / paid,
            wealth=pop.total(pop.wealth),
            capital=pop.total(pop.capital_income),
            rents=pop.total(pop.rents),
            adults=pop.total(1.0 + pop.has_partner),
        )


def _wealth(pop: Population, estate: float, growth: float, base: Anchors, rng) -> None:
    """Saving by income group, estates to people aged 45 to 69, then the national total follows
    output, so only each household's place in the distribution is modelled."""
    group = np.minimum(stratum_of(pop.income, pop.weight), _SAVING_BY_GROUP.size - 1)
    pop.wealth = pop.wealth + _SAVING_BY_GROUP[group] * pop.income
    heirs = (pop.age_a >= 45) & (pop.age_a < 70) & (rng.random(pop.n) < 0.05)
    share = np.exp(1.1 * np.maximum(pop.skill_a, -2.0) + 0.8 * rng.standard_normal(pop.n)) * heirs
    mass = pop.total(share)
    if mass > 0.0:
        pop.wealth = pop.wealth + estate * share / mass
    pop.wealth = np.maximum(pop.wealth, 300.0)
    buys = (
        ~pop.owner
        & (pop.age_a >= 25)
        & (pop.age_a < 60)
        & (pop.wealth > 15_000.0)
        & (rng.random(pop.n) < _BUY_HOME * 1.6)
    )
    pop.owner[buys] = True
    pop.social_tenant[buys] = False
    pop.property_share[buys] = 0.75
    scale = growth * pop.total(1.0 + pop.has_partner) / base.adults
    pop.wealth *= base.wealth * scale / pop.total(pop.wealth)
    pop.capital_yield *= base.capital * scale / pop.total(pop.capital_income)
    pop.rent_yield *= base.rents * scale / pop.total(pop.rents)


def step_year(
    pop: Population,
    base: Anchors,
    rng: np.random.Generator,
    settings: DynamicsSettings = CURRENT_LAW,
    strata: Sequence[IncomeStratum] = DEFAULT_STRATA,
) -> tuple[Population, dict[str, float]]:
    """The population one year later, and the year's events."""
    pop = pop.take(np.arange(pop.n))
    pop.year += 1
    for f in ("age_a", "age_b"):
        x = getattr(pop, f)
        setattr(pop, f, np.where(x >= 0, x + 1, NONE))
    pop.children = np.where(pop.children >= 0, pop.children + 1, NONE)
    t = pop.year - START_YEAR
    pop, events = _deaths(pop, (1.0 - settings.mortality_fall) ** t, rng)
    pop = _children_leave(pop, rng)
    pop, events["separations"] = _separations(pop, rng)
    pop, events["unions"] = _unions(pop, rng)
    path = np.interp(pop.year, [2025, 2028], [T.FERTILITY_TOTAL_2025, settings.fertility])
    events["naissances"] = _births(pop, float(path), rng)
    pop = _arrivals(pop, settings.net_migration, rng)
    _traits(pop, rng)
    _retire(pop, settings, rng)
    growth = (1.0 + settings.real_wage_growth) ** t
    set_work(pop, wage_bill_eur=None, mean_wage_eur=base.mean_wage * growth)
    pop.jobless_a, pop.jobless_b = (x * base.benefit_scale for x in (pop.jobless_a, pop.jobless_b))
    _wealth(pop, events["successions_eur"], growth, base, rng)
    rows, weight = restratify(pop.income, pop.weight, sort_key(pop), rng, strata)
    return pop.take(rows, weight), events


def summary(pop: Population) -> dict[str, float]:
    ages, _, w = pop.ages_and_weights()
    jobs = (pop.wage_a > 0) * 1.0 + (pop.wage_b > 0) + (pop.wage_children > 0).sum(axis=1)
    couple = pop.has_partner & ~pop.unrelated
    children = pop.n_children > 0
    n = pop.weight.sum()
    top = stratum_of(pop.income, pop.weight)
    income = pop.total(pop.income)
    return {
        "annee": pop.year,
        "fiches": pop.n,
        "menages": float(n),
        "personnes": float(w.sum()),
        "moins_20": float(w[ages < 20].sum() / w.sum()),
        "plus_65": float(w[ages >= 65].sum() / w.sum()),
        "plus_75": float(w[ages >= 75].sum() / w.sum()),
        "seuls": float(pop.weight[~pop.has_partner & ~children].sum() / n),
        "couples_sans_enfant": float(pop.weight[couple & ~children].sum() / n),
        "couples_avec_enfants": float(pop.weight[couple & children].sum() / n),
        "familles_monoparentales": float(pop.weight[~pop.has_partner & children].sum() / n),
        "en_emploi_dans_l_annee": pop.total(jobs),
        "retraites": pop.total(pop.retired_a * 1.0 + pop.retired_b),
        "salaires_eur": pop.total(pop.wage_a + pop.wage_b + pop.wage_children.sum(axis=1)),
        "pensions_eur": pop.total(pop.pension_a + pop.pension_b),
        "proprietaires": float(pop.weight[pop.owner].sum() / n),
        "part_revenu_top_1": pop.total(pop.income * (top >= 2)) / income,
        "part_revenu_top_0_1": pop.total(pop.income * (top >= 3)) / income,
    }


def simulate(
    pop: Population,
    end_year: int,
    settings: DynamicsSettings = CURRENT_LAW,
    *,
    seed: int = 1,
    strata: Sequence[IncomeStratum] = DEFAULT_STRATA,
    keep_years: Sequence[int] = (),
) -> tuple[list[dict[str, float]], dict[int, Population]]:
    """Yearly summaries from the base year to ``end_year`` and the population in ``keep_years``.
    Two runs with the same seed share their random draws until their settings differ."""
    if end_year < pop.year:
        raise ValueError(f"end_year {end_year} is before the population's year {pop.year}")
    base = Anchors.of(pop)
    kept = {pop.year: pop} if pop.year in keep_years else {}
    out = [summary(pop)]
    while pop.year < end_year:
        rng = np.random.default_rng([seed, pop.year])
        pop, events = step_year(pop, base, rng, settings, strata)
        out.append(summary(pop) | events)
        if pop.year in keep_years:
            kept[pop.year] = pop
    return out, kept
