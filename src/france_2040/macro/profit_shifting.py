"""Corporate tax: profits that multinationals move abroad, or bring back, when the rate changes.

This is on top of the growth effect (macro/growth_effects.py), which counts less investment: here
the activity stays in France and only the declared profit moves. Same rule and values as
``budget_fr_sim_test`` (``comp.theta.is``, ``comp.is.asym_baisse``): the share of the yield lost is
proportional to the new rate, and a cut brings back only half of what an equal rise drives out.
"""

from __future__ import annotations

from france_2040.parameters import (
    IS_RATE_TODAY_PCT,
    PROFIT_RETURN_ASYMMETRY,
    PROFIT_SHIFTING_SHARE_AT_TODAY_RATE,
)


def profit_shifting_share(points: float, *, very_pessimistic: bool = False) -> float:
    """Share of the yield lost to a rise of ``points``, or recovered from a cut (points < 0).

    In the very pessimistic case no profit comes back after a cut: the bottom of the range.
    """
    rate_after = max(0.0, IS_RATE_TODAY_PCT + points)
    share = PROFIT_SHIFTING_SHARE_AT_TODAY_RATE * rate_after / IS_RATE_TODAY_PCT
    if points >= 0.0:
        return share
    return 0.0 if very_pessimistic else share * PROFIT_RETURN_ASYMMETRY
