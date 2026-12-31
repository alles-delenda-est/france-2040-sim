"""Uncertainty study: same draws every time, applied to the real model, with and without reform."""

from __future__ import annotations

import json
from dataclasses import replace

import numpy as np
import pytest

from france_2040 import simulator
from france_2040 import uncertainty as u
from france_2040.config import START_YEAR
from france_2040.macro import apu_e1_e12, growth_effects, reference_path, tax_financing
from france_2040.macro.household_feedback import HouseholdFeedback
from france_2040.presets import PRESET_BY_ID, PRESETS
from france_2040.simulator import SimulationRequest, run_simulation
from france_2040.uncertainty_report import (
    JSON_FILE,
    check_draws,
    documents,
    quoted,
    update_quotes,
)

FLAGSHIP = PRESET_BY_ID["paquet_complet_2040"]
Y2040 = 2040 - START_YEAR


def _flagship(setting=u.MAIN, n=150, **kw):
    return u.run_study(n, setting, presets=[FLAGSHIP.id], **kw)


@pytest.fixture(scope="module")
def main():
    return _flagship(n=400)


def _chances(study):
    return u.probabilities(study.outcomes[FLAGSHIP.id], study.reference, study.draws)


@pytest.mark.parametrize("preset", PRESETS, ids=lambda p: p.id)
def test_central_draw_gives_the_published_accounts(preset):
    """Every changed parameter goes back to its published value, for every year and package."""
    out = u.run_draws(preset.levers, preset.financement, u.central_draw())
    usual = run_simulation(SimulationRequest(preset.levers, preset.financement), age_panel=False)
    for t, row in enumerate(usual.apu_rows):
        assert out.debt_pct[0, t] == pytest.approx(row.debt_pct_gdp, abs=0.011)
        assert out.balance_pct[0, t] == pytest.approx(row.maastricht_balance_pct_gdp, abs=0.0011)
        assert out.gdp_md[0, t] == pytest.approx(row.gdp_md, abs=0.011)
    assert out.stabilised[0] == usual.is_solvent_2056


def test_accounts_without_the_household_panel_are_exactly_the_full_ones():
    request = SimulationRequest(FLAGSHIP.levers, FLAGSHIP.financement)
    full, fast = run_simulation(request), run_simulation(request, age_panel=False)
    assert fast.apu_rows == full.apu_rows
    assert fast.gdp_channels_2040_pct == full.gdp_channels_2040_pct
    assert fast.is_solvent_2056 == full.is_solvent_2056
    assert full.final_panel_summary and not fast.final_panel_summary


def test_same_seed_same_results_and_other_seed_other_results():
    a, b, c = (_flagship(n=20, seed=s).outcomes[FLAGSHIP.id].debt_pct for s in (1, 1, 2))
    assert np.array_equal(a, b)
    assert not np.allclose(a, c)


def test_the_model_gets_its_usual_parameters_back_even_after_an_error():
    watched = [
        (growth_effects, "GROWTH_EFFECT_RANGES"),
        (tax_financing, "TAX_FINANCING"),
        (apu_e1_e12, "EPS_OFFRE"),
        (simulator, "FISCAL_MULTIPLIER"),
        (reference_path, "shared_reference"),
    ]
    before = [getattr(m, n) for m, n in watched]
    draws = u.make_draws(3)
    with pytest.raises(RuntimeError), u.applied(draws, 1):
        assert all(getattr(m, n) is not b for (m, n), b in zip(watched, before, strict=True))
        raise RuntimeError
    assert all(getattr(m, n) is b for (m, n), b in zip(watched, before, strict=True))


def test_reform_and_no_reform_get_the_same_draw():
    draws = u.make_draws(4)
    ref = u.run_draws({}, {}, draws)
    for k in range(4):
        with u.applied(draws, k):
            res = run_simulation(
                u.request_for(FLAGSHIP.levers, FLAGSHIP.financement, draws, k), age_panel=False
            )
        assert [r.yb_md for r in res.apu_rows] == pytest.approx(ref.gdp_md[k])
    assert len({round(x, 2) for x in ref.gdp_md[:, Y2040]}) == 4  # and the draws do differ


def test_published_central_run_is_inside_the_fan(main):
    p = FLAGSHIP
    central = u.run_draws(p.levers, p.financement, u.central_draw())
    fan = u.fans(main.outcomes[p.id], main.reference)
    gdp_ref = u.run_draws({}, {}, u.central_draw()).gdp_md
    for year in (2030, 2040, 2056):
        t = year - START_YEAR
        low, *_, high = fan["debt_pct_gdp"][t]
        assert low < central.debt_pct[0, t] < (np.inf if high is None else high)
        low, *_, high = fan["balance_pct_gdp"][t]
        assert (-np.inf if low is None else low) < central.balance_pct[0, t] < high
        low, *_, high = fan["gdp_vs_no_reform_pct"][t]
        assert low < 100.0 * (central.gdp_md[0, t] / gdp_ref[0, t] - 1.0) < high


def test_low_central_high_are_the_10th_50th_and_90th_percentiles():
    draws = u.make_draws(20_000)
    for item in u.ITEMS:
        got = np.quantile(draws.values[item.id], [0.1, 0.5, 0.9])
        width = max(item.high - item.low, 1e-9)
        assert got == pytest.approx([item.low, item.central, item.high], abs=0.04 * width), item.id


def test_which_effects_move_together():
    def correlation(mode, a, b):
        v = u.make_draws(4000, setting=u.Setting(dependence=mode)).values
        return u.rank_correlation(v[a], v[b])

    contributions, vat = "growth:cotis_patronales_delta", "growth:tva_normal"
    housing, rate = "growth:logement_offre_plu", "new_debt_rate"
    assert correlation("source", contributions, vat) == pytest.approx(1.0)
    assert abs(correlation("source", contributions, housing)) < 0.05
    assert abs(correlation("independent", contributions, vat)) < 0.05
    # Same luck: gains large when costs are small. The state of the world stays apart.
    assert correlation("common", contributions, vat) == pytest.approx(-1.0)
    assert correlation("common", contributions, housing) == pytest.approx(1.0)
    assert abs(correlation("common", contributions, rate)) < 0.05


def test_recessions_match_their_history():
    draws = u.make_draws(20_000)
    assert draws.gap_pct[:, 0].max() == 0.0  # none in 2026
    new = draws.gap_pct[:, 1:] - u.RECESSION_FADE * draws.gap_pct[:, :-1] > 1e-9
    assert new.sum(axis=1).mean() == pytest.approx(30 * u.RECESSION_FREQUENCY, rel=0.03)
    net = draws.gap_pct - draws.boost_pct
    assert net[:, 10:].mean() == pytest.approx(u.AVERAGE_GAP_PCT, abs=0.05)


def test_ordinary_and_bad_luck_change_the_path_without_reform_as_they_should():
    central = u.central_draw()
    usual = u.world_paths(central, 0)

    def changed(**new):
        values = central.values | {k: np.array([v]) for k, v in new.items()}
        return u.world_paths(replace(central, values=values), 0)

    # 0.3 point less growth for 13 years: 1 - (1 - 0.003 / 1.029)^13, or 3.7 % less GDP in 2040
    slow = changed(productivity=0.4)
    assert slow["pib_md"][2040] / usual["pib_md"][2040] == pytest.approx(1 - 0.0372, abs=2e-4)
    # The COR's own variant: pensions at 14.20 % of GDP in 2040 instead of 14.04
    got = slow["solde_primaire_pct"][2040] - usual["solde_primaire_pct"][2040]
    # and thresholds that lag less: 0.04 x (1 - 0.4 / 0.7) point a year for 12 years
    assert got == pytest.approx(-0.16 - 0.04 * 3 / 7 * 12, abs=1e-6)
    # Other spending rising by 0.09 instead of 0.03 point a year, from 2029 to 2040: 0.72 point
    more = changed(other_spending=0.09)
    got = more["solde_primaire_pct"][2040] - usual["solde_primaire_pct"][2040]
    assert got == pytest.approx(-0.72, abs=1e-6)
    # Thresholds that follow pay: 0.04 point a year less, from 2029 to 2040
    got = (
        changed(tax_thresholds=0.0)["solde_primaire_pct"][2040] - usual["solde_primaire_pct"][2040]
    )
    assert got == pytest.approx(-0.48, abs=1e-6)


@pytest.mark.parametrize(
    ("worse", "better"),
    [
        (u.Setting(savings_fixed=0.0), u.Setting(savings_fixed=1.0)),
        (u.Setting(rate_shift=1.0), u.Setting(rate_shift=-1.0)),
        (u.Setting(good_years=False), u.Setting(recessions=False)),
        (u.Setting(cor_growth=True), u.MAIN),
    ],
    ids=["savings", "interest rate", "recessions", "growth"],
)
def test_better_news_raises_the_chances(worse, better):
    low, high = _flagship(worse), _flagship(better)
    a, b = _chances(low), _chances(high)
    for goal in ("debt_stabilised", "no_restructuring", "deficit_under_3_in_2056"):
        assert a[goal] <= b[goal], goal
    assert a["debt_stabilised"] < b["debt_stabilised"]
    pid = FLAGSHIP.id
    assert np.all(low.outcomes[pid].debt_pct[:, -1] >= high.outcomes[pid].debt_pct[:, -1])


@pytest.mark.parametrize("item", u.ITEMS, ids=lambda i: i.id)
def test_every_input_reaches_the_model_in_the_right_direction(item):
    """Moved alone from low to high, on a package that uses every tax and keeps few of its savings."""
    if item.id == "unemployment_2040":  # only used by the employment goal
        return
    levers = FLAGSHIP.levers | {"ir_bareme_delta": 5.0}
    levers |= {"services_concurrence": 1.0, "emploi_jeunes": 1.0}

    def debt(value):
        draw = u.central_draw(savings_share=0.2)
        draw.values[item.id] = np.array([value])
        return u.run_draws(levers, FLAGSHIP.financement, draw).debt_pct[0, -1]

    good = item.good or (+1 if item.id in ("productivity", "tax_take", "tax_thresholds") else -1)
    assert good * (debt(item.low) - debt(item.high)) > 0.05


def test_no_goal_is_reached_after_a_restructuring(main):
    ref = main.reference
    early = ref.crisis_year < 2056
    assert early.any()
    for goal in u.GOALS:
        if goal.id in ("debt_stabilised", "deficit_under_3_in_2056", "no_restructuring"):
            assert not goal.reached(ref, ref, main.draws)[early].any(), goal.id
    # Even when the figures after 2035 look good
    good = np.zeros((1, u.N_YEARS))
    fine = u.Outcome(
        good + 50, good, good + 1, good[:, 0] > 1, np.array([2035]), np.array([2035]), good, good
    )
    assert u.stabilised_in(fine, 2031)[0] and not u.stabilised_in(fine, 2040)[0]
    assert not u.debt_below_2026_in(fine, 2040)[0]
    chances = {g.id: g.reached(fine, fine, main.draws) for g in u.GOALS if "deficit" in g.id}
    assert [bool(x[0]) for x in chances.values()] == [True, False, False]  # 2030, 2040, 2056
    assert not next(g for g in u.GOALS if g.id == "debt_below_today_2040").reached(fine, fine, None)
    assert u.fans(ref, ref)["debt_pct_gdp"][-1][2] is None  # most draws have been restructured
    assert u.fans(ref, ref)["debt_pct_gdp"][0][2] is not None


def test_goals_by_hand():
    """No reform, central values: 16 % richer per head at best, still far below Germany today."""
    ref = u.run_draws({}, {}, u.central_draw())
    # Growth 0.4, 0.66, then 1.05 % for 13 years = 1.1575; 69.73 M people against 69.00 M
    expected = 1.004 * 1.0066 * 1.0105**13 * 68.998 / 69.732 * 40_716 / 48_622
    assert u.per_head_vs_germany_today(ref.gdp_md)[0] == pytest.approx(expected, abs=1e-3)
    # 75.4 % in 2025, times the COR's rise of 3.1 %
    rate = u.employment_rate_2040(ref, u.central_draw())[0]
    assert rate == pytest.approx(75.4 * 0.71439 / 0.69299, abs=1e-6)


def test_rank_correlation_and_importance():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    assert u.rank_correlation(x, x**3) == pytest.approx(1.0)
    assert u.rank_correlation(x, -x) == pytest.approx(-1.0)
    assert u.rank_correlation(np.ones(4), x) == 0.0
    draws = u.make_draws(500)
    found = u.importance(draws, 3.0 * draws.values["new_debt_rate"] + draws.values["multiplier"])
    assert found[0]["input"] == "new_debt_rate"


def test_the_household_loop_can_be_plugged_in(main):
    draws, p = u.make_draws(3), FLAGSHIP
    usual = u.run_draws(p.levers, p.financement, draws)
    same = HouseholdFeedback(yield_ratio={"tva_normal": [1.0] * u.N_YEARS})
    got = u.run_draws(p.levers, p.financement, draws, households=same)
    assert np.allclose(got.debt_pct, usual.debt_pct, atol=0.02)  # the draw still moves it
    less = HouseholdFeedback(yield_ratio={"tva_normal": [0.5] * u.N_YEARS})
    worse = u.run_draws(p.levers, p.financement, draws, households=less)
    assert np.all(worse.debt_pct[:, Y2040] > usual.debt_pct[:, Y2040])

    out, ref = main.outcomes[p.id], main.reference
    assert u.probabilities(out, ref, main.draws)["poverty_2040"] is None
    supplied = u.HouseholdDraws(range(4), np.array([1.0, -1, 2, 3]), np.array([0.1, 0.2, -1, 0.3]))
    got = u.probabilities(out, ref, main.draws, supplied)
    assert (got["median_income_2040"], got["poverty_2040"]) == (75.0, 25.0)


def test_published_file_and_document_match_the_model():
    """After a change to the model: ``python -m france_2040.uncertainty_report``."""
    data = json.loads(JSON_FILE.read_text("utf-8"))
    assert check_draws() == pytest.approx(data["check_debt_2040"], abs=0.02)
    for path, text in documents().items():
        assert path.read_text("utf-8") == text, path.name


def test_quoted_figures_are_filled_and_a_wrong_name_is_an_error():
    data = json.loads(JSON_FILE.read_text("utf-8"))
    text = "a <!-- v:stabilised -->?<!-- /v --> b"
    chance = data["packages"][FLAGSHIP.id]["probability_pct"]["debt_stabilised"]
    assert update_quotes(text, quoted(data)) == text.replace("?", f"{chance:.0f} %")
    with pytest.raises(ValueError, match="stabilized"):
        update_quotes(text.replace("stabilised", "stabilized"), quoted(data))


def test_chances_by_date_end_with_the_usual_test(main):
    out = main.outcomes[FLAGSHIP.id]
    assert np.array_equal(u.stabilised_in(out, 2056), out.stabilised)
    early, late = (u.stabilised_in(out, y).mean() for y in (2036, 2056))
    assert early > late + 0.1  # stabilised first, then undone by rising costs
    assert not u.stabilised_in(main.reference, 2050)[main.reference.crisis_year <= 2050].any()
    lower = u.debt_below_2026_in(out, 2040)
    assert np.array_equal(lower, out.debt_pct[:, Y2040] < out.debt_pct[:, 0])


def test_recessions_cost_more_than_good_years_bring_back():
    """0.83 point of deficit per point lost, 0.60 per point above trend. Same rate: chances rise."""
    draws = replace(
        u.central_draw(),
        values=u.central_draw().values,
        gap_pct=np.full((1, u.N_YEARS), 2.0),
        scar_pct=np.zeros((1, u.N_YEARS)),
        boost_pct=np.full(u.N_YEARS, 1.0),
        budget_pts=np.full((1, u.N_YEARS), 0.5),
    )
    usual = u.world_paths(u.central_draw(), 0)["solde_primaire_pct"][2040]
    got = u.world_paths(draws, 0)["solde_primaire_pct"][2040]
    assert got == pytest.approx((usual - 2 * 0.83 + 1 * 0.60 + 0.5) / 0.99)
    main = _chances(_flagship(n=400))["debt_stabilised"]
    for kinder in (u.Setting(recession_cost=0.60), u.Setting(good_year_gain=0.83)):
        assert _chances(_flagship(kinder, n=400))["debt_stabilised"] > main


def test_budget_surprises_match_their_history():
    pts = u.make_draws(20_000).budget_pts
    assert abs(pts.mean()) < 0.02 and pts[:, 0].max() == 0.0
    changes = pts[:, 1:] - u.BUDGET_SHOCK_FADE * pts[:, :-1]
    assert changes.std() == pytest.approx(u.BUDGET_SHOCK_PTS, rel=0.02)
    assert not u.make_draws(10, setting=u.Setting(budget_shocks=False)).budget_pts.any()


def test_education_variant_adds_half_a_point_by_2037():
    central = u.central_draw()
    variant = replace(central, setting=u.Setting(education_fall=True))
    usual, got = (u.world_paths(d, 0)["solde_primaire_pct"] for d in (central, variant))
    assert [got[y] - usual[y] for y in (2027, 2028, 2032, 2037, 2056)] == pytest.approx(
        [0.0, 0.05, 0.25, 0.5, 0.5]
    )


def test_one_input_held_low_then_high():
    draws = u.make_draws(50)
    low, high = (u.with_factor_at(draws, "labour_supply", end) for end in ("low", "high"))
    for lever in ("growth:cotis_patronales_delta", "growth:csg_activite_delta"):
        assert set(low.values[lever]) == {u.ITEM_BY_ID[lever].low}
        assert set(high.values[lever]) == {u.ITEM_BY_ID[lever].high}
    assert np.array_equal(low.values["new_debt_rate"], draws.values["new_debt_rate"])
    assert np.flatnonzero(u.around_percentile(np.arange(100), 10.0)).tolist() == list(range(5, 15))
