"""Published tables behind the household population, each with its source and status.

Status: ``sourced`` = read from the source named; ``provisional`` = our assumption, to be replaced
by the published table named. Amounts are uprated to 2026 where stated.
"""

from __future__ import annotations

from dataclasses import dataclass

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
_MEN5 = "Insee, recensement 2022, tableau MEN5, France métropolitaine (8569236)"
_MEN5_TODO = "à remplacer par les lignes « couple » de MEN5 (Insee 8569236)"

TABLES: dict[str, Table] = {
    # Households by type, % of all households: alone, couple without child, couple with
    # children, single parent, other
    "types_pct": _t([38.1, 25.1, 23.8, 9.5, 3.5], "sourced", "Insee, recensement 2021"),
    "alone_by_age": _t(
        [278_804, 832_695, 2_091_747, 1_983_690, 1_948_422, 2_805_858, 1_708_361],
        "sourced",
        _MEN5,
    ),
    "men_alone_by_age": _t(
        [127_271, 402_900, 1_230_967, 1_193_944, 883_252, 929_492, 374_830],
        "sourced",
        "Insee, recensement 2022, tableau MEN6, France métropolitaine (8569238)",
    ),
    "single_parents_by_age": _t(
        [20_985, 82_548, 794_818, 1_443_848, 427_553, 73_455, 74_794], "sourced", _MEN5
    ),
    "couples_by_age_pct": _t(
        [0.1, 1.4, 19.5, 28.5, 20.0, 24.3, 6.2],
        "provisional",
        f"forme tirée de quatre zones publiées par Insee ; {_MEN5_TODO}",
    ),
    "couples_with_children_by_age": _t(
        [0.20, 0.25, 0.69, 0.84, 0.40, 0.08, 0.05],
        "provisional",
        f"calé sur le total de 23,8 % des ménages ; {_MEN5_TODO}",
    ),
    # People living in ordinary households, millions, by five-year age group (0-4 ... 90 and over)
    "people_by_age_m": _t(
        [
            *(3.4, 3.7, 4.0, 4.2, 3.8, 3.7, 3.8, 4.1, 4.25, 4.25),
            *(4.25, 4.35, 4.3, 3.95, 3.6, 3.3, 2.1, 1.15, 0.55),
        ],
        "provisional",
        "arrondi d'une simulation 2026 de Destinie 2 (code publié par l'Insee), 0-4 ans et 80 ans "
        "et plus corrigés ; à remplacer par la pyramide des âges Insee au 1er janvier 2026",
    ),
    # Number of children at home (1, 2, 3, 4) in couples with children, then single parents
    "children_couples": _t(
        [0.38, 0.42, 0.15, 0.05], "provisional", "à remplacer par Insee, tableaux FAM"
    ),
    "children_single_parents": _t(
        [0.56, 0.31, 0.10, 0.03], "provisional", "à remplacer par Insee, tableaux FAM"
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
    # Deaths per 1,000 people a year at 70-79, 80-89 and 90+: men, women
    "mortality_men": _t([26.6, 76.0, 233.6], "sourced", "Ined, taux de mortalité 2023"),
    "mortality_women": _t([14.1, 50.5, 187.5], "sourced", "Ined, taux de mortalité 2023"),
    # Births per 100 women: 15-24, 25-29, 30-34, 35-39, 40-49
    "fertility_pct": _t(
        [1.9, 8.2, 10.8, 6.9, 0.75],
        "sourced",
        "Insee, bilan démographique 2025 : 25-29, 30-34 et total de 1,56 ; les trois autres "
        "groupes sont nos estimations, compatibles avec ce total",
    ),
}

SEPARATIONS_PER_YEAR = 0.03  # Insee, trois études régionales 2014-2020 : environ 3 % des couples
UNMARRIED_SHARE = 0.17  # Insee, Bretagne et Provence 2014-2020 : couples en union libre
NET_MIGRATION = 176_000.0  # Insee, solde retenu pour 2023-2025 (projections 2026)
FERTILITY_TOTAL_2025 = 1.56
FERTILITY_TOTAL_2028 = 1.45  # Insee, projections de population 2026, hypothèse centrale

# Wages: shares of the wage bill received by the top 1 % and top 0.1 % of employees (Insee 2022)
WAGE_SHARE_TOP_1 = 0.069
WAGE_SHARE_TOP_0_1 = 0.019
# Pensions: people with a pension of their own living in France, and mean by sex (DREES)
PENSIONERS_IN_FRANCE = 16_400_000.0
PENSION_WOMEN_TO_MEN = 1_306.0 / 2_089.0


def value(name: str) -> np.ndarray:
    return TABLES[name].values


def provisional_tables() -> list[str]:
    return [k for k, t in TABLES.items() if t.status == "provisional"]
