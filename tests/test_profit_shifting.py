"""Corporate tax: profits moved abroad by a rise, partly brought back by a cut.

Worked example, 2.6 bn per point (2025 euros): +5 points raise 13.0 bn, and 24 % (0.8 x the new 30 % rate) leaves
the country, 3.12 bn. -5 points cost 13.0 bn, and half of 16 % (0.8 x 20 %) comes back, 1.04 bn.
"""

from __future__ import annotations

import pytest

from france_2040.macro.profit_shifting import profit_shifting_share
from france_2040.macro.tax_financing import net_share
from france_2040.parameters import SHARED_YIELD_TO_2026 as UP
from france_2040.shared_assumptions import shared_assumptions
from france_2040.simulator import _estimate_lever_impacts_2026_md


def _flows(points, financement=None, *, very_pessimistic=False):
    static, tier2, _, _, _, fin = _estimate_lever_impacts_2026_md(
        {"is_impots_prod": points},
        financement or {},
        "central",
        sigma_zero_floor=very_pessimistic,
        cap_rate=1.0,
    )
    return static["is_impots_prod"], tier2["behavioural_erosion"], fin


@pytest.mark.parametrize(("points", "static", "shifted"), [(5.0, 13.0, -3.12), (-5.0, -13.0, 1.04)])
def test_worked_example(points, static, shifted):
    assert _flows(points)[:2] == pytest.approx((static * UP, shifted * UP))


def test_same_shares_as_budget_fr_sim_test():
    """That model publishes the share lost by +1 point and recovered by -1 point."""
    published = shared_assumptions()["pertes_long_terme"]["is"]
    assert profit_shifting_share(1.0) == pytest.approx(published["hausse"])
    assert profit_shifting_share(-1.0) == pytest.approx(published["baisse"])


def test_very_pessimistic_case_keeps_the_loss_and_drops_the_gain():
    assert _flows(-5.0, very_pessimistic=True)[1] == 0.0
    assert _flows(5.0, very_pessimistic=True)[1] == pytest.approx(-3.12 * UP)


def test_a_cut_costs_less_to_finance():
    """The VAT rise covers the cost left once some profits are back, and no more."""
    static, back, fin = _flows(-2.0, {"is_impots_prod": "tva"})
    assert back > 0.0
    assert fin["tva"] * net_share("tva") == pytest.approx(-static - back)
