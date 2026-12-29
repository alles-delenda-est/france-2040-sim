"""The pension module feeds the debt path (docs/REVIEW_2026-12-17.md, finding 2).

Accounting facts encoded here: a funded transition costs the public accounts until legacy
pensions shrink; Équinoxe 2025 has ONE value everywhere; every euro the pension module books
reaches the consolidated balance (no payer-less transfers); asset sales cut debt, not the
deficit (ESA 2010).
"""

from __future__ import annotations

import pytest

from france_2040.config import (
    DEMAND_PERSISTENCE_LAMBDA,
    EQUINOXE_SAVINGS_MD,
    FISCAL_MULTIPLIER,
)
from france_2040.macro import pensions
from france_2040.macro.pensions import project_pension_module
from france_2040.macro.reference_path import gdp_index
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import (
    BENEFIT_TAX_RETURN_SHARE,
    HIGH_PENSION_TAX_RETURN_SHARE,
    PENSION_INDEXATION_MD_PER_PP,
    YIELD_ARE_MD_PER_PCT,
)
from france_2040.simulator import SimulationRequest, run_simulation

Y2030, Y2035, Y2040 = 4, 9, 14
CHILE, EQUINOXE = 3.0, 1.0


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


@pytest.fixture(scope="module")
def reference(panel):
    return run_simulation(SimulationRequest(levers={}, financement={}), panel=panel)


def _run(panel, reference, levers, **kw):
    """One reform at a time: without the link between legal age and life expectancy that comes with every
    reform (tests/test_age_indexation.py)."""
    kw = {"age_indexation": 0.0} | kw
    return run_simulation(
        SimulationRequest(levers=levers, financement={}, **kw),
        panel=panel,
        reference_result=reference,
    )


def test_status_quo_pension_settings_match_reference(panel, reference):
    res = _run(panel, reference, {"pension_mode": 0.0, "age_legal": 64.0})
    assert res.apu_rows[-1].debt_md == reference.apu_rows[-1].debt_md


def test_funded_transition_costs_more_debt_than_equinoxe_alone(panel, reference):
    """Chile mode = Équinoxe 2025 + diverted contributions, so it must add debt relative to
    Équinoxe 2025 alone while the funded accounts build up."""
    eq = _run(panel, reference, {"pension_mode": EQUINOXE})
    chile = _run(panel, reference, {"pension_mode": CHILE})
    assert chile.apu_rows[Y2035].debt_md > eq.apu_rows[Y2035].debt_md
    assert chile.apu_rows[Y2035].non_demand_md < 0.0  # the transition cost is booked


def test_equinoxe_has_a_single_value(panel, reference):
    """At full ramp, pensions paid fall by the config constant and the debt path books that
    amount net of the tax lost on high pensions."""
    eq = _run(panel, reference, {"pension_mode": EQUINOXE})
    t = Y2040
    expected = EQUINOXE_SAVINGS_MD * gdp_index(2040)
    assert eq.pension_summary.rows[t].reform_effect_md == pytest.approx(expected, rel=1e-9)
    net = expected * (1.0 - HIGH_PENSION_TAX_RETURN_SHARE)
    assert eq.apu_rows[t].cause_ex_ante_vs_ref_md == pytest.approx(net, abs=1e-2)


def test_benefit_cuts_are_booked_net_of_the_tax_they_lose(panel, reference):
    """Worked example, 2026 Md EUR at full ramp (2040):
    | lever                        | gross | return | net   |
    | indexation, -2.5 points      | 10.88 | 21 %   |  8.59 |
    | Équinoxe 2025                | 17.70 | 32 %   | 12.04 |
    | unemployment benefits, -15 % |  5.55 | 21 %   |  4.38 |
    A rise in a benefit is symmetric: part of its cost comes back as tax."""
    scale = gdp_index(2040)
    net = 1.0 - BENEFIT_TAX_RETURN_SHARE
    cases = [
        ({"indexation_pensions": -2.5}, 2.5 * PENSION_INDEXATION_MD_PER_PP * net, 8.59),
        ({"indexation_pensions": 1.0}, -PENSION_INDEXATION_MD_PER_PP * net, -3.44),
        ({"pension_mode": EQUINOXE}, 17.7 * (1.0 - HIGH_PENSION_TAX_RETURN_SHARE), 12.04),
        ({"travail_assurance_chomage": -15.0}, 15.0 * YIELD_ARE_MD_PER_PCT * net, 4.38),
    ]
    for levers, formula, by_hand in cases:
        assert formula == pytest.approx(by_hand, abs=0.01)
        got = _run(panel, reference, levers).apu_rows[Y2040].cause_ex_ante_vs_ref_md / scale
        assert got == pytest.approx(by_hand, abs=0.01), levers


def test_swedish_automatic_cuts_also_lose_tax():
    s = project_pension_module(
        pension_mode=2, age_legal=64.0, indexation_pensions_pp=0.0, hlm_cdc_annual_md=0.0
    )
    cut = [r for r in s.rows if r.abm_factor < 1.0]
    assert cut
    for r in cut:
        assert r.tax_return_md == pytest.approx(BENEFIT_TAX_RETURN_SHARE * r.reform_effect_md)


def test_every_pension_euro_reaches_the_public_accounts(panel, reference):
    """Conservation: the ex-ante cause equals the module's reform effect, net of the
    tax lost, + transition cost, year by year. The intra-APU state transfer is a memo and must not appear."""
    chile = _run(panel, reference, {"pension_mode": CHILE})
    for row, prow in zip(chile.apu_rows, chile.pension_summary.rows):
        booked = prow.reform_effect_md - prow.tax_return_md
        booked += prow.transition_cost_md + prow.tauk_sweep_md
        assert row.cause_ex_ante_vs_ref_md == pytest.approx(booked, abs=1e-2)
    assert any(p.state_transfer_memo_md > 0 for p in chile.pension_summary.rows)


def test_tax_financed_transition_lowers_debt_and_is_contractionary(panel, reference):
    debt_fin = _run(panel, reference, {"pension_mode": CHILE})
    tax_fin = _run(panel, reference, {"pension_mode": CHILE}, pension_transition_financement="csg")
    assert tax_fin.apu_rows[Y2040].debt_md < debt_fin.apu_rows[Y2040].debt_md
    # Contractionary when it starts (the funded levies only build up from ~2030, so the
    # tax is largest at the outset and then eases)
    for idx in (1, 2):
        assert tax_fin.apu_rows[idx].yd_pct < debt_fin.apu_rows[idx].yd_pct
    # Tax-financed: the levies on funded capital cover the cost first (capped at the cost),
    # the tax covers the rest NET of leakage (and, for VAT, indexation clawback); together
    # they exactly offset the transition cost
    tt = tax_fin.transition_tax
    for i, (row, prow) in enumerate(zip(tax_fin.apu_rows, tax_fin.pension_summary.rows)):
        levy = min(prow.levy_capacity_md, max(0.0, -prow.transition_cost_md))
        assert row.non_demand_md == pytest.approx(prow.transition_cost_md + levy, abs=1e-3)
        net_tax = tt["gross_md_by_year"][i] - tt["leakage_md_by_year"][i]
        net_tax -= tt["clawback_md_by_year"][i]
        assert row.financement_md == pytest.approx(tt["gross_md_by_year"][i], abs=1e-2)
        assert net_tax == pytest.approx(max(0.0, -prow.transition_cost_md - levy), abs=2e-2)
        # Net tax + levies exactly cover the transition cost: no net balance effect
        assert net_tax + row.non_demand_md == pytest.approx(0.0, abs=2e-2)


def test_unknown_transition_financing_is_rejected(panel, reference):
    with pytest.raises(ValueError):
        _run(panel, reference, {"pension_mode": CHILE}, pension_transition_financement="gift")


def test_transition_cost_has_no_demand_effect(panel, reference):
    """Chile = Équinoxe 2025 + transition; the transition must not move demand, so under deficit
    financing both modes have the same demand-side output."""
    eq = _run(panel, reference, {"pension_mode": EQUINOXE})
    chile = _run(panel, reference, {"pension_mode": CHILE})
    for a, b in zip(eq.apu_rows, chile.apu_rows):
        assert a.yd_pct == pytest.approx(b.yd_pct, abs=1e-4)


def test_no_pension_flows_in_base_year(panel, reference):
    """Reforms act from 2027: nothing is booked in 2026 in any mode."""
    for mode in (1.0, 2.0, 3.0):
        res = _run(panel, reference, {"pension_mode": mode, "age_legal": 66.0})
        p0 = res.pension_summary.rows[0]
        assert p0.reform_effect_md == 0.0 and p0.transition_cost_md == 0.0
        assert p0.hlm_financing_md == 0.0
        assert res.apu_rows[0].yd_pct == 0.0


def test_age_erosion_is_twenty_percent_of_age_savings(panel, reference):
    res = _run(panel, reference, {"age_legal": 66.0})
    for row, prow in zip(res.apu_rows, res.pension_summary.rows):
        assert row.behav_md == pytest.approx(-0.20 * prow.age_effect_md, abs=1e-3)


def test_hlm_proceeds_cut_debt_but_not_the_deficit(panel, reference):
    """ESA 2010: asset-sale proceeds are financing. Same balance in the first year of
    proceeds (before interest savings accrue), lower debt."""
    base = _run(panel, reference, {"pension_mode": CHILE})
    hlm = _run(panel, reference, {"pension_mode": CHILE, "hlm_cdc_transition": 5.0})
    first = next(i for i, p in enumerate(hlm.pension_summary.rows) if p.hlm_financing_md > 0)
    assert hlm.apu_rows[first].maastricht_balance_md == pytest.approx(
        base.apu_rows[first].maastricht_balance_md, abs=1e-6
    )
    gap = base.apu_rows[first].debt_md - hlm.apu_rows[first].debt_md
    assert gap == pytest.approx(hlm.pension_summary.rows[first].hlm_financing_md, abs=1e-2)


def _chile_rows(**kw):
    settings = {"age_legal": 64.0, "indexation_pensions_pp": 0.0, "hlm_cdc_annual_md": 20.0} | kw
    return {r.year: r for r in project_pension_module(pension_mode=3, **settings).rows}


def _slower_gdp(year):
    """GDP here relative to CapiModel's, which grows by 3.1 % a year: 0.976 in 2040. The switch costs
    the same share of GDP in both."""
    return gdp_index(year) / 1.031 ** (year - 2026)


def test_chile_transition_reproduces_capimodel():
    """Flows of CapiModel `chili_finance` (GitHub main b4ca178, PR #78) against its no-reform run:
    cost of the switch, and levies on the funds (tools/fit_chile_transition.mjs). At about CapiModel's
    own borrowing rate less the difference in GDP growth, the debt follows too, although the sales of
    social housing differ a little."""
    engine = {  # year: cost, levies, debt (Md EUR)
        2030: (376, 284, 833),
        2040: (460, 469, 1114),
        2050: (510, 571, 1202),
        2056: (403, 549, 914),
        2058: (344, 519, 629),
        2060: (278, 269, 744),
    }
    rows = _chile_rows(rate_d=0.043)
    for year, (cost, levies, debt) in engine.items():
        # Équinoxe 2025 is booked apart here, and is inside CapiModel's cost
        ramp = min((year - 2026) / 10, 1.0)
        equinoxe = EQUINOXE_SAVINGS_MD * ramp * gdp_index(year)
        slower = _slower_gdp(year)
        switch = -rows[year].transition_cost_md - equinoxe
        assert switch / slower == pytest.approx(cost, abs=8.0), year
        assert rows[year].levy_capacity_md / slower == pytest.approx(levies, abs=6.0), year
        if year != 2058:  # one year before the levies drop, the debts are not at the same point
            assert rows[year].transition_debt_md / slower == pytest.approx(debt, rel=0.06), year


def test_the_switch_is_charged_only_for_what_it_changes():
    """2027, by hand: nobody has left the old system, so the State only loses the contributions
    (367 Md EUR), less the return on the existing funds (15). What it already pays towards pensions
    (56) is in the no-reform deficit. Équinoxe 2025, 1.8 that year, is booked apart.

    2040, by hand: CapiModel's whole bill is 550 without the end of the 10 % pension allowance, a lever
    of its own here (543 with it). Less 90 already paid today, plus 27.1 of Équinoxe 2025: 487. Here 2.4 %
    less, like GDP."""
    rows = _chile_rows()
    assert -rows[2027].transition_cost_md == pytest.approx(367 - 15 + 1.8, abs=1.5)
    cost = -rows[2040].transition_cost_md / _slower_gdp(2040)
    assert cost == pytest.approx(550 - 90 + 27.1, abs=2.0)


def test_chile_total_does_not_depend_on_the_equinoxe_value(monkeypatch):
    """The fit covers the switch and Équinoxe 2025 together. 2040, in 2026 Md EUR: with Équinoxe 2025 at 20.5
    instead of 17.7, 2.8 more from Équinoxe 2025 and 2.8 more to pay for the switch."""
    kw = {"pension_mode": 3, "age_legal": 64.0, "indexation_pensions_pp": 0.0}
    now = project_pension_module(hlm_cdc_annual_md=20.0, **kw).rows
    monkeypatch.setattr(pensions, "EQUINOXE_SAVINGS_MD", 20.5)
    fitted = project_pension_module(hlm_cdc_annual_md=20.0, **kw).rows
    for a, b in zip(now, fitted, strict=True):
        assert a.transition_debt_md == pytest.approx(b.transition_debt_md, abs=0.02)
    scale = gdp_index(2040)
    a, b = now[Y2040], fitted[Y2040]
    assert (b.reform_effect_md - a.reform_effect_md) / scale == pytest.approx(2.8)
    assert (a.transition_cost_md - b.transition_cost_md) / scale == pytest.approx(2.8)


def test_tax_financed_chile_has_the_same_net_balance_effect_as_equinoxe(panel, reference):
    """Under tax financing the switch itself is balance-neutral (tax + levies = cost), so the
    only net balance effect left is the Équinoxe 2025 cuts, as with Équinoxe 2025 alone."""
    eq = _run(panel, reference, {"pension_mode": EQUINOXE})
    chile = _run(panel, reference, {"pension_mode": CHILE}, pension_transition_financement="tva")
    tt = chile.transition_tax
    for i, (a, b) in enumerate(zip(chile.apu_rows, eq.apu_rows, strict=True)):
        erosion = tt["leakage_md_by_year"][i] + tt["clawback_md_by_year"][i]
        net_a = a.ex_ante_md + a.financement_md - erosion + a.non_demand_md
        net_b = b.ex_ante_md + b.financement_md + b.non_demand_md
        assert net_a == pytest.approx(net_b, abs=2e-2)


def test_levies_never_exceed_outstanding_transition_debt():
    for hlm in (0.0, 20.0, 30.0):
        s = project_pension_module(
            pension_mode=3, age_legal=64.0, indexation_pensions_pp=0.0, hlm_cdc_annual_md=hlm
        )
        for r in s.rows:
            assert 0.0 <= r.tauk_sweep_md <= r.levy_capacity_md + 1e-9
            assert r.transition_debt_md >= -1e-6
    # More HLM proceeds -> lower memo debt peak and lower debt every year (the debt is not
    # repaid by 2075 since the CapiModel double-count fix, so clearance cannot be compared)
    lo = project_pension_module(
        pension_mode=3, age_legal=64.0, indexation_pensions_pp=0.0, hlm_cdc_annual_md=0.0
    )
    hi = project_pension_module(
        pension_mode=3, age_legal=64.0, indexation_pensions_pp=0.0, hlm_cdc_annual_md=30.0
    )
    assert hi.peak_debt_md < lo.peak_debt_md
    for a, b in zip(hi.rows, lo.rows, strict=True):
        assert a.transition_debt_md <= b.transition_debt_md + 1e-6


def test_tiers_and_demand_use_the_net_saving(panel, reference):
    """The 2040 tiers equal the balance causes, and demand falls by the net cut, not the gross."""
    levers = {
        "indexation_pensions": -2.5,
        "pension_mode": 1.0,
        "travail_assurance_chomage": -15.0,
        "cotis_patronales_delta": -3.5,  # its jobs save unemployment benefits
    }
    res = _run(panel, reference, levers)
    row = res.apu_rows[14]
    scale = gdp_index(2040)
    causes = row.cause_ex_ante_vs_ref_md + row.cause_behav_vs_ref_md + row.cause_supply_vs_ref_md
    tiers = res.tier_breakdown_2040_md
    total = sum(v for k, v in tiers.items() if k != "tier3_haircut")
    assert total == pytest.approx(causes / scale, abs=0.05)
    # Demand: multiplier x yearly change of the net ex-ante effect, as a share of GDP
    level, expected = 0.0, 0.0
    for r in res.apu_rows[:15]:
        ratio = r.ex_ante_md / r.yb_md
        expected = DEMAND_PERSISTENCE_LAMBDA * expected + FISCAL_MULTIPLIER * (ratio - level)
        level = ratio
    assert row.yd_pct == pytest.approx(-100.0 * expected, abs=1e-3)
