"""How many people work at each age after the base year.

Two published things move the rates of the base year (2025 averages, ``tables.employment_pct``):
the share of each age in the labour force (Insee) and unemployment (COR, one figure per path).
Between 60 and 64 the age of retirement does the rest (``retirement``). Between 25 and 54 Insee
sees almost no change in the labour force, though the past ten years saw a rise: no path here
extends it. Sources and results: docs/HOUSEHOLD_POPULATION.md, "Work after 2026".
"""

from __future__ import annotations

import numpy as np

BASE_YEAR = 2025
# Share of each age group in the labour force, % (Insee, projections of the labour force 2022, file
# PPA-2022.xlsx, sheet « taux_activité »; 55-59 and 65-69: 2023 update, which counts the 2023 pension
# reform, file ECRT2023-E2.xlsx, figures 2b and 2d). The COR's June 2026 report applies the 2022
# rates to the population projected in 2026, then adds the pension reform and its suspension.
_YEARS = (2025, 2030, 2035, 2040, 2050, 2070)
_AGES = (15, 20, 25, 30, 35, 40, 45, 50, 55, 60)  # first age of each group
WOMEN = np.array(
    [
        [13.0, 60.6, 82.2, 82.3, 84.3, 85.6, 85.6, 82.7, 79.1],
        [12.9, 60.6, 82.2, 82.3, 84.3, 85.7, 85.6, 82.7, 80.3],
        [12.9, 60.6, 82.2, 82.3, 84.3, 85.7, 85.6, 82.8, 81.0],
        [12.8, 60.6, 82.2, 82.3, 84.3, 85.7, 85.6, 82.8, 81.4],
        [12.8, 60.6, 82.2, 82.3, 84.3, 85.7, 85.6, 82.8, 81.4],
        [12.8, 60.6, 82.2, 82.3, 84.3, 85.7, 85.6, 82.8, 81.6],
    ]
)
MEN = np.array(
    [
        [19.1, 69.8, 90.0, 92.4, 93.9, 94.2, 92.0, 90.2, 82.9],
        [19.0, 69.8, 90.0, 92.2, 93.8, 94.2, 91.9, 90.2, 83.4],
        [19.0, 69.8, 90.0, 92.1, 93.8, 94.1, 91.8, 90.3, 83.4],
        [19.0, 69.8, 90.0, 92.1, 93.8, 94.1, 91.8, 90.3, 83.4],
        [19.0, 69.8, 90.0, 92.0, 93.8, 94.1, 91.8, 90.3, 83.4],
        [19.0, 69.8, 90.0, 92.0, 93.8, 94.1, 91.8, 90.3, 83.7],
    ]
)
# 65-69, both sexes
OLD = np.array([10.3, 11.8, 15.0, 15.7, 16.9, 17.8])

# Unemployment, % of the labour force. 2025: Insee. 2027 and 2029: the forecasts used by the no-reform
# accounts (shared file, ``emploi.prev``). From 2040: COR, June 2026, reference scenario and its two
# variants (chapter 1, "taux de chômage"). In between, straight lines.
UNEMPLOYMENT_YEARS = (2025, 2027, 2029, 2040)
UNEMPLOYMENT = {
    "central": (7.7, 8.4, 8.0, 7.0),
    "low": (7.7, 8.4, 8.0, 10.0),  # low employment
    "high": (7.7, 8.4, 8.0, 5.0),
}


def unemployment(year: int, path: str = "central") -> float:
    return float(np.interp(year, UNEMPLOYMENT_YEARS, UNEMPLOYMENT[path]))


def jobseekers_ratio(year: int, path: str = "central") -> float:
    """Number of jobseekers at each age, relative to the base year."""
    return unemployment(year, path) / UNEMPLOYMENT["central"][0]


def labour_force_change(year: int, age: np.ndarray, woman: np.ndarray) -> np.ndarray:
    """Change since the base year in the share of an age that works or looks for work, 0 to 1.
    None from 60, where it comes from the age of retirement."""
    group = np.clip(np.searchsorted(_AGES, age, side="right") - 1, 0, len(_AGES) - 1)
    out = np.zeros(np.shape(age))
    for table, sex in ((WOMEN, woman), (MEN, ~woman)):
        now = np.array([np.interp(year, _YEARS, column) for column in table.T])
        change = np.append((now - table[0]) / 100.0, 0.0)
        out = np.where(sex, change[group], out)
    return out


def old_workers_ratio(year: int) -> float:
    """Share of people of 65 and over at work, relative to the base year."""
    return float(np.interp(year, _YEARS, OLD) / OLD[0])
