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
    counts = INSEE["households_2023_by_age"]
    return {k: np.asarray(v[: len(bands)]) * growth for k, v in counts.items()}


# Children at home by age (0-2, 3-5, 6-17, 18-24, 25-39, 40 and over)
CHILD_AGES: tuple[tuple[int, int], ...] = ((0, 2), (3, 5), (6, 17), (18, 24), (25, 39), (40, 105))


def children_at_home_2026() -> np.ndarray:
    then, now = insee_population(2023), insee_population(2026)
    n = np.asarray(INSEE["children_at_home_2023_thousands"]) * 1000.0
    return n * [now[a : b + 1].sum() / then[a : b + 1].sum() for a, b in CHILD_AGES]


TABLES: dict[str, Table] = {
    "couples_with_children_by_age": _t(
        [0.20, 0.25, 0.69, 0.84, 0.40, 0.08, 0.05],
        "provisional",
        "part des couples ayant un enfant au foyer selon l'âge ; le total (Insee, FAM1 2023) et "
        "l'âge des enfants (Insee, 2381504) sont respectés",
    ),
    # Who does not live in a household we describe (care homes, student residences, relatives
    # living with a family), relative weight by age: 18, 25, 40, 65, 80, 85, 90 and over
    "outside_by_age": _t(
        [2.0, 1.0, 0.7, 0.8, 2.0, 4.0, 9.0],
        "provisional",
        "profil estimé ; son niveau est déduit des totaux de l'Insee (environ 4 % des personnes)",
    ),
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
    # Share of people of each age 60..70 who already draw a pension of their own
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
# Pensions: people with a pension of their own living in France, and mean by sex (DREES)
PENSIONERS_IN_FRANCE = 16_400_000.0
# Old-age pensions they receive, 2026. COR (June 2026) puts pension spending at 422 Md in 2025, of
# which about 401 are paid to households (the rest: administration, social action, minimum
# pension). Less about 11 for people outside these households (estimate), raised 3 % to 2026.
PENSIONS_DESCRIBED_MD = 402.0
PENSIONERS_DESCRIBED = (
    15_650_000.0  # less those outside the households described; checked by a test
)
SURVIVORS_DESCRIBED = 2_800_000.0  # widowed people among them; checked by a test
PENSION_WOMEN_TO_MEN = 1_306.0 / 2_089.0

# Employment of single parents, points of difference with others of their sex. Insee, 2024 (Emploi,
# chômage, revenus du travail 2025, D1), against everyone: mothers -7.6, with a child under six
# -23.8, fathers +5.8. Less the gap between women or men and everyone (2.65).
LONE_MOTHER = 0.0  # gives -5 on average with the next line
LONE_MOTHER_SMALL_CHILD = -21.0
LONE_FATHER = 3.0
# Share out of work and looking: 14 % against 7 % (Insee Analyses Corse n° 55; Insee Flash
# Auvergne-Rhône-Alpes n° 164: 13 against 7)
LONE_PARENT_JOBLESS_RATIO = 1.9
# Place in the pay ranking, standard deviations: 16 % are in senior jobs against 22 % of other parents
# (Insee Flash Auvergne-Rhône-Alpes n° 164), the gap between two points of a normal curve
LONE_PARENT_PAY_SHIFT = -0.22
# Chance of a job at 25-59, points, against others of the same age and sex. Without a child at home
# at 25-49, 81.3 % of men and 81.8 % of women work (Insee enquête Emploi 2022, in COR, document 16,
# October 2023); those in a couple, 87.8 and 81.9 % (activity 93.8 and 88.0 %, unemployment 6.4 and
# 6.9 % in 2020, Insee 6047759). Hence about 77 and 82 % for those without a partner, against 86.2
# and 79.5 % of all men and women in 2025. The partnered make up the difference. Among those without
# a partner, people over 25 who live with their parents work less than people living alone: how
# much less is assumed.
ALONE_MAN, ALONE_WOMAN = -6.0, 4.0
CHILD_AT_HOME_OVER_25 = -18.0
PARTNERED_MAN, PARTNERED_WOMAN = 3.6, 0.0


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
