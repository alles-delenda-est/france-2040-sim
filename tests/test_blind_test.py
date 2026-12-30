"""Blind test 2006-2015: protocol kept, right inputs, nothing learnt after the fact, tables up to date."""

from __future__ import annotations

import copy
import hashlib
import json
import re

import numpy as np
import pytest

from france_2040.population import backtest as B
from france_2040.population import blind_test as X
from france_2040.population import dynamics as D
from france_2040.population import households as H
from france_2040.population import retirement as R
from france_2040.population import tables as T
from france_2040.population import work_path as W


@pytest.fixture(scope="module")
def saved():
    return json.loads((B.DOCS / "blind-test.json").read_text("utf-8"))


@pytest.fixture(scope="module")
def after():
    return json.loads((B.DOCS / "blind-test-after.json").read_text("utf-8"))


@pytest.fixture(scope="module")
def text():
    return (B.DOCS / "BLIND_TEST.md").read_text("utf-8")


def test_the_limits_in_the_code_are_those_of_the_protocol(text):
    asked = text[text.index("### What counts as a pass") : text.index("### What cannot be tested")]
    assert f"on at least {X.AGAINST_NO_CHANGE} of the 13" in asked and len(X.BLIND) == 13
    assert f"at least {X.AGAINST_TREND} of the 9" in asked and X.WITHIN == 4
    rows = re.findall(r"^\| (?!Item)([^|]+) \| ([\d.]+) (%|points?) \|$", asked, re.MULTILINE)
    limits = {
        name.strip().replace(" at 60", ", 60"): float(x) / (100.0 if u == "%" else 1.0)
        for name, x, u in rows
    }
    assert limits == {X.ITEMS[k].label: pytest.approx(v) for k, v in X.TOLERANCE.items()}


def test_published_figures_of_2006():
    then = X.published(2006)
    # Census 2006, main indicators: households and people living alone
    assert then["households"] == pytest.approx(26_696_000, rel=1e-3)
    assert then["alone"] == pytest.approx(8_768_000, rel=1e-3)
    assert X.published(1999)["alone"] < then["alone"] < X.published(2015)["alone"]
    # Tax units above 97,500 euros: 493,163 with 100.5 of 781.5 billion euros
    units = X.DATA["tax_units"]["2006"]
    assert units["units_and_income_meur_above"][0][1:] == [493_163, 100_478.6]
    assert units["total"] == [35_633_851, 781_464.8]


def test_the_model_is_left_as_it_was():
    with pytest.raises(ZeroDivisionError), X.world_of_2006("what_happened"):
        assert (H.START_YEAR, D.START_YEAR, W.BASE_YEAR, R.FULL_RATE_AGE) == (2006, 2006, 2006, 65)
        1 / 0  # noqa: B018
    assert (H.START_YEAR, D.START_YEAR, W.BASE_YEAR, R.FULL_RATE_AGE) == (2026, 2026, 2025, 67)
    assert R.legal_age(1969) == 64.0 and "backtest" not in {t.status for t in T.TABLES.values()}
    assert (B.START, B.END) == (2015, 2023)


def test_the_forecast_of_2006_uses_nothing_later(monkeypatch):
    before = X._flows("known_in_2006")
    data = copy.deepcopy(X.DATA)
    for y in range(2006, 2015):
        for sex in ("women", "men"):
            data[f"deaths_per_100000_{sex}"][str(y)] = [1e6] * 111
            data[f"net_arrivals_{sex}"][str(y)] = [1e6] * 106
        data["births_per_10000_women_15_50"][str(y)] = [1e6] * 36
    monkeypatch.setattr(X, "DATA", data)
    assert X._flows("known_in_2006") == before
    assert sum(before["arrivals"]["2010"]) == pytest.approx(100_000.0)
    with X.world_of_2006("known_in_2006"):
        assert W.unemployment(2015) == 4.5
        assert np.all(R.legal_age(np.arange(1940, 1960)) == 60.0)


def test_the_second_run_has_the_law_and_the_unemployment_that_came():
    with X.world_of_2006("what_happened") as arrivals:
        assert W.unemployment(2008) == 7.4 and W.unemployment(2015) == 10.4
        assert R.legal_age(np.array([1950, 1953, 1955])) == pytest.approx(
            [60, 61.167, 62], abs=0.01
        )
        # Without Mayotte, which enters the figures in 2013
        assert 60_000 < sum(arrivals["2013"]) < 120_000
        seen = W.labour_force_change(2015, np.array([57]), np.array([True]))
    with X.world_of_2006("known_in_2006"):
        assert W.labour_force_change(2015, np.array([57]), np.array([True])) == seen


def test_retired_shares_of_2006_agree_with_those_published_for_2010():
    share, kept, young = X._retired_share()
    assert share[:2] == pytest.approx([0.64, 0.76], abs=0.04)
    assert 0.95 < kept < 1.0 and 300 < young < 800 and np.all(np.diff(share) >= 0.0)


def test_the_first_run_is_never_written_again():
    digest = hashlib.sha256((B.DOCS / "blind-test.json").read_bytes()).hexdigest()
    assert digest == "17f06fecd3c1bfcd67d53b92d2195a20ef1280d48bf1464d4891cae2c2bf0d63"


def test_the_saved_results_are_those_of_the_present_rules(after):
    """One small draw against the ten saved. If a rule changes, run the test again:
    python -m france_2040.population.blind_test"""
    results = X.simulate_draws(1, n_candidates=600_000, n_common=80_000)
    rows = {r["item"]: r["what_happened"] for r in after["items"]}
    with B._swapped((B, {"START": 2006, "published": X.published})):
        for item, allowed in {"people": 0.01, "households": 0.02, "pensioners": 0.05}.items():
            got = B.forecast(item, results["start"][item], results["what_happened"][item])[0]
            assert got == pytest.approx(rows[item]["model"], rel=allowed), item
        for item, points in {"aged_65": 0.8, "job_25_49": 2.5, "owners": 2.0}.items():
            got = B.forecast(item, results["start"][item], results["what_happened"][item])[0]
            assert got == pytest.approx(rows[item]["model"], abs=points), item


def test_the_tables_of_the_document_are_those_of_the_results(saved, after, text):
    assert X.verdict(saved["items"])["passed"] == saved["verdict"]["passed"]
    assert B.put_tables(text, X.tables(saved, after)) == text, (
        "run python -m france_2040.population.blind_test --tables-only"
    )
