"""People without a partner die more often than those of the same sex and age who have one.

Calculated from Insee's deaths by legal marital status (table T71, 2019 and 2022) and population by way of living
(FR_T6BIS, 1 January 2019 and 2021), less the residents of care homes, whom the model describes apart. Deaths of
couples who are not married are counted at the rate of married people of the same age.

To calculate the ratios again: ``python -m france_2040.population.partner_deaths FOLDER`` with T71_2019.csv,
T71_2022.csv and FR_T6BIS.xlsx (addresses in ``SOURCES``). See docs/HOUSEHOLD_POPULATION.md.
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from . import care_homes as C
from . import tables as T

SOURCES = {
    "T71_2019.csv": "https://www.insee.fr/fr/statistiques/fichier/4770424/T71.csv",
    "T71_2022.csv": "https://www.insee.fr/fr/statistiques/fichier/7678718/T71.csv",
    "FR_T6BIS.xlsx": "https://www.insee.fr/fr/statistiques/fichier/8210070/FR_T6BIS.xlsx",
}
FROM_AGE = 40  # below, deaths are too few to matter here
AGES = ((40, 50), (50, 60), (60, 65), (65, 70), (70, 75), (75, 80), (80, 85), (85, 90))
_MIDDLE = np.array([(lo + hi) / 2 for lo, hi in AGES])
# Death rate without a partner over the rate with one: women, then men. Mean of the two years. At 80 and over
# the calculation gives women without a partner fewer deaths than the others (0.9, then 0.7), only
# because of the care-home residents taken out: no difference is assumed
WITHOUT_PARTNER = np.array(
    [
        [2.7, 2.6, 2.3, 1.9, 1.6, 1.2, 1.0, 1.0],
        [3.5, 3.3, 3.0, 2.6, 2.2, 1.7, 1.4, 1.1],
    ]
)


def ratio(woman: bool, age: np.ndarray) -> np.ndarray:
    """Death rate without a partner over the rate with one, by age."""
    x = np.interp(age, _MIDDLE, WITHOUT_PARTNER[0 if woman else 1])
    return np.where(np.asarray(age) < FROM_AGE, 1.0, x)


def chances(
    rate: np.ndarray,
    by_income: np.ndarray,
    w: np.ndarray,
    single: np.ndarray,
    twentieth: np.ndarray,
    r: np.ndarray,
) -> np.ndarray:
    """Chances of dying in one sex and age group. Three published facts hold at once: the number of deaths
    (``rate``), the share of each twentieth of living standards (``by_income``, relative to everyone) and the
    ratio ``r`` between people without and with a partner. Each gap is that observed, not one on top of the
    other: people alone are also poorer."""
    deaths = np.sum(w * rate)
    if deaths <= 0.0:
        return np.zeros_like(rate)
    # Relative to everyone, with the mean share of couples of the group: deaths of the group are Insee's
    # exactly, those of each age within it nearly
    paired = np.average(~single, weights=w)
    by_partner = np.where(single, r, 1.0) / (paired + (1.0 - paired) * r)

    def shared(p: np.ndarray, key: np.ndarray, n: int) -> np.ndarray:
        x = np.bincount(key, w * p, n)
        return x * deaths / x.sum()

    alone = single.astype(int)
    goal_partner = shared(rate * by_partner, alone, 2)
    goal_income = shared(rate * by_income, twentieth, 20)
    p = rate * by_income * by_partner
    for _ in range(20):
        for key, goal in ((twentieth, goal_income), (alone, goal_partner)):
            now = np.bincount(key, w * p, goal.size)
            p = p * (goal / np.where(now > 0.0, now, 1.0))[key]
    return p


def _deaths(file: Path) -> Counter:
    """By sex, legally married or not, and age reached in the year. Whole country."""
    out: Counter = Counter()
    with open(file, encoding="latin-1") as f:
        for r in csv.DictReader(f, delimiter=";"):
            r = {k.strip('"\ufeffï»¿'): v for k, v in r.items()}
            whole = r["CHAMP"] in ("FE", "F") and r["SEXE"] in "HF" and r["ETAMAT"] in "1234"
            if whole and r["AGE_ATTEINT"].isdigit():  # not "105 and over"
                out[r["SEXE"], r["ETAMAT"] == "2", int(r["AGE_ATTEINT"])] += int(r["NBDEC"])
    return out


def _people(file: Path, year: int) -> dict[tuple[str, int], np.ndarray]:
    """On 1 January, by sex and age: everyone, married, civil union, unmarried couple."""
    import openpyxl

    out = {}
    for row in openpyxl.load_workbook(file, data_only=True)[str(year)].iter_rows(values_only=True):
        x = [v for v in row if v is not None]
        if len(x) >= 17 and all(isinstance(v, (int, float)) for v in x[:17]):
            out["H", int(x[1])] = np.array(x[3:7], float)
            out["F", int(x[1])] = np.array(x[10:14], float)
    return out


def calculate(folder: Path) -> np.ndarray:
    """The ratios by year (2019, 2022), sex (women, men) and age group."""
    out = np.zeros((2, 2, len(AGES)))
    for y, (year, january) in enumerate(((2019, 2019), (2022, 2021))):
        dead = _deaths(folder / f"T71_{year}.csv")
        people = _people(folder / "FR_T6BIS.xlsx", january)
        for i, sex in enumerate("FH"):
            homes = C.share_in_homes(sex == "F", 2023)
            many = np.interp(np.arange(111), C._AGES, C._DEATHS_RATIO[i])
            for g, (lo, hi) in enumerate(AGES):
                x = np.zeros((2, 2))  # deaths and people, with and without a partner
                for a in range(lo, hi):
                    everyone, married, *others = people[sex, a - 1]
                    couple = married + sum(others)
                    d = dead[sex, True, a] * couple / married
                    d_all = dead[sex, True, a] + dead[sex, False, a]
                    # Residents of care homes, few of whom have a partner
                    odds = float(C.partner_ratio(np.array([a]))[0])
                    residents = everyone * homes[a - 1] / (odds * couple + everyone - couple)
                    r = np.array([odds * couple, everyone - couple]) * residents
                    rate = min(many[a] * d_all / everyone, 0.9)
                    x += [
                        np.array([d, d_all - d]) - rate * r,
                        np.array([couple, everyone - couple]) - r,
                    ]
                out[y, i, g] = (x[0, 1] / x[1, 1]) / (x[0, 0] / x[1, 0])
    return out


def with_partner(woman: bool, age: np.ndarray, share: np.ndarray, year: str = "2026") -> np.ndarray:
    """Death rate of people with a partner, when ``share`` of their age has one."""
    rate = np.asarray(T.INSEE[f"deaths_per_100000_{'women' if woman else 'men'}"][year]) / 1e5
    return rate[age] / (share + (1.0 - share) * ratio(woman, age))


if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True)
    print(calculate(Path(sys.argv[1])))
