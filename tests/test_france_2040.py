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
from france_2040.simulator import SimulationRequest, reference_request_for, run_simulation
from france_2040.tax_benefit.policyengine_bridge import (
    compute_panel_incidence_with_policyengine,
    is_policyengine_available,
)


def test_26_levers_have_valid_tiers_and_hlm_is_financing_only():
    assert len(LEVERS) == 26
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
    p = PRESET_BY_ID["paquet_complet_2040"]
    req = SimulationRequest(
        levers=p.levers,
        financement=p.financement,
        band="prudent",
        ai_enabled=False,
        sigma_zero_floor=True,
    )
    ref = run_simulation(reference_request_for(req), panel=panel)
    res_floor = run_simulation(req, panel=panel, reference_result=ref)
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


def test_panel_top_tail_pensions_and_rents_are_calibrated():
    """Pensions are capped at the rule-based maximum without changing the national total, and
    rental income matches DGFiP's declared total and the IFI-household average (review
    2026-12-21: before, the top 0.1 % averaged 598 kEUR of pensions and 205 kEUR of rents)."""
    import numpy as np

    from france_2040.adapters import PublishedTablesAdapter
    from france_2040.panel.generator import MAX_HOUSEHOLD_PENSION_EUR, build_synthetic_panel

    targets = PublishedTablesAdapter().load_tables().macro_targets_2026
    p = build_synthetic_panel()
    w = p.weights
    assert p.pension_retraite.max() <= MAX_HOUSEHOLD_PENSION_EUR
    assert np.all(p.revenus_fonciers[~np.isin(p.tenure, (0, 1))] == 0.0)
    for arr in (p.pension_retraite, p.revenus_capital, p.revenus_fonciers, p.salaire_brut):
        assert np.all(np.isfinite(arr)) and np.all(arr >= 0.0)
    assert np.sum(w * p.pension_retraite) / 1e6 == pytest.approx(
        targets["pensions_brutes_meur"], rel=1e-3
    )
    assert np.sum(w * p.revenus_fonciers) / 1e6 == pytest.approx(
        targets["revenus_fonciers_meur"], rel=0.02
    )
    order = np.argsort(-p.patrimoine_net)
    top = order[np.cumsum(w[order]) / w.sum() <= targets["foyers_ifi"] / w.sum()]
    top_mean = np.sum(w[top] * p.revenus_fonciers[top]) / np.sum(w[top])
    assert top_mean == pytest.approx(targets["revenus_fonciers_moyen_foyers_ifi_eur"], rel=0.05)
    # The motivating claims: the top 0.1 % by gross income no longer has impossible pensions
    # or rents (before: 598 kEUR and 205 kEUR a year on average)
    gross = p.salaire_brut + p.pension_retraite + p.revenus_capital + p.revenus_fonciers
    o = np.argsort(gross)
    top01 = o[np.cumsum(w[o]) / w.sum() > 0.999]
    assert np.sum(w[top01] * p.pension_retraite[top01]) / np.sum(w[top01]) < 150_000.0
    assert np.sum(w[top01] * p.revenus_fonciers[top01]) / np.sum(w[top01]) < 60_000.0


def test_rental_income_calibration_rejects_bad_targets():
    import numpy as np

    from france_2040.panel.generator import _calibrate_rental_income

    wealth = np.array([1e4, 1e5, 1e6, 1e7])
    weights = np.ones(4)
    with pytest.raises(ValueError):
        _calibrate_rental_income(wealth, weights, total_eur=0.0, top_mean_eur=1.0, top_share=0.25)
    with pytest.raises(ValueError):  # the top quarter cannot hold more than the total
        _calibrate_rental_income(
            wealth, weights, total_eur=100.0, top_mean_eur=500.0, top_share=0.25
        )
    with pytest.raises(ValueError, match="positive wealth"):
        _calibrate_rental_income(
            np.zeros(4), weights, total_eur=100.0, top_mean_eur=10.0, top_share=0.25
        )


def test_pension_cap_holds_in_projection_years():
    """Households retiring in projection years stay under the (indexed) pension ceiling."""
    from france_2040.panel.generator import MAX_HOUSEHOLD_PENSION_EUR, build_synthetic_panel
    from france_2040.panel.transitions import step_panel_year

    p = build_synthetic_panel()
    for k, year in enumerate(range(2027, 2037)):
        p = step_panel_year(
            p,
            year,
            nominal_wage_growth=0.03,
            ai_tfp_pp=0.0,
            labour_reallocation_score=0.0,
            immigration_selection=0.0,
            target_age_legal=64.0,
            pension_capi_share=0.0,
            capi_nominal_return=0.065,
        )
        assert p.pension_retraite.max() <= MAX_HOUSEHOLD_PENSION_EUR * 1.02 ** (k + 1) * 1.000001
