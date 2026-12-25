"""The Atlas export offers the transition-financing choice where it applies."""

from __future__ import annotations

import pytest

from france_2040.cli import build_atlas_payload
from france_2040.shared_assumptions import shared_assumptions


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
        "bands_with_ai",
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
    debt_fin = sc["prudent_ai_zero_floor"]["apu_rows"][14]["debt_md"]  # 2040
    tax_fin = alt["prudent_ai_zero_floor"]["apu_rows"][14]["debt_md"]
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


def _runs(payload):
    """Every full result of the export, with the no-reform run it is compared with."""
    base = payload["scenarios"]["statu_quo"]
    for sc in payload["scenarios"].values():
        options = (sc.get("transition_financing") or {"options": {}})["options"]
        for results in [sc, *(o for o in options.values() if o)]:
            for group in ("bands", "bands_with_ai"):
                for band, run in results[group].items():
                    yield run, base[group][band]
            for view in ("prudent_ai_zero_floor", "prudent_ai_zero_tier3_zero_stress"):
                yield results[view], base[view]


def test_no_figure_that_depends_on_debt_after_a_forced_restructuring(payload):
    seen = 0
    for run, ref in _runs(payload):
        year = run["restructuring_year"] or 9999
        ref_year = ref["restructuring_year"] or 9999
        assert (run["restructuring"] or {"year": 9999})["year"] == year
        # A panic can only bring the date forward
        assert (run["restructuring_year_if_panic"] or 9999) <= year
        if year < 9999:
            assert not run["is_solvent_2056"]
        for r in run["apu_rows"]:
            after = r["year"] > year
            seen += after
            for field in ("debt_pct_gdp", "maastricht_balance_pct_gdp", "interest_md", "i_new"):
                assert (r[field] is None) == after, (r["year"], field)
            assert (r["cause_interest_vs_ref_md"] is None) == (after or r["year"] > ref_year)
            # What does not depend on debt stays
            assert r["gdp_md"] > 0.0 and r["primary_balance_pct_gdp"] is not None
    assert seen > 0


def test_without_reform_the_export_shows_the_shared_path_and_crisis_years(payload):
    shared = shared_assumptions()
    run = payload["scenarios"]["statu_quo"]["bands"]["central"]
    assert run["restructuring_year"] == shared["restructuration"]["calme"] == 2049
    assert run["restructuring_year_if_panic"] == shared["restructuration"]["panique"] == 2044
    for here, there in zip(run["apu_rows"], shared["reference"], strict=True):
        assert here["year"] == there["annee"]
        if there["dette_pct"] is None:
            assert here["debt_pct_gdp"] is None
        else:
            assert here["debt_pct_gdp"] == pytest.approx(there["dette_pct"], abs=0.006)


def test_interest_rate_options_are_offered_in_every_band(payload):
    assert payload["base_rate_pct"] == 4.0
    for sc in payload["scenarios"].values():
        for band, run in sc["bands"].items():
            rates, premiums = (
                sc[k][band] for k in ("base_rate_sensitivity", "risk_premium_sensitivity")
            )
            assert list(rates) == ["3.75", "4.4"]
            assert (
                premiums["centrale"]["years"][-1]["debt_pct_gdp"]
                == (run["apu_rows"][-1]["debt_pct_gdp"])
            )
            assert premiums["panique"]["restructuring_year"] == run["restructuring_year_if_panic"]
            # A higher rate never delays the restructuring
            years = [
                r["restructuring_year"] or 9999
                for r in (rates["3.75"], premiums["centrale"], rates["4.4"])
            ]
            assert years == sorted(years, reverse=True)
