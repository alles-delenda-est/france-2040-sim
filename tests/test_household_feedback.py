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
