"""Tables in the documentation that are generated, so that they cannot go out of date.

Results come from the published export (``web/public/data/atlas-export.json``) and decisions from
``web/src/decisions.json``, which the Atlas also displays; the comparison with
``budget_fr_sim_test`` is computed here. In a document, a generated table sits
between ``<!-- table:NAME -->`` and ``<!-- /table:NAME -->``. After changing the model:

    python -m france_2040.cli --out web/public/data/atlas-export.json
    python -m france_2040.doc_tables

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


def _pair(rows: list[dict[str, Any]], year: int, *, fr: bool = False) -> str:
    r = _at(rows, year)
    balance = r.get("maastricht_balance_pct_gdp", r.get("balance_pct_gdp"))
    return f"{_num(balance, sign=True, fr=fr)} % / {_num(r['debt_pct_gdp'], fr=fr)} %"


def _resultats(export: dict[str, Any]) -> str:
    rows = []
    for s in export["scenarios"].values():
        central, floor = s["bands"]["central"], s["prudent_ai_zero_floor"]
        stress = s["prudent_ai_zero_tier3_zero_stress"]
        rows.append(
            [s["label"], _pair(central["apu_rows"], 2040, fr=True)]
            + [_pair(v["apu_rows"], 2056, fr=True) for v in (central, floor, stress)]
            + [" / ".join("oui" if v["is_solvent_2056"] else "non" for v in (central, floor))]
        )
    return _table(
        ["Paquet", "Central, 2040", "Central, 2056", "Très pessimiste, 2056"]
        + ["Très pessimiste sans économies, 2056", "Dette stabilisée (central / très pessimiste)"],
        rows,
    )


def _croissance(export: dict[str, Any]) -> str:
    rows = []
    for s in export["scenarios"].values():
        ch = s["bands"]["central"]["gdp_channels_2040_pct"]
        ai = ch["ai_tfp_level"]
        reforms = sum(ch[k] for k in CHANNELS if k != "household_taxes")
        taxes, jobs = ch["household_taxes"], ch[JOBS_CHANNEL]
        cells = [_num(v, 2, sign=True, fr=True) for v in (reforms, taxes, jobs, ai)]
        rows.append([s["label"], *cells])
    return _table(
        ["Paquet", "Réformes", "TVA, CSG et impôt sur le revenu"]
        + ["Emplois liés aux impôts sur le travail", "Gains de l'IA"],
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


def _menages(export: dict[str, Any]) -> str:
    m = export["scenarios"][FLAGSHIP]["bands"]["central"]["microsim"]

    def pensions_pct(c: dict[str, Any]) -> float:
        lost = c["eur_yr_equinoxe"] + c["eur_yr_age_legal"]
        return c["pct_ndv"] * lost / c["eur_yr"] if c["eur_yr"] else 0.0

    rows = [
        [re.sub(r"Top ([\d.]+)%", r"\1 % les plus aisés", c["id"]).replace(".", ",")]
        + [
            _num(v, sign=True, fr=True) + " %"
            for v in (c["pct_ndv"], pensions_pct(c), c["pct_ndv_long_terme"])
        ]
        for c in m["deciles"] + m["pareto_tail"]
    ]
    return _table(
        ["Groupe", "Effet direct", "Dont pensions en moins", "Long terme, salaires compris"], rows
    )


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
    rows = []
    for preset in export["risk_premium_presets"]:
        name = f"`{preset}`"
        cells = [f"**{name} (default)**" if preset == export["risk_premium_default"] else name]
        for sid in ("statu_quo", FLAGSHIP, CHILE):
            v = export["scenarios"][sid]["risk_premium_sensitivity"][preset]
            cells.append(f"{_pair(v['years'], 2056)} (max {_num(v['max_premium_bp'], 0)} bp)")
        sq = export["scenarios"]["statu_quo"]["risk_premium_sensitivity"][preset]
        rows.append([*cells, str(sq["first_year_beyond_empirical_range"] or "never")])
    return _table(
        ["Preset", "Status quo", "Flagship (Équinoxe 2025)", "Chile variant"]
        + ["Status quo passes 200 % of GDP"],
        rows,
    )


def _transition(export: dict[str, Any]) -> str:
    sc = export["scenarios"][CHILE]
    names = {
        "tva": "Standard VAT rate rise",
        "tva_assiette": "Removing reduced VAT rates",
        "csg": "CSG rise",
    }
    base = sc["prudent_ai_zero_floor"]["apu_rows"]
    rows = [["Borrowing", _pair(base, 2040), _pair(base, 2056), "—"]]
    for kind, name in names.items():
        v = sc["transition_financing"]["options"][kind]["prudent_ai_zero_floor"]
        tax = v["transition_tax"]
        pts = [_num(tax["points_by_year"][tax["years"].index(y)]) for y in (2027, 2030, 2040, 2056)]
        unit = "% aligned" if kind == "tva_assiette" else "points"
        apu = v["apu_rows"]
        rows.append([name, _pair(apu, 2040), _pair(apu, 2056), " / ".join(pts) + f" {unit}"])
    return _table(["Financing", "2040", "2056", "Tax in 2027 / 2030 / 2040 / 2056"], rows)


def _pension_headline(export: dict[str, Any]) -> str:
    rows = []
    for ref in ("commission", "officiel"):
        for sid, name in (
            (FLAGSHIP, "Équinoxe 2025 (flagship)"),
            (CHILE, "Chile switch (variant)"),
        ):
            y = export["scenarios"][sid]["prudent_floor_by_reference"][ref]["years"]
            rows.append([ref, name, _pair(y, 2040), _pair(y, 2056)])
    return _table(["Reference", "Pension reform", "2040", "2056"], rows)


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


def render_tables(root: Path = ROOT) -> dict[str, str]:
    export = json.loads((root / "web/public/data/atlas-export.json").read_text("utf-8"))
    decisions = json.loads((root / "web/src/decisions.json").read_text("utf-8"))
    return {
        "resultats": _resultats(export),
        "croissance": _croissance(export),
        "effets-croissance": _effets_croissance(export),
        "menages": _menages(export),
        "hypotheses": _hypotheses(export),
        "comparaison-moteurs": _comparaison_moteurs(),
        "comparaison-trajectoires": _comparaison_trajectoires(),
        "decisions": _decisions(decisions),
        "risk-premium": _risk_premium(export),
        "transition": _transition(export),
        "pension-headline": _pension_headline(export),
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
