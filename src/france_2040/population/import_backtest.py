"""Build ``data/backtest-2015.json`` from published open files (Insee, DREES, DGFiP).

    python -m france_2040.population.import_backtest FOLDER

FOLDER holds the files listed in ``FILES`` under the names given there. Needs openpyxl and xlrd.
The result keeps each file's address and SHA-256. Only national totals are kept.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

from .import_insee import _html_rows

_INSEE = "https://www.insee.fr/fr/statistiques/"
_FILE = _INSEE + "fichier/"
_DREES = (
    "https://data.drees.solidarites-sante.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "1393_les-effectifs-et-montants-de-pension-des-retraites/attachments/"
)
_IRCOM = (
    "https://static.data.gouv.fr/resources/"
    "limpot-sur-le-revenu-par-collectivite-territoriale-ircom/"
)
FILES = {
    # Population, deaths and fertility by age, 1962 to 2070
    "00_central.xlsx": _FILE + "8990852/00_central.xlsx",
    # Census 2015: households by type and age, people by sex, age and way of living, families
    "BTT_TD_MEN5_2015.zip": _FILE + "3565602/BTT_TD_MEN5_2015.zip",
    "BTT_TD_MEN7_2015.zip": _FILE + "3565602/BTT_TD_MEN7_2015.zip",
    "BTT_TD_FAM1_2015.zip": _FILE + "3565612/BTT_TD_FAM1_2015.zip",
    # Census 2010 (and 2015): households by type
    "cfm15.zip": _FILE + "3565598/base-cc-coupl-fam-men-2015.zip",
    # Census 2023
    "men5_2023.html": _INSEE + "9005648?geo=FE-1",
    "men7_2023.html": _INSEE + "9005652?geo=FE-1",
    # Children at home by age, 2007 to 2023
    "enf.xlsx": _FILE + "2381504/demo-couple-enf-famille-age.xlsx",
    "employment.xlsx": _FILE + "2490449/marc-empl-nbr-taux-empl-sexe-age-2.xlsx",
    "tenure.xlsx": _FILE + "2415555/cond-logt-statut-occup.xlsx",
    # Pensioners living in France: by year, and by age at the end of 2017 and 2022
    "dr22.xlsx": _DREES
    + "les_effectifs_de_retraites_montants_des_pensions_et_ages_de_depart_a_la_retraite_fin_2022_xlsx",
    "dr17age.xlsx": _DREES
    + "distribution_des_effectifs_et_des_montants_de_pension_par_age_fin_2017xlsx",
    # Tax units by reference income
    "irc10.zip": _IRCOM + "20230303-175452/ircom-2011-revenus-2010.zip",
    "irc15.zip": _IRCOM + "20220106-100451/ircom-2016-revenus-2015.zip",
    "irc23.zip": _IRCOM + "20250919-135242/ircom-2024-revenus-2023.zip",
}
OUT = Path(__file__).resolve().parent.parent / "data" / "backtest-2015.json"
START, END, PAST = 2015, 2023, 2010
OLDEST = 105
FLOW_YEARS = range(2005, END)
# Ways of living in the census (MOCO), the same groups in both years
LIVING = {
    "child": ("11", "12"),
    "couple_no_child": ("21",),
    "couple_child": ("22",),
    "lone_parent": ("23",),
    "other": ("31",),
    "alone": ("32",),
}


def _book(path: Path):
    import openpyxl

    return openpyxl.load_workbook(path, read_only=True, data_only=True)


def _rows(sheet) -> list[list]:
    """Rows that hold something, without the empty cells at their end: some sheets declare a million
    empty rows."""
    out = []
    for r in sheet.iter_rows(max_row=400, max_col=150, values_only=True):
        cells = list(r)
        while cells and cells[-1] is None:
            cells.pop()
        if cells:
            out.append(cells)
    return out


def _ages(sheet, years, last: int) -> dict[int, list[float]]:
    rows = _rows(sheet)
    column = {y: rows[1].index(y) for y in years}
    line: dict[int, list] = {}
    for r in rows[2:]:
        if isinstance(r[0], str) and re.fullmatch(r"\d+\+?", r[0].strip()):
            r[0] = int(r[0].strip().rstrip("+"))
        if isinstance(r[0], int):
            line.setdefault(r[0], r)
    return {
        y: [float(line[a][c] or 0.0) if a in line else 0.0 for a in range(last + 1)]
        for y, c in column.items()
    }


def _communes(path: Path, *keys: str) -> dict[tuple[str, ...], float]:
    """National totals of a census file with one line per commune."""
    out: dict[tuple[str, ...], float] = defaultdict(float)
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as raw:
        for r in csv.DictReader(io.TextIOWrapper(raw, "latin-1"), delimiter=";"):
            if r["NIVGEO"] == "COM":  # districts of Paris, Lyon and Marseille would count twice
                out[tuple(r[k] for k in keys)] += float(r["NB"])
    return out


def _net_arrivals(book, sex: str, years) -> dict[str, list[int]]:
    """Net migration by age reached in the year, by difference: Insee gives none by age before 2023.
    Holds the statistical adjustments of the census too."""
    pop = _ages(book[f"population{sex}"], [*years, years[-1] + 1], OLDEST)
    dead = _ages(book[f"deces{sex}"], years, OLDEST)
    return {
        str(y): [
            round(pop[y + 1][a] - pop[y][a - 1] + dead[y][a]) if 0 < a < OLDEST else 0
            for a in range(OLDEST + 1)
        ]
        for y in years
    }


def _ircom(path: Path) -> dict[str, list]:
    """Lower edge of each bracket, tax units and income (euros) above it, and totals."""
    import xlrd

    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith("national.xls"))
        sheet = xlrd.open_workbook(file_contents=z.read(name)).sheets()[0]
    rows, total, wages, pensions = [], None, 0.0, 0.0
    for i in range(sheet.nrows):
        cells = [c for c in sheet.row_values(i) if c != ""]
        if len(cells) < 5 or not isinstance(cells[1], float):
            continue
        label = str(cells[0]).strip().replace("\xa0", " ").replace("*", "")
        if label.startswith("Total"):
            total, wages, pensions = cells[1:3], cells[7], cells[9]
            break
        if "dont" in label:
            continue
        # "10 001 à 12 000", "Plus de 9 000 000"
        low = re.search(r"\d[\d ]*", label.split("à")[0])
        rows.append((float(low[0].replace(" ", "")), cells[1], cells[2] * 1000.0))
    # The table for 2010 is in thousands of tax units and billions of euros, later ones in units and
    # thousands of euros
    scale, euros = (1.0, 1.0) if total[0] > 1e6 else (1e3, 1e6)
    above, n, money = [], 0.0, 0.0
    for low, k, m in sorted(rows, reverse=True):
        n, money = n + k * scale, money + m * euros
        above.append([low, round(n), round(money / 1e6, 1)])
    return {
        "units_and_income_meur_above": above,
        "total": [round(total[0] * scale), round(total[1] * euros / 1e3, 1)],
        "wages_meur": round(wages * euros / 1e3, 1),
        "pensions_meur": round(pensions * euros / 1e3, 1),
    }


def _households_2010(path: Path) -> dict[str, float]:
    import xlrd

    want = {
        "C10_MENPSEUL": "alone",
        "C10_MENSFAM": "several_people_no_family",
        "C10_MENCOUPSENF": "couple_no_child",
        "C10_MENCOUPAENF": "couple_child",
        "C10_MENFAMMONO": "single_parent",
        "C10_PMEN": "people",
    }
    with zipfile.ZipFile(path) as z:
        book = xlrd.open_workbook(file_contents=z.read(z.namelist()[0]), on_demand=True)
    sheet = book.sheet_by_name("COM_2010")
    head = next(i for i in range(10) if "CODGEO" in sheet.row_values(i))
    names = sheet.row_values(head)
    return {
        key: round(
            sum(
                v
                for i in range(head + 1, sheet.nrows)
                if isinstance(v := sheet.cell_value(i, names.index(col)), float)
            )
        )
        for col, key in want.items()
    }


def build(folder: Path) -> dict:
    book = _book(folder / "00_central.xlsx")
    out: dict = {
        "sources": [
            {"file": n, "url": u, "sha256": hashlib.sha256((folder / n).read_bytes()).hexdigest()}
            for n, u in FILES.items()
        ]
    }
    for sex, name in (("F", "women"), ("H", "men")):
        pop = _ages(book[f"population{sex}"], (PAST, START, 2018, END), OLDEST)
        out[f"population_{name}"] = {str(y): [round(x) for x in v] for y, v in pop.items()}
        rates = _ages(book[f"hyp_mortalite{sex}"], FLOW_YEARS, 110)
        out[f"deaths_per_100000_{name}"] = {
            str(y): [round(x, 1) for x in v] for y, v in rates.items()
        }
        out[f"net_arrivals_{name}"] = _net_arrivals(book, sex, range(2010, END))
    for name, key in (("naissance", "births"), ("deces", "deaths")):
        table = _ages(book[name], range(START, END), 120)
        out[key] = {str(y): round(sum(v)) for y, v in table.items()}
    births = _ages(book["hyp_fecondite"], range(2010, END), 50)
    out["births_per_10000_women_15_50"] = {str(y): v[15:] for y, v in births.items()}

    men5 = _communes(folder / "BTT_TD_MEN5_2015.zip", "TYPMR", "AGEMEN7")
    ages = ("00", "20", "25", "40", "55", "65", "80")
    kinds = {
        "man_alone": ("11",),
        "woman_alone": ("12",),
        "several_people_no_family": ("20",),
        "single_father": ("31",),
        "single_mother": ("32",),
        "couple": ("41", "42", "43", "44"),
    }
    table = {k: [round(sum(men5[t, a] for t in types)) for a in ages] for k, types in kinds.items()}
    out["households_2015_by_age"] = {k: [*v, sum(v)] for k, v in table.items()}
    out["households_2015_by_age"]["all"] = [sum(x) for x in zip(*table.values(), strict=True)]
    out["households_2015_by_age"]["all"].append(sum(out["households_2015_by_age"]["all"]))
    out["households_2010"] = _households_2010(folder / "cfm15.zip")
    now = _html_rows(folder / "men5_2023.html")
    single = "Famille principale monoparentale composée"
    out["households_2023_by_age"] = {
        "man_alone": now["Homme vivant seul"],
        "woman_alone": now["Femme vivant seule"],
        "several_people_no_family": now["Plusieurs personnes ne comprenant aucune famille"],
        "single_father": now[f"{single} d'un homme avec enfant(s)"],
        "single_mother": now[f"{single} d'une femme avec enfant(s)"],
        "couple": now["Famille principale couple"],
        "all": now["Ensemble"],
    }

    fam = _communes(folder / "BTT_TD_FAM1_2015.zip", "TF12", "NBENFFR")
    groups = {
        "couple_without_child": ("31", "32", "33", "34"),
        "couple_with_children": ("41", "42", "43", "44"),
        "single_parent": ("11", "12", "21", "22"),
    }
    out["families_2015_by_children_under_25"] = {}
    for k, types in groups.items():
        n = [round(sum(fam[t, str(c)] for t in types)) for c in range(5)]
        out["families_2015_by_children_under_25"][k] = [*n, sum(n)]

    # People living in households by age group (rows: five-year groups to 80 and over)
    men7 = _communes(folder / "BTT_TD_MEN7_2015.zip", "MOCO", "AGEQ80_17")
    starts = [f"{a:03d}" for a in range(0, 85, 5)]
    out["people_2015_by_way_of_living"] = {
        k: [round(sum(men7[c, a] for c in codes)) for a in starts] for k, codes in LIVING.items()
    }
    rows = _html_rows(folder / "men7_2023.html")
    labels = [
        "Moins de 5 ans",
        *(f"{a} à {a + 4} ans" for a in range(5, 80, 5)),
        "80 ans ou plus",
    ]
    # Columns: children of (first-union couple, step-family, lone parent), adults (couple without child,
    # first union, step-family, lone parent), others, alone, all
    columns = {
        "child": (0, 1, 2),
        "couple_no_child": (3,),
        "couple_child": (4, 5),
        "lone_parent": (6,),
        "other": (7,),
        "alone": (8,),
    }
    out["people_2023_by_way_of_living"] = {
        k: [round(sum(rows[a][c] for c in cols)) for a in labels] for k, cols in columns.items()
    }

    sheet = _book(folder / "enf.xlsx")
    first = _rows(sheet["Figure 1"])
    second = _rows(sheet["Figure 2"])

    def line(table: list, label: str) -> list:
        return next(r for r in table if r[0] and str(r[0]).replace("\xa0", " ").strip() == label)

    names = ["0 à 2 ans", "3 à 5 ans", "6 à 17 ans", "18 à 24 ans", "25 à 39 ans", "40 ans ou plus"]
    out["children_at_home_thousands"] = {
        str(y): [line(first, n)[c] for n in names]
        for y, c in ((2007, 1), (2012, 2), (2017, 3), (2023, 4))
    }
    minors = line(second, "0 à 17 ans")
    out["minors_with_one_parent_pct"] = {
        str(y): minors[c] for y, c in ((2007, 2), (2012, 4), (2017, 6), (2023, 8))
    }

    def by_year(sheet) -> dict[int, list]:
        return {r[0]: r for r in _rows(sheet) if isinstance(r[0], int)}

    jobs = _book(folder / "employment.xlsx")
    number, rate = by_year(jobs["Figure 1"]), by_year(jobs["Figure 2"])
    # Columns: women, men, all for 15-24, 25-49, 50-64, 15-64, 15 and over
    cells = {"15_24": 3, "25_49": 6, "50_64": 9, "15_64": 12, "women_15_64": 10, "men_15_64": 11}
    out["employment_rate_pct"] = {
        str(y): {k: round(rate[y][c], 1) for k, c in cells.items()} for y in (PAST, START, END)
    }
    out["people_in_work_thousands"] = {str(y): round(number[y][15]) for y in (PAST, START, END)}

    tenure = _rows(_book(folder / "tenure.xlsx").worksheets[0])
    head = next(r for r in tenure if "2015" in map(str, r))
    owners = next(r for r in tenure if str(r[0]).startswith("Propriétaires"))
    out["owners_pct"] = {
        str(y): owners[list(map(str, head)).index(str(y))] for y in (PAST, START, END)
    }

    old = _book(folder / "dr22.xlsx")
    direct = {
        r[0]: r[4]
        for r in _rows(old["1.1-b"])
        if isinstance(r[0], int) and len(r) > 4 and isinstance(r[4], float)
    }
    out["pensioners_thousands_31_december"] = {
        str(y): round(direct[y], 1) for y in (2009, 2014, 2022)
    }
    out["pensioners_by_age_2022_thousands"] = {
        str(r[0]): round(r[1], 1) for r in _rows(old["1.2-d"]) if isinstance(r[0], int)
    }
    ages17: dict[str, float] = defaultdict(float)
    for r in _rows(_book(folder / "dr17age.xlsx").worksheets[0]):
        if isinstance(r[0], int) and r[1] in ("Femme", "Homme"):
            ages17[str(r[0])] += r[3]
    out["pensioners_by_age_2017_thousands"] = {k: round(v, 1) for k, v in ages17.items()}
    out["tax_units"] = {str(y): _ircom(folder / f"irc{str(y)[2:]}.zip") for y in (PAST, START, END)}
    return out


if __name__ == "__main__":
    data = build(Path(sys.argv[1]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", "utf-8")
    print(f"{OUT} written, {OUT.stat().st_size // 1024} kB")
