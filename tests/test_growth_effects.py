"""Long-run growth effects: hand-checkable worked examples, signs and the reader's options."""

from __future__ import annotations

import pytest

from france_2040.cli import build_atlas_payload
from france_2040.config import EPS_OFFRE
from france_2040.levers import LEVER_BY_ID
from france_2040.macro.growth_effects import (
    CHANNELS,
    GAIN_SIZE,
    by_channel,
    growth_effects_pct,
)
from france_2040.macro.tax_financing import TAX_FINANCING
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import (
    GROWTH_EFFECT_RANGES,
    HOUSING_FULL_INTENSITY_STARTS_PER_YEAR,
    PARAMETER_CATALOGUE,
)
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import SimulationRequest, run_simulation

FLOOR = {"band": "prudent", "ai_enabled": False, "sigma_zero_floor": True, "tier3_haircut": 0.5}


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


def _run(panel, levers, financement=None, **kw):
    return run_simulation(
        SimulationRequest(levers=levers, financement=financement or {}, **kw), panel=panel
    )


# Full package, % of GDP. Example, central band: employer contributions 3.5 pts x 0.18 = 0.63,
# relief redesign 0.10, unemployment insurance 15 % x 0.032 = 0.48, so 1.21 in all. VAT: 3 points
# plus 0.371 to finance the relief (2.14 / 0.77 / 7.5, so that 2.14 is left after fraud and
# indexation), x 0.12 = 0.404; CSG 1.5 x 0.24 = 0.36.
WORKED = {
    #                     labour  age   housing corp. energy immig.  VAT + CSG
    "very pessimistic": (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.210),
    "prudent": (0.670, 0.75, 0.05, 0.08, 0.0, 0.0, -1.210),
    "central": (1.210, 1.25, 0.08, 0.20, 0.10, 0.15, -0.764),
    "ambitieux": (1.950, 1.75, 0.60, 0.40, 0.30, 0.3375, -0.446),
}


@pytest.mark.parametrize("case", WORKED)
def test_full_package_worked_example(case):
    p = PRESET_BY_ID["paquet_complet_2040"]
    worst = case == "very pessimistic"
    got = by_channel(
        growth_effects_pct(
            p.levers,
            "prudent" if worst else case,
            vat_financing_md=2.14 / 0.77,
            very_pessimistic=worst,
        )
    )
    assert tuple(got.values()) == pytest.approx(WORKED[case], abs=6e-4)


def test_simulator_uses_these_effects_including_the_financing_taxes(panel):
    p = PRESET_BY_ID["paquet_complet_2040"]
    res = _run(panel, p.levers, p.financement)
    channels = tuple(res.gdp_channels_2040_pct[c] for c in CHANNELS)
    assert channels == pytest.approx(WORKED["central"], abs=2e-3)
    y2040 = res.apu_rows[14]
    assert y2040.ys_pct - y2040.ai_tfp_level_pct == pytest.approx(sum(channels), abs=5e-3)


@pytest.mark.parametrize("lever", [k for k in GROWTH_EFFECT_RANGES if k != "age_legal"])
def test_a_cut_and_a_rise_mirror_each_other(lever):
    up = growth_effects_pct({lever: 2.0}, "central")
    down = growth_effects_pct({lever: -2.0}, "central")
    assert up[lever] == -down[lever] != 0.0
    assert [k for k, v in up.items() if v] == [lever]


def test_age_legal_growth_effect_floors_at_two_years_below_64():
    """Matches the two-year floor in macro/pensions.py and simulator.py."""
    at_60 = growth_effects_pct({"age_legal": 60.0}, "central")["age_legal"]
    at_62 = growth_effects_pct({"age_legal": 62.0}, "central")["age_legal"]
    assert at_60 == at_62 == pytest.approx(-2.0 * GROWTH_EFFECT_RANGES["age_legal"][1])


@pytest.mark.parametrize(
    "lever", ["tva_normal", "csg_activite_delta", "ir_bareme_delta", "is_impots_prod"]
)
def test_tax_rises_lower_gdp_most_in_the_pessimistic_bands(lever):
    cost = {b: growth_effects_pct({lever: 1.0}, b)[lever] for b in GAIN_SIZE}
    assert cost["prudent"] < cost["central"] < cost["ambitieux"] < 0.0
    worst = growth_effects_pct({lever: 1.0}, "prudent", very_pessimistic=True)[lever]
    assert worst == cost["prudent"]
    # ... while a cut of the same tax brings nothing in the very pessimistic case
    assert growth_effects_pct({lever: -1.0}, "prudent", very_pessimistic=True)[lever] == 0.0


def test_financing_a_cut_with_vat_costs_as_much_growth_as_the_vat_lever():
    lever = growth_effects_pct({"tva_normal": 1.0}, "central")
    financing = growth_effects_pct({}, "central", vat_financing_md=7.5)
    assert financing == pytest.approx(lever)
    csg = growth_effects_pct({}, "central", csg_financing_md=17.0)
    assert csg["csg_activite_delta"] == pytest.approx(-0.24)


def test_vat_rise_lowers_long_run_gdp_and_erodes_its_own_yield(panel):
    ref = _run(panel, {}, **FLOOR)
    res = run_simulation(
        SimulationRequest(levers={"tva_normal": 2.0}, financement={}, **FLOOR),
        panel=panel,
        reference_result=ref,
    )
    last, base = res.apu_rows[-1], ref.apu_rows[-1]
    assert last.ys_pct == pytest.approx(-2 * 0.19)
    # The balance loses about 0.44 euro per euro of lost GDP
    assert last.cause_supply_vs_ref_md == pytest.approx(-EPS_OFFRE * 0.0038 * base.yb_md, rel=1e-3)
    assert last.maastricht_balance_md > base.maastricht_balance_md


def test_effects_build_up_over_eight_years(panel):
    """One VAT point costs 0.12 % of GDP in the long run: 0.015 more each year from 2027 to 2034."""
    rows = _run(panel, {"tva_normal": 1.0}, ai_enabled=False).apu_rows
    path = {r.year: r.ys_pct for r in rows}
    assert path[2026] == 0.0
    assert path[2027] == pytest.approx(-0.015, abs=1e-4)
    assert path[2030] == pytest.approx(-0.060, abs=1e-4)
    assert path[2034] == path[2056] == pytest.approx(-0.120, abs=1e-4)


def test_a_cut_financed_by_csg_counts_both_effects(panel):
    """2 points of employer contributions: +0.36. They cost 14.8 bn, so 14.8 / 0.988 bn of CSG,
    or 0.88 point: -0.211."""
    res = _run(panel, {"cotis_patronales_delta": -2.0}, {"cotis_patronales_delta": "csg"})
    ch = res.gdp_channels_2040_pct
    assert ch["labour_wedge"] == pytest.approx(0.36)
    assert ch["household_taxes"] == pytest.approx(-0.24 * 2 * 7.4 / 0.988 / 17.0, abs=1e-3)


@pytest.mark.parametrize(
    "case",
    [{"band": "prudent"}, {"band": "central"}, {"band": "ambitieux"}, FLOOR],
    ids=["prudent", "central", "ambitieux", "very pessimistic"],
)
@pytest.mark.parametrize("kind", ["tva", "csg"])
def test_transition_tax_cost_is_counted_once_and_shown(panel, case, kind):
    p = PRESET_BY_ID["paquet_complet_variante_chili"]
    res = _run(panel, p.levers, p.financement, pension_transition_financement=kind, **case)
    ch = res.gdp_channels_2040_pct
    assert ch["transition_tax"] < 0.0
    # The lines of the Atlas breakdown add up to the GDP gap of 2040
    shown = sum(ch[c] for c in (*CHANNELS, "transition_tax", "ai_tfp_level", "cyclical_demand"))
    assert shown == pytest.approx(ch["total_vs_ref_pct"], abs=8e-3)
    # Same points of tax in every band: the cost follows the band's value, 5-year build-up
    tax = res.transition_tax
    size = {"prudent": 2, "central": 1, "ambitieux": 0}[case["band"]]
    lever = {"tva": "tva_normal", "csg": "csg_activite_delta"}[kind]
    expected, level = [], 0.0
    for points in tax["points_by_year"]:
        level += (-GROWTH_EFFECT_RANGES[lever][size] * points - level) / 5.0
        expected.append(level)
    assert tax["supply_gdp_pct_by_year"] == pytest.approx(expected, abs=3e-3)
    # Borrowing raises no tax
    assert _run(panel, p.levers, p.financement).gdp_channels_2040_pct["transition_tax"] == 0.0


def test_very_pessimistic_case_is_worse_than_the_prudent_band(panel):
    p = PRESET_BY_ID["paquet_complet_2040"]
    prudent = _run(panel, p.levers, p.financement, band="prudent")
    worst = _run(panel, p.levers, p.financement, **FLOOR)
    assert worst.apu_rows[-1].gdp_md < prudent.apu_rows[-1].gdp_md
    assert worst.apu_rows[-1].debt_pct_gdp > prudent.apu_rows[-1].debt_pct_gdp


def test_corporate_effect_option(panel):
    levers = {"is_impots_prod": -2.0}

    def gdp(**kw):
        return _run(panel, levers, **kw).gdp_channels_2040_pct["corporate_capital_is"]

    assert [gdp(corporate_effect=s) for s in ("basse", "centrale", "haute")] == [0.08, 0.2, 0.4]
    assert [gdp(band=b) for b in ("prudent", "central", "ambitieux")] == [0.08, 0.2, 0.4]
    assert gdp(corporate_effect="haute", **FLOOR) == 0.0
    with pytest.raises(ValueError, match="corporate_effect"):
        gdp(corporate_effect="forte")


def test_transition_taxes_use_the_same_coefficients(panel):
    assert TAX_FINANCING["tva"].sigma_gdp_pct_per_pt == -GROWTH_EFFECT_RANGES["tva_normal"][1]
    assert (
        TAX_FINANCING["csg"].sigma_gdp_pct_per_pt == -GROWTH_EFFECT_RANGES["csg_activite_delta"][1]
    )
    p = PRESET_BY_ID["paquet_complet_variante_chili"]

    def sigma(kind, **kw):
        res = _run(panel, p.levers, p.financement, pension_transition_financement=kind, **kw)
        # The transition tax is not counted a second time in the levers' channel
        borrowed = _run(panel, p.levers, p.financement, **kw)
        levers_only = borrowed.gdp_channels_2040_pct["household_taxes"]
        assert res.gdp_channels_2040_pct["household_taxes"] == levers_only
        return res.transition_tax["params"]["sigma_gdp_pct_per_pt"]

    assert sigma("csg") == pytest.approx(-0.24)
    assert sigma("tva", **FLOOR) == pytest.approx(-0.19)
    assert sigma("tva_assiette", band="ambitieux") == pytest.approx(-0.07 * 0.53 / 7.5, abs=1e-5)


def test_every_effect_is_catalogued_and_shown_once():
    shown = [lever for levers in CHANNELS.values() for lever in levers]
    assert sorted(shown) == sorted(GROWTH_EFFECT_RANGES)
    entries = [p for p in PARAMETER_CATALOGUE if p.category == "growth"]
    assert sorted((p.bounds[0], p.value, p.bounds[1]) for p in entries) == sorted(
        GROWTH_EFFECT_RANGES.values()
    )
    for low, central, high in GROWTH_EFFECT_RANGES.values():
        assert 0.0 <= low < central < high
    # IMF WP/25/104: all business-regulation reforms together, at most 0.7 % of GDP
    permits = ("logement_offre_plu", "energie_deregulation")
    assert sum(GROWTH_EFFECT_RANGES[k][1] for k in permits) <= 0.7


def test_housing_effect_is_per_100_000_extra_starts():
    """+0.08 % of GDP for 100,000 more homes started each year (decision of 2026-12-24).
    | package       | intensity | extra starts a year | effect on GDP |
    | supply shock  | 0.75      |  75,000             | +0.06 %       |
    | full package  | 1.00      | 100,000             | +0.08 %       |"""
    assert HOUSING_FULL_INTENSITY_STARTS_PER_YEAR == 100_000
    for pid, starts, effect in (
        ("choc_offre_etat", 75_000, 0.06),
        ("paquet_complet_2040", 100_000, 0.08),
    ):
        levers = PRESET_BY_ID[pid].levers
        assert levers["logement_offre_plu"] * HOUSING_FULL_INTENSITY_STARTS_PER_YEAR == starts
        assert growth_effects_pct(levers, "central")["logement_offre_plu"] == pytest.approx(effect)
    # The unit is written wherever the reader meets the lever or its effect
    entry = next(p for p in PARAMETER_CATALOGUE if p.id == "growth_housing")
    for text in (entry.label, LEVER_BY_ID["logement_offre_plu"].summary):
        assert "100 000 logements" in text


def test_export_shows_the_corporate_options():
    payload = build_atlas_payload(include_policyengine_microsim=False)
    assert payload["corporate_effect_default"] == GAIN_SIZE
    scenarios = payload["scenarios"]
    assert scenarios["statu_quo"]["corporate_effect_sensitivity"] is None
    assert scenarios["consolidation_classique"]["corporate_effect_sensitivity"] is None
    sc = scenarios["paquet_complet_2040"]
    for band, options in sc["corporate_effect_sensitivity"].items():
        assert [o["gdp_effect_2040_pct"] for o in options.values()] == [0.08, 0.2, 0.4]
        shown = sc["bands"][band]["apu_rows"][-1]["debt_pct_gdp"]
        assert options[GAIN_SIZE[band]]["years"][-1]["debt_pct_gdp"] == shown
