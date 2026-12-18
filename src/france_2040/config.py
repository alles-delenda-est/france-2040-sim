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
# Gross Maastricht debt at the START of 2026 = end-2025 stock: 115.7 % of 2025 GDP (Insee,
# comptes nationaux, 29 May 2026; 2025 GDP ~2,990 Md EUR from the 152.5 Md EUR = 5.1 % deficit)
DEBT_2026_MD: float = 3_460.0
# 2026 APU interest charge, PLF 2027 (Oct 2026): 79.2 Md EUR -> effective rate on the stock
INTEREST_2026_MD: float = 79.2
# The reference primary balance is in macro/reference_path.py (sourced, two variants)
REVENUE_RATIO_2026: float = 0.514
SPENDING_RATIO_2026: float = 0.543

REF_REAL_GROWTH: float = 0.011  # 1.1%/yr baseline real GDP growth
REF_INFLATION: float = 0.020  # 2.0%/yr baseline CPI
# Weighted issuance rate at today's debt ratio. 3.75 % (decision 2026-12-18), was 3.5 %:
# - AFT: weighted average rate on 2026 medium/long-term OAT issuance 3.71 % (to 30 Nov 2026);
# - reproduces PLF 2027 APU interest of ~91 Md EUR in 2027 (91.3; 3.5 % gave 89.8);
# - the PLF assumes a 10-year OAT of 4.2 % end-2026 / 4.3 % end-2027; TEC10 4.49 % (17 Dec 2026).
# Short bills (BTF) issue lower, but are a small share of the stock. See docs/RISK_PREMIUM.md.
RATE_STAR: float = 0.0375
SPREAD_DEBT_RATIO_REF: float = 1.157  # debt ratio at which RATE_STAR applies (end-2025)
DEBT_INERTIA_M: float = 8.45  # Average debt maturity (years)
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
# Removal of the 10 % income-tax allowance on pensions (abattement de 10 %, CGI art. 158-5-a),
# 2026 EUR, full removal. Official tax-expenditure costing: 4.54 Md EUR (2024) and 4.96 Md EUR
# (2025), annexe Voies et moyens tome II; ~5.3 Md EUR cited for 2026. CapiModel uses
# A0 = 7.0 Md EUR, about 40 % above the official costing (open question for Patrick).
PENSION_ALLOWANCE_REMOVAL_MD: float = 5.0
