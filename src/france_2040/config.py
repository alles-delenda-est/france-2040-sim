"""Canonical macroeconomic, demographic, and panel constants for France 2040."""

from __future__ import annotations

from typing import Literal

# Canonical French metropolitan household perimeter (aligned with policyengine-fr 2025/2026)
N_HOUSEHOLDS: int = 31_700_000
N_SAMPLE: int = 40_000
MIN_CELL_RECORDS: int = 30

START_YEAR: int = 2026
HEADLINE_YEAR: int = 2040
END_YEAR: int = 2056
TAIL_END_YEAR: int = 2075

EpistemicBand = Literal["prudent", "central", "ambitieux"]
BANDS: tuple[EpistemicBand, ...] = ("prudent", "central", "ambitieux")

FinancementMode = Literal[
    "deficit",
    "tva",
    "csg",
    "lvt_incremental",
    "depenses",
]
FINANCEMENT_MODES: tuple[FinancementMode, ...] = (
    "deficit",
    "tva",
    "csg",
    "lvt_incremental",
    "depenses",
)

# 2025/2026 consolidated Maastricht APU baseline anchors (Md EUR, budget_fr_sim_test E1-E12)
GDP_2026_MD: float = 3_075.0
DEBT_2026_MD: float = 3_620.0  # ~117.7% GDP
PRIMARY_DEFICIT_RATIO_2026: float = -0.029  # -2.9% GDP primary deficit before interest
REVENUE_RATIO_2026: float = 0.514
SPENDING_RATIO_2026: float = 0.543

REF_REAL_GROWTH: float = 0.011  # 1.1%/yr baseline real GDP growth
REF_INFLATION: float = 0.020  # 2.0%/yr baseline CPI
RATE_STAR: float = 0.0438  # Weighted BTF/OAT issuance rate
DEBT_INERTIA_M: float = 8.45  # Average debt maturity (years)
SPREAD_BETA_BP_PER_PT: float = 3.0  # 3 bp per debt/GDP percentage point
SPREAD_MAX: float = 0.04  # +400 bp cap
FISCAL_MULTIPLIER: float = 0.45  # short-run multiplier on discretionary consolidation
EPS_DEMAND: float = 0.60
EPS_OFFRE: float = 0.436
DEMAND_PERSISTENCE_LAMBDA: float = 0.70

# Household built land & real estate baseline (Insee Comptes de patrimoine)
HOUSEHOLD_LAND_VALUE_MD: float = 4_221.0
ECONOMY_LAND_VALUE_MD: float = 6_700.0
LAND_R0_DISCOUNT_MINUS_G: float = 0.030  # r - g = 3.0%
LAND_TAU0: float = 0.005  # baseline ~0.5% effective recurrent property tax

# Pension reform yields (2026 EUR, full ramp). Single source for simulator AND pension module.
# Équinoxe progressive pension reductions: ~20.5 Md EUR/yr (CapiModel `equinoxeSavings`,
# critique.md). The separate 10% pension-abatement removal (~7.0 Md EUR, an IR measure)
# is NOT included here (open question for Patrick).
EQUINOXE_SAVINGS_MD: float = 20.5
# Legal retirement age: savings per year of age. 9.5 kept as-is in this PR; reconciled with
# budget_fr_sim_test (`rend.age_legal.hausse` = 4.95) in the parameter-catalogue PR.
AGE_LEGAL_SAVINGS_MD_PER_YEAR: float = 9.5
PENSION_INDEXATION_MD_PER_PP: float = 8.2
