"""Deaths of people with and without a partner (docs/HOUSEHOLD_POPULATION.md)."""

import numpy as np
import pytest

from france_2040.population import care_homes as C
from france_2040.population import dynamics as D
from france_2040.population import partner_deaths as M
from france_2040.population.households import build_population


def _group(seed=0, n=4000):
    rng = np.random.default_rng(seed)
    age = rng.integers(60, 70, n)
    single = rng.random(n) < 0.3
    # People alone are poorer
    twentieth = np.clip(rng.integers(0, 20, n) - 4 * single, 0, 19)
    by_income = np.linspace(2.0, 0.5, 20)[twentieth]
    return 0.001 * 1.08 ** (age - 50.0), by_income, rng.uniform(1, 5, n), single, twentieth, age


def test_three_published_facts_hold_at_once():
    rate, by_income, w, single, twentieth, age = _group()
    r = M.ratio(False, age)
    p = M.chances(rate, by_income, w, single, twentieth, r)
    assert np.sum(w * p) == pytest.approx(np.sum(w * rate))
    dead = [np.sum((w * p)[m]) for m in (single, ~single)]
    each = rate / (np.average(~single, weights=w) + np.average(single, weights=w) * r)
    wanted = [np.sum((w * each * r)[single]), np.sum((w * each)[~single])]
    assert dead[0] / dead[1] == pytest.approx(wanted[0] / wanted[1], rel=1e-6)
    now = np.bincount(twentieth, w * p, 20)
    goal = np.bincount(twentieth, w * rate * by_income, 20)
    assert now / now.sum() == pytest.approx(goal / goal.sum(), rel=0.02)


def test_the_gap_closes_with_age_and_is_wider_for_men():
    age = np.arange(40, 100)
    women, men = M.ratio(True, age), M.ratio(False, age)
    assert np.all(np.diff(men) <= 0) and np.all(np.diff(women) <= 0)
    assert np.all(men >= women) and np.all(women >= 1.0)
    assert np.all(M.ratio(False, np.arange(20, 40)) == 1.0)


def test_without_partners_nothing_changes():
    rate, by_income, w, _, twentieth, age = _group(1)
    single = np.ones(age.size, bool)
    p = M.chances(rate, by_income, w, single, twentieth, M.ratio(True, age))
    plain = rate * by_income
    assert p == pytest.approx(plain * np.sum(w * rate) / np.sum(w * plain))


def test_deaths_of_the_simulation():
    """Men of 60 to 69 without a partner die about 2.8 times as often, and the number of deaths does not move."""
    pop = build_population(3, n_candidates=2_000_000, n_common=200_000)
    pop.year += 1
    rng = np.random.default_rng(5)
    couple = pop.has_partner & ~pop.unrelated.astype(bool)
    men = ~pop.woman_a.astype(bool) & (pop.age_a >= 60) & (pop.age_a < 70)
    dead = np.mean([D._who_dies(pop, rng)[0] for _ in range(80)], axis=0)
    rate = [np.average(dead[men & m], weights=pop.weight[men & m]) for m in (~couple, couple)]
    assert rate[0] / rate[1] == pytest.approx(2.8, rel=0.15)
    everyone = C.death_rates_apart(D.death_rates(False, pop.year - 1), False, pop.year)[0]
    expected = np.average(everyone[pop.age_a[men]], weights=pop.weight[men])
    # Partners who are described second are left out: rough
    assert np.average(dead[men], weights=pop.weight[men]) == pytest.approx(expected, rel=0.2)
