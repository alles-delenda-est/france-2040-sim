"""Automated verification suite for france-2040-sim."""

from __future__ import annotations

import numpy as np
import pytest

from france_2040.config import N_HOUSEHOLDS, N_SAMPLE
from france_2040.levers import LEVER_BY_ID, LEVERS
from france_2040.macro.ai_productivity import PHI_CEILING, compute_ai_tfp_path
from france_2040.macro.lvt_housing import (
    compute_incremental_lvt_state,
    compute_rent_absorption_share,
)
from france_2040.panel.allocation import build_40k_allocation
from france_2040.panel.generator import build_synthetic_panel
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import SimulationRequest, run_simulation
from france_2040.tax_benefit.policyengine_bridge import (
    compute_panel_incidence_with_policyengine,
    is_policyengine_available,
)


def test_25_levers_have_valid_tiers_and_hlm_is_financing_only():
    assert len(LEVERS) == 25
    for lv in LEVERS:
        assert lv.tier in (1, 2, 3)
        assert "T" in lv.tier_badge
    assert LEVER_BY_ID["hlm_cdc_transition"].is_financing_only is True
    assert LEVER_BY_ID["af_deplafonnement"].tier == 1
    assert LEVER_BY_ID["dep_admin_millesfeuille"].tier == 3


def test_40k_allocation_and_raked_panel_validation():
    alloc = build_40k_allocation()
    assert alloc["total_records"] == N_SAMPLE
    assert 1.2 < alloc["kish_deff"] < 1.65
    assert alloc["n_eff"] > 24_000

    panel = build_synthetic_panel()
    rep = panel.validation_report
    assert panel.n_records == N_SAMPLE
    assert rep["passes_min_cell_30"] is True
    assert rep["menages_total_rel_err"] < 1e-6
    assert rep["salaires_rel_err"] < 0.02
    assert rep["pensions_rel_err"] < 0.02
    assert rep["sol_rel_err"] < 0.02
    assert abs(float(np.sum(panel.weights)) - N_HOUSEHOLDS) < 1.0


def test_ai_saturating_ramp_and_capped_phi():
    years = list(range(2026, 2057))
    path = compute_ai_tfp_path(
        years,
        "ambitieux",
        energie_dereg=1.0,
        are_activation_score=1.0,
        rgdu_reform=1.0,
        epl_reform=1.0,
    )
    assert all(r.phi_capture <= PHI_CEILING + 1e-12 for r in path)
    # Transitory level shift: saturates after 2044 (zero additional TFP pp/yr)
    assert path[-1].realized_tfp_pp == 0.0
    assert path[7].realized_tfp_pp > 0.0


def test_incremental_lvt_exact_post_capitalisation_and_rent_absorption():
    st = compute_incremental_lvt_state(20.0, cap_rate=1.0)
    assert st.net_yield_md == pytest.approx(20.0, rel=1e-4)
    assert st.delta_v_ratio < 0.0
    assert st.post_cap_land_base_md < 4_221.0

    # PLU/ZAN deregulation (#17) lowers rent absorption share
    abs_no_plu = compute_rent_absorption_share(3, is_tight_zone=True, plu_dereg_intensity=0.0)
    abs_with_plu = compute_rent_absorption_share(3, is_tight_zone=True, plu_dereg_intensity=1.0)
    assert abs_with_plu < abs_no_plu


def test_paquet_complet_floor_runs_and_cause_decomposition_adds_up():
    """Solvency is a REPORTED result, never asserted: tests check mechanics, not conclusions."""
    panel = build_synthetic_panel()
    ref = run_simulation(SimulationRequest(levers={}, financement={}), panel=panel)
    p = PRESET_BY_ID["paquet_complet_2040"]

    res_floor = run_simulation(
        SimulationRequest(
            levers=p.levers,
            financement=p.financement,
            band="prudent",
            ai_enabled=False,
            sigma_zero_floor=True,
        ),
        panel=panel,
        reference_result=ref,
    )
    assert isinstance(res_floor.is_solvent_2056, bool)

    # E1-E12 cause decomposition residual check (rows rounded to 1e-3 Md)
    for r, r_ref in zip(res_floor.apu_rows, ref.apu_rows):
        diff = r.maastricht_balance_md - r_ref.maastricht_balance_md
        causes = (
            r.cause_ex_ante_vs_ref_md
            + r.cause_behav_vs_ref_md
            + r.cause_demand_vs_ref_md
            + r.cause_supply_vs_ref_md
            + r.cause_interest_vs_ref_md
        )
        assert abs(causes - diff) < 0.01


@pytest.mark.skipif(not is_policyengine_available(), reason="policyengine-fr not installed")
def test_policyengine_fr_live_bridge_runs_on_panel():
    panel = build_synthetic_panel()
    out = compute_panel_incidence_with_policyengine(
        panel,
        {"ir_bareme_delta": 10.0, "lvt_scenario": 1.0},
        year=2025,
        sample_stride=40,  # 1,000-record fast smoke slice across all strata
    )
    assert out.available is True
    assert len(out.deciles) == 10
    assert np.isfinite(out.r_stat_meur)
