"""The same simple reforms in this model and in ``budget_fr_sim_test``.

``budget_fr_sim_test`` publishes its results for ten standard reforms in the shared file
(``shared_assumptions.py``). They are run here too and compared in 2056, once both models have the
reform fully in place. Before that they differ in timing: here taxes phase in over 4 years and
growth effects over 8; there taxes apply in full from the first year, and growth effects take 3 to 10
years. The table is in docs/METHODOLOGIE.md. ``tests/test_shared_assumptions.py`` fails when a
difference appears that is not in ``KNOWN_GAPS``, or when one listed there changes size or goes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from france_2040.panel.generator import build_synthetic_panel
from france_2040.shared_assumptions import shared_assumptions
from france_2040.simulator import SimulationRequest, run_simulation

YEAR = 2056
PATH_YEARS = (2027, 2031, 2036, 2040, 2056)
# Largest difference treated as agreement, in points of GDP. It covers rounding, and the reforms'
# small effect on the GDP that the ratios are divided by.
TOLERANCE = 0.03

# Standard reform -> label, and the same settings of this model's levers.
REFORMS: dict[str, tuple[str, dict[str, float]]] = {
    "tva_normal_plus_1": ("TVA, taux normal : +1 point", {"tva_normal": 1.0}),
    "csg_plus_1": ("CSG : +1 point", {"csg_activite_delta": 1.0}),
    "ir_plus_10": ("Impôt sur le revenu : +10 %", {"ir_bareme_delta": 10.0}),
    "is_moins_5": ("Impôt sur les sociétés : −5 points", {"is_impots_prod": -5.0}),
    "is_plus_5": ("Impôt sur les sociétés : +5 points", {"is_impots_prod": 5.0}),
    "cotis_patronales_moins_1": (
        "Cotisations patronales : −1 point",
        {"cotis_patronales_delta": -1.0},
    ),
    "assurance_chomage_moins_10": (
        "Assurance chômage : −10 %",
        {"travail_assurance_chomage": -10.0},
    ),
    "age_legal_plus_1": ("Âge légal : +1 an", {"age_legal": 65.0}),
    "age_legal_moins_1": ("Âge légal : −1 an", {"age_legal": 63.0}),
    "indexation_pensions_moins_1": (
        "Pensions : 1 point d'indexation en moins, une fois",
        {"indexation_pensions": -1.0},
    ),
}

# Reform -> size of the gap (here minus there: GDP in %, primary balance in points of GDP), and cause.
# On top of these causes, amounts are 4 to 5 % smaller here before any reaction: same amount in euros
# on a GDP one year later, and GDP raised by AI.
KNOWN_GAPS: dict[str, tuple[float, float, str]] = {
    "ir_plus_10": (
        0.00,
        0.05,
        "l'évitement de l'impôt y vient de la microsimulation : 24 % du rendement, 11 % ici",
    ),
    "is_moins_5": (-0.01, -0.03, "les bénéfices ramenés en France ne sont comptés que là-bas"),
    "is_plus_5": (0.01, 0.10, "les bénéfices déplacés à l'étranger ne sont comptés que là-bas"),
}


@dataclass(frozen=True)
class Comparison:
    reform: str
    gdp_there: float  # % of GDP, against no reform
    gdp_here: float
    primary_there: float  # primary balance, points of GDP, against no reform
    primary_here: float

    @property
    def gap(self) -> float:
        return max(abs(self.gdp_there - self.gdp_here), abs(self.primary_there - self.primary_here))

    @property
    def agrees(self) -> bool:
        return self.gap <= TOLERANCE


@dataclass(frozen=True)
class ReferenceYear:
    year: int
    debt_there: float  # % of GDP
    debt_here: float
    balance_there: float  # budget balance, % of GDP
    balance_here: float


def _run(levers: dict[str, float], panel: Any) -> dict[int, Any]:
    request = SimulationRequest(levers=levers, financement={})
    return {r.year: r for r in run_simulation(request, panel=panel).apu_rows}


def compare_reference_paths() -> list[ReferenceYear]:
    """Both models without any reform."""
    there = {r["annee"]: r for r in shared_assumptions()["reference"]}
    here = _run({}, build_synthetic_panel())
    return [
        ReferenceYear(
            year=y,
            debt_there=there[y]["dette_pct"],
            debt_here=here[y].debt_pct_gdp,
            balance_there=there[y]["solde_pct"],
            balance_here=here[y].maastricht_balance_pct_gdp,
        )
        for y in PATH_YEARS
    ]


def compare_engines() -> list[Comparison]:
    published = {r["id"]: r for r in shared_assumptions()["reformes_types"]}
    if published.keys() != REFORMS.keys():
        raise ValueError(f"standard reforms differ: {sorted(published.keys() ^ REFORMS.keys())}")
    panel = build_synthetic_panel()
    base = _run({}, panel)[YEAR]
    out = []
    for reform, (_, levers) in REFORMS.items():
        there = next(e for e in published[reform]["ecarts"] if e["annee"] == YEAR)
        here = _run(levers, panel)[YEAR]
        out.append(
            Comparison(
                reform=reform,
                gdp_there=there["pib_pct"],
                gdp_here=100.0 * (here.gdp_md / base.gdp_md - 1.0),
                primary_there=there["solde_primaire_pct"],
                primary_here=100.0
                * (here.primary_balance_md / here.gdp_md - base.primary_balance_md / base.gdp_md),
            )
        )
    return out
