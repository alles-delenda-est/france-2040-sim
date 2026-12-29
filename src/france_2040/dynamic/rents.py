"""Rents: what tenants pay, what landlords receive, and how both react when more homes are built.

Living standard, as Insee defines it, does not take off rent: a fall in rents would only show as a loss
for landlords. Results are therefore also given after rent. Sources and limits: docs/RENTS.md.

[read] = the passage or table was read; [extract] = read in a search extract; [assumption] = no source."""

from __future__ import annotations

import numpy as np

from france_2040.config import START_YEAR
from france_2040.macro.growth_effects import GAIN_SIZE, size_index
from france_2040.parameters import HOUSING_FULL_INTENSITY_STARTS_PER_YEAR

# Rent, charges left out, share of tenants' income before housing benefit: private, social (Insee
# Première n° 2128, housing survey 2023-2024, figure 1) [read]
SHARE_OF_INCOME = (0.216, 0.192)
# How rent rises with income: 1 % more income, 0.3 % (private) and 0.4 % (social) more rent. Calculated from
# the housing cost ratios of the four quarters of tenants by income (Insee, 2022, 8242367) [extract]
RISES_WITH_INCOME = (0.3, 0.4)
# Fall in private rents, in %, for 1 % more homes. Friggit (2015) finds 1 to 2 % on French house prices
# [extract]; the two model values of Mense (Germany, JPE Macroeconomics, 0.44 and 0.79) mean 1.3 to 2.3 % on rents [extract]
RENT_FALL_PER_PCT_OF_HOMES = (1.0, 1.5, 2.0)
# Homes on 1 January 2025, millions (Cour des comptes, October 2026) [extract], and yearly growth without
# reform [assumption]
HOMES_2025_M = 38.4
HOMES_MORE_PER_YEAR_M = 0.3
YEARS_TO_BUILD = 2  # from start to moving in [assumption]
RAMP_YEARS = 4  # before the extra starts reach their full number, as for the other levers
# Private rents that go to people rather than companies (UNPI, April 2025, share of homes) [extract]
RENTS_TO_PEOPLE = 0.76


def extra_homes_m(intensity: float, year: int) -> float:
    """Homes finished by ``year`` thanks to the building lever, millions."""
    started = range(START_YEAR + 1, year - YEARS_TO_BUILD + 1)
    years = sum(min(1.0, (y - START_YEAR) / RAMP_YEARS) for y in started)
    return intensity * years * HOUSING_FULL_INTENSITY_STARTS_PER_YEAR / 1e6


def private_rent_change(intensity: float, year: int, band: str, very_pessimistic: bool) -> float:
    """Change of private rents against no reform, as a share (negative). Social rents are set by
    rule and do not move. No fall in the very pessimistic case, which counts no gain."""
    if very_pessimistic or intensity <= 0.0:
        return 0.0
    homes = HOMES_2025_M + HOMES_MORE_PER_YEAR_M * (year - 2025)
    fall = RENT_FALL_PER_PCT_OF_HOMES[size_index(GAIN_SIZE[band])]
    return max(-fall * extra_homes_m(intensity, year) / homes, -1.0)


def home_price_change(intensity: float, year: int, band: str, very_pessimistic: bool) -> float:
    """Change of the price of homes: the same as private rents. The French evidence (Friggit) is on prices."""
    return private_rent_change(intensity, year, band, very_pessimistic)


def rents_paid(income: np.ndarray, private: np.ndarray, social: np.ndarray, scales) -> np.ndarray:
    """Yearly rent of each household, 0 for owners. ``scales``: from ``rent_scales``. In later years the
    same rule applies to amounts net of the growth of pay, so rents keep their share of income."""
    out = np.zeros(income.size)
    for who, rise, scale in zip((private, social), RISES_WITH_INCOME, scales, strict=True):
        out[who] = scale * np.maximum(income[who], 1.0) ** rise
    # Nobody spends more than their income on rent alone; helped by parents or in debt, some do
    return np.minimum(out, np.maximum(income, 0.0))


def rent_scales(income, private, social, students, weights) -> tuple[float, float]:
    """Set in the base year so that tenants pay Insee's share of their income, students left out as in
    the survey."""
    out = []
    for who, rise, share in zip((private, social), RISES_WITH_INCOME, SHARE_OF_INCOME, strict=True):
        m = who & ~students
        x, w = np.maximum(income[m], 1.0), weights[m]
        out.append(share * float(np.sum(w * x)) / float(np.sum(w * x**rise)))
    return out[0], out[1]
