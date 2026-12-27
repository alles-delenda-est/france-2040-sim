"""Care homes: who enters one each year, and how many people live there.

The households described here are ordinary housing. Residents of care homes leave them and are only
counted: by sex and age, with their pensions and savings (``CareHomes``). Published shares of each
age living in a home give the chance of entering one. Service flats for the elderly
(« résidences autonomie ») are ordinary housing: they are left out, as policyengine-fr does.
Sources and checks: docs/HOUSEHOLD_POPULATION.md, "Care homes".
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import tables as T

FROM_AGE = 65
# Middle of the age groups 65-69 to 90-94; people of 95 and over are 97 on average
_AGES = np.array([67.0, 72.0, 77.0, 82.0, 87.0, 92.0, 97.0])
# Women, then men, end of 2023 (DREES, EHPA 2023 survey, « Caractéristiques des résidents »): share of
# the population in any home, % (table 1), residents of any home, and those in service flats
_IN_ANY_HOME = np.array(
    [
        [0.674, 1.257, 2.746, 6.280, 14.152, 27.997, 46.565],
        [0.855, 1.309, 2.171, 3.908, 8.275, 17.227, 32.667],
    ]
)
_RESIDENTS = np.array(
    [
        [13_980, 25_232, 41_643, 65_501, 120_222, 138_854, 84_896],
        [15_639, 22_330, 26_675, 29_224, 40_432, 35_488, 15_225],
    ]
)
_SERVICE_FLATS = np.array(
    [
        [3_633, 6_124, 8_378, 10_543, 15_841, 13_833, 5_108],
        [3_672, 4_914, 4_525, 3_907, 4_365, 3_056, 943],
    ]
)
SHARE_2023 = _IN_ANY_HOME / 100.0 * (1.0 - _SERVICE_FLATS / _RESIDENTS)
# Residents under 65 in the same homes: constant, and never part of the households described
UNDER_65 = 16_413.0

# Deaths of residents compared with everyone of the same sex and age. Our calculation: people who left
# for good in 2023, by age (table 19), 69 % of them by dying (tables 20 and 31), at the level that
# gives the 182,500 deaths of 2023; over Insee's rates. The 69 % is taken as the same at all ages.
_DEATHS_RATIO = np.array(
    [
        [21.8, 17.1, 12.8, 7.9, 4.3, 2.5, 1.6],
        [13.5, 12.0, 10.7, 8.0, 5.1, 3.1, 1.9],
    ]
)

# Share of each age living in a home, relative to the end of 2023: under 85, then 85 and over. Our
# calculation from DREES's LIVIA projections (December 2025; central population): its share of the
# 75-84 and of the 85 and over, less what comes from their ages alone (Insee, projections 2026).
# "central": dependency falls as in DREES's middle case; "low": its favourable case; "constant": today's
# shares by age for ever, above DREES's unfavourable case (0.87 and 0.90 in 2056).
_YEARS = (2023, 2026, 2030, 2040, 2050, 2056, 2070)
TRENDS: dict[str, tuple[tuple[float, ...], tuple[float, ...]]] = {
    "central": (
        (1.0, 0.988, 0.959, 0.902, 0.831, 0.790, 0.712),
        (1.0, 0.974, 0.954, 0.915, 0.873, 0.838, 0.781),
    ),
    "low": (
        (1.0, 0.977, 0.935, 0.845, 0.739, 0.679, 0.569),
        (1.0, 0.967, 0.938, 0.874, 0.808, 0.758, 0.678),
    ),
    "constant": ((1.0,) * 7, (1.0,) * 7),
}

# People with a partner against others of the same sex and age: number of residents per person, at 77, 82,
# 87 and 92. Our calculation: residents by family situation (table 2) over Insee's couples and others by
# age (census 2022, France portrait social 2025, sheet 22). Some lose their partner once in a home, so the
# chance of entering is a little less unequal than this.
_PARTNER_RATIO = (0.15, 0.23, 0.31, 0.42)
# Residents with a partner whose partner lives in the same home (table 2)
BOTH_ENTER = 0.28

_ALL_AGES = np.arange(111)


def share_in_homes(woman: bool, year: int, trend: str = "central") -> np.ndarray:
    """Share of the people of each age, 0 to 110, who live in a care home on 1 January."""
    level = np.exp(np.interp(_ALL_AGES, _AGES, np.log(SHARE_2023[0 if woman else 1])))
    young, old = (np.interp(year, _YEARS, x) for x in TRENDS[trend])
    return np.where(_ALL_AGES < FROM_AGE, 0.0, level * np.where(_ALL_AGES < 85, young, old))


def _before(woman: bool, year: int, trend: str) -> np.ndarray:
    """Share in homes a year earlier of those who reach each age. Before 65: as at 65, since the
    households described already leave out the few people in homes at that age."""
    share = share_in_homes(woman, year - 1, trend)
    before = np.concatenate([[0.0], share[:-1]])
    before[FROM_AGE] = share[FROM_AGE]
    return before


def death_rates_apart(
    everyone: np.ndarray, woman: bool, year: int, trend: str = "central"
) -> tuple[np.ndarray, np.ndarray]:
    """Insee's death rates by age split between ordinary households and care homes, whose residents
    die more often. ``year``: that of the 1 January that follows the deaths."""
    before = _before(woman, year, trend)
    ratio = np.interp(_ALL_AGES, _AGES, _DEATHS_RATIO[0 if woman else 1])
    homes = np.minimum(ratio * everyone, 0.9)
    homes = np.where(
        before > 0.0, np.minimum(homes, 0.9 * everyone / np.maximum(before, 1e-9)), 0.0
    )
    return (everyone - before * homes) / (1.0 - before), homes


def entry_chance(
    everyone: np.ndarray, woman: bool, year: int, trend: str = "central"
) -> np.ndarray:
    """Chance, by age, that someone who lives in an ordinary household enters a home for good: what
    keeps the share of each age in homes at its published level."""
    before, now = _before(woman, year, trend), share_in_homes(woman, year, trend)
    _, homes = death_rates_apart(everyone, woman, year, trend)
    stay = before * (1.0 - homes)
    return np.maximum(now * (1.0 - everyone) - stay, 0.0) / (1.0 - everyone - stay)


def partner_ratio(age: np.ndarray) -> np.ndarray:
    return np.interp(age, _AGES[2:6], _PARTNER_RATIO)


@dataclass
class CareHomes:
    """Residents, counted and not described: rows women and men, columns ages 0 to 110."""

    people: np.ndarray
    pension: np.ndarray  # EUR a year, total by sex and age
    savings: np.ndarray  # EUR, passed on at death
    trend: str = "central"
    entered: float = field(default=0.0)

    @classmethod
    def start(cls, year: int, households: np.ndarray, trend: str = "central") -> CareHomes:
        """Residents on 1 January. ``households``: people by sex and age in ordinary households,
        used for years without a published population."""
        people = np.zeros((2, 111))
        for i, woman in enumerate((True, False)):
            share = share_in_homes(woman, year, trend)
            if str(year) in T.INSEE["population_women"]:
                everyone = T.insee_population(year, woman)
                people[i, : everyone.size] = everyone * share[: everyone.size]
            else:
                people[i] = households[i] * share / (1.0 - share)
        return cls(people, np.zeros((2, 111)), np.zeros((2, 111)), trend)

    def one_year_later(self, death_rates: tuple[np.ndarray, np.ndarray]) -> tuple[float, float]:
        """Everyone is a year older and some die. Returns deaths and the savings they leave.
        ``death_rates``: of residents, women then men, by age reached."""
        out = []
        for name in ("people", "savings", "pension"):
            x = getattr(self, name)
            older = np.zeros_like(x)
            older[:, 1:] = x[:, :-1]
            older[:, -1] += x[:, -1]
            gone = older * np.stack(death_rates)
            setattr(self, name, older - gone)
            out.append(float(gone.sum()))
        self.entered = 0.0
        return out[0], out[1]

    def welcome(
        self,
        woman: np.ndarray,
        age: np.ndarray,
        weight: np.ndarray,
        pension: np.ndarray,
        savings: np.ndarray,
    ) -> None:
        where = (np.where(woman, 0, 1), np.minimum(age, 110))
        np.add.at(self.people, where, weight)
        np.add.at(self.pension, where, weight * pension)
        np.add.at(self.savings, where, weight * savings)
        self.entered += float(weight.sum())

    def summary(self) -> dict[str, float]:
        """For the yearly summary: policyengine-fr adds residents to national totals."""
        return {
            "residents_ehpa": float(self.people.sum()) + UNDER_65,
            "residents_ehpa_85_plus": float(self.people[:, 85:].sum()),
            "pensions_residents_eur": float(self.pension.sum()),
        }
