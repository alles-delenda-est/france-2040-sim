"""Reference (status-quo) path for the consolidated APU accounts, 2026–2056.

Every policy package is measured against this path, so it is the single most important
assumption in the simulator. Sources and the track record of official forecasts are in
``docs/REFERENCE_PATH.md``; read the warning there before quoting any result.

Two variants, both % of GDP:

* ``"commission"`` (DEFAULT, Patrick's decision of 2026-12-17: no unvoted savings): European
  Commission autumn 2026 forecast, no-policy-change convention (deficit 5.5 / 5.4 / 5.7 % for
  2026–28), then the 2028 primary balance held, plus ageing drift, as in the Commission's
  Debt Sustainability Monitor.
* ``"officiel"`` (variant, for comparison only): the government's latest trajectory, PLF 2027
  (Oct 2026), deficit 5.4 / 5.0 / 3.9 / 2.8 % for 2026–29. **It is a consolidation PLAN, not a
  no-policy-change baseline:** it assumes ~3 points of GDP of measures that are not yet
  legislated. There is no official path after 2029, so the 2029 primary balance is held, plus
  ageing drift. French multi-year plans have repeatedly been missed (see the docs).

Primary-balance anchors are derived as (official deficit − interest), with the interest
charge this model computes after calibration to the PLF 2027 interest path (79 Md EUR in 2026,
~91 Md EUR in 2027). Anchors are fixed numbers, never recomputed inside a scenario run, so a
policy package cannot change its own reference.

Ageing drift (cost, % GDP, relative to 2025), applied from 2030 on top of the held balance:

* pensions: COR June 2026 central scenario, pension-system balance −0.2 (2025), −0.2 (2030),
  −0.6 (2040), −0.9 (2045), −1.2 (2050), −2.4 (2070);
* health + long-term care − education: European Commission 2024 Ageing Report, France
  baseline, net −0.2 by 2045 and +0.1 by 2070 (education falls faster than care rises).

COR and the Ageing Report disagree on pensions (COR rising, EC falling); COR is the national
reference, more recent and uses Insee's lower fertility, so it is used here. The pension module
uses the same COR drift, so there is one source of pension ageing costs.
"""

from __future__ import annotations

from itertools import pairwise
from typing import Literal

from france_2040.config import END_YEAR, START_YEAR

ReferenceVariant = Literal["officiel", "commission"]
REFERENCE_VARIANTS: tuple[str, ...] = ("commission", "officiel")  # default first
DEFAULT_REFERENCE_VARIANT: ReferenceVariant = "commission"

# Primary balance anchors, % of GDP (positive = surplus). After the last anchor the balance is
# held constant, then ageing drift is added from 2030.
PRIMARY_BALANCE_ANCHORS_PCT: dict[str, dict[int, float]] = {
    # PLF 2027: primary −2.8 (2026), −2.1 (2027) as published; 2028–29 = PLF deficits 3.9 / 2.8
    # (single secondary source, to spot-check) minus model interest 3.0 / 3.2 % GDP.
    "officiel": {2026: -2.8, 2027: -2.1, 2028: -0.9, 2029: 0.4},
    # Commission autumn 2026 deficits 5.5 / 5.4 / 5.7 (the 2028 figure is to spot-check)
    # minus model interest 2.6 / 2.8 / 3.0 % GDP.
    "commission": {2026: -2.9, 2027: -2.6, 2028: -2.7},
}

# Ageing cost anchors, % GDP relative to 2025 (positive = worsens the balance)
PENSION_AGEING_COST_PCT: dict[int, float] = {
    2025: 0.0,
    2030: 0.0,
    2040: 0.4,
    2045: 0.7,
    2050: 1.0,
    2070: 2.2,
}
NON_PENSION_AGEING_COST_PCT: dict[int, float] = {2025: 0.0, 2045: -0.2, 2070: 0.1}
AGEING_DRIFT_START_YEAR = 2030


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


def ageing_drift_pct(year: int) -> float:
    """Total ageing cost added to the held primary balance, % GDP, zero before 2030."""
    if year < AGEING_DRIFT_START_YEAR:
        return 0.0
    base = AGEING_DRIFT_START_YEAR
    return (pension_ageing_cost_pct(year) - pension_ageing_cost_pct(base)) + (
        interp_table(NON_PENSION_AGEING_COST_PCT, year)
        - interp_table(NON_PENSION_AGEING_COST_PCT, base)
    )


def reference_primary_ratio(variant: str, year: int) -> float:
    """Reference primary balance as a share of GDP (e.g. -0.028 for -2.8 %)."""
    anchors = PRIMARY_BALANCE_ANCHORS_PCT[validate_variant(variant)]
    # Before the first anchor: first value; after the last: held constant
    held = anchors[min(max(year, min(anchors)), max(anchors))]
    return (held - ageing_drift_pct(year)) / 100.0


def reference_primary_path(variant: str) -> list[float]:
    return [reference_primary_ratio(variant, y) for y in range(START_YEAR, END_YEAR + 1)]
