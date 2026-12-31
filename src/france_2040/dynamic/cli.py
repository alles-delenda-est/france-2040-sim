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

from france_2040.config import BANDS, GDP_2026_MD, START_YEAR
from france_2040.macro.household_feedback import FEEDBACK_FILE, feedback_key
from france_2040.parameters import FLOOR_TIER3_HAIRCUT, SHARED_YIELD_TO_2026
from france_2040.population.retirement import legal_age_change
from france_2040.presets import PRESETS
from france_2040.simulator import SimulationRequest, SimulationResult

from .cases import CASES
from .law import LAW_YEAR, build_years
from .link import EVAL_YEARS, YEARS, Households, LinkResult, interpolate, pass_through, solve
from .parameters import HELD_BACK_CASE
from .results import case_incomes, income_table

LIMITS = (
    (
        "La loi appliquée est celle de 2025. Ensuite, chaque montant suit sa règle : les prix pour le barème de "
        "l'impôt sur le revenu et les aides, les prix et la moitié du gain de pouvoir d'achat des salaires pour "
        "le SMIC et les salaires qui en sont proches. Les aides prennent donc du retard sur les salaires. Un gouvernement peut en décider autrement : "
        "le résultat avec des montants qui suivent les salaires est donné à côté."
    ),
    (
        "La taille des effets sur la croissance ne vient pas de ce calcul. Elle vient d'études publiées "
        "pour les impôts, l'âge légal et l'assurance chômage. Pour le logement, l'énergie, l'immigration "
        "et les allègements près du SMIC, c'est surtout une hypothèse."
    ),
    (
        "La France sans réforme sert de comparaison, mais sa dette monte sans arrêt : elle ne peut pas "
        "durer. Une partie des pertes affichées ici serait donc à subir de toute façon, sous une autre "
        "forme."
    ),
    (
        "Une baisse des cotisations fait monter les salaires et les bénéfices, qui paient des impôts. Le "
        "calcul compte ce retour. Il explique, pour "
        "le paquet complet, environ 4 points de dette en moins en 2040 et 12 en 2056."
    ),
    (
        "Le vieillissement de la population suit des règles testées sur 2015-2023. Elles y font des erreurs : "
        "un peu trop peu d'emplois, et une part des plus hauts revenus qui reste stable alors "
        "qu'elle a monté."
    ),
    (
        "Les loyers sont calculés d'après les revenus des locataires, avec les parts publiées par l'Insee. Quand "
        "on construit plus, ceux du privé baissent, d'après des études qui donnent de 1 à 2 % de baisse pour 1 % de "
        "logements en plus. Le prix d'achat des logements et les remboursements ne sont pas suivis."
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
    (
        "La variante « bascule chilienne » donne ici les mêmes revenus que le paquet complet : l'épargne versée "
        "sur les comptes individuels n'est pas comptée comme un revenu."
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


def _jobs_and_pay(r: LinkResult, people) -> tuple[list[float], list[float]]:
    """Year by year: thousands of jobs, and mean gross pay (%), against no reform."""
    workers = interpolate({y: e.year.workers_m for y, e in r.effects.items()})
    rule = {"case": HELD_BACK_CASE, "index_share": r.request.age_index_share}
    full_rise = {
        y: e.mean_pay_rise_pct / _progress(y) for y, e in r.effects.items() if y > START_YEAR
    }
    rise = interpolate(full_rise)
    share = interpolate({y: m.p_later for y, m in r.mixed.items() if y > START_YEAR})
    jobs, pay = [], []
    for i, y in enumerate(YEARS):
        g = r.scenario.growth(r.accounts, y, workers[i])
        kept = 0.0
        # The new age applies once the accounts book its first savings (2028)
        started = r.accounts.pension_summary.rows[i].age_effect_md != 0.0
        if started and y in people:
            found = legal_age_change(people[y], r.request.legal_age, **rule).summary(people[y])
            kept = share[i] * found["work"] / 1e3
        jobs.append(1000.0 * (g.jobs_unemployed + g.jobs_inactive + g.jobs_young) + kept)
        pay.append(g.pay + rise[i] * _progress(y))
    return jobs, pay


def _progress(year: int) -> float:
    """How far a cut in employers' contributions has reached pay."""
    return min(1.0, (year - START_YEAR) / 4.0) * pass_through(year)


def _household_taxes_md(r: LinkResult, y: int) -> float:
    """Taxes, contributions and VAT paid by households against no reform, billions of 2026 euros."""
    e, m = r.effects[y], r.mixed[y]
    paid = e.reform.taxes + e.reform.vat - e.base.taxes - e.base.vat
    return e.year.euros * (e.year.total(paid) + m.growth_taxes)


_FOR_COMPANIES = ("cotis_patronales_delta", "smic_rgdu_slope", "is_impots_prod")


def _effort(r: LinkResult, y: int) -> dict[str, float]:
    """Who bears the measures, before growth and pay react; billions of euros at the GDP of 2026.
    ``companies_md``: the cuts they receive (negative). ``other_md``: VAT paid by public bodies and
    associations, land tax moved to companies, and differences between the yields of the accounts and
    what the law gives on these households."""
    e, m, row = r.effects[y], r.mixed[y], r.accounts.apu_rows[y - START_YEAR]
    scale = GDP_2026_MD / row.yb_md
    total = scale * (row.ex_ante_md + row.financement_md)
    services = sum(r.scenario.services.values()) * min(1.0, (y - START_YEAR) / 6.0)
    ramp = min(1.0, (y - START_YEAR) / 4.0)
    companies = ramp * sum(r.scenario.static[k] for k in _FOR_COMPANIES)
    households = (
        SHARED_YIELD_TO_2026
        / e.year.law.growth.wages
        * (e.year.total(e.base.income - e.before_pay.income) - e.year.total(m.d_age_pensions))
    )
    return {
        "total_md": round(total, 1),
        "households_md": round(households, 1),
        "services_md": round(services, 1),
        "companies_md": round(companies, 1),
        "other_md": round(total - households - services - companies, 1),
        "total_pct_gdp": round(100.0 * total / GDP_2026_MD, 2),
    }


def package_result(r: LinkResult, people) -> dict[str, object]:
    path = _accounts_path(r.accounts, r.reference)
    jobs, pay = _jobs_and_pay(r, people)
    taxes = interpolate({y: _household_taxes_md(r, y) for y in r.effects})
    for row, *values in zip(path, jobs, pay, taxes, strict=True):
        names = ("jobs_vs_ref_k", "real_wage_vs_ref_pct", "household_taxes_vs_ref_md")
        row |= {k: round(v, 2) for k, v in zip(names, values, strict=True)}
    stop = r.accounts.restructuring
    return {
        "path": path,
        "path_without_households": _accounts_path(r.without_households, r.reference),
        "restructuring_year": stop.year if stop else None,
        "households": {
            str(y): income_table(r.effects[y], r.mixed[y], r.loan_rates) | {"effort": _effort(r, y)}
            for y in r.effects
        },
        "receipts_from_households": {
            str(y): {
                k: round(v / r.effects[y].year.law.growth.wages, 2) for k, v in m.receipts.items()
            }
            | {"already_counted": round(r.already_counted[y], 2)}
            for y, m in r.mixed.items()
        },
    }


def feedback_of(r: LinkResult) -> dict[str, object]:
    """What this run sends back to the accounts, year by year."""
    return {
        "yield_ratio": {k: [round(float(x), 6) for x in v] for k, v in r.yield_ratios.items()},
        "growth_receipts_md": [round(float(x), 4) for x in interpolate(r.receipts_md)],
    }


def _other_cases(preset, households: Households) -> dict[str, dict]:
    """Feedback for the runs of the export that the household tables do not show: the very pessimistic
    case, and every case with a legal age that stops moving."""
    out = {}
    for indexed in (True, False):
        for band, floor in (*((b, False) for b in BANDS), ("prudent", True)):
            if indexed and not floor:
                continue  # already calculated
            request = SimulationRequest(
                levers=preset.levers,
                financement=preset.financement,
                band=band,
                ai_enabled=False,
                sigma_zero_floor=floor,
                tier3_haircut=FLOOR_TIER3_HAIRCUT if floor else 1.0,
                age_indexation=None if indexed else 0.0,
            )
            key = feedback_key(preset.id, band, floor=floor, indexed=indexed)
            out[key] = feedback_of(solve(request, households))
    return out


def build(seed: int, years: Sequence[int] = EVAL_YEARS, presets=PRESETS, bands=BANDS) -> dict:
    future = build_years(tuple(years), seed=seed)
    scenarios: dict[str, dict] = {}
    feedback: dict[str, dict] = {}
    cases = [
        {"id": c.id, "label": c.label, "description": c.description, "by_scenario": {}}
        for c in CASES
    ]
    households = Households(future)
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
            done[band] = package_result(r, households.people)
            if preset.levers:
                feedback[feedback_key(preset.id, band)] = feedback_of(r)
            if band == "central":
                by_case = [case_incomes(r.effects[y], r.mixed[y]) for y in years]
                for i, case in enumerate(cases):
                    case["by_scenario"][preset.id] = [rows[i] for rows in by_case]
        if preset.levers:
            feedback |= _other_cases(preset, households)
        households.forget()  # the next package shares nothing but the population
        scenarios[preset.id] = {"label": preset.label, "tagline": preset.tagline, "bands": done}
        print(f"seed {seed}: {preset.id}", flush=True)
    return {
        "meta": {
            "law_year": LAW_YEAR,
            "households": future.years[START_YEAR].n - len(CASES),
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
        "population": population_path(future.summary),
        "scenarios": scenarios,
        "cases": cases,
        "feedback": feedback,
    }


_WHOLE = ("n", "income", "income_ref", "median", "median_ref", "year")
_WHOLE += ("mean_change_household_eur", "median_tenants", "median_tenants_ref")
_WHOLE += ("median_buyers", "median_buyers_ref", "property_value_change_md")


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
    if name == "restructuring_year":  # the first draw to stop, as for ``valid``
        return min((p for p in parts if p is not None), default=None)
    if isinstance(first, (int, float)) and all(p is not None for p in parts):
        mean = float(np.mean(parts))
        return round(mean) if name in _WHOLE else round(mean, 4)
    return first


def merge(parts: list[dict]) -> dict:
    """Average of several draws of the same calculation. ``change_spread``: largest gap between
    them. A year is valid only if no draw had restructured its debt by then."""
    if len({json.dumps(p["meta"], sort_keys=True) for p in parts}) != 1:
        raise ValueError("The files do not come from the same calculation")
    out = _average(parts)
    out["meta"] = {"built": date.today().isoformat()} | parts[0]["meta"] | {"draws": len(parts)}
    out["meta"] |= {"limits": list(LIMITS), "note_students": NOTE_STUDENTS}
    for scenario in out["scenarios"].values():
        for run in scenario["bands"].values():
            for table in run["households"].values():
                for rows in (table["by_tenth"], table["by_age"], table["by_type"]):
                    for row in rows:  # the change of the mean, so that the figures shown agree
                        row["change_pct"] = round(
                            100.0 * (row["income"] / row["income_ref"] - 1.0), 2
                        )
    return out


def write_feedback(parts: list[dict], path: Path = FEEDBACK_FILE) -> None:
    """Mean of the draws, read by the accounts of the Atlas (``macro/household_feedback.py``)."""
    out = {
        "source": "python -m france_2040.dynamic.cli --merge",
        "draws": len(parts),
        "levers": {p.id: p.levers for p in PRESETS if p.levers},
        "packages": _average(parts),
    }
    path.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--merge", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.merge:
        parts = [json.loads(p.read_text("utf-8")) for p in args.merge]
        write_feedback([p.pop("feedback") for p in parts])
        data = merge(parts)
    else:
        data = build(args.seed)  # merge one file or more to obtain the published format
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
