"""Sovereign risk premium presets: sourced slopes, no unsourced cap, like-for-like references."""

from __future__ import annotations

import pytest

from france_2040.config import RATE_STAR
from france_2040.macro.apu_e1_e12 import issuance_rate
from france_2040.macro.risk_premium import (
    DEFAULT_RISK_PREMIUM,
    RISK_PREMIUM_PRESETS,
    risk_premium,
)
from france_2040.panel.generator import build_synthetic_panel
from france_2040.simulator import (
    SimulationRequest,
    reference_key,
    reference_request_for,
    run_simulation,
)

REF = 1.157


def test_default_is_on_and_central():
    assert DEFAULT_RISK_PREMIUM == "centrale"


@pytest.mark.parametrize(
    ("preset", "bp_per_pt"), [("aucune", 0), ("faible", 2), ("centrale", 3), ("elevee", 6)]
)
def test_slopes_worked_example(preset, bp_per_pt):
    # 20 points of debt above today's ratio -> 20 x slope basis points
    assert risk_premium(REF + 0.20, REF, preset) == pytest.approx(bp_per_pt * 20 / 10_000)
    # Today's ratio: no premium, so today's issuance rate is unchanged under every preset
    assert issuance_rate(REF, preset=preset) == pytest.approx(RATE_STAR)


def test_no_cap_and_a_floor():
    # 200 points above today: 3 bp x 200 = 600 bp (the old +400 bp cap is gone)
    assert risk_premium(REF + 2.0, REF, "centrale") == pytest.approx(0.06)
    # Far below today's ratio the discount stops at -50 bp
    assert risk_premium(0.30, REF, "elevee") == pytest.approx(-0.005)
    with pytest.raises(ValueError):
        risk_premium(1.0, REF, "moderee")


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


def _floor(prem: str, levers=None) -> SimulationRequest:
    return SimulationRequest(
        levers=levers or {},
        financement={},
        band="prudent",
        ai_enabled=False,
        sigma_zero_floor=True,
        risk_premium=prem,
    )


def test_reference_carries_the_premium(panel):
    req = _floor("elevee", {"pension_mode": 1.0})
    assert reference_request_for(req).risk_premium == "elevee"
    assert reference_key(_floor("aucune")) != reference_key(_floor("centrale"))
    wrong_ref = run_simulation(reference_request_for(_floor("aucune")), panel=panel)
    with pytest.raises(ValueError):
        run_simulation(req, panel=panel, reference_result=wrong_ref)


def test_higher_premium_means_higher_status_quo_debt_and_flags_the_range(panel):
    debt = {}
    for prem in RISK_PREMIUM_PRESETS:
        rows = run_simulation(_floor(prem), panel=panel).apu_rows
        debt[prem] = rows[-1].debt_pct_gdp
        if prem == "aucune":
            assert all(r.risk_premium_bp == 0.0 for r in rows)
    assert debt["aucune"] < debt["faible"] < debt["centrale"] < debt["elevee"]
    elevee = run_simulation(_floor("elevee"), panel=panel).apu_rows
    assert max(r.risk_premium_bp for r in elevee) > 400  # uncapped
    assert any(r.debt_beyond_empirical_range for r in elevee)
