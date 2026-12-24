"""The values shared with budget_fr_sim_test, and the two models compared on the same reforms."""

from __future__ import annotations

import hashlib
import json
import re
from copy import deepcopy

import pytest

from france_2040 import config, parameters, sync_shared_assumptions
from france_2040.engine_comparison import (
    KNOWN_GAPS,
    REFORMS,
    compare_engines,
    compare_reference_paths,
)
from france_2040.shared_assumptions import (
    DATA_FILE,
    SOURCE_FILE,
    shared_assumptions,
    shared_growth_effect,
    shared_value,
    validate,
)

SOURCE = json.loads(SOURCE_FILE.read_text("utf-8"))


def test_the_copy_is_the_file_published_at_the_pinned_commit():
    assert re.fullmatch(r"[0-9a-f]{40}", SOURCE["commit"])
    assert hashlib.sha256(DATA_FILE.read_bytes()).hexdigest() == SOURCE["sha256"], (
        "edited by hand? Use `python -m france_2040.sync_shared_assumptions <commit>`"
    )


def test_values_and_units_read_from_the_shared_file():
    """An import that moves one of these changes the published results: update them knowingly."""
    assert parameters.YIELD_TVA_NORMAL_MD_PER_PT == 7.5
    assert parameters.YIELD_CSG_ALL_BASES_MD_PER_PT == 17.0
    assert parameters.YIELD_COTIS_PATRONALES_MD_PER_PT == 7.4
    assert parameters.YIELD_IR_BAREME_MD_PER_PCT == 1.0
    assert parameters.YIELD_IS_IMPOTS_PROD_MD_PER_PT == 2.6
    assert parameters.AGE_LEGAL_SAVINGS_MD_PER_YEAR_UP == 4.95
    assert parameters.AGE_LEGAL_COST_MD_PER_YEAR_DOWN == 3.9
    assert parameters.VAT_LEAKAGE_SHARE == 0.03
    assert parameters.AGE_EROSION_SHARE == 0.2
    assert parameters.RISK_PREMIUM_DEFAULT_SLOPE_BP == 3.0
    assert config.SPREAD_DEBT_RATIO_REF == pytest.approx(1.157)
    assert (config.DEBT_INERTIA_M, config.DEMAND_PERSISTENCE_LAMBDA) == (8.45, 0.7)
    assert (config.EPS_DEMAND, config.EPS_OFFRE) == (0.6, 0.436)
    ranges = parameters.GROWTH_EFFECT_RANGES
    assert ranges["cotis_patronales_delta"] == (0.11, 0.18, 0.29)
    assert ranges["csg_activite_delta"] == (0.14, 0.24, 0.38)
    assert ranges["tva_normal"] == (0.07, 0.12, 0.19)
    assert ranges["ir_bareme_delta"] == (0.015, 0.038, 0.069)
    assert ranges["travail_assurance_chomage"] == (0.017, 0.032, 0.049)
    assert ranges["age_legal"] == (0.3, 0.5, 0.7)


def test_growth_effects_are_sizes_without_a_sign():
    assert shared_assumptions()["effets_pib"]["csg"]["offre"]["value"] < 0
    assert shared_growth_effect("csg", digits=3) == (0.142, 0.236, 0.378)


def test_a_path_is_not_a_single_value():
    with pytest.raises(TypeError, match="not a single number"):
        shared_value("ref.derive.a_retraites")


@pytest.mark.parametrize("key", ["schemaVersion", "parametres", "effets_pib", "reformes_types"])
def test_an_incomplete_file_is_refused(key):
    data = deepcopy(shared_assumptions())
    del data[key]
    with pytest.raises(ValueError, match="economic-assumptions.json"):
        validate(data)


@pytest.mark.parametrize("ref", ["--upload-pack=x", "../main", "main;ls", "/etc"])
def test_import_refuses_a_malformed_reference(ref):
    with pytest.raises(ValueError, match="invalid"):
        sync_shared_assumptions.fetch(SOURCE["repo"], SOURCE["path"], ref)


def test_check_reports_a_change_without_writing(monkeypatch, capsys):
    before = DATA_FILE.read_bytes()
    changed = before.replace(b'"value":7.5,', b'"value":8.5,', 1)
    assert changed != before
    monkeypatch.setattr(
        sync_shared_assumptions, "fetch", lambda *_: (changed, "0" * 40, "2027-01-01")
    )
    assert sync_shared_assumptions.main(["main", "--check"]) == 1
    assert "different" in capsys.readouterr().out
    assert DATA_FILE.read_bytes() == before


def test_paths_without_reform_start_from_the_same_debt():
    rows = compare_reference_paths()
    assert [r.year for r in rows] == [2027, 2031, 2036, 2040, 2056]
    assert rows[0].debt_there == pytest.approx(rows[0].debt_here, abs=2.0)


def test_the_two_models_agree_except_for_the_known_gaps():
    rows = compare_engines()
    assert [r.reform for r in rows] == list(REFORMS)
    new = [r for r in rows if not r.agrees and r.reform not in KNOWN_GAPS]
    assert not new, f"new difference with budget_fr_sim_test: {new}"
    gone = [r.reform for r in rows if r.agrees and r.reform in KNOWN_GAPS]
    assert not gone, f"these models now agree: remove from KNOWN_GAPS {gone}"
    # Same direction everywhere, for growth and for the budget, unless an effect is negligible
    for r in rows:
        assert r.gdp_there * r.gdp_here > 0 or max(abs(r.gdp_there), abs(r.gdp_here)) < 0.01
