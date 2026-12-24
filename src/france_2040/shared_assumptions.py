"""Economic assumptions shared with ``budget_fr_sim_test``, which is their source.

``data/economic-assumptions.json`` is an exact copy of the file that repository generates, taken at
the commit recorded in ``data/economic-assumptions.source.json``. Never edit it by hand: import a
newer version with ``python -m france_2040.sync_shared_assumptions <commit>``. Values used here:

- ``shared_value("rend.csg")``: central value of a parameter;
- ``shared_growth_effect("csg", digits=2)``: long-run effect on GDP, per unit of the lever.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any, Literal

DATA_FILE = Path(__file__).parent / "data" / "economic-assumptions.json"
SOURCE_FILE = DATA_FILE.with_name("economic-assumptions.source.json")
SCHEMA_VERSION = 1


def validate(data: Any) -> None:
    """Raise ``ValueError`` when the file does not have the structure this repository reads."""
    if not isinstance(data, dict) or data.get("schemaVersion") != SCHEMA_VERSION:
        raise ValueError(f"economic-assumptions.json: schemaVersion {SCHEMA_VERSION} expected")
    for key, kind in {
        "parametres": dict,
        "effets_pib": dict,
        "reference": list,
        "reformes_types": list,
    }.items():
        if not isinstance(data.get(key), kind) or not data[key]:
            raise ValueError(f"economic-assumptions.json: '{key}' is missing or empty")


@cache
def shared_assumptions() -> dict[str, Any]:
    data = json.loads(DATA_FILE.read_text("utf-8"))
    validate(data)
    return data


def shared_value(parameter: str) -> float:
    value = shared_assumptions()["parametres"][parameter]["value"]
    if not isinstance(value, int | float):  # a few entries are yearly paths
        raise TypeError(f"economic-assumptions.json: {parameter} is not a single number")
    return float(value)


def shared_growth_effect(
    lever: str, *, digits: int, part: Literal["offre", "emploi"] = "offre"
) -> tuple[float, float, float]:
    """Low, central and high size of the effect on GDP, in % per unit of the lever, without sign.

    ``part``: "offre" = through hours worked and investment; "emploi" = through the jobs that depend
    on the cost of labour. The two add up. Rounded, because the estimates are not known to more than
    one or two significant figures.
    """
    effect = shared_assumptions()["effets_pib"][lever][part]
    low, central, high = (round(abs(effect[k]), digits) for k in ("low", "value", "high"))
    return low, central, high
