"""Who owns property by income, and who lives with whom, now and in 2040.

Two errors of December 2026 are guarded here: the richest by income owned nearly all large
properties, and people under 30 living alone rose by half in fourteen years."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from france_2040.parameters import GROSS_PER_DECLARED_WAGE
from france_2040.population import build_population, restratify, simulate
from france_2040.population import dynamics as D
from france_2040.population import households as H
from france_2040.population import living as L
from france_2040.population import tables as T
from france_2040.population.strata import rank

TOP = 40_700.0  # 0.1 % of tax units
# Property wealth tax, 2025: payers and mean tax by bracket, from the highest (DGFiP Statistiques n° 33
# and 45, policyengine-fr docs/ASSUMPTIONS.md §4.19)
IFI = ((2_300, 189_200.0), (8_600, 49_194.0), (40_200, 17_487.0), (142_500, 5_400.0))


@pytest.fixture(scope="module")
def pop():
    # A third of the usual pool, to be quick
    return build_population(n_candidates=2_000_000, n_common=150_000)


@pytest.fixture(scope="module")
def later(pop):
    return [simulate(pop, 2040, keep_years=(2040,), seed=s)[1][2040] for s in (1, 2)]


def _above(x, w):
    order = np.argsort(-x, kind="stable")
    out = np.empty(x.size)
    out[order] = np.cumsum(w[order]) - 0.5 * w[order]
    return out


def _wealth_tax(pop):
    place, tax, low = _above(pop.property_value, pop.weight), np.zeros(pop.n), 0.0
    for payers, mean in IFI:
        tax[(place >= low) & (place < low + payers)] = mean
        low += payers
    return tax


def _taxed_income(pop):
    """Close to reference income, by household."""
    pay = pop.wage_a + pop.wage_b
    other = pop.pension_a + pop.pension_b + pop.jobless_a + pop.jobless_b
    return 0.9 * (pay / GROSS_PER_DECLARED_WAGE + other) + pop.capital_income + pop.rents


def _top_by_both(pop):
    rich = _above(pop.income, pop.weight) < TOP
    return pop.total(rich & (_above(pop.property_value, pop.weight) < TOP))


# --- property and income -----------------------------------------------------------------------------


def test_large_properties_are_not_all_owned_by_the_highest_incomes(pop, later):
    """Set on these figures (National Assembly, report 3056, DGFiP 2022): 6,900 tax units in the top 0.1 %
    both by income and by property, 15 % of the wealth tax paid by the top 0.1 % by income. It was 17,700 and
    40 % by this measure. No single value gives both, hence the wide bounds."""
    for p in (pop, *later):
        assert 2_000 < _top_by_both(p) < 10_000, p.year
        tax = _wealth_tax(p)
        rich = _above(p.income, p.weight) < TOP
        assert 0.05 < p.total(tax * rich) / p.total(tax) < 0.30, p.year


def test_one_household_in_twenty_is_rich_both_ways(pop):
    """Set: 5.3 % of households in the top tenth of wealth and of living standards (Insee, 2021)."""
    wealth, living = rank(pop.wealth, pop.weight), rank(pop.income / pop.uc, pop.weight)

    def both(p):
        return pop.total((wealth >= 1 - p) & (living >= 1 - p)) / pop.weight.sum()

    assert both(0.10) == pytest.approx(0.053, abs=0.008)
    # Not used to set anything: 45 % of them are in the top twentieth both ways (same source)
    assert both(0.05) / both(0.10) == pytest.approx(0.45, abs=0.08)  # 0.49 over eight draws


def test_income_of_wealth_tax_payers_not_used_to_build_it(pop):
    """Income below which are 20, 40, 60 and 80 % of payers, 2022 (Comité d'évaluation des réformes de la
    fiscalité du capital, October 2023, table A17)."""
    payer = _wealth_tax(pop) > 0.0
    income, w = _taxed_income(pop)[payer], pop.weight[payer]
    order = np.argsort(income)
    place = np.cumsum(w[order]) / w.sum()
    got = income[order][np.searchsorted(place, (0.2, 0.4, 0.6, 0.8))]
    assert got == pytest.approx([62_000, 98_000, 146_000, 257_000], rel=0.30)


def test_wealth_keeps_its_published_distribution(pop):
    place = rank(pop.wealth, pop.weight)
    order = np.argsort(place)
    for p, eur in zip(T.value("wealth_probs")[4:], T.value("wealth_net_eur")[4:]):
        assert np.interp(p, place[order], pop.wealth[order]) == pytest.approx(eur, rel=0.08), p


def test_property_changes_hands_but_not_its_distribution():
    rng = np.random.default_rng(0)
    wealth = 200_000.0 * np.exp(1.1 * rng.standard_normal(40_000))
    prop, w = 0.6 * wealth**0.98, rng.uniform(1.0, 5.0, wealth.size)
    new, other = H._share_out_property(prop, wealth - prop, w, rng)
    q = np.linspace(0.05, 0.995, 40)

    def curve(x):
        order = np.argsort(x)
        return np.interp(q, np.cumsum(w[order]) / w.sum(), x[order])

    assert curve(new) == pytest.approx(curve(prop), rel=0.03)
    assert np.sum(w * other) == pytest.approx(np.sum(w * (wealth - prop)))
    assert np.corrcoef(rank(new, w), rank(prop, w))[0, 1] < 0.75
    assert np.all(other > 0.0)


def test_households_with_much_property_get_records_of_their_own():
    rng = np.random.default_rng(0)
    n = 60_000
    income, w, place = rng.random(n), np.ones(n), rng.random(n)
    apart = np.searchsorted((0.99, 0.999), place, side="right")
    rows, weight = restratify(income, w, rng.random(n), rng, force=True, apart=apart)
    assert rows.size == 10_500
    assert weight.sum() == pytest.approx(n)
    low = income[rows] < 0.9
    for level, share in ((1, 0.04), (2, 0.03)):
        kept = apart[rows] == level
        assert weight[kept].sum() == pytest.approx(np.sum(apart == level), rel=0.02)
        # Without this rule: 60 and 6 or so among the poorer 90 %
        assert np.sum(kept & low) >= share * 2_490, level


# --- living arrangements -------------------------------------------------------------------------------


def test_yearly_chances_turn_the_census_of_2010_into_that_of_2015():
    chance = L.yearly_chances()
    x = L._by_single_age(L._shares(2010))
    got = L._five_years(np.concatenate(list(chance.values())), x)
    miss = np.abs(got - L._shares(2015)[:, :11])
    assert miss[:2].max() < 0.012  # children at home, couples
    assert miss.max() < 0.035
    assert all(np.all((v > 0.001) & (v < 0.35)) for v in chance.values())


def _alone(pop, lo, hi):
    m = ~pop.has_partner & (pop.n_children == 0) & (pop.age_a >= lo) & (pop.age_a <= hi)
    return pop.total(m)


def test_living_arrangements_in_2040_beside_insee_s_projection(pop, later):
    """None of these is set. Insee and SDES, central scenario (2024): from 2026 to 2040, people alone aged 30 or
    less +6 %, 31 to 60 +10 %, single parents +9 %, all households +7 %. It was +56, -17, -14 and +11 %."""

    def growth(f):
        return np.mean([f(p) for p in later]) / f(pop) - 1.0

    assert -0.10 < growth(lambda p: _alone(p, 18, 30)) < 0.27
    assert 0.0 < growth(lambda p: _alone(p, 31, 60)) < 0.28
    assert growth(lambda p: p.total(~p.has_partner & (p.n_children > 0))) > -0.11
    assert 0.05 < growth(lambda p: p.weight.sum()) < 0.108
    # People who share a home without being a family used to disappear
    assert growth(lambda p: p.total(p.unrelated)) > -0.30


def test_young_adults_do_not_leave_their_parents_too_early(pop, later):
    """Share living with their parents, 2023 census: 50 % at 20-24, 14 % at 25-34. It was 44 and 5 % in 2040."""
    for lo, hi, least in ((20, 25, 0.41), (25, 35, 0.085)):
        shares = []
        for p in later:
            ages, _, w = p.ages_and_weights()
            child = p.weight[:, None] * ((p.children >= lo) & (p.children < hi))
            shares.append(child.sum() / w[(ages >= lo) & (ages < hi)].sum())
        assert np.mean(shares) > least, lo


def test_large_families_fall_no_faster_than_children(pop, later):
    def minors(p):
        return np.sum((p.children >= 0) & (p.children < 18), axis=1)

    children = np.mean([p.total(minors(p)) for p in later]) / pop.total(minors(pop))
    families = np.mean([p.total(minors(p) > 1) for p in later]) / pop.total(minors(pop) > 1)
    assert families > children - 0.06


def test_births_by_rank_and_time_between_children(pop):
    pop = replace(pop, year=2027)  # births of 2026
    p = D._birth_chances(pop, 1.0) * pop.weight
    n = np.minimum(pop.n_children, 3)
    assert np.bincount(n, p) / p.sum() == pytest.approx(D.BIRTHS_BY_RANK, abs=0.01)
    assert p.sum() == pytest.approx(D._expected_births(pop).sum(), rel=0.01)
    youngest = np.where(pop.children >= 0, pop.children, 99).min(axis=1)
    # 4.0 years before a second child, 4.4 before a third (Insee, 2012): not set
    for k, years in ((1, 4.0), (2, 4.4)):
        assert np.average(youngest[n == k], weights=p[n == k]) == pytest.approx(years, abs=0.9)


def test_separations_by_age_and_with_children(pop):
    chance = D._separation_chances(pop)
    couple = pop.has_partner & ~pop.unrelated
    n = pop.total(chance * couple)
    assert n == pytest.approx(425_000, rel=0.12)  # a year in 2011-2014 (Insee), not set
    minor = np.any((pop.children >= 0) & (pop.children < 18), axis=1)
    assert pop.total(chance * couple * minor) / n == pytest.approx(0.51, abs=0.05)
    # The rate of each age, whichever partner has it: ``test_beside``


def test_arrivals_and_departures_have_insee_s_ages(pop):
    balance = D._balance(1.0)
    new = D._arrivals(pop, 1.0, np.random.default_rng(3))
    came = new.take(np.arange(pop.n, new.n))
    ages, _, w = came.ages_and_weights()
    assert w.sum() == pytest.approx(np.maximum(balance[:60], 0.0).sum())
    assert ages.max() < 60
    children = np.maximum(balance[:15], 0.0).sum()
    assert w[ages < 15].sum() == pytest.approx(children, rel=0.30)
    before = pop.total(pop.persons)
    rest, gone = D._departures(pop.take(np.arange(pop.n)), 1.0, np.random.default_rng(3))
    assert gone == pytest.approx(-np.minimum(balance[:60], 0.0).sum(), rel=0.25)
    assert before - rest.total(rest.persons) == pytest.approx(gone)


# --- homes and income ----------------------------------------------------------------------------------


def _owners_by_quarter(p):
    place = rank(p.income / p.uc, p.weight)
    quarters = [(place >= a) & (place < a + 0.25) for a in (0.0, 0.25, 0.5, 0.75)]
    return np.array([np.average(p.owner[m], weights=p.weight[m]) for m in quarters])


def _homes_by_living_standard(p, home):
    """Share of people in this kind of home: the 14.6 % with the lowest incomes, up to 40 %, above.
    Students living alone are left out, as in the source."""
    people = p.weight * p.persons
    place = rank(p.income / p.uc, people)
    counted = (p.age_a >= 25) | p.has_partner
    groups = [(place >= a) & (place < b) & counted for a, b in ((0, 0.146), (0.146, 0.4), (0.4, 1))]
    return np.array([np.average(home[m], weights=people[m]) for m in groups])


def test_some_low_incomes_own_their_home_and_some_high_ones_rent(pop, later):
    """36, 53, 69 and 82 % of owners by quarter of living standard (Insee, 2015 survey, 5371267). With one close link between
    income and wealth, the poorest quarter had 15 % and the richest 90 %: too many poor tenants, and
    housing benefit 3 billion too high. The next years start from there and must stay close."""
    published = np.array([0.356, 0.529, 0.689, 0.815])
    # Third quarter: six draws give 0.61 to 0.65, a little under the survey
    assert _owners_by_quarter(pop) == pytest.approx(published, abs=0.09)
    for p in later:
        assert _owners_by_quarter(p) == pytest.approx(published, abs=0.09), p.year


def test_social_and_private_tenants_by_living_standard(pop):
    """DREES, from the 2019 income survey. Private tenants include people housed for free;
    in the middle they are too few here, by 5 to 7 points in ten draws."""
    social = pop.social_tenant.astype(bool)
    private = ~pop.owner.astype(bool) & ~social
    assert _homes_by_living_standard(pop, social) == pytest.approx([0.369, 0.245, 0.064], abs=0.06)
    assert _homes_by_living_standard(pop, private) == pytest.approx([0.363, 0.291, 0.185], abs=0.10)


# --- couples: past trend, chosen path, how the chances are used ------------------------------------------


def _between_two_censuses(first: int, last: int) -> tuple[float, float]:
    """Multiples of the chances of leaving home and of forming a couple that turn the census of ``first`` into
    that of ``last``: children at home and people in a couple at 20-64."""
    chance, x = L.yearly_chances(), L._by_single_age(L._shares(first))
    goal = L._shares(last)[:2, 1:10].ravel()

    def gap(v: np.ndarray) -> np.ndarray:
        y, age = x, L._AGES
        for _ in range(last - first):
            age = age + 1
            y = L._next_year(
                y, age, chance["leave"] * v[0], chance["union"] * v[1], chance["share"]
            )
        got = [[z[(age >= a) & (age < a + 5)].mean() for a in range(20, 65, 5)] for z in y[:2]]
        return np.ravel(got) - goal

    v = np.ones(2)
    for _ in range(12):
        slope = np.stack([(gap(v + 1e-4 * e) - gap(v)) / 1e-4 for e in np.eye(2)], axis=1)
        v = v - np.linalg.lstsq(slope, gap(v), rcond=None)[0]
    return float(v[0]), float(v[1])


def test_the_past_fall_of_the_chances_is_that_of_the_censuses(monkeypatch):
    from france_2040.population import blind_test as X

    x = {k: np.asarray(v, float)[3:] for k, v in X.DATA["people_2006_by_way_of_living"].items()}
    people = {k: x[k] for k in ("child", "alone", "other")}
    people |= {
        "couple": x["couple_no_child"] + x["couple_child"],
        "single_parent": x["lone_parent"],
    }
    monkeypatch.setitem(T.INSEE, "people_2006_by_place", people)
    for first, last in ((2006, 2010), (2010, 2015), (2015, 2023)):
        middle = 0.5 * (first + last)
        leave, union = _between_two_censuses(first, last)
        assert L.leave_trend(middle) == pytest.approx(leave, abs=0.03), first
        assert L.union_trend(middle) == pytest.approx(union, abs=0.015), first


def test_couples_go_on_becoming_rarer_but_more_slowly():
    def fall(a, b, path="central"):
        return 1.0 - (L.union_trend(b, path) / L.union_trend(a, path)) ** (1.0 / (b - a))

    assert fall(2010, 2023) == pytest.approx(0.016, abs=1e-3)
    assert fall(2026, 2056) == pytest.approx(0.008, abs=1e-3)
    assert fall(2026, 2056, "constant") == 0.0
    assert fall(2026, 2056, "past_pace") == pytest.approx(fall(2010, 2023))
    # The three paths only part after the last census
    assert len({L.union_trend(2023, p) for p in L.UNION_PATHS}) == 1


def test_as_many_couples_form_as_the_census_chances_say(pop):
    p = D._union_chances(pop)
    single, woman = ~pop.has_partner, pop.woman_a.astype(bool)
    said = pop.total(np.where(single, L.union_chance(pop.age_a, woman, pop.year), 0.0))
    assert pop.total(p) == pytest.approx(said, rel=0.01)
    assert pop.total(p * woman) == pytest.approx(pop.total(p * ~woman), rel=0.01)
    assert not p[~single].any()
    late = [
        np.average(p[m], weights=pop.weight[m])
        for lo in (60, 80)
        if (m := single & (pop.age_a >= lo) & (pop.age_a < lo + 10)).any()
    ]
    assert late[1] < 0.5 * late[0]
    # Single parents less often than others of the same sex and age
    parent = pop.n_children > 0
    m = single & woman & (pop.age_a >= 30) & (pop.age_a < 35)
    assert p[m & parent].mean() == pytest.approx(0.75 * p[m & ~parent].mean())


def test_chances_by_sex_give_as_many_men_as_women(pop):
    """Calculated apart, from the women and the men of two censuses: they meet, though nothing asks them to."""
    single, woman = ~pop.has_partner, pop.woman_a.astype(bool)
    p = np.where(single, L.union_chance(pop.age_a, woman, 2026), 0.0)
    assert pop.total(p * woman) == pytest.approx(pop.total(p * ~woman), rel=0.06)
    old = pop.age_a >= 60  # published: men form a couple again more often, above all late in life
    assert pop.total(p * ~woman * old) > 1.5 * pop.total(p * woman * old)


def test_daughters_leave_earlier():
    rng = np.random.default_rng(1)
    leave = {a: L.is_daughter(np.full(20_000, a), rng, leaves=True).mean() for a in (19, 24, 32)}
    assert leave[19] > 0.52 > leave[24] > leave[32]
    # At 30-34, 75,000 daughters and 182,000 sons lived with a parent in 2015 (census)
    assert L.is_daughter(np.full(20_000, 32), rng, leaves=False).mean() == pytest.approx(
        0.3, abs=0.04
    )


def test_the_simulation_uses_the_sex_of_the_census(pop):
    """Undoing one of the three uses must be seen: leaving home, taking over a home, sharing one."""
    rng = np.random.default_rng(4)
    grown = pop.take(np.flatnonzero(pop.n_children > 0))
    for age, expected in ((19, 0.57), (30, 0.36)):
        new = pop.take(np.flatnonzero(pop.n_children > 0))
        new.children = np.where(new.children >= 0, age, new.children)
        _, gone = D._on_their_own(new, np.where(new.children >= 0, 0.2, 0.0), rng)
        gone = gone.woman_a
        assert gone.mean() == pytest.approx(expected, abs=0.06), age
    grown.children = np.where(grown.children >= 0, 32, grown.children)
    D._adult_child_takes_over(grown, np.ones(grown.n, bool), rng)
    assert grown.woman_a.mean() == pytest.approx(0.3, abs=0.05)
    assert L.share_chance(np.array([30]), np.array([False])) > 1.4 * L.share_chance(
        np.array([30]), np.array([True])
    )
