"""40,000-household stratified allocation (income ladder + tiered wealth booster)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from france_2040.config import MIN_CELL_RECORDS, N_HOUSEHOLDS, N_SAMPLE


@dataclass(frozen=True)
class StratumSpec:
    code: str
    kind: str  # "income" or "wealth_booster"
    p_lo: float
    p_hi: float
    n_slices: int
    records_per_slice: int
    is_open_tail: bool = False

    @property
    def total_records(self) -> int:
        return self.n_slices * self.records_per_slice


# Adopted 40,000-household design (sampling_design_proposal.md §2.9)
ADOPTED_40K_STRATA: tuple[StratumSpec, ...] = (
    StratumSpec("I1", "income", 0.0, 0.90, 90, 260),
    StratumSpec("I2", "income", 0.90, 0.99, 9, 700),
    StratumSpec("I3", "income", 0.99, 0.999, 9, 450),
    StratumSpec("I4", "income", 0.999, 0.9999, 9, 200),
    StratumSpec("I5", "income", 0.9999, 0.99999, 9, 60),
    StratumSpec("I6", "income", 0.99999, 1.0, 1, 210, is_open_tail=True),
    StratumSpec("W1", "wealth_booster", 0.99, 0.999, 1, 2_000),
    StratumSpec("W2", "wealth_booster", 0.999, 0.9999, 1, 1_250),
    StratumSpec("W3", "wealth_booster", 0.9999, 1.0, 1, 450, is_open_tail=True),
)


def compute_kish_deff(weights: np.ndarray) -> tuple[float, float]:
    """Return ``(kish_deff, effective_sample_size)`` for design weights."""
    w = np.asarray(weights, dtype=np.float64)
    n = float(w.size)
    if n == 0 or w.sum() <= 0:
        return 1.0, 0.0
    deff = n * float(np.sum(w**2)) / float(np.sum(w) ** 2)
    return deff, n / deff


def bankier_power_allocation(
    stratum_pops: np.ndarray,
    stratum_stds: np.ndarray,
    total_n: int = N_SAMPLE,
    power_q: float = 0.5,
    min_per_stratum: int = MIN_CELL_RECORDS,
) -> np.ndarray:
    """Bankier (1988) / Bethel compromise allocation bounded by minimum cell size."""
    pops = np.asarray(stratum_pops, dtype=np.float64)
    stds = np.maximum(np.asarray(stratum_stds, dtype=np.float64), 1e-6)
    raw = (pops**power_q) * stds
    shares = raw / np.sum(raw)
    alloc = np.maximum(np.round(shares * total_n).astype(int), min_per_stratum)
    diff = int(total_n - np.sum(alloc))
    while diff != 0:
        idx = int(np.argmax(alloc)) if diff < 0 else int(np.argmax(shares))
        if diff < 0 and alloc[idx] <= min_per_stratum:
            break
        step = -1 if diff < 0 else 1
        alloc[idx] += step
        diff -= step
    return alloc


def build_40k_allocation(
    n_households: int = N_HOUSEHOLDS,
    non_overlap_top1_wealth_share: float = 0.83,
) -> dict[str, object]:
    """Return the adopted 40,000-record stratum table and summary Kish diagnostics."""
    total_records = sum(s.total_records for s in ADOPTED_40K_STRATA)
    if total_records != N_SAMPLE:
        raise ValueError(f"Expected {N_SAMPLE} records, got {total_records}")

    slice_weights: list[float] = []
    slice_counts: list[int] = []
    booster_mass = 0.01 * n_households * non_overlap_top1_wealth_share

    for spec in ADOPTED_40K_STRATA:
        if spec.kind == "income":
            mass = (spec.p_hi - spec.p_lo) * n_households
            if spec.p_lo >= 0.99 - 1e-12:
                # Top-1% wealth households with income >= P99 stay in I3..I6;
                # booster households below P99 come out of I1..I2 proportionally.
                pass
            else:
                mass -= booster_mass * ((spec.p_hi - spec.p_lo) / 0.99)
        else:
            # W1: 90% of top-1% non-income-top1%; W2: 9%; W3: 1%
            frac = (spec.p_hi - spec.p_lo) / 0.01
            mass = booster_mass * frac
        per_slice_pop = mass / spec.n_slices
        w_slice = per_slice_pop / spec.records_per_slice
        for _ in range(spec.n_slices):
            slice_weights.append(w_slice)
            slice_counts.append(spec.records_per_slice)

    expanded = np.concatenate(
        [np.full(cnt, w, dtype=np.float64) for cnt, w in zip(slice_counts, slice_weights)]
    )
    deff, n_eff = compute_kish_deff(expanded)
    return {
        "strata": ADOPTED_40K_STRATA,
        "total_records": total_records,
        "kish_deff": deff,
        "n_eff": n_eff,
        "min_weight": float(expanded.min()),
        "max_weight": float(expanded.max()),
    }
