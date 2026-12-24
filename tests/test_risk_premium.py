"""Risk premium, and the point where lenders stop (docs/RISK_PREMIUM.md)."""

from __future__ import annotations

import pytest

from france_2040.config import RATE_STAR
from france_2040.macro.apu_e1_e12 import issuance_rate
from france_2040.macro.risk_premium import (
    DEFAULT_RISK_PREMIUM,
    RISK_PREMIUM_PRESETS,
    can_be_credited,
    risk_premium,
)
from france_2040.panel.generator import build_synthetic_panel
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import (
    SimulationRequest,
    reference_key,
    reference_request_for,
    run_simulation,
)


def test_default_is_on_and_central():
    assert DEFAULT_RISK_PREMIUM == "centrale"


@pytest.mark.parametrize(
    ("preset", "bp_per_pt"), [("aucune", 0), ("faible", 2), ("centrale", 3), ("elevee", 6)]
)
def test_slopes_worked_example(preset, bp_per_pt):
    # Debt at 139 % of GDP, 20 points above the start of the premium: 20 x slope basis points
    assert risk_premium(1.39, preset) == pytest.approx(bp_per_pt * 20 / 10_000)
    assert issuance_rate(1.39, preset) == pytest.approx(RATE_STAR + bp_per_pt * 20 / 10_000)
    # Nothing up to 119 %, and never a discount
    assert risk_premium(1.19, preset) == risk_premium(0.30, preset) == 0.0


def test_the_total_rate_stops_at_fifteen_percent():
    # 319 % of GDP: 3 bp x 200 = 6 points, not capped
    assert issuance_rate(3.19, "centrale") == pytest.approx(0.04 + 0.06)
    assert issuance_rate(6.0, "elevee") == pytest.approx(0.15)
    with pytest.raises(ValueError):
        risk_premium(1.0, "moderee")


def test_panic_worked_example():
    """Above 150 % of GDP, 0.25 point per point: 2.5 points at 160 %. Never below the usual premium:
    at 151 % that is 32 x 0.03 = 0.96 point, more than 0.25."""
    assert risk_premium(1.60, "panique") == pytest.approx(0.025)
    assert risk_premium(1.51, "panique") == pytest.approx(0.0096)
    assert risk_premium(1.40, "panique") == risk_premium(1.40, "centrale")


def test_a_credible_reform_pays_a_third_of_the_premium_while_debt_does_not_rise():
    assert risk_premium(1.39, "centrale", credited=True) == pytest.approx(0.0020)
    assert risk_premium(1.70, "panique", credited=True) == pytest.approx(0.05 * 20 / 100)
    assert risk_premium(1.39, "aucune", credited=True) == 0.0
    assert can_be_credited(1.40, 1.41) and can_be_credited(1.40, 1.40)
    assert not can_be_credited(1.41, 1.40)  # debt rose last year
    assert not can_be_credited(2.01, 2.05)  # too high for lenders to give credit
    assert not can_be_credited(1.18, None)  # first year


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


def test_higher_premium_brings_the_restructuring_forward(panel):
    results = {p: run_simulation(_floor(p), panel=panel) for p in RISK_PREMIUM_PRESETS}
    assert all(r.risk_premium_bp == 0.0 for r in results["aucune"].apu_rows)
    years = {p: r.restructuring.year for p, r in results.items()}
    assert years == {
        "aucune": 2055,
        "faible": 2051,
        "centrale": 2049,
        "elevee": 2047,
        "panique": 2044,
    }
    assert {r.restructuring_if_panic.year for r in results.values()} == {2044}
    usual = results["centrale"]
    assert (usual.restructuring.cause, usual.restructuring_if_panic.cause) == ("dette", "taux")
    assert usual.restructuring.debt_pct_gdp > 250.0
    assert usual.restructuring_if_panic.rate_pct >= 14.5
    assert not usual.is_solvent_2056
    assert any(r.debt_beyond_empirical_range for r in usual.apu_rows)


def test_debt_and_interest_worked_example(panel):
    """Without reform, billion euros, by hand:
    | step                    | 2026                                    | 2027                                    |
    | debt, start of the year | 3,460.1 (3,306.1 a year before)         | 3,629.4                                 |
    | share at the new rate   | 1/8.45 + 154.0/3,460.1 = 16.3 %         | 1/8.45 + 169.3/3,629.4 = 16.5 %         |
    | rate on the whole debt  | 1.90 x 83.7 % + 4.0 x 16.3 % = 2.24 %   | 2.24 x 83.5 % + 4.0 x 16.5 % = 2.53 %   |
    | interest                | 77.6                                    | 91.9                                    |"""
    rows = run_simulation(_floor("centrale"), panel=panel).apu_rows
    assert [r.i_avg for r in rows[:2]] == pytest.approx([0.02242, 0.02532], abs=1e-5)
    assert [r.interest_md for r in rows[:2]] == pytest.approx([77.6, 91.9], abs=0.05)
    debt = 3_460.1
    for r in rows:
        debt += r.interest_md - r.primary_balance_md
        assert r.debt_md == pytest.approx(debt, abs=0.05)
        debt = r.debt_md


def test_base_rate_moves_the_date_and_the_reference(panel):
    low, high = (
        SimulationRequest(levers={}, financement={}, base_rate=rate) for rate in (0.0375, 0.044)
    )
    assert reference_request_for(high).base_rate == 0.044
    assert reference_key(low) != reference_key(high)
    assert run_simulation(low, panel=panel).restructuring.year == 2051
    assert run_simulation(high, panel=panel).restructuring.year == 2048


def test_a_package_that_lowers_debt_enough_avoids_the_restructuring(panel):
    p = PRESET_BY_ID["paquet_complet_2040"]
    res = run_simulation(SimulationRequest(levers=p.levers, financement=p.financement), panel=panel)
    assert res.restructuring is None and res.restructuring_if_panic is None
    assert res.is_solvent_2056
