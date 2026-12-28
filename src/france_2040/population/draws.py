"""Two ways of drawing at random that keep totals right when records have unequal weights."""

from __future__ import annotations

import numpy as np


def happens(p: np.ndarray, weight: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Which records an event of chance ``p`` falls on. Draws are spread evenly, so the number of
    events among records of similar weight is the expected one, give or take one: with 2,500
    records for 90 % of households, independent draws would make births jump by 8 % a year."""
    flat = np.clip(np.where(np.isfinite(p), p, 0.0), 0.0, 1.0).ravel()
    w = np.broadcast_to(weight if p.ndim == 1 else weight[:, None], p.shape).ravel()
    order = np.lexsort((rng.random(flat.size), w))
    cum = np.cumsum(flat[order]) + rng.random()
    out = np.zeros(flat.size, bool)
    out[order] = np.floor(cum) > np.floor(cum - flat[order])
    return out.reshape(p.shape)


def pair(w_men: np.ndarray, w_women: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Match two ordered lists of weighted people: row in each list and weight of every couple."""
    cm, cw = np.cumsum(w_men), np.cumsum(w_women)
    end = min(cm[-1], cw[-1])
    edges = np.unique(np.concatenate([cm[cm < end], cw[cw < end], [end]]))
    start = np.concatenate([[0.0], edges[:-1]])
    size = edges - start
    keep = size > 1e-9 * end
    mid = (start + 0.5 * size)[keep]
    return (
        np.searchsorted(cm, mid, side="right"),
        np.searchsorted(cw, mid, side="right"),
        size[keep],
    )
