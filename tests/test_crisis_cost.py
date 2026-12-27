"""What a debt crisis costs, and the orderly alternative (docs/CRISIS_COST.md). Fast: no simulation."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pytest

from france_2040.macro.crisis_cost import (
    KINDS,
    MILD_GDP_PCT,
    SERIES,
    crisis_path,
    decile_income_pct,
    observed_decile_gap_pct,
    observed_gap_pct,
    profile_pct,
)
from france_2040.macro.orderly_adjustment import orderly_adjustment

DOC = Path(__file__).parents[1] / "docs" / "CRISIS_COST.md"
YEARS = range(2026, 2076)


@pytest.mark.parametrize(("kind", "start"), [(None, 2049), ("severe", None), (None, None)])
def test_no_effect_when_off(kind, start):
    path = crisis_path(kind, start, YEARS)
    for series in SERIES:
        assert np.array_equal(getattr(path, series), np.ones(len(YEARS)))


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("start", [2043, 2049])
def test_nothing_before_the_start_year_and_a_loss_from_it(kind, start):
    path = crisis_path(kind, start, YEARS)
    first = path.years.index(start)
    for series in SERIES:
        assert np.all(getattr(path, series)[:first] == 1.0)
    for series in ("gdp", "jobs", "real_wage", "benefits"):
        assert getattr(path, series)[first] < 1.0


def test_the_path_depends_on_years_since_the_crisis_only():
    early, late = crisis_path("middle", 2043, YEARS), crisis_path("middle", 2049, YEARS)
    assert np.allclose(early.gdp[17:30], late.gdp[23:36])


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("size", ["low", "central", "high"])
def test_a_crisis_never_brings_a_gain_nor_wipes_out_an_income(kind, size):
    for series in SERIES:
        factors = getattr(crisis_path(kind, 2049, YEARS, size=size), series)
        assert np.all((factors > 0.6) & (factors <= 1.0))


def test_mild_then_middle_then_severe():
    for series in SERIES:
        mild, middle, severe = (np.array(profile_pct(k, series)) for k in KINDS)
        assert np.all(mild >= middle) and np.all(middle >= severe)
        assert severe.sum() < middle.sum() or series == "benefits"
    for series in ("gdp", "jobs", "real_wage"):
        mild, middle, severe = (np.array(profile_pct(k, series)[:8]) for k in KINDS)
        assert np.all(mild > middle) and np.all(middle > severe)


@pytest.mark.parametrize("kind", KINDS)
def test_low_then_central_then_high_loss(kind):
    for series in SERIES:
        low, central, high = (
            sum(profile_pct(kind, series, size)) for size in ("low", "central", "high")
        )
        assert low >= central >= high


def test_published_values_are_the_ones_in_the_studies():
    assert MILD_GDP_PCT["central"] == (-1.6, -3.1, -3.2, -2.6, -2.7, -1.9)
    # Eurostat, read directly: Greek GDP 2009-2013 against French GDP
    assert observed_gap_pct("EL", "gdp", 3) == pytest.approx(-27.8, abs=0.2)


def test_severe_is_not_greece():
    """Greece is the worst case, kept for the high end only."""
    assert min(profile_pct("severe", "gdp")) > -20.0
    assert min(profile_pct("severe", "gdp", "high")) == pytest.approx(-30.8, abs=0.3)


def test_income_by_tenth():
    assert decile_income_pct("mild") is None
    middle, severe = decile_income_pct("middle"), decile_income_pct("severe")
    assert all(0 > m > s for m, s in zip(middle, severe, strict=True))
    # The poorest tenth of each year loses most, in every country
    for country in ("ES", "PT", "IT", "EL"):
        gaps = observed_decile_gap_pct(country)
        assert gaps[0] == min(gaps)


def test_unknown_names_are_refused():
    with pytest.raises(ValueError):
        crisis_path("central", 2049, YEARS)
    with pytest.raises(ValueError):
        crisis_path("mild", 2049, YEARS, size="centrale")
    with pytest.raises(ValueError):
        orderly_adjustment(2055)


def test_an_orderly_effort_avoids_the_crisis_and_waiting_costs_more():
    early, late = orderly_adjustment(2028), orderly_adjustment(2038)
    assert early.restructuring_year is None and late.restructuring_year is None
    assert 0 < early.effort_pct_gdp < late.effort_pct_gdp
    assert early.peak_debt_pct_gdp < late.peak_debt_pct_gdp < 250
    # The passing cost for GDP is smaller than in a middle crisis, even with a high multiplier
    harsh = orderly_adjustment(2028, multiplier=1.5)
    assert min(profile_pct("middle", "gdp")) < harsh.worst_gdp_pct < early.worst_gdp_pct < 0


def _rows(table: str) -> dict[str, list[str]]:
    block = re.search(
        rf"<!-- table:{table} -->\n(.*?)<!-- /table -->", DOC.read_text("utf-8"), re.DOTALL
    )
    assert block, f"table {table} missing from {DOC.name}"
    lines = [
        [c.strip(" *") for c in line.strip("| ").split("|")] for line in block[1].splitlines()[2:]
    ]
    return {line[0]: line[1:] for line in lines}


def _shown(value: float) -> str:
    return f"{value:.1f}".replace("-0.0", "0.0").replace("-", "−")


def test_tables_of_the_doc_are_current():
    for kind in KINDS:
        rows = _rows(f"path-{kind}")
        assert len(rows) == len(SERIES)
        for series, cells in zip(SERIES, rows.values(), strict=True):
            loss = profile_pct(kind, series)
            assert cells == [_shown(loss[k]) for k in (0, 1, 2, 3, 5, 7, 10)], (kind, series)
    for name, cells in _rows("orderly").items():
        a = orderly_adjustment(int(name))
        dear = orderly_adjustment(int(name), multiplier=1.5)
        assert cells == [
            f"{a.effort_pct_gdp:.1f}",
            f"{a.peak_debt_pct_gdp:.0f}",
            _shown(a.worst_gdp_pct),
            _shown(dear.worst_gdp_pct),
        ], name
