"""Backtest 2015-2023: right inputs at the start, nothing learnt after the fact, tables up to date."""

from __future__ import annotations

import copy
import json

import numpy as np
import pytest

from france_2040.population import backtest as B
from france_2040.population import dynamics as D
from france_2040.population import households as H
from france_2040.population import retirement as R
from france_2040.population import tables as T
from france_2040.population import work_path as W

SMALL = {"n_candidates": 600_000, "n_common": 80_000}


@pytest.fixture(scope="module")
def saved():
    return json.loads((B.DOCS / "backtest.json").read_text("utf-8"))


@pytest.fixture(scope="module")
def draw():
    return B.simulate_draws(1, ("known_in_2015",), **SMALL)


def test_published_figures_are_those_of_the_census_and_of_drees():
    then, now = B.published(2015), B.published(2023)
    # Read on Insee's own summary tables (3565598 for 2015, 9005648 and 9005652 for 2023)
    assert then["alone"] == pytest.approx(10_246_180, rel=1e-5)
    assert then["households"] == pytest.approx(29_011_957, rel=1e-5)
    assert (now["alone"], now["people"]) == pytest.approx((12_224_908, 66_681_802), rel=1e-6)
    # Tax units above 100,000 euros: 749,163 in 2015, 1,281,045 in 2023, with 14.2 and 19.7 % of income
    for year, n, share in ((2015, 749_163, 14.22), (2023, 1_281_045, 19.73)):
        assert B._published_shares(B.DATA["tax_units"][str(year)], 100.0 * n)[
            "top_1"
        ] == pytest.approx(share, abs=0.01)


def test_the_model_is_left_as_it_was_after_a_run(draw):
    assert (H.START_YEAR, D.START_YEAR, R.START_YEAR, W.BASE_YEAR) == (2026, 2026, 2026, 2025)
    assert R.legal_age(1969) == 64.0 and W.unemployment(2025) == 7.7
    assert "backtest" not in {t.status for t in T.TABLES.values()}
    assert len(T.INSEE["population_women"]) == 10
    assert D.death_rates(True, 2030)[80] == T.INSEE["deaths_per_100000_women"]["2030"][80] / 1e5
    with pytest.raises(ZeroDivisionError), B.world_of_2015("observed_flows"):
        assert H.START_YEAR == 2015
        1 / 0  # noqa: B018
    assert H.START_YEAR == 2026


def test_the_forecast_made_in_2015_uses_no_later_birth_death_or_arrival(monkeypatch):
    before = B._flows("known_in_2015")
    data = copy.deepcopy(B.DATA)
    for key in ("deaths_per_100000_women", "deaths_per_100000_men", "births_per_10000_women_15_50"):
        for y in range(2015, 2023):
            data[key][str(y)] = [1e6] * len(data[key][str(y)])
    for sex in ("women", "men"):
        for y in range(2015, 2023):
            data[f"net_arrivals_{sex}"][str(y)] = [1e6] * 106
    monkeypatch.setattr(B, "DATA", data)
    assert B._flows("known_in_2015") == before
    assert B._flows("observed_flows") != before


def test_jobs_and_retirement_follow_what_was_published_in_2015():
    """Both variants: observed employment rates must never enter."""
    paths = []
    for variant in B.VARIANTS:
        with B.world_of_2015(variant):
            assert R.legal_age(np.array([1950, 1953, 1955, 1963])) == pytest.approx(
                [60.0, 61.167, 62.0, 62.0], abs=0.01
            )
            # The model counts quarters from the generation of 1960: 167 under the 2014 law
            assert R._QUARTERS[0] == np.interp(1960, R._GENERATIONS, R._QUARTERS) == 167
            assert W.unemployment(2015) == 10.1 and W.unemployment(2025) == 7.0
            change = W.labour_force_change(2023, np.array([30, 57]), np.array([True, True]))
            assert abs(change[0]) < 0.005 and 0.02 < change[1] < 0.04
            paths.append((W.jobseekers_ratio(2023), W.old_workers_ratio(2023), *change))
    assert paths[0] == paths[1]


def test_retired_shares_of_2015_agree_with_the_mean_age_of_retirement():
    """DREES: 61.36 years in 2014, 62.68 in 2022. Not used to move the profile."""
    share, shift, young = B.retired_share_2015()
    assert shift == pytest.approx(62.68 - 61.36, abs=0.25)
    assert np.all(np.diff(share) >= 0.0) and 0.2 < share[0] < 0.45 and 200 < young < 450


def test_the_start_population_matches_2015(draw):
    start, seen = draw["start"], B.published(2015)
    for item in ("people", "households", "alone", "alone_80", "couples_child", "couples_no_child"):
        assert start[item][0] == pytest.approx(seen[item], rel=0.03), item
    # One small draw: five of them give 57.4 to 59.3, 58.4 on average
    assert start["owners"][0] == pytest.approx(seen["owners"], abs=2.2)
    assert start["job_50_64"][0] == pytest.approx(seen["job_50_64"], abs=2.5)
    assert start["aged_65"][0] == pytest.approx(seen["aged_65"], abs=0.5)


def test_the_saved_results_are_those_of_the_present_rules(draw, saved):
    """One small draw against the ten saved. If a rule of ``dynamics.py`` changes, run the backtest
    again: python -m france_2040.population.backtest"""
    rows = {r["item"]: r["known_in_2015"] for r in saved["items"]}
    tight = {"alone": 0.05, "people": 0.01, "households": 0.02, "pensioners": 0.03}
    for item, tolerance in tight.items():
        got = B.forecast(item, draw["start"][item], draw["known_in_2015"][item])[0]
        assert got == pytest.approx(rows[item]["model"], rel=tolerance), item
    for item, points in {
        "at_parents_25_34": 2.5,
        "owners": 2.0,
        "aged_75": 0.8,  # six small draws give 9.6 to 10.2
        "job_25_49": 2.5,  # five small draws give 81.8 to 83.7
    }.items():
        got = B.forecast(item, draw["start"][item], draw["known_in_2015"][item])[0]
        assert got == pytest.approx(rows[item]["model"], abs=points), item


def test_a_model_that_does_not_beat_a_naive_forecast_is_shown_as_such(saved):
    assert B._verdict(1.0, -2.0, 0.1) == "better"
    assert B._verdict(-2.0, 1.0, 0.1) == "worse"
    assert B._verdict(1.0, -1.1, 0.1) == "same"
    for r in saved["items"]:
        for v in B.VARIANTS:
            clearly_worse = (
                abs(r[v]["error"]) > abs(r["error_no_change"]) + r[v]["spread_of_one_draw"]
            )
            assert not clearly_worse or r[v]["against_no_change"] == "worse", r["item"]


def test_the_tables_of_the_document_are_those_of_the_results(saved):
    text = (B.DOCS / "BACKTEST.md").read_text("utf-8")
    assert B.fill(text, saved) == text, (
        "run python -m france_2040.population.backtest --tables-only"
    )
