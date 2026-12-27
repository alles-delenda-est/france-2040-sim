"""The alternative to a debt crisis: an orderly effort that starts earlier (docs/CRISIS_COST.md).

How many points of GDP the primary balance must gain, spread over a few years, for debt to stop
rising for good. Same debt equations and same no-reform path as the rest of the model. A calculation
for comparison: it does not say which taxes or spending, and it counts no lasting effect on GDP.
"""

from __future__ import annotations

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
    debt_2056_pct_gdp: float
    worst_gdp_pct: float  # temporary effect on GDP, in its worst year
    restructuring_year: int | None  # with this effort; None = avoided until 2056


def _run(effort: float, start: int, multiplier: float, preset: str) -> list[YearlyApuRow]:
    gdp = gdp_path_md()
    level = [
        effort * min(1.0, max(0.0, (y - start + 1) / PHASE_IN_YEARS))
        for y in range(START_YEAR, END_YEAR + 1)
    ]
    steps = [now - before for now, before in zip(level, [0.0, *level[:-1]], strict=True)]
    zero = [0.0] * len(gdp)
    return project_apu_e1_e12(
        ex_ante_by_year_md=[e / 100 * g for e, g in zip(level, gdp, strict=True)],
        financement_by_year_md=zero,
        behav_by_year_md=zero,
        ys_structural_pct_by_year=zero,
        ai_level_pct_by_year=zero,
        contractionary_impulse_by_year_md=[
            multiplier * s / 100 * g for s, g in zip(steps, gdp, strict=True)
        ],
        risk_premium_preset=preset,
    )


def orderly_adjustment(
    start_year: int, *, multiplier: float = FISCAL_MULTIPLIER, risk_premium_preset: str = "centrale"
) -> OrderlyAdjustment:
    """Smallest effort for which debt in 2056 is no higher than when the effort is complete."""
    done = start_year + PHASE_IN_YEARS - 1 - START_YEAR
    if start_year <= START_YEAR or done >= END_YEAR - START_YEAR:
        raise ValueError(f"start_year must be after {START_YEAR} and leave time before {END_YEAR}")

    def rises(effort: float) -> bool:
        rows = _run(effort, start_year, multiplier, risk_premium_preset)
        return rows[-1].debt_pct_gdp > rows[done].debt_pct_gdp

    low, high = 0.0, 60.0
    for _ in range(30):
        middle = (low + high) / 2
        low, high = (middle, high) if rises(middle) else (low, middle)
    rows = _run(high, start_year, multiplier, risk_premium_preset)
    crisis = find_restructuring(rows)
    return OrderlyAdjustment(
        start_year=start_year,
        effort_pct_gdp=high,
        peak_debt_pct_gdp=max(r.debt_pct_gdp for r in rows),
        debt_2056_pct_gdp=rows[-1].debt_pct_gdp,
        worst_gdp_pct=min(r.yd_pct for r in rows),
        restructuring_year=crisis.year if crisis else None,
    )
