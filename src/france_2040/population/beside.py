"""Adults who live neither in a household described here nor in a care home.

Two groups, 1.2 million adults in all, many of them under 30:

- people hosted by a family, one in three of those whom the census finds living with others;
- residents of institutions under 65 (student residences, workers' hostels, prisons, barracks), the 16,000
  younger residents of care homes included.

Until 31 December 2026 they were left out of the starting population and never came back, so their generation
stayed too small: people in their thirties were missing nine years later. They are now kept beside the
households, and their share of each sex and age stays that of the census. People hosted come and go as those
who share a home do (``living``). Institutions only change as each generation grows older.

Assumed: the constant shares, and that these people are like those of their age who live alone.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np

from . import living as L
from . import loans as K
from . import tables as T
from .draws import happens
from .households import Population, by_age, concat

FIRST = 18  # younger ones are left out: the census has one figure for 15 to 19, spread evenly here
OLD = 65  # from this age, institutions are care homes, counted in ``care_homes``
_COPIES = 8  # records of each sex and age group at the start


@dataclass
class Beside:
    people: Population  # one record each, alone
    share: np.ndarray  # to keep: women then men, by age group
    hosted: bool


def _group(age: np.ndarray) -> np.ndarray:
    return np.searchsorted(T.PLACE_AGES[1:], age, side="right")


def _cell(pop: Population) -> tuple[np.ndarray, np.ndarray]:
    """Place of each reference person in tables by sex (women, men) and age group."""
    return 1 - pop.woman_a.astype(int), _group(pop.age_a)


def shares(year: int) -> tuple[np.ndarray, np.ndarray]:
    """Share of the adults of each sex (women, men) and age group (``T.PLACE_AGES``) hosted by a family,
    then in institutions."""
    people = T.people_by_sex_and_place_2026()
    described = 2.0 * T.households_2026()["several_people_no_family"].sum()
    part = 1.0 - described / sum(people[sex]["other"].sum() for sex in people)
    first = [15, *T.PLACE_AGES[1:]]  # Insee's first group starts at 15
    hosted, institutions = [], []
    for sex in ("women", "men"):
        everyone = np.add.reduceat(T.insee_population(year, sex == "women"), first)
        away = everyone - sum(people[sex].values())
        # The census and the population on 1 January do not cut ages alike: wide groups from 25
        for lo, hi in ((25, 45), (45, OLD)):
            m = (T.PLACE_AGES >= lo) & (T.PLACE_AGES < hi)
            away[m] = everyone[m] * away[m].sum() / everyone[m].sum()
        institutions.append(np.where(T.PLACE_AGES < OLD, np.maximum(away, 0.0), 0.0) / everyone)
        hosted.append(part * people[sex]["other"] / everyone)
    return np.array(hosted), np.array(institutions)


def _count(pop: Population) -> np.ndarray:
    """Adults by sex and age group. Half of the children at home are women."""
    age, woman, w = pop.ages_and_weights()
    m = age >= FIRST
    woman = np.where(np.isnan(woman[m]), 0.5, woman[m])
    g, w, size = _group(age[m]), w[m], T.PLACE_AGES.size
    return np.stack([np.bincount(g, w * woman, size), np.bincount(g, w * (1.0 - woman), size)])


def _alone(pop: Population) -> np.ndarray:
    return ~pop.has_partner & (pop.n_children == 0) & (pop.age_a >= FIRST)


def _no_home(pop: Population) -> Population:
    """They have no home of their own."""
    pop.owner = np.zeros(pop.n, bool)
    pop.social_tenant = np.zeros(pop.n, bool)
    pop.property_share, pop.rent_yield = np.zeros(pop.n), np.zeros(pop.n)
    K.clear(pop, np.ones(pop.n, bool))
    return pop


def start(pop: Population, census_year: int) -> list[Beside]:
    """The two groups beside ``pop``, with the shares of ``census_year``, that of the tables."""
    here, single, (sex, group) = _count(pop), _alone(pop), _cell(pop)
    both = shares(census_year)
    out = []
    for share, hosted in zip(both, (True, False)):
        goal = here * share / (1.0 - sum(both))
        rows, weight = [np.zeros(0, int)], [np.zeros(0)]
        for i, g in zip(*np.nonzero(goal)):
            m = np.flatnonzero(single & (sex == i) & (group == g))
            if m.size:
                cum = np.cumsum(pop.weight[m])
                at = np.searchsorted(cum, (np.arange(_COPIES) + 0.5) / _COPIES * cum[-1])
                rows.append(m[at])
                weight.append(np.full(_COPIES, goal[i, g] / _COPIES))
        people = _no_home(pop.take(np.concatenate(rows), np.concatenate(weight)))
        out.append(Beside(people, share, hosted))
    return out


def _missing(pop: Population, groups: list[Beside], one: Beside) -> np.ndarray:
    """People to add for ``one`` group to have its share of each sex and age."""
    everyone = _count(pop) + sum(_count(x.people) for x in groups)
    return one.share * everyone - _count(one.people)


def set_up_home(pop: Population, groups: list[Beside], rng: np.random.Generator) -> Population:
    """Those who take a home of their own: people hosted as often as those who share one, and in both groups
    as many as needed not to be above the share. In place; returns the households with them."""
    new = [pop]
    for x in groups:
        people = x.people
        above = -_missing(pop, groups, x) / np.maximum(_count(people), 1.0)
        chance = above[_cell(people)]
        if x.hosted:
            chance = np.maximum(chance, by_age(people.age_a, L.SEPARATE[0], L.STOP_SHARING))
        out = happens(np.clip(chance, 0.0, 0.9), people.weight, rng)
        new.append(people.take(np.flatnonzero(out)))
        x.people = people.take(np.flatnonzero(~out))
    return concat(new)


def join(
    pop: Population,
    groups: list[Beside],
    rng: np.random.Generator,
    leave_parents: Callable[[Population, np.ndarray], tuple[Population, Population]],
) -> Population:
    """Those who go and live beside, as many as needed for each group to have its share. They lived alone or, for
    institutions and under 25, with their parents just as often. ``leave_parents`` returns the households
    that the children chosen leave, and these children on their own. In place."""
    for x in groups:
        gap, single, cell = _missing(pop, groups, x), _alone(pop), _cell(pop)
        source = np.zeros_like(gap)
        np.add.at(source, tuple(c[single] for c in cell), pop.weight[single])
        kid = (pop.children >= FIRST) & (pop.children < 25) & (not x.hosted)
        w = np.broadcast_to(pop.weight[:, None], kid.shape)
        source += 0.5 * np.bincount(_group(pop.children[kid]), w[kid], gap.shape[1])
        rate = np.clip(gap / np.maximum(source, 1.0), 0.0, 0.9)
        goes = happens(np.where(single, rate[cell], 0.0), pop.weight, rng)
        leaves = np.zeros(kid.shape)
        leaves[kid] = rate.mean(axis=0)[_group(pop.children[kid])]
        new = pop.take(np.flatnonzero(goes))
        pop, children = leave_parents(pop.take(np.flatnonzero(~goes)), leaves[~goes])
        x.people = concat([x.people, _no_home(new), _no_home(children)])
    return pop


def one_year_older(people: Population, year: int) -> Population:
    people = replace(people, year=year)
    people.age_a = people.age_a + 1
    return people
