"""Write the base-year population as a file for policyengine-fr.

    python -m france_2040.population.export FILE.csv.gz

One line per simulated household, amounts in whole 2026 euros a year. policyengine-fr keeps a copy
with its origin (commit and checksum), applies the law to it and adjusts the weights to its own
targets. Every line is simulated from published tables: none describes a real household.
"""

from __future__ import annotations

import gzip
import io
import sys
from pathlib import Path

import numpy as np

from .households import MAX_CHILDREN, Population, build_population, pension_mean_eur

SEED = 20261226
# Adult children who live with very old parents have no pension in the simulation. Give those past
# this age and out of work half the average one (provisional: they are few, and often on small ones)
CHILD_PENSION_AGE = 64
CHILD_PENSION = 0.5


def columns(pop: Population, seed: int = SEED) -> dict[str, np.ndarray]:
    """The columns of the file. ``draw_*``: numbers in (0, 1) that decide who claims a benefit or
    receives child support, the same whatever the reform."""
    rng = np.random.default_rng([seed, 1])

    def whole(x: np.ndarray) -> np.ndarray:
        return np.rint(x).astype(np.int64)

    def flag(x: np.ndarray) -> np.ndarray:
        return np.asarray(x).astype(np.int64)

    out: dict[str, np.ndarray] = {"weight": np.round(pop.weight, 4)}
    for s in ("a", "b"):
        out[f"age_{s}"] = getattr(pop, f"age_{s}")
        out[f"woman_{s}"] = flag(getattr(pop, f"woman_{s}"))
        out[f"retired_{s}"] = flag(getattr(pop, f"retired_{s}"))
        for name in ("wage", "pension", "jobless", "months"):
            out[f"{name}_{s}"] = whole(getattr(pop, f"{name}_{s}"))
    for j in range(MAX_CHILDREN):
        out[f"child_age_{j + 1}"] = pop.children[:, j]
        out[f"child_wage_{j + 1}"] = whole(pop.wage_children[:, j])
        retired = (pop.children[:, j] >= CHILD_PENSION_AGE) & (pop.wage_children[:, j] <= 0.0)
        out[f"child_pension_{j + 1}"] = whole(retired * CHILD_PENSION * pension_mean_eur())
    for name in ("unmarried", "unrelated", "owner", "social_tenant", "zone"):
        out[name] = flag(getattr(pop, name))
    out["property"] = whole(pop.property_value)
    out["land"] = whole(pop.land)
    out["financial_wealth"] = whole(pop.wealth - pop.property_value)
    out["capital_income"] = whole(pop.capital_income)
    out["rents"] = whole(pop.rents)
    for name in ("rsa", "ppa", "aspa", "support"):
        out[f"draw_{name}"] = np.round(rng.random(pop.n), 4)
    return out


def write(path: Path, seed: int = SEED) -> int:
    cols = columns(build_population(seed), seed)
    text = io.StringIO()
    text.write(",".join(cols) + "\n")
    for row in zip(*(c.tolist() for c in cols.values())):
        text.write(",".join(map(repr, row)) + "\n")
    # No date or name inside, so that the same population always gives the same file
    path.write_bytes(gzip.compress(text.getvalue().encode("ascii"), compresslevel=9, mtime=0))
    return len(cols["weight"])


if __name__ == "__main__":
    target = Path(sys.argv[1])
    print(f"{target}: {write(target)} households, {target.stat().st_size // 1024} kB")
