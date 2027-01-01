"""Risk premium, and the point where lenders stop (docs/RISK_PREMIUM.md)."""

from __future__ import annotations

import pytest

from france_2040 import simulator
from france_2040.config import HOUSEHOLD_LAND_VALUE_MD, RATE_STAR
from france_2040.macro.apu_e1_e12 import Restructuring, issuance_rate
from france_2040.macro.household_feedback import published
from france_2040.macro.pensions import project_pension_module
from france_2040.macro.reference_path import gdp_index
from france_2040.macro.risk_premium import (
    DEFAULT_RISK_PREMIUM,
    RISK_PREMIUM_PRESETS,
    can_be_credited,
    risk_premium,
)
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import (
    AGE_LEGAL_SAVINGS_MD_PER_YEAR_UP,
    PARAMETER_BY_ID,
    SHARED_YIELD_TO_2026,
)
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
        "aucune": 2056,
        "faible": 2051,
        "centrale": 2050,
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


def _preset(preset_id: str, **options) -> SimulationRequest:
    p = PRESET_BY_ID[preset_id]
    return SimulationRequest(levers=p.levers, financement=p.financement, **options)


@pytest.mark.parametrize(
    ("preset_id", "year"), [("consolidation_classique", 2054), ("choc_offre_etat", 2056)]
)
def test_no_discount_while_debt_keeps_rising(panel, preset_id, year):
    """Both lower debt by more than 10 points, but debt rises every year: full premium."""
    res = run_simulation(_preset(preset_id, band="prudent"), panel=panel)
    assert res.restructuring.year == year


def _credible_flags(monkeypatch, panel, request) -> set[bool]:
    """What the published run and the panic run were told about the package."""
    seen, real = [], simulator.project_apu_e1_e12

    def spy(**kwargs):
        seen.append((kwargs["risk_premium_preset"], kwargs["credible"]))
        return real(**kwargs)

    monkeypatch.setattr(simulator, "project_apu_e1_e12", spy)
    run_simulation(request, panel=panel)
    return {credible for preset, credible in seen if preset != "aucune"}


def test_credible_means_ten_points_less_debt_without_any_premium(monkeypatch, panel):
    """VAT +3 points lowers average debt by about 6 points without premium, but by about 18 with the
    high one: not credible. The full package is far beyond 10 points."""
    vat = SimulationRequest(levers={"tva_normal": 3.0}, financement={}, risk_premium="elevee")
    assert _credible_flags(monkeypatch, panel, vat) == {False}
    assert _credible_flags(monkeypatch, panel, _preset("paquet_complet_2040")) == {True}


def test_prudent_band_verdicts_and_weight_of_the_discount(monkeypatch, panel):
    """docs/METHODOLOGIE.md and docs/RISK_PREMIUM.md say so. If this changes, so must the texts."""

    def deficit_2056(preset, band, **options):
        request = _preset(preset, band=band, **options)
        result = run_simulation(request, panel=panel, households=published(preset, band))
        return -result.apu_rows[-1].maastricht_balance_pct_gdp, result.is_solvent_2056

    flagship, chile = "paquet_complet_2040", "paquet_complet_variante_chili"
    assert deficit_2056(flagship, "prudent") == (pytest.approx(0.93, abs=0.06), True)
    assert deficit_2056(chile, "prudent") == (pytest.approx(1.2, abs=0.06), True)
    # "si environ quatre cinquièmes des économies prévues se font": 78 %
    assert "quatre cinquièmes" in PRESET_BY_ID[chile].tagline
    assert not deficit_2056(chile, "prudent", tier3_haircut=0.74)[1]
    assert deficit_2056(chile, "prudent", tier3_haircut=0.82)[1]
    for preset in (flagship, chile):
        for band in ("central", "ambitieux"):
            assert deficit_2056(preset, band)[1], (preset, band)
    # Reduced VAT rates pay for the switch: docs/RISK_PREMIUM.md, point 3
    paid = {"pension_transition_financement": "tva_assiette"}
    assert deficit_2056(chile, "prudent", **paid)[0] == pytest.approx(0.8, abs=0.06)
    monkeypatch.setattr(simulator, "CREDIBLE_DEBT_CUT_PTS", 1e9)
    assert deficit_2056(chile, "prudent")[0] == pytest.approx(2.1, abs=0.06)
    assert deficit_2056(chile, "prudent", **paid)[0] == pytest.approx(1.2, abs=0.06)


def test_a_restructured_debt_is_never_called_stabilised(monkeypatch, panel):
    crisis = Restructuring(2040, "dette", 251.0, 8.0)
    monkeypatch.setattr(simulator, "find_restructuring", lambda rows: crisis)
    assert not run_simulation(_preset("paquet_complet_2040"), panel=panel).is_solvent_2056


def test_legal_age_and_pension_allowance_worked_example():
    """Legal age, one more year: 4.95 Md in 2025 euros x 1.0286 = 5.09 in 2026 euros.
    Pension allowance: 5.0 Md, of which 1.3 is already in the path without reform = 3.7."""
    assert AGE_LEGAL_SAVINGS_MD_PER_YEAR_UP * SHARED_YIELD_TO_2026 == pytest.approx(5.09, abs=0.01)
    one_year = project_pension_module(
        pension_mode=0,
        age_legal=simulator.REFERENCE_LEGAL_AGE + 1.0,
        indexation_pensions_pp=0.0,
        hlm_cdc_annual_md=0.0,
    )
    row = next(r for r in one_year.rows if r.year == 2050)
    assert row.age_effect_md / gdp_index(2050) == pytest.approx(5.09, abs=0.01)
    yields = simulator._estimate_lever_impacts_2026_md(
        {"ir_abattement_pensions": 1.0}, {}, "central", sigma_zero_floor=False, cap_rate=1.0
    )[0]
    assert yields["ir_abattement_pensions"] == pytest.approx(3.7)


def test_household_table_uses_the_same_euros_for_a_tax_cut_and_the_tax_that_pays_for_it(
    monkeypatch, panel
):
    """Full package: 3.5 points of employer contributions x 7.4 = 25.9 Md in 2025 euros, financed by
    the land tax. The table must take 25.9 from landowners too, not 26.6 (2026 euros)."""
    seen = {}

    def fake(_panel, _levers, **kwargs):
        seen.update(kwargs)

    monkeypatch.setattr(simulator, "compute_panel_incidence_with_policyengine", fake)
    run_simulation(_preset("paquet_complet_2040", run_policyengine_microsim=True), panel=panel)
    saving = seen["employer_saving_budget_md"]["cotis_patronales_delta"]
    assert saving == pytest.approx(3.5 * 7.4)
    assert seen["lvt_incremental_total_md"] == pytest.approx(saving, abs=0.01)
    # Rate on today's land values, 4,221 Md: 0.61 %, in the same euros
    rate = seen["lvt_incremental_rate"]
    assert rate * HOUSEHOLD_LAND_VALUE_MD == pytest.approx(saving, rel=0.005)


def test_the_public_catalogue_shows_the_crisis_rule():
    values = {
        "base_rate_new_debt": 4.0,
        "risk_premium_start": 119.0,
        "risk_premium_slope_credible": 1.0,
        "credible_debt_cut_min": 10.0,
        "panic_start": 150.0,
        "panic_slope": 25.0,
        "restructuring_debt": 250.0,
        "restructuring_rate": 14.5,
    }
    assert {k: PARAMETER_BY_ID[k].value for k in values} == values
