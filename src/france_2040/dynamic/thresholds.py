"""France without reform under three rules for tax thresholds and benefits (docs/DYNAMIC.md).

``python -m france_2040.dynamic.thresholds``: writes web/public/data/thresholds.json (four draws of the
population, about ten minutes). The accounts of each rule move with the receipts that go with it: the low,
central and high values of ``ref.derive.recettes`` in the shared file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import get_args
from unittest.mock import patch

import numpy as np

from france_2040.config import START_YEAR
from france_2040.macro import reference_path
from france_2040.shared_assumptions import shared_range, shared_reference, shared_value
from france_2040.simulator import SimulationRequest, run_simulation

from .law import Indexation, Year, build_years
from .results import _quantile

ROOT = Path(__file__).resolve().parents[3]
YEARS = (START_YEAR, 2030, 2040, 2056)
LAST_FORECAST_YEAR = 2028  # deficits of the European Commission until then


def drift(rule: Indexation) -> float:
    """Points of GDP a year added to receipts without reform."""
    low, high = shared_range("ref.derive.recettes")
    return {"pay": low, "law": shared_value("ref.derive.recettes"), "prices": high}[rule]


def debts(rule: Indexation) -> tuple[dict[str, float | None], int | None]:
    """Debt without reform, % of GDP, and year of the forced restructuring."""
    more = drift(rule) - shared_value("ref.derive.recettes")
    balance = {
        y: b + more * max(0, y - LAST_FORECAST_YEAR)
        for y, b in shared_reference("solde_primaire_pct").items()
    }
    paths = {"pib_md": shared_reference("pib_md"), "solde_primaire_pct": balance}
    with patch.object(reference_path, "shared_reference", paths.__getitem__):
        run = run_simulation(SimulationRequest(levers={}, financement={}, ai_enabled=False))
    stop = run.restructuring.year if run.restructuring else None
    rows = {
        str(r.year): None if stop and r.year >= stop else round(r.debt_pct_gdp, 1)
        for r in run.apu_rows
        if r.year in YEARS
    }
    return rows, stop


def living_standards(year: Year) -> tuple[np.ndarray, np.ndarray]:
    """After all taxes, in 2026 euros, students living alone left out; and people in each household."""
    kept = ~year.student
    standard = year.base.income / year.uc * year.euros
    return standard[kept], (year.weights * year.persons)[kept]


def one_draw(rule: Indexation, seed: int) -> dict[int, dict[str, float]]:
    future = build_years(YEARS, seed=seed, with_cases=False, indexation=rule)
    first = _quantile(*living_standards(future.years[START_YEAR]), 0.5)
    out = {}
    for y, year in future.years.items():
        standard, people = living_standards(year)
        middle = _quantile(standard, people, 0.5)
        out[y] = {
            "median_vs_2026_pct": 100.0 * (middle / first - 1.0),
            "poverty_line_2026_pct": 100.0
            * float(np.sum(people * (standard < 0.6 * first)) / np.sum(people)),
        }
    return out


def table(seeds: int) -> dict[str, object]:
    rules = {}
    for rule in get_args(Indexation):
        draws = [one_draw(rule, s) for s in range(1, seeds + 1)]
        debt, stop = debts(rule)
        rules[rule] = {
            "receipts_pts_of_gdp_a_year": drift(rule),
            "debt_pct_gdp": debt,
            "restructuring_year": stop,
            "years": {
                str(y): {k: round(float(np.mean([d[y][k] for d in draws])), 1) for k in draws[0][y]}
                for y in YEARS
            },
        }
        print(rule, flush=True)
    return {"draws": seeds, "rules": rules}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, default=4)
    parser.add_argument("--out", type=Path, default=ROOT / "web/public/data/thresholds.json")
    args = parser.parse_args()
    args.out.write_text(json.dumps(table(args.seeds), indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
