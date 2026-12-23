"""Saturating AI × Labour productivity module (transitory level shift, capped capture Φ)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from france_2040.config import EpistemicBand

# Literature-calibrated TFP peak rates (pp/yr) over ~10-year diffusion S-curve:
# - Prudent: Acemoglu-plus (+0.10 pp/yr TFP, ~1% cumulative level)
# - Central: European OECD/Bergeaud/IMF midpoint (+0.30 pp/yr TFP, ~3% cumulative level)
# - Ambitieux: OECD G7 rapid-adoption upper bound (+0.65 pp/yr TFP, ~6.5% cumulative level)
AI_FRONTIER_PEAK_PP: dict[EpistemicBand, float] = {
    "prudent": 0.10,
    "central": 0.30,
    "ambitieux": 0.65,
}

PHI_STATUS_QUO: float = 0.62
# Upper bound on capture (IMF WP/25/67 + OECD IPM 48; < 1.0). It is a cap, not a target: with the
# levers as wired since 2026-12-22 (RGDU excluded), the highest reachable rate is ~0.81.
PHI_CEILING: float = 0.85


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
) -> float:
    """Compute French capture rate Φ ∈ [0.62, 0.85] without double-counting EPL.

    Driven primarily by product/energy/datacenter deregulation (#24) and labour
    mobility/activation (#11), with modest weight on EPL (#10, per Cette-Lopez-Mairesse).
    The simulator passes ``rgdu_reform=0``: since 2026-12-22 the RGDU redesign (#12) has no
    AI-capture effect. Bozio-Wasmer (2024, p. 111) name the mechanism (subsidised low-wage labour
    can lead firms to under-invest in technology) but call such firm-level effects very hard to
    identify empirically, and its productivity gain is already in the labour wedge
    (``RGDU_SUPPLY_GDP_PCT_AT_FULL_INTENSITY``), so counting it here too would double-count.

    Its former weight (0.175 of the lift) is deliberately NOT moved to another lever, so the
    highest rate the simulator can reach is 0.62 + 0.23 x 0.825 = 0.81, below ``PHI_CEILING``.
    The argument is kept for sensitivity runs.
    """
    dereg = min(max(energie_dereg, 0.0), 1.0)
    mobility = min(max(0.5 * are_activation_score + 0.5 * rgdu_reform, 0.0), 1.0)
    epl = min(max(epl_reform, 0.0), 1.0)
    raw_lift = 0.50 * dereg + 0.35 * mobility + 0.15 * epl
    return min(PHI_CEILING, PHI_STATUS_QUO + (PHI_CEILING - PHI_STATUS_QUO) * raw_lift)


def compute_ai_tfp_path(
    years: list[int],
    band: EpistemicBand,
    *,
    ai_enabled: bool = True,
    energie_dereg: float = 0.0,
    are_activation_score: float = 0.0,
    rgdu_reform: float = 0.0,
    epl_reform: float = 0.0,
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
