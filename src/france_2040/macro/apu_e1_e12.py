"""Public accounts year by year, 2026–2056: balance, interest, debt, and where lenders stop.

Same debt equations and same timing as ``budget_fr_sim_test`` (E9 to E11), so that both give the same
path without reform: this year's interest is the average rate times last year's debt, and the average
rate moves towards the rate on new borrowing as old debt falls due and new debt is added."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from france_2040.config import (
    AVERAGE_RATE_2025,
    DEBT_2024_MD,
    DEBT_2025_MD,
    DEBT_INERTIA_M,
    DEMAND_PERSISTENCE_LAMBDA,
    END_YEAR,
    EPS_DEMAND,
    EPS_OFFRE,
    GDP_2025_MD,
    RATE_STAR,
    START_YEAR,
)
from france_2040.macro.reference_path import (
    DEFAULT_REFERENCE_VARIANT,
    gdp_path_md,
    reference_primary_path,
)
from france_2040.macro.risk_premium import (
    DEFAULT_RISK_PREMIUM,
    EMPIRICAL_DEBT_RANGE_MAX,
    RATE_CEILING,
    RESTRUCTURING_DEBT_PCT,
    RESTRUCTURING_RATE_PCT,
    can_be_credited,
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
    # Risk premium on new borrowing this year (bp, from debt at the end of last year) and whether debt
    # at the end of THIS year is beyond the estimation range (so the flag leads by one year)
    risk_premium_bp: float = 0.0
    debt_beyond_empirical_range: bool = False


@dataclass(frozen=True)
class Restructuring:
    """First year when no lender is assumed any more. Later years have no meaning."""

    year: int
    cause: Literal["dette", "taux"]  # debt above 250 % of GDP, or new borrowing at 14.5 %
    debt_pct_gdp: float
    rate_pct: float


def find_restructuring(rows: list[YearlyApuRow]) -> Restructuring | None:
    for r in rows:
        by_debt = r.debt_pct_gdp > RESTRUCTURING_DEBT_PCT
        rate_pct = 100.0 * r.i_new
        if by_debt or rate_pct >= RESTRUCTURING_RATE_PCT - 1e-9:
            cause = "dette" if by_debt else "taux"
            return Restructuring(r.year, cause, r.debt_pct_gdp, round(rate_pct, 3))
    return None


def issuance_rate(
    debt_ratio_prev: float,
    preset: str = DEFAULT_RISK_PREMIUM,
    *,
    credited: bool = False,
    base_rate: float = RATE_STAR,
) -> float:
    """Rate on new borrowing: the base rate plus the risk premium (macro/risk_premium.py)."""
    premium = risk_premium(debt_ratio_prev, preset, credited=credited)
    return min(RATE_CEILING, max(0.0, base_rate + premium))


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
    credible: bool = False,
    base_rate: float = RATE_STAR,
    eps_supply_by_year: Sequence[float] | None = None,
    eps_demand_by_year: Sequence[float] | None = None,
) -> list[YearlyApuRow]:
    """Run consolidated 3-bloc APU E1–E12 over 2026–2056.

    ``non_demand_balance_by_year_md``: discretionary balance effects that do not move demand
    (e.g. pension contributions diverted to funded accounts); counted in the balance, in debt
    and in the ex-ante cause, but not in the demand impulse.
    ``debt_only_financing_by_year_md``: ESA 2010 financial transactions (asset-sale proceeds)
    that reduce gross debt without changing the Maastricht balance.
    ``eps_supply_by_year`` and ``eps_demand_by_year``: balance gained per euro of GDP, when the household
    simulation gives them; otherwise the shared constants.
    ``credible``: the package lowers debt enough to pay a smaller premium (macro/risk_premium.py).
    """
    n = len(ex_ante_by_year_md)
    validate_preset(risk_premium_preset)
    ref_primary_ratios = reference_primary_path(reference_variant)
    non_demand = non_demand_balance_by_year_md or [0.0] * n
    debt_only = debt_only_financing_by_year_md or [0.0] * n
    years = list(range(START_YEAR, END_YEAR + 1))
    yb_path = gdp_path_md()
    debt, debt_before = DEBT_2025_MD, DEBT_2024_MD  # end of last year, and of the year before
    debt_ratio = DEBT_2025_MD / GDP_2025_MD
    debt_ratio_before: float | None = None
    i_avg = AVERAGE_RATE_2025
    s_demand = 0.0
    rows: list[YearlyApuRow] = []

    for idx, y in enumerate(years):
        yb = yb_path[idx]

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
        eps_demand = EPS_DEMAND if eps_demand_by_year is None else eps_demand_by_year[idx]
        eps_supply = EPS_OFFRE if eps_supply_by_year is None else eps_supply_by_year[idx]
        stab_demand = eps_demand * (yd_pct / 100.0) * yb
        stab_supply = eps_supply * (ys_pct / 100.0) * yb

        # E8: sourced reference primary balance (macro/reference_path.py) + measures + stabilisers
        ref_primary_ratio = ref_primary_ratios[idx]
        ref_primary = ref_primary_ratio * yb
        ex_ante = ex_ante_by_year_md[idx]
        fin = financement_by_year_md[idx]
        behav = behav_by_year_md[idx]
        nd = non_demand[idx]
        primary = ref_primary + ex_ante + fin + nd + behav + stab_demand + stab_supply

        # E9-E11: rate on new borrowing, average rate, interest, debt
        credited = credible and can_be_credited(debt_ratio, debt_ratio_before)
        i_new = issuance_rate(
            debt_ratio, risk_premium_preset, credited=credited, base_rate=base_rate
        )
        phi = min(1.0, 1.0 / DEBT_INERTIA_M + max(0.0, debt - debt_before) / max(debt, 1.0))
        i_avg = (1.0 - phi) * i_avg + phi * i_new
        interest = i_avg * debt
        maastricht_bal = primary - interest
        debt_next = debt + interest - primary - debt_only[idx]
        # Gross debt cannot go below zero; any further surplus is reported, not netted
        surplus_beyond_zero = max(0.0, -debt_next)
        debt_before, debt = debt, max(0.0, debt_next)
        debt_ratio_before, debt_ratio = debt_ratio, debt / max(gdp, 1.0)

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
                risk_premium_bp=round(10_000.0 * (i_new - base_rate), 1),
                debt_beyond_empirical_range=debt_ratio > EMPIRICAL_DEBT_RANGE_MAX,
            )
        )
    return rows
