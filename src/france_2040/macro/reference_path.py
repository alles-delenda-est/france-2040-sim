"""Path without reform for the consolidated public accounts, 2026–2056.

Every package is measured against this path, so it is the most important assumption in the
simulator. Sources and the track record of official forecasts are in ``docs/REFERENCE_PATH.md``;
read the warning there before quoting any result.

* ``"commission"`` (DEFAULT): the path of ``budget_fr_sim_test``, read year by year from the shared
  file (GDP in current euros, primary balance in % of GDP; decision of 2026-12-24). Deficits follow
  the European Commission's autumn 2026 forecast without new measures (5.5 / 5.4 / 5.7 % of GDP in
  2026–28). After 2028, pensions follow the COR, health and long-term care the Commission's Ageing
  Report, other spending rises by 0.03 point of GDP a year, receipts by 0.04 (most tax thresholds
  follow prices, not pay; decision of 2026-12-31), and
  fuel and gas taxes bring in less and less (0.50 point of GDP lost by 2050; decision of 2026-12-25).
* ``"officiel"`` (for comparison only): the government's trajectory, PLF 2027 (Oct 2026), deficit
  5.4 / 5.0 / 3.9 / 2.8 % for 2026–29. **It is a savings PLAN, not a path without measures:** about
  3 points of GDP of it are not voted. There is no official path after 2029, so the primary
  balance then changes year by year as in the default path. Same GDP. French multi-year plans have
  repeatedly been missed (see the docs).

The pension module keeps its own table of the COR's ageing cost (memo of the pension system only).
"""

from __future__ import annotations

from itertools import pairwise
from typing import Literal

from france_2040.config import END_YEAR, START_YEAR
from france_2040.shared_assumptions import shared_reference

ReferenceVariant = Literal["officiel", "commission"]
REFERENCE_VARIANTS: tuple[str, ...] = ("commission", "officiel")  # default first
DEFAULT_REFERENCE_VARIANT: ReferenceVariant = "commission"

# PLF 2027, % of GDP: primary −2.8 (2026), −2.1 (2027) as published; 2028–29 = PLF deficits
# 3.9 / 2.8 (single secondary source, to spot-check) minus interest of 3.0 / 3.2 % of GDP.
OFFICIAL_PRIMARY_BALANCE_PCT: dict[int, float] = {2026: -2.8, 2027: -2.1, 2028: -0.9, 2029: 0.4}

# Cost of ageing for the pension system, COR June 2026 central scenario, % GDP relative to 2025
# (positive = worsens the balance). Used by the pension module.
PENSION_AGEING_COST_PCT: dict[int, float] = {
    2025: 0.0,
    2030: 0.0,
    2040: 0.4,
    2045: 0.7,
    2050: 1.0,
    2070: 2.2,
}


def interp_table(table: dict[int, float], year: int) -> float:
    """Piecewise-linear interpolation, flat outside the table."""
    years = sorted(table)
    if year <= years[0]:
        return table[years[0]]
    if year >= years[-1]:
        return table[years[-1]]
    for lo, hi in pairwise(years):
        if lo <= year <= hi:
            w = (year - lo) / (hi - lo)
            return table[lo] + w * (table[hi] - table[lo])
    raise AssertionError("unreachable")


def validate_variant(variant: str) -> ReferenceVariant:
    if variant not in REFERENCE_VARIANTS:
        raise ValueError(f"reference_variant must be one of {REFERENCE_VARIANTS}, got {variant!r}")
    return variant  # type: ignore[return-value]


def pension_ageing_cost_pct(year: int) -> float:
    """COR pension ageing cost, % GDP relative to 2025 (shared with the pension module)."""
    return interp_table(PENSION_AGEING_COST_PCT, year)


def gdp_path_md() -> list[float]:
    """GDP without reform, billion euros of each year, 2026–2056 (both variants)."""
    path = shared_reference("pib_md")
    return [path[y] for y in range(START_YEAR, END_YEAR + 1)]


def gdp_index(year: int) -> float:
    """GDP without reform relative to 2026. After 2056 (pension tail) it grows as in 2056."""
    path = shared_reference("pib_md")
    if year <= END_YEAR:
        return path[year] / path[START_YEAR]
    growth = path[END_YEAR] / path[END_YEAR - 1]
    return path[END_YEAR] / path[START_YEAR] * growth ** (year - END_YEAR)


def reference_primary_ratio(variant: str, year: int) -> float:
    """Primary balance without reform as a share of GDP (e.g. -0.028 for -2.8 %)."""
    shared = shared_reference("solde_primaire_pct")
    if validate_variant(variant) == "commission":
        return shared[year] / 100.0
    last = max(OFFICIAL_PRIMARY_BALANCE_PCT)
    if year <= last:
        return OFFICIAL_PRIMARY_BALANCE_PCT[year] / 100.0
    return (OFFICIAL_PRIMARY_BALANCE_PCT[last] + shared[year] - shared[last]) / 100.0


def reference_primary_path(variant: str) -> list[float]:
    return [reference_primary_ratio(variant, y) for y in range(START_YEAR, END_YEAR + 1)]
