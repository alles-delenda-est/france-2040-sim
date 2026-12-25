"""Flat tax on capital income: a rise loses 35 % of its yield, a cut recovers half as much (17.5 %).

Worked example, 0.45 bn per point: +5 points raise 2.25 bn and lose 0.7875, so 1.46 net. -5 points cost
2.25 bn and bring back 0.39375, so 1.86 net.
"""

from __future__ import annotations

import pytest

from france_2040.macro.dividend_response import dividend_response_share
from france_2040.macro.tax_financing import net_share
from france_2040.presets import PRESETS
from france_2040.shared_assumptions import shared_assumptions
from france_2040.simulator import _estimate_lever_impacts_2026_md


def _flows(points, financement=None, *, very_pessimistic=False):
    static, tier2, _, _, _, fin = _estimate_lever_impacts_2026_md(
        {"pfu_delta": points},
        financement or {},
        "central",
        sigma_zero_floor=very_pessimistic,
        cap_rate=1.0,
    )
    return static["pfu_delta"], tier2["behavioural_erosion"], fin


@pytest.mark.parametrize(
    ("points", "net"), [(5.0, 1.4625), (-1.0, -0.37125), (-5.0, -1.85625), (-10.0, -3.7125)]
)
def test_worked_examples(points, net):
    static, reaction, _ = _flows(points)
    assert static + reaction == pytest.approx(net)


def test_same_shares_as_budget_fr_sim_test():
    published = shared_assumptions()["pertes_long_terme"]["pfu"]
    assert dividend_response_share(1.0) == pytest.approx(published["hausse"])
    assert dividend_response_share(-1.0) == pytest.approx(published["baisse"])


def test_very_pessimistic_case_keeps_the_loss_and_drops_the_gain():
    assert _flows(-5.0, very_pessimistic=True)[1] == 0.0
    assert _flows(5.0, very_pessimistic=True)[1] == pytest.approx(-0.7875)


def test_a_cut_costs_less_to_finance():
    """The VAT rise covers the cost left once more dividends are paid out, and no more."""
    static, back, fin = _flows(-2.0, {"pfu_delta": "tva"})
    assert back > 0.0
    assert fin["tva"] * net_share("tva") == pytest.approx(-static - back)


def test_no_published_package_uses_this_lever():
    """Said in the catalogue and the decision register: update both if this changes."""
    assert all(not p.levers.get("pfu_delta", 0.0) for p in PRESETS)
