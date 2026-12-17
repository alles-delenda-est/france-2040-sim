"""Macro & structural modules (AI × Labour, LVT capitalisation, Pensions, APU E1–E12)."""

from .ai_productivity import compute_ai_tfp_path
from .apu_e1_e12 import YearlyApuRow, project_apu_e1_e12
from .lvt_housing import (
    compute_incremental_lvt_state,
    compute_rent_absorption_share,
    solve_incremental_lvt_rate_exact,
)
from .pensions import PensionTailSummary, project_pension_module

__all__ = [
    "PensionTailSummary",
    "YearlyApuRow",
    "compute_ai_tfp_path",
    "compute_incremental_lvt_state",
    "compute_rent_absorption_share",
    "project_apu_e1_e12",
    "project_pension_module",
    "solve_incremental_lvt_rate_exact",
]
