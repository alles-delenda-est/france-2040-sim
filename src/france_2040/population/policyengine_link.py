"""Run policyengine-fr's law on this population, with policyengine-fr's own array code.

policyengine-fr turns arrays into a simulation and adds the results up by household
(``SyntheticFrancePopulation``). Only the arrays change here, so results on its own population and
on this one differ by the population alone.
"""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np

from .households import MAX_CHILDREN, Population

LAW_YEAR = 2025  # last year whose law is complete in policyengine-fr
# The population is in 2026 euros, the law is that of 2025: declared earnings rise from 1,017 Md EUR
# (DGFiP, 2025) to 1,045 (2026)
TO_LAW_YEAR = 1_017.0 / 1_045.0
OWN_TAX_UNIT_AGE = 20  # adult children from this age file their own return
# As in policyengine-fr's population: land = 0.55 x main home + 0.58 x other property; property
# tax 0.716 % of land; other property earns 3.6 % rent
_LAND_MAIN, _LAND_OTHER, _RENT_YIELD, _PROPERTY_TAX = 0.55, 0.58, 0.036, 0.00716


def to_arrays(pop: Population) -> SimpleNamespace:
    """The population in the format of policyengine-fr's ``SyntheticPopulationArrays``."""
    n = pop.n
    hh = np.arange(n)
    partner = pop.has_partner
    apart = partner & (pop.unmarried | pop.unrelated)  # partner files a separate return
    child = pop.children >= 0
    own = pop.children >= OWN_TAX_UNIT_AGE
    ff_b = np.where(apart, n + np.cumsum(apart) - 1, hh)
    n_ff = n + int(apart.sum())
    ff_child = np.where(own, 0, hh[:, None])
    ff_child[own] = n_ff + np.arange(int(own.sum()))
    n_ff += int(own.sum())

    rows, cols = np.nonzero(child)
    b = np.flatnonzero(partner)
    child_own = own[rows, cols]
    ind_hh = np.concatenate([hh, b, rows]).astype(np.int32)
    ind_ff = np.concatenate([hh, ff_b[b], ff_child[rows, cols]]).astype(np.int32)

    def person(a: np.ndarray, second: np.ndarray, kids: np.ndarray | float = 0.0) -> np.ndarray:
        k = np.broadcast_to(kids, (n, MAX_CHILDREN))[rows, cols]
        return np.concatenate([a, second[b], k])

    capital = TO_LAW_YEAR * pop.capital_income
    other = np.minimum(pop.rents / _RENT_YIELD, 0.9 * pop.property_value)
    main = np.maximum(pop.property_value - other, 0.0)
    n_children = pop.n_children
    under14 = np.sum(child & (pop.children < 14), axis=1)
    uc = 1.0 + 0.5 * (partner + n_children - under14) + 0.3 * under14
    ff_hh = np.concatenate([hh, np.flatnonzero(apart), rows[child_own]]).astype(np.int32)
    first = np.arange(n_ff) < n

    def unit(x: np.ndarray) -> np.ndarray:
        out = np.zeros(n_ff, dtype=np.float32)
        out[first] = x
        return out

    land = pop.land
    # Monthly rent, provisional: social housing about 380 EUR, private about 560 plus 80 a person
    rent = np.where(pop.social_tenant, 330.0, 480.0) + 80.0 * pop.persons
    wage = TO_LAW_YEAR * person(pop.wage_a, pop.wage_b, pop.wage_children)
    jobless = TO_LAW_YEAR * person(pop.jobless_a, pop.jobless_b)
    role = np.repeat(["personne_de_reference", "conjoint", "enfant"], [n, b.size, rows.size])
    low_pension = (pop.pension_a + pop.pension_b) < 12_500.0 * uc
    return SimpleNamespace(
        year=LAW_YEAR,
        n_households=n,
        n_foyers=n_ff,
        n_familles=n,
        n_individus=ind_hh.size,
        uc=uc,
        foyers_per_hh=np.bincount(ff_hh, minlength=n).astype(np.int32),
        p_mid=np.zeros(n),  # policyengine-fr's own income rank, not used here
        ind_to_hh=ind_hh,
        ind_to_ff=ind_ff,
        ind_to_fam=ind_hh,
        ind_to_men=ind_hh,
        ff_to_hh=ff_hh,
        role_ff=np.where(
            np.concatenate([np.ones(n, bool), np.ones(b.size, bool), child_own]),
            "declarant",
            "personne_a_charge",
        ),
        role_fam=np.where(role == "enfant", "enfant", "parent"),
        role_men=role,
        age=person(pop.age_a, pop.age_b, pop.children).astype(np.int32),
        salaire_brut=wage.astype(np.float32),
        pension_retraite=(TO_LAW_YEAR * person(pop.pension_a, pop.pension_b)).astype(np.float32),
        allocation_chomage_brute=jobless.astype(np.float32),
        mois_chomage=np.full(ind_hh.size, 12.0, dtype=np.float32),
        cadre=wage >= 46_000.0,
        revenus_capital=person(
            np.where(partner, 0.65, 1.0) * capital, np.where(partner, 0.35, 0.0) * capital
        ).astype(np.float32),
        parent_isole=unit(~partner & np.any(child & ~own, axis=1)).astype(bool),
        # Declared rents are net of costs already: actual-cost regime without further deduction
        revenus_fonciers_bruts=unit(TO_LAW_YEAR * pop.rents),
        regime_micro_foncier=np.zeros(n_ff, dtype=bool),
        charges_foncieres_reelles=np.zeros(n_ff, dtype=np.float32),
        plus_values_immobilieres=np.zeros(n_ff, dtype=np.float32),
        patrimoine_immobilier_rp=unit(main),
        patrimoine_immobilier_autre=unit(other),
        # About half of the people entitled claim the minimum pension, as in policyengine-fr
        recours_aspa=low_pension & (pop.luck_a > 0.0) & (pop.age_a >= 65),
        taxe_fonciere_locale=(_PROPERTY_TAX * land).astype(np.float32),
        thrs_locale=np.zeros(n, dtype=np.float32),
        valeur_terrain_imposable=land.astype(np.float32),
        loyer=np.where(pop.owner, 0.0, rent).astype(np.float32),
        zone_apl=pop.zone.astype(np.int32),
    )


def run_law(pop: Population, reform: type | None = None) -> dict[str, np.ndarray]:
    """policyengine-fr's taxes and benefits by household, EUR a year, under 2025 law."""
    from policyengine_fr import CountryTaxBenefitSystem
    from policyengine_fr.population.runner import SyntheticFrancePopulation as Runner

    holder = SimpleNamespace(pop=to_arrays(pop), year=LAW_YEAR)
    system = CountryTaxBenefitSystem()
    if reform is not None:
        system = reform(system)
    sim = Runner._build_simulation(holder, system)
    out = Runner._extract_household_vectors(holder, sim, system)
    out["uc"] = holder.pop.uc
    return out


def weighted_quantile(x: np.ndarray, w: np.ndarray, q: float) -> float:
    order = np.argsort(x, kind="stable")
    cum = np.cumsum(w[order])
    return float(x[order][min(int(np.searchsorted(cum, q * cum[-1])), x.size - 1)])


def inequality(pop: Population, law: dict[str, np.ndarray]) -> dict[str, float]:
    """Insee's measures on living standards: income before property taxes, by person."""
    income = law["revenu_disponible"] + law["taxe_fonciere"] + law["ifi"] + law["thrs"]
    y = np.maximum(income, 0.0) / law["uc"]
    w = pop.weight * pop.persons
    order = np.argsort(y, kind="stable")
    share = np.cumsum((w * y)[order]) / np.sum(w * y)
    cum = np.cumsum(w[order]) / w.sum()
    area = np.sum(np.diff(np.concatenate([[0.0], cum])) * (share + np.append(0.0, share[:-1])))
    d1, d5, d9 = (weighted_quantile(y, w, q) for q in (0.1, 0.5, 0.9))
    return {
        "d1": d1,
        "mediane": d5,
        "d9": d9,
        "d9_d1": d9 / d1,
        "gini": float(1.0 - area),
        "pauvrete": float(np.sum(w[y < 0.6 * d5]) / w.sum()),
    }
