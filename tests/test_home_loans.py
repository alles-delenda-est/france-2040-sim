"""Home loans: who repays, how much, and what cheaper homes change (docs/HOME_LOANS.md)."""

from __future__ import annotations

import numpy as np
import pytest

from france_2040.dynamic import home_prices as P
from france_2040.population import build_population, simulate
from france_2040.population import loans as K
from france_2040.population.households import NONE
from france_2040.simulator import SimulationRequest


@pytest.fixture(scope="module")
def years():
    start = build_population(n_candidates=2_000_000, n_common=150_000)
    return simulate(start, 2050, seed=1, keep_years=range(2026, 2051))[1]


def _still_repaying(p):
    group = np.searchsorted(K.AGES, p.age_a, side="right")
    owner = p.owner.astype(bool)
    return [
        np.average((p.repayment > 0)[owner & (group == g)], weights=p.weight[owner & (group == g)])
        for g in range(4)
    ]


def test_who_repays_today_and_later(years):
    assert _still_repaying(years[2026]) == pytest.approx(K.STILL_REPAYING, abs=0.02)
    # Not set in later years: buyers are few in some age groups, and nobody borrows twice
    for year in (2035, 2050):
        assert _still_repaying(years[year]) == pytest.approx(K.STILL_REPAYING, abs=0.13), year
    # Insee: 20 % of households at the start of 2024
    for p in years.values():
        assert 0.19 < p.total(p.repayment > 0) / p.weight.sum() < 0.24


def test_loans_belong_to_owners_and_end(years):
    for y, p in years.items():
        repays = p.repayment > 0
        assert np.all(p.owner[repays])
        assert np.all((p.loan_until[repays] >= y) & (p.bought[repays] <= y))
        assert np.all(p.bought[~repays] == NONE) and np.all(p.loan_until[~repays] == NONE)
        assert y == 2026 or np.all(p.age_a[repays & (p.bought == y)] < K.LAST_AGE)


def test_payments_against_income(years):
    p = years[2026]
    repays = p.repayment > 0
    assert p.total(p.repayment) / p.total(p.income * repays) == pytest.approx(0.176, abs=1e-6)

    def share(q, who):
        return q.total(q.repayment * who) / q.total(q.income * who)

    # Not set: recent buyers pay a larger share, 24.8 % of income after tax in 2013 (Insee)
    recent = repays & (p.bought > 2022)
    assert 0.19 < share(p, recent) < 0.25
    poorer = repays & (p.income < np.median(p.income[repays]))
    assert share(p, poorer) > share(p, repays)
    # The burden stays about the same over time
    for q in years.values():
        assert share(q, q.repayment > 0) == pytest.approx(0.176, abs=0.02)


def test_nothing_else_depends_on_loans(monkeypatch):
    size = {"n_candidates": 400_000, "n_common": 40_000}

    def run():
        return simulate(build_population(**size), 2032, seed=1, keep_years=(2032,))[1][2032]

    before = run()
    monkeypatch.setattr(K, "STILL_REPAYING", (0.5, 0.5, 0.5, 0.5))
    monkeypatch.setattr(K, "YEARS", (5, 9))
    after = run()
    assert not np.array_equal(before.repayment, after.repayment)
    for name in ("weight", "wealth", "owner", "wage_a", "children"):
        np.testing.assert_array_equal(getattr(before, name), getattr(after, name))


@pytest.fixture(scope="module")
def building():
    pytest.importorskip("policyengine_fr.population")
    from france_2040.dynamic.law import build_years
    from france_2040.dynamic.link import Households, solve

    households = Households(build_years((2026, 2040)))
    return solve(SimulationRequest({"logement_offre_plu": 1.0}, {}, ai_enabled=False), households)


def test_payments_in_the_law_s_units(building):
    y = building.effects[2026].year
    income = y.base.income + y.base.property_taxes
    repays = y.repayment > 0
    assert np.sum((y.weights * y.repayment)[repays]) / np.sum(
        (y.weights * income)[repays]
    ) == pytest.approx(K.SHARE_OF_INCOME)
    assert not y.repayment[~y.law.pop.is_owner].any()
    # Nobody pays both a rent and a loan
    assert not np.any(repays & (y.rent > 0))


def test_cheaper_homes_help_only_those_who_buy_later(building):
    e = building.effects[2040]
    y, people = e.year, e.year.people
    paid, now = y.repayment[: people.n], e.repayment[: people.n]
    repays = paid > 0
    # Homes finished from 2029 on lower prices
    earlier = repays & (people.bought < 2029)
    np.testing.assert_array_equal(now[earlier], paid[earlier])
    last = repays & (people.bought == 2040)
    fall = P.building_change(1.0, 2040, "central", False)
    assert now[last] / paid[last] == pytest.approx(1.0 + fall / K.BORROWED_PART)
    from france_2040.dynamic.results import after_rent

    after = after_rent(e, building.mixed[2040])
    assert after["saved_by_buyers_md"] > 0.0
    assert after["home_price_change_pct"] == pytest.approx(100 * fall, abs=0.05)
    assert after["property_value_change_md"] < 0


def test_a_land_tax_lowers_prices():
    # Nothing changes without a tax, and a home that pays less is worth more
    assert P.land_tax_change(0.0, 0.0) == 0.0
    assert P.land_tax_change(-0.001, 0.0) > 0.0
    # 0.1 % of the value a year for ever, discounted at 3.5 %, of which 80 % shows in the price
    assert P.land_tax_change(0.001, 0.0) == pytest.approx(-0.8 * 0.001 / 0.035)
    # A tax on land alone moves the price by the part of land in it
    extra = P.land_tax_change(0.0, 26.6)
    assert -0.08 < extra < -0.05
    assert P.land_tax_change(0.0, 50.0) < extra


def test_the_land_tax_of_the_full_package_reaches_later_buyers():
    pytest.importorskip("policyengine_fr.population")
    from france_2040.dynamic.law import build_years
    from france_2040.dynamic.link import Households, solve
    from france_2040.dynamic.results import after_rent
    from france_2040.presets import PRESETS

    package = next(p for p in PRESETS if p.id == "paquet_complet_2040")
    households = Households(build_years((2026, 2040)))
    r = solve(SimulationRequest(package.levers, package.financement, ai_enabled=False), households)
    swap = households.land_tax_swap(package.levers["lvt_scenario"])
    assert 0.0005 < swap < 0.002  # S3 with the wealth tax: homes pay a little more than today
    e, m = r.effects[2040], r.mixed[2040]
    land = P.land_tax_change(swap, r.scenario.financing["lvt_incremental"])
    homes = P.building_change(package.levers["logement_offre_plu"], 2040, "central", False)
    assert e.land_tax_in_prices == land < 0.0
    assert e.home_price_change == pytest.approx((1 + land) * (1 + homes) - 1)
    people = e.year.people
    paid, now = e.year.repayment[: people.n], e.repayment[: people.n]
    before = (paid > 0) & (people.bought < 2027)
    np.testing.assert_array_equal(now[before], paid[before])
    assert np.all(
        now[(paid > 0) & (people.bought >= 2027)] < paid[(paid > 0) & (people.bought >= 2027)]
    )
    # Nothing in the first year
    assert r.effects[2026].home_price_change == r.effects[2026].land_tax_in_prices == 0.0

    # Option: loans follow the rate of the State. It rises without reform, hardly with this package
    without, with_package = r.loan_rates
    assert without[2026] == with_package[2026] == 1.0
    assert 1.05 < without[2040] < 1.3 and with_package[2040] < without[2040]
    usual, follow = after_rent(e, m), after_rent(e, m, r.loan_rates)
    assert follow["saved_by_buyers_md"] > usual["saved_by_buyers_md"]
    assert follow["median_buyers_ref"] < usual["median_buyers_ref"]
    assert follow["median_tenants"] == usual["median_tenants"]


def test_payments_at_other_rates():
    # 191,000 euros at 3.32 % over 22 years and 8 months: about 1,010 euros a month
    assert 191_000 * P.yearly_payment(P.LOAN_RATE) / 12 == pytest.approx(1_010, abs=15)
    assert P.yearly_payment(0.0) == pytest.approx(1 / P.LOAN_YEARS)
    assert P.yearly_payment(0.063) / P.yearly_payment(0.033) == pytest.approx(1.33, abs=0.01)
