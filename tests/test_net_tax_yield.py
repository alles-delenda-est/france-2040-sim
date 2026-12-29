"""VAT and CSG are counted net wherever they appear: as levers, as the financing of a tax cut and
as the financing of the Chile transition (docs/TRANSITION_TAX_FINANCING.md).

VAT loses 3 % of its yield to fraud, and CSG 0.3 % to avoidance: the work lost to CSG is in the growth
effects, not here. VAT also raises prices, and the pensions and benefits indexed on them take back
20 % of the yield from the following year.
"""

from __future__ import annotations

import pytest

from france_2040 import simulator
from france_2040.levers import LEVER_BY_ID
from france_2040.macro.tax_financing import TAX_FINANCING, net_share
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import (
    GROWTH_EFFECT_RANGES,
    JOBS_EFFECT_RANGES,
    PARAMETER_BY_ID,
    SHARED_YIELD_TO_2026,
    UNEMPLOYMENT_BENEFITS_PER_GDP_PCT,
)
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import (
    SimulationRequest,
    _estimate_lever_impacts_2026_md,
    run_simulation,
)
from france_2040.tax_benefit.household_vat import indexation_total_md

# Yields are published in 2025 euros and booked in 2026 euros: GDP grows by 2.86 % in 2026
UP = SHARED_YIELD_TO_2026


def _flows(levers, financement=None):
    static, tier2, _, _, supply, fin = _estimate_lever_impacts_2026_md(
        levers, financement or {}, "central", sigma_zero_floor=False, cap_rate=1.0
    )
    return static, tier2, supply, fin


def test_yields_follow_gdp_from_2025_to_2026():
    """3,076.5 bn / 2,991 bn."""
    assert UP == pytest.approx(3_076.5 / 2_991.0, abs=1e-4)


def test_vat_rise_worked_example():
    """+3 points, 2025 euros: 22.5 bn gross, 0.675 lost to fraud, 4.5 paid back through indexation."""
    static, tier2, _, _ = _flows({"tva_normal": 3.0})
    assert static["tva_normal"] == pytest.approx(22.5 * UP)
    assert tier2["tax_leakage"] == pytest.approx(-0.675 * UP)
    assert tier2["vat_indexation"] == pytest.approx(-4.5 * UP)
    net = static["tva_normal"] + tier2["tax_leakage"] + tier2["vat_indexation"]
    assert net == pytest.approx(17.325 * UP)


def test_csg_rise_loses_only_avoidance():
    """+1.5 points, 2025 euros: 25.5 bn gross, 0.077 lost to avoidance; CSG does not raise prices."""
    _, tier2, _, _ = _flows({"csg_activite_delta": 1.5})
    assert tier2["tax_leakage"] == pytest.approx(-0.0765 * UP)
    assert tier2["vat_indexation"] == 0.0


def test_a_cut_mirrors_a_rise():
    up, down = _flows({"tva_normal": 2.0})[1], _flows({"tva_normal": -2.0})[1]
    assert up["tax_leakage"] == pytest.approx(-down["tax_leakage"])
    assert up["vat_indexation"] == pytest.approx(-down["vat_indexation"])


@pytest.mark.parametrize("kind", ["tva", "csg"])
def test_a_tax_that_finances_a_cut_covers_its_whole_cost(kind):
    """The rate is set so that the revenue left after losses and indexation equals the cost."""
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
            SimulationRequest(levers=levers, financement={}, age_indexation=0.0),
            panel=panel,
            reference_result=ref,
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
        expected.append(-UP * (0.675 * ramp + 4.5 * lagged))
    assert lost == pytest.approx(expected, abs=2e-3)  # rows are rounded


def test_demand_falls_with_the_net_tax_only(runs):
    """What is never collected, or is paid back to households, does not cut their spending."""
    ref, vat = runs
    y2030, y2027 = 4, 1
    gross_2027 = 22.5 * UP / 4.0
    impulse = vat.apu_rows[y2027].yd_pct - ref.apu_rows[y2027].yd_pct
    share = 0.97 * gross_2027 / ref.apu_rows[0].yb_md
    assert impulse == pytest.approx(-0.45 * share * 100.0, rel=0.02)
    assert vat.apu_rows[y2030].yd_pct < 0.0


def test_the_2040_breakdown_holds_the_net_tax(runs):
    ref, vat = runs
    t = vat.tier_breakdown_2040_md
    row = next(r for r in vat.apu_rows if r.year == 2040)
    scale = row.yb_md / ref.apu_rows[0].yb_md
    assert t["tier1_statutory_md"] == pytest.approx(22.5 * UP, abs=0.01)
    # 0.675 of fraud, 4.5 of indexation, and what lower growth costs the budget
    assert row.cause_supply_vs_ref_md < 0.0
    assert t["tier2_macro_md"] == pytest.approx(
        -5.175 * UP + row.cause_supply_vs_ref_md / scale, abs=0.02
    )


@pytest.mark.parametrize("kind", ["tva", "csg"])
def test_the_losses_of_the_transition_tax_reach_the_accounts(kind):
    """What the tax that finances the Chile switch loses is deducted from the balance."""
    levers = {"pension_mode": 3.0, "hlm_cdc_transition": 20.0}
    panel = build_synthetic_panel()
    borrowed, taxed = (
        run_simulation(
            SimulationRequest(levers=levers, financement={}, pension_transition_financement=fin),
            panel=panel,
        )
        for fin in ("deficit", kind)
    )
    tax = taxed.transition_tax
    lost = [
        a + b for a, b in zip(tax["leakage_md_by_year"], tax["clawback_md_by_year"], strict=True)
    ]
    assert max(lost) > 1.0
    booked = [
        t.behav_md - b.behav_md for t, b in zip(taxed.apu_rows, borrowed.apu_rows, strict=True)
    ]
    # CSG also costs jobs, so more unemployment benefits: 0.16 % of GDP per point, over 10 years
    jobs, benefits = 0.0, []
    for points, row in zip(tax["points_by_year"], taxed.apu_rows, strict=True):
        jobs += (-JOBS_EFFECT_RANGES[TAX_FINANCING[kind].lever][1] * points - jobs) / 10.0
        benefits.append(UNEMPLOYMENT_BENEFITS_PER_GDP_PCT * jobs / 100.0 * row.yb_md)
    assert (min(benefits) < -1.0) == (kind == "csg")
    expected = [b - x for x, b in zip(lost, benefits, strict=True)]
    assert booked == pytest.approx(expected, abs=0.04)


def test_the_household_table_receives_the_gross_points(monkeypatch):
    """Households pay the whole rise, including the part that finances a tax cut. Flagship: 3 points
    of VAT plus 2.14 / 0.77 / 7.71 = 0.36 for the minimum-wage relief (all in 2026 euros)."""
    seen = {}

    def fake(panel, levers, **kwargs):
        seen.update(kwargs, levers=dict(levers))
        raise _Stop

    class _Stop(Exception):
        pass

    monkeypatch.setattr(simulator, "compute_panel_incidence_with_policyengine", fake)

    def call(levers, financement):
        with pytest.raises(_Stop):
            run_simulation(
                SimulationRequest(
                    levers=levers, financement=financement, run_policyengine_microsim=True
                ),
                panel=build_synthetic_panel(),
            )

    flagship = PRESET_BY_ID["paquet_complet_2040"]
    call(flagship.levers, flagship.financement)
    assert seen["vat_points"] == pytest.approx(3.0 + 2.1415 / 0.77 / (7.5 * UP), abs=1e-3)
    # What the public accounts pay back is what the household table (2025 euros) gives back
    _, tier2, _, _ = _flows(flagship.levers, flagship.financement)
    assert indexation_total_md(seen["vat_points"]) == pytest.approx(-tier2["vat_indexation"] / UP)
    assert indexation_total_md(seen["vat_points"]) == pytest.approx(5.041, abs=1e-3)
    call({"cotis_patronales_delta": -2.0}, {"cotis_patronales_delta": "csg"})
    assert seen["levers"]["csg_activite_delta"] == pytest.approx(2 * 7.4 / 0.997 / 17.0, abs=1e-3)


def test_one_value_in_the_catalogue_and_in_the_model():
    assert PARAMETER_BY_ID["vat_indexation_clawback"].value == (
        TAX_FINANCING["tva"].indexation_clawback_share
    )
    assert PARAMETER_BY_ID["vat_leakage"].value == TAX_FINANCING["tva"].leakage_share
    assert PARAMETER_BY_ID["csg_avoidance"].value == TAX_FINANCING["csg"].leakage_share
    # IPP (2025), 80 % pass-through: 1.8 + 0.5 bn out of 12.7 - 1.9 bn
    lo, hi = PARAMETER_BY_ID["vat_indexation_clawback"].bounds
    assert lo < (1.8 + 0.5) / (12.7 - 1.9) < hi


def test_csg_avoidance_leaves_out_the_work_already_counted_in_growth():
    """Total response after a one-point rise, minus the CSG lost with the lower GDP."""
    total = 0.296 * 0.102 / (1.0 - 0.102)  # Neisser (2021), rate 9.2 + 1 = 10.2 %
    per_point = GROWTH_EFFECT_RANGES["csg_activite_delta"][1]  # % of GDP
    lost_with_gdp = per_point * (17.0 * 9.2) / (100.0 * 17.0)
    assert TAX_FINANCING["csg"].leakage_share == pytest.approx(total - lost_with_gdp, abs=1e-3)


@pytest.mark.parametrize(("lever", "kind"), [("tva_normal", "tva"), ("csg_activite_delta", "csg")])
def test_the_lever_cards_quote_the_model(lever, kind):
    kept = f"{100 * net_share(kind):.1f}".rstrip("0").rstrip(".").replace(".", ",")
    assert f"Compté à {kept} % de son rendement" in LEVER_BY_ID[lever].summary
