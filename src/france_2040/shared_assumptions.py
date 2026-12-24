"""Economic assumptions shared with ``budget_fr_sim_test``, which is their source.

``data/economic-assumptions.json`` is an exact copy of the file that repository generates, taken at
the commit recorded in ``data/economic-assumptions.source.json``. Never edit it by hand: import a
newer version with ``python -m france_2040.sync_shared_assumptions <commit>``. Values used here:

- ``shared_value("rend.csg")``: central value of a parameter;
- ``shared_growth_effect("csg", digits=2)``: long-run effect on GDP, per unit of the lever;
- ``shared_reference(...)``: a yearly path of the scenario without reform, 2026-2056.
"""

from __future__ import annotations

import json
import re
from functools import cache
from math import isfinite
from pathlib import Path
from typing import Any, Literal

DATA_FILE = Path(__file__).parent / "data" / "economic-assumptions.json"
SOURCE_FILE = DATA_FILE.with_name("economic-assumptions.source.json")
SCHEMA_VERSION = 2
REFERENCE_YEARS = range(2026, 2057)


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


def _is_number(value: Any) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool) and isfinite(value)


def used_names() -> tuple[set[str], set[tuple[str, str]]]:
    """Parameters, and growth effects as (lever, part), that this package reads: found in its own
    source code."""
    code = "\n".join(p.read_text("utf-8") for p in Path(__file__).parent.rglob("*.py"))
    parameters = set(re.findall(r'\bshared_(?:value|range)\(\s*"([^"]+)"', code))
    effects = re.findall(r'\bshared_growth_effect\(\s*"([^"]+)"([^)]*)\)', code)
    return parameters, {(x, "emploi" if '"emploi"' in rest else "offre") for x, rest in effects}


def used_reference_fields() -> set[str]:
    """Yearly paths without reform that this package reads: found in its own source code."""
    code = "\n".join(p.read_text("utf-8") for p in Path(__file__).parent.rglob("*.py"))
    return set(re.findall(r'\bshared_reference\(\s*"(\w+)"', code))


def validate_used_values(data: Any) -> None:
    """Raise ``ValueError`` when a value this package reads is missing or is not a number.

    Run before an import is written: otherwise a renamed parameter would stop every command,
    the import tool included.
    """
    parameters, effects = used_names()

    def read(*path: str) -> Any:
        value = data
        for key in path:
            value = value.get(key) if isinstance(value, dict) else None
        return value

    bad = [n for n in parameters if not _is_number(read("parametres", n, "value"))]
    # The model divides by the yields
    bad += [n for n in parameters if n.startswith("rend.") and read("parametres", n, "value") == 0]
    rows = data.get("reference") if isinstance(data, dict) else None
    for field in used_reference_fields():
        path = {r.get("annee"): r.get(field) for r in rows or [] if isinstance(r, dict)}
        if not all(_is_number(path.get(year)) for year in REFERENCE_YEARS):
            bad.append(f"reference: {field}")
    for lever, part in effects:
        sizes = [read("effets_pib", lever, part, size) for size in ("low", "value", "high")]
        if not all(map(_is_number, sizes)):
            bad.append(f"{lever} ({part})")
    if bad:
        raise ValueError(f"economic-assumptions.json: missing, zero or not a number: {sorted(bad)}")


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


def shared_range(parameter: str) -> tuple[float, float]:
    """Low and high ends of a parameter's range."""
    entry = shared_assumptions()["parametres"][parameter]
    if not (_is_number(entry["low"]) and _is_number(entry["high"])):
        raise TypeError(f"economic-assumptions.json: {parameter} has no range")
    return float(entry["low"]), float(entry["high"])


@cache
def shared_reference(field: str) -> dict[int, float]:
    """Yearly path without any new measure: {year: value}, 2026-2056."""
    path = {r["annee"]: r[field] for r in shared_assumptions()["reference"]}
    if not all(_is_number(path.get(year)) for year in REFERENCE_YEARS):
        raise ValueError(f"economic-assumptions.json: reference path '{field}' has gaps")
    return path


def shared_growth_effect(
    lever: str, *, digits: int, part: Literal["offre", "emploi"] = "offre"
) -> tuple[float, float, float]:
    """Low, central and high size of the effect on GDP, in % per unit of the lever, without sign.

    ``part``: "offre" = through hours worked and investment (or jobs, for unemployment insurance and
    the legal age); "emploi" = through the jobs that depend on the cost of labour. They add up. Rounded, because the estimates are not known to more than
    one or two significant figures.
    """
    effect = shared_assumptions()["effets_pib"][lever][part]
    low, central, high = (round(abs(effect[k]), digits) for k in ("low", "value", "high"))
    return low, central, high
