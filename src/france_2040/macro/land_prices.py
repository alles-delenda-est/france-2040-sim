"""What taxes on property do to the prices of land and buildings (docs/LAND_PRICES.md).

A lasting tax on an asset lowers its price, and abolishing one raises it: owners have more cash each year, and buyers pay
for it. When a land tax replaces other taxes at equal yield, both happen at once. The money of the abolished taxes comes back
to the price of land, except part of that of the present property taxes, which also fall on buildings: that part
raises the price of buildings (Patrick, 30 December 2026).

Households only. Companies pay more after the swap: they own 31 % of the land taxed. What they do about it is not followed."""

from __future__ import annotations

from dataclasses import dataclass

from france_2040.config import HOUSEHOLD_LAND_VALUE_MD
from france_2040.shared_assumptions import shared_value

# Shared with the budget simulator: part of a lasting tax that shows in prices (0.8; 0.6 to 1), real discount
# rate (3.5 %), and part of land in the value of homes (0.45)
IN_PRICES = shared_value("lvt.capi.part")
DISCOUNT = shared_value("lvt.capi.taux_actualisation") / 100.0
LAND_IN_HOMES = shared_value("lvt.capi.part_sol")

# What households pay less once the land tax replaces the other taxes, billions of 2025 a year: all the taxes abolished
# (property tax, second homes, transfer duties, capital gains; rents in S3; wealth tax with IFI) less the land
# tax at the national rate. policyengine-fr, microsim-snapshot.json (`lvt_scenarios`), checked by a test
HOUSEHOLDS_PAY_LESS_MD = {0: 0.0, 1: 1.292, 2: 0.385, 3: 1.029, 4: 5.295, 5: 5.938}
# Present property taxes paid by households, homes and other property: property tax and tax on second homes
# (policyengine-fr, 2025)
PRESENT_PROPERTY_TAXES_MD = 31.1 + 3.1
# Part of these that belongs to the building rather than to the land: at most the building's part of the value (0.55), at
# least none, since more can be built and the price of a building then returns to its cost. Half-way (0.5, from the
# budget simulator) [assumption]
BUILDING_PART_RANGE = (0.0, 1.0 - LAND_IN_HOMES)
BUILDING_PART = shared_value("lvt.capi.part_bati_retenue") * BUILDING_PART_RANGE[1]


@dataclass(frozen=True)
class SwapPrices:
    """Changes of price after a swap at equal yield, as shares: land, buildings, and homes (both)."""

    land: float
    buildings: float
    homes: float


def swap_prices(scenario: float, *, in_prices: float = IN_PRICES) -> SwapPrices:
    """``scenario``: the setting of the lever ``lvt_scenario`` (0: none, 1: S1, 2: S2, 3: S2 with the
    wealth tax, 4: S3, 5: S3 with the wealth tax)."""
    code = round(scenario)
    if not code:
        return SwapPrices(0.0, 0.0, 0.0)
    years = in_prices / DISCOUNT  # price of one euro a year for ever
    land = HOUSEHOLD_LAND_VALUE_MD
    buildings = land * (1.0 - LAND_IN_HOMES) / LAND_IN_HOMES
    to_all = years * HOUSEHOLDS_PAY_LESS_MD[code]
    to_buildings = years * BUILDING_PART * PRESENT_PROPERTY_TAXES_MD
    return SwapPrices(
        land=(to_all - to_buildings) / land,
        buildings=to_buildings / buildings,
        homes=to_all / (land + buildings),
    )


def land_after_swap_md(scenario: float, *, in_prices: float = IN_PRICES) -> float:
    """Land of households at the prices that follow the swap: the base of any further land tax."""
    return HOUSEHOLD_LAND_VALUE_MD * (1.0 + swap_prices(scenario, in_prices=in_prices).land)
