"""Purchase prices of homes, and the interest rate of home loans, with and without reforms.

Prices move for two reasons: more homes, and taxes on land, which buyers take off the price they are ready to pay.
Interest rates that follow those of the State are an option, off by default. Sources and limits: docs/HOME_LOANS.md.

[extract] = read in a search extract; [assumption] = no source."""

from __future__ import annotations

from france_2040.config import START_YEAR
from france_2040.macro.land_prices import (
    IN_PRICES,
    LAND_IN_HOMES,
    land_after_swap_md,
    swap_prices,
)
from france_2040.macro.lvt_housing import compute_incremental_lvt_state
from france_2040.simulator import SimulationResult

from .rents import private_rent_change

# From the first year in full: buyers know of the tax (decision D12 of the budget simulator)
TAX_IN_PRICES_FROM = START_YEAR + 1
# New home loans: rate, and years (Banque de France, September 2026) [extract]
LOAN_RATE = 0.0332
LOAN_YEARS = 22.67


def building_change(intensity: float, year: int, band: str, very_pessimistic: bool) -> float:
    """Change of prices thanks to more homes, as a share: the same as private rents. The French
    evidence (Friggit) is on prices."""
    return private_rent_change(intensity, year, band, very_pessimistic)


def land_tax_change(scenario: float, extra_land_tax_md: float) -> float:
    """Change of the price of homes because of land taxes, as a share.

    ``scenario``: the swap at equal yield (``macro/land_prices.py``), in which the money of the abolished taxes
    comes back to prices. ``extra_land_tax_md``: the land tax that comes on top to finance tax cuts."""
    swap = swap_prices(scenario)
    extra = compute_incremental_lvt_state(
        extra_land_tax_md, v0_md=land_after_swap_md(scenario), cap_rate=IN_PRICES
    )
    return swap.homes + LAND_IN_HOMES * (1.0 + swap.land) * extra.delta_v_ratio


def yearly_payment(rate: float) -> float:
    """Yearly payment for one euro borrowed."""
    return rate / (1.0 - (1.0 + rate) ** -LOAN_YEARS) if rate > 1e-9 else 1.0 / LOAN_YEARS


def payment_factors(run: SimulationResult, reference: SimulationResult) -> dict[int, float]:
    """Payments on loans taken each year if their rate moved as much as that of the State since 2026,
    against a constant rate, for the same loan. After a restructuring of the debt: the last rate before."""
    start = reference.apu_rows[0].i_new
    stop = run.restructuring.year if run.restructuring else None
    out: dict[int, float] = {}
    rate = LOAN_RATE
    for row in run.apu_rows:
        if stop is None or row.year < stop:
            rate = max(LOAN_RATE + row.i_new - start, 0.0)
        out[row.year] = yearly_payment(rate) / yearly_payment(LOAN_RATE)
    return out
