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

from . import beside as A
from . import care_homes as C
from . import homes as O
from . import living as L
from . import loans as K
from . import partner_deaths as M
from . import retirement as R
from . import savings as S
from . import tables as T
from .draws import happens as _happens
from .draws import pair as _pair
from .households import (
    JOB_RATE_NOT_RETIRED_60_PLUS,
    JOBLESS_RATE_NOT_RETIRED_60_PLUS,
    MAX_CHILDREN,
    NONE,
    PARENT_CHILD_SKILL,
    PART_YEAR_WORKED,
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
    work: str = "central"  # jobs by age after 2026 (``work_path``): or "low", "high"
    care_homes: str = "central"  # share of each age in a care home: or "low", "constant"
    couples: str = (
        "central"  # how often couples form (``living.UNION_PATHS``): or "constant", "past_pace"
    )


CURRENT_LAW = DynamicsSettings()

# Chances of leaving home, forming a couple, separating and sharing a home: ``living``
# Children after a separation: our choice. Insee counts 82 % of the minors of separated parents with their mother (86 %,
# and half of the 11.5 % who alternate: Insee Première n° 1841, March 2021), but with children whose parents never
# lived together, nearly all with their mother. With 0.82, the past gives fewer lone fathers still than the censuses
_WITH_MOTHER = 0.75
BACK_FROM = (
    45  # age from which adults go back to live with a parent: first age of the last leaving group
)
_LUCK_KEPT, _WORK_KEPT = 0.85, 0.90  # from one year to the next
_SURVIVOR_SHARE = 0.54  # of the late partner's pension
_HOME_SHARE_OF_BUYERS = 0.75  # of their wealth; assumed


@lru_cache(maxsize=256)
def death_rates(women: bool, year: int) -> np.ndarray:
    """Chance of dying in ``year`` by age reached that year, 0 to 110 (Insee, projections 2026)."""
    table = T.INSEE[f"deaths_per_100000_{'women' if women else 'men'}"]
    return np.asarray(table[str(min(year, 2070))]) / 100_000.0


@lru_cache(maxsize=2)
def _death_ratios(women: bool) -> np.ndarray:
    """Deaths of each twentieth of living standards relative to everyone, by age 0 to 104."""
    return np.asarray(T.INSEE[f"death_ratio_by_twentieth_{'women' if women else 'men'}"])


_DEATH_GROUPS = (0, 20, 40, 60, 70, 80, 90)


def _death_chances(pop: Population, homes_trend: str = "central") -> tuple[np.ndarray, np.ndarray]:
    """Chance, for reference persons, partners then children, of dying between 1 January of last year and of this
    one: Insee gives rates by age reached during the year, which is the age on this date. The poor
    die earlier and so do, from 40, those without a partner (``partner_deaths``); within each sex and
    age group the number of deaths is Insee's, less those of care homes. Second result: weights."""
    twentieth = np.minimum((20.0 * living_standard_rank(pop)).astype(int), 19)
    children = pop.children.ravel()
    age = np.concatenate([pop.age_a, pop.age_b, children]).astype(int)
    # Sex of children is not modelled: half and half, by slot
    girl = np.arange(children.size) % 2 == 0
    woman = np.concatenate([pop.woman_a, pop.woman_b, girl]).astype(bool)
    slots = np.repeat(np.arange(pop.n), MAX_CHILDREN)
    row = np.concatenate([np.arange(pop.n), np.arange(pop.n), slots])
    couple = pop.has_partner & ~pop.unrelated.astype(bool)
    single = ~np.concatenate([couple, couple, np.zeros(children.size, bool)])
    w, g = pop.weight[row], twentieth[row]
    a = np.clip(age, 0, 110)
    p = np.zeros(age.size)
    for women in (True, False):
        rates = C.death_rates_apart(death_rates(women, pop.year - 1), women, pop.year, homes_trend)[
            0
        ]
        for lo, hi in zip(_DEATH_GROUPS, (*_DEATH_GROUPS[1:], 200)):
            m = (woman == women) & (age >= lo) & (age < hi)
            if not m.any():
                continue
            by_income = _death_ratios(women)[g[m], np.minimum(a[m], 104)]
            p[m] = M.chances(rates[a[m]], by_income, w[m], single[m], g[m], M.ratio(women, a[m]))
    return p, w


def _who_dies(
    pop: Population, rng: np.random.Generator, homes_trend: str = "central"
) -> tuple[np.ndarray, ...]:
    """Reference persons, partners and children who die in the year."""
    dead = _happens(*_death_chances(pop, homes_trend), rng)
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


def _adult_child_takes_over(pop: Population, gone: np.ndarray, rng) -> np.ndarray:
    """Homes whose last adult is gone: an adult child living there takes over. Returns the homes
    that end."""
    eldest = np.argmax(pop.children, axis=1)
    heir = gone & (pop.children.max(axis=1) >= 18)
    rows = np.flatnonzero(heir)
    pop.age_a[rows] = pop.children[rows, eldest[rows]]
    pop.children[rows, eldest[rows]] = NONE
    pop.woman_a[rows] = L.is_daughter(pop.age_a[rows], rng, leaves=False)
    pop.retired_a[rows] = pop.widowed[rows] = False
    pop.pension_a[rows] = 0.0
    _remove_partner(pop, rows)
    return gone & ~heir


def _deaths(
    pop: Population, rng: np.random.Generator, homes_trend: str = "central"
) -> tuple[Population, dict, tuple[np.ndarray, np.ndarray]]:
    a, b, kid = _who_dies(pop, rng, homes_trend)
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
    ends = _adult_child_takes_over(pop, a & (~partner | b), rng)
    orphans = pop.total(np.where(ends, pop.n_children, 0))
    estates = pop.weight[ends].copy(), pop.wealth[ends].copy()
    kept = pop.take(np.flatnonzero(~ends))
    return kept, {"deces": n_dead, "enfants_perdus": orphans}, estates


def _people_by_sex_and_age(pop: Population) -> np.ndarray:
    ages, women, w = pop.ages_and_weights()
    known = ~np.isnan(women)
    out = np.zeros((2, 111))
    np.add.at(out, (np.where(women[known] > 0, 0, 1), np.minimum(ages[known], 110)), w[known])
    return out


def _care_home_deaths(
    homes: C.CareHomes, year: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """Residents who died during the year before, in place: their number and what each one leaves."""
    homes.age = homes.age + 1
    p = np.zeros(homes.age.size)
    for women in (True, False):
        rates = C.death_rates_apart(death_rates(women, year - 1), women, year, homes.trend)[1]
        m = homes.woman == women
        p[m] = rates[np.minimum(homes.age[m], 110)]
    dead = _happens(p, homes.weight, rng) | (homes.age > 110)
    left = homes.weight[dead], homes.savings[dead]
    homes.keep(~dead)
    return left


def _care_home_chances(pop: Population, homes: C.CareHomes) -> np.ndarray:
    """Chance of entering a care home in the year: reference persons, then partners."""
    partner = pop.has_partner & ~pop.unrelated.astype(bool)
    chance = {}
    for s in ("a", "b"):
        age, woman = getattr(pop, f"age_{s}"), getattr(pop, f"woman_{s}").astype(bool)
        old = age >= C.FROM_AGE
        p = np.zeros(pop.n)
        for women in (True, False):
            base = C.entry_chance(death_rates(women, pop.year - 1), women, pop.year, homes.trend)
            m = old & (woman == women)
            p[m] = base[np.minimum(age[m], 110)]
        chance[s] = p
    # Fewer among people with a partner, more among the others: same number by sex and age group
    age = np.concatenate([pop.age_a, pop.age_b])
    woman = np.concatenate([pop.woman_a, pop.woman_b]).astype(bool)
    p = np.concatenate([chance["a"], chance["b"]])
    w = np.concatenate([pop.weight, pop.weight])
    ratio = np.where(np.concatenate([partner, partner]), C.partner_ratio(age), 1.0)
    for women in (True, False):
        for lo in range(C.FROM_AGE, 100, 5):
            m = (woman == women) & (age >= lo) & ((age < lo + 5) | (lo == 95))
            if m.any():
                p[m] *= ratio[m] * np.sum(w[m] * p[m]) / np.sum(w[m] * p[m] * ratio[m])
    return p


def _enter_care_homes(
    pop: Population, homes: C.CareHomes, rng: np.random.Generator
) -> tuple[Population, float]:
    """People of 65 and over who leave their household for a care home. Those without a partner go
    more often. A partner who stays receives a survivor's pension at once, a little early; someone
    who lived alone takes their savings along, and passes them on at death."""
    partner = pop.has_partner & ~pop.unrelated.astype(bool)
    p = _care_home_chances(pop, homes)
    w = np.concatenate([pop.weight, pop.weight])
    # Couples in which both enter count twice
    p = p / np.where(np.concatenate([partner, partner]), 1.0 + C.BOTH_ENTER, 1.0)
    enters = _happens(p, w, rng)
    a, b = enters[: pop.n], enters[pop.n :]
    together = partner & (a ^ b) & (rng.random(pop.n) < C.BOTH_ENTER)
    together &= np.minimum(pop.age_a, pop.age_b) >= C.FROM_AGE
    a, b = a | together, b | together
    last = a & (~pop.has_partner | b)
    ends = last & (pop.children.max(axis=1) < 18)
    entered = pop.total(a.astype(float) + b)
    for s, go, other in (("a", a, b), ("b", b, a)):
        rows = np.flatnonzero(go)
        savings = np.where(ends, pop.wealth, 0.0) / np.where(pop.has_partner, 2.0, 1.0)
        homes.welcome(
            woman=getattr(pop, f"woman_{s}")[rows].astype(bool),
            age=getattr(pop, f"age_{s}")[rows],
            weight=pop.weight[rows],
            pension=getattr(pop, f"pension_{s}")[rows],
            savings=savings[rows],
        )
        t = "b" if s == "a" else "a"
        left = go & partner & ~other
        getattr(pop, f"pension_{t}")[left] += _SURVIVOR_SHARE * getattr(pop, f"pension_{s}")[left]
        pop.widowed[left] = True
    _partner_to_reference(pop, np.flatnonzero(a & pop.has_partner & ~b))
    _remove_partner(pop, np.flatnonzero(b & ~a))
    ends = _adult_child_takes_over(pop, last, rng)
    return pop.take(np.flatnonzero(~ends)), entered


def _blank_side_b(pop: Population) -> None:
    _remove_partner(pop, np.arange(pop.n))


def _homes_that_end(pop: Population, homes: C.CareHomes) -> np.ndarray:
    """Chance that the only parent at home dies or enters a care home in the year."""
    dies = _death_chances(pop, homes.trend)[0][: pop.n]
    enters = _care_home_chances(pop, homes)[: pop.n]
    return np.where(pop.has_partner, 0.0, np.minimum(dies + enters, 1.0))


def _on_their_own(
    pop: Population, p: np.ndarray, rng: np.random.Generator
) -> tuple[Population, Population]:
    """Children who leave their parents, with chance ``p``: the households they leave, and theirs."""
    rows, cols = np.nonzero(_happens(p, pop.weight, rng))
    new = pop.take(rows)
    new.age_a = pop.children[rows, cols].copy()
    pop.children[rows, cols] = NONE
    k = rows.size
    new.woman_a = L.is_daughter(new.age_a, rng, leaves=True)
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
    new.social_tenant = np.zeros(k, bool)  # those who enter social housing do so later in the year
    new.widowed = np.zeros(k, bool)
    _blank_side_b(new)
    K.clear(new, np.ones(k, bool))
    return pop, new


def _come_back(
    pop: Population, wanted: float, rng: np.random.Generator
) -> tuple[Population, float]:
    """``wanted`` people of 45 to 69 who live alone move in with a parent who lives alone, 20 to 40 years older."""
    alone = ~pop.has_partner & (pop.n_children == 0)
    movers = alone & (pop.age_a >= BACK_FROM) & (pop.age_a < 70)
    mass = pop.total(movers)
    if wanted <= 0.0 or mass <= 0.0:
        return pop, 0.0
    child = np.flatnonzero(
        _happens(np.where(movers, min(wanted / mass, 0.5), 0.0), pop.weight, rng)
    )
    old = np.flatnonzero(alone & (pop.age_a >= BACK_FROM + 20))
    if child.size == 0 or old.size == 0:
        return pop, 0.0
    w = pop.weight.copy()
    homes = []
    for c in child[np.argsort(-pop.age_a[child])]:  # the oldest have the fewest possible parents
        gap = pop.age_a[old] - pop.age_a[c]
        fits = w[old] * ((gap >= 20) & (gap <= 40)) * np.where(pop.woman_a[old], 1.0, 0.5)
        fits[old == c] = 0.0
        if fits.sum() <= 0.0:
            continue
        parent = old[rng.choice(old.size, p=fits / fits.sum())]
        size = min(w[c], w[parent])
        if size <= 0.0:
            continue
        w[c] -= size
        w[parent] -= size
        home = pop.take(np.array([parent]), np.array([size]))
        home.children[0, 0] = pop.age_a[c]
        # What the child owns joins the savings of the household
        total = np.maximum(home.wealth + pop.wealth[c], 1.0)
        home.property_share = home.property_share * home.wealth / total
        home.rent_yield = home.rent_yield * home.wealth / total
        home.wealth = total
        homes.append(home)
    if not homes:
        return pop, 0.0
    left = np.flatnonzero(w > 1e-9 * pop.weight)
    back = float(sum(h.weight[0] for h in homes))
    return concat([pop.take(left, w[left]), *homes]), back


def _children_leave(
    pop: Population, homes: C.CareHomes, rng: np.random.Generator
) -> tuple[Population, float]:
    """The census chances hold every way of no longer living with a parent. Those who lose their last parent
    already do so elsewhere (``_adult_child_takes_over``): they are taken off, by age group. Until 31 December
    2026 they counted twice, and adult children living with an old parent were too few. From 45, more
    lose their last parent than the census chances say: the difference is made of people who come back
    to live with a parent. Returns the population and their number."""
    chance = L.yearly_chances()["leave"] * L.leave_trend(pop.year)
    adult = pop.children >= 18
    group = np.searchsorted(L.LEAVE_AGES, pop.children[adult], side="right") - 1
    w = np.broadcast_to(pop.weight[:, None], adult.shape)[adult]
    # The eldest takes over the home; brothers and sisters stay with them
    eldest = np.zeros(adult.shape, bool)
    eldest[np.arange(pop.n), np.argmax(pop.children, axis=1)] = True
    ends = (_homes_that_end(pop, homes)[:, None] * eldest)[adult]
    size = chance.size
    lost = np.bincount(group, w * ends, size) / np.maximum(np.bincount(group, w, size), 1e-9)
    p = np.zeros(adult.shape)
    p[adult] = np.maximum(chance - lost, 0.0)[group]
    pop, new = _on_their_own(pop, p, rng)
    late = np.array(L.LEAVE_AGES) >= BACK_FROM
    people = np.bincount(group, w, size)
    wanted = float(np.sum((np.maximum(lost - chance, 0.0) * people)[late]))
    pop, back = _come_back(pop, wanted, rng)
    return concat([pop, new]), back


def _separation_chances(pop: Population) -> np.ndarray:
    """Published chance at each age, for each of the two partners, with a slight difference for couples with a
    child under 18. Until 31 December 2026 only the age of the older partner counted."""
    couple = pop.has_partner & ~pop.unrelated
    minor = np.any((pop.children >= 0) & (pop.children < 18), axis=1)
    ratio = np.where(minor, L.SEPARATE_WITH_MINORS, 1.0)
    size = L.SEPARATE[1].size
    group = [by_age(x, L.SEPARATE[0], np.arange(size)) for x in (pop.age_a, pop.age_b)]
    rate = [L.SEPARATE[1][g] for g in group]
    w = pop.weight * couple

    def people(x: np.ndarray) -> np.ndarray:
        return sum(np.bincount(g, w * x, size) for g in group)

    # Two people, one chance: brought to the published number of people who separate in each age group
    goal = sum(np.bincount(g, w * r, size) for g, r in zip(group, rate))
    chance = 0.5 * (rate[0] + rate[1]) * ratio
    for _ in range(30):
        factor = np.sqrt(goal / np.maximum(people(chance), 1e-9))
        chance = chance * factor[group[0]] * factor[group[1]]
    chance = np.where(couple, chance, 0.5 * (L.STOP_SHARING[group[0]] + L.STOP_SHARING[group[1]]))
    return np.minimum(chance, 0.9) * pop.has_partner


def _separations(pop: Population, rng: np.random.Generator) -> tuple[Population, float]:
    p = _separation_chances(pop)
    rows = np.flatnonzero(_happens(p, pop.weight, rng))
    n = float(np.sum(pop.weight[rows] * ~pop.unrelated[rows]))
    new = pop.take(rows)
    _partner_to_reference(new, np.arange(new.n))
    # Children stay together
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
    K.clear(new, np.ones(new.n, bool))  # the one who keeps the home keeps the loan
    return concat([pop, new]), n


def _union_chances(pop: Population, path: str = "central") -> np.ndarray:
    """Census chance at each age, less often for single parents and so a little more for the others. As many
    men as women form a couple: half of the people expected. Until 30 December 2026 the smaller number was taken,
    and the parents' lower chance was not made up: one couple in six was missing each year."""
    woman = pop.woman_a.astype(bool)
    base = np.where(~pop.has_partner, L.union_chance(pop.age_a, woman, pop.year, path), 0.0)
    p = base * np.where(pop.n_children > 0, L.parents_union(woman), 1.0)
    size = len(L.UNION_AGES) + 1
    group = np.searchsorted(L.UNION_AGES, pop.age_a, side="right") + size * woman
    level = np.bincount(group, pop.weight * base, 2 * size) / np.maximum(
        np.bincount(group, pop.weight * p, 2 * size), 1e-9
    )
    p = p * level[group]
    women, men = pop.total(p * woman), pop.total(p * ~woman)
    half = 0.5 * (women + men)
    return np.minimum(p * np.where(woman, half / max(women, 1e-9), half / max(men, 1e-9)), 0.9)


def _unions(
    pop: Population, rng: np.random.Generator, path: str = "central"
) -> tuple[Population, float]:
    p = _union_chances(pop, path)
    woman = pop.woman_a.astype(bool)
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
    # They keep the more valuable home and its loan; the sale of the other repays its own
    for field in ("zone", "repayment", "bought", "loan_until"):
        setattr(both, field, np.where(keeps_hers, getattr(other, field), getattr(both, field)))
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
    chance = L.share_chance(pop.age_a, pop.woman_a.astype(bool)) * L.SHARERS_DESCRIBED
    rows = np.flatnonzero(_happens(chance * alone, pop.weight, rng))
    rows = rows[np.argsort(pop.age_a[rows] + rng.random(rows.size))]
    if rows.size < 2:
        return pop
    return _join(pop, rows[::2], rows[1::2], couples=False)[0]


_MOTHER_AGES = (15, 25, 30, 35, 40)  # up to 50


def _expected_births(pop: Population, beside: Sequence[A.Beside] = ()) -> np.ndarray:
    """Births by age group of the mother: Insee's rates times the women of the population, those who live
    beside the households included. All children go to the households."""
    rates = (
        np.asarray(T.INSEE["births_per_10000_women_15_50"][str(min(pop.year - 1, 2070))]) / 10_000
    )
    everyone = [x.ages_and_weights() for x in (pop, *(g.people for g in beside))]
    ages, women, w = (np.concatenate(x) for x in zip(*everyone))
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


def _birth_chances(pop: Population, scale: float, beside: Sequence[A.Beside] = ()) -> np.ndarray:
    """Chance of a birth in each household: Insee's births by age of the mother and by rank together.
    Rank is read from the children at home."""
    mother = np.where(pop.woman_a, pop.age_a, np.where(pop.woman_b, pop.age_b, NONE))
    couple = pop.has_partner & ~pop.unrelated
    ages = _expected_births(pop, beside) * scale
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


def _births(
    pop: Population, scale: float, rng: np.random.Generator, beside: Sequence[A.Beside] = ()
) -> float:
    rows = np.flatnonzero(_happens(_birth_chances(pop, scale, beside), pop.weight, rng))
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
    K.clear(new, np.ones(_ARRIVALS, bool))
    return concat([pop, new])


def _retire(pop: Population, s: DynamicsSettings, *, even_out: bool = True) -> None:
    """Everyone whose age of retirement is reached leaves (``retirement``)."""
    if even_out:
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
        pay = R.last_pay(pop, side, law, index)
        status, *money = R.work_of_held_back(
            pop, side, held, law.early_start, s.held_back_work, rng, index, pay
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


def _not_retired(pop: Population) -> np.ndarray:
    """At 60-64, then 65-69, under the law of today: people kept by another legal age are left out."""
    n = np.zeros((2, 2))
    for side in ("a", "b"):
        age = getattr(pop, f"age_{side}")
        gone = getattr(pop, f"retired_{side}").astype(bool) | R.situation(pop, side).gone
        for k, start in enumerate((60, 65)):
            here = (age >= start) & (age < start + 5)
            n[k] += pop.weight[here & ~gone].sum(), pop.weight[here].sum()
    return n[:, 0] / np.maximum(n[:, 1], 1.0)


def _work_from_60(pop: Population, base: Anchors) -> np.ndarray:
    """Shares at work and looking for work among people not yet retired. When more of them wait for their
    pension than in the first year, the extra ones work less: as many as those whom a later legal
    age keeps from retiring (``retirement.HELD_BACK``)."""
    first = np.array([JOB_RATE_NOT_RETIRED_60_PLUS, JOBLESS_RATE_NOT_RETIRED_60_PLUS])
    held_back = np.array(R.HELD_BACK["legal"]["central"][:2])
    now = _not_retired(pop)
    extra = np.maximum(now - base.not_retired, 0.0) / np.maximum(now, 1e-9)
    return first + extra[:, None] * (held_back - first)


@dataclass(frozen=True)
class Anchors:
    """Base-year values that later years grow from."""

    mean_wage: float
    benefit_scale: float
    wealth: float
    capital: float
    rents: float
    adults: float
    saving: tuple[np.ndarray, np.ndarray]
    returns: S.Returns
    shape: S.Shape
    owners: O.OwnerRates
    social: O.SocialRates
    loans: K.Loans
    not_retired: np.ndarray  # share of people of 60-64, then 65-69, not yet retired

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
            saving=S.saving_rates(pop),
            returns=S.Returns.of(pop),
            shape=S.Shape.of(pop),
            owners=O.OwnerRates.of(pop),
            social=O.SocialRates.of(pop),
            loans=K.Loans.of(pop),
            not_retired=_not_retired(pop),
        )


def _pass_on(
    pop: Population, estates: tuple[np.ndarray, np.ndarray], rng: np.random.Generator
) -> tuple[Population, dict[str, float]]:
    """Estates of the year, then gifts between the living (``savings``)."""
    pop = S.receive(pop, *estates, S.HEIRS, rng)
    pop, gifts = S.give(pop, *estates, rng)
    return pop, {
        "successions_eur": float(np.sum(estates[0] * estates[1])),
        "donations_eur": gifts,
    }


def _wealth(pop: Population, growth: float, base: Anchors, rng: np.random.Generator) -> None:
    """Saving, then the national total follows output and its distribution keeps its shape: what is
    modelled is each household's place. Income from wealth follows from what it now owns."""
    S.save(pop, base.saving)
    pop.wealth = np.maximum(pop.wealth, 300.0)
    buys = base.owners.buyers(pop, rng)
    pop.owner[buys] = True
    base.loans.next_year(pop, buys, growth)
    base.social.move(pop, rng)
    pop.property_share[buys] = _HOME_SHARE_OF_BUYERS
    scale = growth * pop.total(1.0 + pop.has_partner) / base.adults
    base.shape.apply(pop, base.wealth * scale)
    base.returns.apply(pop, growth, base.capital * scale, base.rents * scale)


def start_care_homes(pop: Population, settings: DynamicsSettings = CURRENT_LAW) -> C.CareHomes:
    """Residents, and other adults who live beside this population (``beside``). Pensions and savings of
    residents: those of people of 80 and over who live alone, for want of a survey."""
    alike = np.flatnonzero(~pop.has_partner & (pop.age_a >= 80))
    if alike.size == 0:
        alike = np.arange(pop.n)
    # One line for each equal number of people
    cum = np.cumsum(pop.weight[alike])
    alike = alike[np.searchsorted(cum, (np.arange(500) + 0.5) / 500 * cum[-1])]
    homes = C.CareHomes.start(
        pop.year,
        _people_by_sex_and_age(pop),
        pop.pension_a[alike],
        pop.wealth[alike],
        settings.care_homes,
    )
    homes.beside = A.start(pop, START_YEAR)
    return homes


def _beside(
    pop: Population, homes: C.CareHomes, settings: DynamicsSettings, rng: np.random.Generator
) -> tuple[Population, float, tuple[np.ndarray, np.ndarray]]:
    """People who live beside the households: deaths, retirement, and those who set up home. Returns the
    households, the number of deaths, and the estates."""
    estates = [], []
    deaths = 0.0
    for group in homes.beside:
        people = A.one_year_older(group.people, pop.year)
        dead = np.zeros(people.n, bool)
        for women in (True, False):
            everyone = death_rates(women, pop.year - 1)
            rates = C.death_rates_apart(everyone, women, pop.year, homes.trend)[0]
            m = people.woman_a.astype(bool) == women
            dead[m] = _happens(rates[np.minimum(people.age_a[m], 110)], people.weight[m], rng)
        deaths += float(people.weight[dead].sum())
        estates[0].append(people.weight[dead])
        estates[1].append(people.wealth[dead])
        group.people = people.take(np.flatnonzero(~dead))
        _traits(group.people, rng)
        _retire(group.people, settings, even_out=False)
    pop = A.set_up_home(pop, homes.beside, rng)
    return pop, deaths, tuple(np.concatenate(x) for x in estates)


def step_year(
    pop: Population,
    base: Anchors,
    rng: np.random.Generator,
    settings: DynamicsSettings = CURRENT_LAW,
    strata: Sequence[IncomeStratum] = DEFAULT_STRATA,
    homes: C.CareHomes | None = None,
) -> tuple[Population, dict[str, float]]:
    """The population one year later, and the year's events. ``homes``: residents of care homes,
    updated in place; without it, their number is set again from the published shares."""
    if homes is None:
        homes = start_care_homes(pop, settings)
    pop = pop.take(np.arange(pop.n))
    pop.year += 1
    for f in ("age_a", "age_b"):
        x = getattr(pop, f)
        setattr(pop, f, np.where(x >= 0, x + 1, NONE))
    pop.children = np.where(pop.children >= 0, pop.children + 1, NONE)
    t = pop.year - START_YEAR
    pop, events, estates = _deaths(pop, rng, homes.trend)
    residents = _care_home_deaths(homes, pop.year, rng)
    events["deces_ehpa"] = float(residents[0].sum())
    estates = tuple(np.concatenate(x) for x in zip(estates, residents))
    pop, events["entrees_ehpa"] = _enter_care_homes(pop, homes, rng)
    pop, events["retours_chez_un_parent"] = _children_leave(pop, homes, rng)
    pop, events["separations"] = _separations(pop, rng)
    pop, events["deces_hors_menages"], others = _beside(pop, homes, settings, rng)
    estates = tuple(np.concatenate(x) for x in zip(estates, others))
    pop, events["unions"] = _unions(pop, rng, settings.couples)
    pop = _share_homes(pop, rng)
    pop = A.join(pop, homes.beside, rng, lambda x, p: _on_their_own(x, p, rng))
    events["naissances"] = _births(pop, settings.births, rng, homes.beside)
    pop, events["departs"] = _departures(pop, settings.migration, rng)
    pop = _arrivals(pop, settings.migration, rng)
    pop, passed_on = _pass_on(pop, estates, rng)
    events |= passed_on
    _traits(pop, rng)
    _retire(pop, settings)
    growth = (1.0 + settings.real_wage_growth) ** t
    set_work(
        pop,
        wage_bill_eur=None,
        mean_wage_eur=base.mean_wage * growth,
        path=settings.work,
        from_60=_work_from_60(pop, base),
    )
    pop.jobless_a, pop.jobless_b = (x * base.benefit_scale for x in (pop.jobless_a, pop.jobless_b))
    if settings.legal_age != R.REFERENCE_LEGAL_AGE:
        _work_of_held_back(pop, settings, rng)
    _wealth(pop, growth, base, rng)
    rows, weight = restratify(
        pop.income, pop.weight, sort_key(pop), rng, strata, apart=much_property(pop)
    )
    return pop.take(rows, weight), events


def jobs_at_a_date(pop: Population) -> float:
    """People at work on an average day of the year, as Insee counts them. For children at home, the
    months are not known: those in low-paid holiday and student jobs count for a third."""
    kids = pop.wage_children
    paid = kids > 0
    if not paid.any():
        return pop.total((pop.months_a + pop.months_b) / 12.0)
    # Four levels of pay (``CHILD_PAY`` and the same under 25, ``MINOR_PAY``, ``STUDENT_JOB_PAY``), each times the
    # same factor per household; the lowest is 0.24 of the highest, the next one 0.4
    unit = kids / np.exp(0.25 * pop.skill_a)[:, None]
    # 0.35 lies between a few weeks' pay and a full year's, whichever level is the highest here (0.24 or 0.3, then 0.4)
    student = paid & (unit < 0.35 * unit.max())
    at_work = np.where(student, PART_YEAR_WORKED[0], 1.0) * paid
    return pop.total((pop.months_a + pop.months_b) / 12.0 + at_work.sum(axis=1))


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
        "en_emploi_a_une_date": jobs_at_a_date(pop),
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
    homes = start_care_homes(pop, settings)
    out = [summary(pop) | homes.summary()]
    while pop.year < end_year:
        rng = np.random.default_rng([seed, pop.year])
        pop, events = step_year(pop, base, rng, settings, strata, homes)
        out.append(summary(pop) | homes.summary() | events)
        if pop.year in keep_years:
            kept[pop.year] = pop
    return out, kept
