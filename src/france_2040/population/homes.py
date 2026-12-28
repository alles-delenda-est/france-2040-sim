"""Who becomes a home owner in the year, and who enters or leaves social housing.

Owners by age and type of household keep their shares of the first year. Among all households, owners were 57.7 % in
2010, 57.6 % in 2015 and 57.5 % in 2023 (Insee), while the population aged and lived alone more often. Each year,
households buy until each age has its share again; nobody has to sell. Before 28 December 2026, tenants aged 25 to
59 bought at one assumed yearly rate: owners under 30 fell by almost half in eight years (docs/BACKTEST.md).

Social housing works the same way since 28 December 2026. Before, nobody ever entered it after leaving the parents'
home: 5.3 million households in 2026 became 2.2 million in 2056, with rising incomes.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .draws import happens
from .households import HOME_AGES, Population, home_type, rank

_MIDDLE = (22.0, 27.5, 35.0, 45.0, 55.0, 62.5, 67.5, 75.0, 85.0)  # of ``HOME_AGES``
_TYPES = 8  # those of ``tables.HOME_TYPES``, and unrelated adults
SMALL_GROUP = 50_000.0  # households; below, the share of the whole age group is used


# Social homes that change tenants in a year: 7.1 % in 2024 (Insee and SDES, register of social housing)
LEAVE_SOCIAL = 0.071
# New social tenants come from the poorer 70 % of private tenants, as in the first year
POORER = 0.7
# How much more often high incomes buy: power of their place among tenants. Set so that the incomes of
# owners and tenants stay about as far apart as in the first year. Buyers were picked by savings alone before:
# by 2040 the median income of private tenants gained 37 % on pay. It still gains 18 % (two draws)
BUYERS_BY_INCOME = 8


def _sums(group: np.ndarray, kind: np.ndarray, x: np.ndarray, n: int) -> np.ndarray:
    return np.bincount(group * _TYPES + kind, weights=x, minlength=n * _TYPES).reshape(n, _TYPES)


def _shared_out(place: np.ndarray, w: np.ndarray, number: float) -> np.ndarray:
    """Chances in proportion to ``place``, none above 1, that give ``number`` on average."""
    scale = 0.0
    for _ in range(30):
        chance = np.minimum(scale * place, 1.0)
        missing, free = number - np.sum(w * chance), chance < 1.0
        if missing <= 1e-6 * number or not free.any():
            break
        scale += missing / np.sum((w * place)[free])
    return np.minimum(scale * place, 1.0)


@dataclass(frozen=True)
class OwnerRates:
    """Share of owners at the middle of each age group, by type of household."""

    share: np.ndarray

    @classmethod
    def of(cls, pop: Population) -> OwnerRates:
        n = len(HOME_AGES)
        age = np.clip(np.searchsorted(HOME_AGES, pop.age_a, side="right") - 1, 0, None)
        kind = home_type(pop) % _TYPES
        everyone = _sums(age, kind, pop.weight, n)
        owners = _sums(age, kind, pop.weight * pop.owner, n)
        of_age = owners.sum(axis=1) / np.maximum(everyone.sum(axis=1), 1.0)
        share = owners / np.maximum(everyone, 1.0)
        rates = cls(np.where(everyone >= SMALL_GROUP, share, of_age[:, None]))
        # Points of the curve moved so that each age group has its share on average
        for _ in range(100):
            found = np.bincount(age, weights=pop.weight * rates.expected(pop), minlength=n)
            miss = of_age - found / np.maximum(everyone.sum(axis=1), 1.0)
            rates = cls(np.clip(rates.share + 0.5 * miss[:, None], 0.0, 1.0))
        return rates

    def expected(self, pop: Population) -> np.ndarray:
        """Share of owners among households of this age and type, without steps between age groups."""
        by_type = np.stack([np.interp(pop.age_a, _MIDDLE, s) for s in self.share.T])
        return by_type[home_type(pop) % _TYPES, np.arange(pop.n)]

    def buyers(self, pop: Population, rng: np.random.Generator) -> np.ndarray:
        """Which households buy: the owners missing at each age (five-year groups), among the types of
        household that lack some, above all those with a high income. Widows and widowers keep their home, so one
        type can have too many owners: the others then buy less."""
        age, kind, w = (
            np.clip(pop.age_a, 18, 89).astype(int) // 5 - 3,
            home_type(pop) % _TYPES,
            pop.weight,
        )
        gap = _sums(age, kind, w * (self.expected(pop) - pop.owner), 15)
        lacking = np.maximum(gap, 0.0)
        kept = np.maximum(gap.sum(axis=1), 0.0) / np.maximum(lacking.sum(axis=1), 1.0)
        chance = np.zeros(pop.n)
        for a, k in np.argwhere(lacking * kept[:, None] > 0.0):
            tenants = np.flatnonzero((age == a) & (kind == k) & ~pop.owner)
            if tenants.size:
                income = pop.income[tenants] / pop.uc[tenants]
                place = rank(income, w[tenants]) ** BUYERS_BY_INCOME
                chance[tenants] = _shared_out(place, w[tenants], lacking[a, k] * kept[a])
        return happens(chance, w, rng)


def _age_group(pop: Population) -> np.ndarray:
    return np.clip(np.searchsorted(HOME_AGES, pop.age_a, side="right") - 1, 0, None)


@dataclass(frozen=True)
class SocialRates:
    """Share of tenants in social housing in the first year, by age group and type of household."""

    share: np.ndarray

    @classmethod
    def of(cls, pop: Population) -> SocialRates:
        n, age, kind = len(HOME_AGES), _age_group(pop), home_type(pop) % _TYPES
        tenants = _sums(age, kind, pop.weight * ~pop.owner.astype(bool), n)
        social = _sums(age, kind, pop.weight * pop.social_tenant, n)
        of_age = social.sum(axis=1) / np.maximum(tenants.sum(axis=1), 1.0)
        share = social / np.maximum(tenants, 1.0)
        return cls(np.where(tenants >= SMALL_GROUP, share, of_age[:, None]))

    def move(self, pop: Population, rng: np.random.Generator) -> None:
        """One year of moves, in place: some social tenants leave, the better off more often, then private
        tenants with low incomes enter until each group has its share again. Nobody else has to leave."""
        n, age, kind, w = len(HOME_AGES), _age_group(pop), home_type(pop) % _TYPES, pop.weight
        tenant, income = ~pop.owner.astype(bool), pop.income / pop.uc
        pop.social_tenant[~tenant] = False
        inside = np.flatnonzero(pop.social_tenant)
        if inside.size:
            chance = np.zeros(pop.n)
            chance[inside] = 2.0 * LEAVE_SOCIAL * rank(income[inside], w[inside])
            pop.social_tenant[happens(chance, w, rng)] = False
        wanted = self.share * _sums(age, kind, w * tenant, n)
        lacking = np.maximum(wanted - _sums(age, kind, w * pop.social_tenant, n), 0.0)
        chance = np.zeros(pop.n)
        for a, k in np.argwhere(lacking > 0.0):
            group = np.flatnonzero((age == a) & (kind == k) & tenant & ~pop.social_tenant)
            if group.size:
                poorer = group[rank(income[group], w[group]) < POORER]
                chance[poorer] = min(lacking[a, k] / max(w[poorer].sum(), 1.0), 1.0)
        pop.social_tenant[happens(chance, w, rng)] = True
