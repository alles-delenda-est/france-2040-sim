"""The Atlas export offers the transition-financing choice where it applies."""

from __future__ import annotations

import pytest

from france_2040.cli import build_atlas_payload


@pytest.fixture(scope="module")
def payload():
    return build_atlas_payload(include_policyengine_microsim=False)


def test_financing_choice_only_for_funded_transition(payload):
    for sc in payload["scenarios"].values():
        has_choice = "transition_financing" in sc
        assert has_choice == (sc["levers"].get("pension_mode", 0.0) == 3.0)


def test_tax_financing_option_is_a_complete_alternative(payload):
    sc = payload["scenarios"]["paquet_complet_2040"]
    opts = sc["transition_financing"]["options"]
    assert sc["transition_financing"]["default"] == "deficit"
    alt = opts["tva"]
    assert set(alt) == {"bands", "prudent_ai_zero_floor", "prudent_floor_by_reference"}
    assert set(alt["bands"]) == set(sc["bands"])
    # Tax financing issues no transition debt: lower debt, and the tax shows up as financing
    debt_fin = sc["prudent_ai_zero_floor"]["apu_rows"][-1]["debt_md"]
    tax_fin = alt["prudent_ai_zero_floor"]["apu_rows"][-1]["debt_md"]
    assert tax_fin < debt_fin
    y2027 = alt["prudent_ai_zero_floor"]["apu_rows"][1]
    base_2027 = sc["prudent_ai_zero_floor"]["apu_rows"][1]
    assert y2027["financement_md"] > base_2027["financement_md"]
