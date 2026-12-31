"""Tables in the documentation that are generated, so that they cannot go out of date.

Results come from the published export (``web/public/data/atlas-export.json``) and decisions from
``web/src/decisions.json``, which the Atlas also displays; the comparison with
``budget_fr_sim_test`` is computed here. In a document, a generated table sits
between ``<!-- table:NAME -->`` and ``<!-- /table:NAME -->``. After changing the model:

    python -m france_2040.cli --out web/public/data/atlas-export.json
    python -m france_2040.doc_tables

The tables of docs/DYNAMIC.md come from ``web/public/data/dynamic.json`` and
``docs/dynamic-sensitivity.json`` (``france_2040.dynamic``).

``tests/test_docs_current.py`` fails when a document no longer matches.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from france_2040.engine_comparison import (
    KNOWN_GAPS,
    REFORMS,
    Comparison,
    compare_engines,
    compare_reference_paths,
)
from france_2040.macro.growth_effects import CHANNELS, JOBS_CHANNEL

ROOT = Path(__file__).resolve().parents[2]
DOCS: dict[str, tuple[str, ...]] = {
    "METHODOLOGIE.md": (
        "resultats",
        "restructuration",
        "menages",
        "croissance",
        "effets-croissance",
        "comparaison-moteurs",
        "comparaison-trajectoires",
        "decisions",
        "hypotheses",
    ),
    "RISK_PREMIUM.md": ("risk-premium",),
    "TRANSITION_TAX_FINANCING.md": ("transition",),
    "PENSION_TRANSITION_CALIBRATION.md": ("pension-headline",),
    "AGE_INDEXATION.md": ("indexation",),
    "DYNAMIC.md": (
        "dynamic-results",
        "dynamic-effort",
        "dynamic-receipts",
        "thresholds",
        "dynamic-sensitivity",
    ),
}
_BLOCK = re.compile(r"(<!-- table:([\w-]+) -->\n)(.*?)(<!-- /table:\2 -->)", re.DOTALL)

FLAGSHIP, CHILE = "paquet_complet_2040", "paquet_complet_variante_chili"


def _num(v: float, digits: int = 1, *, sign: bool = False, fr: bool = False) -> str:
    v = round(float(v), digits)
    text = f"{abs(v):,.{digits}f}"
    if fr:
        text = text.replace(",", "\u202f").replace(".", ",")
    return ("−" if v < 0 else "+" if sign and v > 0 else "") + text


def _row(cells: list[str]) -> str:
    return "| " + " | ".join(c.replace("|", "/") for c in cells) + " |"


def _table(header: list[str], rows: list[list[str]]) -> str:
    return "\n".join([_row(header), "|" + "---|" * len(header), *map(_row, rows)]) + "\n"


def _at(rows: list[dict[str, Any]], year: int) -> dict[str, Any]:
    return next(r for r in rows if r["year"] == year)


def _pair(run: dict[str, Any], year: int, *, fr: bool = False) -> str:
    """Balance and debt of one run, or the year its debt was restructured, if that came before."""
    r = _at(run["apu_rows"] if "apu_rows" in run else run["years"], year)
    if r["debt_pct_gdp"] is None:
        return ("restructurée en " if fr else "restructured in ") + str(run["restructuring_year"])
    balance = r.get("maastricht_balance_pct_gdp", r.get("balance_pct_gdp"))
    return f"{_num(balance, sign=True, fr=fr)} % / {_num(r['debt_pct_gdp'], fr=fr)} %"


def _crisis(run: dict[str, Any], *, never: str) -> str:
    """Restructuring year, then the year if markets panic: "2049 / 2044"."""
    years = (run["restructuring_year"], run["restructuring_year_if_panic"])
    return never if not any(years) else " / ".join(str(y or never) for y in years)


def _resultats(export: dict[str, Any]) -> str:
    rows = []
    for s in export["scenarios"].values():
        central, floor = s["bands"]["central"], s["prudent_ai_zero_floor"]
        shown = (central, s["bands_with_ai"]["central"], floor)
        rows.append(
            [s["label"], _pair(central, 2040, fr=True)]
            + [_pair(v, 2056, fr=True) for v in shown]
            + [" / ".join("oui" if v["is_solvent_2056"] else "non" for v in (central, floor))]
        )
    return _table(
        ["Paquet", "Central, 2040", "Central, 2056", "Central avec gains de l'IA, 2056"]
        + ["Très pessimiste, 2056", "Dette stabilisée (central / très pessimiste)"],
        rows,
    )


def _restructuration(export: dict[str, Any]) -> str:
    rows = []
    for s in export["scenarios"].values():
        runs = [s["bands"][b] for b in ("prudent", "central", "ambitieux")]
        runs += [s["prudent_ai_zero_floor"], s["prudent_ai_zero_tier3_zero_stress"]]
        rows.append([s["label"], *(_crisis(r, never="non") for r in runs)])
    return _table(
        ["Paquet", "Prudent", "Central", "Ambitieux", "Très pessimiste"]
        + ["Très pessimiste sans économies"],
        rows,
    )


def _croissance(export: dict[str, Any]) -> str:
    rows = []
    for s in export["scenarios"].values():
        ch = s["bands"]["central"]["gdp_channels_2040_pct"]
        ai = s["bands_with_ai"]["central"]["gdp_channels_2040_pct"]["ai_tfp_level"]
        reforms = sum(ch[k] for k in CHANNELS if k != "household_taxes")
        taxes, jobs = ch["household_taxes"], ch[JOBS_CHANNEL]
        cells = [_num(v, 2, sign=True, fr=True) for v in (reforms, taxes, jobs, ai)]
        rows.append([s["label"], *cells])
    return _table(
        ["Paquet", "Réformes", "TVA, CSG et impôt sur le revenu"]
        + ["Emplois liés aux impôts sur le travail", "En option : gains de l'IA"],
        rows,
    )


def _effets_croissance(export: dict[str, Any]) -> str:
    rows = []
    for p in export["parameters"]:
        if p["category"] not in ("growth", "jobs"):
            continue
        values = (p["bounds"][0], p["value"], p["bounds"][1])
        cells = [_num(v, 3, fr=True).rstrip("0").rstrip(",") for v in values]
        label = p["label"].removeprefix("Effet sur le PIB : ")
        if p["category"] == "jobs":
            label = p["label"].removeprefix("Effet sur le PIB par l'emploi : ") + " (emplois)"
        label = label[0].upper() + label[1:]
        status = "hypothèse" if p["epistemic_status"] == "assumption" else "sourcé"
        rows.append([label, p["unit"], *cells, status])
    return _table(["Réforme", "Unité", "Bas", "Central", "Haut", "Statut"], rows)


def _menages(data: dict[str, Any]) -> str:
    groups = data["scenarios"][FLAGSHIP]["bands"]["central"]["households"]["2040"]["by_tenth"]
    names = {"D1": "1er dixième (le plus modeste)", "D10": "10e dixième (le plus aisé)"}
    names |= {"top_1": "1 % les plus aisés", "top_0_1": "0,1 % les plus aisés"}
    shown = (
        ("impots_directs", "tva"),
        ("pensions", "age_legal"),
        ("prestations",),
        ("salaires_emplois", "loyers_recus"),
    )

    def pct(v: float) -> str:
        return _num(v, sign=True, fr=True) + " %"

    rows = [
        [names.get(g["id"], g["id"].removeprefix("D") + "e dixième"), pct(g["change_pct"])]
        + [pct(sum(g["parts_pct"][k] for k in ks)) for ks in shown]
        for g in groups
    ]
    head = ["Groupe", "Niveau de vie", "Impôts et TVA", "Pensions et âge légal"]
    return _table([*head, "Autres prestations", "Salaires, emplois, revenus du patrimoine"], rows)


def _hypotheses(export: dict[str, Any]) -> str:
    rows = []
    for p in export["parameters"]:
        if p["epistemic_status"] != "assumption":
            continue
        lo_hi = [_num(b, 3, fr=True).rstrip("0").rstrip(",") for b in p["bounds"] or ()]
        value = _num(p["value"], 3, fr=True).rstrip("0").rstrip(",")
        rows.append([p["label"], f"{value} {p['unit']}", " à ".join(lo_hi) or "—"])
    return _table(["Hypothèse", "Valeur", "Bornes plausibles"], rows)


def _decisions(decisions: list[dict[str, Any]]) -> str:
    rows = [
        [d["date"], f"**{d['sujet']}**", d["choix"], d["raison"]]
        + ["ce document" if d["doc"] == "METHODOLOGIE.md" else f"[{d['doc'][:-3]}]({d['doc']})"]
        for d in decisions
    ]
    return _table(["Date", "Sujet", "Choix", "Pourquoi", "Détail"], rows)


def _risk_premium(export: dict[str, Any]) -> str:
    """Central band, no AI gains, borrowing: rates before the premium, then premiums."""

    def cells(group: str, key: str) -> list[str]:
        runs = [
            export["scenarios"][sid][group]["central"][key]
            for sid in ("statu_quo", FLAGSHIP, CHILE)
        ]
        no_reform, *packages = (
            [f"{_num(_at(r['years'], 2040)['debt_pct_gdp'], 0)} %", _crisis(r, never="none")]
            for r in runs
        )
        for r, cell in zip(runs[1:], packages, strict=True):
            cell.insert(1, f"{_num(_at(r['years'], 2056)['debt_pct_gdp'], 0)} %")
        return [" · ".join(c) for c in (no_reform, *packages)]

    default = export["risk_premium_default"]
    usual = f"{export['base_rate_pct']:g}"
    lines = {f"{usual} % and `{default}` (default)": ("risk_premium_sensitivity", default)}
    for rate in export["scenarios"]["statu_quo"]["base_rate_sensitivity"]["central"]:
        lines[f"{rate} % and `{default}`"] = ("base_rate_sensitivity", rate)
    for preset in export["risk_premium_presets"]:
        if preset != default:
            lines[f"{usual} % and `{preset}`"] = ("risk_premium_sensitivity", preset)
    return _table(
        ["Rate before the premium, and premium", "No reform: debt 2040 · crisis"]
        + ["Flagship (Équinoxe 2025): debt 2040 · 2056 · crisis"]
        + ["Chile variant: debt 2040 · 2056 · crisis"],
        [[name, *cells(*where)] for name, where in lines.items()],
    )


def _transition(export: dict[str, Any]) -> str:
    sc = export["scenarios"][CHILE]
    names = {
        "tva": "Standard VAT rate rise",
        "tva_assiette": "Removing reduced VAT rates",
        "csg": "CSG rise",
    }
    base = sc["prudent_ai_zero_floor"]
    rows = [["Borrowing", _pair(base, 2040), _pair(base, 2056), "—"]]
    for kind, name in names.items():
        v = sc["transition_financing"]["options"][kind]["prudent_ai_zero_floor"]
        tax = v["transition_tax"]
        pts = [_num(tax["points_by_year"][tax["years"].index(y)]) for y in (2027, 2030, 2040, 2056)]
        unit = "% aligned" if kind == "tva_assiette" else "points"
        rows.append([name, _pair(v, 2040), _pair(v, 2056), " / ".join(pts) + f" {unit}"])
    return _table(["Financing", "2040", "2056", "Tax in 2027 / 2030 / 2040 / 2056"], rows)


def _pension_headline(export: dict[str, Any]) -> str:
    rows = []
    for ref in ("commission", "officiel"):
        for sid, name in (
            (FLAGSHIP, "Équinoxe 2025 (flagship)"),
            (CHILE, "Chile switch (variant)"),
        ):
            y = export["scenarios"][sid]["prudent_floor_by_reference"][ref]
            rows.append([ref, name, _pair(y, 2040), _pair(y, 2056)])
    return _table(["Reference", "Pension reform", "2040", "2056"], rows)


def _indexation(export: dict[str, Any]) -> str:
    """Debt of each package with and without the link between legal age and life expectancy."""
    rows = []
    for s in export["scenarios"].values():
        if "without_age_indexation" not in s:
            continue
        for band, label in (("prudent", "prudent"), ("central", "central"), ("ambitieux", "high")):
            fixed, linked = s["without_age_indexation"]["bands"][band], s["bands"][band]
            rows.append(
                [s["label"], label]
                + [_pair(run, y) for y in (2040, 2056) for run in (fixed, linked)]
            )
    return _table(
        ["Package", "Band", "2040, fixed age", "2040, linked", "2056, fixed age", "2056, linked"],
        rows,
    )


def _comparaison_moteurs() -> str:
    def pair(there: float, here: float) -> str:
        return f"{_num(there, 2, sign=True, fr=True)} / {_num(here, 2, sign=True, fr=True)}"

    def cause(c: Comparison) -> str:
        if c.agrees and c.reform not in KNOWN_GAPS:
            return "non"
        return f"oui : {KNOWN_GAPS[c.reform][2] if c.reform in KNOWN_GAPS else 'inexpliqué'}"

    return _table(
        ["Réforme", "PIB (%)", "Solde primaire (points de PIB)", "Écart"],
        [
            [
                REFORMS[c.reform][0],
                pair(c.gdp_there, c.gdp_here),
                pair(c.primary_there, c.primary_here),
                cause(c),
            ]
            for c in compare_engines()
        ],
    )


def _comparaison_trajectoires() -> str:
    def cells(there: float, here: float) -> list[str]:
        return [_num(there, fr=True), _num(here, fr=True)]

    return _table(
        [
            "Sans réforme",
            "Dette, budget_fr_sim_test",
            "Dette, France 2040",
            "Solde, budget_fr_sim_test",
            "Solde, France 2040",
        ],
        [
            [
                str(r.year),
                *cells(r.debt_there, r.debt_here),
                *cells(r.balance_there, r.balance_here),
            ]
            for r in compare_reference_paths()
        ],
    )


def _dynamic(data: dict[str, Any]) -> dict[str, str]:
    """Households linked with the accounts: central band."""
    runs = {k: s for k, s in data["scenarios"].items() if k != "statu_quo"}
    results, receipts, effort = [], [], []
    for scenario in runs.values():
        run, label = scenario["bands"]["central"], scenario["label"]
        path, before = run["path"], run["path_without_households"]
        t = run["households"]["2040"]
        change = {r["id"]: r["change_pct"] for r in (*t["by_tenth"], *t["by_age"])}

        def debt(year: int, linked=path, alone=before) -> str:
            a, b = _at(linked, year), _at(alone, year)
            if not (a["valid"] and b["valid"]):
                return "restructured"
            return f"{a['debt_pct_gdp']:.1f} ({b['debt_pct_gdp']:.1f})"

        results.append(
            [
                label,
                debt(2040),
                debt(2056),
                *(
                    _num(change[k], sign=True)
                    for k in ("D1", "D5", "D10", "top_0_1", "65_plus", "30_49")
                ),
                _num(100.0 * (t["median"] / t["median_ref"] - 1.0), sign=True),
                f"{t['poverty_fixed_ref_pct']:.1f} → {t['poverty_fixed_pct']:.1f}",
                f"{t['lose_pct']:.0f} / {t['gain_pct']:.0f}",
            ]
        )
        r = run["receipts_from_households"]["2040"]
        names = ("growth", "later_retirement", "contributions_cut", "unemployment_benefit")
        net = sum(r[k] for k in names) - r["already_counted"]
        receipts.append(
            [
                label,
                *(_num(r[k], sign=True) for k in names),
                _num(-r["already_counted"], sign=True),
                _num(net, sign=True),
            ]
        )
        e = t["effort"]
        keys = ("total_md", "households_md", "services_md", "companies_md", "other_md")
        effort.append([label, *(_num(e[k]) for k in keys), _num(t["mean_change_household_eur"], 0)])
    return {
        "dynamic-results": _table(
            [
                *("Package", "Debt 2040", "Debt 2056", "D1", "D5", "D10", "Top 0.1 %"),
                *("65 and over", "30 to 49", "Median", "Below a fixed line, %", "Lose / gain, %"),
            ],
            results,
        ),
        "dynamic-receipts": _table(
            [
                *("Package", "Growth", "Later retirement", "Cut in contributions"),
                *("Unemployment benefit", "Already in the accounts", "Sent to the accounts"),
            ],
            receipts,
        ),
        "dynamic-effort": _table(
            [
                *("Package", "Effort", "Households", "Public services", "Companies", "Other"),
                "Change of income per household, €",
            ],
            effort,
        ),
    }


def _dynamic_sensitivity(root: Path) -> str:
    rows = json.loads((root / "docs/dynamic-sensitivity.json").read_text("utf-8"))
    return _table(
        ["Case", "Debt 2040", "Debt 2056", "D1", "D5", "D10", "Official poverty rate, points"],
        [
            [
                r["case"],
                *(_num(r[k]) for k in ("debt_2040", "debt_2056")),
                *(_num(r[k], sign=True) for k in ("D1", "D5", "D10", "poverty")),
            ]
            for r in rows
        ],
    )


_RULES = {
    "pay": "All follow pay (rule until 31 December 2026)",
    "law": "**The law's own rules (central)**",
    "prices": "All follow prices",
}


def _thresholds(root: Path) -> str:
    rules = json.loads((root / "web/public/data/thresholds.json").read_text("utf-8"))["rules"]
    years = ("2030", "2040", "2056")
    head = ["Without reform", "Receipts, points of GDP a year", "Debt 2040", "Restructuring"]
    head += [f"Median {y} vs 2026, %" for y in years]
    head += [f"Under the poverty line of 2026, {y}, %" for y in years]
    rows = []
    for rule, label in _RULES.items():
        r = rules[rule]
        rows.append(
            [
                label,
                _num(r["receipts_pts_of_gdp_a_year"], 2, sign=True),
                _num(r["debt_pct_gdp"]["2040"]),
                str(r["restructuring_year"]),
                *(_num(r["years"][y]["median_vs_2026_pct"], sign=True) for y in years),
                *(_num(r["years"][y]["poverty_line_2026_pct"]) for y in years),
            ]
        )
    return _table(head, rows)


def render_tables(root: Path = ROOT) -> dict[str, str]:
    export = json.loads((root / "web/public/data/atlas-export.json").read_text("utf-8"))
    decisions = json.loads((root / "web/src/decisions.json").read_text("utf-8"))
    households = json.loads((root / "web/public/data/dynamic.json").read_text("utf-8"))
    return {
        "resultats": _resultats(export),
        "restructuration": _restructuration(export),
        "croissance": _croissance(export),
        "effets-croissance": _effets_croissance(export),
        "menages": _menages(households),
        "hypotheses": _hypotheses(export),
        "comparaison-moteurs": _comparaison_moteurs(),
        "comparaison-trajectoires": _comparaison_trajectoires(),
        "decisions": _decisions(decisions),
        "risk-premium": _risk_premium(export),
        "transition": _transition(export),
        "pension-headline": _pension_headline(export),
        "indexation": _indexation(export),
        **_dynamic(households),
        "dynamic-sensitivity": _dynamic_sensitivity(root),
        "thresholds": _thresholds(root),
    }


def update_text(name: str, text: str, tables: dict[str, str]) -> str:
    """Fill the generated blocks of document ``name``; a missing or misspelt marker is an error."""
    found = tuple(m[2] for m in _BLOCK.finditer(text))
    if found != DOCS[name]:
        raise ValueError(f"docs/{name}: expected table markers {DOCS[name]}, found {found}")
    return _BLOCK.sub(lambda m: m[1] + tables[m[2]] + m[4], text)


def main() -> int:
    tables = render_tables()
    for name in DOCS:
        path = ROOT / "docs" / name
        old = path.read_text("utf-8")
        new = update_text(name, old, tables)
        if new != old:
            path.write_text(new, "utf-8")
        print(f"{name}: {'updated' if new != old else 'already current'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
