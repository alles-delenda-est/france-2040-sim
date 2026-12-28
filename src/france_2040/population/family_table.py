"""Work, pay and housing by family, to compare with Insee and with Destinie 2.

python -m france_2040.population.family_table [FILE.json]

Averages of three random draws: a group of 60 records is worth 5 points of employment more or less.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from .households import Population, _family_cell, _home_type, _pay_group, build_population
from .tables import FAMILY_CELLS, HOME_TYPES

DRAWS = (20261226, 1, 2)  # the first is the population that policyengine-fr uses


def _mean(x: np.ndarray, w: np.ndarray) -> float:
    return float(np.average(x, weights=w)) if w.size else float("nan")


def adults(pop: Population) -> dict[str, np.ndarray]:
    """One line per reference person or partner."""
    n = pop.n
    couple = pop.has_partner & ~pop.unrelated.astype(bool)

    def both(name: str) -> np.ndarray:
        return np.concatenate([getattr(pop, f"{name}_a"), getattr(pop, f"{name}_b")])

    exists = np.concatenate([np.ones(n, dtype=bool), pop.has_partner])
    out = {k: both(k) for k in ("age", "woman", "wage", "months", "skill")}
    out["weight"] = np.tile(pop.weight, 2)
    out["couple"], out["cell"] = np.tile(couple, 2), np.tile(_family_cell(pop), 2)
    out["minors"] = np.tile(_pay_group(pop), 2)
    out["related"] = np.tile(~pop.unrelated.astype(bool), 2)
    out["woman"] = out["woman"].astype(bool)
    return {k: v[exists] for k, v in out.items()}


def employment_by_family(pop: Population) -> dict[str, dict[str, float]]:
    """Share at work on average over the year, at 25-49, by sex, couple or not, and children."""
    a = adults(pop)
    base = (a["age"] >= 25) & (a["age"] < 50) & a["related"]
    out: dict[str, dict[str, float]] = {}
    for sex, is_sex in (("woman", a["woman"]), ("man", ~a["woman"])):
        for where, who in (("couple", a["couple"]), ("alone", ~a["couple"])):
            row = {}
            for k, name in ((-1, "0"), *enumerate(FAMILY_CELLS)):
                m = base & is_sex & who & (a["cell"] == k)
                row[name] = _mean(a["months"][m] / 12.0, a["weight"][m])
                row[f"{name}_records"] = float(m.sum())
            out[f"{sex}_{where}"] = row
        m = base & is_sex
        out[f"{sex}_all"] = {"all": _mean(a["months"][m] / 12.0, a["weight"][m])}
    return out


def pay_gap_by_children(pop: Population) -> list[float]:
    """Yearly pay of women below that of men with as many children under 18, at 25-59."""
    a = adults(pop)
    paid = (a["age"] >= 25) & (a["age"] < 60) & (a["wage"] > 0.0)
    gaps = []
    for k in range(4):
        w, m = (
            _mean(a["wage"][q], a["weight"][q])
            for q in (paid & sex & (a["minors"] == k) for sex in (a["woman"], ~a["woman"]))
        )
        gaps.append(1.0 - w / m)
    return gaps


def sizes_with_minor(pop: Population) -> dict[str, list[float]]:
    """Families with a child under 18: number, then shares with 1, 2, 3, 4 or more at home."""
    kids = pop.children
    minor = np.any((kids >= 0) & (kids < 18), axis=1)
    n = np.minimum(pop.n_children, 4)
    couple = pop.has_partner & ~pop.unrelated.astype(bool)
    out = {}
    for name, who in (("couple", couple), ("single_parent", ~pop.has_partner)):
        w = pop.weight * (who & minor)
        out[name] = [float(w.sum())] + [float(w[n == k].sum() / w.sum()) for k in (1, 2, 3, 4)]
    return out


def homes_by_type(pop: Population) -> dict[str, tuple[float, float]]:
    """Shares of owners and social tenants by type of household."""
    home = _home_type(pop)
    return {
        name: (
            _mean(pop.owner[home == k].astype(float), pop.weight[home == k]),
            _mean(pop.social_tenant[home == k].astype(float), pop.weight[home == k]),
        )
        for k, name in enumerate(HOME_TYPES)
    }


def summary(pop: Population) -> dict[str, object]:
    return {
        "year": pop.year,
        "employment_25_49": employment_by_family(pop),
        "pay_gap_by_children_under_18": pay_gap_by_children(pop),
        "families_with_a_minor": sizes_with_minor(pop),
        "owners_and_social_tenants": homes_by_type(pop),
    }


def pooled(tables: list[dict]) -> dict:
    """Average of several draws; employment weighted by records, whose numbers are added up."""
    out: dict = {"year": tables[0]["year"], "draws": len(tables), "employment_25_49": {}}
    for group, row in tables[0]["employment_25_49"].items():
        lines = [t["employment_25_49"][group] for t in tables]
        cells = {}
        for name in (k for k in row if not k.endswith("_records")):
            n = np.array([x.get(f"{name}_records", 1.0) for x in lines])
            values = np.array([x[name] if k > 0 else 0.0 for x, k in zip(lines, n)])
            cells[name] = float(np.sum(n * values) / max(n.sum(), 1.0))
            if f"{name}_records" in row:
                cells[f"{name}_records"] = float(n.sum())
        out["employment_25_49"][group] = cells
    gaps = [t["pay_gap_by_children_under_18"] for t in tables]
    out["pay_gap_by_children_under_18"] = [float(x) for x in np.mean(gaps, axis=0)]
    for key in ("families_with_a_minor", "owners_and_social_tenants"):
        out[key] = {
            k: [float(x) for x in np.mean([t[key][k] for t in tables], axis=0)]
            for k in tables[0][key]
        }
    return out


if __name__ == "__main__":
    text = json.dumps(pooled([summary(build_population(s)) for s in DRAWS]), indent=1)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
