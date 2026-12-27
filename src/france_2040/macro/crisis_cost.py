"""What a debt crisis costs households, year by year, against no crisis (docs/CRISIS_COST.md).

OFF BY DEFAULT: nothing in the published results uses this module. ``crisis_path(None, ...)``
returns factors of 1.

The model stops the account of a run in the year its debt has to be restructured. This module says
what might follow, for any run that gets there: France without reform AND a reform package whose
debt also ends in a restructuring. Use it for both or for neither.

- ``"mild"``: restructuring agreed quickly, partners and central bank help. GDP: average of 50
  defaults since 1870 (Esteves, Kenny & Lennard 2026). Other factors: our assumption.
- ``"middle"``: Spain 2010, Portugal 2011, Italy 2012, Cyprus 2013: median of the four, against
  France in the same years. A calculation of ours on Eurostat data, not a causal estimate.
- ``"severe"``: half-way between ``"middle"`` and Greece from 2010. The half-way rule is an
  assumption: Greece itself is the worst case of its kind in 35 years, not a central one.

How to use the factors without counting anything twice:

- ``jobs`` x ``real_wage`` already is the loss of pay. ``gdp`` is for the public accounts and for
  profits: never multiply a wage by ``gdp`` as well.
- ``real_wage``, ``pension`` and ``benefits`` are amounts per person, after inflation and VAT rises.
  The wage cuts, tax rises on consumption and benefit cuts of these crises are in them: do not add
  another package of cuts for the same crisis. Income-tax rises are not in them.
- ``GREECE_DECILE_*`` and ``decile_income_pct`` are figures to compare a result with, never to apply.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from statistics import median
from typing import Literal, get_args

import numpy as np

CrisisKind = Literal["mild", "middle", "severe"]
CrisisSize = Literal["low", "central", "high"]  # size of the loss within one kind
Series = Literal["gdp", "jobs", "real_wage", "pension", "benefits"]
KINDS: tuple[CrisisKind, ...] = get_args(CrisisKind)
SERIES: tuple[Series, ...] = get_args(Series)

DATA_FILE = Path(__file__).parents[1] / "data" / "crisis-indicators.json"
LAST_OBSERVED = 10  # years after the start; the value of year 10 is kept afterwards (assumption)

# First calendar year with forced consolidation in force for at least half the year. Our reading of
# the programmes and emergency decrees, from general knowledge: May 2010 (Greece, Spain), May 2011
# (Portugal), December 2011 (Italy), spring 2013 (Cyprus). The year before is the starting level.
CRISIS_START: dict[str, int] = {"ES": 2010, "PT": 2011, "IT": 2012, "CY": 2013, "EL": 2010}
MIDDLE_COUNTRIES = ("ES", "PT", "IT", "CY")
WORST_COUNTRY = "EL"
COMPARISON = "FR"  # same euro-area shocks, no forced consolidation
WEIGHT_OF_GREECE = 0.5  # assumption

# Effect of a default on GDP, %, years 0 to 5.
# Central: Esteves, Kenny & Lennard (2026), Journal of Economic History 86(1), Table 4, row 1.
# High: same table, row 2 (defaults of 1970-2010 only).
# Low: Asonuma, Chamon, Erce & Sasahara (2019), ESM Working Paper 37, Table C2, "strictly preemptive"
# (no payment missed; 11 cases in 7 countries). Their later years are gains (+1.2 to +3.1): set to 0.
MILD_GDP_PCT: dict[CrisisSize, tuple[float, ...]] = {
    "low": (-1.9, -1.1, 0.0, 0.0, 0.0, 0.0),
    "central": (-1.6, -3.1, -3.2, -2.6, -2.7, -1.9),
    "high": (-2.1, -3.4, -3.3, -3.9, -3.4, -3.5),
}
# The authors find GDP back at its earlier level after about five years. We bring the remaining gap
# to zero in a straight line over three more years (assumption). The high case does not recover.
MILD_FADE_YEARS = 3

# Greece, change in real disposable income 2009-2012 by tenth, %, simulated with EUROMOD: Matsaganis &
# Leventi, "Poverty and Inequality during the Great Recession in Greece", Table 6.
# "Same people": those who were in that tenth in 2009. "New ranking": the tenth of each year.
GREECE_DECILE_SAME_PEOPLE_PCT = (
    -24.2, -24.7, -26.1, -26.2, -27.1, -27.5, -29.1, -30.8, -29.2, -29.4,
)  # fmt: skip
GREECE_DECILE_NEW_RANKING_PCT = (
    -56.5, -32.2, -28.5, -28.0, -26.6, -27.0, -27.7, -28.7, -27.4, -26.9,
)  # fmt: skip


@dataclass(frozen=True)
class CrisisPath:
    """Yearly factors against no crisis: 0.95 = 5 % lower. All 1 before the crisis, or without one."""

    kind: CrisisKind | None
    size: CrisisSize
    start_year: int | None
    years: tuple[int, ...]
    gdp: np.ndarray
    jobs: np.ndarray
    real_wage: np.ndarray
    pension: np.ndarray
    benefits: np.ndarray


@cache
def _countries() -> dict[str, dict[str, dict]]:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))["countries"]


def observed_gap_pct(country: str, series: Series, year_after: int) -> float:
    """Gap with France, % of the level before the crisis, ``year_after`` years after its start."""
    before, now = str(CRISIS_START[country] - 1), str(CRISIS_START[country] + year_after)

    def growth(c: str) -> float:
        return _countries()[c][now][series] / _countries()[c][before][series]

    return 100.0 * (growth(country) / growth(COMPARISON) - 1.0)


@cache
def _observed_profile(series: Series, case: str) -> tuple[float, ...]:
    """Loss in % for years 0 to 10. A crisis is never credited with a gain: cut off at zero."""
    choose = {"least": max, "median": median, "worst": min, "greece": median}[case]
    countries = (WORST_COUNTRY,) if case == "greece" else MIDDLE_COUNTRIES
    return tuple(
        min(0.0, choose([observed_gap_pct(c, series, k) for c in countries]))
        for k in range(LAST_OBSERVED + 1)
    )


@cache
def _mild_gdp(size: CrisisSize) -> tuple[float, ...]:
    known = MILD_GDP_PCT[size]
    last = known[-1]
    after = range(1, LAST_OBSERVED + 2 - len(known))
    if size == "high":
        return known + tuple(last for _ in after)
    return known + tuple(last * max(0.0, 1.0 - k / MILD_FADE_YEARS) for k in after)


def mild_scale(size: CrisisSize = "central") -> float:
    """Loss of GDP in a mild crisis as a share of the middle one, in the years (0 to 5) with a loss."""
    pairs = zip(MILD_GDP_PCT[size], _observed_profile("gdp", "median"), strict=False)
    lost = [(mild, middle) for mild, middle in pairs if mild < 0.0]
    return sum(mild for mild, _ in lost) / sum(middle for _, middle in lost)


@cache
def profile_pct(
    kind: CrisisKind, series: Series, size: CrisisSize = "central"
) -> tuple[float, ...]:
    """Loss in % against no crisis for years 0 to 10 after the start. Zero or negative."""
    if kind == "middle":
        return _observed_profile(
            series, {"low": "least", "central": "median", "high": "worst"}[size]
        )
    middle = _observed_profile(series, "median")
    if kind == "severe":
        weight = {"low": 0.0, "central": WEIGHT_OF_GREECE, "high": 1.0}[size]
        # Never milder than the middle case (Greek family benefits held up better in 2010-2011)
        greece = map(min, _observed_profile(series, "greece"), middle)
        return tuple((1.0 - weight) * m + weight * g for m, g in zip(middle, greece, strict=True))
    if kind != "mild":
        raise ValueError(f"crisis kind must be None or one of {KINDS}, got {kind!r}")
    gdp = _mild_gdp(size)
    if series == "gdp":
        return gdp
    # No study gives jobs, pay or pensions for a mild case: the middle path, scaled by GDP, and
    # fading out in the same years (assumption)
    known, last = len(MILD_GDP_PCT[size]), MILD_GDP_PCT[size][-1]
    fade = [g / last if last and k >= known else float(g < 0.0) for k, g in enumerate(gdp)]
    return tuple(mild_scale(size) * f * m for f, m in zip(fade, middle, strict=True))


def crisis_path(
    kind: CrisisKind | None,
    start_year: int | None,
    years: Iterable[int],
    *,
    size: CrisisSize = "central",
) -> CrisisPath:
    """Factors for each calendar year of ``years``. ``None`` as kind or start year: no crisis.

    ``start_year`` is the year of the restructuring (``find_restructuring``).
    """
    if kind is not None and kind not in KINDS:
        raise ValueError(f"crisis kind must be None or one of {KINDS}, got {kind!r}")
    if size not in get_args(CrisisSize):
        raise ValueError(f"size must be one of {get_args(CrisisSize)}, got {size!r}")
    calendar = tuple(int(y) for y in years)

    def factors(series: Series) -> np.ndarray:
        out = np.ones(len(calendar))
        if kind is None or start_year is None:
            return out
        loss = profile_pct(kind, series, size)
        for i, year in enumerate(calendar):
            if year >= start_year:
                out[i] += loss[min(year - start_year, LAST_OBSERVED)] / 100.0
        return out

    return CrisisPath(kind, size, start_year, calendar, **{s: factors(s) for s in SERIES})


def observed_decile_gap_pct(country: str) -> tuple[float, ...]:
    """Real income of each tenth against France, %, average of years 1 to 3 after the start.

    Each year's own tenths: people change places, so the first tenth is not the same people.
    """
    before = str(CRISIS_START[country] - 1)

    def growth(c: str, tenth: int, year_after: int) -> float:
        now = str(CRISIS_START[country] + year_after)
        rows = _countries()[c]
        return rows[now]["decile_income"][tenth] / rows[before]["decile_income"][tenth]

    return tuple(
        100.0 * sum(growth(country, d, k) / growth(COMPARISON, d, k) - 1 for k in (1, 2, 3)) / 3
        for d in range(10)
    )


def decile_income_pct(kind: CrisisKind) -> tuple[float, ...] | None:
    """Change in real income by tenth at the worst of the crisis, to compare a result with.

    None for the mild case: we found no evidence by tenth.
    """
    if kind not in KINDS:
        raise ValueError(f"crisis kind must be one of {KINDS}, got {kind!r}")
    if kind == "mild":
        return None
    middle = [median(v) for v in zip(*map(observed_decile_gap_pct, MIDDLE_COUNTRIES), strict=True)]
    if kind == "middle":
        return tuple(middle)
    greece = observed_decile_gap_pct(WORST_COUNTRY)
    w = WEIGHT_OF_GREECE
    return tuple((1 - w) * m + w * g for m, g in zip(middle, greece, strict=True))
