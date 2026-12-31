"""Yearly chances of leaving one's parents, forming a couple, separating and sharing a home.

Separations come from Insee's panel. The other chances are calculated from two censuses, 2010 and 2015: people
aged 20-24 in 2010 are those aged 25-29 in 2015, so the change in where they live gives the
yearly chances. Nothing here looks at a later year: 2023 and Insee's projections are tests
(docs/HOUSEHOLD_POPULATION.md).
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from . import partner_deaths as M
from . import tables as T

# Share of people in a couple who separate in the year, by age (Insee Flash Île-de-France n° 102, 2025,
# complementary figure 1: panel 2014-2020, Île-de-France, 2.7 % overall). For France as a whole:
# 425,000 separations a year in 2011-2014 (Costemalle, Insee, France portrait social 2017), 2.6 %.
# From 60 that panel gives 1.4 then 1.0 %, seven times the divorces: in 2014, 8,606 women and 13,677 men of 60 and
# over (Insee, T28), 0.2 % of the 9.6 million who lived with a partner. Couples who are not married, some 7 % at
# that age, are assumed to separate at 4 % a year: 0.5 % in all, less at 75 and over [calculated]. In a panel of
# tax returns, a partner who goes into a care home also counts as a separation; here care homes are apart
SEPARATE = ((18, 30, 40, 50, 60, 75), np.array([0.083, 0.038, 0.028, 0.025, 0.005, 0.003]))
# Couples with a child under 18 against others of the same age. Set so that half of separations are
# theirs, as published: 44 % of separations of unmarried couples, 68 % of divorces, 41 % of civil unions
# ended, that is 51 % in all, 2011-2014 (Costemalle, 2017, figure 8; the total is our calculation). It was 1.6
# while too many couples separated after 60
SEPARATE_WITH_MINORS = 0.9
# People who share a home without being a couple, or are hosted by a family, stop doing so in the year, by age
# (those of ``SEPARATE``). Assumed: six times the panel's separations, as it gives them after 60 too
STOP_SHARING = 6.0 * np.array([0.083, 0.038, 0.028, 0.025, 0.014, 0.010])
# Chance that a parent without a partner forms a couple, relative to people of the same sex and age who have no
# child at home. In a couple again after separating at 35-49: six years later 30 % of mothers for 36 % of other
# women, 50 % of fathers for 52 % of other men; eight years later 33 % of mothers for 43 % (Insee, Femmes et
# hommes, l'égalité en question, 2017, sheet 1.2; survey Épic 2013-2014). At a constant yearly chance, mothers
# have 0.80 then 0.71 of that of the others, and fathers 0.94
PARENTS_UNION = {"mothers": 0.75, "fathers": 0.94}

# Of the adults that the census finds living with others outside a family, those in a household without
# any family (2023: 535,000 households of two or more in table MEN5, 1.6 million adults in MEN7). The others
# are hosted by a family and are not described
SHARERS_DESCRIBED = 0.67

# How these chances move with time. Multiples of leaving home and of forming a couple that turn each census into
# the next, same method: 2006 to 2010, 1.08 and 1.08; 2010 to 2015, 1 and 1; 2015 to 2023, 0.93 and 0.90. That is
# a fall of 1.35 and 1.6 % a year (checked by a test).
MIDDLE_YEAR = 2012.5  # of the censuses that give the level
LEAVE_FALL, LEAVE_FALL_UNTIL = 0.0135, 2019.0  # then constant: nothing says how it goes on
UNION_FALL, LAST_CENSUS = 0.016, 2023.0
# After the last census, couples go on forming less and less often, more slowly than before: decided by
# Patrick on 30 December 2026. Half the pace is our reading of it. Share of the past pace:
UNION_PATHS = {"central": 0.5, "constant": 0.0, "past_pace": 1.0}
# People of 70 and over who form a couple, relative to those of 60 to 69: at 70-79, then later. The censuses
# used above stop at 69. Among people without a partner, women of 70 do so nearly five times less often than
# those of 50, and men more than twice less often (Solaz, Population & Sociétés n° 586, Ined, 2021, tax data of
# 2017). At a constant pace that is 0.45 and 0.67 in ten years, and the square of it in twenty [calculated]
UNION_LATE = {"women": (0.45, 0.20), "men": (0.67, 0.45)}

LEAVE_AGES = (18, 20, 25, 30, 35, 45)
UNION_AGES = (18, 25, 30, 35, 40, 50, 60)
SHARE_AGES = (18, 25, 40, 65)
_FIRST, _LAST = 10, 69
_AGES = np.arange(_FIRST, _LAST + 1)


def _group(age: np.ndarray, starts: tuple[int, ...]) -> np.ndarray:
    return np.clip(np.searchsorted(starts, age, side="right") - 1, 0, len(starts) - 1)


def _shares(year: int, people: str = "people") -> np.ndarray:
    """Child, in a couple, alone or single parent, with others: shares by five-year age group from 15.
    ``people``: or "women", "men"."""
    x = {k: np.asarray(v, dtype=float) for k, v in T.INSEE[f"{people}_{year}_by_place"].items()}
    y = np.stack([x["child"], x["couple"], x["alone"] + x["single_parent"], x["other"]])
    return y / y.sum(axis=0)


# At 15 to 17, nearly everyone lives with a parent: child, in a couple, alone, with others. Assumed; the
# census groups them with those of 18 and 19, who are often students living on their own
_UNDER_18 = np.array([0.965, 0.0, 0.010, 0.025])


def _by_single_age(shares: np.ndarray) -> np.ndarray:
    """A curve by single year of age, with the same mean as the census in each group."""
    middle = np.array([17.0, 18.5, *range(22, 72, 5)])
    nodes, goal = shares[:, :11].copy(), shares[:, :11]
    for _ in range(300):
        x = np.stack(
            [np.interp(_AGES, middle, [u, *n]) for u, n in zip(_UNDER_18, nodes, strict=True)]
        )
        nodes += 0.5 * (goal - x.reshape(4, 12, 5).mean(axis=2)[:, 1:])
    x = np.clip(x, 0.0, 1.0)
    return x / x.sum(axis=0)


# Weights of women and men in each group for which chances are calculated
_SEXES = {"people": (0.5, 0.5), "women": (1.0, 0.0), "men": (0.0, 1.0)}


def _widowed(age: np.ndarray, in_couple: np.ndarray, people: str = "people") -> np.ndarray:
    """Chance of losing one's partner: a man two years older, a woman two years younger. ``in_couple``:
    share of people of each age who have a partner; they die less often than others."""
    women, men = _SEXES[people]
    husband = M.with_partner(False, age + 2, in_couple)
    return women * husband + men * M.with_partner(True, age - 2, in_couple)


def _survive(
    age: np.ndarray, in_couple: np.ndarray, people: str = "people"
) -> tuple[np.ndarray, np.ndarray]:
    """Chance of being alive a year later with a partner, and without."""
    together, without = 1.0, 1.0
    for woman, part in zip((True, False), _SEXES[people]):
        rate = M.with_partner(woman, age, in_couple)
        together = together - part * rate
        without = without - part * rate * M.ratio(woman, age)
    return together, without


def _next_year(
    x: np.ndarray,
    age: np.ndarray,
    leave: np.ndarray,
    union: np.ndarray,
    share: np.ndarray,
    people: str = "people",
) -> np.ndarray:
    """Where people (child, in a couple, alone, with others) live at ``age``, from the year before."""
    child, couple, single, other = x
    adult = age >= 18
    gone = child * leave[_group(age, LEAVE_AGES)] * adult
    apart = SEPARATE[1][_group(age, SEPARATE[0])]
    lost = couple * np.minimum(apart + _widowed(age, couple, people), 1.0) * adult
    stop = other * np.minimum(STOP_SHARING[_group(age, SEPARATE[0])], 0.9) * adult
    free = single + gone + lost + stop
    new_couple = free * union[_group(age, UNION_AGES)] * adult
    new_share = (free - new_couple) * share[_group(age, SHARE_AGES)] * adult
    child, couple = child - gone, couple - lost + new_couple
    other, single = other - stop + new_share, free - new_couple - new_share
    # Shares are those of people still alive
    together, without = _survive(age, couple, people)
    x = np.stack([child * without, couple * together, single * without, other * without])
    return x / x.sum(axis=0)


def _five_years(rates: np.ndarray, x: np.ndarray, people: str = "people") -> np.ndarray:
    """Shares five years later of people who are 10 to 64 at the start, by five-year group."""
    chances = np.split(rates, np.cumsum([len(LEAVE_AGES), len(UNION_AGES)]))
    x = x[:, : _LAST + 1 - 5 - _FIRST]
    age = _AGES[: x.shape[1]]
    for _ in range(5):
        age = age + 1
        x = _next_year(x, age, *chances, people)
    return x.reshape(4, -1, 5).mean(axis=2)


@lru_cache(maxsize=3)
def yearly_chances(people: str = "people") -> dict[str, np.ndarray]:
    """``leave``, ``union`` and ``share`` by age group: the chances that turn the census of 2010 into
    that of 2015, closest in the least-squares sense (17 chances, 33 figures). For everyone, "women" or "men"."""
    x, goal = _by_single_age(_shares(2010, people)), _shares(2015, people)[:, :11]
    sizes = [len(LEAVE_AGES), len(UNION_AGES), len(SHARE_AGES)]
    z = np.log(np.repeat([0.15, 0.12, 0.03], sizes))

    def gap(z: np.ndarray) -> np.ndarray:
        # Weak pull towards the neighbouring age group, for groups that the data hardly tell apart
        smooth = np.concatenate([np.diff(p) for p in np.split(z, np.cumsum(sizes)[:-1])])
        miss = (_five_years(np.exp(z), x, people) - goal)[[0, 1, 3]].ravel()
        return np.concatenate([miss, 2e-3 * smooth])

    damping, g = 1e-3, gap(z)
    for _ in range(60):
        jac = np.stack([(gap(z + 1e-5 * e) - g) / 1e-5 for e in np.eye(z.size)], axis=1)
        step = np.linalg.solve(jac.T @ jac + damping * np.eye(z.size), jac.T @ g)
        trial = np.clip(z - np.clip(step, -0.3, 0.3), np.log(5e-4), np.log(0.6))
        after = gap(trial)
        if after @ after < g @ g:
            z, g, damping = trial, after, damping / 3.0
        else:
            damping *= 5.0
    return dict(zip(("leave", "union", "share"), np.split(np.exp(z), np.cumsum(sizes)[:-1])))


def leave_trend(year: float) -> float:
    return float(np.exp(-LEAVE_FALL * (min(year, LEAVE_FALL_UNTIL) - MIDDLE_YEAR)))


def union_trend(year: float, path: str = "central") -> float:
    past = UNION_FALL * (min(year, LAST_CENSUS) - MIDDLE_YEAR)
    later = UNION_FALL * UNION_PATHS[path] * max(year - LAST_CENSUS, 0.0)
    return float(np.exp(-past - later))


def _by_sex(name: str, woman: np.ndarray, group: np.ndarray) -> np.ndarray:
    women, men = (yearly_chances(x)[name][group] for x in ("women", "men"))
    return np.where(woman, women, men)


def union_chance(
    age: np.ndarray, woman: np.ndarray, year: float, path: str = "central"
) -> np.ndarray:
    """Yearly chance that someone without a partner forms a couple."""
    women, men = (
        np.select([age >= 80, age >= 70], [late[1], late[0]], 1.0)
        for late in (UNION_LATE["women"], UNION_LATE["men"])
    )
    late = np.where(woman, women, men)
    return _by_sex("union", woman, _group(age, UNION_AGES)) * late * union_trend(year, path)


def share_chance(age: np.ndarray, woman: np.ndarray) -> np.ndarray:
    """Yearly chance that someone alone starts sharing a home without being a couple."""
    return _by_sex("share", woman, _group(age, SHARE_AGES))


@lru_cache(maxsize=1)
def _daughters() -> tuple[np.ndarray, np.ndarray]:
    """Share of women among those who live with a parent, and among those who leave, from age 10."""
    child = [_by_single_age(_shares(2015, x))[0] for x in ("women", "men")]
    gone = [
        c * yearly_chances(x)["leave"][_group(_AGES, LEAVE_AGES)]
        for c, x in zip(child, ("women", "men"))
    ]
    stay = child[0] / np.maximum(child[0] + child[1], 1e-9)
    return stay, gone[0] / np.maximum(gone[0] + gone[1], 1e-9)


def is_daughter(age: np.ndarray, rng: np.random.Generator, *, leaves: bool) -> np.ndarray:
    """Sex of adult children, drawn when they leave or take over the home: daughters leave earlier."""
    share = _daughters()[1 if leaves else 0]
    at = np.clip(age, _FIRST, 59).astype(int) - _FIRST
    return rng.random(age.size) < share[at]


def parents_union(woman: np.ndarray) -> np.ndarray:
    """Chance of forming a couple for a single parent, relative to others of the same sex and age."""
    return np.where(woman, PARENTS_UNION["mothers"], PARENTS_UNION["fathers"])
