"""France 2040 Simulator — unified micro-macro engine for France (2026–2056 + 2075 tail)."""

from .config import (
    BANDS,
    END_YEAR,
    HEADLINE_YEAR,
    N_HOUSEHOLDS,
    N_SAMPLE,
    START_YEAR,
    TAIL_END_YEAR,
)
from .levers import LEVER_BY_ID, LEVERS, LeverSpec, LeverTier
from .presets import PRESET_BY_ID, PRESETS
from .simulator import SimulationRequest, SimulationResult, run_simulation

__all__ = [
    "BANDS",
    "END_YEAR",
    "HEADLINE_YEAR",
    "LEVERS",
    "LEVER_BY_ID",
    "N_HOUSEHOLDS",
    "N_SAMPLE",
    "PRESETS",
    "PRESET_BY_ID",
    "START_YEAR",
    "TAIL_END_YEAR",
    "LeverSpec",
    "LeverTier",
    "SimulationRequest",
    "SimulationResult",
    "run_simulation",
]
