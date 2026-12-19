"""Sovereign risk premium on new public borrowing: sourced presets, no unsourced cap.

The premium is a slope, in basis points per point of debt/GDP above today's ratio (115.7 %,
end-2025), so today's issuance rate (RATE_STAR) is unchanged under every preset. It applies to
NEW issuance; the average rate on the stock follows with the debt-inertia rule in the APU loop.

Presets (see docs/RISK_PREMIUM.md for sources and confidence):
- "aucune":   0 bp. The European Commission's Debt Sustainability Monitor baseline has no
              debt-dependent premium (it uses market forward rates).
- "faible":   2 bp per point. Lower end of the literature (CBO via Neveu & Schafer 2024;
              Poghosyan 2012; IMF WP/25/142 gives 2-3 bp).
- "centrale": 3 bp per point (DEFAULT). Pamies, Carnot & Patarau (2021), the Commission's own
              source: "close to 3 bps"; Engen-Hubbard 2.8-3.3 bp; Dallas Fed WP 2513 ~3 bp.
- "elevee":   6 bp per point. The Commission's financial-stress test slope (0.06 x debt above
              90 %); Pamies et al. find the effect "in the high part" of the 2-7 bp range above
              ~95 % of GDP.

There is no cap on the premium. We found no source for one, and the ECB's TPI is conditional:
among its criteria is compliance with the EU fiscal framework, including the Council's
recommendations under an excessive deficit procedure (France is under one), so it cannot be
assumed to cap French spreads. Instead, years with debt above
EMPIRICAL_DEBT_RANGE_MAX of GDP are flagged as beyond the range these slopes were estimated on.
A floor of -50 bp limits the discount when debt falls well below today's level.
"""

from __future__ import annotations

from typing import Literal

from france_2040.parameters import EMPIRICAL_DEBT_RANGE_MAX_PCT, RISK_PREMIUM_DEFAULT_SLOPE_BP

RiskPremiumPreset = Literal["aucune", "faible", "centrale", "elevee"]
RISK_PREMIUM_PRESETS: tuple[RiskPremiumPreset, ...] = ("aucune", "faible", "centrale", "elevee")
DEFAULT_RISK_PREMIUM: RiskPremiumPreset = "centrale"

SLOPE_BP_PER_PT: dict[str, float] = {
    "aucune": 0.0,
    "faible": 2.0,
    "centrale": RISK_PREMIUM_DEFAULT_SLOPE_BP,  # catalogue entry risk_premium_slope_central
    "elevee": 6.0,
}
LABELS: dict[str, str] = {
    "aucune": "Aucune prime (convention Commission, scénario de base)",
    "faible": "Faible : 2 pb par point de dette",
    "centrale": "Centrale : 3 pb par point de dette",
    "elevee": "Élevée : 6 pb par point de dette (test de stress Commission)",
}
PREMIUM_FLOOR: float = -0.005  # -50 bp
# 200 % of GDP: beyond any advanced-economy estimate sample (catalogue: empirical_debt_range_max)
EMPIRICAL_DEBT_RANGE_MAX: float = EMPIRICAL_DEBT_RANGE_MAX_PCT / 100.0
RATE_CEILING: float = 0.25  # numerical guard only; never reached on the presets above


def validate_preset(preset: str) -> RiskPremiumPreset:
    if preset not in SLOPE_BP_PER_PT:
        raise ValueError(f"unknown risk premium preset {preset!r}; expected {RISK_PREMIUM_PRESETS}")
    return preset  # type: ignore[return-value]


def risk_premium(debt_ratio: float, debt_ratio_ref: float, preset: str) -> float:
    """Premium over RATE_STAR on new issuance, as a decimal rate."""
    slope = SLOPE_BP_PER_PT[validate_preset(preset)] / 10_000.0
    return max(PREMIUM_FLOOR, slope * 100.0 * (debt_ratio - debt_ratio_ref))
