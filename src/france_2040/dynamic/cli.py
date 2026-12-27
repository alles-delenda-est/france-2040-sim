"""Writes web/public/data/dynamic.json: every package, band and evaluation year, with households.

One population takes minutes, so each draw of the yearly simulation is a separate run:
``python -m france_2040.dynamic.cli --seed 1 --out build/1.json`` (then 2, 3...), and
``python -m france_2040.dynamic.cli --merge build/*.json --out web/public/data/dynamic.json``
averages them and says how far apart they are."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from datetime import date
from pathlib import Path

import numpy as np

from france_2040.config import BANDS, START_YEAR
from france_2040.presets import PRESETS
from france_2040.simulator import SimulationRequest, SimulationResult

from .cases import CASES
from .law import LAW_YEAR, Year, build_years
from .loop import EVAL_YEARS, YEARS, Households, LoopResult, interpolate, solve
from .results import case_incomes, income_table

LIMITS = (
    (
        "La loi appliquée est celle de 2025. Les seuils des impôts et les aides suivent ensuite les "
        "salaires, comme dans la trajectoire sans réforme. S'ils suivaient seulement les prix, les "
        "aides décrocheraient peu à peu des salaires."
    ),
    (
        "La taille des effets sur la croissance vient d'études publiées, pas de ce calcul. Les ménages "
        "décident seulement de qui gagne, de qui perd et de ce que cela change pour les comptes."
    ),
    (
        "La France sans réforme sert de comparaison, mais sa dette monte sans arrêt : elle ne peut pas "
        "durer. Une partie des pertes affichées ici serait donc à subir de toute façon, sous une autre "
        "forme."
    ),
    "Les naissances, les couples et les départs de France ne changent pas avec les réformes.",
    (
        "Les économies sur les services publics (santé, écoles, administration) ne sont pas comptées "
        "dans le revenu des ménages, même quand elles réduisent un service."
    ),
    (
        "Les 0,1 % du haut sont mal connus : leurs revenus et leur patrimoine sont reconstitués à partir "
        "de totaux publiés."
    ),
)
NOTE_STUDENTS = (
    "Une partie des étudiants qui vivent seuls figurent parmi les plus modestes. Leur revenu déclaré "
    "est faible, mais beaucoup sont aidés par leurs parents, et cette aide est mal mesurée. Le "
    "premier dixième est donc à lire avec prudence. Comme l'Insee, le taux de pauvreté laisse ces "
    "étudiants de côté."
)


def population_path(summary: Sequence[dict[str, float]]) -> list[dict[str, float]]:
    return [
        {
            "year": int(s["annee"]),
            "persons_m": round(s["personnes"] / 1e6, 2),
            "households_m": round(s["menages"] / 1e6, 2),
            "over_65_pct": round(100.0 * s["plus_65"], 1),
            "alone_pct": round(100.0 * s["seuls"], 1),
            "working_m": round(s["en_emploi_dans_l_annee"] / 1e6, 2),
            "retired_m": round(s["retraites"] / 1e6, 2),
        }
        for s in summary
    ]


def _accounts_path(run: SimulationResult, ref: SimulationResult) -> list[dict[str, object]]:
    stop = run.restructuring.year if run.restructuring else None
    return [
        {
            "year": a.year,
            "gdp_vs_ref_pct": round(100.0 * (a.gdp_md / b.gdp_md - 1.0), 3),
            "balance_pct_gdp": round(a.maastricht_balance_pct_gdp, 2),
            "debt_pct_gdp": round(a.debt_pct_gdp, 1),
            "valid": stop is None or a.year < stop,
        }
        for a, b in zip(run.apu_rows, ref.apu_rows, strict=True)
    ]


def _pay_change_pct(r: LoopResult, y: int) -> float:
    """Mean gross pay of people in work against no reform."""
    return r.growth[y].pay + r.effects[y].mean_pay_rise_pct


def _jobs_k(r: LoopResult, y: int) -> float:
    g, m = r.growth[y], r.mixed[y]
    return 1000.0 * (g.jobs_unemployed + g.jobs_inactive) + m.kept_at_work_k


def _household_taxes_md(r: LoopResult, y: int) -> float:
    """Taxes, contributions and VAT paid by households against no reform, billions of 2026 euros."""
    e, m = r.effects[y], r.mixed[y]
    paid = e.reform.taxes + e.reform.vat - e.base.taxes - e.base.vat
    return e.year.euros * (e.year.total(paid) + m.growth_taxes)


def package_result(r: LoopResult) -> dict[str, object]:
    path = _accounts_path(r.accounts, r.reference)
    for name, value in (
        ("jobs_vs_ref_k", _jobs_k),
        ("real_wage_vs_ref_pct", _pay_change_pct),
        ("household_taxes_vs_ref_md", _household_taxes_md),
    ):
        by_year = interpolate({y: value(r, y) for y in r.effects})
        for row, v in zip(path, by_year, strict=True):
            row[name] = round(v, 2)
    stop = r.accounts.restructuring
    return {
        "loop": {
            "rounds": r.rounds,
            "converged": r.converged,
            "largest_change_pct": round(r.largest_change_pct, 4),
        },
        "path": path,
        "path_without_households": _accounts_path(r.without_households, r.reference),
        "restructuring_year": stop.year if stop else None,
        "households": {str(y): income_table(r.effects[y], r.mixed[y]) for y in r.effects},
    }


def build(seed: int, years: Sequence[int] = EVAL_YEARS, presets=PRESETS, bands=BANDS) -> dict:
    by_year: dict[int, Year]
    by_year, summary = build_years(tuple(years), seed=seed)
    scenarios: dict[str, dict] = {}
    cases = [
        {"id": c.id, "label": c.label, "description": c.description, "by_scenario": {}}
        for c in CASES
    ]
    households = Households(by_year)
    for preset in presets:
        done = {}
        for band in bands:
            r = solve(
                SimulationRequest(
                    levers=preset.levers,
                    financement=preset.financement,
                    band=band,
                    ai_enabled=False,
                ),
                households,
            )
            done[band] = package_result(r)
            if band == "central":
                by_case = [case_incomes(r.effects[y], r.mixed[y]) for y in years]
                for i, case in enumerate(cases):
                    case["by_scenario"][preset.id] = [rows[i] for rows in by_case]
        households.forget()  # the next package shares nothing but the population
        scenarios[preset.id] = {"label": preset.label, "tagline": preset.tagline, "bands": done}
        print(f"seed {seed}: {preset.id}", flush=True)
    return {
        "meta": {
            "built": date.today().isoformat(),
            "law_year": LAW_YEAR,
            "households": by_year[START_YEAR].n - len(CASES),
            "years": list(YEARS),
            "eval_years": list(years),
            "bands": list(bands),
            "draws": 1,
            "income_unit": "niveau_de_vie",
            "cases_band": "central",
            "poverty_line": "relative",
            "note_students": NOTE_STUDENTS,
            "limits": list(LIMITS),
        },
        "population": population_path(summary),
        "scenarios": scenarios,
        "cases": cases,
    }


_WHOLE = ("n", "income", "income_ref", "median", "median_ref", "year", "rounds")


def _average(parts: list, name: str = ""):
    first = parts[0]
    if isinstance(first, dict):
        out = {k: _average([p[k] for p in parts], k) for k in first}
        if "change_pct" in out:
            values = [p["change_pct"] for p in parts]
            out["change_spread"] = round(max(values) - min(values), 2)
        return out
    if isinstance(first, list):
        return [_average(list(rows), name) for rows in zip(*parts, strict=True)]
    if isinstance(first, bool):
        return all(parts)
    if isinstance(first, (int, float)) and all(p is not None for p in parts):
        mean = float(np.mean(parts))
        return round(mean) if name in _WHOLE else round(mean, 4)
    if name == "restructuring_year":
        known = [p for p in parts if p is not None]
        return min(known) if known else None
    return first


def merge(parts: list[dict]) -> dict:
    """Average of several draws of the same calculation. ``change_spread``: largest gap between
    them. A year is valid only if no draw had restructured its debt by then."""
    if len({json.dumps(p["meta"], sort_keys=True) for p in parts}) != 1:
        raise ValueError("The files do not come from the same calculation")
    out = _average(parts)
    out["meta"] = parts[0]["meta"] | {"draws": len(parts)}
    for scenario in out["scenarios"].values():
        for run in scenario["bands"].values():
            stop = run["restructuring_year"]
            run["restructuring_year"] = None if stop is None else int(stop)
            for table in run["households"].values():
                for rows in (table["by_tenth"], table["by_age"], table["by_type"]):
                    for row in rows:  # the change of the mean, so that the figures shown agree
                        row["change_pct"] = round(
                            100.0 * (row["income"] / row["income_ref"] - 1.0), 2
                        )
    return out


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--merge", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.merge:
        data = merge([json.loads(p.read_text("utf-8")) for p in args.merge])
    else:
        data = build(args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
