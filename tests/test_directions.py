"""Direction-of-effect tests.

Each test encodes an economic fact the model must respect whatever its parameter values:
the sign of an effect, not its size. They exist because the first version passed its
structural tests while a double sign error made deficit cuts raise GDP
(docs/REVIEW_2026-12-17.md, finding 1).
"""

from __future__ import annotations

import pytest

from france_2040.panel.generator import build_synthetic_panel
from france_2040.simulator import SimulationRequest, run_simulation

Y2030 = 2030 - 2026
Y2040 = 2040 - 2026


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


@pytest.fixture(scope="module")
def reference(panel):
    return run_simulation(SimulationRequest(levers={}, financement={}), panel=panel)


def _run(panel, reference, levers, financement=None, **kw):
    """One reform at a time: without the link between legal age and life expectancy that comes with every
    reform (tests/test_age_indexation.py)."""
    kw = {"age_indexation": 0.0} | kw
    return run_simulation(
        SimulationRequest(levers=levers, financement=financement or {}, **kw),
        panel=panel,
        reference_result=reference,
    )


def test_no_levers_reproduces_reference_exactly(panel, reference):
    res = _run(panel, reference, {})
    for r, r_ref in zip(res.apu_rows, reference.apu_rows):
        assert r.gdp_md == r_ref.gdp_md
        assert r.debt_md == r_ref.debt_md
        assert r.maastricht_balance_md == r_ref.maastricht_balance_md


def test_tax_rise_lowers_gdp_short_run_and_improves_balance(panel, reference):
    """A pure consolidation (VAT +2 pts, no supply lever) is contractionary in the short run."""
    res = _run(panel, reference, {"tva_normal": 2.0})
    r, ref = res.apu_rows[Y2030], reference.apu_rows[Y2030]
    assert r.yd_pct < 0.0, "a deficit cut must lower demand-side output"
    assert r.gdp_md < ref.gdp_md
    assert r.maastricht_balance_md > ref.maastricht_balance_md
    assert res.apu_rows[Y2040].debt_md < reference.apu_rows[Y2040].debt_md


def test_unfunded_tax_cut_raises_gdp_short_run_and_raises_debt(panel, reference):
    """A deficit-financed income-tax cut is expansionary short-run and adds to debt."""
    res = _run(panel, reference, {"ir_bareme_delta": -10.0}, {"ir_bareme_delta": "deficit"})
    r, ref = res.apu_rows[Y2030], reference.apu_rows[Y2030]
    assert r.yd_pct > 0.0
    assert r.gdp_md > ref.gdp_md
    assert r.maastricht_balance_md < ref.maastricht_balance_md
    assert res.apu_rows[Y2040].debt_md > reference.apu_rows[Y2040].debt_md


def test_demand_effect_is_symmetric_in_sign(panel, reference):
    """Equal and opposite consolidations give equal and opposite demand effects."""
    up = _run(panel, reference, {"tva_normal": 1.0})
    down = _run(panel, reference, {"tva_normal": -1.0}, {"tva_normal": "deficit"})
    assert up.apu_rows[Y2030].yd_pct == pytest.approx(-down.apu_rows[Y2030].yd_pct, abs=1e-4)


def test_demand_effect_of_a_constant_policy_fades_to_zero(panel, reference):
    """Once a measure is fully phased in and held constant (as a share of GDP), its demand
    effect decays to zero: only CHANGES in consolidation move demand."""
    res = _run(panel, reference, {"tva_normal": 2.0})
    yd = [r.yd_pct for r in res.apu_rows]
    peak = max(yd, key=abs)
    assert abs(yd[-1]) < 0.25 * abs(peak)
    assert abs(yd[-1]) < 1e-3


def test_funded_tax_cut_has_near_zero_demand_effect(panel, reference):
    """An income-tax cut financed by an equal VAT rise nets out in the consolidation impulse."""
    unfunded = _run(panel, reference, {"ir_bareme_delta": -10.0}, {"ir_bareme_delta": "deficit"})
    funded = _run(panel, reference, {"ir_bareme_delta": -10.0}, {"ir_bareme_delta": "tva"})
    assert abs(funded.apu_rows[Y2030].yd_pct) < 0.1 * abs(unfunded.apu_rows[Y2030].yd_pct)


def test_assumed_spending_cut_is_contractionary(panel, reference):
    """A tier-3 spending cut (ONDAM below trend) lowers demand-side output in the short run."""
    res = _run(panel, reference, {"ondam": -1.0})
    assert res.apu_rows[Y2030].yd_pct < 0.0
    assert (
        res.apu_rows[Y2030].maastricht_balance_md > reference.apu_rows[Y2030].maastricht_balance_md
    )


def test_cause_decomposition_adds_up(panel, reference):
    """The five causes sum to the balance gap vs reference (rows are rounded to 1e-3 Md)."""
    res = _run(panel, reference, {"tva_normal": 2.0, "ir_bareme_delta": -5.0})
    for r, r_ref in zip(res.apu_rows, reference.apu_rows):
        diff = r.maastricht_balance_md - r_ref.maastricht_balance_md
        causes = (
            r.cause_ex_ante_vs_ref_md
            + r.cause_behav_vs_ref_md
            + r.cause_demand_vs_ref_md
            + r.cause_supply_vs_ref_md
            + r.cause_interest_vs_ref_md
        )
        assert abs(causes - diff) < 0.01


def test_pension_allowance_removal_raises_revenue_and_is_contractionary(panel, reference):
    """Removing the 10 % pension allowance is a tax rise: statutory yield equals the official
    costing (2026 EUR), the balance improves and demand falls; half removal yields half."""
    from france_2040.config import PENSION_ALLOWANCE_REMOVAL_MD

    full = _run(panel, reference, {"ir_abattement_pensions": 1.0})
    half = _run(panel, reference, {"ir_abattement_pensions": 0.5})
    assert full.tier_breakdown_2040_md["tier1_statutory_md"] == pytest.approx(
        PENSION_ALLOWANCE_REMOVAL_MD, abs=0.01
    )
    assert half.tier_breakdown_2040_md["tier1_statutory_md"] == pytest.approx(
        PENSION_ALLOWANCE_REMOVAL_MD / 2, abs=0.01
    )
    gap = (
        full.apu_rows[Y2040].maastricht_balance_md - reference.apu_rows[Y2040].maastricht_balance_md
    )
    assert gap > 0.0
    assert full.apu_rows[Y2030].yd_pct < 0.0
    # Out-of-range input is clamped to [0, 1]
    over = _run(panel, reference, {"ir_abattement_pensions": 2.0})
    under = _run(panel, reference, {"ir_abattement_pensions": -1.0})
    assert over.tier_breakdown_2040_md["tier1_statutory_md"] == pytest.approx(
        PENSION_ALLOWANCE_REMOVAL_MD, abs=0.01
    )
    assert under.tier_breakdown_2040_md["tier1_statutory_md"] == pytest.approx(0.0, abs=0.01)
    # Additive with the Équinoxe 2025 pension cuts (no double count, no interaction)
    eq = _run(panel, reference, {"pension_mode": 1.0})
    both = _run(panel, reference, {"pension_mode": 1.0, "ir_abattement_pensions": 1.0})
    for a, b, c in zip(both.apu_rows, eq.apu_rows, full.apu_rows, strict=True):
        assert a.cause_ex_ante_vs_ref_md == pytest.approx(
            b.cause_ex_ante_vs_ref_md + c.cause_ex_ante_vs_ref_md, abs=0.01
        )
