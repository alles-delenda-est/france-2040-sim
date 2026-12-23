"""Pure-NumPy synthetic 40,000-household panel generator (quantile + copula + gpinter tails)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from france_2040.adapters import CalibrationSourceAdapter, CalibrationTables, PublishedTablesAdapter
from france_2040.config import N_SAMPLE, START_YEAR

from .allocation import ADOPTED_40K_STRATA
from .raking import raked_weights_and_validate


def _norm_ppf(p: np.ndarray) -> np.ndarray:
    """Acklam's rational approximation to the inverse standard normal CDF (max err < 1.15e-9)."""
    p = np.clip(np.asarray(p, dtype=np.float64), 1e-12, 1.0 - 1e-12)
    a = (
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577518672690e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    )
    b = (
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    )
    c = (
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163982698783e00,
    )
    d = (
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    )
    plow = 0.02425
    phigh = 1.0 - plow
    out = np.empty_like(p)

    low = p < plow
    if np.any(low):
        q = np.sqrt(-2.0 * np.log(p[low]))
        out[low] = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )

    high = p > phigh
    if np.any(high):
        q = np.sqrt(-2.0 * np.log(1.0 - p[high]))
        out[high] = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )

    mid = (~low) & (~high)
    if np.any(mid):
        q = p[mid] - 0.5
        r = q * q
        out[mid] = ((((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q) / (
            ((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0
        )
    return out


def _norm_cdf(z: np.ndarray) -> np.ndarray:
    """Fast Abramowitz & Stegun 7.1.26 standard normal CDF."""
    z = np.asarray(z, dtype=np.float64)
    sign = np.where(z < 0, -1.0, 1.0)
    x = np.abs(z) / np.sqrt(2.0)
    t = 1.0 / (1.0 + 0.3275911 * x)
    erf_approx = 1.0 - (
        ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592)
        * t
    ) * np.exp(-x * x)
    return 0.5 * (1.0 + sign * erf_approx)


def _lognorm_pareto_ppf(u: np.ndarray, mu: float, sigma: float, alpha: float) -> np.ndarray:
    u = np.clip(np.asarray(u, dtype=np.float64), 1e-12, 1.0 - 1e-12)
    z90 = _norm_ppf(np.array([0.90]))[0]
    x90 = np.exp(mu + sigma * z90)
    body = np.exp(mu + sigma * _norm_ppf(np.minimum(u, 0.90)))
    tail = x90 * (0.10 / np.maximum(1.0 - u, 1e-12)) ** (1.0 / alpha)
    return np.where(u <= 0.90, body, tail)


@dataclass
class SyntheticPanel:
    """40,000-household longitudinal panel state."""

    year: int
    n_records: int
    stratum_code: np.ndarray
    is_modelled_tail: np.ndarray
    weights: np.ndarray
    design_weights: np.ndarray
    income_rank_u: np.ndarray
    wealth_rank_u: np.ndarray
    salaire_brut: np.ndarray
    pension_retraite: np.ndarray
    revenus_capital: np.ndarray
    revenus_fonciers: np.ndarray
    patrimoine_net: np.ndarray
    valeur_terrain: np.ndarray
    age_ref: np.ndarray
    n_children: np.ndarray
    is_couple: np.ndarray
    tenure: np.ndarray  # 0=owner_outright, 1=owner_mortgage, 2=private_tenant, 3=hlm_tenant
    is_tight_zone: np.ndarray
    employment_status: (
        np.ndarray
    )  # 0=salarie_prive, 1=fonctionnaire, 2=tns, 3=chomeur, 4=retraite, 5=inactif
    ai_exposure: np.ndarray
    trimestres: np.ndarray
    pot_capi_eur: np.ndarray
    obligation_reconnaissance_eur: np.ndarray
    validation_report: dict[str, object]


# Ceiling on a household's gross pensions, in 2026 EUR: one person's rule-based maximum (a
# lifelong earner at the 8-PASS Agirc-Arrco ceiling for 43 years gets ~180 kEUR a year of
# complementary pension plus the ~23.5 kEUR basic-scheme maximum; own calculation from 2025
# scheme parameters). It is a stopgap clamp, not a calibration: the generator gives a retired
# household its whole earned income as pension, so the ceiling binds on many top records and
# its level shapes the top tail. A per-adult ceiling (400 kEUR for a couple) was tried in
# review (2026-12-21) and doubled the top-0.1 % average pension (80 -> 152 kEUR), away from
# reality (3 retirees in 4 had under 2,067 EUR a month gross in 2016, DREES). To do:
# calibrate top pensions to the DREES EIR 2020 distribution.
MAX_HOUSEHOLD_PENSION_EUR: float = 200_000.0


def _calibrate_rental_income(
    wealth: np.ndarray,
    weights: np.ndarray,
    *,
    total_eur: float,
    top_mean_eur: float,
    top_share: float,
) -> np.ndarray:
    """Rental income = a * wealth**beta, with (a, beta) solved so that the weighted total is
    ``total_eur`` and the wealthiest ``top_share`` of households average ``top_mean_eur``."""
    if total_eur <= 0.0 or top_mean_eur <= 0.0 or not 0.0 < top_share < 1.0:
        raise ValueError("rental income targets must be positive and top_share in (0, 1)")
    if not (
        np.all(np.isfinite(wealth))
        and np.all(np.isfinite(weights))
        and float(np.sum(weights)) > 0.0
    ):
        raise ValueError("wealth and weights must be finite with positive total weight")
    w_pos = np.maximum(wealth, 0.0)
    if not np.any(w_pos > 0.0):
        raise ValueError("rental income calibration requires positive wealth")
    scale = float(np.median(w_pos[w_pos > 0]))
    x0 = w_pos / scale
    order = np.argsort(-w_pos, kind="mergesort")
    cum = np.cumsum(weights[order]) / float(np.sum(weights))
    top = np.zeros(wealth.size, dtype=bool)
    top[order[: max(1, int(np.searchsorted(cum, top_share, side="right")))]] = True
    target = top_mean_eur * float(np.sum(weights[top])) / total_eur  # top group's share

    def top_share_of(beta: float) -> float:
        x = np.where(w_pos > 0.0, x0**beta, 0.0)
        return float(np.sum(weights[top] * x[top]) / np.sum(weights * x))

    lo, hi = 0.0, 4.0
    if not top_share_of(lo) <= target <= top_share_of(hi):
        raise ValueError(f"rental income targets unreachable (top share {target:.3f})")
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if top_share_of(mid) < target:
            lo = mid
        else:
            hi = mid
    x = np.where(w_pos > 0.0, x0 ** (0.5 * (lo + hi)), 0.0)
    return x * (total_eur / float(np.sum(weights * x)))


def build_synthetic_panel(
    seed: int = 20261217,
    adapter: CalibrationSourceAdapter | None = None,
) -> SyntheticPanel:
    """Build the calibrated 40,000-household base-year (2026) synthetic panel."""
    tables: CalibrationTables = (adapter or PublishedTablesAdapter()).load_tables()
    rng = np.random.default_rng(seed)

    strata_codes: list[str] = []
    is_tail: list[bool] = []
    u_inc_list: list[np.ndarray] = []
    u_wea_list: list[np.ndarray] = []
    w_design_list: list[np.ndarray] = []

    non_overlap = 0.83
    booster_pop = 0.01 * tables.n_households * non_overlap

    for spec in ADOPTED_40K_STRATA:
        if spec.kind == "income":
            edges = np.linspace(spec.p_lo, spec.p_hi, spec.n_slices + 1)
            for s_idx in range(spec.n_slices):
                lo, hi = float(edges[s_idx]), float(edges[s_idx + 1])
                n = spec.records_per_slice
                # Quantile placement within closed strata; gpinter conditional mean on open tail I6
                if spec.is_open_tail:
                    # Exact Pareto conditional mean E[X|X>xa] = alpha/(alpha-1)*xa mapped back via quantile
                    u_i = (
                        1.0
                        - (1.0 - lo)
                        * ((tables.income_pareto_alpha - 1.0) / tables.income_pareto_alpha)
                        ** tables.income_pareto_alpha
                    )
                    ui_slice = np.full(n, u_i, dtype=np.float64)
                else:
                    ui_slice = lo + (hi - lo) * (np.arange(n, dtype=np.float64) + 0.5) / n
                # Draw conditional wealth rank from Gaussian copula constrained to < P99 when appropriate
                zi = _norm_ppf(ui_slice)
                zw = tables.copula_rho * zi + np.sqrt(
                    1.0 - tables.copula_rho**2
                ) * rng.standard_normal(n)
                uw_slice = _norm_cdf(zw)
                if spec.p_lo < 0.99:
                    uw_slice = np.minimum(uw_slice, 0.9899)
                pop_slice = (hi - lo) * tables.n_households
                if spec.p_lo < 0.99:
                    pop_slice -= booster_pop * ((hi - lo) / 0.99)
                w_slice = np.full(n, pop_slice / n, dtype=np.float64)

                strata_codes.extend([spec.code] * n)
                is_tail.extend([spec.is_open_tail] * n)
                u_inc_list.append(ui_slice)
                u_wea_list.append(uw_slice)
                w_design_list.append(w_slice)
        else:
            n = spec.records_per_slice
            if spec.is_open_tail:
                u_w = (
                    1.0
                    - (1.0 - spec.p_lo)
                    * ((tables.wealth_pareto_alpha - 1.0) / tables.wealth_pareto_alpha)
                    ** tables.wealth_pareto_alpha
                )
                uw_slice = np.full(n, u_w, dtype=np.float64)
            else:
                uw_slice = (
                    spec.p_lo + (spec.p_hi - spec.p_lo) * (np.arange(n, dtype=np.float64) + 0.5) / n
                )
            zw = _norm_ppf(uw_slice)
            zi = tables.copula_rho * zw + np.sqrt(1.0 - tables.copula_rho**2) * rng.standard_normal(
                n
            )
            ui_slice = np.minimum(_norm_cdf(zi), 0.9899)
            pop_slice = booster_pop * ((spec.p_hi - spec.p_lo) / 0.01)
            w_slice = np.full(n, pop_slice / n, dtype=np.float64)

            strata_codes.extend([spec.code] * n)
            is_tail.extend([spec.is_open_tail] * n)
            u_inc_list.append(ui_slice)
            u_wea_list.append(uw_slice)
            w_design_list.append(w_slice)

    u_inc = np.concatenate(u_inc_list)
    u_wea = np.concatenate(u_wea_list)
    w_design = np.concatenate(w_design_list)
    n_tot = u_inc.size
    if n_tot != N_SAMPLE:
        raise RuntimeError(f"Unexpected sample size {n_tot}")

    income_eur = _lognorm_pareto_ppf(
        u_inc, tables.income_lognorm_mu, tables.income_lognorm_sigma, tables.income_pareto_alpha
    )
    wealth_eur = _lognorm_pareto_ppf(
        u_wea, tables.wealth_lognorm_mu, tables.wealth_lognorm_sigma, tables.wealth_pareto_alpha
    )

    # Demographics & activity status correlated with income/wealth ranks
    u_age = rng.random(n_tot)
    age_ref = np.clip(22.0 + 60.0 * (0.75 * u_age + 0.25 * u_wea), 20.0, 92.0)
    is_retired = age_ref >= 63.0
    is_unemployed = (~is_retired) & (u_inc < 0.14) & (rng.random(n_tot) < 0.45)
    is_inactive = (~is_retired) & (~is_unemployed) & (u_inc < 0.08)

    employment_status = np.zeros(n_tot, dtype=np.int32)  # 0=salarie_prive
    r_emp = rng.random(n_tot)
    employment_status[(~is_retired) & (~is_unemployed) & (~is_inactive) & (r_emp < 0.19)] = (
        1  # fonctionnaire
    )
    employment_status[
        (~is_retired) & (~is_unemployed) & (~is_inactive) & (r_emp >= 0.19) & (r_emp < 0.29)
    ] = 2  # tns
    employment_status[is_unemployed] = 3
    employment_status[is_retired] = 4
    employment_status[is_inactive] = 5

    is_couple = (u_inc > 0.35) | (rng.random(n_tot) < 0.42)
    n_children = np.where(
        (age_ref >= 26.0) & (age_ref <= 52.0),
        rng.choice([0, 1, 2, 3], size=n_tot, p=[0.42, 0.24, 0.24, 0.10]),
        0,
    ).astype(np.int32)

    # Split income across wages, pensions, capital & rental income
    cap_share = np.clip(0.02 + 0.28 * (u_wea**2), 0.0, 0.55)
    # Rental income is calibrated separately, on wealth (below), so it is not carved out of
    # earned income any more (review 2026-12-21).
    earned_share = np.maximum(1.0 - cap_share, 0.20)

    salaire_brut = np.where(~is_retired & ~is_inactive, income_eur * earned_share, 0.0)
    pension_retraite = np.where(is_retired, income_eur * earned_share, 0.0)
    raw_sal_meur = float(np.sum(w_design * salaire_brut)) / 1e6
    if raw_sal_meur > 0:
        salaire_brut *= tables.macro_targets_2026["salaires_declares_meur"] / raw_sal_meur
    raw_pen_meur = float(np.sum(w_design * pension_retraite)) / 1e6
    if raw_pen_meur > 0:
        pension_retraite *= tables.macro_targets_2026["pensions_brutes_meur"] / raw_pen_meur
    # Household pensions are capped at the rule-based maximum (review 2026-12-21: before, a
    # retired household's whole earned income became pension, so the top 0.1 % averaged
    # 598 kEUR a year of pensions). The excess is capital income -- top retirees live mainly on
    # capital -- and the other pensions are rescaled so the national total is unchanged.
    pension_excess = np.zeros(n_tot, dtype=np.float64)
    pen_target = tables.macro_targets_2026["pensions_brutes_meur"] * 1e6
    pen_cap = MAX_HOUSEHOLD_PENSION_EUR
    for _ in range(50):
        over = np.maximum(pension_retraite - pen_cap, 0.0)
        if float(np.sum(w_design * over)) < 1e-6 * pen_target:
            break
        pension_retraite = pension_retraite - over
        pension_excess += over
        free = (pension_retraite > 0.0) & (pension_retraite < pen_cap)
        free_mass = float(np.sum(w_design[free] * pension_retraite[free]))
        if free_mass <= 0.0:
            raise RuntimeError("pension cap leaves no pension to carry the national total")
        missing = pen_target - float(np.sum(w_design * pension_retraite))
        pension_retraite = np.where(
            free, pension_retraite * (1.0 + missing / free_mass), pension_retraite
        )
    else:
        raise RuntimeError("pension cap did not converge")
    pension_retraite = np.minimum(pension_retraite, pen_cap)
    revenus_capital = (
        np.maximum(income_eur * cap_share, 0.03 * np.maximum(wealth_eur - 120_000.0, 0.0) * 0.25)
        + pension_excess
    )

    # Tenure & spatial land stratum
    r_ten = rng.random(n_tot)
    is_owner = (u_wea > 0.42) | (is_retired & (u_wea > 0.25))
    tenure = np.where(
        is_owner,
        np.where(age_ref >= 55.0, 0, 1),  # 0=outright, 1=mortgage
        np.where(r_ten < tables.hlm_tenant_share / (1.0 - tables.homeowner_share), 3, 2),
    ).astype(np.int32)
    is_tight_zone = rng.random(n_tot) < tables.tight_zone_share

    # Land value: concentrated in owners; scaled to hit ~4,221 MdEUR household land base
    raw_land = np.where(is_owner, 0.46 * wealth_eur, 0.0)
    raw_land_meur = float(np.sum(w_design * raw_land)) / 1e6
    if raw_land_meur > 0:
        raw_land *= tables.macro_targets_2026["sol_menages_meur"] / raw_land_meur

    # AI exposure higher in high-skill/cognitive private & public roles
    ai_exposure = np.clip(0.25 + 0.55 * u_inc + rng.normal(0.0, 0.12, size=n_tot), 0.05, 0.95)
    trimestres = np.clip((age_ref - 21.0) * 4.0, 0.0, 176.0)

    # Deville-Särndal raking with [0.3x, 3.0x] weight trimming
    raked_w, report = raked_weights_and_validate(
        w_design=w_design,
        salaire_brut=salaire_brut,
        pension_retraite=pension_retraite,
        valeur_terrain=raw_land,
        targets=tables.macro_targets_2026,
        stratum_code=np.array(strata_codes),
    )
    # Rental income follows wealth, convexly (rent = a * wealth**beta), calibrated on the final
    # (raked) weights to two DGFiP facts: the declared total, and the average of the ~186,000
    # IFI households (taken as the wealthiest 186,000 households). Before, it was a share of
    # income for every household: 79.5 Md EUR, with 205 kEUR a year on average for the top
    # 0.1 % by income. Only property owners receive rental income so tenants are not given
    # notional rents (or S3 rent-exemption gains without owning property).
    revenus_fonciers = _calibrate_rental_income(
        np.where(is_owner, wealth_eur, 0.0),
        raked_w,
        total_eur=tables.macro_targets_2026["revenus_fonciers_meur"] * 1e6,
        top_mean_eur=tables.macro_targets_2026["revenus_fonciers_moyen_foyers_ifi_eur"],
        top_share=tables.macro_targets_2026["foyers_ifi"] / tables.n_households,
    )

    return SyntheticPanel(
        year=START_YEAR,
        n_records=n_tot,
        stratum_code=np.array(strata_codes),
        is_modelled_tail=np.array(is_tail, dtype=bool),
        weights=raked_w,
        design_weights=w_design,
        income_rank_u=u_inc,
        wealth_rank_u=u_wea,
        salaire_brut=salaire_brut,
        pension_retraite=pension_retraite,
        revenus_capital=revenus_capital,
        revenus_fonciers=revenus_fonciers,
        patrimoine_net=wealth_eur,
        valeur_terrain=raw_land,
        age_ref=age_ref,
        n_children=n_children,
        is_couple=is_couple,
        tenure=tenure,
        is_tight_zone=is_tight_zone,
        employment_status=employment_status,
        ai_exposure=ai_exposure,
        trimestres=trimestres,
        pot_capi_eur=np.zeros(n_tot, dtype=np.float64),
        obligation_reconnaissance_eur=np.zeros(n_tot, dtype=np.float64),
        validation_report=report,
    )
