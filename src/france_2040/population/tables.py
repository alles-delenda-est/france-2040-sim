"""Published tables behind the household population, each with its source and status.

Status: ``sourced`` = read from the source named; ``provisional`` = our assumption, to be replaced
by the published table named. Amounts are uprated to 2026 where stated.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources

import numpy as np


@dataclass(frozen=True)
class Table:
    values: np.ndarray
    status: str  # "sourced" or "provisional"
    source: str


def _t(values: object, status: str, source: str) -> Table:
    return Table(np.asarray(values, dtype=np.float64), status, source)


# Age bands of the household's reference person in Insee's census table MEN5
AGE_BANDS: tuple[tuple[int, int], ...] = (
    (18, 19),
    (20, 24),
    (25, 39),
    (40, 54),
    (55, 64),
    (65, 79),
    (80, 100),
)

# Insee's tables, imported by ``import_insee.py`` (addresses and checksums are in the file)
INSEE: dict = json.loads(
    (resources.files("france_2040") / "data" / "insee-demography.json").read_text("utf-8")
)
OLDEST = 105


def insee_population(year: int, women: bool | None = None) -> np.ndarray:
    """People at each age 0 to 105 on 1 January: projections 2026, central case."""
    f, m = (np.asarray(INSEE[f"population_{s}"][str(year)]) for s in ("women", "men"))
    return f + m if women is None else f if women else m


def households_2026() -> dict[str, np.ndarray]:
    """Households by type and age band: 2023 census rates applied to the 2026 population."""
    bands = [
        (15 if i == 0 else lo, OLDEST if hi == 100 else hi) for i, (lo, hi) in enumerate(AGE_BANDS)
    ]
    then, now = insee_population(2023), insee_population(2026)
    growth = np.array([now[lo : hi + 1].sum() / then[lo : hi + 1].sum() for lo, hi in bands])
    counts = {
        k: np.asarray(v[: len(bands)])
        for k, v in INSEE["households_2023_by_age"].items()
        if k != "all"
    }
    # Lone parents by their own age, not that of the working child who lives with them
    group = np.searchsorted([lo for lo, _ in bands], np.arange(15, 85, 5), side="right") - 1
    for sex, name in (("women", "single_mother"), ("men", "single_father")):
        own = np.bincount(group, INSEE[f"{sex}_2023_by_place"]["single_parent"], len(bands))
        counts[name] = counts[name].sum() * own / own.sum()
    out = {k: v * growth for k, v in counts.items()}
    return out | {"all": sum(out.values())}


# Children at home by age (0-2, 3-5, 6-17, 18-24, 25-39, 40 and over)
CHILD_AGES: tuple[tuple[int, int], ...] = ((0, 2), (3, 5), (6, 17), (18, 24), (25, 39), (40, 105))


def children_at_home_2026() -> np.ndarray:
    then, now = insee_population(2023), insee_population(2026)
    n = np.asarray(INSEE["children_at_home_2023_thousands"]) * 1000.0
    return n * [now[a : b + 1].sum() / then[a : b + 1].sum() for a, b in CHILD_AGES]


# First age of the groups of ``people_by_place_2026``; Insee's first group starts at 15
PLACE_AGES = np.array([18, *range(20, 85, 5)])


def people_by_place_2026() -> dict[str, np.ndarray]:
    """People of 15 and over in ordinary households, by place (child, in a couple, single parent, living
    with others, alone) and age: 2023 census (Insee, MEN7), brought to the 2026 population."""
    then, now = insee_population(2023), insee_population(2026)
    first = [15, *PLACE_AGES[1:]]
    growth = np.add.reduceat(now, first) / np.add.reduceat(then, first)
    out = {k: np.asarray(v) * growth for k, v in INSEE["people_2023_by_place"].items()}
    # Children at home of 18 and 19: those of 18 to 24 less those of 20 to 24
    children = children_at_home_2026()
    out["child"][0] = children[3] - out["child"][1]
    out["child"][2:5] *= children[4] / out["child"][2:5].sum()
    out["child"][5:] *= children[5] / out["child"][5:].sum()
    return out


def people_by_sex_and_place_2026() -> dict[str, dict[str, np.ndarray]]:
    """Adults of each sex by place and age, as ``people_by_place_2026``. Children at home: relative size only."""
    first = [15, *PLACE_AGES[1:]]
    out = {}
    for sex in ("women", "men"):
        then, now = (insee_population(y, sex == "women") for y in (2023, 2026))
        growth = np.add.reduceat(now, first) / np.add.reduceat(then, first)
        out[sex] = {k: np.asarray(v) * growth for k, v in INSEE[f"{sex}_2023_by_place"].items()}
    return out


def births_by_mother_age(year: np.ndarray) -> np.ndarray:
    """Births of a year by the difference between the mother's age and the child's on 1 January, 0 to 105:
    Insee, 1975 to 2024. Insee counts the mother's completed years at the birth; half of the mothers have a
    birthday between the birth and the next 1 January, and are one year further from their child. The
    first and the last year known stand for those before and after."""
    known = INSEE["births_by_mother_age_15_49"]
    first, last = int(min(known)), int(max(known))
    table = np.zeros((last - first + 1, OLDEST + 1))
    table[:, 15:50] = [known[str(y)] for y in range(first, last + 1)]
    table = 0.5 * (table + np.roll(table, 1, axis=1))
    return table[np.clip(year, first, last) - first]


# In a couple, share of adults of 85 and over in ordinary households, 2018, and change a year in Insee's
# central projection (Insee Focus n° 317, January 2024, figure 5): 32.1 %, then 0.23 point a year
COUPLES_FROM_85 = 0.321 + 8 * 0.0023


TABLES: dict[str, Table] = {
    "couples_with_children_by_age": _t(
        [0.20, 0.25, 0.69, 0.84, 0.40, 0.08, 0.05],
        "provisional",
        "part des couples ayant un enfant au foyer selon l'âge ; le total (Insee, FAM1 2023) et "
        "l'âge des enfants (Insee, 2381504) sont respectés",
    ),
    # People of 80, 85, 90 and over living elsewhere (care homes above all), relative weight; the level is Insee's
    # population less the people at home in the census
    "elsewhere_from_80": _t([2.0, 4.0, 9.0], "provisional", "profil estimé ; niveau : Insee"),
    # Home ownership (%) by age: under 25, 25-29, 30-39, 40-49, 50-59, 60-69, 70-79, 80+
    "owners_pct": _t(
        [7.1, 23.1, 45.2, 57.1, 64.2, 69.0, 74.9, 74.9], "sourced", "Insee, 2020 (8242367)"
    ),
    "social_tenants_pct": _t(
        [16.7, 20.7, 20.0, 19.5, 18.6, 15.8, 12.4, 11.7], "sourced", "Insee, 2020 (8242367)"
    ),
    # Employment rate (%) by age: 15-24, 25-49, 50-54, 55-59, 60-64, 65-69, 70+
    "employment_pct": _t(
        [34.5, 82.8, 83.5, 79.0, 44.4, 10.8, 2.0],
        "sourced",
        "Insee, enquête Emploi 2025 (8901327, 8733041) ; 50-54, 55-59 et 70+ : nos estimations, "
        "compatibles avec 69,2 % pour les 50-64 ans",
    ),
    "unemployed_pct": _t(
        [8.5, 6.2, 4.3, 4.0, 2.6, 0.4, 0.0],
        "sourced",
        "Insee, taux d'activité moins taux d'emploi 2025 (8901327, 8733063) ; détail 50-59 estimé",
    ),
    "employment_gap_men_women": _t(
        [5.3], "sourced", "Insee 2024 : 71,5 % des hommes, 66,2 % des femmes (8391807)"
    ),
    # The same at ages 59..70 at the end of 2024, published. ``retirement`` is set on them and gives the
    # shares of every year after 2026
    "retired_women_2024": _t(
        [0.033, 0.058, 0.125, 0.431, 0.689, 0.756, 0.828, 0.840, 0.931, 0.960, 0.991, 0.985],
        "sourced",
        "COR, rapport annuel de juin 2026, figure 4.6 (Drees, modèle Ancètre), fichier de données",
    ),
    "retired_men_2024": _t(
        [0.049, 0.120, 0.269, 0.534, 0.726, 0.826, 0.870, 0.898, 0.957, 0.983, 1.000, 0.999],
        "sourced",
        "COR, rapport annuel de juin 2026, figure 4.6 (Drees, modèle Ancètre), fichier de données",
    ),
    # Share of people of each age 60..70 who already draw a pension of their own: base year only
    "retired_by_age": _t(
        [0.15, 0.22, 0.46, 0.66, 0.80, 0.88, 0.93, 0.97, 0.98, 0.98, 0.98],
        "provisional",
        "calé sur 16,4 millions de retraités résidant en France fin 2024 (DREES)",
    ),
    # Net wealth thresholds, EUR, early 2024: D1..D9, P95, P99
    "wealth_probs": _t(
        [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99], "sourced", "Insee (8672665)"
    ),
    "wealth_net_eur": _t(
        [
            4_600,
            13_200,
            34_100,
            77_900,
            148_100,
            224_200,
            317_400,
            457_900,
            750_400,
            1_151_500,
            2_728_900,
        ],
        "sourced",
        "Insee, enquête Histoire de vie et patrimoine 2023-2024 (8672665)",
    ),
}

# Work and job search under 25: at 15-17, 18-19 and 20-24, relative to the rate of 15-24 above. Employment:
# 15 % at 15-19 (Haut-commissariat à la stratégie et au plan, December 2026, p. 18) and 34.5 % at 15-24
# leave 56 % at 20-24 [calculated]. The split of 15-19 (7 and 27 %) is an assumption that gives the
# 15 %, and so is that of job search (1.5, 8 and 13 %).
UNDER_25 = (15, 18, 20)
EMPLOYMENT_UNDER_25 = np.array([0.20, 0.78, 1.625])
UNEMPLOYED_UNDER_25 = np.array([0.18, 0.94, 1.57])

UNMARRIED_SHARE = 0.17  # Insee, Bretagne et Provence 2014-2020 : couples en union libre

# Earnings: shares received by the top 1 % and top 0.1 % of people in work. Here "wages" stand for
# all earnings, self-employment included. Insee (2022) gives 6.9 and 1.9 % between employees, and
# says that the self-employed, 8 % of people in work, are 40 % of the top 1 % of earners and 48 % of
# the top 0.1 %. Adding them moves both thresholds up: 6.9 x (0.92/0.60)^(1/a) and
# 1.9 x (0.92/0.52)^(1/a), a = 2.27 being the Pareto coefficient of Insee's two shares. Assumes that
# the self-employed above the thresholds have the same Pareto tail as employees. That gives 8.3 and
# 2.4 %, an upper bound of the range. The values below, inside it, give households with the highest
# income the earnings seen in tax data (0.47 M€ in the top 0.1 %).
WAGE_SHARE_TOP_1 = 0.0797
WAGE_SHARE_TOP_0_1 = 0.0217
# Yearly pay, all employees over the year (Insee, revenu salarial 2023, 8733097): ninth decile 2.0
# times the median, first decile 6.4 times below. The self-employed, whose incomes are more spread
# out, count here too: 2.1 for the ninth decile, the figure for men.
WAGE_D9_TO_MEDIAN = 2.1
WAGE_MEDIAN_TO_D1 = 6.4
# Yearly pay by age (from 0, 25, 40, 50 and 55), share of the mean: 10,170, 23,480, 29,110, 31,010 and
# 28,730 for 24,960 € (same source)
PAY_FROM_AGE = (0, 25, 40, 50, 55)
PAY_BY_AGE = (0.407, 0.941, 1.166, 1.242, 1.151)
# Pensions: people with a pension of their own living in France, and mean by sex (DREES)
PENSIONERS_IN_FRANCE = 16_400_000.0
# Old-age pensions they receive, 2026. COR (June 2026) puts pension spending at 422 Md in 2025, of
# which about 401 are paid to households (the rest: administration, social action, minimum
# pension). Less about 11 for people outside these households (estimate), raised 3 % to 2026.
PENSIONS_DESCRIBED_MD = 402.0
PENSIONERS_DESCRIBED = 15_800_000.0  # less some 0.6 million in care homes (DREES, 2023) [calculated]; checked by a test
SURVIVORS_DESCRIBED = 2_800_000.0  # widowed people among them; checked by a test
WOMEN_AMONG_SURVIVORS = 0.86  # 3.294 of 3.822 million, end of 2023 (DREES, same edition, sheet 3)
PENSION_WOMEN_TO_MEN = 1_306.0 / 2_089.0

# Activity rate, unemployment rate (% of the active) at 25-49, by family (Insee, Femmes et hommes 2022,
# fiche 2.3, figure 1, labour force survey 2020). Only differences between lines are used: levels
# are those of 2025, by age and sex (``employment_pct``).
# Families: number of children at home (1, 2, 3 or more), the youngest under 3 or not.
FAMILY_CELLS = ("1_small", "1", "2_small", "2", "3_small", "3")
WORK_BY_FAMILY: dict[str, tuple[tuple[float, float], ...]] = {
    "woman_couple": (
        (82.2, 6.0),
        (86.8, 6.1),
        (74.9, 5.6),
        (89.3, 4.0),
        (47.5, 12.1),
        (73.4, 6.6),
    ),
    "man_couple": ((94.7, 6.4), (95.0, 3.9), (96.5, 4.3), (96.6, 3.2), (92.6, 9.7), (94.4, 5.8)),
    # Without a partner, the source has one line for two children or more
    "woman_alone": (
        (72.5, 14.8),
        (83.9, 10.1),
        (41.7, 26.3),
        (78.9, 11.5),
        (41.7, 26.3),
        (78.9, 11.5),
    ),
    # Lone fathers of a child under 3: too few to be published, taken as the others
    "man_alone": ((91.2, 7.0), (91.2, 7.0), (95.0, 4.5), (95.0, 4.5), (95.0, 4.5), (95.0, 4.5)),
}
WORK_COUPLE_WITHOUT_CHILD = {"woman": (88.0, 6.9), "man": (93.8, 6.4)}
WORK_ALL = {"woman": (82.5, 7.5), "man": (91.9, 7.4)}
# Yearly pay of women below that of men with as many children (0, 1, 2, 3 or more), everything
# counted: hourly pay, part time, months worked. Private sector, 2022: 6 % at equal time and 8 % fewer
# hours without children; 20 and 12 % for parents; 28 % at equal time with three or more (Insee for the
# HCREP, March 2025). Parents are split by number of children as in 2017 (24.1, 32.3 and 47.5 %,
# Insee, 4514861). A calculation, not a published line; the public sector is taken as the private.
PAY_GAP_BY_CHILDREN = (0.135, 0.22, 0.30, 0.42)
# Place in the pay ranking, standard deviations: 16 % are in senior jobs against 22 % of other parents
# (Insee Flash Auvergne-Rhône-Alpes n° 164), the gap between two points of a normal curve
LONE_PARENT_PAY_SHIFT = -0.22
# Chance of a job at 25-59, points, for people without partner or child against others of their sex.
# Without a child at home at 25-49, 81.3 % of men and 81.8 % of women work (Insee enquête Emploi 2022,
# in COR, document 16, October 2023); those in a couple, 87.8 and 81.9 %. Hence about 77 and 82 % for
# those without a partner. The table above cannot be used for them: it mixes people living alone
# and people over 25 who live with their parents, who work less: how much less is assumed.
ALONE_MAN, ALONE_WOMAN = -6.0, 4.0
CHILD_AT_HOME_OVER_25 = -18.0

# Families with at least one child under 18, thousands, 2022 (Insee, 8612510): couples (first or new
# union) and single parents. Shares with 1, 2, 3, 4 or more children at home, of any age, 2020 (Insee
# Focus n° 249, figure 2; first unions 5,293 thousand, others 717).
FAMILIES_WITH_MINOR = {"couple": 5_953.0, "single_parent": 1_985.0}
MINORS_2022 = 14_007.0  # thousands, same source
SIZE_WITH_MINOR = {
    "couple": tuple(
        (5_293.0 * a + 717.0 * b) / 6_010.0
        for a, b in ((0.338, 0.226), (0.455, 0.390), (0.158, 0.252), (0.050, 0.132))
    ),
    "single_parent": (0.476, 0.355, 0.120, 0.049),
}

# Of these families, those with three children under 18 or more (Insee, 4277630, 2016 census)
THREE_MINORS_OR_MORE = 0.17

# Parents living with a child under 18, by diploma (none; lower secondary or vocational; end of
# secondary; two years after; more): their share, then how many children are at home, 1, 2, 3, 4 or
# more (Insee Première n° 1531, figure 2, 2011). Diploma is read as a rank of ``skill``.
CHILDREN_BY_DIPLOMA = {
    "man": (
        (14.0, 29.5, 38.1, 21.1, 11.3),
        (36.3, 34.1, 44.0, 16.8, 5.1),
        (17.7, 36.9, 45.0, 14.6, 3.5),
        (14.2, 34.9, 47.1, 14.8, 3.2),
        (17.8, 31.6, 44.7, 18.0, 5.7),
    ),
    "woman": (
        (14.6, 27.8, 34.4, 23.5, 14.3),
        (27.8, 35.1, 41.1, 18.3, 5.5),
        (19.9, 38.6, 43.5, 14.2, 3.7),
        (19.9, 36.8, 47.0, 13.6, 2.6),
        (17.8, 36.0, 45.4, 15.5, 3.1),
    ),
}

# Owners and social tenants (%) by type of household, early 2024 (Insee Première n° 2090, housing
# survey): person alone, single parent, couple without child, with 1 or 2, with 3 or more, all under 65;
# then 65 and over: people without a partner, couples. Social tenants from 65: not read, those by age
# are kept.
HOME_TYPES = (
    "alone",
    "single_parent",
    "couple",
    "couple_1_2",
    "couple_3",
    "old_alone",
    "old_couple",
)
OWNERS_BY_TYPE = (32.7, 36.9, 61.9, 70.9, 55.5, 64.3, 85.0)
SOCIAL_BY_TYPE = (21.0, 35.9, 9.1, 11.5, 29.3, None, None)


def mix_of_children(kind: str) -> np.ndarray:
    """Shares of families with 1, 2, 3 and 4 or more children at home (Insee, FAM1 2023). Those
    whose children are all over 25 count as having one."""
    older, *n = INSEE["families_2023_by_children_under_25"][kind][:5]
    out = np.array([older + n[0], *n[1:]])
    return out / out.sum()


def value(name: str) -> np.ndarray:
    return TABLES[name].values


def provisional_tables() -> list[str]:
    return [k for k, t in TABLES.items() if t.status == "provisional"]
