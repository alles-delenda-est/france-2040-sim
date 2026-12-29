"""Income groups with a fixed number of simulated households each, kept so over time.

A plain sample of 10,000 households holds ten of the richest 0.1 %. Here each income group has its
own number of records: the richer the group, the fewer real households each record stands for.

Over the years people change group. A record standing for 12,000 households that enters the top
0.1 % would swamp it. ``restratify`` therefore redraws a group when its weights become uneven:
heavy records are split into several copies (which then live different lives) and light ones are
drawn at random, their weight passed on. The number of households in each group does not change
and every total stays right on average.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise

import numpy as np

from france_2040.config import MIN_CELL_RECORDS


@dataclass(frozen=True)
class IncomeStratum:
    label: str
    p_lo: float
    p_hi: float
    n_records: int


# Decision of 26 December 2026: as precise at the top as 2,500 records in each of the first four
# groups, and clearly more precise on poverty and benefits (docs/HOUSEHOLD_POPULATION.md).
DEFAULT_STRATA: tuple[IncomeStratum, ...] = (
    IncomeStratum("90 % du bas", 0.0, 0.90, 6_000),
    IncomeStratum("9 % suivants", 0.90, 0.99, 2_000),
    IncomeStratum("0,9 % suivants", 0.99, 0.999, 1_000),
    IncomeStratum("0,09 % suivants", 0.999, 0.9999, 1_000),
    IncomeStratum("0,01 % du haut", 0.9999, 1.0, 500),
)


# Part of each group's records kept for households with a lot of property (the ``apart`` of ``restratify``).
# Most of those who pay the property wealth tax are outside the top 1 % by income, where one record
# stands for thousands of households: a few records would carry the whole tax. By amount of property: the 1 %
# with the most, the 0.1 %, the 0.01 % (2,300 tax units pay a fifth of the tax)
RECORDS_APART = (0.04, 0.03, 0.10)


def check_strata(strata: Sequence[IncomeStratum]) -> None:
    if not strata or strata[0].p_lo != 0.0 or strata[-1].p_hi != 1.0:
        raise ValueError("strata must cover 0 to 1")
    for a, b in pairwise(strata):
        if a.p_hi != b.p_lo:
            raise ValueError(f"gap or overlap between {a.label!r} and {b.label!r}")
    for s in strata:
        if s.p_hi <= s.p_lo or s.n_records < MIN_CELL_RECORDS:
            raise ValueError(f"stratum {s.label!r} is empty or below {MIN_CELL_RECORDS} records")


def rank(income: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Share of households below each household (its own weight counted half)."""
    order = np.argsort(income, kind="stable")
    out = np.empty(income.size, dtype=np.float64)
    out[order] = (np.cumsum(weights[order]) - 0.5 * weights[order]) / np.sum(weights)
    return out


def stratum_of(
    income: np.ndarray, weights: np.ndarray, strata: Sequence[IncomeStratum] = DEFAULT_STRATA
) -> np.ndarray:
    edges = np.array([s.p_lo for s in strata[1:]])
    return np.searchsorted(edges, rank(income, weights), side="right")


def kish_size(weights: np.ndarray) -> float:
    """Number of equally weighted records that would give the same precision."""
    return float(np.sum(weights) ** 2 / np.sum(weights**2)) if weights.size else 0.0


def draw(
    weights: np.ndarray, sort_key: np.ndarray, n: int, rng: np.random.Generator
) -> tuple[np.ndarray, float]:
    """``n`` records drawn in proportion to weight, evenly along ``sort_key``: rows, new weight."""
    order = np.argsort(sort_key, kind="stable")
    cum = np.cumsum(weights[order])
    step = cum[-1] / n
    picks = np.minimum((np.arange(n) + rng.random()) * step, cum[-1] * (1.0 - 1e-12))
    return order[np.searchsorted(cum, picks, side="right")], float(step)


def restratify(
    income: np.ndarray,
    weights: np.ndarray,
    sort_key: np.ndarray,
    rng: np.random.Generator,
    strata: Sequence[IncomeStratum] = DEFAULT_STRATA,
    *,
    min_efficiency: float = 0.7,
    force: bool = False,
    apart: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Rows to keep (repeated when split) and their weights. A group is left alone while it has
    80 to 125 % of its records and its weights are even enough. Households marked ``apart`` (1, 2 or
    3) get at least ``RECORDS_APART`` of the records of their group, with smaller weights, but none smaller than in
    the group with the smallest: totals do not change."""
    check_strata(strata)
    group = stratum_of(income, weights, strata)
    smallest = float(np.sum(weights)) * min((s.p_hi - s.p_lo) / s.n_records for s in strata)
    rows, new_w = [], []
    for g, s in enumerate(strata):
        idx = np.flatnonzero(group == g)
        if idx.size == 0:
            raise RuntimeError(f"no simulated household left in {s.label!r}")
        w = weights[idx]
        fine = 0.8 * s.n_records <= idx.size <= 1.25 * s.n_records
        if not force and fine and kish_size(w) >= min_efficiency * s.n_records:
            rows.append(idx)
            new_w.append(w)
            continue
        parts = [(idx, s.n_records)]
        if apart is not None and np.any(apart[idx] == 0):
            levels, left = [], s.n_records
            for level, at_least in enumerate(RECORDS_APART, start=1):
                inside = idx[apart[idx] == level]
                if inside.size:
                    total = float(weights[inside].sum())
                    n = max(
                        total / w.sum() * s.n_records,
                        min(at_least * s.n_records, total / smallest),
                    )
                    levels.append((inside, max(round(n), 1)))
                    left -= levels[-1][1]
            if left > 0:
                parts = [(idx[apart[idx] == 0], left), *levels]
        for part, n in parts:
            picked, step = draw(weights[part], sort_key[part], n, rng)
            rows.append(part[picked])
            new_w.append(np.full(n, step))
    return np.concatenate(rows), np.concatenate(new_w)


def strata_report(
    income: np.ndarray, weights: np.ndarray, strata: Sequence[IncomeStratum] = DEFAULT_STRATA
) -> list[dict[str, float | int | str]]:
    group = stratum_of(income, weights, strata)
    total = float(np.sum(weights * income))
    out: list[dict[str, float | int | str]] = []
    for g, s in enumerate(strata):
        m = group == g
        w = weights[m]
        out.append(
            {
                "groupe": s.label,
                "fiches": int(m.sum()),
                "fiches_efficaces": round(kish_size(w), 1),
                "menages": float(w.sum()),
                "menages_par_fiche": float(w.sum() / max(m.sum(), 1)),
                "seuil_eur": float(income[m].min()),
                "revenu_moyen_eur": float(np.sum(w * income[m]) / w.sum()),
                "part_revenu": float(np.sum(w * income[m]) / total),
            }
        )
    return out
