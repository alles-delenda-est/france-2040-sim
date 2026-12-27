"""Longitudinal 2026–2056 household transitions (aging, AI churn, immigration, pensions)."""

from __future__ import annotations

import numpy as np

from france_2040.config import START_YEAR

from .generator import MAX_HOUSEHOLD_PENSION_EUR, SyntheticPanel


def effective_retirement_age_for_birth_year(
    birth_year: np.ndarray,
    target_age_legal: float,
) -> np.ndarray:
    """Include Loi 2025-1403 suspension (1 Sept 2026 -> 1 Jan 2028; 1964=62.75y, 1969+=target)."""
    by = np.asarray(birth_year, dtype=np.float64)
    # 1964 cohort capped at 62y9m; linear transition to target_age_legal by 1969 cohort
    trans = 62.75 + np.clip((by - 1964.0) / 5.0, 0.0, 1.0) * (target_age_legal - 62.75)
    return np.where(by <= 1964.0, 62.75, trans)


def step_panel_year(
    panel: SyntheticPanel,
    year: int,
    *,
    nominal_wage_growth: float,
    ai_tfp_pp: float,
    labour_reallocation_score: float,
    immigration_selection: float,
    target_age_legal: float,
    pension_capi_share: float,
    capi_nominal_return: float,
) -> SyntheticPanel:
    """Advance household incomes, labour states, and pension pots by one simulation year."""
    age_next = panel.age_ref + 1.0
    # Mortality + cohort renewal: oldest retirees (> 83) exit and are replaced by young entrants
    replaced = age_next > 83.0
    age_next = np.where(replaced, 22.0 + (panel.income_rank_u * 8.0), age_next)

    birth_years = year - age_next
    ret_ages = effective_retirement_age_for_birth_year(birth_years, target_age_legal)

    # AI × labour micro-channel: complementary occupations gain productivity wage premium;
    # routine exposure raises churn hazard, offset by labour reallocation/activation score.
    ai_wage_lift = (ai_tfp_pp / 100.0) * (0.5 + panel.ai_exposure)
    sal_next = panel.salaire_brut * (1.0 + nominal_wage_growth + ai_wage_lift)

    # Selective immigration (#25) lifts skill/employment-rate mix of new young entrants
    if np.any(replaced) and immigration_selection > 0.0:
        sal_next = np.where(
            replaced,
            np.maximum(sal_next, 24_000.0) * (1.0 + 0.18 * immigration_selection),
            sal_next,
        )

    # Labour transitions: unemployed -> employed scales with labour_reallocation_score
    emp_next = panel.employment_status.copy()
    emp_next[replaced] = 0
    newly_retired = (~replaced) & (emp_next != 4) & (age_next >= ret_ages)
    emp_next[newly_retired] = 4

    # Re-employment lift from activation/flexibility offsets routine AI displacement
    churn_offset = 0.25 * labour_reallocation_score
    reemployed = (emp_next == 3) & (panel.income_rank_u > (0.12 - churn_offset * 0.08))
    emp_next[reemployed] = 0
    sal_next = np.where(reemployed, np.maximum(sal_next, 23_500.0), sal_next)

    # Pension pot accumulation for working cohorts when capitalisation is active
    is_working = np.isin(emp_next, (0, 1, 2))
    contrib_capi = np.where(is_working, sal_next * 0.28 * pension_capi_share, 0.0)
    pot_next = panel.pot_capi_eur * (1.0 + capi_nominal_return) + contrib_capi
    pot_next = np.where(replaced, 0.0, pot_next)

    trimestres_next = np.where(
        replaced,
        8.0,
        np.where(is_working, np.minimum(panel.trimestres + 4.0, 176.0), panel.trimestres),
    )

    return SyntheticPanel(
        year=year,
        n_records=panel.n_records,
        stratum_code=panel.stratum_code,
        is_modelled_tail=panel.is_modelled_tail,
        weights=panel.weights,
        design_weights=panel.design_weights,
        income_rank_u=panel.income_rank_u,
        wealth_rank_u=panel.wealth_rank_u,
        salaire_brut=np.where(
            emp_next == 4,
            0.0,
            np.where(replaced, 28_000.0 + 35_000.0 * panel.income_rank_u, sal_next),
        ),
        # Capped at the household ceiling, indexed at 2 %/yr like pensions (review 2026-12-21).
        pension_retraite=np.minimum(
            np.where(
                replaced,
                0.0,
                np.where(
                    newly_retired,
                    np.maximum(panel.pension_retraite, 0.55 * np.maximum(sal_next, 22_000.0)),
                    panel.pension_retraite * 1.02,
                ),
            ),
            MAX_HOUSEHOLD_PENSION_EUR * 1.02 ** max(year - START_YEAR, 0),
        ),
        revenus_capital=panel.revenus_capital * (1.0 + nominal_wage_growth),
        revenus_fonciers=panel.revenus_fonciers * 1.02,
        patrimoine_net=panel.patrimoine_net * 1.025,
        patrimoine_immobilier=panel.patrimoine_immobilier * 1.025,
        patrimoine_financier=panel.patrimoine_financier * 1.025,
        valeur_terrain=panel.valeur_terrain * 1.025,
        age_ref=age_next,
        n_children=panel.n_children,
        is_couple=panel.is_couple,
        tenure=panel.tenure,
        is_tight_zone=panel.is_tight_zone,
        employment_status=emp_next,
        ai_exposure=panel.ai_exposure,
        trimestres=trimestres_next,
        pot_capi_eur=pot_next,
        obligation_reconnaissance_eur=panel.obligation_reconnaissance_eur,
        validation_report=panel.validation_report,
    )
