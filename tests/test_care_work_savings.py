"""Three faults of the yearly simulation, found by the 2015-2023 backtest and a review: nobody entered a
care home, employment by age was frozen, and capital income stayed with those who were rich in 2026."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from france_2040.population import (
    build_population,
    care_homes,
    dynamics,
    savings,
    simulate,
    work_path,
)
from france_2040.population import tables as T
from france_2040.population.dynamics import (
    Anchors,
    DynamicsSettings,
    _enter_care_homes,
    death_rates,
    jobs_at_a_date,
    start_care_homes,
)
from france_2040.population.households import set_work

LATER = 2026 + 11  # the time between two of Insee's wealth surveys


@pytest.fixture(scope="module")
def pop():
    return build_population()


@pytest.fixture(scope="module")
def run(pop):
    years, kept = simulate(pop, 2045, keep_years=(LATER, 2045))
    return {r["annee"]: r for r in years}, kept


# --- care homes ------------------------------------------------------------------------------------


def test_residents_are_those_drees_counts():
    """End of 2023, 65 and over: 586,500 (602,900 with those under 65)."""
    people = 0.0
    for woman in (True, False):
        before, after = (T.insee_population(y, woman) for y in (2023, 2026))
        mid_2023 = before + (after - before) / 3.0
        people += np.sum(mid_2023 * care_homes.share_in_homes(woman, 2023)[: mid_2023.size])
    assert people + care_homes.UNDER_65 == pytest.approx(602_900, rel=0.02)


@pytest.mark.parametrize("woman", [True, False])
def test_entries_keep_the_published_share_and_deaths_add_up(woman):
    """One generation followed from 65 to 100, without any random draw."""
    outside, homes = 1.0, 0.0
    share = care_homes.share_in_homes(woman, 2026)
    outside, homes = 1.0 - share[65], share[65]
    for age, year in zip(range(66, 101), range(2027, 2062)):
        q = death_rates(woman, year - 1)
        apart, in_homes = care_homes.death_rates_apart(q, woman, year)
        deaths = outside * apart[age] + homes * in_homes[age]
        assert deaths == pytest.approx((outside + homes) * q[age], rel=0.02)
        assert in_homes[age] > apart[age]
        outside, homes = outside * (1 - apart[age]), homes * (1 - in_homes[age])
        enter = outside * care_homes.entry_chance(q, woman, year)[age]
        outside, homes = outside - enter, homes + enter
        goal = care_homes.share_in_homes(woman, year)[age]
        assert homes / (homes + outside) == pytest.approx(goal, rel=0.03), age


def test_the_very_old_leave_ordinary_households(run):
    years, kept = run
    assert years[2026]["residents_ehpa"] == pytest.approx(610_000, rel=0.05)
    # DREES's middle projection: 1.32 times as many people of 60 and over in 2040 as in 2026. Here 1.25 on
    # average, 1.14 to 1.32 in one draw. Without entries, nearly all would have died
    assert 1.08 < years[2040]["residents_ehpa"] / years[2026]["residents_ehpa"] < 1.45
    assert all(r["entrees_ehpa"] > 100_000 for y, r in years.items() if y > 2026)
    ages, _, w = kept[2045].ages_and_weights()
    # In 2023, 87 % of people of 80 and over live in ordinary housing (census). All of them stayed before
    everyone = T.insee_population(2045)[80:].sum()
    assert w[ages >= 80].sum() / everyone == pytest.approx(0.87, abs=0.045)


def test_people_without_a_partner_enter_more_often(pop):
    pop = replace(pop, year=2027)
    old = (pop.age_a >= 80) & (pop.age_a < 95)
    alone, couple = old & ~pop.has_partner, old & pop.has_partner & ~pop.unrelated.astype(bool)
    homes = start_care_homes(pop)
    before = homes.weight.sum()
    left, entered = _enter_care_homes(pop.take(np.arange(pop.n)), homes, np.random.default_rng(0))
    assert homes.weight.sum() - before == pytest.approx(entered)
    assert pop.total(pop.persons) - left.total(left.persons) == pytest.approx(entered)
    still_alone = left.weight[(left.age_a >= 80) & (left.age_a < 95) & ~left.has_partner].sum()
    # Partners left behind join those who live alone: count couples instead
    still_couple = left.weight[(left.age_a >= 80) & (left.age_a < 95) & left.has_partner].sum()
    assert still_couple / pop.weight[couple].sum() > 0.93
    assert still_alone / pop.weight[alone].sum() < 0.98


# --- work ------------------------------------------------------------------------------------------


def test_employment_rises_as_the_cor_projects(run):
    """COR, June 2026: from 69.3 % of people aged 15-64 in 2025 to a little under 72 % after 2040."""

    def rate(p):
        ages, _, w = p.ages_and_weights()
        old = sum(
            np.sum(p.weight * getattr(p, f"months_{s}") / 12.0 * (getattr(p, f"age_{s}") >= 65))
            for s in "ab"
        )
        return (jobs_at_a_date(p) - old) / w[(ages >= 15) & (ages < 65)].sum()

    # Four draws give 72.6 %, from 69.0 in 2026: half a point to one point above the COR. One draw moves by 0.3
    assert rate(run[1][2045]) == pytest.approx(0.72, abs=0.018)


def test_as_many_people_work_under_25_as_published(pop):
    """Insee, 2025: 34.5 % at 15-24. It was 25 % while the rate was given to people of 18 to 24 only."""
    from france_2040.population.backtest import _at_work

    found = _at_work(pop)["job_15_24"]
    # One draw varies by 1.6 points; the mean of six is 35.6
    assert found == pytest.approx(34.5, abs=4.0)
    minors = pop.children[(pop.children >= 15) & (pop.children < 18)]
    assert minors.size and np.any(pop.wage_children[(pop.children >= 15) & (pop.children < 18)] > 0)
    assert not np.any(pop.wage_children[pop.children < 15] > 0)


def test_the_three_paths_change_the_number_of_people_in_work(run):
    jobs = {}
    for path in ("low", "central", "high", None):
        p = replace(run[1][2045])
        set_work(p, wage_bill_eur=None, mean_wage_eur=40_000.0, path=path)
        jobs[path] = jobs_at_a_date(p) / 1e6
    assert jobs["low"] < jobs[None] < jobs["central"] < jobs["high"]
    # Three points of unemployment more, two fewer, for about 32 million people in the labour force
    assert jobs["central"] - jobs["low"] == pytest.approx(0.95, abs=0.35)
    assert jobs["high"] - jobs["central"] == pytest.approx(0.63, abs=0.25)


def test_the_path_chosen_reaches_the_simulation(run):
    """The rates of the base year would give the same jobs whatever the setting."""
    start = run[1][2045]
    low, high = (
        simulate(start, 2046, DynamicsSettings(work=path))[0][-1]["en_emploi_a_une_date"]
        for path in ("low", "high")
    )
    assert high - low > 0.8e6


def test_unemployment_follows_the_accounts_then_the_cor():
    assert [work_path.unemployment(y) for y in (2025, 2027, 2029, 2040, 2056)] == [
        *(7.7, 8.4, 8.0, 7.0, 7.0)
    ]
    assert work_path.unemployment(2056, "low") == 10.0
    assert work_path.unemployment(2056, "high") == 5.0


def test_people_of_65_to_69_work_as_often_as_insee_says(pop):
    """10.8 % in 2025, all people of the age, retired or not. It was 15 % here."""
    at_work = people = 0.0
    for s in "ab":
        m = (getattr(pop, f"age_{s}") >= 65) & (getattr(pop, f"age_{s}") < 70)
        people += pop.weight[m].sum()
        at_work += np.sum(pop.weight[m] * getattr(pop, f"months_{s}")[m] / 12.0)
    assert at_work / people == pytest.approx(0.108, abs=0.035)  # 0.08 to 0.13 from draw to draw


# --- savings ---------------------------------------------------------------------------------------


def test_income_from_wealth_is_a_rule_that_gives_back_the_base_year(pop):
    again = replace(pop)
    base = Anchors.of(pop)
    base.returns.apply(again, 1.0, base.capital, base.rents)
    assert np.allclose(again.capital_income, pop.capital_income, rtol=1e-4, atol=5.0)
    # Someone who becomes rich receives income from it, someone who no longer is does not
    poor = np.argmin(np.where(pop.owner, np.inf, pop.wealth))
    again.wealth[poor] = 2e7
    base.returns.apply(again, 1.0, base.capital, base.rents)
    assert pop.capital_income[poor] == 0.0 and again.capital_income[poor] > 50_000.0


def test_estates_reach_their_heirs_whole(pop):
    """Nothing is lost, nobody is lost, and a large estate goes to a few people."""
    # Nobody starts close to 25 million: a small inheritance would take them over it
    pop = replace(pop, wealth=np.minimum(pop.wealth, 20e6))
    weight, amount = np.array([300_000.0, 20.0]), np.array([100_000.0, 50e6])
    after = savings.receive(replace(pop), weight, amount, savings.HEIRS, np.random.default_rng(0))
    assert after.weight.sum() == pytest.approx(pop.weight.sum())
    received = after.total(after.wealth) - pop.total(pop.wealth)
    assert received == pytest.approx(np.sum(weight * amount), rel=1e-6)
    before = pop.weight[pop.wealth >= 25e6].sum()
    assert after.weight[after.wealth >= 25e6].sum() - before == pytest.approx(40.0, rel=0.1)
    heirs = (after.wealth >= 25e6) & (after.weight < 40.0)
    assert 45.0 < np.average(after.age_a[heirs], weights=after.weight[heirs]) < 65.0


def test_wealth_follows_generations_as_in_insee_surveys(pop, run):
    """1998-2021: those in their thirties gain on the others, those over 50 lose ground slowly."""
    growth = savings.cohort_growth(pop, run[1][LATER])
    # Six draws: the first figure (the under 35) moves by 0.007 from one to the next, the others by 0.003.
    # The draw of this test is not the same on every machine
    gap = np.abs(growth - savings.COHORT_GROWTH)
    assert gap[0] < 0.03 and gap[1:].max() < 0.02, gap


def test_capital_income_does_not_grow_old_with_the_rich_of_2026(pop, run):
    def share(p):
        old = p.age_a >= 65
        income = p.weight * (p.capital_income + p.rents)
        return income[old].sum() / income.sum(), p.weight[old].sum() / p.weight.sum()

    (now, _), (then, _) = share(pop), share(run[1][2045])
    # About 32 % in 2026; it reached 77 % in 2045 while their share of households went from 31 to 38 %
    assert now == pytest.approx(0.32, abs=0.05)
    assert then < 0.62


# --- homes, income from capital and work after 60, kept as in the first year -------------------------


def test_owners_missing_at_an_age_buy_and_nobody_sells(pop):
    base = Anchors.of(pop)
    young = (pop.age_a >= 25) & (pop.age_a < 35)
    later = replace(pop, owner=pop.owner & ~young)
    buys = base.owners.buyers(later, np.random.default_rng(0))
    assert not (buys & later.owner).any()
    w = pop.weight[young]
    assert np.average(buys[young], weights=w) == pytest.approx(
        np.average(pop.owner[young], weights=w),
        abs=0.05,  # 0.317 for 0.342 over four draws
    )
    # Nobody missing: hardly anyone buys
    again = base.owners.buyers(pop, np.random.default_rng(0))
    assert pop.total(again * 1.0) / pop.weight.sum() < 0.02


def test_social_housing_keeps_its_share_and_its_poorer_tenants(pop, run):
    def look(p):
        social = p.social_tenant.astype(bool)
        assert not np.any(social & p.owner.astype(bool))
        income, w = p.income / p.uc, p.weight
        order = np.argsort(income)
        median = income[order][np.searchsorted(np.cumsum(w[order]), 0.5 * w.sum())]
        poor = income < median
        return w[social].sum() / w.sum(), w[social & poor].sum() / w[social].sum()

    (now, poor_now), (later, poor_later) = look(pop), look(run[1][2045])
    assert later == pytest.approx(now, abs=0.02)  # it fell from 17 to 9 % by 2045
    assert poor_later > poor_now - 0.12


def test_owners_do_not_jump_at_65(pop):
    def share(low: int) -> float:
        m = (pop.age_a >= low) & (pop.age_a < low + 5)
        return float(np.average(pop.owner[m], weights=pop.weight[m]))

    assert abs(share(65) - share(60)) < 0.12  # 0.24 when the sixties were one group


def test_top_keeps_its_share_of_capital_income_when_fortunes_move(pop):
    base, later = Anchors.of(pop), replace(pop)
    rng = np.random.default_rng(0)
    later.wealth = pop.wealth * np.exp(rng.normal(0.0, 0.6, pop.n))
    base.returns.apply(later, 1.0, base.capital, base.rents)
    now = savings._top_share(later, later.capital_income)
    assert now == pytest.approx(base.returns.top_share, abs=0.03)
    assert later.total(later.capital_income) == pytest.approx(base.capital)


def test_those_who_wait_longer_for_a_pension_work_less(pop):
    base = Anchors.of(pop)
    same = dynamics._work_from_60(pop, base)
    assert same[0].tolist() == pytest.approx([0.77, 0.045])
    fewer_before = replace(base, not_retired=base.not_retired / 2.0)
    more_wait = dynamics._work_from_60(pop, fewer_before)
    assert more_wait[0, 0] == pytest.approx((0.77 + 0.66) / 2.0)
    assert more_wait[0, 1] > same[0, 1]
