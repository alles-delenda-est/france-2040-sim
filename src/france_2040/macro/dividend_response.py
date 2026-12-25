"""Flat tax on capital income: dividends paid out, or held back, when the rate changes.

Same rule and values as ``budget_fr_sim_test`` (``comp.theta.pfu``, ``comp.pfu.asym_baisse``): a rise
loses 35 % of its yield, a cut recovers half as much, 17.5 % of its cost.
"""

from __future__ import annotations

from france_2040.parameters import PFU_BEHAVIOURAL_EROSION_SHARE, PFU_CUT_ASYMMETRY


def dividend_response_share(points: float, *, very_pessimistic: bool = False) -> float:
    """Share of the yield lost to a rise of ``points``, or recovered from a cut (points < 0).

    In the very pessimistic case a cut brings nothing back: the bottom of the range.
    """
    if points >= 0.0:
        return PFU_BEHAVIOURAL_EROSION_SHARE
    return 0.0 if very_pessimistic else PFU_BEHAVIOURAL_EROSION_SHARE * PFU_CUT_ASYMMETRY
