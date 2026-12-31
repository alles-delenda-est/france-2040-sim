"""AI-capture options (low / central / high) and their catalogue entries (docs/AI_CAPTURE.md)."""

from __future__ import annotations

import pytest

from france_2040.cli import build_atlas_payload
from france_2040.macro.ai_productivity import (
    AI_CAPTURE_LABELS,
    AI_CAPTURE_LIFT_MULTIPLIER,
    DEFAULT_AI_CAPTURE,
    PHI_CEILING,
    PHI_STATUS_QUO,
    ai_capture_scores,
    compute_capture_rate_phi,
)
from france_2040.panel.generator import build_synthetic_panel
from france_2040.parameters import PARAMETER_BY_ID
from france_2040.presets import PRESET_BY_ID, PRESETS
from france_2040.simulator import SimulationRequest, reference_request_for, run_simulation


@pytest.fixture(scope="module")
def panel():
    return build_synthetic_panel()


def _phi(levers, option):
    return compute_capture_rate_phi(**ai_capture_scores(levers), preset=option)


# Worked examples, by hand: 0.72 + 0.13 x multiplier x (0.50 D + 0.325 E)
@pytest.mark.parametrize(
    ("preset_id", "option", "expected"),
    [
        ("statu_quo", "haute", 0.72),
        ("choc_offre_etat", "nulle", 0.72),
        ("choc_offre_etat", "centrale", 0.789875),  # lift 0.50 x 0.75 + 0.325 x 0.50 = 0.5375
        ("choc_offre_etat", "haute", 0.804697),  # lift 0.5375 / 0.825
        ("paquet_complet_2040", "centrale", 0.816688),  # lift 0.50 + 0.325 x 0.75 = 0.74375
        ("paquet_complet_2040", "haute", 0.837197),
    ],
)
def test_capture_rate_worked_examples(preset_id, option, expected):
    assert _phi(PRESET_BY_ID[preset_id].levers, option) == pytest.approx(expected, abs=1e-6)


def test_high_option_reaches_the_ceiling_only_at_full_strength():
    full = {"energie_deregulation": 1.0, "travail_licenciement": 1.0}
    assert _phi(full, "haute") == pytest.approx(PHI_CEILING)
    assert _phi(full, "centrale") == pytest.approx(0.82725)
    assert _phi(full, "nulle") == pytest.approx(PHI_STATUS_QUO)


@pytest.mark.parametrize(
    "levers",
    [
        {"smic_rgdu_slope": 1.0},
        {"travail_assurance_chomage": -20.0},  # the strongest cut: no weight since 2026-12-23
        {"travail_assurance_chomage": 15.0},
    ],
)
def test_rgdu_and_unemployment_insurance_do_not_move_capture(levers):
    assert _phi(levers, "haute") == pytest.approx(PHI_STATUS_QUO)


def test_default_is_central_and_options_are_ordered(panel):
    p = PRESET_BY_ID["choc_offre_etat"]

    def debt_2056(**kw):
        req = SimulationRequest(levers=p.levers, financement=p.financement, ai_enabled=True, **kw)
        return run_simulation(req, panel=panel).apu_rows[-1].debt_pct_gdp

    default, low, central, high = (
        debt_2056(),
        debt_2056(ai_capture="nulle"),
        debt_2056(ai_capture="centrale"),
        debt_2056(ai_capture="haute"),
    )
    assert DEFAULT_AI_CAPTURE == "centrale"
    assert default == central
    assert low > central > high


def test_unknown_option_is_refused_and_reference_follows_the_request(panel):
    with pytest.raises(ValueError, match="ai_capture"):
        run_simulation(
            SimulationRequest(levers={}, financement={}, ai_capture="forte"), panel=panel
        )
    req = SimulationRequest(levers={}, financement={}, ai_capture="haute")
    assert reference_request_for(req).ai_capture == "haute"


def test_capture_parameters_are_catalogued_as_assumptions():
    ids = ("status_quo", "ceiling", "weight_dereg", "weight_are", "weight_epl")
    entries = [PARAMETER_BY_ID[f"ai_capture_{i}"] for i in ids]
    # The starting value is an OECD ratio; the rest has no source
    assert [e.epistemic_status for e in entries] == ["sourced"] + 4 * ["assumption"]
    for e in entries:
        assert e.bounds[0] <= e.value <= e.bounds[1]
    assert [e.value for e in entries] == [0.72, 0.85, 0.50, 0.0, 0.325]
    assert set(AI_CAPTURE_LABELS) == set(AI_CAPTURE_LIFT_MULTIPLIER)


def test_presets_set_unemployment_insurance_and_employment_protection_alike():
    """Why moving the weight from #11 to #10 changed no published figure (docs/AI_CAPTURE.md)."""
    for p in PRESETS:
        if p.id == "paquet_allege_2040":  # added later, with no change to employment protection
            continue
        s = ai_capture_scores(p.levers)
        assert s["are_activation_score"] == pytest.approx(s["epl_reform"])


def test_each_lever_uses_its_own_weight():
    """Unequal intensities, so swapping #10 and #11 (equal in most presets) would be caught."""
    levers = {"travail_assurance_chomage": -5.0, "travail_licenciement": 1.0}
    # 0.72 + 0.13 x (0 x 0.25 + 0.325 x 1.0)
    assert _phi(levers, "centrale") == pytest.approx(0.76225)


def test_reference_must_use_the_same_option(panel):
    ref = run_simulation(SimulationRequest(levers={}, financement={}, ai_enabled=True), panel=panel)
    with pytest.raises(ValueError, match="reference_result"):
        run_simulation(
            SimulationRequest(levers={}, financement={}, ai_enabled=True, ai_capture="haute"),
            panel=panel,
            reference_result=ref,
        )


def test_export_shows_every_band_and_option():
    payload = build_atlas_payload()
    assert payload["ai_capture_default"] == "centrale"
    sc = payload["scenarios"]["choc_offre_etat"]
    sens = sc["ai_capture_sensitivity"]
    assert set(sens) == {"prudent", "central", "ambitieux"}
    for band, options in sens.items():
        assert list(options) == ["nulle", "centrale", "haute"]
        rates = [o["capture_rate"] for o in options.values()]
        assert rates == pytest.approx([0.72, 0.789875, 0.804697], abs=1e-6)
        gains = [o["ai_gain_2040_pct"] for o in options.values()]
        assert gains[0] < gains[1] < gains[2]
        # The central option is the scenario shown when the reader counts AI gains
        shown = sc["bands_with_ai"][band]["apu_rows"][-1]
        assert options["centrale"]["years"][-1]["debt_pct_gdp"] == shown["debt_pct_gdp"]
    # docs/AI_CAPTURE.md: one conclusion depends on this assumption
    moved = [
        (name, band)
        for name, scenario in payload["scenarios"].items()
        for band, options in scenario["ai_capture_sensitivity"].items()
        if len({o["is_solvent_2056"] for o in options.values()}) > 1
    ]
    assert moved == [("choc_offre_etat", "ambitieux")]


def test_ai_gains_are_an_option_on_both_sides(panel):
    """Decision of 2026-12-24: without a request, no gain in the package nor in the path without reform."""
    p = PRESET_BY_ID["paquet_complet_2040"]
    req = SimulationRequest(levers=p.levers, financement=p.financement)
    assert not req.ai_enabled and not reference_request_for(req).ai_enabled
    rows = run_simulation(req, panel=panel).apu_rows
    assert all(r.ai_tfp_level_pct == 0.0 for r in rows)
    with_ai = SimulationRequest(levers=p.levers, financement=p.financement, ai_enabled=True)
    assert reference_request_for(with_ai).ai_enabled
    assert run_simulation(with_ai, panel=panel).apu_rows[14].ai_tfp_level_pct > 1.0
