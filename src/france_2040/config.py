"""Canonical macroeconomic, demographic, and panel constants for France 2040."""

from __future__ import annotations

from typing import Literal

from france_2040.parameters import (  # noqa: F401
    AGE_LEGAL_COST_MD_PER_YEAR_DOWN,
    AGE_LEGAL_SAVINGS_MD_PER_YEAR_UP,
    EQUINOXE_SAVINGS_MD,
    PENSION_ALLOWANCE_REMOVAL_MD,
    PENSION_INDEXATION_MD_PER_PP,
)
from france_2040.shared_assumptions import shared_reference, shared_value

# Canonical French metropolitan household perimeter (aligned with policyengine-fr 2025/2026)
N_HOUSEHOLDS: int = 31_700_000  # older panel of 40,000 records only
# Households of the simulated population in 2026 (population/households.py): amounts "per household"
HOUSEHOLDS_2026: int = 31_980_000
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

# Public accounts at the end of 2025 and the path without reform. All of it is read from
# budget_fr_sim_test, so that both simulators start from the same place and follow the same path
# (decision of 2026-12-24, docs/DECISION_NO_REFORM_PATH.md). The yearly GDP and primary balance are
# in macro/reference_path.py.
GDP_2025_MD: float = shared_value("base.pib.2025")
GDP_2026_MD: float = shared_reference("pib_md")[START_YEAR]
DEBT_2024_MD: float = shared_value("base.dette.2024")  # sets the share refinanced in 2026
DEBT_2025_MD: float = shared_value("base.dette.2025")
AVERAGE_RATE_2025: float = shared_value("dette.i_moy_2025") / 100.0  # paid on the whole debt
REVENUE_RATIO_2026: float = 0.514
SPENDING_RATIO_2026: float = 0.543

# Growth and inflation from 2028 on. Earlier years are in the yearly GDP path: use gdp_index()
# (macro/reference_path.py) to scale an amount with GDP, never a power of these two rates.
REF_REAL_GROWTH: float = shared_value("macro.g.potentielle") / 100.0
REF_INFLATION: float = shared_value("macro.pi.long") / 100.0
# Rate on new borrowing before any risk premium: 4.0 %, shown beside 3.75 and 4.4 %.
RATE_STAR: float = shared_value("dette.taux_base") / 100.0
DEBT_INERTIA_M: float = shared_value("dette.M")  # Average debt maturity (years)
FISCAL_MULTIPLIER: float = 0.45  # short-run multiplier on discretionary consolidation
EPS_DEMAND: float = shared_value("fisc.eps")  # budget balance per point of GDP, demand
EPS_OFFRE: float = shared_value("fisc.eps_offre")  # same, for lasting effects on GDP
DEMAND_PERSISTENCE_LAMBDA: float = shared_value("dem.lambda")

# Household built land & real estate baseline (Insee Comptes de patrimoine)
HOUSEHOLD_LAND_VALUE_MD: float = 4_221.0
ECONOMY_LAND_VALUE_MD: float = 6_700.0
LAND_R0_DISCOUNT_MINUS_G: float = 0.030  # r - g = 3.0%
LAND_TAU0: float = 0.005  # baseline ~0.5% effective recurrent property tax

# Pension reform yields (2026 EUR, full ramp): imported from the single parameter catalogue
# (`france_2040.parameters`) so simulator, pension module, and docs share identical values.
AGE_LEGAL_SAVINGS_MD_PER_YEAR: float = AGE_LEGAL_SAVINGS_MD_PER_YEAR_UP
