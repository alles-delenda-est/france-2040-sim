"""Long-run growth effects: hand-checkable worked examples, signs and the reader's options."""

from __future__ import annotations

import pytest

from france_2040.cli import build_atlas_payload
from france_2040.config import EPS_OFFRE, GDP_2026_MD
from france_2040.levers import LEVER_BY_ID
from france_2040.macro.growth_effects import (
    CHANNELS,
    CORPORATE_CHANNEL,
    GAIN_SIZE,
    JOBS_CHANNEL,
    by_channel,
    growth_effects_pct,
    jobs_effects_pct,
)
from france_2040.macro.tax_financing import gdp_cost_pct_per_pt, project_tax_financing
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import (
    GROWTH_EFFECT_RANGES,
    HOUSING_FULL_INTENSITY_STARTS_PER_YEAR,
    JOBS_EFFECT_RANGES,
    PARAMETER_CATALOGUE,
    SHARED_YIELD_TO_2026,
    UNEMPLOYMENT_BENEFITS_PER_GDP_PCT,
)
from france_2040.presets import PRESET_BY_ID
from france_2040.shared_assumptions import shared_value
from france_2040.simulator import SimulationRequest, run_simulation

FLOOR = {"band": "prudent", "ai_enabled": False, "sigma_zero_floor": True, "tier3_haircut": 0.5}


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


def _run(panel, levers, financement=None, **kw):
    """One reform at a time: without the link between legal age and life expectancy that comes with every
    reform (tests/test_age_indexation.py)."""
    kw = {"age_indexation": 0.0} | kw
    return run_simulation(
        SimulationRequest(levers=levers, financement=financement or {}, **kw), panel=panel
    )


# Full package, % of GDP. Example, central band: employer contributions 3.5 pts x 0.18 = 0.63,
# relief redesign 0.10, unemployment insurance 15 % x 0.032 = 0.48, so 1.21 in all. VAT: 3 points
# plus 0.360 to finance the relief (2.14 / 0.77 / 7.71, so that 2.14 is left after fraud and
# indexation), x 0.12 = 0.403; CSG 1.5 x 0.34 = 0.51.
WORKED = {
    #                     labour  age   housing corp. energy immig. services young  VAT + CSG
    "very pessimistic": (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.4485),
    "prudent": (0.670, 0.75, 0.05, 0.08, 0.0, 0.0, 0.0, 0.0, -1.4485),
    "central": (1.210, 1.25, 0.08, 0.20, 0.10, 0.15, 0.0, 0.0, -0.913),
    "ambitieux": (1.950, 1.75, 0.60, 0.40, 0.30, 0.3375, 0.0, 0.0, -0.535),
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


# Jobs, same package: employer contributions 3.5 pts x 0.12 = +0.42, CSG 1.5 x 0.16 = -0.24, VAT
# 0 in the central case and 3.360 x 0.08 = -0.269 in the high one.
WORKED_JOBS = {
    "very pessimistic": -0.269 - 1.5 * 0.32,
    "prudent": 3.5 * 0.06 - 0.269 - 1.5 * 0.32,
    "central": 0.42 - 0.24,
    "ambitieux": 3.5 * 0.25 - 1.5 * 0.08,
}


@pytest.mark.parametrize("case", WORKED_JOBS)
def test_full_package_worked_example_for_jobs(case):
    p = PRESET_BY_ID["paquet_complet_2040"]
    worst = case == "very pessimistic"
    got = jobs_effects_pct(
        p.levers,
        "prudent" if worst else case,
        vat_financing_md=2.14 / 0.77,
        very_pessimistic=worst,
    )
    assert sum(got.values()) == pytest.approx(WORKED_JOBS[case], abs=6e-4)


def test_jobs_also_save_unemployment_benefits(panel):
    """One point less of employer contributions, in the long run:
    | step                            | calculation                           | result          |
    | jobs                            | 0.12 % of GDP                         |                 |
    | unemployment                    | 0.12 / (0.85 / 0.918)                 | -0.13 point     |
    | benefits saved                  | 0.13 x 37.2 bn / 8.2, net of 21 % tax | 0.016 % of GDP  |"""
    ref = _run(panel, {}, ai_enabled=False)
    res = run_simulation(
        SimulationRequest(
            levers={"cotis_patronales_delta": -1.0}, financement={}, age_indexation=0.0
        ),
        panel=panel,
        reference_result=ref,
    )
    last = res.apu_rows[-1]
    assert last.ys_pct == pytest.approx(0.18 + 0.12, abs=1e-4)
    points = 0.12 / (0.85 / (1 - 0.082))
    saved = points * 37.2 / 8.2 * 0.79 / 2991 * 100
    assert 0.12 * UNEMPLOYMENT_BENEFITS_PER_GDP_PCT == pytest.approx(saved)
    assert saved == pytest.approx(0.0155, abs=1e-4)
    assert last.cause_behav_vs_ref_md == pytest.approx(saved / 100 * last.yb_md, rel=1e-3)
    # They follow the jobs: half of them after 4 of the 8 years
    y2030 = res.apu_rows[4]
    assert y2030.cause_behav_vs_ref_md == pytest.approx(saved / 200 * y2030.yb_md, abs=6e-4)


def test_unemployment_insurance_and_legal_age_are_not_counted_twice():
    """Their growth effect is already an effect on jobs."""
    assert not {"travail_assurance_chomage", "age_legal"} & JOBS_EFFECT_RANGES.keys()
    assert not any(
        jobs_effects_pct(
            {"travail_assurance_chomage": -10.0, "age_legal": 65.0}, "central"
        ).values()
    )


def test_transition_tax_costs_jobs_over_ten_years():
    """A constant CSG point: hours close 1/5 of the gap each year, jobs 1/10."""
    assert shared_value("emploi.u.lag.coin") == 10
    csg = project_tax_financing("csg", [17.0 * 0.997] * 40, [1.0] * 40)
    assert csg[0].points == pytest.approx(1.0)
    assert csg[0].jobs_gdp_pct == pytest.approx(-0.016)
    assert csg[0].supply_gdp_pct == pytest.approx(-0.34 / 5 - 0.016)
    assert csg[-1].supply_gdp_pct == pytest.approx(-0.50, abs=3e-3)
    vat = project_tax_financing("tva", [7.5] * 40, [1.0] * 40)
    assert all(y.jobs_gdp_pct == 0.0 for y in vat)


def test_simulator_uses_these_effects_including_the_financing_taxes(panel):
    p = PRESET_BY_ID["paquet_complet_2040"]
    res = _run(panel, p.levers, p.financement)
    channels = tuple(res.gdp_channels_2040_pct[c] for c in CHANNELS)
    # The worked example gives lasting effects; in 2040 only the corporate one is incomplete (80 %)
    reached = {c: 0.8 if c == CORPORATE_CHANNEL else 1.0 for c in CHANNELS}
    expected = [v * reached[c] for c, v in zip(CHANNELS, WORKED["central"], strict=True)]
    assert channels == pytest.approx(expected, abs=2e-3)
    y2040 = res.apu_rows[14]
    jobs = res.gdp_channels_2040_pct[JOBS_CHANNEL]
    assert jobs == pytest.approx(WORKED_JOBS["central"], abs=2e-3)
    assert y2040.ys_pct - y2040.ai_tfp_level_pct == pytest.approx(sum(channels) + jobs, abs=5e-3)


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
    financing = growth_effects_pct({}, "central", vat_financing_md=7.5 * SHARED_YIELD_TO_2026)
    assert financing == pytest.approx(lever)
    csg = growth_effects_pct({}, "central", csg_financing_md=17.0 * SHARED_YIELD_TO_2026)
    assert csg["csg_activite_delta"] == pytest.approx(-0.34)


def test_vat_rise_lowers_long_run_gdp_and_erodes_its_own_yield(panel):
    ref = _run(panel, {}, **FLOOR)
    res = run_simulation(
        SimulationRequest(levers={"tva_normal": 2.0}, financement={}, **FLOOR),
        panel=panel,
        reference_result=ref,
    )
    last, base = res.apu_rows[-1], ref.apu_rows[-1]
    assert last.ys_pct == pytest.approx(-2 * (0.19 + 0.08))  # hours, and jobs in the high case
    # The balance loses about 0.44 euro per euro of lost GDP
    assert last.cause_supply_vs_ref_md == pytest.approx(-EPS_OFFRE * 0.0054 * base.yb_md, rel=1e-3)
    assert last.maastricht_balance_md > base.maastricht_balance_md


def test_effects_build_up_over_eight_years(panel):
    """One VAT point costs 0.12 % of GDP in the long run: 0.015 more each year from 2027 to 2034."""
    rows = _run(panel, {"tva_normal": 1.0}, ai_enabled=False).apu_rows
    path = {r.year: r.ys_pct for r in rows}
    assert path[2026] == 0.0
    assert path[2027] == pytest.approx(-0.015, abs=1e-4)
    assert path[2030] == pytest.approx(-0.060, abs=1e-4)
    assert path[2034] == path[2056] == pytest.approx(-0.120, abs=1e-4)


@pytest.mark.parametrize(
    ("levers", "channel"),
    [
        ({"logement_offre_plu": 1.0}, "housing_plu_mobility"),
        ({"cotis_patronales_delta": -2.0}, "labour_wedge"),
        ({"travail_assurance_chomage": -10.0}, "labour_wedge"),
        ({"energie_deregulation": 1.0}, "energy_industrial"),
        ({"immigration_selection": 1.0}, "immigration_mix"),
        ({"age_legal": 66.0}, "age_legal_participation"),
        ({"services_concurrence": 1.0}, "services_competition"),
    ],
)
def test_the_other_reforms_also_take_eight_years(panel, levers, channel):
    res = _run(panel, levers, ai_enabled=False)
    path = {r.year: r.ys_pct for r in res.apu_rows}
    lasting = res.gdp_channels_2040_pct[channel] + res.gdp_channels_2040_pct[JOBS_CHANNEL]
    assert lasting > 0
    assert path[2030] == pytest.approx(lasting / 2, abs=2e-3)
    assert path[2033] < path[2034]
    assert path[2034] == path[2056] == pytest.approx(lasting, abs=2e-3)


def test_work_under_25_builds_up_until_2040_and_costs_money(panel):
    """+0.4 % of GDP in 2040, a straight line from 2027. The 7 bn a year is due even when no job comes."""
    central = _run(panel, {"emploi_jeunes": 1.0}, ai_enabled=False)
    path = {r.year: r.ys_pct for r in central.apu_rows}
    assert path[2033] == pytest.approx(0.2, abs=1e-3)
    assert path[2040] == path[2056] == pytest.approx(0.4, abs=1e-3)
    prudent = _run(panel, {"emploi_jeunes": 1.0}, band="prudent", ai_enabled=False)
    assert all(r.ys_pct == pytest.approx(0.0, abs=1e-9) for r in prudent.apu_rows)
    for res in (central, prudent):
        row = res.apu_rows[14]
        assert row.ex_ante_md == pytest.approx(-7.0 * row.yb_md / GDP_2026_MD, abs=1e-3)


def test_the_corporate_effect_takes_sixteen_years(panel):
    """Nothing for a year, then a straight line: 60 % after ten years (Mésange: 62 %), all in 2043."""
    levers = {"is_impots_prod": -2.0}
    rows = _run(panel, levers, ai_enabled=False).apu_rows
    path = {r.year: r.ys_pct for r in rows}
    assert path[2027] == path[2028] == 0.0  # 2027 is year 0 of the reform
    assert path[2037] == pytest.approx(0.6 * 0.2, abs=1e-4)
    assert path[2040] == pytest.approx(0.8 * 0.2, abs=1e-4)
    assert path[2042] < path[2043]
    assert path[2043] == path[2056] == pytest.approx(0.2, abs=1e-4)


def test_a_cut_financed_by_csg_counts_both_effects(panel):
    """2 points of employer contributions: +0.36. They cost 14.8 bn, so 14.8 / 0.997 bn of CSG,
    or 0.87 point: -0.297."""
    res = _run(panel, {"cotis_patronales_delta": -2.0}, {"cotis_patronales_delta": "csg"})
    ch = res.gdp_channels_2040_pct
    assert ch["labour_wedge"] == pytest.approx(0.36)
    assert ch["household_taxes"] == pytest.approx(-0.34 * 2 * 7.4 / 0.997 / 17.0, abs=1e-3)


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
    lines = (*CHANNELS, JOBS_CHANNEL, "transition_tax", "ai_tfp_level", "cyclical_demand")
    shown = sum(ch[c] for c in lines)
    assert shown == pytest.approx(ch["total_vs_ref_pct"], abs=8e-3)
    # Same points of tax in every band: the cost follows the band's value, 5-year build-up
    # for hours worked and 10-year build-up for jobs
    tax = res.transition_tax
    size = {"prudent": 2, "central": 1, "ambitieux": 0}[case["band"]]
    lever = {"tva": "tva_normal", "csg": "csg_activite_delta"}[kind]
    expected, hours, jobs = [], 0.0, 0.0
    for points in tax["points_by_year"]:
        hours += (-GROWTH_EFFECT_RANGES[lever][size] * points - hours) / 5.0
        jobs += (-JOBS_EFFECT_RANGES[lever][size] * points - jobs) / 10.0
        expected.append(hours + jobs)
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

    # In 2040, 80 % of the lasting effect (0.08, 0.2 and 0.4) is there
    assert [gdp(corporate_effect=s) for s in ("basse", "centrale", "haute")] == [0.064, 0.16, 0.32]
    assert [gdp(band=b) for b in ("prudent", "central", "ambitieux")] == [0.064, 0.16, 0.32]
    assert gdp(corporate_effect="haute", **FLOOR) == 0.0
    with pytest.raises(ValueError, match="corporate_effect"):
        gdp(corporate_effect="forte")


def test_transition_taxes_use_the_same_coefficients(panel):
    assert gdp_cost_pct_per_pt("tva") == (-0.12, 0.0)
    assert gdp_cost_pct_per_pt("csg") == (-0.34, -0.16)
    p = PRESET_BY_ID["paquet_complet_variante_chili"]

    def sigma(kind, **kw):
        res = _run(panel, p.levers, p.financement, pension_transition_financement=kind, **kw)
        # The transition tax is not counted a second time in the levers' channel
        borrowed = _run(panel, p.levers, p.financement, **kw)
        for channel in ("household_taxes", JOBS_CHANNEL):
            levers_only = borrowed.gdp_channels_2040_pct[channel]
            assert res.gdp_channels_2040_pct[channel] == levers_only
        return res.transition_tax["params"]["sigma_gdp_pct_per_pt"]

    assert sigma("csg") == pytest.approx(-0.34 - 0.16)
    assert sigma("tva", **FLOOR) == pytest.approx(-0.19 - 0.08)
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
    jobs = [p for p in PARAMETER_CATALOGUE if p.category == "jobs"]
    assert sorted((p.bounds[0], p.value, p.bounds[1]) for p in jobs) == sorted(
        JOBS_EFFECT_RANGES.values()
    )
    # IMF WP/25/104: all business-regulation reforms together, at most 0.7 % of GDP
    permits = ("logement_offre_plu", "energie_deregulation", "services_concurrence")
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
        assert [o["gdp_effect_2040_pct"] for o in options.values()] == [0.064, 0.16, 0.32]
        shown = sc["bands"][band]["apu_rows"][-1]["debt_pct_gdp"]
        assert options[GAIN_SIZE[band]]["years"][-1]["debt_pct_gdp"] == shown
