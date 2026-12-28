"""Feedback from households into the public accounts (macro/household_feedback.py), without
policyengine-fr. The full circle is tested in tests/test_dynamic.py."""

from __future__ import annotations

import dataclasses

import pytest

from france_2040.macro.household_feedback import NO_FEEDBACK
from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import SimulationRequest, reference_request_for, run_simulation


def _request(name: str = "paquet_complet_2040", **changes) -> SimulationRequest:
    p = PRESET_BY_ID[name]
    return SimulationRequest(levers=p.levers, financement=p.financement, **changes)


@pytest.mark.parametrize("name", list(PRESET_BY_ID))
def test_no_feedback_leaves_the_published_accounts_unchanged(name):
    request = _request(name)
    published = run_simulation(request, age_panel=False)
    again = run_simulation(request, households=NO_FEEDBACK, age_panel=False)
    assert [r.debt_pct_gdp for r in again.apu_rows] == [r.debt_pct_gdp for r in published.apu_rows]
    assert [r.gdp_md for r in again.apu_rows] == [r.gdp_md for r in published.apu_rows]


def test_more_receipts_from_households_lower_debt():
    request = _request()
    reference = run_simulation(reference_request_for(request), age_panel=False)
    more = dataclasses.replace(NO_FEEDBACK, growth_receipts_md=[5.0] * 31)
    before, after = (
        run_simulation(request, reference_result=reference, households=h, age_panel=False)
        for h in (NO_FEEDBACK, more)
    )
    gap = after.apu_rows[14].debt_md - before.apu_rows[14].debt_md
    assert -105.0 < gap < -75.0  # 15 years of 5 billion, with the interest saved


def test_text_of_the_site_agrees_with_the_sensitivity_table():
    """« environ 4 points de dette en moins en 2040 et 12 en 2056 »."""
    import json
    from pathlib import Path

    from france_2040.dynamic.cli import LIMITS

    path = Path(__file__).resolve().parents[1] / "docs/dynamic-sensitivity.json"
    rows = {r["case"]: r for r in json.loads(path.read_text("utf-8"))}
    without, central = rows["No tax comes back from the cut in contributions"], rows["Central"]
    gaps = [round(without[k] - central[k]) for k in ("debt_2040", "debt_2056")]
    assert f"environ {gaps[0]} points de dette en moins en 2040 et {gaps[1]} en 2056" in " ".join(
        LIMITS
    )
