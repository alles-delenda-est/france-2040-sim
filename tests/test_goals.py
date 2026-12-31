"""Goals for 2040: the saved figures are those of the packages in the code, and say what the document says."""

from __future__ import annotations

import json

import numpy as np
import pytest

from france_2040.dynamic import goals as G
from france_2040.levers import LEVER_BY_ID
from france_2040.presets import PRESET_BY_ID
from france_2040.uncertainty import NEVER, Outcome


@pytest.fixture(scope="module")
def saved():
    return json.loads((G.DOCS / "goals.json").read_text("utf-8"))


def test_the_document_holds_the_saved_table(saved):
    text = (G.DOCS / "GOALS.md").read_text("utf-8")
    assert G.fill(text, saved) == text
    assert {k: v["label"] for k, v in saved["cases"].items()} == {
        k: v[0] for k, v in G.CASES.items()
    }


def test_searched_packages_stay_within_the_range_of_the_levers():
    for levers in G.SEARCHED.values():
        for name, value in levers.items():
            assert LEVER_BY_ID[name].min_val <= value <= LEVER_BY_ID[name].max_val, name


def test_no_package_reaches_every_goal_as_the_document_says(saved):
    """If this fails, good news: rewrite the answer of docs/GOALS.md."""
    for row in saved["cases"].values():
        median = row["median_vs_2026_pct"] >= G.MEDIAN_GOAL_PCT
        debt = row.get("debt_goal_chance_pct", 0.0) >= 100.0 * G.DEBT_GOAL_CHANCE
        assert not (median and debt)
    best = saved["cases"]["debt_near_108"]
    assert best["under_40_better_off_pct"] > 50.0
    assert best["poverty_line_2026_pct"] < best["poverty_line_2026_now_pct"]
    assert best["lose_65_plus_pct"] > 40.0 > 4.0 * best["lose_under_65_pct"]


def test_the_less_extreme_package_keeps_the_agreed_limits():
    m = G.MODERATE
    assert (m["age_legal"], m["dep_admin_millesfeuille"], m["ir_bareme_delta"]) == (
        65.0,
        8.0,
        -10.0,
    )
    assert (m["cotis_patronales_delta"], m["indexation_pensions"]) == (-4.0, -1.5)
    assert not {"ondam", "dep_regalien_education"} & (m.keys() | G.STEADY_DEBT.keys())
    # The package of the Atlas differs by three measures only
    more = {"pension_mode": 1.0, "age_legal": 67.0, "dep_admin_millesfeuille": 15.0}
    assert G.STEADY_DEBT == m | more


def test_the_less_extreme_package_does_what_the_document_says(saved):
    row, steady = saved["cases"]["moderate"], saved["cases"]["steady_debt"]
    assert row["under_40_better_off_pct"] > 60.0
    assert row["poverty_line_2026_pct"] < row["poverty_line_2026_now_pct"]
    assert row["debt_pct"] > 140.0
    assert row["debt_change_pts"] > 2.0
    assert row["debt_goal_chance_pct"] <= 2.0  # "practically every draw"
    assert abs(steady["debt_change_pts"]) < 0.6


def test_the_lighter_package_of_the_atlas_says_that_debt_misses_the_goal(saved):
    assert "l'objectif de 100 % n'est pas atteint" in PRESET_BY_ID["paquet_allege_2040"].tagline
    assert 115.0 < saved["cases"]["steady_debt"]["debt_pct"] < 125.0


def test_debt_goal_needs_debt_low_falling_and_no_crisis_before():
    i = G.YEAR - G.START_YEAR
    debt = np.full((4, 31), 95.0)
    debt[0, i - 1], debt[1, i - 1], debt[3, i - 1] = 96.0, 94.0, 96.0  # falls, rises, -, falls
    debt[2, i - 1 : i + 1] = 121.0, 120.0  # falls, too high
    crisis = np.array([NEVER, NEVER, NEVER, 2035])
    rest = np.zeros((4, 31))
    out = Outcome(debt, rest, rest, crisis > 2056, crisis, crisis, rest, np.zeros(4))
    assert G.debt_goal(out) == {"debt_falling_chance_pct": 50.0, "debt_goal_chance_pct": 25.0}


def test_savings_on_public_services_by_hand():
    """Administration -15 % 63.0 bn, health -4 % 11.0, education and other State services -5 % 17.5: 91.5 bn,
    or 2,860 € for each of 31.98 million households. The cost of the under-25s measures is not taken off."""
    found = G.services_saved_eur(G.SEARCHED["debt_near_108"], {}, "central")
    assert found == pytest.approx(2_860, abs=10)
    assert G.services_saved_eur({}, {}, "central") == 0
