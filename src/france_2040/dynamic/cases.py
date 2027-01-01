"""Typical households, the same type every year, added to the population with a weight close to zero.

Their pay follows average pay, or the minimum wage when it is near it (``pay.py``), and their pension the average pension. They keep their job, home and family, claim all they are entitled to,
and take no part in the random draws of the population (disability, alimony, tax deductions): what
changes is the law, prices and pay, not the chance of finding or losing a job."""

from __future__ import annotations

import dataclasses
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from france_2040.parameters import SHARED_YIELD_TO_2026
from france_2040.tax_benefit.pension_cuts import equinoxe_rate

from .parameters import SMIC_GROSS_YEAR_2025

SMIC = SMIC_GROSS_YEAR_2025
WEIGHT = 1e-3
_AMOUNTS = ("wage", "pension", "property", "financial_wealth", "capital_income")


@dataclass(frozen=True)
class Case:
    id: str
    label: str
    description: str
    values: dict[str, float]


def _case(id_: str, label: str, description: str, **values: float) -> Case:
    """Amounts in 2026 euros, turned into euros of the law's year (the minimum wage already is)."""
    return Case(
        id_,
        label,
        description,
        {
            k: v / SHARED_YIELD_TO_2026 if k.startswith(_AMOUNTS) and v != SMIC else v
            for k, v in values.items()
        },
    )


CASES: tuple[Case, ...] = (
    _case(
        "seul_smic",
        "Personne seule au SMIC",
        "30 ans, temps plein, locataire du privé",
        age_a=30,
        wage_a=SMIC,
    ),
    _case(
        "seul_salaire_moyen",
        "Personne seule, salaire moyen",
        "35 ans, 2 700 € bruts par mois, temps plein, locataire du privé",
        age_a=35,
        wage_a=32_400,
    ),
    _case(
        "seul_rsa",
        "Personne seule au RSA",
        "45 ans, sans emploi, logement social",
        age_a=45,
        social_tenant=1,
    ),
    _case(
        "mere_seule_smic",
        "Mère seule au SMIC, 1 enfant",
        "35 ans, enfant de 8 ans, logement social, sans pension alimentaire",
        age_a=35,
        woman_a=1,
        wage_a=SMIC,
        child_age_1=8,
        social_tenant=1,
    ),
    _case(
        "couple_smic_2_enfants",
        "Couple, 2 SMIC, 2 enfants",
        "40 et 38 ans, enfants de 7 et 11 ans, locataires du privé",
        age_a=40,
        age_b=38,
        wage_a=SMIC,
        wage_b=SMIC,
        child_age_1=11,
        child_age_2=7,
    ),
    _case(
        "couple_moyen_2_enfants",
        "Couple aux salaires moyens, 2 enfants",
        "3 000 et 2 300 € bruts par mois, propriétaires d'un logement de 250 000 €",
        age_a=42,
        age_b=40,
        wage_a=36_000,
        wage_b=27_600,
        child_age_1=12,
        child_age_2=9,
        owner=1,
        property=250_000,
        financial_wealth=30_000,
    ),
    _case(
        "cadres_3_enfants",
        "Couple de cadres, 3 enfants",
        "6 000 et 4 500 € bruts par mois, propriétaires d'un logement de 500 000 €",
        age_a=45,
        age_b=43,
        wage_a=72_000,
        wage_b=54_000,
        child_age_1=15,
        child_age_2=12,
        child_age_3=8,
        owner=1,
        property=500_000,
        financial_wealth=100_000,
        capital_income=1_500,
    ),
    _case(
        "retraitee_modeste",
        "Retraitée seule, petite pension",
        "75 ans, 1 250 € bruts par mois, locataire du privé",
        age_a=75,
        woman_a=1,
        pension_a=15_000,
        retired_a=1,
    ),
    _case(
        "retraitee_moyenne",
        "Retraitée seule, pension moyenne",
        "68 ans, 1 900 € bruts par mois, propriétaire d'un logement de 180 000 €",
        age_a=68,
        woman_a=1,
        pension_a=22_800,
        retired_a=1,
        owner=1,
        property=180_000,
        financial_wealth=30_000,
    ),
    _case(
        "couple_retraites",
        "Couple de retraités",
        "2 000 et 1 300 € bruts par mois, propriétaires d'un logement de 250 000 €",
        age_a=73,
        age_b=71,
        pension_a=24_000,
        pension_b=15_600,
        retired_a=1,
        retired_b=1,
        owner=1,
        property=250_000,
        financial_wealth=60_000,
    ),
    _case(
        "retraite_aise",
        "Retraité seul, pension élevée",
        "72 ans, 3 500 € bruts par mois, propriétaire d'un logement de 400 000 €",
        age_a=72,
        pension_a=42_000,
        retired_a=1,
        owner=1,
        property=400_000,
        financial_wealth=150_000,
        capital_income=2_000,
    ),
)


def add_cases(cols: dict[str, np.ndarray], growth: float) -> dict[str, np.ndarray]:
    """The columns with one more line per case; amounts follow average pay (``growth``)."""
    n = len(CASES)
    out = {}
    for name, values in cols.items():
        own = np.zeros(n)
        if name == "weight":
            own[:] = WEIGHT
        elif name.startswith(("age_b", "child_age")):
            own[:] = -1
        elif name == "zone":
            own[:] = 2
        for i, case in enumerate(CASES):
            if name in case.values:
                own[i] = case.values[name]
            elif name in ("months_a", "months_b") and case.values.get(f"wage_{name[-1]}"):
                own[i] = 12
        if name.startswith(_AMOUNTS):
            own = own * growth
        elif name == "land":
            own = growth * np.array([0.55 * c.values.get("property", 0.0) for c in CASES])
        out[name] = np.concatenate([values, own.astype(np.asarray(values).dtype)])
    return out


def settle(pop, pay: float = 1.0, pension: float = 1.0, wage: Callable | None = None):
    """Give the typical households exactly what their description says, and no random draw.

    ``pop``: the persons, tax units and families of policyengine-fr, cases last. ``pay``: average pay
    of the year relative to what the thresholds of the law follow. ``pension``: mean pension relative
    to 2026, on the same footing. ``wage``: growth of pay by multiple of the minimum
    wage, on the same footing (``pay`` for all if None)."""
    first = pop.prior_weights.size - len(CASES)
    persons, units = pop.ind_to_hh >= first, pop.ff_to_hh >= first
    families = pop.fam_to_hh >= first
    homes = np.arange(pop.prior_weights.size) >= first

    def fixed(name: str, who: np.ndarray, value) -> np.ndarray:
        out = np.array(getattr(pop, name))
        out[who] = value
        return out

    def by_person(name: str, key: str) -> np.ndarray:
        out = fixed(name, persons, 0.0)
        for i in np.flatnonzero(persons & (pop.role_men != "enfant")):
            case = CASES[pop.ind_to_hh[i] - first]
            letter = "a" if pop.role_men[i] == "personne_de_reference" else "b"
            amount = case.values.get(f"{key}_{letter}", 0.0)
            if key == "pension":
                follows = pension
            else:
                follows = pay if wage is None else float(wage(amount / SMIC))
            out[i] = follows * amount
        return out

    capital = fixed("revenus_capital", persons, 0.0)
    for i, case in enumerate(CASES):
        capital[first + i] = pay * case.values.get("capital_income", 0.0)
    nothing = {
        name: fixed(name, who, 0.0)
        for who, names in (
            (
                persons,
                (
                    *("pension_invalidite", "pensions_alimentaires_percues"),
                    *("heures_supplementaires", "remunerations_exonerees_ir", "frais_reels"),
                    *("allocation_chomage_brute", "revenus_capital_exoneres_ir"),
                ),
            ),
            (
                units,
                (
                    *("versements_epargne_retraite", "pensions_alimentaires_versees"),
                    "dettes_immobilieres",
                ),
            ),
        )
        for name in names
    }
    claims = {
        name: fixed(name, families, True)
        for name in ("recours_aspa", "recours_asf", "recours_rsa", "recours_prime_activite")
    }
    return dataclasses.replace(
        pop,
        salaire_brut=by_person("salaire_brut", "wage"),
        pension_retraite=by_person("pension_retraite", "pension"),
        revenus_capital=capital,
        handicap_aah=fixed("handicap_aah", persons, False),
        incapacite_80=fixed("incapacite_80", persons, False),
        is_student=fixed("is_student", homes, False),
        **nothing,
        **claims,
    )


def published_equinoxe_cut(pension: np.ndarray, progress: float) -> np.ndarray:
    """Pension lost by a typical household at the published rate of its bracket. For the population the
    total of each bracket is set by the budget, which is no guide to one person's loss."""
    return progress * pension * equinoxe_rate(pension * SHARED_YIELD_TO_2026 / 12.0)
