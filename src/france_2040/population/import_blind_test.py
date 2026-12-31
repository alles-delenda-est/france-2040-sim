"""Build ``data/blind-test-2006.json``, the France of 2006, from published open files.

    python -m france_2040.population.import_blind_test FOLDER

Same method as ``import_backtest``. What is compared with, the France of 2015, is already in
``data/backtest-2015.json``. Only national totals are kept.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

from .import_backtest import (
    _FILE,
    FILES,
    LIVING,
    OLDEST,
    _ages,
    _book,
    _ircom,
    _net_arrivals,
    _rows,
)
from .import_insee import _PLACES

START, END, PAST = 2006, 2015, 1999
SAME = ("00_central.xlsx", "enf.xlsx", "employment.xlsx", "tenure.xlsx", "dr22.xlsx")
FILES_2006 = {k: FILES[k] for k in SAME} | {
    # Census 2006: households by type and age, people by age and way of living, families
    "BTT_TD_MEN5_2006.zip": _FILE + "2120397/BTT_TD_MEN5_2006.zip",
    "BTT_TD_MEN7_2006.zip": _FILE + "2120397/BTT_TD_MEN7_2006.zip",
    "BTT_TD_FAM1_2006.zip": _FILE + "2120428/BTT_TD_FAM1_2006.zip",
    # Census 1999 (and 2006): households by type
    "cfm06.zip": _FILE + "2044600/base-cc-coupl-fam-men-2006.zip",
    # Housing survey 2006: households by tenure and age
    "car_t7.xls": _FILE + "1912092/irsoclog06_CAR_T7.xls",
    "irc06.zip": "https://static.data.gouv.fr/resources/"
    "l-impot-sur-le-revenu-par-collectivite-territoriale/20211227-171001/"
    "ircom-2007-revenus-2006.zip",
}
OUT = Path(__file__).resolve().parent.parent / "data" / "blind-test-2006.json"


def _table(z: zipfile.ZipFile) -> str:
    """The one data file of an archive."""
    (name,) = (n for n in z.namelist() if n.lower().endswith((".csv", ".txt", ".xls")))
    return name


def _communes(path: Path, *keys: str) -> dict[tuple[str, ...], float]:
    """National totals of a census file with one line per commune. ``keys``: start of the names of the
    columns, which changed after 2006."""
    out: dict[tuple[str, ...], float] = defaultdict(float)
    with zipfile.ZipFile(path) as z, z.open(_table(z)) as raw:
        lines = csv.reader(io.TextIOWrapper(raw, "latin-1"), delimiter=";")
        names = [n.removeprefix("C_") for n in next(lines)]
        n = names.index("NB")  # NBENFFR starts the same way
        level, *cols = (
            next(i for i, name in enumerate(names) if name.startswith(k)) for k in ("NIV", *keys)
        )
        for r in lines:
            if len(r) == len(names) and r[level] == "COM":
                out[tuple(r[c].strip() for c in cols)] += float(r[n].replace(",", "."))
    return out


def _households_1999(path: Path) -> dict[str, float]:
    """Households by type in 1999, on the towns of 2006."""
    import xlrd

    want = {
        "MENPSEUL": "alone",
        "MENSFAM": "several_people_no_family",
        "MENCOUPSENF": "couple_no_child",
        "MENCOUPAENF": "couple_child",
        "MENFAMMONO": "single_parent",
        "PMEN": "people",
    }
    with zipfile.ZipFile(path) as z:
        book = xlrd.open_workbook(file_contents=z.read(_table(z)), on_demand=True)
    sheet = book.sheet_by_name("COM_1999")
    head = next(i for i in range(10) if "CODGEO" in sheet.row_values(i))
    names = sheet.row_values(head)
    out = {}
    for col, key in want.items():
        c = names.index(f"C99_{col}")
        cells = (sheet.cell_value(i, c) for i in range(head + 1, sheet.nrows))
        out[key] = round(sum(v for v in cells if isinstance(v, float)))
    return out


def _owners_by_age(path: Path) -> dict[str, list[float]]:
    """Households and owners (outright or with a loan) by age: under 30, 30, 40, 50, 65 and over."""
    import xlrd

    sheet = xlrd.open_workbook(path).sheets()[0]
    rows = {str(sheet.cell_value(i, 0)).strip(): sheet.row_values(i) for i in range(sheet.nrows)}
    owners = [rows["Propriétaire non accédant"], rows["Propriétaire accédant"]]
    return {
        "households": [round(x) for x in rows["Ensemble"][2:7]],
        "owners": [round(a + b) for a, b in zip(*(r[2:7] for r in owners), strict=True)],
    }


def build(folder: Path) -> dict:
    book = _book(folder / "00_central.xlsx")
    out: dict = {
        "sources": [
            {"file": n, "url": u, "sha256": hashlib.sha256((folder / n).read_bytes()).hexdigest()}
            for n, u in FILES_2006.items()
        ]
    }
    for sex, name in (("F", "women"), ("H", "men")):
        pop = _ages(book[f"population{sex}"], (PAST, START, END), OLDEST)
        out[f"population_{name}"] = {str(y): [round(x) for x in v] for y, v in pop.items()}
        rates = _ages(book[f"hyp_mortalite{sex}"], range(1996, END), 110)
        out[f"deaths_per_100000_{name}"] = {
            str(y): [round(x, 1) for x in v] for y, v in rates.items()
        }
        out[f"net_arrivals_{name}"] = _net_arrivals(book, sex, range(2001, END))
    for name, key in (("naissance", "births"), ("deces", "deaths")):
        table = _ages(book[name], range(START, END), 120)
        out[key] = {str(y): round(sum(v)) for y, v in table.items()}
    births = _ages(book["hyp_fecondite"], range(START - 1, END), 50)
    out["births_per_10000_women_15_50"] = {str(y): v[15:] for y, v in births.items()}

    men5 = _communes(folder / "BTT_TD_MEN5_2006.zip", "TYPMR", "AGEMEN7")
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
    out["households_2006_by_age"] = {k: [*v, sum(v)] for k, v in table.items()}
    everyone = [sum(x) for x in zip(*table.values(), strict=True)]
    out["households_2006_by_age"]["all"] = [*everyone, sum(everyone)]
    out["households_1999"] = _households_1999(folder / "cfm06.zip")

    fam = _communes(folder / "BTT_TD_FAM1_2006.zip", "TF12", "NBENFFR")
    groups = {
        "couple_without_child": ("31", "32", "33", "34"),
        "couple_with_children": ("41", "42", "43", "44"),
        "single_parent": ("11", "12", "21", "22"),
    }
    out["families_2006_by_children_under_25"] = {}
    for k, types in groups.items():
        n = [round(sum(fam[t, str(c)] for t in types)) for c in range(5)]
        out["families_2006_by_children_under_25"][k] = [*n, sum(n)]

    men7 = _communes(folder / "BTT_TD_MEN7_2006.zip", "MOCO", "AGEQ80_17")
    starts = [f"{a:03d}" for a in range(0, 85, 5)]
    out["people_2006_by_way_of_living"] = {
        k: [round(sum(men7[c, a] for c in codes)) for a in starts] for k, codes in LIVING.items()
    }

    by_sex = _communes(folder / "BTT_TD_MEN7_2006.zip", "SEXE", "MOCO", "AGEQ80_17")
    for name, sex in (("women", "2"), ("men", "1")):
        out[f"{name}_2006_by_place"] = {
            k: [round(sum(by_sex[sex, c, a] for c in codes)) for a in starts[3:]]
            for k, codes in _PLACES.items()
        }

    # Children at home: 2007 is the first year published
    first = _rows(_book(folder / "enf.xlsx")["Figure 1"])
    names = ["0 à 2 ans", "3 à 5 ans", "6 à 17 ans", "18 à 24 ans", "25 à 39 ans", "40 ans ou plus"]
    line = {str(r[0]).replace("\xa0", " ").strip(): r for r in first if r[0]}
    out["children_at_home_2007_thousands"] = [line[n][1] for n in names]

    def by_year(sheet) -> dict[int, list]:
        return {r[0]: r for r in _rows(sheet) if isinstance(r[0], int)}

    jobs = _book(folder / "employment.xlsx")
    number, rate = by_year(jobs["Figure 1"]), by_year(jobs["Figure 2"])
    cells = {"15_24": 3, "25_49": 6, "50_64": 9, "15_64": 12, "women_15_64": 10, "men_15_64": 11}
    out["employment_rate_pct"] = {
        str(y): {k: round(rate[y][c], 1) for k, c in cells.items()} for y in (PAST, START, END)
    }
    out["people_in_work_thousands"] = {str(y): round(number[y][15]) for y in (PAST, START, END)}

    tenure = _rows(_book(folder / "tenure.xlsx").worksheets[0])
    head = next(r for r in tenure if "2006" in map(str, r))
    owners = next(r for r in tenure if str(r[0]).startswith("Propriétaires"))
    out["owners_pct"] = {
        str(y): owners[list(map(str, head)).index(str(y))] for y in (PAST, START, END)
    }
    out["owners_2006_by_age"] = _owners_by_age(folder / "car_t7.xls")
    direct = {
        r[0]: r[4]
        for r in _rows(_book(folder / "dr22.xlsx")["1.1-b"])
        if isinstance(r[0], int) and len(r) > 4 and isinstance(r[4], float)
    }
    out["pensioners_thousands_31_december"] = {"2005": round(direct[2005], 1)}
    units = _ircom(folder / "irc06.zip")
    # The table of 2006 is in euros, not in thousands of euros
    out["tax_units"] = {
        "2006": {
            "units_and_income_meur_above": [
                [low, n, round(m / 1e3, 1)] for low, n, m in units["units_and_income_meur_above"]
            ],
            "total": [units["total"][0], round(units["total"][1] / 1e3, 1)],
            "wages_meur": round(units["wages_meur"] / 1e3, 1),
            "pensions_meur": round(units["pensions_meur"] / 1e3, 1),
        }
    }
    return out


if __name__ == "__main__":
    data = build(Path(sys.argv[1]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", "utf-8")
    print(f"{OUT} written, {OUT.stat().st_size // 1024} kB")
