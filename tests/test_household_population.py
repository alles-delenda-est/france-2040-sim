"""Household population by income group, and its life through time."""

from __future__ import annotations

import gzip
from dataclasses import replace
from itertools import pairwise

import numpy as np
import pytest

from france_2040.parameters import GROSS_PER_DECLARED_WAGE
from france_2040.population import (
    DEFAULT_STRATA,
    IncomeStratum,
    build_population,
    restratify,
    simulate,
    strata_report,
)
from france_2040.population import households as H
from france_2040.population import tables as T
from france_2040.population.dynamics import (
    _happens,
    _pair,
    _who_dies,
    death_rates,
)
from france_2040.population.export import columns, write
from france_2040.population.households import _fixed_draw, living_standard_rank, wage_shape


@pytest.fixture(scope="module")
def pop():
    return build_population()


@pytest.fixture(scope="module")
def run(pop):
    return simulate(pop, 2046, keep_years=(2035, 2045, 2046))


def test_each_income_group_has_its_records(pop):
    report = strata_report(pop.income, pop.weight)
    households = T.households_2026()["all"].sum()
    # A record on the edge between two groups may count in either
    for r, group in zip(report, DEFAULT_STRATA):
        assert abs(r["fiches"] - group.n_records) <= 5
    for r, s in zip(report, DEFAULT_STRATA):
        assert r["menages"] == pytest.approx((s.p_hi - s.p_lo) * households, rel=0.002)
        assert r["fiches_efficaces"] == pytest.approx(s.n_records, rel=0.12)


def test_families_match_insee(pop):
    """2023 census rates applied to the 2026 population."""
    goal = T.households_2026()
    w = pop.weight
    couple, kids = pop.has_partner & ~pop.unrelated, pop.n_children > 0
    alone = ~pop.has_partner & ~kids
    for mask, name in (
        (alone & pop.woman_a, "woman_alone"),
        (alone & ~pop.woman_a, "man_alone"),
        (couple, "couple"),
    ):
        assert w[mask].sum() == pytest.approx(goal[name].sum(), rel=0.03), name
        old = mask & (pop.age_a >= 80)
        assert w[old].sum() == pytest.approx(goal[name][-1], rel=0.20), name
    ages, _, wp = pop.ages_and_weights()
    assert ages.max() > 90  # the older panel stops at 82
    # About 4 % of people live elsewhere: care homes, student residences, with relatives
    assert wp.sum() / T.insee_population(2026).sum() == pytest.approx(0.955, abs=0.015)
    children = T.children_at_home_2026()
    under_18 = np.sum((pop.children >= 0) & (pop.children < 18), axis=1)
    assert np.sum(w * under_18) == pytest.approx(children[:3].sum(), rel=0.02)


def test_top_incomes_match_facts_not_used_to_build_them(pop):
    """Insee, 0.1 % highest-income tax units in 2022: 82.3 % couples, mean age 55.5, mean income
    2.2 times the entry threshold."""
    top = np.isin(np.arange(pop.n), np.argsort(pop.income)[-1500:])
    w = pop.weight[top]
    assert np.sum(w * pop.has_partner[top]) / w.sum() == pytest.approx(0.823, abs=0.05)
    assert np.sum(w * pop.age_a[top]) / w.sum() == pytest.approx(55.5, abs=3.0)
    mean = np.sum(w * pop.income[top]) / w.sum()
    assert mean / pop.income[top].min() == pytest.approx(2.2, abs=0.45)


# DGFiP, IRCOM, 2024 income, national table: tax units and their reference income (M€) above
# 100,000, 50,000 and 30,000 €, and totals.
IRCOM_2024 = ((1_414_342, 294_159), (6_900_695, 660_774), (15_444_597, 989_800))
IRCOM_2024_TOTAL = (41_635_259, 1_375_059)


def test_concentration_of_income_matches_tax_data_not_used_to_build_it(pop):
    """Tax units ranked by reference income: share of all income above three published brackets."""
    split = (pop.unmarried.astype(bool) | pop.unrelated.astype(bool)) & pop.has_partner
    both = np.where(split, 0.5, 1.0) * (pop.capital_income + pop.rents)

    def taxed(s):
        jobs = getattr(pop, f"wage_{s}") / GROSS_PER_DECLARED_WAGE
        return 0.9 * (jobs + getattr(pop, f"pension_{s}") + getattr(pop, f"jobless_{s}"))

    grown_up = pop.children >= 18
    income = np.concatenate(
        [
            (taxed("a") + taxed("b") + both)[~split],
            (taxed("a") + both)[split],
            (taxed("b") + both)[split],
            0.9 * pop.wage_children[grown_up] / GROSS_PER_DECLARED_WAGE,
        ]
    )
    w = pop.weight
    children = np.repeat(w[:, None], pop.children.shape[1], axis=1)[grown_up]
    w = np.concatenate([w[~split], w[split], w[split], children])
    order = np.argsort(-income)
    units = np.cumsum(w[order]) / w.sum()
    received = np.cumsum((w * income)[order]) / np.sum(w * income)
    for n, amount in IRCOM_2024:
        got = np.interp(n / IRCOM_2024_TOTAL[0], units, received)
        assert got == pytest.approx(amount / IRCOM_2024_TOTAL[1], abs=0.025)


@pytest.mark.xfail(
    reason="0.59 M€ since property left the hands of the highest incomes (27 December 2026): open"
)
def test_earnings_of_the_top_0_1_percent_match_tax_data(pop):
    """Ranked by reference income, the top 0.1 % of households earn less than the top 0.1 % of
    earners. Tax data for 2024: 0.47 M€ declared (IRCOM's wages, plus self-employment income in the
    proportion of DGFiP Analyses 8)."""
    capital = pop.capital_income + pop.rents
    jobs = pop.wage_a + pop.wage_b + pop.wage_children.sum(axis=1)
    benefits = pop.pension_a + pop.pension_b + pop.jobless_a + pop.jobless_b
    top = np.argsort(-(0.9 * (jobs / GROSS_PER_DECLARED_WAGE + benefits) + capital))
    top = top[np.cumsum(pop.weight[top]) <= 0.001 * pop.weight.sum()]
    mean = np.average(jobs[top], weights=pop.weight[top]) / GROSS_PER_DECLARED_WAGE
    assert mean == pytest.approx(470_000, rel=0.15)


def test_wage_curve_gives_insee_top_shares():
    p = (np.arange(2_000_000) + 0.5) / 2_000_000
    w = wage_shape(p)
    assert w.mean() == pytest.approx(1.0, rel=0.005)
    assert w[p > 0.99].sum() / w.sum() == pytest.approx(T.WAGE_SHARE_TOP_1, rel=0.01)
    assert w[p > 0.999].sum() / w.sum() == pytest.approx(T.WAGE_SHARE_TOP_0_1, rel=0.02)
    assert np.all(np.diff(w) >= 0.0)
    median = np.interp(0.5, p, w)
    assert np.interp(0.9, p, w) / median == pytest.approx(T.WAGE_D9_TO_MEDIAN, rel=0.01)
    assert median / np.interp(0.1, p, w) == pytest.approx(T.WAGE_MEDIAN_TO_D1, rel=0.01)


def test_unemployment_benefit_reaches_as_many_people_as_unedic_counts(pop):
    """Unédic: 2.6 million people at any time, half of whom also have some work in the month. Months here are
    either worked or not, so the number must lie between the two."""
    w = pop.weight
    sides = ((pop.jobless_a, pop.months_a), (pop.jobless_b, pop.months_b))
    paid = [np.sum(w * (x > 0)) for x, _ in sides]
    at_a_time = sum(np.sum(w * (x > 0) * (1.0 - m / 12.0)) for x, m in sides)
    assert 1.6e6 < at_a_time < 2.3e6  # 1.9 over two draws
    assert 3.6e6 < sum(paid) < 4.8e6  # over the year
    money = sum(np.sum(w * x) for x, _ in sides)
    assert 1_300 < money / (12.0 * at_a_time) < 1_900  # gross euros a month; 2,000 before
    # Those out of work all year are a small minority of them: most have used up their rights
    idle = np.sum(w * ((pop.jobless_a > 0) & (pop.wage_a == 0)))
    idle += np.sum(w * ((pop.jobless_b > 0) & (pop.wage_b == 0)))
    assert 0.03 < idle / sum(paid) < 0.15


def test_decisions_do_not_share_a_draw(pop):
    one, two = (_fixed_draw(pop, "a", k) for k in (1, 2))
    for u in (one, two):
        assert np.histogram(u, 10, (0, 1))[0] / pop.n == pytest.approx(0.1, abs=0.015)
    assert abs(np.corrcoef(one, two)[0, 1]) < 0.03
    # Among those out of work all year, the share paid is the one asked for
    assert np.mean(two[one < 0.4] < 0.35) == pytest.approx(0.35, abs=0.03)


def test_employment_at_a_date_and_over_the_year(pop):
    """At any date, Insee's employment rates; over the year, as many workers as on tax returns."""
    w = np.tile(pop.weight, 2)
    age, woman = (
        np.concatenate([getattr(pop, f"{k}_{s}") for s in "ab"]) for k in ("age", "woman")
    )
    share = np.concatenate([pop.months_a, pop.months_b]) / 12.0  # of the year at work
    wage = np.concatenate([pop.wage_a, pop.wage_b])
    assert np.array_equal(share > 0, wage > 0) and share.max() == 1.0

    def at_work(m):
        return np.sum(w[m] * share[m]) / np.sum(w[m])

    for low, high, insee in ((25, 50, 0.828), (50, 55, 0.835), (55, 60, 0.790)):
        # A five-year group is known to about 0.013 in one draw
        assert at_work((age >= low) & (age < high)) == pytest.approx(insee, abs=0.035)
    prime = (age >= 25) & (age < 50)
    # Four draws give 0.838 to 0.858, 0.844 on average (0.853 before the small pensions of 1 January 2027)
    assert at_work(prime & (woman == 0)) == pytest.approx(0.862, abs=0.03)
    # Six draws give 0.784 to 0.809, 0.795 on average; this one is higher
    assert at_work(prime & (woman == 1)) == pytest.approx(0.795, abs=0.03)
    children = np.sum(pop.weight[:, None] * (pop.wage_children > 0))
    assert np.sum(w * (wage > 0)) + children == pytest.approx(32e6, rel=0.04)
    # About one person in ten aged 25-59 does not work at all in the year
    idle = (age >= 25) & (age < 60)
    assert 0.09 < np.sum(w[idle & (wage == 0)]) / np.sum(w[idle]) < 0.15


def test_single_mothers_work_less_often(pop):
    alone = ~pop.has_partner & (pop.age_a >= 25) & (pop.age_a < 50) & pop.woman_a.astype(bool)
    child = pop.children >= 0
    small = np.any(child & (pop.children < 6), axis=1)

    def at_work(m):
        return np.sum(pop.weight[m] * (pop.wage_a[m] > 0)) / np.sum(pop.weight[m])

    # 21 points at a given date (Insee, 2024); less over a whole year
    assert at_work(alone & ~child.any(axis=1)) - at_work(alone & small) > 0.10


def _own_pensions(pop) -> dict[bool, tuple[np.ndarray, ...]]:
    """For men then women: own pension a month in euros of 2020, weight, married now, alone and not widowed."""
    survivor = np.where(pop.widowed, H.SURVIVOR_PENSION_EUR[pop.woman_a.astype(int)], 0.0)
    unit = 12.0 * H.PENSION_RISES_SINCE_2020
    pay = np.concatenate([pop.pension_a - survivor, pop.pension_b]) / unit
    woman = np.concatenate([pop.woman_a, pop.woman_b]).astype(bool)
    there = np.concatenate([pop.retired_a, pop.retired_b & pop.has_partner]).astype(bool)
    partner = np.tile(pop.has_partner, 2)
    alone = ~partner & ~np.tile(pop.widowed, 2)
    w = np.tile(pop.weight, 2)
    return {
        sex: tuple(x[there & (woman == sex)] for x in (pay, w, partner, alone))
        for sex in (False, True)
    }


def test_pension_curve_gives_drees_figures_it_was_not_set_on():
    """Set on three shares by sex. DREES, end of 2020, people living in France: mean 1,532 euros, women 40 % below
    men, 3.3 % of men over 4,500, 1 % of all over 5,150."""
    z = H._norm_ppf((np.arange(50_000) + 0.5) / 50_000)
    men, women = (
        1_000.0 * np.exp(np.where(z < at, low, high) * (z - at))
        for at, low, high, _ in (H._pension_curve(False), H._pension_curve(True))
    )
    assert 0.53 * women.mean() + 0.47 * men.mean() == pytest.approx(1_532.0, rel=0.02)
    assert women.mean() / men.mean() == pytest.approx(0.60, abs=0.02)
    assert np.mean(men > 4_500.0) == pytest.approx(0.033, abs=0.003)
    over = 0.53 * np.mean(women > 5_150.0) + 0.47 * np.mean(men > 5_150.0)
    assert over == pytest.approx(0.01, abs=0.002)


def test_small_pensions_in_the_population(pop):
    """Share under 500 and 1,000 euros of 2020, raised by the legal rises since. Fewer than DREES counts (21 and
    49 % of women, 4 and 15 % of men), because the national total of pensions gives a higher mean. Then the means
    of people alone and never widowed against those with a partner (IPP: 0.76 for men, 1.17 for women)."""
    here = {False: (0.035, 0.13, 0.19), True: (0.17, 0.42, 0.05)}
    for sex, (pay, w, partner, alone) in _own_pensions(pop).items():
        under_500, under_1000, over_3000 = here[sex]
        assert np.average(pay < 500.0, weights=w) == pytest.approx(under_500, abs=0.02)
        assert np.average(pay < 1_000.0, weights=w) == pytest.approx(under_1000, abs=0.03)
        assert np.average(pay > 3_000.0, weights=w) == pytest.approx(over_3000, abs=0.02)
        ratio = np.average(pay[alone], weights=w[alone]) / np.average(
            pay[partner], weights=w[partner]
        )
        assert ratio == pytest.approx(1.17 if sex else 0.76, abs=0.07)


def test_small_pensions_go_with_large_ones_in_couples(pop):
    """COR, October 2026, pensions of 2024: 26.3 % of people in a couple under 922 euros have a partner over 3,293;
    23.6 % of those over 3,293 have one under 922. Before, 8 and 9 % here."""
    both = pop.has_partner & pop.retired_a & pop.retired_b & (pop.woman_a != pop.woman_b)
    a, b, w = (x[both] for x in (pop.pension_a, pop.pension_b, pop.weight))
    own, other, w = np.concatenate([a, b]), np.concatenate([b, a]), np.tile(w, 2)
    low, high = (12.0 * 1.022 * 1.009 * x for x in (922.0, 3_293.0))
    with_rich = np.average(other[own < low] > high, weights=w[own < low])
    with_poor = np.average(other[own > high] < low, weights=w[own > high])
    assert 0.13 < with_rich < 0.27 and 0.20 < with_poor < 0.33


def test_pensions_add_up_to_what_these_households_receive(pop):
    w = pop.weight
    assert np.sum(w * (pop.retired_a * 1.0 + pop.retired_b)) == pytest.approx(
        T.PENSIONERS_DESCRIBED, rel=0.03
    )
    assert np.sum(w * pop.widowed) == pytest.approx(T.SURVIVORS_DESCRIBED, rel=0.08)
    assert pop.total(pop.pension_a + pop.pension_b) == pytest.approx(
        T.PENSIONS_DESCRIBED_MD * 1e9, rel=0.03
    )


def test_exported_file_is_always_the_same(pop, tmp_path):
    again = columns(pop)
    assert all(np.array_equal(x, again[k]) for k, x in columns(pop).items())
    assert {"weight", "age_a", "wage_b", "child_age_5", "draw_ppa"} <= set(again)
    old_child = (again["child_age_1"] >= 64) & (again["child_wage_1"] == 0)
    assert old_child.any() and np.all(again["child_pension_1"][old_child] > 0)
    assert not np.any(again["child_pension_1"][~old_child])
    assert np.sum(again["weight"]) == pytest.approx(T.households_2026()["all"].sum(), rel=1e-6)
    path = tmp_path / "households.csv.gz"
    assert write(path) == pop.n
    twin = tmp_path / "again.csv.gz"
    write(twin)
    assert twin.read_bytes() == path.read_bytes()
    header, first, *_ = gzip.decompress(path.read_bytes()).decode("ascii").splitlines()
    assert header.split(",") == list(again)
    assert [float(x) for x in first.split(",")] == [float(x[0]) for x in again.values()]


def test_redrawing_keeps_group_sizes_and_totals_on_average():
    rng = np.random.default_rng(0)
    income = rng.lognormal(10.0, 1.0, 4_000)
    weight = rng.uniform(1.0, 200.0, 4_000)
    strata = (IncomeStratum("a", 0.0, 0.9, 500), IncomeStratum("b", 0.9, 1.0, 500))
    totals = []
    for _ in range(200):
        rows, w = restratify(income, weight, income, rng, strata, force=True)
        assert w.sum() == pytest.approx(weight.sum())
        assert rows.size == 1_000
        totals.append(np.sum(w * income[rows]))
    assert np.mean(totals) == pytest.approx(np.sum(weight * income), rel=0.002)


def test_strata_must_cover_everyone():
    with pytest.raises(ValueError, match="gap or overlap"):
        build_population(
            strata=(IncomeStratum("a", 0.0, 0.5, 100), IncomeStratum("b", 0.6, 1.0, 100))
        )


def test_couples_formed_have_one_weight_and_lose_nobody():
    men, women = np.array([5.0, 1.0, 4.0]), np.array([2.0, 7.0])
    im, iw, size = _pair(men, women)
    assert size.sum() == pytest.approx(9.0)
    assert np.all(np.bincount(im, size, 3) <= men + 1e-9)
    assert np.bincount(iw, size, 2) == pytest.approx(women)


def test_events_are_as_frequent_as_their_chance():
    rng = np.random.default_rng(0)
    p, w = np.full(1_000, 0.0371), np.ones(1_000)
    counts = [_happens(p, w, rng).sum() for _ in range(300)]
    assert min(counts) >= 37 and max(counts) <= 38
    assert np.mean(counts) == pytest.approx(37.1, abs=0.1)


def test_life_expectancy_is_insee_s():
    """Insee, projections 2026, central case: 89.5 years for women and 86.7 for men in 2070."""
    for women, goal in ((False, 86.7), (True, 89.5)):
        # Rates are by age reached in the year: the first covers half a year on average
        assert np.sum(np.cumprod(1.0 - death_rates(women, 2070))) == pytest.approx(goal, abs=0.1)


def test_the_poor_die_earlier_but_deaths_add_up(pop):
    pop = replace(pop, year=2027)  # deaths of 2026
    twentieth = living_standard_rank(pop) * 20.0
    man = ~pop.woman_a & (pop.age_a >= 60) & (pop.age_a < 80)
    expected = np.sum((pop.weight * death_rates(False, 2026)[pop.age_a])[man])
    rng = np.random.default_rng(0)
    dead = np.mean([_who_dies(pop, rng)[0] for _ in range(60)], axis=0)
    # Deaths in care homes are taken off, and reference persons are only part of the men of that age
    assert np.sum((pop.weight * dead)[man]) == pytest.approx(0.93 * expected, rel=0.12)

    def rate(mask):
        return np.sum((pop.weight * dead)[mask]) / np.sum(pop.weight[mask])

    assert rate(man & (twentieth < 5)) > 1.6 * rate(man & (twentieth >= 15))


def test_twenty_years_stay_consistent(pop, run):
    years, kept = run
    assert [r["annee"] for r in years] == list(range(2026, 2047))
    arrivals = sum(T.INSEE["net_migration"][1:])
    for before, after in pairwise(years):
        change = after["naissances"] - after["deces"] + arrivals - after["enfants_perdus"]
        change -= after["entrees_ehpa"]
        assert after["personnes"] - before["personnes"] == pytest.approx(change, abs=150_000)
    last = kept[2046]
    for f in ("weight", "wealth", "income", "wage_a", "pension_a"):
        x = getattr(last, f)
        assert np.all(np.isfinite(x)) and np.all(x >= 0.0), f
    for r, s in zip(strata_report(last.income, last.weight), DEFAULT_STRATA):
        assert r["fiches_efficaces"] >= 0.65 * s.n_records


def test_ageing_follows_insee_s_projection(run):
    for y in (2030, 2040, 2045):
        people = T.insee_population(y)
        got = next(r for r in run[0] if r["annee"] == y)
        # Residents of care homes are no longer in the households described
        away = got["residents_ehpa"]
        old = (people[65:].sum() - away) / (people.sum() - away)
        assert got["plus_65"] == pytest.approx(old, abs=0.010)
        # Too many by 0.007 in 2045 on average, a known fault (docs/BACKTEST.md); one draw adds up to 0.008
        assert got["moins_20"] == pytest.approx(people[:20].sum() / people.sum(), abs=0.018)


def test_no_bulge_in_the_age_pyramid(pop, run):
    """Children once piled up at age 0 in the base year, and the bulge grew old with them."""
    for p in (pop, run[1][2035], run[1][2045]):
        ages, _, w = p.ages_and_weights()
        got = np.bincount(np.minimum(ages // 5, 16), w, 17)
        want = np.add.reduceat(T.insee_population(p.year), np.arange(0, 85, 5))
        # About 4 % of people live outside the households described; care homes after 80
        # One run: each group is known to 3 or 4 points (standard deviation over six runs)
        assert np.all(np.abs(got / want - 0.96)[:16] < 0.17), p.year
    births = np.array([r["naissances"] for r in run[0][1:]])
    assert births.std() / births.mean() < 0.06


def test_insee_file_is_complete():
    assert len(T.INSEE["sources"]) == 9
    assert all(len(s["sha256"]) == 64 for s in T.INSEE["sources"])
    assert T.insee_population(2026).sum() == pytest.approx(69_081_996, abs=100)
    assert sum(T.INSEE["net_migration"]) == pytest.approx(150_000, abs=50)


def test_same_seed_same_result(pop, run):
    again, _ = simulate(pop, 2030)
    assert again == run[0][:5]


@pytest.mark.parametrize("money", ["wage_a", "pension_a", "wealth"])
def test_simulation_leaves_the_starting_population_unchanged(pop, money):
    before = getattr(pop, money).copy()
    simulate(pop, 2028)
    assert np.array_equal(before, getattr(pop, money))


def test_law_of_policyengine_fr_on_this_population(pop):
    pytest.importorskip("policyengine_fr")
    from france_2040.population.policyengine_link import on_policyengine_fr

    model = on_policyengine_fr(pop)
    run = model.evaluate()
    # Official 2025 total that was not used to set the population
    assert run.aggregates_meur["csg_activite_meur"] == pytest.approx(110_700.0, rel=0.03)
    got = model.insee_measures(run)
    assert got["d9_d1_ratio"] == pytest.approx(3.48, abs=0.2)  # Insee 2024
    assert got["gini"] == pytest.approx(0.302, abs=0.01)  # Insee 2024
    assert got["poverty_rate_60pct"] == pytest.approx(0.154, abs=0.02)  # Insee 2024
    # Housing benefit, set nowhere: 16.4 billion paid in 2025. It was 19.6 with too many poor
    # tenants, and is 14.8 since the weights no longer add poor people alone (policyengine-fr, §4.24)
    assert run.aggregates_meur["apl_meur"] == pytest.approx(16_400.0, rel=0.12)
    # More people without any income must not break the law's formulas
    out_of_work = np.arange(pop.n) % 20 == 0
    poor = replace(
        pop,
        wage_a=np.where(out_of_work, 0.0, pop.wage_a),
        wage_b=np.where(out_of_work, 0.0, pop.wage_b),
    )
    worse = on_policyengine_fr(poor)
    result = worse.evaluate()
    assert np.all(np.isfinite(result.household_arrays["revenu_disponible"]))
    # The law must read this population, not the file policyengine-fr keeps (it did until 29 December)
    # 10 % more, 13 % without the 2.2 billion paid to people outside these homes
    assert result.aggregates_meur["rsa_meur"] > 1.07 * run.aggregates_meur["rsa_meur"]


def test_lone_parents_by_their_own_age(pop):
    """Insee's table of households gives a home the age of the working child who lives with a retired parent:
    167,000 lone parents of 65 and over. By their own age (table of people) they are 473,000 in 2023."""
    lone = ~pop.has_partner & (pop.n_children > 0)
    old = pop.total((lone & (pop.age_a >= 65)).astype(float))
    assert 430_000 < old < 540_000
    mothers = pop.total((lone & pop.woman_a.astype(bool)).astype(float))
    assert mothers / pop.total(lone.astype(float)) == pytest.approx(0.804, abs=0.02)


def test_children_were_born_at_the_ages_insee_counts(pop):
    """Mean age of mothers at birth, in completed years: 29.6 in 2010, 30.8 in 2023. Until 31 December 2026, teenagers had
    mothers 33 years older than them, and one in six had a mother more than 40 years older."""
    mother = np.where(
        pop.woman_a, pop.age_a, np.where(pop.has_partner & pop.woman_b, pop.age_b, -99)
    )
    gap = mother[:, None] - pop.children
    w = np.broadcast_to(pop.weight[:, None], gap.shape)
    for lo, hi in ((0, 10), (10, 18)):
        m = (pop.children >= lo) & (pop.children < hi) & (mother > 0)[:, None]
        assert np.average(gap[m], weights=w[m]) == pytest.approx(30.0, abs=0.8)
        assert np.average(gap[m] > 40, weights=w[m]) < 0.06
        assert np.average(gap[m] < 16, weights=w[m]) < 0.01


def test_births_file_covers_every_year():
    births = T.INSEE["births_by_mother_age_15_49"]
    assert list(births) == [str(y) for y in range(1975, 2025)]
    assert sum(births["2010"]) == pytest.approx(832_800, rel=0.001)
    assert np.array_equal(
        T.births_by_mother_age(np.array([1960])), T.births_by_mother_age(np.array([1975]))
    )


def test_census_files_count_big_cities_once():
    """The files by town list Paris, Lyon and Marseille twice. Lone parents and people alone of 2015, as on
    Insee's summary table (3565598)."""
    place = T.INSEE["people_2015_by_place"]
    assert sum(place["single_parent"]) == pytest.approx(2_830_900, rel=1e-3)
    assert sum(place["alone"]) == pytest.approx(10_246_180, rel=1e-3)
    for name, cells in place.items():
        by_sex = [T.INSEE[f"{s}_2015_by_place"][name] for s in ("women", "men")]
        assert np.sum(by_sex, axis=0) == pytest.approx(np.array(cells), abs=2), name


def test_drawn_ages_follow_births_before_any_weight():
    """The draw itself, without the weights that would hide a fault in it."""
    from france_2040.population.households import _children_ages

    rng = np.random.default_rng(2)
    mother = rng.integers(25, 60, 40_000)
    children = _children_ages(mother, np.full(mother.size, 1), rng)[:, 0]
    gap = mother - children
    assert gap.min() >= 15 and children.min() >= 0
    young = children < 18
    assert (
        np.mean(gap[young] > 40) < 0.12
    )  # women of every age in equal numbers: more late births than in life
    # Women of 45 have teenagers, not babies
    at_45 = children[mother == 45]
    assert 12 < np.median(at_45) < 19 and np.mean(at_45 < 5) < 0.06
    several = _children_ages(mother, np.full(mother.size, 3), rng)
    assert np.all((several[:, 0] >= several[:, 1]) & (several[:, 1] >= several[:, 2]))


def test_pay_by_age_and_part_of_the_year(pop):
    """Mean yearly pay by age (Insee, 2023); who works part of the year and how low they are paid (Insee-Dares, 2024)."""
    kids = pop.wage_children > 0
    kid_weight = np.broadcast_to(pop.weight[:, None], kids.shape)[kids]
    pay = np.concatenate([pop.wage_a, pop.wage_b, pop.wage_children[kids]])
    age = np.concatenate([pop.age_a, pop.age_b, pop.children[kids]])
    w = np.concatenate([pop.weight, pop.weight, kid_weight])
    pay, age, w = pay[pay > 0], age[pay > 0], w[pay > 0]
    group = np.searchsorted(T.PAY_FROM_AGE, age, side="right") - 1
    mean = [np.average(pay[group == g], weights=w[group == g]) for g in range(5)]
    assert np.array(mean) / np.average(pay, weights=w) == pytest.approx(T.PAY_BY_AGE, abs=0.08)

    # From 24 to 62, private employees alone: 71 % work all year, and 9 % of these are in the lowest fifth
    months = np.concatenate([pop.months_a, pop.months_b])
    pay, age = np.concatenate([pop.wage_a, pop.wage_b]), np.concatenate([pop.age_a, pop.age_b])
    m = (pay > 0) & (age >= 24) & (age <= 62)
    months, pay, w = months[m], pay[m], np.tile(pop.weight, 2)[m]
    order = np.argsort(pay)
    low = np.empty(pay.size, dtype=bool)
    low[order] = np.cumsum(w[order]) / w.sum() <= 0.2
    assert 0.71 < np.average(months == 12, weights=w) < 0.84
    share = [
        np.average(low[k], weights=w[k])
        for k in (months < 5, (months >= 5) & (months < 9), (months >= 9) & (months < 12))
    ]
    assert share == pytest.approx([0.75, 0.66, 0.22], abs=0.15)
