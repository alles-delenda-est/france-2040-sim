"""Years left at 60, and years of retirement, by fifth of living standard (docs/AGE_INDEXATION.md).

Death rates are Insee's projection; each twentieth of living standards keeps today's ratio to the
average, as in the household population. Run: ``python tools/retirement_years_by_income.py``."""

from __future__ import annotations

import itertools

import numpy as np

from france_2040.macro.age_indexation import years_added_in
from france_2040.parameters import AGE_INDEX_STANDARD_SHARE
from france_2040.population.dynamics import _DEATH_GROUPS, _death_ratios, death_rates

FIFTHS = {"poorest": slice(0, 4), "middle": slice(8, 12), "richest": slice(16, 20)}


def years_left(women: bool, year: int) -> np.ndarray:
    """By twentieth, at 60. Within each age group, deaths add up to Insee's."""
    ages = np.arange(60, 111)
    q = death_rates(women, year)[ages]
    ratio = _death_ratios(women)[:, np.minimum(ages, 104)]
    bounds = [a for a in _DEATH_GROUPS if a >= 60] + [111]
    alive, left = np.ones(ratio.shape[0]), np.zeros(ratio.shape[0])
    for lo, hi in itertools.pairwise(bounds):
        k = 1.0
        for _ in range(30):  # the scale that gives the group's number of deaths
            now, wanted, found = alive.copy(), 0.0, 0.0
            for i in range(lo - 60, hi - 60):
                p = np.minimum(k * q[i] * ratio[:, i], 1.0)
                wanted, found = wanted + np.sum(now * q[i]), found + np.sum(now * p)
                now = now * (1.0 - p)
            k *= wanted / found
        for i in range(lo - 60, hi - 60):
            p = np.minimum(k * q[i] * ratio[:, i], 1.0)
            left += alive * (1.0 - 0.5 * p)
            alive = alive * (1.0 - p)
    return left


def main(legal_age: float = 65.0) -> None:
    for year in (2034, 2056):
        by_twentieth = 0.5 * (years_left(True, year) + years_left(False, year))
        reached = legal_age + float(years_added_in(year, legal_age, AGE_INDEX_STANDARD_SHARE))
        for name, part in FIFTHS.items():
            left = by_twentieth[part].mean()
            print(
                f"{year} {name:8s} left at 60: {left:.1f}  legal age {reached:.1f}  "
                f"retired: {left + 60 - reached:.1f} (fixed age: {left + 60 - legal_age:.1f})"
            )


if __name__ == "__main__":
    main()
