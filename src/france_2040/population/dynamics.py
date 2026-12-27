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

from . import living as L
from . import retirement as R
from . import tables as T
from .households import (
    MAX_CHILDREN,
    NONE,
    PARENT_CHILD_SKILL,
    SKILL_IN_JOB,
    Population,
    by_age,
    career_draw,
    concat,
    living_standard_rank,
    much_property,
    set_work,
    sort_key,
)
from .strata import DEFAULT_STRATA, IncomeStratum, restratify, stratum_of


@dataclass(frozen=True)
class DynamicsSettings:
    """What can differ between two runs."""

    real_wage_growth: float = 0.007  # a year; the central COR productivity path
    legal_age: float = R.REFERENCE_LEGAL_AGE  # current law: 64 from the generation of 1969
    long_careers_move: bool = True  # early exits for long careers move with the legal age
    ramp_generations: int = R.RAMP_GENERATIONS  # from 1965 on, to reach another legal age
    held_back_work: str = "central"  # or "low", "high": how many of those held back work
    # Multiples of Insee's central projection (2026): 1.45 children per woman from 2028, 150,000
    # net arrivals a year, life expectancy of 89.5 (women) and 86.7 (men) in 2070
    births: float = 1.0
    migration: float = 1.0
    new_pension_follows_wages: float = 0.5  # share of real wage growth passed on; provisional


CURRENT_LAW = DynamicsSettings()

# Chances of leaving home, forming a couple, separating and sharing a home: ``living``
_WITH_MOTHER = 0.75  # children after a separation; provisional
_LUCK_KEPT, _WORK_KEPT = 0.85, 0.90  # from one year to the next
_SURVIVOR_SHARE = 0.54  # of the late partner's pension
_BUY_HOME = 0.045  # tenants aged 25 to 60 with some savings
_SAVING_BY_GROUP = np.array([0.05, 0.12, 0.15, 0.15, 0.15])  # of gross income


@lru_cache(maxsize=256)
def death_rates(women: bool, year: int) -> np.ndarray:
    """Chance of dying in ``year`` by age reached that year, 0 to 110 (Insee, projections 2026)."""
    table = T.INSEE[f"deaths_per_100000_{'women' if women else 'men'}"]
    return np.asarray(table[str(min(year, 2070))]) / 100_000.0


@lru_cache(maxsize=2)
def _death_ratios(women: bool) -> np.ndarray:
    """Deaths of each twentieth of living standards relative to everyone, by age 0 to 104."""
    return np.asarray(T.INSEE[f"death_ratio_by_twentieth_{'women' if women else 'men'}"])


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


_DEATH_GROUPS = (0, 20, 40, 60, 70, 80, 90)


def _who_dies(pop: Population, rng: np.random.Generator) -> tuple[np.ndarray, ...]:
    """Reference persons, partners and children who die between 1 January of last year and of this
    one: Insee gives rates by age reached during the year, which is the age on this date. The poor die earlier; within each sex
    and age group the ratios are rescaled so that the number of deaths is Insee's."""
    twentieth = np.minimum((20.0 * living_standard_rank(pop)).astype(int), 19)
    children = pop.children.ravel()
    age = np.concatenate([pop.age_a, pop.age_b, children]).astype(int)
    # Sex of children is not modelled: half and half, by slot
    girl = np.arange(children.size) % 2 == 0
    woman = np.concatenate([pop.woman_a, pop.woman_b, girl]).astype(bool)
    slots = np.repeat(np.arange(pop.n), MAX_CHILDREN)
    row = np.concatenate([np.arange(pop.n), np.arange(pop.n), slots])
    w, g = pop.weight[row], twentieth[row]
    a = np.clip(age, 0, 110)
    p = np.zeros(age.size)
    for women in (True, False):
        for lo, hi in zip(_DEATH_GROUPS, (*_DEATH_GROUPS[1:], 200)):
            m = (woman == women) & (age >= lo) & (age < hi)
            if not m.any():
                continue
            base = death_rates(women, pop.year - 1)[a[m]]
            chance = base * _death_ratios(women)[g[m], np.minimum(a[m], 104)]
            p[m] = chance * np.sum(w[m] * base) / np.sum(w[m] * chance)
    dead = _happens(p, w, rng)
    n = pop.n
    return dead[:n], dead[n : 2 * n], dead[2 * n :].reshape(pop.children.shape)


_SIDE_FIELDS = (
    *("woman", "age", "skill", "work", "luck", "retired", "career"),
    *("wage", "pension", "jobless", "months"),
)


def _partner_to_reference(pop: Population, rows: np.ndarray) -> None:
    for f in _SIDE_FIELDS:
        a, b = getattr(pop, f"{f}_a"), getattr(pop, f"{f}_b")
        a[rows] = b[rows]
    _remove_partner(pop, rows)


def _remove_partner(pop: Population, rows: np.ndarray) -> None:
    pop.age_b[rows] = NONE
    for f in ("wage", "pension", "jobless", "months"):
        getattr(pop, f"{f}_b")[rows] = 0.0
    pop.retired_b[rows] = False
    pop.unmarried[rows] = pop.unrelated[rows] = False


def _deaths(pop: Population, rng: np.random.Generator) -> tuple[Population, dict]:
    a, b, kid = _who_dies(pop, rng)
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
    leave = by_age(pop.children, L.LEAVE_AGES, L.yearly_chances()["leave"])
    p = np.where(pop.children >= 18, leave, 0.0)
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
    new.career_a = career_draw(new, "a")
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


def _separation_chances(pop: Population) -> np.ndarray:
    """Published chance at each age, more often in couples with a child under 18 than in others."""
    base = by_age(pop.age_a, *L.SEPARATE)
    couple = pop.has_partner & ~pop.unrelated
    minor = np.any((pop.children >= 0) & (pop.children < 18), axis=1)
    ratio = np.where(minor, L.SEPARATE_WITH_MINORS, 1.0)
    group = np.searchsorted(L.SEPARATE[0], pop.age_a, side="right")
    size = L.SEPARATE[1].size + 1
    mass = np.bincount(group, pop.weight * couple, size)
    shifted = np.bincount(group, pop.weight * couple * ratio, size)
    level = mass / np.maximum(shifted, 1e-9)  # so that the chance at each age does not move
    chance = np.where(couple, base * ratio * level[group], base * L.STOP_SHARING)
    return np.minimum(chance, 0.9) * pop.has_partner


def _separations(pop: Population, rng: np.random.Generator) -> tuple[Population, float]:
    p = _separation_chances(pop)
    rows = np.flatnonzero(_happens(p, pop.weight, rng))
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
    p = np.where(single, by_age(pop.age_a, L.UNION_AGES, L.yearly_chances()["union"]), 0.0)
    p = p * np.where(pop.n_children > 0, L.parents_less_often(), 1.0)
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
    return _join(pop, men, women)


def _join(
    pop: Population, first: np.ndarray, second: np.ndarray, *, couples: bool = True
) -> tuple[Population, float]:
    """Households of two adults made of the rows of two ordered lists, as many as the shorter one."""
    im, iw, size = _pair(pop.weight[first], pop.weight[second])
    m, f = first[im], second[iw]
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
    both.unmarried = np.full(both.n, couples)
    both.unrelated = np.full(both.n, not couples)
    both.widowed = np.zeros(both.n, bool)
    # What is left of each side stays single
    w = pop.weight.copy()
    np.subtract.at(w, m, size)
    np.subtract.at(w, f, size)
    left = np.flatnonzero(w > 1e-9 * pop.weight)
    return concat([pop.take(left, w[left]), both]), float(size.sum())


def _share_homes(pop: Population, rng: np.random.Generator) -> Population:
    """People living alone who start sharing a home without being a couple, with someone of their age."""
    alone = ~pop.has_partner & (pop.n_children == 0)
    chance = by_age(pop.age_a, L.SHARE_AGES, L.yearly_chances()["share"]) * L.SHARERS_DESCRIBED
    rows = np.flatnonzero(_happens(chance * alone, pop.weight, rng))
    rows = rows[np.argsort(pop.age_a[rows] + rng.random(rows.size))]
    if rows.size < 2:
        return pop
    return _join(pop, rows[::2], rows[1::2], couples=False)[0]


_MOTHER_AGES = (15, 25, 30, 35, 40)  # up to 50


def _expected_births(pop: Population) -> np.ndarray:
    """Births by age group of the mother: Insee's rates times the women of the population."""
    rates = (
        np.asarray(T.INSEE["births_per_10000_women_15_50"][str(min(pop.year - 1, 2070))]) / 10_000
    )
    ages, women, w = pop.ages_and_weights()
    fertile = (ages >= 15) & (ages <= 50)
    # Half of the young adults living with their parents are women
    women = np.where(np.isnan(women), 0.5, women)[fertile]
    by_age_of_mother = np.bincount(ages[fertile] - 15, w[fertile] * women, 36) * rates
    # Insee counts an outflow of 41,000 children under one a year: it is taken off births
    by_age_of_mother *= 1.0 + T.INSEE["net_migration"][0] / by_age_of_mother.sum()
    return np.add.reduceat(by_age_of_mother, np.array(_MOTHER_AGES) - 15)


# Births by rank: first, second, third, fourth or later (Insee Première n° 1642, 2017: births of 2012)
BIRTHS_BY_RANK = np.array([0.43, 0.35, 0.15, 0.07])
# Chance of a birth by age of the youngest child, 1 to 10 and over, relative. Assumed shape; the mean gap
# between children is a test: 4.0 years for a second child, 4.4 for a third (same source)
_SPACING = np.array([0.15, 0.8, 1.2, 1.1, 0.85, 0.6, 0.45, 0.35, 0.25, 0.10])
_BIRTH_ALONE = 0.18  # chance for a woman without a partner relative to a couple; provisional


def _birth_chances(pop: Population, scale: float) -> np.ndarray:
    """Chance of a birth in each household: Insee's births by age of the mother and by rank together.
    Rank is read from the children at home."""
    mother = np.where(pop.woman_a, pop.age_a, np.where(pop.woman_b, pop.age_b, NONE))
    couple = pop.has_partner & ~pop.unrelated
    ages = _expected_births(pop) * scale
    ranks = BIRTHS_BY_RANK * ages.sum()
    n_children = pop.n_children
    rank = np.minimum(n_children, 3)
    group = np.searchsorted(_MOTHER_AGES, mother, side="right") - 1
    can = (mother >= 15) & (mother <= 50) & (n_children < MAX_CHILDREN)
    youngest = np.where(pop.children >= 0, pop.children, 99).min(axis=1)
    chance = can * np.where(couple, 1.0, _BIRTH_ALONE)
    chance = chance * np.where(n_children > 0, _SPACING[np.clip(youngest - 1, 0, 9)], 1.0)
    group = np.where(can, group, 0)
    cell = 4 * group + rank
    mass = np.bincount(cell, pop.weight * chance, 4 * ages.size).reshape(ages.size, 4)
    factor = np.ones_like(mass)
    for _ in range(50):  # both margins in turn
        factor *= ranks / np.maximum((mass * factor).sum(axis=0), 1e-9)
        factor *= (ages / np.maximum((mass * factor).sum(axis=1), 1e-9))[:, None]
    return np.minimum(chance * factor.ravel()[cell], 0.6)


def _births(pop: Population, scale: float, rng: np.random.Generator) -> float:
    rows = np.flatnonzero(_happens(_birth_chances(pop, scale), pop.weight, rng))
    slot = np.argmin(pop.children[rows], axis=1)
    pop.children[rows, slot] = 0
    # Half of the couples marry or register their union around a birth
    pop.unmarried[rows] &= rng.random(rows.size) < 0.5
    return float(np.sum(pop.weight[rows]))


_ARRIVALS = 60  # records a year
_MIGRANT_AGES = (1, 5, 10, 15, 20, 25, 30, 35, 40, 50, 60)


def _balance(scale: float) -> np.ndarray:
    """Insee's net arrivals by age, under one left out (taken off births)."""
    balance = scale * np.asarray(T.INSEE["net_migration"], dtype=float)
    balance[0] = 0.0
    return balance


def _departures(
    pop: Population, scale: float, rng: np.random.Generator
) -> tuple[Population, float]:
    """At the ages when more people leave France than arrive (17 to 24), those who go live with their
    parents or alone. Beyond 60 the balance is nil or nearly so and is left out."""
    leaving = np.maximum(-_balance(scale), 0.0)[:60]
    alone = ~pop.has_partner & (pop.n_children == 0) & (pop.age_a < 60)
    child = (pop.children >= 0) & (pop.children < 60)
    here = np.bincount(pop.age_a[alone], pop.weight[alone], 60)
    here += np.bincount(pop.children[child], pop.weight[np.nonzero(child)[0]], 60)
    chance = np.minimum(leaving / np.maximum(here, 1.0), 0.5)
    gone_child = _happens(
        np.where(child, chance[np.clip(pop.children, 0, 59)], 0.0), pop.weight, rng
    )
    gone = _happens(np.where(alone, chance[np.clip(pop.age_a, 0, 59)], 0.0), pop.weight, rng)
    n = pop.total(gone_child.sum(axis=1) + gone)
    pop.children[gone_child] = NONE
    return pop.take(np.flatnonzero(~gone)), n


def _arrivals(pop: Population, scale: float, rng: np.random.Generator) -> Population:
    """Households with little wealth, drawn so that their members have the ages at which more people
    arrive in France than leave it."""
    coming = np.maximum(_balance(scale), 0.0)
    persons = float(coming[:60].sum())
    if persons <= 0.0:
        return pop
    goal = np.add.reduceat(coming[:60], _MIGRANT_AGES[:-1])
    ages = np.column_stack([pop.age_a, pop.age_b, pop.children])
    group = np.searchsorted(_MIGRANT_AGES, ages, side="right") - 1
    count = np.stack([np.sum((group == g) & (ages >= 1), axis=1) for g in range(goal.size)], axis=1)
    p = pop.weight * (ages.max(axis=1) < 60) * np.all((count == 0) | (goal > 0.0), axis=1)
    known = goal > 0.0
    for _ in range(40):  # each age group in turn
        now = p @ count
        factor = np.where(known & (now > 0.0), goal / np.maximum(now, 1e-9), 1.0)
        # A household moves by the average of its members' factors
        members = np.maximum(count.sum(axis=1), 1)
        p = p * np.exp((count @ np.log(factor)) / members)
    rows = rng.choice(pop.n, size=_ARRIVALS, p=p / p.sum())
    new = pop.take(rows)
    new.children[new.children == 0] = 1
    new.weight = np.full(_ARRIVALS, persons / float(new.persons.sum()))
    for s in ("a", "b"):
        setattr(new, f"skill_{s}", rng.standard_normal(_ARRIVALS) - 0.2)
        setattr(new, f"luck_{s}", rng.standard_normal(_ARRIVALS))
        setattr(new, f"career_{s}", career_draw(new, s))
    new.wealth = np.full(_ARRIVALS, 5_000.0)
    new.owner = np.zeros(_ARRIVALS, bool)
    new.property_share, new.rent_yield = np.zeros(_ARRIVALS), np.zeros(_ARRIVALS)
    return concat([pop, new])


def _retire(pop: Population, s: DynamicsSettings) -> None:
    """Everyone whose age of retirement is reached leaves (``retirement``)."""
    R.even_out_careers(pop, np.array([R.FIRST_EXIT]))
    mean = R.new_pension_mean(pop.year, s.real_wage_growth, s.new_pension_follows_wages)
    for side in ("a", "b"):
        now = R.situation(pop, side, s.legal_age, s.long_careers_move, s.ramp_generations)
        age, retired = getattr(pop, f"age_{side}"), getattr(pop, f"retired_{side}").astype(bool)
        # The few without a pension at 70 have none of their own
        new = (age >= R.FIRST_EXIT) & (age <= R.LAST_EXIT) & now.gone & ~retired
        own = R.first_pension(pop, side, now.factor, mean)
        getattr(pop, f"pension_{side}")[new] += own[new]
        getattr(pop, f"retired_{side}")[new] = True


def _work_of_held_back(pop: Population, s: DynamicsSettings, rng: np.random.Generator) -> None:
    """People whom another legal age keeps from retiring work less than others of their age."""
    index = (1.0 + s.real_wage_growth) ** (pop.year - START_YEAR)
    for side in ("a", "b"):
        law = R.situation(pop, side)
        age = getattr(pop, f"age_{side}")
        old = (age >= R.FIRST_EXIT) & (age <= R.LAST_EXIT)
        held = old & law.gone & ~getattr(pop, f"retired_{side}").astype(bool)
        if not held.any():
            continue
        status, *money = R.work_of_held_back(
            pop, side, held, law.early_start, s.held_back_work, rng, index
        )
        for name, x in zip(("wage", "jobless", "months"), (*money[:2], 12.0 * (status == R.WORK))):
            setattr(pop, f"{name}_{side}", np.where(held, x, getattr(pop, f"{name}_{side}")))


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
    pop, events = _deaths(pop, rng)
    pop = _children_leave(pop, rng)
    pop, events["separations"] = _separations(pop, rng)
    pop, events["unions"] = _unions(pop, rng)
    pop = _share_homes(pop, rng)
    events["naissances"] = _births(pop, settings.births, rng)
    pop, events["departs"] = _departures(pop, settings.migration, rng)
    pop = _arrivals(pop, settings.migration, rng)
    _traits(pop, rng)
    _retire(pop, settings)
    growth = (1.0 + settings.real_wage_growth) ** t
    set_work(pop, wage_bill_eur=None, mean_wage_eur=base.mean_wage * growth)
    pop.jobless_a, pop.jobless_b = (x * base.benefit_scale for x in (pop.jobless_a, pop.jobless_b))
    if settings.legal_age != R.REFERENCE_LEGAL_AGE:
        _work_of_held_back(pop, settings, rng)
    _wealth(pop, events["successions_eur"], growth, base, rng)
    rows, weight = restratify(
        pop.income, pop.weight, sort_key(pop), rng, strata, apart=much_property(pop)
    )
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
