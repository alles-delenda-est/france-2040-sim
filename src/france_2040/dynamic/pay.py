"""Pay near the minimum wage follows it; the rest grows a little faster, so that average pay is unchanged.

By law the minimum wage gets half of the gain in workers' real pay (``law.wage_rules``). If all pay grew at the
same pace, people paid at the minimum wage would leave it one after the other, and the reliefs on low pay
would melt away without any reason. Nobody's months of work are changed."""

from __future__ import annotations

import dataclasses
from collections.abc import Callable
from typing import TYPE_CHECKING

import numpy as np

from .parameters import FOLLOWS_MINIMUM_WAGE, SMIC_GROSS_YEAR_2025

if TYPE_CHECKING:
    from policyengine_fr.population import SyntheticFrancePopulation

PayGrowth = Callable[[object], np.ndarray]  # multiple of the minimum wage in 2026 -> growth since


def share_following(multiple: object) -> np.ndarray:
    """1: pay moves with the minimum wage; 0: not at all. Someone who earns less than a full-year minimum
    wage works few hours; their hourly pay is unknown, so all get the average share of such people."""
    x, y = zip(*FOLLOWS_MINIMUM_WAGE, strict=True)
    return np.interp(np.asarray(multiple, dtype=float), x, y)


def multiples(pop, growth: float) -> np.ndarray:
    """Pay of a full year, as a multiple of the minimum wage, before pay grew by ``growth``."""
    months = np.maximum(pop.mois_travailles.astype(float), 1.0)
    return pop.salaire_brut.astype(float) / growth * 12.0 / months / SMIC_GROSS_YEAR_2025


def follow_minimum_wage(
    law: SyntheticFrancePopulation, average: float, minimum: float
) -> PayGrowth:
    """``average``, ``minimum``: growth of average pay and of the minimum wage, in the law's units."""
    pop = law.pop
    wage = pop.salaire_brut.astype(float) * np.asarray(law.weights, dtype=float)[pop.ind_to_hh]
    low = float(np.sum(wage * share_following(multiples(pop, average))) / np.sum(wage))
    # low x minimum + (1 - low) x others = average
    others = (average - low * minimum) / (1.0 - low)
    return lambda multiple: others + (minimum - others) * share_following(multiple)


def spread_pay(pop, wage: PayGrowth, average: float):
    """The same persons, whose pay had grown by ``average`` for all, with the growth ``wage`` instead."""
    before = pop.salaire_brut
    after = before.astype(float) / average * wage(multiples(pop, average))
    return dataclasses.replace(pop, salaire_brut=after.astype(before.dtype))
