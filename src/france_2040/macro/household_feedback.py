"""What the household simulation tells the public accounts, year by year (docs/DYNAMIC.md).

Without it (``None`` everywhere) the accounts keep fixed yields per unit. The published figures use the
feedback measured on the simulated households (``published``), the same for every setting of a band:
AI gains, interest rates and the way a pension transition is paid do not change it."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class HouseholdFeedback:
    """One value per year, 2026 to 2056."""

    # Yield of each lever, as a share of GDP, relative to the first year: the population changes
    yield_ratio: Mapping[str, Sequence[float]] = field(default_factory=dict)
    # Taxes and benefits that the growth found here brings beyond (or short of) the same growth
    # shared evenly, which the accounts already count; billions of current euros
    growth_receipts_md: Sequence[float] | None = None

    def ratio(self, lever: str, idx: int) -> float:
        values = self.yield_ratio.get(lever)
        return 1.0 if values is None else values[idx]

    def receipts(self, idx: int) -> float:
        return 0.0 if self.growth_receipts_md is None else self.growth_receipts_md[idx]


NO_FEEDBACK = HouseholdFeedback()

FEEDBACK_FILE = Path(__file__).resolve().parents[1] / "data" / "household-feedback.json"
VERY_PESSIMISTIC = "very_pessimistic"  # beside the three bands


def feedback_key(preset_id: str, band: str, *, floor: bool = False, indexed: bool = True) -> str:
    """``floor``: very pessimistic case. ``indexed``: the legal age follows life expectancy."""
    return "/".join(
        (preset_id, VERY_PESSIMISTIC if floor else band, "indexed" if indexed else "fixed_age")
    )


@cache
def _file() -> dict[str, Any]:
    from france_2040.presets import PRESETS

    saved = json.loads(FEEDBACK_FILE.read_text("utf-8"))
    if saved["levers"] != {p.id: p.levers for p in PRESETS if p.levers}:
        raise ValueError(
            "The packages changed since household-feedback.json was written: run "
            "python -m france_2040.dynamic.cli again (four draws, then --merge)"
        )
    return saved


def published(
    preset_id: str, band: str = "central", *, floor: bool = False, indexed: bool = True
) -> HouseholdFeedback:
    """Mean of the draws of the population, written by ``python -m france_2040.dynamic.cli --merge``."""
    if preset_id == "statu_quo":
        return NO_FEEDBACK
    found = _file()["packages"][feedback_key(preset_id, band, floor=floor, indexed=indexed)]
    return HouseholdFeedback(found["yield_ratio"], found["growth_receipts_md"])
