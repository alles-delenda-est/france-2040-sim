"""VAT in the household table: what households pay, and the indexation that gives part of it back.

A VAT rise raises prices. Pensions and benefits that follow prices then rise too, a year later.
The public accounts book that cost (``VAT_INDEXATION_CLAWBACK_SHARE``); here it is income for
the households that receive it. Both totals come from the budget; the panel gives the split.
"""

from __future__ import annotations

import numpy as np

from france_2040.parameters import (
    VAT_HOUSEHOLD_SHARE,
    VAT_INDEXATION_CLAWBACK_SHARE,
    VAT_INDEXATION_PENSION_SHARE,
    VAT_PUBLIC_BODIES_SHARE,
    YIELD_TVA_NORMAL_MD_PER_PT,
)

# The budget yield already excludes the VAT paid by public bodies, but the 65.1 % is a share of
# all VAT: it has to be expressed on the same basis as the yield.
HOUSEHOLD_SHARE_OF_VAT_YIELD: float = VAT_HOUSEHOLD_SHARE / (1.0 - VAT_PUBLIC_BODIES_SHARE)


def vat_paid_total_md(vat_points: float) -> float:
    """VAT paid by all households for a change in the standard rate, Md EUR a year."""
    return HOUSEHOLD_SHARE_OF_VAT_YIELD * YIELD_TVA_NORMAL_MD_PER_PT * vat_points


def indexation_total_md(vat_points: float) -> float:
    """Extra pensions and benefits once they have followed prices, Md EUR a year."""
    return VAT_INDEXATION_CLAWBACK_SHARE * YIELD_TVA_NORMAL_MD_PER_PT * vat_points


def indexation_gain(
    pension: np.ndarray, benefits: np.ndarray, weights: np.ndarray, *, vat_points: float
) -> np.ndarray:
    """Extra yearly income of each household, EUR, in proportion to its pensions and to its
    other benefits that follow prices. Gross: the tax due on higher pensions is not deducted,
    as in the public accounts, where it roughly cancels out with tax brackets that follow prices.
    """
    total_eur = 1e9 * indexation_total_md(vat_points)
    if total_eur == 0.0:
        return np.zeros_like(np.asarray(pension, dtype=float))
    gain = np.zeros_like(np.asarray(pension, dtype=float))
    for name, amount, share in (
        ("pension", pension, VAT_INDEXATION_PENSION_SHARE),
        ("benefit", benefits, 1.0 - VAT_INDEXATION_PENSION_SHARE),
    ):
        mass = float(np.sum(weights * amount))
        if not mass > 0.0:
            raise ValueError(f"no {name} in the panel to carry the indexation")
        gain += share * total_eur * np.asarray(amount, dtype=float) / mass
    return gain
