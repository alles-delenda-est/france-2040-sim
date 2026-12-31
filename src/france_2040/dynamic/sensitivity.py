"""How much the results move when a value of ``parameters.py`` moves (table of docs/DYNAMIC.md).

``python -m france_2040.dynamic.sensitivity``: one package, one draw of the population."""

from __future__ import annotations

import argparse
import json
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from france_2040.presets import PRESET_BY_ID
from france_2040.simulator import SimulationRequest

from . import link, parameters
from .law import build_years
from .link import Households, solve
from .results import income_table

ROOT = Path(__file__).resolve().parents[3]
YEARS = (2026, 2040, 2056)
_PAY_FAST = ((0, 0.0), (5, 0.7), (10, 0.9), (20, 1.0))
_PAY_SLOW = ((0, 0.0), (5, 0.0), (10, 0.4), (20, 0.5))

# (label, values replaced, thresholds and benefits)
CASES = (
    ("Central", {}, "law"),
    ("Thresholds and benefits follow pay", {}, "pay"),
    ("All of them follow prices, the minimum wage and the ceiling too", {}, "prices"),
    ("Productivity reaches pay fast and in full", {"PAY_AFTER_PRODUCTIVITY": _PAY_FAST}, "law"),
    ("Productivity reaches pay slowly, half of it", {"PAY_AFTER_PRODUCTIVITY": _PAY_SLOW}, "law"),
    ("Employers' contributions never reach pay", {"pass_through": lambda _: 0.0}, "law"),
    (
        "No tax comes back from the cut in contributions",
        {"pass_through": lambda _: 0.0, "PROFIT_TAX_RATE": 0.0},
        "law",
    ),
    ("Employers' contributions reach pay in full", {"pass_through": lambda _: 1.0}, "law"),
    ("Fewer of those kept from retiring work", {"HELD_BACK_CASE": "low"}, "law"),
    ("More of those kept from retiring work", {"HELD_BACK_CASE": "high"}, "law"),
    ("No more capital income with growth", {"CAPITAL_PER_GDP": 0.0}, "law"),
)


def _replaced(values: dict[str, object]) -> ExitStack:
    stack = ExitStack()
    for name, value in values.items():
        for module in (link, parameters):
            if hasattr(module, name):
                stack.enter_context(patch.object(module, name, value))
    return stack


def table(preset: str = "paquet_complet_2040", seed: int = 1) -> list[dict[str, object]]:
    p = PRESET_BY_ID[preset]
    request = SimulationRequest(levers=p.levers, financement=p.financement)
    out, populations = [], {}
    for label, values, indexation in CASES:
        if indexation not in populations:
            populations.clear()  # one population in memory at a time
            populations[indexation] = Households(
                build_years(YEARS, seed=seed, indexation=indexation, with_cases=False)
            )
        with _replaced(values):
            r = solve(request, populations[indexation])
            t = income_table(r.effects[2040], r.mixed[2040])
        change = {row["id"]: row["change_pct"] for row in t["by_tenth"]}
        out.append(
            {
                "case": label,
                "debt_2040": r.accounts.apu_rows[14].debt_pct_gdp,
                "debt_2056": r.accounts.apu_rows[30].debt_pct_gdp,
                **{k: change[k] for k in ("D1", "D5", "D10")},
                "poverty": t["poverty_pct"] - t["poverty_ref_pct"],
            }
        )
        print(label, flush=True)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset", default="paquet_complet_2040")
    parser.add_argument("--out", type=Path, default=ROOT / "docs/dynamic-sensitivity.json")
    args = parser.parse_args()
    rows = [
        {k: v if isinstance(v, str) else round(float(v), 3) for k, v in row.items()}
        for row in table(args.preset)
    ]
    args.out.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
