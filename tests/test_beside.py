"""People who live beside the households described, adult children and old parents, and the starting
population by sex, age and place (docs/HOUSEHOLD_POPULATION.md)."""

from __future__ import annotations

import numpy as np
import pytest

from france_2040.population import beside as A
from france_2040.population import dynamics as D
from france_2040.population import living as L
from france_2040.population import tables as T
from france_2040.population.households import build_population


@pytest.fixture(scope="module")
def pop():
    return build_population(3, n_candidates=2_000_000, n_common=200_000)


def _copy(pop):
    return pop.take(np.arange(pop.n))


def _people(pop, groups=()):
    return pop.total(pop.persons) + sum(g.people.weight.sum() for g in groups)


def test_start_matches_the_census_by_sex_age_and_place(pop):
    """Before, the two sexes were fitted together for couples, and people alone by wide age groups: 170,000 to
    220,000 women of 50 to 54 were missing. The limit is the noise of one draw."""
    census = T.people_by_sex_and_place_2026()
    couple = pop.has_partner & ~pop.unrelated.astype(bool)
    alone = ~pop.has_partner & (pop.n_children == 0)
    ends = (*T.PLACE_AGES[1:], 200)
    for sex, woman in (("women", 1), ("men", 0)):
        for lo, hi, in_couple, single in zip(
            T.PLACE_AGES[2:], ends[2:], census[sex]["couple"][2:], census[sex]["alone"][2:]
        ):
            a = (pop.woman_a == woman) & (pop.age_a >= lo) & (pop.age_a < hi)
            b = (pop.woman_b == woman) & (pop.age_b >= lo) & (pop.age_b < hi)
            got = pop.total(couple & a) + pop.total(couple & b)
            assert got == pytest.approx(in_couple, abs=170_000), (sex, lo)
            assert pop.total(alone & a) == pytest.approx(single, abs=90_000), (sex, lo)


def test_number_of_households_is_that_of_the_census_rates(pop):
    assert pop.weight.sum() == pytest.approx(T.households_2026()["all"].sum(), rel=1e-6)


def test_people_beside_are_those_the_census_finds():
    hosted, institutions = A.shares(2026)
    assert np.all(hosted >= 0.0) and np.all(institutions >= 0.0)
    assert np.all(institutions[:, T.PLACE_AGES >= A.OLD] == 0.0)  # care homes are counted apart
    everyone = np.array(
        [
            np.add.reduceat(T.insee_population(2026, w), [15, *T.PLACE_AGES[1:]])
            for w in (True, False)
        ]
    )
    other = sum(x["other"].sum() for x in T.people_by_sex_and_place_2026().values())
    described = 2.0 * T.households_2026()["several_people_no_family"].sum()
    assert np.sum(hosted * everyone) == pytest.approx(other - described)
    assert 0.5e6 < np.sum(institutions * everyone) < 1.2e6


def test_estates_of_people_beside_are_passed_on(pop):
    pop = _copy(pop)
    homes = D.start_care_homes(pop)
    pop.year += 1
    owned = sum(g.people.total(g.people.wealth) for g in homes.beside)
    before = pop.total(pop.wealth) + owned
    pop, deaths, (w, wealth) = D._beside(pop, homes, D.CURRENT_LAW, np.random.default_rng(4))
    assert deaths == pytest.approx(w.sum()) and deaths > 0.0
    owned = sum(g.people.total(g.people.wealth) for g in homes.beside)
    assert pop.total(pop.wealth) + owned + np.sum(w * wealth) == pytest.approx(before)


def test_nobody_is_lost_between_households_and_people_beside(pop):
    pop, rng = _copy(pop), np.random.default_rng(1)
    groups = A.start(pop, 2026)
    before = _people(pop, groups)
    number = [g.people.weight.sum() for g in groups]
    pop = A.set_up_home(pop, groups, rng)
    assert _people(pop, groups) == pytest.approx(before)
    left = 1.0 - groups[0].people.weight.sum() / number[0]
    assert left > 0.15  # people hosted come and go ...
    assert groups[1].people.weight.sum() > 0.9 * number[1]  # ... institutions hardly move
    pop = A.join(pop, groups, rng, lambda x, p: D._on_their_own(x, p, rng))
    assert _people(pop, groups) == pytest.approx(before)
    for g, n in zip(groups, number):
        assert g.people.weight.sum() == pytest.approx(n, rel=0.05)
        assert not g.people.owner.any() and not g.people.has_partner.any()


def test_shares_beside_stay_those_of_the_census(pop):
    pop, base = _copy(pop), D.Anchors.of(pop)
    homes = D.start_care_homes(pop)
    first = [g.share for g in homes.beside]
    for _ in range(5):
        rng = np.random.default_rng([3, pop.year])
        pop, _ = D.step_year(pop, base, rng, homes=homes)
    everyone = A._count(pop) + sum(A._count(g.people) for g in homes.beside)
    for g, share in zip(homes.beside, first):
        assert g.share is share
        goal = share * everyone
        assert A._count(g.people).sum() == pytest.approx(goal.sum(), rel=0.10)


def test_homes_that_end_are_those_of_the_simulation(pop):
    """The chance used to correct departures, against deaths and entries as they are drawn."""
    pop = _copy(pop)
    pop.year += 1
    homes = D.start_care_homes(pop)
    parent = ~pop.has_partner & (pop.children.max(axis=1) >= 18)
    rng, seen = np.random.default_rng(2), []
    for _ in range(240):
        dead = D._who_dies(pop, rng, homes.trend)[0]
        enters = D._happens(D._care_home_chances(pop, homes), np.tile(pop.weight, 2), rng)[: pop.n]
        seen.append(pop.total(parent & (dead | enters)))
    assert pop.total(D._homes_that_end(pop, homes) * parent) == pytest.approx(
        np.mean(seen), rel=0.08
    )


def test_children_who_lose_their_last_parent_count_once(pop):
    """Those who leave and those whose last parent is gone add up to the census chance under 45."""
    said, left, lost, stock = L.yearly_chances()["leave"][4], [], [], 0.0
    for seed in range(20):
        new, rng = _copy(pop), np.random.default_rng(seed)
        new.year += 1
        homes = D.start_care_homes(new)
        kids = (new.children >= 35) & (new.children < 45)
        stock = np.sum(new.weight[:, None] * kids)
        before = new.weight[(new.age_a >= 35) & (new.age_a < 45)].sum()
        dead = D._who_dies(new, rng, homes.trend)[0] & ~new.has_partner
        eldest = new.children.max(axis=1)
        lost.append(new.total(dead & (eldest >= 35) & (eldest < 45)))
        after, _ = D._children_leave(new, homes, rng)
        own = after.weight[(after.age_a >= 35) & (after.age_a < 45)].sum()
        left.append(own - before)
    both = (np.mean(left) + np.mean(lost)) / stock
    assert both == pytest.approx(said * L.leave_trend(2027), rel=0.15)


def test_adults_who_go_back_to_a_parent(pop):
    before, rng = _people(pop), np.random.default_rng(5)
    wealth = pop.total(pop.wealth)
    old = ~pop.has_partner & (pop.age_a >= 65)
    lone = pop.total(old & (pop.n_children > 0))
    after, back = D._come_back(_copy(pop), 40_000.0, rng)
    assert back == pytest.approx(40_000.0, rel=0.35)
    assert _people(after) == pytest.approx(before)
    assert after.total(after.wealth) == pytest.approx(wealth)
    assert pop.weight.sum() - after.weight.sum() == pytest.approx(back)
    old = ~after.has_partner & (after.age_a >= 65)
    assert after.total(old & (after.n_children > 0)) == pytest.approx(lone + back)
    child = after.children[:, 0]
    mature = ~after.has_partner & (child >= 45)
    assert np.all((after.age_a - child)[mature] >= 14)
    same, none = D._come_back(pop, 0.0, rng)
    assert none == 0.0 and same is pop


def test_separations_follow_each_partner_s_age(pop):
    chance = D._separation_chances(pop)
    couple = pop.has_partner & ~pop.unrelated.astype(bool)
    for lo, hi, rate in ((18, 30, 0.083), (30, 40, 0.038), (60, 75, 0.005)):
        a = couple & (pop.age_a >= lo) & (pop.age_a < hi)
        b = couple & (pop.age_b >= lo) & (pop.age_b < hi)
        got = (pop.total(chance * a) + pop.total(chance * b)) / (pop.total(a) + pop.total(b))
        assert got == pytest.approx(rate, rel=0.02), lo
