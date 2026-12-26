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


def test_household_table_components_match_budget_totals(panel):
    """VAT, incremental land tax and the long-run wage view add up to their budget totals.

    One engine run checks every component, to keep CI time down (review 2026-12-21):
    - VAT: households pay 75.8 % of 7.5 bn per point, and get 20 % back through indexation;
    - incremental land tax: rate x household land value;
    - wages: pass-through x net share x the budget cost of the employer cut;
    - unemployment benefit: a 15 % cut now raises revenue (jobseekers receive ARE).
    """
    import numpy as np

    from france_2040.parameters import (
        NET_WAGE_SHARE_OF_GROSS,
    )

    res = compute_panel_incidence_with_policyengine(
        panel,
        {"cotis_patronales_delta": -1.0, "travail_assurance_chomage": -15.0},
        year=2025,
        vat_points=1.0,
        lvt_incremental_rate=0.005,
        wage_pass_through=0.5,
        employer_saving_budget_md={"cotis_patronales_delta": 7.4},
    )
    assert res.r_tva_meur == pytest.approx(7.5e3 * 0.651 / 0.859)
    assert res.tva_indexation_meur == pytest.approx(0.20 * 7.5e3)
    # One percentage for all pensions and benefits, close to the rise in prices (~0.3 % a point).
    # Pensions, both spouses', are nine tenths of what is indexed on the panel.
    pensions_md = float(np.sum(panel.weights * panel.pension_retraite)) / 1e9
    assert 0.0025 < res.tva_indexation_rate < 0.0035
    assert 0.85 < res.tva_indexation_rate * pensions_md / 1.5 < 0.97
    for row in [*res.deciles, *res.pareto_tail]:
        assert 0.0 < row["eur_yr_tva_indexation"] < -0.65 * row["eur_yr_tva"], row["id"]
    land_meur = float(np.sum(panel.weights * panel.valeur_terrain)) / 1e6
    assert res.r_lvt_incremental_meur == pytest.approx(0.005 * land_meur, rel=0.05)
    assert res.r_wage_pass_through_meur == pytest.approx(0.5 * NET_WAGE_SHARE_OF_GROSS * 7.4e3)
    # The 100 % figures let the Atlas show any pass-through option: the view is proportional.
    assert res.r_wage_full_meur == pytest.approx(NET_WAGE_SHARE_OF_GROSS * 7.4e3)
    assert res.wage_pass_through_options == [0.25, 0.5, 0.75]
    for row in res.deciles + res.pareto_tail:
        assert row["eur_yr_salaires_lt"] == pytest.approx(
            0.5 * row["eur_yr_salaires_plein"], abs=0.1
        )
        assert row["pct_ndv_long_terme"] == pytest.approx(
            row["pct_ndv"] + 0.5 * row["pct_salaires_plein"], abs=2e-3
        )
    # Engine finds 6-8 bn per point for private employees; the budget cost sets the total
    assert 5.0 < res.employer_saving_engine_md["cotis_patronales_delta"] < 9.0
    assert res.r_stat_meur > 1_000.0  # the ARE cut saves money; the employer cut is not in it
    for row in [*res.deciles, *res.pareto_tail]:
        parts = (
            row["eur_yr_direct"]
            + row["eur_yr_tva"]
            + row["eur_yr_tva_indexation"]
            + row["eur_yr_tvs_incr"]
        )
        assert row["eur_yr"] == pytest.approx(parts, abs=0.2)
        long_run = row["eur_yr"] + row["eur_yr_salaires_lt"]
        assert row["eur_yr_long_terme"] == pytest.approx(long_run, abs=0.2)
        assert row["eur_yr_tva"] < 0.0
    # Jobseekers sit at the bottom: D1 loses from the ARE cut, beyond VAT and land tax
    assert res.deciles[0]["eur_yr_direct"] < 0.0
    assert res.ranking == "niveau_de_vie"


def test_employer_contribution_increase_lowers_long_run_wages(panel):
    """A contribution rise is a negative saving: the long-run view lowers wages by the budget
    figure, and the incremental land tax is scaled to its budget total (review 2026-12-21)."""
    from france_2040.parameters import NET_WAGE_SHARE_OF_GROSS

    res = compute_panel_incidence_with_policyengine(
        panel,
        {"cotis_patronales_delta": 1.0},
        year=2025,
        lvt_incremental_rate=0.005,
        lvt_incremental_total_md=20.0,
        wage_pass_through=0.5,
        employer_saving_budget_md={"cotis_patronales_delta": -7.4},
    )
    assert res.employer_saving_engine_md["cotis_patronales_delta"] < 0.0
    assert res.r_wage_pass_through_meur == pytest.approx(-0.5 * NET_WAGE_SHARE_OF_GROSS * 7.4e3)
    assert res.r_lvt_incremental_meur == pytest.approx(20.0e3)
    assert all(row["eur_yr_salaires_lt"] <= 0.0 for row in res.deciles)


def test_property_taxes_replaced_by_lvt_are_on_the_panel(panel):
    """IFI, transfer duties (DMTO) and the second-home tax (THRS) are in the baseline at their
    published totals, and the S3_IFI land-tax swap removes them (review 2026-12-21: without
    them the swap showed as an ~19 bn tax rise on households)."""
    from france_2040.adapters import PublishedTablesAdapter

    targets = PublishedTablesAdapter().load_tables().macro_targets_2026
    res = compute_panel_incidence_with_policyengine(
        panel, {"lvt_scenario": 5.0}, year=2025, lvt_incremental_rate=0.005
    )  # S3_IFI
    base, ref = res.property_taxes_base_meur, res.property_taxes_reform_meur
    # DMTO and THRS are allocated to their totals; the 4-in-1 sample adds a little noise.
    assert base["dmto"] == pytest.approx(targets["dmto_meur"], rel=0.05)
    assert base["thrs"] == pytest.approx(targets["thrs_meur"], rel=0.08)
    # IFI: declared share calibrated to the DGFiP 2024 yield (2.2 bn).
    assert base["ifi"] == pytest.approx(targets["ifi_meur"], rel=0.03)  # calibrated by bracket
    assert ref == {"ifi": 0.0, "dmto": 0.0, "thrs": 0.0}
    # Ranking on Insee disposable income keeps wealth-tail households out of D1.
    assert not res.deciles[0]["contains_modelled_tail"]
    assert abs(res.deciles[0]["eur_yr_tvs_incr"]) < abs(res.deciles[1]["eur_yr_tvs_incr"])
    # S3 (no "_IFI") abolishes the duties but keeps IFI.
    res_s3 = compute_panel_incidence_with_policyengine(panel, {"lvt_scenario": 4.0}, year=2025)
    assert res_s3.property_taxes_reform_meur["ifi"] == pytest.approx(base["ifi"])
    assert res_s3.property_taxes_reform_meur["dmto"] == 0.0


def test_gross_wages_give_the_official_csg_yield(panel):
    """The published total (1,045 Md EUR) is declared pay; the engine needs gross pay. One CSG
    point brings 17.5 Md EUR in the 2026 budget, about 15 once income tax has fallen; with
    declared pay taken as gross it brought 13."""
    gross = float((panel.weights * panel.salaire_brut).sum()) / 1e9
    assert gross == pytest.approx(1.215 * 1_045.0, rel=1e-3)
    point = compute_panel_incidence_with_policyengine(
        panel, {"csg_activite_delta": 1.0}, sample_stride=20
    )
    assert point.r_stat_meur / 1e3 == pytest.approx(15.0, abs=0.7)
