"""The values shared with budget_fr_sim_test, and the two models compared on the same reforms."""

from __future__ import annotations

import hashlib
import json
import re
from copy import deepcopy
from subprocess import TimeoutExpired

import pytest

from france_2040 import config, parameters, sync_shared_assumptions
from france_2040.engine_comparison import (
    KNOWN_GAPS,
    REFORMS,
    TOLERANCE,
    _run,
    compare_engines,
    compare_reference_paths,
)
from france_2040.macro import risk_premium
from france_2040.panel.generator import build_synthetic_panel
from france_2040.shared_assumptions import (
    DATA_FILE,
    SOURCE_FILE,
    shared_assumptions,
    shared_growth_effect,
    shared_range,
    shared_reference,
    shared_value,
    used_names,
    used_reference_fields,
    validate,
)

SOURCE = json.loads(SOURCE_FILE.read_text("utf-8"))


def test_the_copy_is_the_file_published_at_the_pinned_commit():
    assert re.fullmatch(r"[0-9a-f]{40}", SOURCE["commit"])
    assert hashlib.sha256(DATA_FILE.read_bytes()).hexdigest() == SOURCE["sha256"], (
        "edited by hand? Use `python -m france_2040.sync_shared_assumptions <commit>`"
    )


def test_values_read_from_the_shared_file():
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
    assert parameters.IR_BEHAVIOURAL_EROSION_SHARE == 0.10
    assert risk_premium.PREMIUM_START_PCT == 119.0
    assert risk_premium.BASE_RATE_OPTIONS_PCT == (3.75, 4.4)
    assert (risk_premium.RESTRUCTURING_DEBT_PCT, risk_premium.RESTRUCTURING_RATE_PCT) == (250, 14.5)
    assert (config.RATE_STAR, config.REF_REAL_GROWTH, config.REF_INFLATION) == pytest.approx(
        (0.04, 0.0105, 0.0185)
    )
    assert (config.DEBT_2024_MD, config.DEBT_2025_MD) == (3_306.1, 3_460.1)
    assert (config.DEBT_INERTIA_M, config.DEMAND_PERSISTENCE_LAMBDA) == (8.45, 0.7)
    assert (config.EPS_DEMAND, config.EPS_OFFRE) == (0.6, 0.436)
    ranges = parameters.GROWTH_EFFECT_RANGES
    assert ranges["cotis_patronales_delta"] == (0.11, 0.18, 0.29)
    assert ranges["csg_activite_delta"] == (0.14, 0.24, 0.38)
    assert ranges["tva_normal"] == (0.07, 0.12, 0.19)
    assert ranges["ir_bareme_delta"] == (0.015, 0.038, 0.069)
    assert ranges["travail_assurance_chomage"] == (0.017, 0.032, 0.049)
    assert ranges["age_legal"] == (0.3, 0.5, 0.7)


@pytest.mark.parametrize(
    ("name", "unit"),
    [
        ("rend.tva_normal", "Md€ par point"),
        ("rend.csg", "Md€ par point"),
        ("rend.cotis", "Md€ par point"),
        ("rend.ir", "Md€ par %"),
        ("rend.is", "Md€ par point"),
        ("rend.age_legal.hausse", "Md€ 2025"),
        ("rend.age_legal.baisse", "Md€ 2025"),
        ("dette.beta", "pb par point"),
        ("offre.lag.is", "années"),
        ("offre.t0.is", "années"),
        ("base.dette.ratio_2025", "% du PIB"),
    ],
)
def test_the_units_are_the_expected_ones(name, unit):
    assert unit in shared_assumptions()["parametres"][name]["unite"]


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


def _set(*path, value):
    def change(data):
        for key in path[:-1]:
            data = data[key]
        data[path[-1]] = value

    return change


@pytest.mark.parametrize(
    "change",
    [
        lambda data: data["parametres"].pop("rend.csg"),  # renamed or removed upstream
        _set("parametres", "rend.csg", value=None),
        _set("parametres", "rend.csg", value=17),
        _set("parametres", "rend.csg", "value", value=0),
        _set("parametres", "rend.csg", "value", value="17"),
        _set("effets_pib", "csg", value=None),
        _set("effets_pib", "csg", "offre", value=-0.24),
        _set("effets_pib", "csg", "emploi", value=None),
    ],
)
def test_an_import_that_would_stop_the_model_is_not_written(monkeypatch, capsys, change):
    _assert_refused(monkeypatch, capsys, change, "csg")


@pytest.mark.parametrize(
    "change",
    [
        _set("reference", value=None),
        lambda data: data["reference"].pop(10),  # a missing year
        _set("reference", 10, "pib_md", value=None),
        _set("reference", 10, "pib_md", value="3000"),
    ],
)
def test_an_import_with_a_gap_in_the_path_without_reform_is_not_written(
    monkeypatch, capsys, change
):
    _assert_refused(monkeypatch, capsys, change, "reference")


def _assert_refused(monkeypatch, capsys, change, named):
    """The tool refuses, and the current file still works."""
    before = DATA_FILE.read_bytes()
    data = deepcopy(shared_assumptions())
    change(data)
    content = json.dumps(data).encode()
    monkeypatch.setattr(
        sync_shared_assumptions, "fetch", lambda *_: (content, "0" * 40, "2027-01-01")
    )
    assert sync_shared_assumptions.main(["main"]) == 2
    assert named in capsys.readouterr().err
    assert DATA_FILE.read_bytes() == before


@pytest.mark.parametrize("encoding", ["utf-8-sig", "utf-16"])
def test_an_import_in_another_encoding_is_refused(monkeypatch, encoding):
    content = DATA_FILE.read_text("utf-8").encode(encoding)
    monkeypatch.setattr(
        sync_shared_assumptions, "fetch", lambda *_: (content, "0" * 40, "2027-01-01")
    )
    assert sync_shared_assumptions.main(["main", "--check"]) == 2


def test_the_tool_knows_every_value_the_model_reads():
    names, effects = used_names()
    assert {"rend.csg", "comp.theta.tva", "dette.beta", "fisc.eps_offre", "offre.lag.is"} <= names
    assert {("csg", "offre"), ("csg", "emploi"), ("is", "offre"), ("age_legal", "offre")} <= effects
    # The names are found in the source: every call must give its name as plain text
    assert used_reference_fields() == {"pib_md", "solde_primaire_pct"}
    package = DATA_FILE.parents[1]
    code = "\n".join(p.read_text("utf-8") for p in package.rglob("*.py"))
    calls = re.findall(
        r"(?<!def )\bshared_(?:value|range|reference|growth_effect)\((?!\.\.\.)\s*(.)", code
    )
    assert len(calls) > 20
    assert set(calls) == {'"'}


@pytest.mark.parametrize("error", [FileNotFoundError("git"), TimeoutExpired("git", 60)])
def test_a_missing_or_stalled_git_is_not_reported_as_a_difference(monkeypatch, error):
    def broken(*_):
        raise error

    monkeypatch.setattr(sync_shared_assumptions, "fetch", broken)
    assert sync_shared_assumptions.main(["main", "--check"]) == 2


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


def test_the_path_without_reform_is_the_same_in_both_models():
    rows = compare_reference_paths()
    assert [r.year for r in rows] == [2027, 2031, 2036, 2040, 2049]
    for r in rows:
        assert r.debt_here == pytest.approx(r.debt_there, abs=0.006)  # rows are rounded
        assert r.balance_here == pytest.approx(r.balance_there, abs=0.001)


def test_a_parameter_without_a_range_is_refused():
    assert shared_range("comp.theta.ir") == (0.03, 0.20)
    assert shared_reference("pib_md")[2026] == pytest.approx(3_076.5, abs=0.1)
    with pytest.raises(TypeError, match="no range"):
        shared_range("ref.derive.a_retraites")


def test_the_two_models_agree_except_for_the_known_gaps():
    rows = compare_engines()
    assert [r.reform for r in rows] == list(REFORMS)
    new = [r for r in rows if not r.agrees and r.reform not in KNOWN_GAPS]
    assert not new, f"new difference with budget_fr_sim_test: {new}"
    # Half the tolerance, so that a gap close to it does not come and go with rounding
    gone = [r.reform for r in rows if r.gap <= TOLERANCE / 2 and r.reform in KNOWN_GAPS]
    assert not gone, f"these models now agree: remove from KNOWN_GAPS {gone}"
    for r in rows:
        if r.reform in KNOWN_GAPS:
            gdp, primary, _ = KNOWN_GAPS[r.reform]
            assert r.gdp_here - r.gdp_there == pytest.approx(gdp, abs=0.02), r
            assert r.primary_here - r.primary_there == pytest.approx(primary, abs=0.02), r
        # Same direction for growth, unless the effect is negligible
        assert r.gdp_there * r.gdp_here > 0 or max(abs(r.gdp_there), abs(r.gdp_here)) < 0.01


@pytest.mark.parametrize(("reform", "points"), [("is_moins_5", -5.0), ("is_plus_5", 5.0)])
def test_the_corporate_effect_arrives_at_the_same_pace(reform, points):
    published = next(r for r in shared_assumptions()["reformes_types"] if r["id"] == reform)
    there = {e["annee"]: e["pib_pct"] for e in published["ecarts"]}
    panel = build_synthetic_panel()
    base, here = _run({}, panel), _run({"is_impots_prod": points}, panel)
    for year in (2036, 2040, 2056):  # before that, short-run demand effects differ
        gap = 100.0 * (here[year].gdp_md / base[year].gdp_md - 1.0)
        assert gap == pytest.approx(there[year], abs=0.02), year


def test_both_models_agree_on_which_reforms_help_the_budget():
    assert not KNOWN_GAPS
    assert all(r.primary_there * r.primary_here > 0 for r in compare_engines())
