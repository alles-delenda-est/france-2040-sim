"""Tests for the single reconciled parameter catalogue, Tier-3 haircut, LVT shortfall,
no-double-count tier2_macro_md, and honest Tier-1 labels."""

from __future__ import annotations

import pytest

from france_2040.cli import build_atlas_payload
from france_2040.config import HOUSEHOLD_LAND_VALUE_MD, LAND_R0_DISCOUNT_MINUS_G, LAND_TAU0
from france_2040.levers import TIER_LABELS
from france_2040.macro.lvt_housing import compute_incremental_lvt_state
from france_2040.macro.pensions import project_pension_module
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import PARAMETER_BY_ID, PARAMETER_CATALOGUE
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import (
    SimulationRequest,
    _estimate_lever_impacts_2026_md,
    reference_request_for,
    run_simulation,
)

Y2040 = 2040 - 2026


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


@pytest.fixture(scope="module")
def reference(panel):
    return run_simulation(SimulationRequest(levers={}, financement={}), panel=panel)


def test_parameter_catalogue_reconciled_and_tagged():
    assert len(PARAMETER_CATALOGUE) >= 25
    for entry in PARAMETER_CATALOGUE:
        assert entry.epistemic_status in ("sourced", "assumption")
        assert entry.source.strip()
        assert entry.unit.strip()

    assert PARAMETER_BY_ID["tva_normal_yield"].value == pytest.approx(7.5)
    assert PARAMETER_BY_ID["cotis_patronales_yield"].value == pytest.approx(7.4)
    assert PARAMETER_BY_ID["csg_all_bases_yield"].value == pytest.approx(17.0)
    assert PARAMETER_BY_ID["ir_bareme_yield"].value == pytest.approx(1.0)
    assert PARAMETER_BY_ID["is_impots_prod_yield"].value == pytest.approx(2.6)
    assert PARAMETER_BY_ID["age_legal_hausse_yield"].value == pytest.approx(4.95)
    assert PARAMETER_BY_ID["age_legal_baisse_cost"].value == pytest.approx(3.90)
    assert PARAMETER_BY_ID["pension_indexation_yield"].value == pytest.approx(4.35)
    assert PARAMETER_BY_ID["ir_behavioural_erosion"].value == pytest.approx(0.10)
    assert PARAMETER_BY_ID["sweden_transition_cost_factor"].epistemic_status == "assumption"


def test_ir_behavioural_erosion_is_symmetric(panel, reference):
    up = run_simulation(
        SimulationRequest(levers={"ir_bareme_delta": 10.0}, financement={}, age_indexation=0.0),
        panel=panel,
        reference_result=reference,
    )
    down = run_simulation(
        SimulationRequest(
            levers={"ir_bareme_delta": -10.0},
            financement={"ir_bareme_delta": "deficit"},
            age_indexation=0.0,
        ),
        panel=panel,
        reference_result=reference,
    )
    assert up.apu_rows[Y2040].behav_md == pytest.approx(-down.apu_rows[Y2040].behav_md, abs=1e-6)
    # 10 % shift: 10.0 Md in 2025 euros, 10.29 in 2026 euros. A tenth of it escapes the tax, 1.03 (the
    # growth cost, and unemployment benefits for the jobs lost, come on top).
    assert up.tier_breakdown_2040_md["tier1_statutory_md"] == pytest.approx(10.29, abs=1e-2)
    for points in (10.0, -10.0):
        _, tier2, *_ = _estimate_lever_impacts_2026_md(
            {"ir_bareme_delta": points}, {}, "central", sigma_zero_floor=False, cap_rate=1.0
        )
        assert tier2["behavioural_erosion"] == pytest.approx(-0.1029 * points, abs=1e-3)
    assert up.apu_rows[Y2040].cause_behav_vs_ref_md < 0.0
    assert down.apu_rows[Y2040].cause_behav_vs_ref_md > 0.0


def test_age_legal_hausse_vs_baisse_asymmetry():
    up = project_pension_module(
        pension_mode=0, age_legal=65.0, indexation_pensions_pp=0.0, hlm_cdc_annual_md=0.0
    )
    down = project_pension_module(
        pension_mode=0, age_legal=63.0, indexation_pensions_pp=0.0, hlm_cdc_annual_md=0.0
    )
    ratio = up.rows[Y2040].age_effect_md / (-down.rows[Y2040].age_effect_md)
    assert ratio == pytest.approx(4.95 / 3.90, rel=1e-6)


def test_one_percent_of_health_spending_is_one_percent_of_the_budget(panel):
    """267.6 Md in 2025 x 1.0286 x 1 % = 2.75 Md in 2026 euros, as in the budget simulator."""
    entry = PARAMETER_BY_ID["tier3_ondam_pp"]
    assert entry.value == pytest.approx(2.75, abs=0.005)
    assert entry.bounds[0] <= entry.value <= entry.bounds[1]
    res = run_simulation(SimulationRequest(levers={"ondam": -4.0}, financement={}), panel=panel)
    savings = res.tier_breakdown_2040_md["tier3_assumed_savings_md"]  # 2026 euros
    assert savings == pytest.approx(4 * 2.7525, abs=0.01)


def test_tier3_haircut_scales_savings_and_keeps_spending_hikes(panel, reference):
    p = PRESET_BY_ID["paquet_complet_2040"]
    full = run_simulation(
        SimulationRequest(
            levers=p.levers,
            financement=p.financement,
            band="prudent",
            ai_enabled=False,
            sigma_zero_floor=True,
            tier3_haircut=1.0,
        ),
        panel=panel,
        reference_result=run_simulation(
            SimulationRequest(levers={}, financement={}, band="prudent", sigma_zero_floor=True),
            panel=panel,
        ),
    )
    ref_floor = run_simulation(
        SimulationRequest(levers={}, financement={}, band="prudent", sigma_zero_floor=True),
        panel=panel,
    )
    half = run_simulation(
        SimulationRequest(
            levers=p.levers,
            financement=p.financement,
            band="prudent",
            ai_enabled=False,
            sigma_zero_floor=True,
            tier3_haircut=0.5,
        ),
        panel=panel,
        reference_result=ref_floor,
    )
    zero = run_simulation(
        SimulationRequest(
            levers=p.levers,
            financement=p.financement,
            band="prudent",
            ai_enabled=False,
            sigma_zero_floor=True,
            tier3_haircut=0.0,
        ),
        panel=panel,
        reference_result=ref_floor,
    )
    t3_full = full.tier_breakdown_2040_md["tier3_assumed_savings_md"]
    t3_half = half.tier_breakdown_2040_md["tier3_assumed_savings_md"]
    t3_zero = zero.tier_breakdown_2040_md["tier3_assumed_savings_md"]
    assert t3_full > 0.0
    assert t3_half == pytest.approx(0.5 * t3_full, abs=0.01)  # both rounded to 0.01
    assert t3_zero == pytest.approx(0.0, abs=1e-4)
    assert half.apu_rows[-1].debt_md > full.apu_rows[-1].debt_md
    assert zero.apu_rows[-1].debt_md > half.apu_rows[-1].debt_md

    # Positive ONDAM / negative admin spending increase is NOT reduced by the savings haircut
    hike_full = run_simulation(
        SimulationRequest(levers={"ondam": 2.0}, financement={}, tier3_haircut=1.0),
        panel=panel,
        reference_result=reference,
    )
    hike_zero = run_simulation(
        SimulationRequest(levers={"ondam": 2.0}, financement={}, tier3_haircut=0.0),
        panel=panel,
        reference_result=reference,
    )
    assert (
        hike_zero.tier_breakdown_2040_md["tier3_assumed_savings_md"]
        == hike_full.tier_breakdown_2040_md["tier3_assumed_savings_md"]
        < 0.0
    )


def test_tier2_macro_md_does_not_double_count_reference_ai(panel):
    # The reference carries a non-zero AI supply stabiliser; a no-reform run measured against
    # it must report ZERO tier-2 macro effect (the old code counted stab_supply_md here).
    req = SimulationRequest(levers={}, financement={}, band="central", ai_enabled=True)
    ref = run_simulation(reference_request_for(req), panel=panel)
    res = run_simulation(req, panel=panel, reference_result=ref)
    ref_2040 = next(r for r in ref.apu_rows if r.year == 2040)
    assert abs(ref_2040.stab_supply_md) > 1.0  # the reference has its own AI supply effect
    assert res.tier_breakdown_2040_md["tier2_macro_md"] == pytest.approx(0.0, abs=1e-6)


def test_lvt_ceiling_is_reported_not_silent():
    max_rent = (LAND_R0_DISCOUNT_MINUS_G + LAND_TAU0) * HOUSEHOLD_LAND_VALUE_MD
    # Up to 92 % of total land rent: collected in full
    feasible = compute_incremental_lvt_state(0.90 * max_rent, cap_rate=1.0)
    assert feasible.ceiling_hit is False
    assert feasible.shortfall_md == 0.0
    assert feasible.net_yield_md == pytest.approx(0.90 * max_rent, rel=1e-4)
    # 95 %: capped at 92 % and the gap is REPORTED (it used to be silently truncated)
    capped = compute_incremental_lvt_state(0.95 * max_rent, cap_rate=1.0)
    assert capped.ceiling_hit is True
    assert capped.net_yield_md == pytest.approx(0.92 * max_rent, rel=1e-4)
    assert capped.shortfall_md == pytest.approx(0.03 * max_rent, rel=1e-3)
    assert capped.tau_inc < 0.5  # no implausible tax rate on land value
    # The ceiling also binds with partial capitalisation
    partial = compute_incremental_lvt_state(1.25 * max_rent, cap_rate=0.5)
    assert partial.ceiling_hit is True
    assert partial.net_yield_md == pytest.approx(0.92 * max_rent, rel=1e-4)

    # Above total land rent: must hit ceiling explicitly and report exact shortfall
    exceeding = compute_incremental_lvt_state(1.25 * max_rent, cap_rate=1.0)
    assert exceeding.ceiling_hit is True
    assert exceeding.shortfall_md == pytest.approx(
        exceeding.requested_yield_md - exceeding.net_yield_md, abs=1e-4
    )
    assert exceeding.shortfall_md > 0.20 * max_rent


def test_tier1_label_is_honest_and_atlas_exports_stress_view():
    assert "précis" not in TIER_LABELS[1].lower()
    payload = build_atlas_payload(include_policyengine_microsim=False)
    assert "band_multipliers" not in payload  # replaced by one range per growth effect
    assert payload["floor_tier3_haircut"] == 0.5
    assert len(payload["parameters"]) == len(PARAMETER_CATALOGUE)
    sc = payload["scenarios"]["paquet_complet_2040"]
    assert sc["prudent_ai_zero_floor"]["tier_breakdown_2040_md"]["tier3_haircut"] == 0.5
    assert sc["prudent_ai_zero_tier3_zero_stress"]["tier_breakdown_2040_md"]["tier3_haircut"] == 0.0


def test_household_table_inputs_are_validated_and_catalogued():
    """Bad inputs are refused before any engine call; the new assumptions are in the catalogue."""
    from france_2040.parameters import PARAMETER_BY_ID
    from france_2040.tax_benefit.policyengine_bridge import (
        compute_panel_incidence_with_policyengine,
    )

    for kwargs in (
        {"vat_points": float("nan")},
        {"lvt_incremental_rate": -0.01},
        {"wage_pass_through": 1.5},
        {"employer_saving_budget_md": {"cotis_patronales_delta": float("inf")}},
        {"lvt_incremental_total_md": -1.0},
    ):
        with pytest.raises(ValueError):
            compute_panel_incidence_with_policyengine(None, {}, **kwargs)
    assert PARAMETER_BY_ID["vat_household_share"].value == pytest.approx(0.651)
    assert PARAMETER_BY_ID["employer_ssc_wage_pass_through"].epistemic_status == "assumption"
    assert PARAMETER_BY_ID["net_wage_share_of_gross"].value == pytest.approx(0.78)


def test_wage_pass_through_options_bracket_the_central_value():
    """The Atlas offers 25 / 50 / 75 % around the central 50 % (decision 2026-12-21)."""
    from france_2040.parameters import (
        EMPLOYER_SSC_WAGE_PASS_THROUGH,
        EMPLOYER_SSC_WAGE_PASS_THROUGH_OPTIONS,
        PARAMETER_BY_ID,
    )

    opts = EMPLOYER_SSC_WAGE_PASS_THROUGH_OPTIONS
    assert list(opts) == sorted(opts) and EMPLOYER_SSC_WAGE_PASS_THROUGH in opts
    lo, hi = PARAMETER_BY_ID["employer_ssc_wage_pass_through"].bounds
    assert all(lo <= o <= hi for o in opts)
