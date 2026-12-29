"""Legal age that follows life expectancy: in every reform, unless switched off."""

from __future__ import annotations

import numpy as np
import pytest

from france_2040.engine_comparison import _run as run_for_comparison
from france_2040.macro import age_indexation
from france_2040.macro.age_indexation import (
    is_reform,
    life_expectancy_at_60,
    share_for,
    years_added_for_generation,
    years_added_in,
)
from france_2040.parameters import AGE_INDEX_STANDARD_SHARE, GROWTH_EFFECT_RANGES
from france_2040.population import build_population
from france_2040.population.dynamics import death_rates
from france_2040.population.retirement import legal_age_change, retirement
from france_2040.presets import PRESET_BY_ID, PRESETS
from france_2040.simulator import SimulationRequest, reference_request_for, run_simulation

FULL = PRESET_BY_ID["paquet_complet_2040"]


def _run(levers, **kw):
    return run_simulation(SimulationRequest(dict(levers), {}, **kw), age_panel=False)


def test_life_expectancy_uses_the_death_rates_of_the_population():
    for year in (2026, 2040, 2056):
        survivors = [np.cumprod(1.0 - death_rates(w, year)[60:]).sum() + 0.5 for w in (True, False)]
        assert life_expectancy_at_60(year) == pytest.approx(np.mean(survivors), abs=1e-9)
    assert 26.0 < life_expectancy_at_60(2026) < 27.0
    assert life_expectancy_at_60(2090) == life_expectancy_at_60(2070)


def test_generations_up_to_1969_are_not_touched_and_the_age_never_falls():
    generations = np.arange(1950, 2005)
    for age in (62.0, 64.0, 66.5):
        added = years_added_for_generation(generations, age, 2.0 / 3.0)
        assert np.all(added[generations <= 1969] == 0.0)
        assert np.all(np.diff(added) >= 0.0)
    gain = life_expectancy_at_60(2056) - life_expectancy_at_60(2034)
    assert years_added_in(2056, 65.0, 2.0 / 3.0) == pytest.approx(2.0 / 3.0 * gain)
    assert 65.0 + years_added_in(2056, 65.0, 2.0 / 3.0) == pytest.approx(66.3, abs=0.05)


def test_standard_in_every_reform_and_only_in_reforms():
    for p in PRESETS:
        share = SimulationRequest(p.levers, p.financement).age_index_share
        assert share == (AGE_INDEX_STANDARD_SHARE if p.levers else 0.0)
    assert not is_reform({"age_legal": 64.0, "tva_normal": 0.0, "ir_plafond_qf": 1.0})
    assert share_for({"tva_normal": 1.0}, 0.0) == 0.0  # switched off
    assert share_for({}, 0.5) == 0.5  # alone, on purpose
    request = SimulationRequest(FULL.levers, FULL.financement)
    assert reference_request_for(request).age_index_share == 0.0
    for wrong in (-0.1, 1.5, float("nan")):
        with pytest.raises(ValueError, match="age_indexation"):
            share_for({}, wrong)


def test_the_two_models_are_compared_without_it():
    rows = run_for_comparison({"age_legal": 65.0}, None)
    fixed = _run({"age_legal": 65.0}, age_indexation=0.0)
    assert rows[2056].debt_pct_gdp == pytest.approx(fixed.apu_rows[-1].debt_pct_gdp, abs=1e-9)


def test_accounts_book_the_years_reached_at_the_price_of_the_lever():
    fixed, moving = _run({"age_legal": 65.0}, age_indexation=0.0), _run({"age_legal": 65.0})
    a, b = fixed.pension_summary.rows, moving.pension_summary.rows
    added = [moving.request.years_added_in(r.year) for r in b]
    for x, y, years in zip(a, b, added):
        # From 2034 one year of age has its full yield: the years added cost as much each
        full = x.age_effect_md if x.year >= 2034 else 0.0
        assert y.age_effect_md - x.age_effect_md == pytest.approx(full * years, abs=1e-6)
    assert added[2033 - 2026] == 0.0 < added[2040 - 2026] < 0.5
    per_year = GROWTH_EFFECT_RANGES["age_legal"][1]
    extra = [
        m - f
        for f, m in zip(*(r.supply_by_year_pct["age_legal_participation"] for r in (fixed, moving)))
    ]
    assert extra == pytest.approx([per_year * v for v in added[: len(extra)]], abs=1e-9)


def test_below_current_law_the_years_added_undo_the_cost():
    fixed, moving = _run({"age_legal": 63.0}, age_indexation=0.0), _run({"age_legal": 63.0})
    assert fixed.pension_summary.rows[30].age_effect_md < 0.0
    # 63 plus 1.3 years is above 64: the cost has become a saving
    assert moving.pension_summary.rows[30].age_effect_md > 0.0


def test_a_fall_in_life_expectancy_does_not_lower_the_age(monkeypatch):
    fall = np.linspace(26.0, 30.0, 45)
    fall[20:25] = 25.0  # five bad years, 2046 to 2050
    monkeypatch.setattr(age_indexation, "_life_expectancy", lambda: fall)
    age_indexation._highest_so_far.cache_clear()
    try:
        added = years_added_in(np.arange(2034, 2071), 65.0, 1.0)
    finally:
        age_indexation._highest_so_far.cache_clear()
    assert np.all(np.diff(added) >= 0.0) and added[-1] == pytest.approx(30.0 - fall[8])
    assert added[2048 - 2034] == added[2045 - 2034]


def test_an_age_under_62_counts_as_62_in_the_savings_too():
    low, floor = _run({"age_legal": 61.0}), _run({"age_legal": 62.0})
    for a, b in zip(low.pension_summary.rows, floor.pension_summary.rows):
        assert a.age_effect_md == pytest.approx(b.age_effect_md, abs=1e-9)


def test_it_brings_no_growth_in_the_very_pessimistic_case():
    kw = {"band": "prudent", "sigma_zero_floor": True}
    fixed, moving = _run(FULL.levers, age_indexation=0.0, **kw), _run(FULL.levers, **kw)
    assert moving.apu_rows[-1].ys_pct == pytest.approx(fixed.apu_rows[-1].ys_pct, abs=1e-9)
    assert moving.apu_rows[-1].debt_pct_gdp < fixed.apu_rows[-1].debt_pct_gdp


def test_people_leave_later_by_the_years_added_except_the_unfit():
    u, woman = (np.arange(2_000) + 0.5) / 2_000, np.zeros(2_000, dtype=bool)
    born = np.full(u.size, 1990)
    before, route = retirement(u, woman, born, 65.0)
    after, _ = retirement(u, woman, born, 65.0, index_share=2.0 / 3.0)
    added = float(years_added_for_generation(1990, 65.0, 2.0 / 3.0))
    later = after - before
    assert np.all(later >= -1e-9) and later.max() <= added + 1e-9
    assert np.all(later[np.isin(route, (0, 2))] == 0.0)  # left before 59, or unfit at 62
    assert np.mean(later > 0.99 * added) > 0.3
    same, _ = retirement(u, woman, np.full(u.size, 1969), 65.0, index_share=2.0 / 3.0)
    assert np.array_equal(same, retirement(u, woman, np.full(u.size, 1969), 65.0)[0])


def test_nobody_moves_before_the_first_generation_reaches_the_age():
    people = build_population(seed=3, n_candidates=400_000, n_common=40_000)
    change = legal_age_change(people, 64.0, index_share=2.0 / 3.0)
    assert not change.status_a.any() and np.array_equal(change.pension_a, people.pension_a)
