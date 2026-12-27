"""Households feed back into the public accounts (src/france_2040/dynamic, docs/DYNAMIC.md)."""

from __future__ import annotations

import dataclasses
import inspect

import numpy as np
import pytest

from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import SimulationRequest


def _request(name: str = "paquet_complet_2040", **changes) -> SimulationRequest:
    p = PRESET_BY_ID[name]
    return SimulationRequest(levers=p.levers, financement=p.financement, **changes)


# --- With the population ------------------------------------------------------------------------

population = pytest.importorskip("policyengine_fr.population")
_needs_later_years = pytest.mark.skipif(
    "households" not in inspect.signature(population.SyntheticFrancePopulation.__init__).parameters,
    reason="this policyengine-fr cannot take the population of a later year",
)


@pytest.fixture(scope="module")
def households():
    from france_2040.dynamic.law import build_years
    from france_2040.dynamic.loop import Households

    years, summary = build_years((2026, 2040))
    return Households(years), summary


@pytest.fixture(scope="module")
def full(households):
    from france_2040.dynamic.loop import solve

    return solve(_request(), households[0])


@_needs_later_years
def test_circle_closes_in_a_few_rounds(full):
    assert full.converged and full.rounds <= 6
    # Growth and jobs handed to households are those of the accounts they lead to
    row = full.accounts.apu_rows[14]
    assert full.growth[2040].gdp == pytest.approx(row.ys_pct + row.yd_pct, abs=0.01)


@_needs_later_years
def test_nothing_changes_without_reform(households):
    from france_2040.dynamic.loop import solve
    from france_2040.dynamic.results import income_table

    r = solve(_request("statu_quo"), households[0])
    assert r.accounts.apu_rows[-1].debt_pct_gdp == r.without_households.apu_rows[-1].debt_pct_gdp
    table = income_table(r.effects[2040], r.mixed[2040])
    assert all(row["change_pct"] == 0.0 for row in table["by_tenth"])
    assert table["same_pct"] == 100.0


@_needs_later_years
def test_growth_shared_evenly_adds_nothing_to_the_accounts(households, full):
    """The accounts already hold the taxes brought by growth: households only add what depends on
    who gets it."""
    from france_2040.dynamic.loop import mix

    zero = dataclasses.replace(
        full.growth[2040],
        pay=0.0,
        capital=0.0,
        pay_behind=0.0,
        jobs_unemployed=0.0,
        jobs_inactive=0.0,
    )
    none = mix(full.effects[2040], zero)
    assert none.growth_receipts == pytest.approx(0.0, abs=1e-9)
    even = mix(full.effects[2040], dataclasses.replace(zero, gdp=1.0, pay=1.0, capital=1.0))
    assert even.growth_receipts == pytest.approx(even.shared_evenly, rel=1e-6)


@_needs_later_years
def test_causes_add_up_to_the_change(full):
    e = full.effects[2040]
    total = np.sum(list(e.parts.values()), axis=0)
    assert np.abs(total - (e.reform.income - e.base.income)).max() < 0.5  # euros a year


@_needs_later_years
def test_direction_of_each_part(full):
    from france_2040.dynamic.results import income_table

    t = income_table(full.effects[2040], full.mixed[2040])
    tenths = {r["id"]: r for r in t["by_tenth"]}
    # The VAT rise costs the poorest tenth more of its income than the richest
    assert tenths["D10"]["parts_pct"]["tva"] < 0.0
    ages = {r["id"]: r["parts_pct"] for r in t["by_age"]}
    # Pension cuts fall on the old, jobs and pay go to the young
    assert ages["65_plus"]["pensions"] < 10.0 * ages["30_49"]["pensions"] < 0.0
    assert ages["30_49"]["salaires_emplois"] > ages["65_plus"]["salaires_emplois"] > 0.0
    assert t["gain_pct"] + t["lose_pct"] + t["same_pct"] == pytest.approx(100.0, abs=0.2)


@_needs_later_years
def test_the_population_ages(households):
    first, last = households[1][0], households[1][-1]
    assert last["plus_65"] > first["plus_65"] + 0.03
    years = households[0].years
    old = {
        y: float(np.sum(v.weights[v.law.pop.ind_to_hh] * (v.law.pop.age >= 65)))
        for y, v in years.items()
    }
    assert old[2040] > 1.15 * old[2026]


@_needs_later_years
def test_typical_households_stay_the_same_household(households):
    """Without reform, only average pay moves: each case keeps its place relative to it."""
    from france_2040.dynamic.cases import CASES

    n = len(CASES)
    start, later = (households[0].years[y] for y in (2026, 2040))
    ratio = later.base.income[-n:] / start.base.income[-n:]
    assert ratio == pytest.approx(np.ones(n), abs=0.02)


@_needs_later_years
def test_average_of_draws():
    from france_2040.dynamic.cli import merge

    def part(change: float, stop: int | None) -> dict:
        row = {"id": "D1", "n": 100, "income_ref": 1000, "income": round(1000 + 10 * change)}
        table = {"by_tenth": [row | {"change_pct": change}], "by_age": [], "by_type": []}
        run = {"restructuring_year": stop, "path": [{"valid": True}], "households": {"2040": table}}
        return {"meta": {"draws": 1}, "scenarios": {"a": {"bands": {"central": run}}}}

    out = merge([part(1.0, None), part(2.0, 2050)])
    run = out["scenarios"]["a"]["bands"]["central"]
    assert run["restructuring_year"] == 2050
    row = run["households"]["2040"]["by_tenth"][0]
    assert row["change_pct"] == pytest.approx(1.5) and row["change_spread"] == 1.0
    assert out["meta"]["draws"] == 2
