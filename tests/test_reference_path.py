"""The reference path reproduces its sources, and every package is measured against it."""

from __future__ import annotations

import pytest

from france_2040.macro.reference_path import (
    ageing_drift_pct,
    pension_ageing_cost_pct,
    reference_primary_ratio,
)
from france_2040.panel.generator import build_synthetic_panel
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import SimulationRequest, run_simulation

YEARS = {2026: 0, 2027: 1, 2028: 2, 2029: 3, 2036: 10}


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


def _floor(variant, levers=None):
    """Prudent band, AI = 0: no assumption that appears in no official source."""
    return SimulationRequest(
        levers=levers or {},
        financement={},
        band="prudent",
        ai_enabled=False,
        sigma_zero_floor=True,
        reference_variant=variant,
    )


@pytest.fixture(scope="module")
def refs(panel):
    """References as calibrated on the sources."""
    return {v: run_simulation(_floor(v), panel=panel) for v in ("officiel", "commission")}


@pytest.mark.parametrize(
    ("variant", "targets"),
    [
        # PLF 2027 (Oct 2026): deficits 2026–29
        ("officiel", {2026: 5.4, 2027: 5.0, 2028: 3.9, 2029: 2.8}),
        # European Commission autumn 2026 forecast, no-policy-change: deficits 2026–28
        ("commission", {2026: 5.5, 2027: 5.4, 2028: 5.7}),
    ],
)
def test_reference_reproduces_published_deficits(refs, variant, targets):
    rows = refs[variant].apu_rows
    for year, deficit in targets.items():
        # 0.2 pt: RATE_STAR is set from AFT issuance data (3.75 %), not fitted to these
        # deficits; the Commission's 2028 figure then comes out 0.16 pt higher (5.86 vs 5.7).
        assert -rows[YEARS[year]].maastricht_balance_pct_gdp == pytest.approx(deficit, abs=0.2)


def test_interest_matches_official_path(refs):
    rows = refs["officiel"].apu_rows
    assert rows[YEARS[2026]].interest_md == pytest.approx(79.2, abs=0.5)  # PLF 2027
    assert rows[YEARS[2027]].interest_md == pytest.approx(91.0, abs=3.0)  # PLF 2027, ~91
    assert rows[YEARS[2028]].interest_md > 100.0  # PLF 2027: above 100 Md from 2028
    assert rows[YEARS[2029]].interest_md > 100.0  # Cour des comptes: >100 Md by 2029


def test_commission_debt_close_to_debt_sustainability_monitor(refs):
    # DSM 2025 (autumn-2025 base): no-policy-change debt 144 % of GDP in 2036
    assert refs["commission"].apu_rows[YEARS[2036]].debt_pct_gdp == pytest.approx(144.0, abs=10.0)


def test_ageing_drift_follows_sources():
    assert ageing_drift_pct(2029) == 0.0
    assert pension_ageing_cost_pct(2045) == pytest.approx(0.7)  # COR June 2026
    assert pension_ageing_cost_pct(2056) == pytest.approx(1.0 + 1.2 * 6 / 20)
    assert ageing_drift_pct(2056) > ageing_drift_pct(2045) > 0.0
    # The primary balance is held after the last anchor, only the drift moves it
    held = reference_primary_ratio("commission", 2029)
    assert reference_primary_ratio("commission", 2040) == pytest.approx(
        held - (ageing_drift_pct(2040) - ageing_drift_pct(2029)) / 100.0
    )


def test_package_cannot_change_its_reference(panel, refs):
    """Scenario minus reference primary balance is fully explained by the package's own
    causes: the reference primary balance is identical in both runs."""
    ref = refs["commission"]
    res = run_simulation(
        _floor("commission", {"tva_normal": 3.0, "ondam": 1.0}), panel=panel, reference_result=ref
    )
    for a, b in zip(res.apu_rows, ref.apu_rows, strict=True):
        assert a.reference_primary_pct_gdp == b.reference_primary_pct_gdp
        own = (
            a.cause_ex_ante_vs_ref_md
            + a.cause_behav_vs_ref_md
            + a.cause_demand_vs_ref_md
            + a.cause_supply_vs_ref_md
        )
        assert a.primary_balance_md - b.primary_balance_md == pytest.approx(own, abs=0.01)


def test_debt_is_never_negative_and_surplus_is_reported(panel):
    pkg = PRESET_BY_ID["paquet_complet_2040"]  # reaches zero debt on the official path
    res = run_simulation(
        SimulationRequest(
            levers=pkg.levers, financement=pkg.financement, reference_variant="officiel"
        ),
        panel=panel,
    )
    assert all(r.debt_md >= 0.0 for r in res.apu_rows)
    assert any(r.surplus_beyond_zero_debt_md > 0.0 for r in res.apu_rows)
    # Debt accounting still adds up once the floor binds
    prev = 3_460.0
    for r in res.apu_rows:
        debt_only = res.pension_summary.rows[r.year - 2026].hlm_financing_md
        raw = prev + r.interest_md - r.primary_balance_md - debt_only
        assert r.debt_md - r.surplus_beyond_zero_debt_md == pytest.approx(raw, abs=0.05)
        prev = r.debt_md


def test_unknown_or_mismatched_reference_is_rejected(panel, refs):
    with pytest.raises(ValueError):
        run_simulation(
            SimulationRequest(levers={}, financement={}, reference_variant="rose"), panel=panel
        )
    with pytest.raises(ValueError):  # different reference path
        run_simulation(_floor("commission"), panel=panel, reference_result=refs["officiel"])
    with pytest.raises(ValueError):  # same path, but AI on vs AI off
        run_simulation(
            SimulationRequest(levers={}, financement={}, reference_variant="officiel"),
            panel=panel,
            reference_result=refs["officiel"],
        )


def test_default_reference_counts_no_unvoted_savings():
    """Decision 2026-12-17: the default is the Commission no-policy-change path."""
    from france_2040.macro.reference_path import DEFAULT_REFERENCE_VARIANT

    assert DEFAULT_REFERENCE_VARIANT == "commission"
    assert SimulationRequest(levers={}, financement={}).reference_variant == "commission"
