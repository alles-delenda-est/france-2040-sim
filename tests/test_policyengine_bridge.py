"""Multi-child, couple, and #63 native factory tests for policyengine_bridge."""

from __future__ import annotations

import pytest

from france_2040.panel.generator import build_synthetic_panel
from france_2040.tax_benefit.policyengine_bridge import (
    compute_panel_incidence_with_policyengine,
    is_policyengine_available,
)

pytestmark = pytest.mark.skipif(
    not is_policyengine_available(), reason="policyengine-fr not installed"
)


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


def test_family_reforms_produce_nonzero_incidence_with_children(panel):
    """Couples and children must yield non-zero statutory cost for family reforms."""
    deplaf = compute_panel_incidence_with_policyengine(
        panel, {"af_deplafonnement": 1.0}, year=2025, sample_stride=20
    )
    assert deplaf.available is True
    assert "af_deplafonnement" in deplaf.active_reforms
    # Uncapping family allowances transfers money to higher-income families -> negative r_stat
    assert deplaf.r_stat_meur < -100.0
    assert any(d["eur_yr"] > 0.0 for d in deplaf.deciles)

    af1 = compute_panel_incidence_with_policyengine(
        panel, {"af_premier_enfant_ou_taux": 0.16}, year=2025, sample_stride=20
    )
    assert "af_premier_enfant_ou_taux" in af1.active_reforms
    assert af1.r_stat_meur < -500.0

    qf = compute_panel_incidence_with_policyengine(
        panel, {"ir_plafond_qf": 1.5}, year=2025, sample_stride=20
    )
    assert "ir_plafond_qf" in qf.active_reforms
    assert qf.r_stat_meur < -100.0


def test_pension_allowance_removal_wired_in_policyengine(panel):
    """Lever #26 raises IR revenue on pensioner households proportionally."""
    full = compute_panel_incidence_with_policyengine(
        panel, {"ir_abattement_pensions": 1.0}, year=2025, sample_stride=20
    )
    half = compute_panel_incidence_with_policyengine(
        panel, {"ir_abattement_pensions": 0.5}, year=2025, sample_stride=20
    )
    assert "ir_abattement_pensions" in full.active_reforms
    assert full.r_stat_meur > 500.0
    assert 0.0 < half.r_stat_meur < full.r_stat_meur


def test_rgdu_and_employer_contrib_factories_run_natively(panel):
    out = compute_panel_incidence_with_policyengine(
        panel,
        {"smic_rgdu_slope": 1.0, "cotis_patronales_delta": -2.0},
        year=2025,
        sample_stride=40,
    )
    assert out.available is True
    assert set(out.active_reforms) == {"cotis_patronales_delta", "smic_rgdu_slope"}


def test_composite_keeps_every_parameter_change(panel):
    """Regression (2026-12-19): policyengine-core's modify_parameters restarts from the baseline
    on each call, so a composite used to keep only the LAST sub-reform's parameter changes.
    With CSG + LVT S3_IFI the CSG rise (+22.9 bn alone) vanished and the LVT reform neutralised
    taxe fonciere without collecting the new LVT. The composite must now be close to the sum."""
    csg = compute_panel_incidence_with_policyengine(panel, {"csg_activite_delta": 1.5}, year=2025)
    lvt = compute_panel_incidence_with_policyengine(panel, {"lvt_scenario": 5.0}, year=2025)
    both = compute_panel_incidence_with_policyengine(
        panel, {"csg_activite_delta": 1.5, "lvt_scenario": 5.0}, year=2025
    )
    assert csg.r_stat_meur > 10_000.0
    assert both.r_stat_meur == pytest.approx(csg.r_stat_meur + lvt.r_stat_meur, rel=0.05)
