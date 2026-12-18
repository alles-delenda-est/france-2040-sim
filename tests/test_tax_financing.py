"""VAT and CSG financing of the pension transition: graduated, sourced differences."""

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
    # CSG: no clawback, 17 Md per point
    assert csg[1].gross_md == pytest.approx(103.093, abs=1e-3)
    assert csg[1].points == pytest.approx(6.064, abs=1e-3)
    # Supply cost builds up over 5 years (partial adjustment): yr1 = sigma*points/5
    assert vat[0].supply_gdp_pct == pytest.approx(-0.12 * 13.746 / 5, abs=1e-3)
    assert csg[0].supply_gdp_pct == pytest.approx(-0.24 * 6.064 / 5, abs=1e-3)
    # Year 2: the supply cost moves 1/5 of the way towards the new target
    assert vat[1].supply_gdp_pct == pytest.approx(-0.330 + (-0.12 * 17.316 + 0.330) / 5, abs=2e-3)
    assert csg[1].supply_gdp_pct == pytest.approx(-0.291 + (-0.24 * 6.064 + 0.291) / 5, abs=2e-3)
    # Net revenue always equals the need
    for t in vat + csg:
        assert t.gross_md - t.leakage_md - t.clawback_md == pytest.approx(100.0, abs=1e-9)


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
    for fin in ("deficit", "tva", "csg"):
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
