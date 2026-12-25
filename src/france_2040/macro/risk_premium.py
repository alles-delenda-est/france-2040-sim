"""Risk premium on new public borrowing, and the point where lenders stop: the same crisis rule as
``budget_fr_sim_test`` and CapiModel (decision of 2026-12-24, docs/RISK_PREMIUM.md).

The premium is added to RATE_STAR (4.0 %) on NEW borrowing. The average rate on the whole debt
follows slowly (macro/apu_e1_e12.py). It depends on debt at the end of the previous year:

- nothing up to 119 % of GDP, then a slope for each point above. Never negative: debt that falls
  does not bring the rate below RATE_STAR;
- a credible reform pays a smaller slope while debt is not rising and is below 200 % of GDP;
- the total rate stops at 15 %. That is a limit of the calculation, not a forecast.

Presets, in basis points (0.01 point) per point of debt:

- "aucune":   0. The European Commission's baseline has no premium that depends on debt.
- "faible":   2. Lower end of the literature (CBO via Neveu & Schafer 2024; Poghosyan 2012; IMF
              WP/25/142 gives 2-3).
- "centrale": 3 (DEFAULT). Pamies, Carnot & Patarau (2021), the Commission's own source: "close to
              3 bps"; Engen-Hubbard 2.8-3.3; Dallas Fed WP 2513 about 3.
- "elevee":   6. The Commission's financial-stress test (0.06 x debt above 90 %); Pamies et al. find
              the effect "in the high part" of the 2-7 range above about 95 % of GDP.
- "panique":  3, then 25 for each point above 150 % of GDP (5 for a credible reform). CapiModel's
              assumption for a market panic: chosen, not estimated.

Forced restructuring: the first year when debt passes 250 % of GDP, or when new borrowing costs
14.5 %. These limits are choices, not estimates; no lender is assumed beyond them, so figures after
that year have no meaning. Years above EMPIRICAL_DEBT_RANGE_MAX of GDP are flagged: no study
measures the slopes there.
"""

from __future__ import annotations

from typing import Literal

from france_2040.parameters import EMPIRICAL_DEBT_RANGE_MAX_PCT, RISK_PREMIUM_DEFAULT_SLOPE_BP
from france_2040.shared_assumptions import shared_range, shared_value

RiskPremiumPreset = Literal["aucune", "faible", "centrale", "elevee", "panique"]
RISK_PREMIUM_PRESETS: tuple[RiskPremiumPreset, ...] = (
    "aucune",
    "faible",
    "centrale",
    "elevee",
    "panique",
)
DEFAULT_RISK_PREMIUM: RiskPremiumPreset = "centrale"
PANIC: RiskPremiumPreset = "panique"

SLOPE_BP_PER_PT: dict[str, float] = {
    "aucune": 0.0,
    "faible": 2.0,
    "centrale": RISK_PREMIUM_DEFAULT_SLOPE_BP,  # catalogue entry risk_premium_slope_central
    "elevee": 6.0,
    "panique": RISK_PREMIUM_DEFAULT_SLOPE_BP,
}
LABELS: dict[str, str] = {
    "aucune": "Aucune prime (convention Commission, scénario de base)",
    "faible": "Faible : 0,02 point par point de dette",
    "centrale": "Centrale : 0,03 point par point de dette",
    "elevee": "Élevée : 0,06 point par point de dette (test de stress Commission)",
    "panique": "Panique des marchés : 0,25 point par point de dette au-delà de 150 % du PIB",
}
# 200 % of GDP: beyond any advanced-economy estimate sample (catalogue: empirical_debt_range_max)
EMPIRICAL_DEBT_RANGE_MAX: float = EMPIRICAL_DEBT_RANGE_MAX_PCT / 100.0

PREMIUM_START_PCT: float = shared_value("dette.seuil_prime")
CREDIBLE_SLOPE_BP: float = shared_value("dette.beta_credible")
PANIC_START_PCT: float = shared_value("dette.panique.seuil")
PANIC_SLOPE_BP: float = shared_value("dette.panique.beta")
PANIC_CREDIBLE_SLOPE_BP: float = shared_value("dette.panique.beta_credible")
# A reform is credible when, without any premium, it lowers average debt in 2027-2056 by this much
CREDIBLE_DEBT_CUT_PTS: float = shared_value("dette.credit.baisse_min")
CREDIBLE_DEBT_MAX_PCT: float = shared_value("dette.credit.dette_max")
RATE_CEILING: float = shared_value("dette.taux_max") / 100.0
# Other rates before the premium that the site shows beside 4.0 %: the low and high ends of the range
BASE_RATE_OPTIONS_PCT: tuple[float, float] = shared_range("dette.taux_base")
RESTRUCTURING_DEBT_PCT: float = shared_value("dette.restructuration.dette")
RESTRUCTURING_RATE_PCT: float = shared_value("dette.restructuration.taux")


def validate_preset(preset: str) -> RiskPremiumPreset:
    if preset not in SLOPE_BP_PER_PT:
        raise ValueError(f"unknown risk premium preset {preset!r}; expected {RISK_PREMIUM_PRESETS}")
    return preset  # type: ignore[return-value]


def risk_premium(debt_ratio: float, preset: str, *, credited: bool = False) -> float:
    """Premium over RATE_STAR on new borrowing, as a decimal rate (0.01 = 1 point)."""

    def part(slope_bp: float, credible_slope_bp: float, start_pct: float) -> float:
        slope = min(slope_bp, credible_slope_bp) if credited else slope_bp
        return slope / 10_000.0 * max(0.0, 100.0 * debt_ratio - start_pct)

    calm = part(SLOPE_BP_PER_PT[validate_preset(preset)], CREDIBLE_SLOPE_BP, PREMIUM_START_PCT)
    if preset != PANIC:
        return calm
    return max(calm, part(PANIC_SLOPE_BP, PANIC_CREDIBLE_SLOPE_BP, PANIC_START_PCT))


def can_be_credited(debt_ratio: float, debt_ratio_before: float | None) -> bool:
    """Whether a credible reform pays the smaller slope this year: debt did not rise last year."""
    return (
        debt_ratio_before is not None
        and debt_ratio <= debt_ratio_before + 1e-9
        and 100.0 * debt_ratio <= CREDIBLE_DEBT_MAX_PCT
    )
