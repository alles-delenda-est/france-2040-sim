"""The figures of « Et sans réforme ? » and « Et si… » on the Atlas are those of the model and the study."""

import json

import pytest

from france_2040 import web_tables as w
from france_2040.uncertainty import YEARS


@pytest.fixture(scope="module")
def study() -> dict:
    return json.loads(w.STUDY.read_text("utf-8"))


@pytest.fixture(scope="module")
def shown() -> dict:
    return json.loads(w.UNCERTAINTY.read_text("utf-8"))


@pytest.mark.parametrize("path", w.FILES, ids=lambda p: p.name)
def test_files_are_current(path):
    """After a change: ``python -m france_2040.web_tables``."""
    assert json.loads(path.read_text("utf-8")) == json.loads(json.dumps(w.FILES[path]()))


def test_page_and_study_agree(study, shown):
    assert shown["years"] == list(YEARS) and shown["draws"] == study["draws"]["main"]
    # the page names its columns by position: 9 draws out of 10, one out of 2, and the middle
    assert shown["percentiles"] == [5, 25, 50, 75, 95]
    assert set(shown["packages"]) == set(study["packages"])
    for name, package in shown["packages"].items():
        source = study["packages"][name]
        for goal, value in package["chances_pct"].items():
            assert value == source["probability_pct"][goal], (name, goal)
        assert package["debt_percentiles"] == source["fan"]["debt_pct_gdp"]


def test_central_run_beside_the_draws_is_the_one_the_study_compares_with(study, shown):
    at = shown["years"].index(2040)
    for name, package in shown["packages"].items():
        published = study["packages"][name]["published_central_run"]["debt_2040"]["value"]
        assert package["central_run_debt"][at] == pytest.approx(published, abs=0.01), name


def test_every_goal_that_was_computed_is_shown_or_left_out_on_purpose(study):
    computed = {
        k for k, v in study["packages"]["statu_quo"]["probability_pct"].items() if v is not None
    }
    left_out = {"gdp_gain_2040_one_year", "employment_germany_2040"}
    assert computed - set(w.GOALS) == left_out


def test_dates_and_same_effort_are_shown(study, shown):
    full = shown["packages"]["paquet_complet_2040"]
    assert list(full["stabilised_in_pct"]) == ["2036", "2040", "2045", "2050", "2056"]
    assert full["stabilised_in_pct"]["2056"] == full["chances_pct"]["debt_stabilised"]
    spans = [abs(r["p90_pct"] - r["p10_pct"]) for r in full["low_to_high"]]
    assert len(spans) == w.SHOWN_LOW_HIGH and spans == sorted(spans, reverse=True)
    data = json.loads(w.NO_REFORM.read_text("utf-8"))
    assert set(data["same_effort"]) == set(study["packages"]) - {"statu_quo"}
    export = json.loads(w.EXPORT.read_text("utf-8"))["scenarios"]
    for name, row in data["same_effort"].items():  # the package's debt is the one published
        rows = {r["year"]: r for r in export[name]["bands"]["central"]["apu_rows"]}
        for year, debt in row["package_debt"].items():
            published = rows[int(year)]["debt_pct_gdp"]
            assert debt == (None if published is None else pytest.approx(published, abs=0.051))


def test_the_three_crisis_cases_come_together():
    crisis = json.loads(w.NO_REFORM.read_text("utf-8"))["crisis"]
    assert list(crisis) == ["mild", "middle", "severe"]
