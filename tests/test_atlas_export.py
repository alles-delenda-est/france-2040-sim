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
    sc = payload["scenarios"]["paquet_complet_variante_chili"]
    opts = sc["transition_financing"]["options"]
    assert sc["transition_financing"]["default"] == "deficit"
    assert set(opts) == {"deficit", "tva", "tva_assiette", "csg"}
    expected_set_keys = {
        "bands",
        "prudent_ai_zero_floor",
        "prudent_ai_zero_tier3_zero_stress",
        "prudent_floor_by_reference",
    }
    for k in ("tva", "tva_assiette", "csg"):
        assert set(opts[k]) == expected_set_keys
    # The flagship uses Équinoxe 2025: no transition, so no financing choice
    assert "transition_financing" not in payload["scenarios"]["paquet_complet_2040"]
    alt = opts["tva"]
    assert set(alt) == expected_set_keys
    assert set(alt["bands"]) == set(sc["bands"])
    # Tax financing issues no transition debt: lower debt, and the tax shows up as financing
    debt_fin = sc["prudent_ai_zero_floor"]["apu_rows"][-1]["debt_md"]
    tax_fin = alt["prudent_ai_zero_floor"]["apu_rows"][-1]["debt_md"]
    assert tax_fin < debt_fin
    y2027 = alt["prudent_ai_zero_floor"]["apu_rows"][1]
    base_2027 = sc["prudent_ai_zero_floor"]["apu_rows"][1]
    assert y2027["financement_md"] > base_2027["financement_md"]


def test_financing_choice_does_not_touch_references_or_status_quo(payload):
    """The reference paths have no levers, so the financing option cannot change them; the
    alternative set carries the floor under every reference path."""
    sc = payload["scenarios"]["paquet_complet_variante_chili"]
    alt = sc["transition_financing"]["options"]["tva"]
    assert sc["transition_financing"]["options"]["deficit"] is None  # = top-level results
    assert set(alt["prudent_floor_by_reference"]) == set(payload["reference_paths"])
    sq = payload["scenarios"]["statu_quo"]
    assert "transition_financing" not in sq
    # Status quo floor equals the published default reference path, year by year
    ref = {y["year"]: y for y in payload["reference_paths"][payload["reference_default"]]["years"]}
    for r in sq["prudent_ai_zero_floor"]["apu_rows"]:
        if r["year"] in ref:
            assert r["debt_pct_gdp"] == ref[r["year"]]["debt_pct_gdp"]


def test_export_refuses_to_silently_drop_the_household_table(monkeypatch, tmp_path):
    """Without policyengine-fr the export must stop, not quietly write a macro-only file."""
    import sys

    from france_2040 import cli

    monkeypatch.setattr(cli, "is_policyengine_available", lambda: False)
    out = tmp_path / "atlas.json"
    monkeypatch.setattr(sys, "argv", ["france_2040.cli", "--out", str(out)])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 2
    assert not out.exists()
