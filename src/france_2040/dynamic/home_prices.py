"""Purchase prices of homes, and the interest rate of home loans, with and without reforms.

Prices move for two reasons: more homes, and taxes on land, which buyers take off the price they are ready to pay.
Interest rates that follow those of the State are an option, off by default. Sources and limits: docs/HOME_LOANS.md.

[extract] = read in a search extract; [assumption] = no source."""

from __future__ import annotations

from france_2040.config import START_YEAR
from france_2040.macro.lvt_housing import compute_incremental_lvt_state
from france_2040.shared_assumptions import shared_value
from france_2040.simulator import SimulationResult

from .rents import private_rent_change

# Three values shared with the budget simulator: part of a lasting tax that shows in prices (0.8; 0.6 to 1),
# real discount rate (3.5 %), and part of land in the value of homes (0.45)
IN_PRICES = shared_value("lvt.capi.part")
DISCOUNT = shared_value("lvt.capi.taux_actualisation") / 100.0
LAND_IN_HOMES = shared_value("lvt.capi.part_sol")
# From the first year in full: buyers know of the tax (decision D12 of the budget simulator)
TAX_IN_PRICES_FROM = START_YEAR + 1
# New home loans: rate, and years (Banque de France, September 2026) [extract]
LOAN_RATE = 0.0332
LOAN_YEARS = 22.67


def building_change(intensity: float, year: int, band: str, very_pessimistic: bool) -> float:
    """Change of prices thanks to more homes, as a share: the same as private rents. The French
    evidence (Friggit) is on prices."""
    return private_rent_change(intensity, year, band, very_pessimistic)


def land_tax_change(yearly_tax_per_euro: float, extra_land_tax_md: float) -> float:
    """Change of prices because of land taxes, as a share.

    ``yearly_tax_per_euro``: what a home pays more each year, per euro of its value, once the land tax
    replaces the present taxes. ``extra_land_tax_md``: the land tax that comes on top to finance tax cuts."""
    swap = -IN_PRICES * yearly_tax_per_euro / DISCOUNT
    extra = compute_incremental_lvt_state(extra_land_tax_md, cap_rate=IN_PRICES).delta_v_ratio
    return max(swap + LAND_IN_HOMES * extra, -0.9)


def yearly_payment(rate: float) -> float:
    """Yearly payment for one euro borrowed."""
    return rate / (1.0 - (1.0 + rate) ** -LOAN_YEARS) if rate > 1e-9 else 1.0 / LOAN_YEARS


def payment_factors(run: SimulationResult, reference: SimulationResult) -> dict[int, float]:
    """Payments on loans taken each year if their rate moved as much as that of the State since 2026,
    against a constant rate, for the same loan. After a restructuring of the debt: the last rate before."""
    start = reference.apu_rows[0].i_new
    stop = run.restructuring.year if run.restructuring else None
    out: dict[int, float] = {}
    for row in run.apu_rows:
        if stop is None or row.year < stop:
            rate = max(LOAN_RATE + row.i_new - start, 0.0)
        out[row.year] = yearly_payment(rate) / yearly_payment(LOAN_RATE)
    return out
