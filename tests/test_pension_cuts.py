"""Équinoxe 2025 cuts and the later legal age in the household table.

The total and its split between brackets come from DREES; the panel gives the split inside each
bracket (docs/HOUSEHOLD_PENSION_CUTS.md). Md EUR a year:

| Monthly pension | Rate | Pensions paid | Saving = rate x pensions | Share |
|---|---|---|---|---|
| 1,800 to 2,000 | 0.1 % | 27.3 | 0.03 |  0.2 % |
| 2,000 to 2,500 | 0.4 % | 66.3 | 0.27 |  1.5 % |
| 2,500 to 3,000 | 4.1 % | 50.9 | 2.09 | 11.8 % |
| 3,000 to 4,000 | 10 %  | 54.3 | 5.43 | 30.7 % |
| above 4,000    | 20 %  | 49.3 | 9.86 | 55.8 % |
| total          |       |      | 17.67 |       |
"""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from france_2040 import simulator
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import EQUINOXE_PENSIONS_BY_BRACKET_MD, EQUINOXE_SAVINGS_MD
from france_2040.tax_benefit.pension_cuts import (
    EQUINOXE_BRACKETS,
    equinoxe_bracket_shares,
    equinoxe_rate,
    legal_age_exposure,
    pension_losses,
)
from france_2040.tax_benefit.policyengine_bridge import (
    _panel_pension_losses,
    _pensions_after_loss,
    compute_panel_incidence_with_policyengine,
    is_policyengine_available,
)

# One person or more in each bracket, 1 million people each
MONTHLY = np.array([1_800.0, 1_900.0, 2_200.0, 2_800.0, 3_500.0, 5_000.0, 10_000.0])


def test_equinoxe_rates_match_capimodel():
    """Same bounds as CapiModel's equinoxeRate (tests/engine.test.js)."""
    pensions = [1500, 1800, 1801, 2000, 2001, 2500, 2501, 3000, 3001, 4000, 4001, 99999]
    rates = [0, 0, 0.001, 0.001, 0.004, 0.004, 0.041, 0.041, 0.10, 0.10, 0.20, 0.20]
    assert equinoxe_rate(np.array(pensions)).tolist() == rates


def test_equinoxe_total_and_split_come_from_drees():
    """The table above, by hand."""
    rates = [rate for _, rate in EQUINOXE_BRACKETS]
    savings = [r * m for r, m in zip(rates, EQUINOXE_PENSIONS_BY_BRACKET_MD, strict=True)]
    assert savings == pytest.approx([0.0, 0.03, 0.27, 2.09, 5.43, 9.86], abs=0.005)
    assert sum(savings) == pytest.approx(EQUINOXE_SAVINGS_MD, abs=0.05)
    shares = equinoxe_bracket_shares()
    assert shares == pytest.approx([0.0, 0.002, 0.015, 0.118, 0.307, 0.558], abs=6e-4)
    assert float(shares.sum()) == pytest.approx(1.0)


def test_equinoxe_worked_example():
    """Total 10 Md EUR, 1 million people a line: 10 x share of the bracket, then by pension.
    | monthly pension | bracket total | loss a year, EUR          |
    |  3,500          | 3.07 Md       | 3,073                     |
    |  5,000          | 5.58 Md       | 5.58 x  5 / 15 -> 1,860   |
    | 10,000          | 5.58 Md       | 5.58 x 10 / 15 -> 3,720   |"""
    weights, ages = np.full(7, 1e6), np.full(7, 75.0)
    out = pension_losses(12.0 * MONTHLY, ages, weights, equinoxe_total_md=10.0)
    assert out.equinoxe[0] == 0.0
    assert out.equinoxe[4:] == pytest.approx([3_073, 1_860, 3_720], abs=1.0)
    assert float(np.sum(weights * out.equinoxe)) / 1e9 == pytest.approx(10.0)
    assert not out.legal_age.any()
    # Half the total: every cut is halved, the split does not change
    half = pension_losses(12.0 * MONTHLY, ages, weights, equinoxe_total_md=5.0)
    assert half.equinoxe == pytest.approx(out.equinoxe / 2)
    # Twice as many very high pensions in the panel: the other brackets do not lose less
    more = np.where(MONTHLY > 4_000.0, 2e6, 1e6)
    crowded = pension_losses(12.0 * MONTHLY, ages, more, equinoxe_total_md=10.0)
    assert crowded.equinoxe[:5] == pytest.approx(out.equinoxe[:5])
    assert crowded.equinoxe[5:] == pytest.approx(out.equinoxe[5:] / 2)


def test_equinoxe_needs_someone_in_every_bracket():
    some = np.array([1_000.0, 3_500.0, 5_000.0])
    with pytest.raises(ValueError, match="bracket"):
        pension_losses(12.0 * some, np.full(3, 75.0), np.full(3, 1e6), equinoxe_total_md=1.0)


def test_panel_ages_are_not_rounded_up():
    """At 64.7 a person is 64, and their spouse, one year younger, is not yet concerned."""
    panel = build_synthetic_panel()
    panel = dataclasses.replace(panel, age_ref=np.full(panel.n_records, 64.7))
    idx = np.arange(0, panel.n_records, 20)
    out = _panel_pension_losses(
        panel, idx, panel.weights[idx] * 20.0, legal_age=66.5, legal_age_total_md=1.0
    )
    assert out.legal_age[0].sum() > 0.0
    assert out.legal_age[1].sum() == 0.0


def test_legal_age_falls_between_the_two_ages():
    ages = np.array([63.0, 64.0, 65.0, 66.0, 67.0])
    assert legal_age_exposure(ages, 66.5).tolist() == [0.0, 1.0, 1.0, 0.5, 0.0]
    assert legal_age_exposure(ages, 64.0).tolist() == [0.0] * 5
    assert legal_age_exposure(ages, 62.5).tolist() == [1.0, 0.0, 0.0, 0.0, 0.0]
    # 20,000 EUR each, 1 M people: 50 bn exposed; a 5 bn saving takes 10 % of it
    out = pension_losses(
        np.full(5, 20_000.0), ages, np.full(5, 1e6), legal_age=66.5, legal_age_total_md=5.0
    )
    assert out.legal_age_share == pytest.approx(0.10)
    assert out.legal_age == pytest.approx([0.0, 2_000.0, 2_000.0, 1_000.0, 0.0])
    # An earlier age pays pensions instead
    gain = pension_losses(
        np.full(5, 20_000.0), ages, np.full(5, 1e6), legal_age=63.0, legal_age_total_md=-2.0
    )
    assert gain.legal_age == pytest.approx([-2_000.0, 0.0, 0.0, 0.0, 0.0])


@pytest.mark.parametrize(
    "kwargs",
    [
        {"equinoxe_total_md": -1.0},
        {"equinoxe_total_md": float("nan")},
        {"legal_age": 66.0, "legal_age_total_md": -1.0},
        {"legal_age": 66.0, "legal_age_total_md": 1e6},
        {"legal_age": 64.0, "legal_age_total_md": 1.0},
    ],
)
def test_impossible_totals_are_refused(kwargs):
    with pytest.raises(ValueError):
        pension_losses(12.0 * MONTHLY, np.full(7, 65.0), np.full(7, 1e6), **kwargs)


def test_pensions_after_loss_clamps_and_guards_index_factor():
    # Combined cut + under-indexation exceeding 100 % of pension clamps to 0.0, never negative
    clamped = _pensions_after_loss(np.array([10_000.0]), np.array([9_900.0]), -2.5)
    assert clamped.tolist() == [0.0]
    # Non-clamped case returns exact pensions - loss / index_factor
    exact = _pensions_after_loss(np.array([20_000.0]), np.array([1_950.0]), -2.5)
    assert exact == pytest.approx([18_000.0])
    # Non-positive index_factor raises loudly
    with pytest.raises(ValueError, match="non-positive"):
        _pensions_after_loss(np.array([10_000.0]), np.array([0.0]), -100.0)


@pytest.mark.parametrize(
    ("levers", "index", "equinoxe", "legal_age", "legal_age_total"),
    [
        ({"pension_mode": 1.0, "age_legal": 66.5}, 0.0, 17.7, 66.5, 0.8 * 2.5 * 4.95),
        ({"pension_mode": 3.0}, 0.0, 17.7, 64.0, 0.0),
        ({"pension_mode": 2.0, "age_legal": 63.0}, 0.0, 0.0, 63.0, -0.8 * 3.90),
        # Never more than two years below current law
        ({"pension_mode": 2.0, "age_legal": 61.0}, 0.0, 0.0, 62.0, -0.8 * 2 * 3.90),
        ({}, None, 0.0, 64.0, 0.0),
        # Standard rule: the age that life expectancy gives in 2040
        ({"pension_mode": 1.0, "age_legal": 66.5}, None, 17.7, 66.742, 0.8 * 2.742 * 4.95),
    ],
)
def test_simulator_passes_the_budget_totals(
    monkeypatch, levers, index, equinoxe, legal_age, legal_age_total
):
    """Same totals as the public accounts at full effect; the 20 % moved to other benefits is out."""
    seen = {}
    monkeypatch.setattr(
        simulator,
        "compute_panel_incidence_with_policyengine",
        lambda *a, **kw: seen.update(kw),
    )
    monkeypatch.setattr(simulator, "step_panel_year", lambda p, *a, **kw: p)
    simulator.run_simulation(
        simulator.SimulationRequest(
            levers=levers, financement={}, run_policyengine_microsim=True, age_indexation=index
        ),
        panel=build_synthetic_panel(),
    )
    assert seen["equinoxe_total_md"] == equinoxe
    assert seen["legal_age"] == pytest.approx(legal_age, abs=0.005)
    assert seen["legal_age_total_md"] == pytest.approx(legal_age_total, abs=0.005)


@pytest.mark.skipif(not is_policyengine_available(), reason="policyengine-fr not installed")
def test_household_table_carries_the_pension_cuts():
    """The gross totals are the budget's; households lose less, because their taxes fall too."""
    levers = {"csg_activite_delta": 1.0, "indexation_pensions": -2.5}
    kw = {"year": 2025, "sample_stride": 20, "vat_points": 1.0}
    panel = build_synthetic_panel()
    before = compute_panel_incidence_with_policyengine(panel, levers, **kw)
    after = compute_panel_incidence_with_policyengine(
        panel,
        levers,
        equinoxe_total_md=EQUINOXE_SAVINGS_MD,
        legal_age=66.5,
        legal_age_total_md=9.9,
        **kw,
    )
    assert before.r_equinoxe_meur == before.r_legal_age_meur == 0.0
    assert before.equinoxe_tax_return_share is None
    # Other columns do not move
    assert after.r_stat_meur == before.r_stat_meur
    for old, new in zip(before.deciles, after.deciles, strict=True):
        for column in ("eur_yr_direct", "eur_yr_tva", "eur_yr_tva_indexation"):
            assert new[column] == old[column], column
        parts = (
            new["eur_yr_direct"]
            + new["eur_yr_tva"]
            + new["eur_yr_tva_indexation"]
            + new["eur_yr_tvs_incr"]
            + new["eur_yr_equinoxe"]
            + new["eur_yr_age_legal"]
        )
        assert new["eur_yr"] == pytest.approx(parts, abs=0.3)
        assert new["eur_yr_equinoxe"] <= 0.0
    assert 0.0 < after.r_equinoxe_meur < 1e3 * EQUINOXE_SAVINGS_MD
    assert 0.0 < after.r_legal_age_meur < 9_900.0
    # Équinoxe 2025 spares small pensions: the top tenth loses most, the bottom half almost nothing
    equinoxe = [d["eur_yr_equinoxe"] for d in after.deciles]
    assert min(equinoxe) == equinoxe[-1]
    assert sum(equinoxe[:5]) > 0.05 * sum(equinoxe)
    # Tax returned: a third or more of high pensions, less on the pensions of ages 64 to 66
    assert 0.33 < after.equinoxe_tax_return_share < 0.42
    assert 0.20 < after.legal_age_tax_return_share < 0.36


@pytest.mark.skipif(not is_policyengine_available(), reason="policyengine-fr not installed")
def test_under_indexation_does_not_shrink_the_pension_cuts(monkeypatch):
    """The pensions the engine sees fall by the budget's total, also when indexation is cut."""
    from policyengine_core.simulations import Simulation

    totals = []
    calculate = Simulation.calculate

    def spy(self, name, period, *a, **kw):
        if name == "revenu_disponible":
            # The indexation reform leaves the input as it is and adds an "effective" pension
            known = self.tax_benefit_system.variables
            paid = "pension_retraite_effective"
            paid = paid if paid in known else "pension_retraite"
            pension = self.populations["menage"].sum(calculate(self, paid, period))
            totals.append(float(np.sum(menage_weights * pension)) / 1e9)
        return calculate(self, name, period, *a, **kw)

    panel = build_synthetic_panel()
    idx = np.arange(0, panel.n_records, 20)
    menage_weights = panel.weights[idx] * (panel.weights.sum() / panel.weights[idx].sum())
    monkeypatch.setattr(Simulation, "calculate", spy)
    compute_panel_incidence_with_policyengine(
        panel,
        {"indexation_pensions": -2.5},
        year=2025,
        sample_stride=20,
        equinoxe_total_md=EQUINOXE_SAVINGS_MD,
        legal_age=66.5,
        legal_age_total_md=9.9,
    )
    _, reformed, equinoxe, legal_age = totals
    assert reformed - equinoxe == pytest.approx(17.7, rel=2e-3)
    assert equinoxe - legal_age == pytest.approx(9.9, rel=2e-3)
