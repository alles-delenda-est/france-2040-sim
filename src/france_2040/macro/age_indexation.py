"""Legal retirement age that follows life expectancy: part of every reform package, unless switched off.

Once the package's legal age is reached (generation of 1969), later generations keep on moving: the age
rises by two thirds of the gain in life expectancy at 60, and never falls. Finland, the Netherlands,
Portugal and Sweden use two thirds; Denmark, Estonia, Greece, Italy and the Slovak Republic the whole gain
(OECD, Pensions at a Glance 2025). Current law, hence the no-reform path, has no such link: 64 for good.

See docs/AGE_INDEXATION.md.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from functools import lru_cache
from importlib import resources

import numpy as np

from france_2040.levers import LEVER_BY_ID
from france_2040.parameters import AGE_INDEX_STANDARD_SHARE

LAST_FIXED_GENERATION = 1969  # the last whose age is set by the law itself, not by the link
_AT = 60
_FIRST, _LAST = 2026, 2070  # years of Insee's table


@lru_cache(maxsize=1)
def _life_expectancy() -> np.ndarray:
    """Years left at 60, mean of women and men, for 2026 to 2070: period rates of Insee's central
    projection (2026), deaths spread over the year."""
    tables = json.loads(
        (resources.files("france_2040") / "data" / "insee-demography.json").read_text("utf-8")
    )
    out = np.zeros(_LAST - _FIRST + 1)
    for sex in ("women", "men"):
        for i in range(out.size):
            q = np.asarray(tables[f"deaths_per_100000_{sex}"][str(_FIRST + i)][_AT:]) / 1e5
            out[i] += 0.5 * (0.5 + np.cumprod(1.0 - q).sum())
    return out


@lru_cache(maxsize=1)
def _highest_so_far() -> np.ndarray:
    """What the law follows: a fall in life expectancy never brings the age down."""
    return np.maximum.accumulate(_life_expectancy())


def life_expectancy_at_60(year: float | np.ndarray) -> np.ndarray:
    """Constant before 2026 and after 2070, for want of figures."""
    return np.interp(year, np.arange(_FIRST, _LAST + 1), _life_expectancy())


def years_added_for_generation(
    generation: float | np.ndarray, legal_age: float, share: float
) -> np.ndarray:
    """Years added to ``legal_age`` for each year of birth. The gain is measured between the years when
    the generation of 1969 and this one reach ``legal_age``."""
    g = np.maximum(np.asarray(generation, dtype=float), LAST_FIXED_GENERATION)
    years, highest = np.arange(_FIRST, _LAST + 1), _highest_so_far()
    start = np.interp(LAST_FIXED_GENERATION + legal_age, years, highest)
    return share * (np.interp(g + legal_age, years, highest) - start)


def years_added_in(year: float | np.ndarray, legal_age: float, share: float) -> np.ndarray:
    """Years added for the people who reach ``legal_age`` in ``year``."""
    return years_added_for_generation(np.asarray(year, dtype=float) - legal_age, legal_age, share)


def is_reform(levers: Mapping[str, float]) -> bool:
    """Whether a package changes anything."""
    return any(v != LEVER_BY_ID[k].default for k, v in levers.items())


def share_for(levers: Mapping[str, float], chosen: float | None) -> float:
    """Share of the gains that goes to work. ``chosen``: None = the standard rule for a reform, nothing
    without reform; 0 = switched off."""
    if chosen is None:
        return AGE_INDEX_STANDARD_SHARE if is_reform(levers) else 0.0
    if not 0.0 <= chosen <= 1.0:
        raise ValueError(f"age_indexation must be between 0 and 1, got {chosen!r}")
    return float(chosen)
