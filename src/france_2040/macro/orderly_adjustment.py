"""The alternative to a debt crisis: an orderly effort that starts earlier (docs/CRISIS_COST.md).

How many points of GDP the primary balance must gain, spread over a few years, for debt to be
stabilised in 2056, by the same test as the packages. Same debt equations and same no-reform path as the
rest of the model. A calculation for comparison: it does not say which taxes or spending, and it counts
no lasting effect on GDP.

``same_effort`` is the fairest comparison with a package: its own effort, year by year, without the
effects that it has on growth.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from france_2040.config import END_YEAR, FISCAL_MULTIPLIER, START_YEAR
from france_2040.macro.apu_e1_e12 import YearlyApuRow, find_restructuring, project_apu_e1_e12
from france_2040.macro.reference_path import gdp_path_md

PHASE_IN_YEARS = 7  # shortest horizon in Conseil d'analyse économique, Note 82 (2024): 7 to 12


@dataclass(frozen=True)
class OrderlyAdjustment:
    start_year: int
    effort_pct_gdp: float  # lasting gain in the primary balance once in place
    peak_debt_pct_gdp: float
    debt_2040_pct_gdp: float
    debt_2056_pct_gdp: float
    worst_gdp_pct: float  # temporary effect on GDP, in its worst year
    restructuring_year: int | None  # with this effort; None = avoided until 2056


def stabilised(rows: Sequence[YearlyApuRow]) -> bool:
    """The test used for the packages (``is_solvent_2056`` in simulator.py): in 2056, deficit of 3 % of GDP
    or less and debt at most 0.5 point above its 2051 level; never restructured."""
    return (
        find_restructuring(list(rows)) is None
        and rows[-1].maastricht_balance_pct_gdp >= -3.0
        and rows[-1].debt_pct_gdp <= rows[-6].debt_pct_gdp + 0.5
    )


def _accounts(
    effort_pct: Sequence[float],
    demand_pct: Sequence[float],
    multiplier: float,
    preset: str,
    windfall_pct: Sequence[float] | None = None,
) -> list[YearlyApuRow]:
    """The accounts with this effort each year (% of GDP without reform), of which ``demand_pct`` weighs
    on demand. ``windfall_pct``: another improvement of the balance, which weighs on nobody."""
    gdp = gdp_path_md()
    steps = [now - before for now, before in zip(demand_pct, [0.0, *demand_pct[:-1]], strict=True)]
    zero = [0.0] * len(gdp)
    return project_apu_e1_e12(
        ex_ante_by_year_md=[e / 100 * g for e, g in zip(effort_pct, gdp, strict=True)],
        financement_by_year_md=zero,
        behav_by_year_md=zero,
        ys_structural_pct_by_year=zero,
        ai_level_pct_by_year=zero,
        contractionary_impulse_by_year_md=[
            multiplier * s / 100 * g for s, g in zip(steps, gdp, strict=True)
        ],
        non_demand_balance_by_year_md=[
            w / 100 * g for w, g in zip(windfall_pct or zero, gdp, strict=True)
        ],
        risk_premium_preset=preset,
    )


def orderly_adjustment(
    start_year: int,
    *,
    multiplier: float = FISCAL_MULTIPLIER,
    risk_premium_preset: str = "centrale",
    windfall_pct: Sequence[float] | None = None,
) -> OrderlyAdjustment:
    """Smallest effort, spread over ``PHASE_IN_YEARS``, for which debt is ``stabilised`` in 2056."""
    done = start_year + PHASE_IN_YEARS - 1
    if start_year <= START_YEAR or done > END_YEAR - 5:
        raise ValueError(f"start_year must be after {START_YEAR} and leave time before {END_YEAR}")

    def run(effort: float) -> list[YearlyApuRow]:
        level = [
            effort * min(1.0, max(0.0, (y - start_year + 1) / PHASE_IN_YEARS))
            for y in range(START_YEAR, END_YEAR + 1)
        ]
        return _accounts(level, level, multiplier, risk_premium_preset, windfall_pct)

    low, high = 0.0, 60.0
    for _ in range(30):
        middle = (low + high) / 2
        low, high = (low, middle) if stabilised(run(middle)) else (middle, high)
    rows = run(high)
    crisis = find_restructuring(rows)
    return OrderlyAdjustment(
        start_year=start_year,
        effort_pct_gdp=high,
        peak_debt_pct_gdp=max(r.debt_pct_gdp for r in rows),
        debt_2040_pct_gdp=rows[2040 - START_YEAR].debt_pct_gdp,
        debt_2056_pct_gdp=rows[-1].debt_pct_gdp,
        worst_gdp_pct=min(r.yd_pct for r in rows),
        restructuring_year=crisis.year if crisis else None,
    )


def package_effort_pct(rows: Sequence[YearlyApuRow]) -> list[float]:
    """What a package itself does to the balance each year, % of GDP without reform: taxes, savings,
    leakage and pension transition, before anything its growth brings in."""
    return [
        100.0 * (r.ex_ante_md + r.financement_md + r.behav_md + r.non_demand_md) / r.yb_md
        for r in rows
    ]


def same_effort(
    rows: Sequence[YearlyApuRow],
    *,
    multiplier: float = FISCAL_MULTIPLIER,
    risk_premium_preset: str = "centrale",
) -> list[YearlyApuRow]:
    """The accounts with the package's own effort, in the same years, and no lasting effect on GDP, good or
    bad. ``rows``: the package's accounts."""
    effort = package_effort_pct(rows)
    # Contributions moved to funded accounts do not weigh on demand, here as in the package
    demand = [e - 100.0 * r.non_demand_md / r.yb_md for e, r in zip(effort, rows, strict=True)]
    return _accounts(effort, demand, multiplier, risk_premium_preset)
