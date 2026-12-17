"""40,000-household stratified synthetic panel, raking, and longitudinal transitions."""

from .allocation import StratumSpec, build_40k_allocation, compute_kish_deff
from .generator import SyntheticPanel, build_synthetic_panel
from .raking import raked_weights_and_validate
from .transitions import step_panel_year

__all__ = [
    "StratumSpec",
    "SyntheticPanel",
    "build_40k_allocation",
    "build_synthetic_panel",
    "compute_kish_deff",
    "raked_weights_and_validate",
    "step_panel_year",
]
