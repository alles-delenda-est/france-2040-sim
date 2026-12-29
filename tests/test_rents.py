"""Rents paid and received, and what more homes change (docs/RENTS.md)."""

from __future__ import annotations

import numpy as np
import pytest

from france_2040.dynamic import rents as R
from france_2040.simulator import SimulationRequest

pytest.importorskip("policyengine_fr.population")


@pytest.fixture(scope="module")
def households():
    from france_2040.dynamic.law import build_years
    from france_2040.dynamic.link import Households

    return Households(build_years((2026, 2040)))


@pytest.fixture(scope="module")
def building(households):
    from france_2040.dynamic.link import solve

    return solve(SimulationRequest({"logement_offre_plu": 1.0}, {}, ai_enabled=False), households)


def test_extra_homes_come_after_the_time_to_build():
    assert R.extra_homes_m(1.0, 2028) == 0.0
    assert R.extra_homes_m(1.0, 2029) == pytest.approx(0.025)
    # 2027 to 2038, the first three years below the full number
    assert R.extra_homes_m(1.0, 2040) == pytest.approx(1.05)
    assert R.extra_homes_m(0.5, 2040) == pytest.approx(0.525)


def test_bands_and_the_very_pessimistic_case():
    changes = [
        R.private_rent_change(1.0, 2040, b, False) for b in ("prudent", "central", "ambitieux")
    ]
    assert changes == pytest.approx([-0.0245, -0.0367, -0.0489], abs=0.0005)
    assert R.private_rent_change(1.0, 2040, "central", True) == 0.0
    assert R.private_rent_change(0.0, 2040, "central", False) == 0.0


def test_tenants_pay_the_published_share_of_their_income(households):
    y = households.years[2026]
    income = y.base.income + y.base.property_taxes
    for who, share in zip((y.private_tenant, y.social_tenant), R.SHARE_OF_INCOME, strict=True):
        m = who & ~y.student
        found = np.sum((y.weights * y.rent)[m]) / np.sum((y.weights * income)[m])
        assert found == pytest.approx(share, abs=0.005)
        # The poorer half pays a larger share
        half = m & (income < np.median(income[m]))
        poorer = np.sum((y.weights * y.rent)[half]) / np.sum((y.weights * income)[half])
        assert poorer > 1.2 * found
    assert not y.rent[y.law.pop.is_owner].any()
    assert np.all(y.rent <= np.maximum(income, 0.0) + 1e-6)


def test_rents_keep_their_share_of_income(households):
    def share(y):
        m = y.private_tenant & ~y.student
        return np.sum((y.weights * y.rent)[m]) / np.sum((y.weights * y.base.income)[m])

    now, later = (share(households.years[y]) for y in (2026, 2040))
    assert later == pytest.approx(now, rel=0.15)


def test_more_homes_help_private_tenants_and_cost_landlords(building):
    e, m = building.effects[2040], building.mixed[2040]
    y = e.year
    change = R.private_rent_change(1.0, 2040, "central", False)
    private, social = y.private_tenant & (y.rent > 0), y.social_tenant
    assert e.rent[private] / y.rent[private] == pytest.approx(1.0 + change)
    np.testing.assert_array_equal(e.rent[social], y.rent[social])
    # People who let homes receive less: 76 % of what tenants save, before tax. The rest of
    # the gap is the VAT on what they no longer buy
    lost = -y.total(e.parts["loyers_recus"])
    saved = y.total(y.rent - e.rent)
    assert lost + -e.landlords_receipts == pytest.approx(R.RENTS_TO_PEOPLE * saved, rel=0.08)
    assert 0.3 < lost / (R.RENTS_TO_PEOPLE * saved) < 0.8
    assert m.receipts["rents"] == e.landlords_receipts < 0.0


def test_living_standard_after_rent(building):
    from france_2040.dynamic.results import after_rent, income_table

    e, m = building.effects[2040], building.mixed[2040]
    after = after_rent(e, m)
    assert income_table(e, m)["after_rent"] == after
    assert after["private_rent_change_pct"] == pytest.approx(-3.7, abs=0.05)
    assert after["median_ref"] > after["median_tenants_ref"]
    assert after["median_tenants"] > after["median_tenants_ref"]
    first = after_rent(building.effects[2026], building.mixed[2026])
    assert first["median"] == first["median_ref"] and first["private_rent_change_pct"] == 0.0


def test_nothing_moves_without_the_building_lever(households):
    from france_2040.dynamic.link import solve

    r = solve(SimulationRequest({"tva_normal": 1.0}, {}, ai_enabled=False), households)
    e = r.effects[2040]
    np.testing.assert_array_equal(e.rent, e.year.rent)
    assert not e.parts["loyers_recus"].any() and e.landlords_receipts == 0.0
