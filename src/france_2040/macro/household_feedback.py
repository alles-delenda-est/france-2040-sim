"""What the household simulation tells the public accounts, year by year (docs/DYNAMIC.md).

Without it (``None`` everywhere) the accounts keep fixed yields per unit, as published so far."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field


@dataclass(frozen=True)
class HouseholdFeedback:
    """One value per year, 2026 to 2056."""

    # Yield of each lever, as a share of GDP, relative to the first year: the population changes
    yield_ratio: Mapping[str, Sequence[float]] = field(default_factory=dict)
    # Taxes and benefits that the growth found here brings beyond (or short of) the same growth
    # shared evenly, which the accounts already count; billions of current euros
    growth_receipts_md: Sequence[float] | None = None
    # Demand effect of a euro of savings, relative to a euro taken evenly from households' income
    demand_weight: Sequence[float] | None = None

    def ratio(self, lever: str, idx: int) -> float:
        values = self.yield_ratio.get(lever)
        return 1.0 if values is None else values[idx]

    def receipts(self, idx: int) -> float:
        return 0.0 if self.growth_receipts_md is None else self.growth_receipts_md[idx]

    def weight(self, idx: int) -> float:
        return 1.0 if self.demand_weight is None else self.demand_weight[idx]


NO_FEEDBACK = HouseholdFeedback()
