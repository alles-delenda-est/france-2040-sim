"""Adapter protocol separating statistical targets from data backend."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class CalibrationTables:
    """Distributional and macro targets consumed by the 40k panel builder."""

    source_name: str
    n_households: int
    income_lognorm_mu: float
    income_lognorm_sigma: float
    income_pareto_alpha: float
    wealth_lognorm_mu: float
    wealth_lognorm_sigma: float
    wealth_pareto_alpha: float
    copula_rho: float
    copula_df: int | None
    homeowner_share: float
    hlm_tenant_share: float
    private_tenant_share: float
    tight_zone_share: float
    macro_targets_2026: dict[str, float]


class CalibrationSourceAdapter(Protocol):
    """Protocol implemented by open-data and future restricted CASD/Quetelet adapters."""

    def load_tables(self) -> CalibrationTables:
        """Return calibrated distributional parameters and macro validation targets."""
        ...
