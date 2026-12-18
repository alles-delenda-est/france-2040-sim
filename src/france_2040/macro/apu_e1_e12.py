"""3-bloc Maastricht APU E1–E12 loop (M = 8.45y, β = 3 bp/pt, exact cause decomposition)."""

from __future__ import annotations

from dataclasses import dataclass

from france_2040.config import (
    DEBT_2026_MD,
    DEBT_INERTIA_M,
    DEMAND_PERSISTENCE_LAMBDA,
    END_YEAR,
    EPS_DEMAND,
    EPS_OFFRE,
    GDP_2026_MD,
    INTEREST_2026_MD,
    RATE_STAR,
    REF_INFLATION,
    REF_REAL_GROWTH,
    SPREAD_DEBT_RATIO_REF,
    START_YEAR,
)
from france_2040.macro.reference_path import (
    DEFAULT_REFERENCE_VARIANT,
    reference_primary_path,
)
from france_2040.macro.risk_premium import (
    DEFAULT_RISK_PREMIUM,
    EMPIRICAL_DEBT_RANGE_MAX,
    RATE_CEILING,
    risk_premium,
    validate_preset,
)


@dataclass(frozen=True)
class YearlyApuRow:
    year: int
    yb_md: float
    gdp_md: float
    yd_pct: float
    ys_pct: float
    ai_tfp_level_pct: float
    ex_ante_md: float
    financement_md: float
    behav_md: float
    non_demand_md: float
    stab_demand_md: float
    stab_supply_md: float
    primary_balance_md: float
    interest_md: float
    maastricht_balance_md: float
    maastricht_balance_pct_gdp: float
    debt_md: float
    debt_pct_gdp: float
    i_new: float
    i_avg: float
    central_balance_md: float
    asso_balance_md: float
    local_balance_md: float
    cause_ex_ante_vs_ref_md: float
    cause_behav_vs_ref_md: float
    cause_demand_vs_ref_md: float
    cause_supply_vs_ref_md: float
    cause_interest_vs_ref_md: float
    primary_balance_pct_gdp: float
    interest_pct_gdp: float
    reference_primary_pct_gdp: float
    # Surplus left over once gross debt reaches zero (debt is floored at zero, not negative)
    surplus_beyond_zero_debt_md: float
    # Risk premium on new issuance this year (bp, from start-of-year debt) and whether END-of-year
    # debt is beyond the estimation range (so the flag leads the premium by one year)
    risk_premium_bp: float = 0.0
    debt_beyond_empirical_range: bool = False


def issuance_rate(
    debt_ratio_prev: float,
    debt_ratio_ref: float = SPREAD_DEBT_RATIO_REF,
    preset: str = DEFAULT_RISK_PREMIUM,
) -> float:
    """Rate on new issuance: RATE_STAR plus the preset's risk premium (macro/risk_premium.py)."""
    premium = risk_premium(debt_ratio_prev, debt_ratio_ref, preset)
    return min(RATE_CEILING, max(0.0, RATE_STAR + premium))


def project_apu_e1_e12(
    *,
    ex_ante_by_year_md: list[float],
    financement_by_year_md: list[float],
    behav_by_year_md: list[float],
    ys_structural_pct_by_year: list[float],
    ai_level_pct_by_year: list[float],
    contractionary_impulse_by_year_md: list[float],
    non_demand_balance_by_year_md: list[float] | None = None,
    debt_only_financing_by_year_md: list[float] | None = None,
    reference_rows: list[YearlyApuRow] | None = None,
    reference_variant: str = DEFAULT_REFERENCE_VARIANT,
    risk_premium_preset: str = DEFAULT_RISK_PREMIUM,
) -> list[YearlyApuRow]:
    """Run consolidated 3-bloc APU E1–E12 over 2026–2056.

    ``non_demand_balance_by_year_md``: discretionary balance effects that do not move demand
    (e.g. pension contributions diverted to funded accounts); counted in the balance, in debt
    and in the ex-ante cause, but not in the demand impulse.
    ``debt_only_financing_by_year_md``: ESA 2010 financial transactions (asset-sale proceeds)
    that reduce gross debt without changing the Maastricht balance.
    """
    n = len(ex_ante_by_year_md)
    validate_preset(risk_premium_preset)
    ref_primary_ratios = reference_primary_path(reference_variant)
    non_demand = non_demand_balance_by_year_md or [0.0] * n
    debt_only = debt_only_financing_by_year_md or [0.0] * n
    years = list(range(START_YEAR, END_YEAR + 1))
    yb = GDP_2026_MD
    debt = DEBT_2026_MD
    i_avg = INTEREST_2026_MD / DEBT_2026_MD  # 2026 effective rate on the stock (~2.3 %)
    s_demand = 0.0
    rows: list[YearlyApuRow] = []

    for idx, y in enumerate(years):
        if idx > 0:
            yb = yb * (1.0 + REF_REAL_GROWTH + REF_INFLATION)

        # E4: fading demand level effect. Input convention: positive = contractionary
        # (a deficit cut), so a positive impulse LOWERS output (yd_pct < 0).
        s_demand = (
            DEMAND_PERSISTENCE_LAMBDA * s_demand + contractionary_impulse_by_year_md[idx] / yb
        )
        yd_pct = -100.0 * s_demand

        # E5 + E6: permanent supply + saturating AI TFP level shift
        ys_pct = ys_structural_pct_by_year[idx] + ai_level_pct_by_year[idx]
        gdp = yb * (1.0 + (yd_pct + ys_pct) / 100.0)

        # E7 (D13): distinct cyclical vs structural fiscal elasticities
        stab_demand = EPS_DEMAND * (yd_pct / 100.0) * yb
        stab_supply = EPS_OFFRE * (ys_pct / 100.0) * yb

        # E8: sourced reference primary balance (macro/reference_path.py) + measures + stabilisers
        ref_primary_ratio = ref_primary_ratios[idx]
        ref_primary = ref_primary_ratio * yb
        ex_ante = ex_ante_by_year_md[idx]
        fin = financement_by_year_md[idx]
        behav = behav_by_year_md[idx]
        nd = non_demand[idx]
        primary = ref_primary + ex_ante + fin + nd + behav + stab_demand + stab_supply

        # E9-E11: debt inertia & endogenous interest rate
        debt_ratio_prev = debt / max(gdp, 1.0)
        i_new = issuance_rate(debt_ratio_prev, preset=risk_premium_preset)
        interest = i_avg * debt
        maastricht_bal = primary - interest
        debt_next = debt + interest - primary - debt_only[idx]
        # Gross debt cannot go below zero; any further surplus is reported, not netted
        surplus_beyond_zero = max(0.0, -debt_next)
        debt_next = max(0.0, debt_next)
        delta_d = max(0.0, debt_next - debt)
        phi = min(1.0, (1.0 / DEBT_INERTIA_M) + delta_d / max(debt, 1.0))
        i_avg = (1.0 - phi) * i_avg + phi * i_new
        debt = debt_next

        # 3-bloc split (State/ODAC ~76%, ASSO ~12%, Local ~12% baseline deficit share)
        central_bal = 0.78 * maastricht_bal
        asso_bal = 0.14 * maastricht_bal
        local_bal = maastricht_bal - central_bal - asso_bal

        if reference_rows is not None:
            ref_r = reference_rows[idx]
            c_ex = (ex_ante + fin + nd) - (
                ref_r.ex_ante_md + ref_r.financement_md + ref_r.non_demand_md
            )
            c_beh = behav - ref_r.behav_md
            c_dem = stab_demand - ref_r.stab_demand_md
            c_sup = stab_supply - ref_r.stab_supply_md
            c_int = -(interest - ref_r.interest_md)
        else:
            c_ex = c_beh = c_dem = c_sup = c_int = 0.0

        rows.append(
            YearlyApuRow(
                year=y,
                yb_md=round(yb, 2),
                gdp_md=round(gdp, 2),
                yd_pct=round(yd_pct, 4),
                ys_pct=round(ys_pct, 4),
                ai_tfp_level_pct=round(ai_level_pct_by_year[idx], 4),
                ex_ante_md=round(ex_ante, 3),
                financement_md=round(fin, 3),
                behav_md=round(behav, 3),
                non_demand_md=round(nd, 3),
                stab_demand_md=round(stab_demand, 3),
                stab_supply_md=round(stab_supply, 3),
                primary_balance_md=round(primary, 3),
                interest_md=round(interest, 3),
                maastricht_balance_md=round(maastricht_bal, 3),
                maastricht_balance_pct_gdp=round(100.0 * maastricht_bal / gdp, 3),
                debt_md=round(debt, 2),
                debt_pct_gdp=round(100.0 * debt / gdp, 2),
                i_new=round(i_new, 5),
                i_avg=round(i_avg, 5),
                central_balance_md=round(central_bal, 3),
                asso_balance_md=round(asso_bal, 3),
                local_balance_md=round(local_bal, 3),
                cause_ex_ante_vs_ref_md=round(c_ex, 3),
                cause_behav_vs_ref_md=round(c_beh, 3),
                cause_demand_vs_ref_md=round(c_dem, 3),
                cause_supply_vs_ref_md=round(c_sup, 3),
                cause_interest_vs_ref_md=round(c_int, 3),
                primary_balance_pct_gdp=round(100.0 * primary / gdp, 3),
                interest_pct_gdp=round(100.0 * interest / gdp, 3),
                reference_primary_pct_gdp=round(100.0 * ref_primary_ratio, 3),
                surplus_beyond_zero_debt_md=round(surplus_beyond_zero, 3),
                risk_premium_bp=round(10_000.0 * (i_new - RATE_STAR), 1),
                debt_beyond_empirical_range=debt / max(gdp, 1.0) > EMPIRICAL_DEBT_RANGE_MAX,
            )
        )
    return rows
