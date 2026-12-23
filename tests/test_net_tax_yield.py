"""VAT and CSG are counted net wherever they appear: as levers, as the financing of a tax cut and
as the financing of the Chile transition (docs/TRANSITION_TAX_FINANCING.md).

The gross yield loses 3 % to fraud. VAT also raises prices, and the pensions and benefits indexed
on them take back 20 % of the yield from the following year.
"""

from __future__ import annotations

import pytest

from france_2040.macro.tax_financing import TAX_FINANCING, net_share
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import PARAMETER_BY_ID
from france_2040.simulator import (
    SimulationRequest,
    _estimate_lever_impacts_2026_md,
    run_simulation,
)


def _flows(levers, financement=None):
    static, tier2, _, _, supply, fin = _estimate_lever_impacts_2026_md(
        levers, financement or {}, "central", sigma_zero_floor=False, cap_rate=1.0
    )
    return static, tier2, supply, fin


def test_vat_rise_worked_example():
    """+3 points: 22.5 bn gross, 0.675 lost to fraud, 4.5 paid back through indexation."""
    static, tier2, _, _ = _flows({"tva_normal": 3.0})
    assert static["tva_normal"] == pytest.approx(22.5)
    assert tier2["tax_leakage"] == pytest.approx(-0.675)
    assert tier2["vat_indexation"] == pytest.approx(-4.5)
    assert 22.5 + tier2["tax_leakage"] + tier2["vat_indexation"] == pytest.approx(17.325)


def test_csg_rise_loses_only_fraud():
    """+1.5 points: 25.5 bn gross, 0.765 lost to fraud; CSG does not raise prices."""
    _, tier2, _, _ = _flows({"csg_activite_delta": 1.5})
    assert tier2["tax_leakage"] == pytest.approx(-0.765)
    assert tier2["vat_indexation"] == 0.0


def test_a_cut_mirrors_a_rise():
    up, down = _flows({"tva_normal": 2.0})[1], _flows({"tva_normal": -2.0})[1]
    assert up["tax_leakage"] == pytest.approx(-down["tax_leakage"])
    assert up["vat_indexation"] == pytest.approx(-down["vat_indexation"])


@pytest.mark.parametrize("kind", ["tva", "csg"])
def test_a_tax_that_finances_a_cut_covers_its_whole_cost(kind):
    """The rate is set so that the revenue left after fraud and indexation equals the cost."""
    lever = {"cotis_patronales_delta": -1.0}
    static, tier2, _, fin = _flows(lever, {"cotis_patronales_delta": kind})
    cost = -static["cotis_patronales_delta"]
    assert fin[kind] == pytest.approx(cost / net_share(kind))
    assert fin[kind] + tier2["tax_leakage"] + tier2["vat_indexation"] == pytest.approx(cost)


@pytest.mark.parametrize(("lever", "kind"), [("tva_normal", "tva"), ("csg_activite_delta", "csg")])
def test_a_cut_financed_by_the_same_tax_changes_nothing(lever, kind):
    static, tier2, supply, fin = _flows({lever: -1.0}, {lever: kind})
    assert fin[kind] == pytest.approx(-static[lever])
    assert tier2["tax_leakage"] == pytest.approx(0.0)
    assert tier2["vat_indexation"] == pytest.approx(0.0)
    assert sum(supply.values()) == pytest.approx(0.0)


@pytest.fixture(scope="module")
def runs():
    panel = build_synthetic_panel()
    ref = run_simulation(SimulationRequest(levers={}, financement={}), panel=panel)

    def run(levers):
        return run_simulation(
            SimulationRequest(levers=levers, financement={}), panel=panel, reference_result=ref
        )

    return ref, run({"tva_normal": 3.0})


def test_indexation_starts_one_year_after_the_vat_rise(runs):
    """The rise is phased in from 2027 to 2030; indexation follows with a one-year lag."""
    ref, vat = runs
    lost = []
    for r, r0 in zip(vat.apu_rows, ref.apu_rows, strict=True):
        scale = r0.yb_md / ref.apu_rows[0].yb_md
        lost.append((r.behav_md - r0.behav_md) / scale)
    expected = [0.0]
    for t in range(1, len(lost)):
        ramp, lagged = min(1.0, t / 4.0), min(1.0, (t - 1) / 4.0)
        expected.append(-(0.675 * ramp + 4.5 * lagged))
    assert lost == pytest.approx(expected, abs=2e-3)  # rows are rounded


def test_demand_falls_with_the_net_tax_only(runs):
    """What is never collected, or is paid back to households, does not cut their spending."""
    ref, vat = runs
    y2030, y2027 = 4, 1
    gross_2027 = 22.5 / 4.0
    impulse = vat.apu_rows[y2027].yd_pct - ref.apu_rows[y2027].yd_pct
    share = 0.97 * gross_2027 / ref.apu_rows[0].yb_md
    assert impulse == pytest.approx(-0.45 * share * 100.0, rel=0.02)
    assert vat.apu_rows[y2030].yd_pct < 0.0


def test_the_2040_breakdown_holds_the_net_tax(runs):
    _, vat = runs
    t = vat.tier_breakdown_2040_md
    assert t["tier1_statutory_md"] == pytest.approx(22.5, abs=0.01)
    assert t["tier2_macro_md"] < -5.175


def test_one_value_in_the_catalogue_and_in_the_model():
    assert PARAMETER_BY_ID["vat_indexation_clawback"].value == (
        TAX_FINANCING["tva"].indexation_clawback_share
    )
    assert PARAMETER_BY_ID["vat_csg_leakage"].value == TAX_FINANCING["tva"].leakage_share
    assert TAX_FINANCING["csg"].leakage_share == TAX_FINANCING["tva"].leakage_share
    # IPP (2025), 80 % pass-through: 1.8 + 0.5 bn out of 12.7 - 1.9 bn
    lo, hi = PARAMETER_BY_ID["vat_indexation_clawback"].bounds
    assert lo < (1.8 + 0.5) / (12.7 - 1.9) < hi
