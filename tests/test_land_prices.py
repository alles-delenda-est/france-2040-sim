"""Taxes folded into the land tax come back to prices (docs/LAND_PRICES.md)."""

from __future__ import annotations

import pytest

from france_2040.config import HOUSEHOLD_LAND_VALUE_MD
from france_2040.macro import land_prices as L
from france_2040.macro.lvt_housing import compute_incremental_lvt_state


def _buildings() -> float:
    return HOUSEHOLD_LAND_VALUE_MD * (1.0 - L.LAND_IN_HOMES) / L.LAND_IN_HOMES


@pytest.mark.parametrize("scenario", [1, 2, 3, 4, 5])
def test_the_money_of_abolished_taxes_comes_back_to_prices(scenario):
    p = L.swap_prices(scenario)
    value = p.land * HOUSEHOLD_LAND_VALUE_MD + p.buildings * _buildings()
    # 80 % of what households pay less each year, for ever, at 3.5 %
    assert value == pytest.approx(0.8 / 0.035 * L.HOUSEHOLDS_PAY_LESS_MD[scenario])
    assert p.homes == pytest.approx(value / (HOUSEHOLD_LAND_VALUE_MD + _buildings()))
    # Present property taxes also fall on buildings: they gain. Land bears the new tax: it does not
    assert p.buildings > 0.0 > p.land


def test_nothing_without_a_swap_and_nothing_if_taxes_do_not_show_in_prices():
    assert L.swap_prices(0.0) == L.SwapPrices(0.0, 0.0, 0.0)
    p = L.swap_prices(5.0, in_prices=0.0)
    assert (p.land, p.buildings, p.homes) == (0.0, 0.0, 0.0)
    assert L.land_after_swap_md(0.0) == HOUSEHOLD_LAND_VALUE_MD


def test_a_smaller_base_needs_a_higher_rate_for_the_same_yield():
    base = L.land_after_swap_md(5.0)
    assert 0.95 * HOUSEHOLD_LAND_VALUE_MD < base < HOUSEHOLD_LAND_VALUE_MD
    before, after = (
        compute_incremental_lvt_state(26.6, v0_md=v, cap_rate=L.IN_PRICES)
        for v in (HOUSEHOLD_LAND_VALUE_MD, base)
    )
    assert after.net_yield_md == pytest.approx(before.net_yield_md)
    assert after.tau_inc > before.tau_inc


def test_what_households_pay_less_is_that_of_policyengine_fr():
    """National figures of the household file; ``policyengine_fr/data/microsim-snapshot.json``."""
    pytest.importorskip("policyengine_fr")
    import json
    from importlib.resources import files

    data = json.loads((files("policyengine_fr") / "data/microsim-snapshot.json").read_text("utf-8"))
    found = {k: -v["r_stat_meur"] / 1e3 for k, v in data["lvt_scenarios"].items()}
    names = {1: "S1", 2: "S2", 3: "S2_IFI", 4: "S3", 5: "S3_IFI"}
    for code, name in names.items():
        assert L.HOUSEHOLDS_PAY_LESS_MD[code] == pytest.approx(found[name], abs=0.002), name
    paid = data["baseline"]["aggregates_meur"]
    present = (paid["taxe_fonciere_meur"] + paid["thrs_meur"]) / 1e3
    assert L.PRESENT_PROPERTY_TAXES_MD == pytest.approx(present, abs=0.05)
