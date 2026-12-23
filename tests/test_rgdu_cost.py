"""RGDU redesign (lever smic_rgdu_slope): legal formula, design path and static cost.

Worked examples (relief coefficient = share of gross pay; pay in multiples of the SMIC):

| pay  | 2026 law (P 1.75, exit 3, floor 2 %) | target (linear, exit 2.5, T -4.05 pts, no floor) |
|------|--------------------------------------|--------------------------------------------------|
| 1.0  | 0.3981                               | 0.3576                                           |
| 1.5  | 0.0200 + 0.3781 x (1/2)^1.75 = 0.1324| 0.3576 x (2.5/1.5 - 1)/1.5 = 0.1589              |
| 2.0  | 0.0200 + 0.3781 x (1/4)^1.75 = 0.0534| 0.3576 x (2.5/2.0 - 1)/1.5 = 0.0596              |
| 2.9  | 0.0200 + 0.3781 x (0.0172)^1.75 = 0.0203 | 0 (above the exit)                           |
| 3.0  | 0                                    | 0                                                |
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from france_2040.macro.rgdu_cost import (
    LAW_2026,
    TARGET_2026_12_22,
    RgduDesign,
    relief_coefficient,
    relief_per_eqtp_smic,
    rgdu_design,
    rgdu_static_cost_md,
)
from france_2040.parameters import COST_SMIC_RGDU_SLOPE_MD, RGDU_RELIEF_ENVELOPE_MD
from france_2040.simulator import _estimate_lever_impacts_2026_md

_SMIC_ANNUAL_GROSS_2026 = 12.02 * 151.67 * 12


@pytest.mark.parametrize(
    ("pay", "law", "target"),
    [(1.0, 0.3981, 0.3576), (1.5, 0.1324, 0.1589), (2.0, 0.0534, 0.0596), (2.9, 0.0203, 0.0)],
)
def test_relief_coefficient_matches_worked_examples(pay, law, target):
    got_law = float(relief_coefficient(np.array([pay]), LAW_2026)[0])
    got_target = float(relief_coefficient(np.array([pay]), TARGET_2026_12_22)[0])
    assert got_law == pytest.approx(law, abs=1e-4)
    assert got_target == pytest.approx(target, abs=1e-4)


def test_relief_is_zero_at_and_above_the_exit_and_for_no_pay():
    pays = np.array([0.0, 2.5, 3.0, 4.0])
    assert relief_coefficient(pays, TARGET_2026_12_22).tolist() == [0.0, 0.0, 0.0, 0.0]
    assert relief_coefficient(pays, LAW_2026).tolist()[2:] == [0.0, 0.0]


def test_target_withdraws_relief_uniformly_with_no_cliff():
    """The aim of the redesign: the relief lost per extra euro of pay is the same at every pay
    level up to the exit (no new trap), smaller than under 2026 law near the SMIC, and the
    relief reaches zero continuously at 2.5 SMIC (no cliff)."""

    def relief(m, design):
        return float(relief_coefficient(np.array([m]), design)[0]) * m

    def loss_per_euro(a, b, design):
        return (relief(a, design) - relief(b, design)) / (b - a)

    target_losses = [loss_per_euro(a, a + 0.1, TARGET_2026_12_22) for a in (1.0, 1.5, 2.0, 2.3)]
    assert max(target_losses) - min(target_losses) < 1e-3
    assert target_losses[0] == pytest.approx(0.2384, abs=1e-3)
    assert loss_per_euro(1.0, 1.1, LAW_2026) == pytest.approx(0.54, abs=0.01)
    assert relief(2.5 - 1e-9, TARGET_2026_12_22) == pytest.approx(0.0, abs=1e-8)
    assert relief(3.0 - 1e-9, LAW_2026) > 0.059  # 2026 law: 2 % x 3 SMIC, a cliff at the exit


def test_design_moves_linearly_from_2026_law_to_target():
    assert rgdu_design(0.0) == LAW_2026
    assert rgdu_design(1.0) == TARGET_2026_12_22
    mid = rgdu_design(0.5)
    assert mid == RgduDesign(
        exposant=1.375, seuil_sortie_smic=2.75, t_min=0.01, delta_t_max=pytest.approx(-0.02025)
    )


@pytest.mark.parametrize("bad", [-0.1, 1.01, math.nan, math.inf])
def test_design_rejects_intensities_outside_zero_one(bad):
    with pytest.raises(ValueError):
        rgdu_design(bad)
    with pytest.raises(ValueError):
        rgdu_static_cost_md(bad)


def test_static_cost_schedule_and_catalogue_value():
    """Cost by intensity (Md EUR a year, + = revenue lost): 0 -> 0, 0.25 -> -0.4, 0.5 -> -0.2,
    0.75 -> +0.6, 1 -> +2.1. Not linear: the SMIC rate cut and the earlier exit save money
    first, the extra relief between 1.2 and 2.2 SMIC outweighs them only near full intensity."""
    schedule = {i: rgdu_static_cost_md(i) for i in (0.0, 0.25, 0.5, 0.75, 1.0)}
    assert schedule[0.0] == 0.0
    assert schedule[0.25] == pytest.approx(-0.37, abs=0.05)
    assert schedule[0.5] == pytest.approx(-0.20, abs=0.05)
    assert schedule[0.75] == pytest.approx(0.60, abs=0.05)
    assert schedule[1.0] == pytest.approx(2.14, abs=0.05)
    # The catalogue shows the full-intensity cost: keep it equal to the computation.
    assert COST_SMIC_RGDU_SLOPE_MD == pytest.approx(schedule[1.0], abs=0.01)


def test_calibration_reproduces_a_plausible_private_sector_size():
    """Envelope / relief per full-time equivalent gives the number of EQTP jobs the costing
    implies: ~19 M, in line with the private sector's size (sanity check of the fit)."""
    relief_eur = relief_per_eqtp_smic(LAW_2026) * _SMIC_ANNUAL_GROSS_2026
    assert 3_500.0 < relief_eur < 4_300.0
    implied_eqtp_m = RGDU_RELIEF_ENVELOPE_MD * 1e3 / relief_eur
    assert 17.0 < implied_eqtp_m < 21.0


def test_previous_lever_definition_would_have_cost_about_32_bn():
    """Guards the finding of 2026-12-22: flattening the exponent to 1.0 while keeping the
    exit at 3 SMIC and the SMIC rate costs ~32 Md EUR, not the 2.4 Md EUR once assumed."""
    base = relief_per_eqtp_smic(LAW_2026)
    old = RgduDesign(exposant=1.0, seuil_sortie_smic=3.0, t_min=0.02, delta_t_max=0.0)
    cost = RGDU_RELIEF_ENVELOPE_MD * (relief_per_eqtp_smic(old) / base - 1.0)
    assert 29.0 < cost < 35.0


def test_budget_uses_the_cost_schedule():
    static, *_ = _estimate_lever_impacts_2026_md(
        {"smic_rgdu_slope": 1.0},
        {},
        "central",
        sigma_zero_floor=False,
        cap_rate=1.0,
    )
    assert static["smic_rgdu_slope"] == pytest.approx(-rgdu_static_cost_md(1.0))
    static_half, *_ = _estimate_lever_impacts_2026_md(
        {"smic_rgdu_slope": 0.5},
        {},
        "central",
        sigma_zero_floor=False,
        cap_rate=1.0,
    )
    assert static_half["smic_rgdu_slope"] == pytest.approx(-rgdu_static_cost_md(0.5))


def test_supply_effect_is_the_bozio_wasmer_calibration():
    """Decision 2026-12-22: +0.10 % of GDP at full intensity (Bozio-Wasmer: ~+9,460 FTE plus
    uncertain wage gains), proportional to intensity, scaled by the band multiplier."""
    from france_2040.parameters import RGDU_SUPPLY_GDP_PCT_AT_FULL_INTENSITY
    from france_2040.simulator import _band_multiplier

    assert RGDU_SUPPLY_GDP_PCT_AT_FULL_INTENSITY == 0.10
    for band in ("central", "prudent"):
        bm = _band_multiplier(band)
        for intensity in (0.5, 1.0):
            *_, supply, _fin = _estimate_lever_impacts_2026_md(
                {"smic_rgdu_slope": intensity},
                {},
                band,
                sigma_zero_floor=False,
                cap_rate=1.0,
            )
            assert supply["labour_wedge"] == pytest.approx(bm * 0.10 * intensity)
            others = {k: v for k, v in supply.items() if k != "labour_wedge"}
            assert all(v == pytest.approx(0.0) for v in others.values()), others
    assert _band_multiplier("prudent") != 1.0  # the band multiplier is really exercised


def test_rgdu_lever_no_longer_moves_ai_capture_or_panel_reallocation():
    from france_2040.panel.generator import build_synthetic_panel
    from france_2040.simulator import SimulationRequest, run_simulation

    panel = build_synthetic_panel()
    runs = [
        run_simulation(
            SimulationRequest(levers=lev, financement={}, band="central", ai_enabled=True),
            panel=panel,
        )
        for lev in ({}, {"smic_rgdu_slope": 1.0})
    ]
    ai = [[r.ai_tfp_level_pct for r in res.apu_rows] for res in runs]
    assert ai[0] == ai[1]
    assert runs[0].final_panel_summary == runs[1].final_panel_summary


def test_rgdu_weight_in_ai_capture_is_not_reassigned():
    """Decision 2026-12-22/23: RGDU leaves the AI-capture rate and its weight goes to no other
    lever, so #24, #11 and #10 at full strength reach ~0.81, not PHI_CEILING (0.85)."""
    from france_2040.macro.ai_productivity import (
        PHI_CEILING,
        PHI_STATUS_QUO,
        compute_capture_rate_phi,
    )

    def phi(dereg: float, are: float, rgdu: float, epl: float) -> float:
        return compute_capture_rate_phi(
            energie_dereg=dereg, are_activation_score=are, rgdu_reform=rgdu, epl_reform=epl
        )

    assert phi(0.0, 0.0, 0.0, 0.0) == pytest.approx(PHI_STATUS_QUO)
    # As the simulator calls it (rgdu_reform=0): 0.62 + 0.23 x (0.50 + 0.175 + 0.15)
    assert phi(1.0, 1.0, 0.0, 1.0) == pytest.approx(0.80975)
    # Flagship levers: 0.62 + 0.23 x (0.50 + 0.175 x 0.75 + 0.15 x 0.75)
    assert phi(1.0, 0.75, 0.0, 0.75) == pytest.approx(0.7910625)
    # Unemployment-insurance reform alone keeps its own weight only: 0.62 + 0.23 x 0.175
    assert phi(0.0, 1.0, 0.0, 0.0) == pytest.approx(0.66025)
    # Sensitivity runs can still switch the channel on; only then is the ceiling reached.
    assert phi(1.0, 1.0, 1.0, 1.0) == pytest.approx(PHI_CEILING)
