"""Static cost of reshaping the 2026 employer-contribution relief (RGDU, lever ``smic_rgdu_slope``).

Why this is computed here rather than by policyengine-fr: the relief depends on *hourly* pay
relative to the SMIC (the SMIC is prorated to the hours worked, CSS art. L241-13 and D241-7).
The synthetic panel only carries annual pay, and policyengine-fr does not prorate, so on the
panel it gives the full rate to every part-time or part-year worker: 151 Md EUR of relief for
private employees against ~75 Md EUR officially (check of 2026-12-22). The static cost is
therefore computed on the private sector's full-time-equivalent (EQTP) wage distribution
(Insee), with the legal formula, and scaled to the official relief envelope:

    cost(design) = envelope x (relief per EQTP under the design / relief per EQTP under 2026 law - 1)

The design moves, with the lever's intensity in [0, 1], from 2026 law to the target chosen on
2026-12-22: a linear relief ending at 2.5 SMIC, with the rate at the SMIC cut by 4.05 points
(Bozio-Wasmer central scenario) and no 2 % floor (which leaves a cliff at the exit). Aim: a
flatter, uniform withdrawal of the relief as pay rises ("desmicardisation").

Approximations: the wage distribution is a split log-normal fitted to the 2023 deciles (pay
below the SMIC hourly rate is set to the SMIC); pay is measured against the SMIC, not the
2026 frozen RGDU reference (1,823.03 EUR a month); no behavioural response (static cost).
The share of jobs paid exactly at the SMIC drives the result most (the SMIC rate is cut): with
15 % of full-time equivalents at the SMIC instead of the ~5 % the Insee deciles imply, the cost
at full intensity falls from 2.1 to 1.0 Md EUR (Dares counts ~12 % of employees at the SMIC,
but on base hourly pay, whereas the relief uses total pay including bonuses).
Two smaller approximations: every job gets the rate of firms under 50 employees (0.3981); with
the 50-and-over rate (0.4021) the full-intensity cost is 2.3 instead of 2.1 Md EUR. And the
Insee deciles are net pay, the relief uses gross: above the social-security ceiling (~2.1 SMIC)
gross multiples run 1-2 % above net ones, a second-order effect near the exit.
The results are cached: a sensitivity run that patches T_MAX_2026 or the RGDU_* inputs must call
rgdu_static_cost_md.cache_clear() and _eqtp_pay_grid.cache_clear().

Inputs are in france_2040.parameters (RGDU_*); worked examples in tests/test_rgdu_cost.py.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from statistics import NormalDist

import numpy as np

from france_2040.parameters import (
    RGDU_EQTP_NET_D1_2023_EUR,
    RGDU_EQTP_NET_D5_2023_EUR,
    RGDU_EQTP_NET_D9_2023_EUR,
    RGDU_RELIEF_ENVELOPE_MD,
    RGDU_SMIC_NET_MONTHLY_2023_EUR,
)


@dataclass(frozen=True)
class RgduDesign:
    """Parameters of the relief curve (policyengine-fr ``make_rgdu_slope_reform`` arguments)."""

    exposant: float
    seuil_sortie_smic: float
    t_min: float
    delta_t_max: float  # change in the rate at the SMIC (T), in rate points / 100


# 2026 law (Loi 2025-199, Decret 2025-887 / 2026-509): T = 0.3981 (< 50 employees).
LAW_2026 = RgduDesign(exposant=1.75, seuil_sortie_smic=3.0, t_min=0.02, delta_t_max=0.0)
T_MAX_2026: float = 0.3981
# Target design, decision 2026-12-22.
TARGET_2026_12_22 = RgduDesign(exposant=1.0, seuil_sortie_smic=2.5, t_min=0.0, delta_t_max=-0.0405)


def rgdu_design(intensity: float) -> RgduDesign:
    """Relief curve for a lever intensity in [0, 1]: each parameter moves linearly from 2026
    law (0) to the target design (1)."""
    if not (np.isfinite(intensity) and 0.0 <= intensity <= 1.0):
        raise ValueError(f"smic_rgdu_slope intensity must be in [0, 1], got {intensity}")
    a, b = LAW_2026, TARGET_2026_12_22

    def mix(x: float, y: float) -> float:
        return x + (y - x) * intensity

    return RgduDesign(
        exposant=mix(a.exposant, b.exposant),
        seuil_sortie_smic=mix(a.seuil_sortie_smic, b.seuil_sortie_smic),
        t_min=mix(a.t_min, b.t_min),
        delta_t_max=mix(a.delta_t_max, b.delta_t_max),
    )


def relief_coefficient(pay_smic: np.ndarray, design: RgduDesign) -> np.ndarray:
    """Legal relief coefficient (share of gross pay) for hourly pay in multiples of the SMIC,
    as in policyengine-fr's ``reduction_generale`` (before the 4-decimal rounding)."""
    r = np.asarray(pay_smic, dtype=np.float64)
    t_max = T_MAX_2026 + design.delta_t_max
    seuil = design.seuil_sortie_smic
    x = np.clip((seuil / np.maximum(r, 1e-9) - 1.0) / (seuil - 1.0), 0.0, 1.0)
    coef = np.minimum(t_max, design.t_min + max(t_max - design.t_min, 0.0) * x**design.exposant)
    return np.where((r > 0.0) & (r < seuil), coef, 0.0)


@lru_cache(maxsize=1)
def _eqtp_pay_grid(n: int = 20_000) -> np.ndarray:
    """Deterministic quantile grid of private-sector EQTP pay, in multiples of the SMIC."""
    d1, d5, d9 = (
        v / RGDU_SMIC_NET_MONTHLY_2023_EUR
        for v in (RGDU_EQTP_NET_D1_2023_EUR, RGDU_EQTP_NET_D5_2023_EUR, RGDU_EQTP_NET_D9_2023_EUR)
    )
    z90 = NormalDist().inv_cdf(0.9)
    s_lo, s_hi = np.log(d5 / d1) / z90, np.log(d9 / d5) / z90
    nd = NormalDist()
    z = np.array([nd.inv_cdf((k + 0.5) / n) for k in range(n)])
    pay = np.maximum(d5 * np.exp(np.where(z < 0.0, s_lo, s_hi) * z), 1.0)
    pay.setflags(write=False)  # shared through the cache: callers must not modify it
    return pay


def relief_per_eqtp_smic(design: RgduDesign) -> float:
    """Average relief per full-time-equivalent job, in multiples of the annual SMIC."""
    r = _eqtp_pay_grid()
    return float(np.mean(relief_coefficient(r, design) * r))


@lru_cache(maxsize=64)
def rgdu_static_cost_md(intensity: float) -> float:
    """Static cost to public finances (Md EUR a year, positive = revenue lost; negative =
    saving) of moving the relief to ``rgdu_design(intensity)``, scaled to the official envelope."""
    if intensity == 0.0:
        return 0.0
    base = relief_per_eqtp_smic(LAW_2026)
    return RGDU_RELIEF_ENVELOPE_MD * (relief_per_eqtp_smic(rgdu_design(intensity)) / base - 1.0)
