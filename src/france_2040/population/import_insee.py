"""Build ``data/insee-demography.json`` from Insee's published files.

    python -m france_2040.population.import_insee FOLDER

FOLDER holds the files listed in ``FILES``, downloaded from insee.fr (the two web pages saved as
HTML). Needs openpyxl. The result keeps each file's address and SHA-256.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

_FILE = "https://www.insee.fr/fr/statistiques/fichier/"
_PAGE = "https://www.insee.fr/fr/statistiques/"
FILES = {
    "00_central.xlsx": _FILE + "8990852/00_central.xlsx",
    "morta_niv.xlsx": _FILE + "8670202/morta_niv.xlsx",
    "men5.html": _PAGE + "9005648?geo=FE-1",
    "fam1.html": _PAGE + "9005622?geo=FE-1",
    "enf.html": _PAGE + "2381504",
    "men7.html": _PAGE + "9005652?geo=FE-1",
    "T48bis.csv": _FILE + "8582128/T48bis.csv",
    "BTT_TD_MEN7_2010.zip": _FILE + "2053587/BTT_TD_MEN7_2010.zip",
    "BTT_TD_MEN7_2015.zip": _FILE + "3565602/BTT_TD_MEN7_2015.zip",
}
OUT = Path(__file__).resolve().parent.parent / "data" / "insee-demography.json"
FIRST, LAST = 2026, 2070
POPULATION_YEARS = (2023, 2026, 2030, 2035, 2040, 2045, 2050, 2056, 2060, 2070)
OLDEST = 105


def _number(text: str) -> float | str:
    t = re.sub(r"[\s\u202f\xa0]", "", text).replace(",", ".")
    return float(t) if re.fullmatch(r"-?\d+(\.\d+)?", t) else " ".join(text.split())


def _html_rows(path: Path) -> dict[str, list[float]]:
    """Every table row of a page: first cell -> numbers. The first table wins on equal labels."""
    out: dict[str, list[float]] = {}
    for row in re.findall(r"<tr.*?</tr>", path.read_text(encoding="utf-8"), re.DOTALL):
        cells = [
            _number(html.unescape(re.sub(r"<[^>]+>", "", c)))
            for c in re.findall(r"<t[hd].*?</t[hd]>", row, re.DOTALL)
        ]
        if len(cells) > 1 and all(isinstance(c, float) for c in cells[1:]):
            out.setdefault(str(cells[0]).replace("\u2019", "'"), cells[1:])
    return out


def _lone_parents(path: Path) -> dict[str, list[float]]:
    """Lone parents by their own age, five-year groups from 15, 80 and over last. The page has three tables:
    everyone, men, women; the seventh column of figures is that of lone parents."""
    tables = re.findall(r"<table.*?</table>", path.read_text(encoding="utf-8"), re.DOTALL)
    out = {}
    for name, table in zip(("everyone", "men", "women"), tables, strict=True):
        column = []
        for row in re.findall(r"<tr.*?</tr>", table, re.DOTALL):
            cells = re.findall(r"<t[hd].*?</t[hd]>", row, re.DOTALL)
            cells = [_number(html.unescape(re.sub(r"<[^>]+>", "", c))) for c in cells]
            if re.match(r"(1[5-9]|[2-8]\d) ", str(cells[0])):
                column.append(cells[7])
        out[name] = column
    everyone = out.pop("everyone")
    if any(abs(a - m - w) > 2 for a, m, w in zip(everyone, out["men"], out["women"], strict=True)):
        raise ValueError("lone parents: men and women do not add up to everyone")
    return out


def _births(path: Path) -> dict[str, list[int]]:
    """Births by year and by the mother's age, 15 to 49: whole country, or metropolitan France where the ages
    are not published for the whole country (to 1993, and 1997)."""
    out = {}
    with open(path, encoding="latin-1") as f:
        rows = sorted(csv.DictReader(f, delimiter=";"), key=lambda r: r["CHAMP2"])  # FM, then FR
    for r in rows:
        if r["N30"].isdigit():
            out[r["ANNEE_1975_2024"]] = [int(r[f"N{a}"]) for a in range(15, 50)]
    return dict(sorted(out.items()))


def _by_age(sheet, years: range | tuple[int, ...], first: int, last: int, digits: int):
    """{year: values at ages first..last} from a sheet with ages in column A, years in row 2."""
    rows = [list(r) for r in sheet.iter_rows(values_only=True)]
    column = {y: rows[1].index(y) for y in years}
    line = {}
    for r in rows[2:]:
        age = r[0]
        if isinstance(age, str) and re.fullmatch(r"\d+\+?", age.strip()):
            age = int(age.strip().rstrip("+"))
        if isinstance(age, int) and age not in line:  # later blocks repeat the ages
            line[age] = r
    return {
        str(y): [round(float(line[a][c] or 0.0), digits) for a in range(first, last + 1)]
        for y, c in column.items()
    }


# Codes of the places in the household in the census files by town
_PLACES = {
    "child": ("11", "12"),
    "couple": ("21", "22"),
    "single_parent": ("23",),
    "other": ("31",),
    "alone": ("32",),
}


def _data_file(z: zipfile.ZipFile) -> str:
    """The table of an archive, not the notes that may come with it."""
    return next(n for n in z.namelist() if n.lower().endswith((".csv", ".txt")))


def _people_by_place(path: Path, sexes: str = "12") -> dict[str, list[int]]:
    """People by place in the household and five-year age group from 15, added over all towns.
    ``sexes``: 1 for men, 2 for women."""
    count: Counter = Counter()
    with zipfile.ZipFile(path) as z, z.open(_data_file(z)) as f:
        names = [n.removeprefix("C_") for n in f.readline().decode("latin-1").strip().split(";")]
        level = next(i for i, name in enumerate(names) if name.startswith("NIV"))
        place, age, sex, n = (
            next(i for i, name in enumerate(names) if name.startswith(k))
            for k in ("MOCO", "AGEQ", "SEXE", "NB")
        )
        for line in f:
            cells = line.decode("latin-1").strip().split(";")
            # Paris, Lyon and Marseille are there twice: as towns and by district ("ARM")
            if cells[sex] in sexes and cells[level] == "COM":
                count[cells[place], cells[age]] += float(cells[n].replace(",", "."))
    ages = [f"{a:03d}" for a in range(15, 85, 5)]
    return {k: [round(sum(count[c, a] for c in v)) for a in ages] for k, v in _PLACES.items()}


def build(folder: Path) -> dict:
    import openpyxl

    sheets = openpyxl.load_workbook(folder / "00_central.xlsx", read_only=True, data_only=True)
    years = range(FIRST, LAST + 1)
    out: dict = {
        "sources": [
            {"file": n, "url": u, "sha256": hashlib.sha256((folder / n).read_bytes()).hexdigest()}
            for n, u in FILES.items()
        ],
        "population_women": _by_age(sheets["populationF"], POPULATION_YEARS, 0, OLDEST, 0),
        "population_men": _by_age(sheets["populationH"], POPULATION_YEARS, 0, OLDEST, 0),
        "deaths_per_100000_women": _by_age(sheets["hyp_mortaliteF"], years, 0, 110, 1),
        "deaths_per_100000_men": _by_age(sheets["hyp_mortaliteH"], years, 0, 110, 1),
        "births_per_10000_women_15_50": _by_age(sheets["hyp_fecondite"], years, 15, 50, 1),
        "net_migration": _by_age(sheets["solde_migratoire"], (FIRST,), 0, OLDEST, 0)[str(FIRST)],
    }
    niv = openpyxl.load_workbook(folder / "morta_niv.xlsx", read_only=True, data_only=True)
    for key, name in (("women", "F - 2020_2024"), ("men", "H - 2020_2024")):
        rows = [list(r) for r in niv[name].iter_rows(values_only=True)]
        table = {r[0]: r for r in rows if isinstance(r[0], int)}
        labels = [(i, str(c)) for i, c in enumerate(rows[5]) if c and "%" in str(c)]
        if len(labels) != 20:
            raise ValueError(f"expected 20 living-standard groups, found {len(labels)}")
        # Deaths of each twentieth relative to everyone of that sex and age
        out[f"death_ratio_by_twentieth_{key}"] = [
            [round(table[a][i] / table[a][1], 3) for a in range(105)] for i, _ in labels
        ]
    men5, fam1, enf, men7 = (
        _html_rows(folder / f) for f in ("men5.html", "fam1.html", "enf.html", "men7.html")
    )
    single = "Famille principale monoparentale composée"
    out["households_2023_by_age"] = {
        "man_alone": men5["Homme vivant seul"],
        "woman_alone": men5["Femme vivant seule"],
        "several_people_no_family": men5["Plusieurs personnes ne comprenant aucune famille"],
        "single_father": men5[f"{single} d'un homme avec enfant(s)"],
        "single_mother": men5[f"{single} d'une femme avec enfant(s)"],
        "couple": men5["Famille principale couple"],
        "all": men5["Ensemble"],
    }
    out["families_2023_by_children_under_25"] = {
        "couple_without_child": fam1["Couple sans enfant"],
        "couple_with_children": fam1["Couples avec enfants"],
        "single_parent": fam1["Familles monoparentales"],
    }
    groups = ("0 à 2", "3 à 5", "6 à 17", "18 à 24", "25 à 39")
    out["children_at_home_2023_thousands"] = [enf[f"{g} ans"][0] for g in groups] + [
        enf["40 ans ou plus"][0]
    ]
    # People aged 15 and over by place in the household and five-year age group, 80 and over last. The
    # nine columns: children of a couple, of a new union, of a single parent; adults of a couple without child, with
    # children, in a new union; single parents; others living with someone; people alone
    rows = [men7[f"{a} à {a + 4} ans"] for a in range(15, 80, 5)] + [men7["80 ans ou plus"]]
    out["people_2023_by_place"] = {
        "child": [sum(r[0:3]) for r in rows],
        "couple": [sum(r[3:6]) for r in rows],
        "single_parent": [r[6] for r in rows],
        "other": [r[7] for r in rows],
        "alone": [r[8] for r in rows],
    }
    # In MEN5, a working child who lives with a retired parent is the reference person since the census of 2016,
    # and gives the household its age. MEN7 has the parent's own age
    out["lone_parents_2023_by_own_age"] = _lone_parents(folder / "men7.html")
    out["births_by_mother_age_15_49"] = _births(folder / "T48bis.csv")
    # The same in 2010 and 2015, for the yearly rates of ``living.py``
    for y in (2010, 2015):
        out[f"people_{y}_by_place"] = _people_by_place(folder / f"BTT_TD_MEN7_{y}.zip")
        for name, sex in (("women", "2"), ("men", "1")):
            table = _people_by_place(folder / f"BTT_TD_MEN7_{y}.zip", sex)
            out[f"{name}_{y}_by_place"] = table
    return out


if __name__ == "__main__":
    data = build(Path(sys.argv[1]))
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", "utf-8")
    print(f"{OUT} written, {OUT.stat().st_size // 1024} kB")
