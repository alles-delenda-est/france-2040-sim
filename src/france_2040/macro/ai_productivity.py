"""Saturating AI × Labour productivity module (transitory level shift, capped capture Φ)."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

from france_2040.config import EpistemicBand
from france_2040.parameters import (
    AI_CAPTURE_CEILING,
    AI_CAPTURE_STATUS_QUO,
    AI_CAPTURE_WEIGHT_ARE,
    AI_CAPTURE_WEIGHT_DEREG,
    AI_CAPTURE_WEIGHT_EPL,
    AI_CAPTURE_WEIGHT_RGDU_EXCLUDED,
)

# Literature-calibrated TFP peak rates (pp/yr) over ~10-year diffusion S-curve:
# - Prudent: Acemoglu-plus (+0.10 pp/yr TFP, ~1% cumulative level)
# - Central: European OECD/Bergeaud/IMF midpoint (+0.30 pp/yr TFP, ~3% cumulative level)
# - Ambitieux: OECD G7 rapid-adoption upper bound (+0.65 pp/yr TFP, ~6.5% cumulative level)
AI_FRONTIER_PEAK_PP: dict[EpistemicBand, float] = {
    "prudent": 0.10,
    "central": 0.30,
    "ambitieux": 0.65,
}

PHI_STATUS_QUO: float = AI_CAPTURE_STATUS_QUO
# Upper bound on capture (assumption, < 1.0: docs/AI_CAPTURE.md). It is a cap, not a target: with the
# levers as wired since 2026-12-22 (RGDU excluded), the highest reachable rate is ~0.81.
PHI_CEILING: float = AI_CAPTURE_CEILING

# How far the reform levers move the capture rate. No source identifies the weights, so readers
# see the results under all three (docs/AI_CAPTURE.md); "centrale" is the model's default.
AiCapturePreset = Literal["nulle", "centrale", "haute"]
DEFAULT_AI_CAPTURE: AiCapturePreset = "centrale"
AI_CAPTURE_LIFT_MULTIPLIER: dict[AiCapturePreset, float] = {
    "nulle": 0.0,  # reforms leave the capture rate at its status-quo value
    "centrale": 1.0,
    # rescaled so that the weighted levers together at full strength reach the ceiling
    "haute": 1.0 / (AI_CAPTURE_WEIGHT_DEREG + AI_CAPTURE_WEIGHT_ARE + AI_CAPTURE_WEIGHT_EPL),
}
AI_CAPTURE_LABELS: dict[AiCapturePreset, str] = {
    "nulle": "Réformes sans effet sur la captation",
    "centrale": "Poids centraux",
    "haute": "Poids relevés (plafond atteint à pleine intensité)",
}


def validate_ai_capture(preset: str) -> None:
    if preset not in AI_CAPTURE_LIFT_MULTIPLIER:
        raise ValueError(
            f"ai_capture must be one of {tuple(AI_CAPTURE_LIFT_MULTIPLIER)}, got {preset!r}"
        )


@dataclass(frozen=True)
class AiYearEffect:
    year: int
    frontier_pp: float
    phi_capture: float
    realized_tfp_pp: float
    cumulative_level_pct: float


def compute_capture_rate_phi(
    *,
    energie_dereg: float,
    are_activation_score: float,
    rgdu_reform: float,
    epl_reform: float,
    preset: AiCapturePreset = DEFAULT_AI_CAPTURE,
) -> float:
    """Compute French capture rate Φ ∈ [0.62, 0.85] without double-counting EPL.

    Weights: product/energy/datacenter deregulation (#24) 0.50, EPL (#10) 0.325, unemployment
    insurance (#11) 0 since 2026-12-23 (no evidence found; its 0.175 moved to EPL, which has the
    best). All are assumptions (docs/AI_CAPTURE.md).
    The simulator passes ``rgdu_reform=0``: since 2026-12-22 the RGDU redesign (#12) has no
    AI-capture effect. Bozio-Wasmer (2024, p. 111) name the mechanism (subsidised low-wage labour
    can lead firms to under-invest in technology) but call such firm-level effects very hard to
    identify empirically, and its productivity gain is already in the labour wedge
    (``RGDU_SUPPLY_GDP_PCT_AT_FULL_INTENSITY``), so counting it here too would double-count.

    The RGDU's former weight (0.175 of the lift) is deliberately NOT moved to another lever, so the
    highest rate the simulator can reach is 0.62 + 0.23 x 0.825 = 0.81, below ``PHI_CEILING``.
    The argument is kept for sensitivity runs.

    ``preset`` scales the whole lift (see ``AI_CAPTURE_LIFT_MULTIPLIER``).
    """
    validate_ai_capture(preset)
    dereg = min(max(energie_dereg, 0.0), 1.0)
    are = min(max(are_activation_score, 0.0), 1.0)
    rgdu = min(max(rgdu_reform, 0.0), 1.0)
    epl = min(max(epl_reform, 0.0), 1.0)
    raw_lift = AI_CAPTURE_LIFT_MULTIPLIER[preset] * (
        AI_CAPTURE_WEIGHT_DEREG * dereg
        + AI_CAPTURE_WEIGHT_ARE * are
        + AI_CAPTURE_WEIGHT_RGDU_EXCLUDED * rgdu
        + AI_CAPTURE_WEIGHT_EPL * epl
    )
    return min(PHI_CEILING, PHI_STATUS_QUO + (PHI_CEILING - PHI_STATUS_QUO) * raw_lift)


def ai_capture_scores(levers: Mapping[str, float]) -> dict[str, float]:
    """Reform intensities (0..1) feeding the capture rate, from a scenario's lever settings."""
    return {
        "energie_dereg": levers.get("energie_deregulation", 0.0),
        # The lever's strongest setting is a 20 % cut in unemployment-benefit generosity
        "are_activation_score": max(0.0, -levers.get("travail_assurance_chomage", 0.0)) / 20.0,
        # The RGDU redesign does not feed the capture rate: the mechanism is plausible but
        # unquantified, and its productivity gain is already counted in the labour wedge
        # (RGDU_SUPPLY_GDP_PCT_AT_FULL_INTENSITY).
        "rgdu_reform": 0.0,
        "epl_reform": levers.get("travail_licenciement", 0.0),
    }


def compute_ai_tfp_path(
    years: list[int],
    band: EpistemicBand,
    *,
    ai_enabled: bool = True,
    energie_dereg: float = 0.0,
    are_activation_score: float = 0.0,
    rgdu_reform: float = 0.0,
    epl_reform: float = 0.0,
    capture_preset: AiCapturePreset = DEFAULT_AI_CAPTURE,
) -> list[AiYearEffect]:
    """Compute transitory S-curve AI TFP ramp (saturating by ~2041, zero permanent growth drift)."""
    if not ai_enabled:
        return [AiYearEffect(y, 0.0, 0.0, 0.0, 0.0) for y in years]

    peak = AI_FRONTIER_PEAK_PP[band]
    phi = compute_capture_rate_phi(
        energie_dereg=energie_dereg,
        are_activation_score=are_activation_score,
        rgdu_reform=rgdu_reform,
        epl_reform=epl_reform,
        preset=capture_preset,
    )

    out: list[AiYearEffect] = []
    cum_pct = 0.0
    for y in years:
        # Bell-shaped diffusion impulse centered at 2033 (width 3.2y), vanishing after ~2043
        if y < 2026:
            impulse = 0.0
        else:
            t = y - 2026
            # Normalized Gaussian pulse summing to ~10.0 years of peak rate -> ~10 * peak cumulative level
            impulse = math.exp(-0.5 * ((t - 7.0) / 3.5) ** 2) * (
                10.0 / (3.5 * math.sqrt(2.0 * math.pi))
            )
            if y > 2044:
                impulse = 0.0
        frontier_pp = peak * impulse
        realized_pp = frontier_pp * phi
        cum_pct += realized_pp
        out.append(
            AiYearEffect(
                year=y,
                frontier_pp=frontier_pp,
                phi_capture=phi,
                realized_tfp_pp=realized_pp,
                cumulative_level_pct=cum_pct,
            )
        )
    return out
