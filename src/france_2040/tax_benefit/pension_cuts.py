"""Who loses pension income: the Équinoxe 2025 cuts and a later legal age, person by person.

The budget sets each measure's total. For Équinoxe 2025, DREES also gives the split between pension
brackets, because the panel has too many high pensions; the household panel gives only the split
between people inside a bracket. policyengine-fr then computes the income tax, CSG and
means-tested benefits that change with the lower pension (see ``policyengine_bridge``).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from france_2040.parameters import EQUINOXE_PENSIONS_BY_BRACKET_MD, REFERENCE_LEGAL_AGE

# Équinoxe 2025: share of the WHOLE gross pension withheld, by monthly pension (upper bound, rate).
# CapiModel, src/simulation-engine.js, equinoxeRate.
EQUINOXE_BRACKETS: tuple[tuple[float, float], ...] = (
    (1_800.0, 0.0),
    (2_000.0, 0.001),
    (2_500.0, 0.004),
    (3_000.0, 0.041),
    (4_000.0, 0.10),
    (float("inf"), 0.20),
)


def _bracket_of(monthly_pension: np.ndarray) -> np.ndarray:
    bounds = np.asarray([b for b, _ in EQUINOXE_BRACKETS[:-1]])
    return np.searchsorted(bounds, np.asarray(monthly_pension, dtype=float), side="left")


def equinoxe_rate(monthly_pension: np.ndarray) -> np.ndarray:
    """Share of a gross monthly pension withheld by the Équinoxe 2025 reform."""
    return np.asarray([r for _, r in EQUINOXE_BRACKETS])[_bracket_of(monthly_pension)]


def equinoxe_bracket_shares() -> np.ndarray:
    """Share of the Équinoxe 2025 saving that comes from each bracket: rate x pensions paid (DREES)."""
    saving = np.asarray([r for _, r in EQUINOXE_BRACKETS]) * EQUINOXE_PENSIONS_BY_BRACKET_MD
    return saving / saving.sum()


def legal_age_exposure(age: np.ndarray, legal_age: float) -> np.ndarray:
    """Share of the year of age [age, age + 1) that falls between the old and new legal ages."""
    lo, hi = sorted((REFERENCE_LEGAL_AGE, float(legal_age)))
    a = np.floor(np.asarray(age, dtype=float))
    return np.clip(np.minimum(a + 1.0, hi) - np.maximum(a, lo), 0.0, 1.0)


@dataclass(frozen=True)
class PensionLosses:
    """Yearly gross pension lost by each person, EUR (negative = gained)."""

    equinoxe: np.ndarray
    legal_age: np.ndarray
    # Budget total / total the rates give on the panel. Below 1: the panel has too many high
    # pensions, and cuts are reduced, bracket by bracket.
    equinoxe_scale: float
    # Average share of their pension lost by people between the two legal ages
    legal_age_share: float


def pension_losses(
    pension: np.ndarray,
    age: np.ndarray,
    weights: np.ndarray,
    *,
    equinoxe_total_md: float = 0.0,
    legal_age: float = REFERENCE_LEGAL_AGE,
    legal_age_total_md: float = 0.0,
) -> PensionLosses:
    """Split the budget totals (Md EUR a year, + = saving) between the people of the panel.

    Équinoxe 2025: each bracket gets its DREES share of the total, then each person loses in proportion
    to their pension. Read group averages, not individual cases. The legal-age saving falls on pensions paid between the two
    ages, in proportion: in reality a few people lose the whole pension of those years, so only
    group averages are meaningful. When ``legal_age < REFERENCE_LEGAL_AGE`` (negative
    ``legal_age_total_md``), the extra pension mass is likewise allocated over existing
    early-retiree pensions in the exposed age band (known limitation: the panel does not impute
    counterfactual pensions for still-active 62–63-year-olds).
    """
    if not (np.isfinite(equinoxe_total_md) and equinoxe_total_md >= 0.0):
        raise ValueError(f"equinoxe_total_md must be >= 0, got {equinoxe_total_md}")
    if not (np.isfinite(legal_age) and np.isfinite(legal_age_total_md)):
        raise ValueError("legal_age and legal_age_total_md must be finite")
    if legal_age_total_md * (legal_age - REFERENCE_LEGAL_AGE) < 0.0:
        raise ValueError("a later legal age saves money, an earlier one costs money")

    eq = np.zeros_like(pension, dtype=float)
    eq_scale = 0.0
    if equinoxe_total_md > 0.0:
        bracket = _bracket_of(pension / 12.0)
        raw = pension * equinoxe_rate(pension / 12.0)
        raw_md = (
            np.bincount(
                bracket.ravel(), weights=(weights * raw).ravel(), minlength=len(EQUINOXE_BRACKETS)
            )
            / 1e9
        )
        target_md = equinoxe_total_md * equinoxe_bracket_shares()
        if np.any((target_md > 0.0) & (raw_md <= 0.0)):
            raise ValueError(
                "an Équinoxe 2025 bracket has no pension in the panel to carry its cut"
            )
        scales = np.divide(target_md, raw_md, out=np.zeros_like(raw_md), where=raw_md > 0.0)
        eq_scale = equinoxe_total_md / float(raw_md.sum())
        eq = scales[bracket] * raw
    left = pension - eq
    if float(left.min(initial=0.0)) < 0.0:
        raise ValueError("the Équinoxe 2025 total exceeds the pensions it applies to")

    late = np.zeros_like(left)
    share = 0.0
    if legal_age_total_md != 0.0:
        exposed = left * legal_age_exposure(age, legal_age)
        exposed_md = float(np.sum(weights * exposed)) / 1e9
        if exposed_md <= 0.0 or legal_age_total_md > exposed_md:
            raise ValueError("the legal-age saving exceeds the pensions paid between the two ages")
        share = legal_age_total_md / exposed_md
        late = share * exposed
    return PensionLosses(eq, late, eq_scale, share)
