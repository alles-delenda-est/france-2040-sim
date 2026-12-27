"""VAT (standard rate or base broadening) and CSG financing of the pension transition."""

from __future__ import annotations

import pytest

from france_2040.macro.tax_financing import (
    TAX_FINANCING,
    incidence_by_decile,
    project_tax_financing,
)
from france_2040.panel.generator import build_synthetic_panel
from france_2040.simulator import SimulationRequest, reference_request_for, run_simulation


def test_worked_example_vat_and_csg():
    """The worked example in docs/TRANSITION_TAX_FINANCING.md: 100 Md net need, GDP scale 1."""
    vat = project_tax_financing("tva", [100.0, 100.0], [1.0, 1.0])
    csg = project_tax_financing("csg", [100.0, 100.0], [1.0, 1.0])
    # Year 1: leakage only -> gross = 100 / 0.97
    assert vat[0].gross_md == pytest.approx(103.093, abs=1e-3)
    assert vat[0].points == pytest.approx(13.746, abs=1e-3)  # / 7.5 Md per point
    # Year 2: VAT indexation clawback starts -> gross = 100 / (1 - 0.03 - 0.20)
    assert vat[1].gross_md == pytest.approx(129.870, abs=1e-3)
    assert vat[1].points == pytest.approx(17.316, abs=1e-3)
    # CSG: 0.3 % of avoidance, no clawback, 17 Md per point
    assert csg[1].gross_md == pytest.approx(100.301, abs=1e-3)
    assert csg[1].points == pytest.approx(5.900, abs=1e-3)
    # Supply cost builds up over 5 years (partial adjustment): yr1 = sigma*points/5
    assert vat[0].supply_gdp_pct == pytest.approx(-0.12 * 13.746 / 5, abs=1e-3)
    # CSG also costs jobs, 0.16 % of GDP per point over 10 years
    assert csg[0].supply_gdp_pct == pytest.approx(-0.401 - 0.16 * 5.900 / 10, abs=1e-3)
    # Year 2: the supply cost moves 1/5 of the way towards the new target
    assert vat[1].supply_gdp_pct == pytest.approx(-0.330 + (-0.12 * 17.316 + 0.330) / 5, abs=2e-3)
    hours = -0.401 + (-0.34 * 5.900 + 0.401) / 5
    jobs = -0.0944 + (-0.16 * 5.900 + 0.0944) / 10
    assert csg[1].supply_gdp_pct == pytest.approx(hours + jobs, abs=2e-3)
    # Net revenue always equals the need
    for t in vat + csg:
        assert t.gross_md - t.leakage_md - t.clawback_md == pytest.approx(100.0, abs=1e-9)


@pytest.mark.parametrize(
    ("need", "scale"),
    [(float("nan"), 1.0), (float("inf"), 1.0), (100.0, float("nan")), (100.0, float("inf"))],
)
def test_refuses_undefined_and_infinite_inputs(need, scale):
    """A NaN used to pass the sign checks and spread to every later year."""
    with pytest.raises(ValueError, match="must be finite"):
        project_tax_financing("tva", [100.0, need], [1.0, scale])


def test_zero_need_raises_nothing_and_rejects_bad_inputs():
    out = project_tax_financing("csg", [0.0, 0.0], [1.0, 1.1])
    assert all(t.gross_md == 0.0 and t.points == 0.0 for t in out)
    with pytest.raises(ValueError):
        project_tax_financing("tva", [-1.0], [1.0])
    with pytest.raises(ValueError):
        project_tax_financing("tva", [1.0], [0.0])
    with pytest.raises(ValueError):
        project_tax_financing("tva", [1.0, 2.0], [1.0])
    with pytest.raises(ValueError):
        project_tax_financing("is", [1.0], [1.0])


def test_incidence_shapes():
    vat = incidence_by_decile("tva", 1.0)
    csg = incidence_by_decile("csg", 1.0)
    assert vat[0] > vat[-1]  # VAT regressive
    assert csg[0] < csg[-1]  # CSG spares the bottom decile
    assert incidence_by_decile("csg", 2.0) == [round(2 * v, 3) for v in csg]
    assert all(len(p.incidence_pct_income_per_pt) == 10 for p in TAX_FINANCING.values())


@pytest.fixture(scope="module")
def runs():
    panel = build_synthetic_panel()
    out = {}
    for fin in ("deficit", "tva", "tva_assiette", "csg"):
        req = SimulationRequest(
            levers={"pension_mode": 3.0, "hlm_cdc_transition": 20.0},
            financement={},
            band="prudent",
            ai_enabled=False,
            sigma_zero_floor=True,
            pension_transition_financement=fin,
        )
        ref = run_simulation(reference_request_for(req), panel=panel)
        out[fin] = run_simulation(req, panel=panel, reference_result=ref)
    return out


def test_vat_and_csg_now_give_different_results(runs):
    vat, csg = runs["tva"], runs["csg"]
    assert vat.transition_tax["kind"] == "tva" and csg.transition_tax["kind"] == "csg"
    assert runs["deficit"].transition_tax is None
    # VAT needs more points (lower yield per point, and the clawback from year 2)
    assert vat.transition_tax["points_by_year"][1] > csg.transition_tax["points_by_year"][1]
    # Different GDP paths, both below the borrowing case at the start (tax supply cost)
    assert vat.apu_rows[3].gdp_md != pytest.approx(csg.apu_rows[3].gdp_md, abs=1e-3)
    for r in (vat, csg):
        assert r.apu_rows[1].ys_pct < runs["deficit"].apu_rows[1].ys_pct
    # Very large rates are flagged as beyond the validated range
    assert 2027 in vat.transition_tax["years_beyond_validated_range"]


def test_clawback_restarts_after_a_gap():
    out = project_tax_financing("tva", [10.0, 10.0, 0.0, 10.0, 10.0], [1.0] * 5)
    assert out[1].clawback_md > 0.0
    assert out[2].gross_md == 0.0
    assert out[3].clawback_md == 0.0  # first year back in force: no clawback yet
    assert out[4].clawback_md > 0.0


def test_base_broadening_worked_example_and_ceiling():
    """Removing reduced rates: 1 "point" = 1 % of full alignment = 0.53 Md EUR (2025).

    Year 1, need 10 Md, scale 1:   gross = 10 / (1 - 0.05) = 10.526; points = 19.86; no gap.
    Year 2, need 100 Md, scale 1:  uncapped points = 100 / 0.75 / 0.53 = 251.6 > 100, so
    points = 100, gross = 53.0, net covered = 53.0 * 0.75 = 39.75, uncovered = 60.25 Md.
    """
    out = project_tax_financing("tva_assiette", [10.0, 100.0], [1.0, 1.0])
    assert out[0].gross_md == pytest.approx(10.526, abs=1e-3)
    assert out[0].points == pytest.approx(19.861, abs=1e-3)
    assert out[0].uncovered_md == 0.0
    assert out[1].points == 100.0
    assert out[1].gross_md == pytest.approx(53.0)
    assert out[1].uncovered_md == pytest.approx(60.25)
    # Standard-rate and CSG rises have no ceiling
    big = project_tax_financing("tva", [100.0, 100.0], [1.0, 1.0])
    assert all(t.uncovered_md == 0.0 for t in big)


def test_base_broadening_is_more_regressive_per_euro_than_standard_rate():
    std = TAX_FINANCING["tva"]
    base = TAX_FINANCING["tva_assiette"]
    # Same euros raised (7.5 Md = 1 standard point = 14.15 alignment points)
    per_eur_std = [v / std.yield_md_per_pt_2025 for v in std.incidence_pct_income_per_pt]
    per_eur_base = [v / base.yield_md_per_pt_2025 for v in base.incidence_pct_income_per_pt]
    assert per_eur_base[0] / per_eur_std[0] == pytest.approx(1.47, abs=0.02)
    assert per_eur_base[-1] / per_eur_std[-1] == pytest.approx(0.76, abs=0.02)


def test_base_broadening_borrows_what_it_cannot_cover(runs):
    base = runs["tva_assiette"]
    t = base.transition_tax
    assert max(t["points_by_year"]) == pytest.approx(100.0)
    assert t["years_beyond_validated_range"] == []
    assert sum(t["uncovered_md_by_year"]) > 0.0
    # Ends between full borrowing and the uncapped standard-rate rise
    d_def = runs["deficit"].apu_rows[-1].debt_md
    d_base = base.apu_rows[-1].debt_md
    d_tva = runs["tva"].apu_rows[-1].debt_md
    assert d_tva < d_base < d_def
    # The uncovered part is borrowed: the year's balance worsens by exactly (uncovered - repaid)
    # relative to a fully covered tax, and repayment never exceeds what was borrowed.
    unc, rep = t["uncovered_md_by_year"], t["uncovered_repaid_md_by_year"]
    assert len(rep) == len(unc)
    assert all(r >= 0.0 for r in rep)
    assert sum(rep) <= sum(unc) + 1e-6
    assert all(r == 0.0 for r in runs["tva"].transition_tax["uncovered_repaid_md_by_year"])


def test_uncovered_borrowing_is_repaid_from_spare_levy_capacity():
    """With a need larger than the ceiling early on and spare levy capacity later, the
    borrowed principal is partly repaid, and never more than is outstanding."""
    from france_2040.simulator import run_simulation as _run

    panel = build_synthetic_panel()
    req = SimulationRequest(
        levers={"pension_mode": 3.0, "hlm_cdc_transition": 20.0},
        financement={},
        band="prudent",
        ai_enabled=False,
        sigma_zero_floor=True,
        pension_transition_financement="tva_assiette",
    )
    res = _run(req, panel=panel, reference_result=_run(reference_request_for(req), panel=panel))
    t = res.transition_tax
    cum_unc = cum_rep = 0.0
    for u, r in zip(t["uncovered_md_by_year"], t["uncovered_repaid_md_by_year"], strict=True):
        cum_unc += u
        assert r <= cum_unc - cum_rep + 1e-6  # never repays more than is outstanding
        cum_rep += r
    assert cum_rep > 0.0
