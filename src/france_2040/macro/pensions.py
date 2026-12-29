"""CapiModel-aligned pension transition module (2026–2056 + 2057–2075 solvency tail)."""

from __future__ import annotations

from dataclasses import dataclass

from france_2040.config import (
    AGE_LEGAL_COST_MD_PER_YEAR_DOWN,
    AGE_LEGAL_SAVINGS_MD_PER_YEAR,
    END_YEAR,
    EQUINOXE_SAVINGS_MD,
    GDP_2026_MD,
    PENSION_INDEXATION_MD_PER_PP,
    RATE_STAR,
    REF_INFLATION,
    START_YEAR,
    TAIL_END_YEAR,
)
from france_2040.macro.age_indexation import years_added_in
from france_2040.macro.reference_path import gdp_index, interp_table, pension_ageing_cost_pct
from france_2040.parameters import (
    BENEFIT_TAX_RETURN_SHARE,
    HIGH_PENSION_TAX_RETURN_SHARE,
    SHARED_YIELD_TO_2026,
    SWEDEN_COST_FACTOR,
)

# ---------------------------------------------------------------------------------------------
# Chile-mode (pension_mode 3) calibration to CapiModel `chili_finance`, GitHub main b4ca178 (PR #78),
# simplified-view base, against ITS OWN no-reform run, so that the switch is charged only for what it
# changes. Two things are left out because they are counted elsewhere here:
# - what the State already pays towards pensions (56 Md EUR in 2027, 157 in 2056): it is in the
#   no-reform deficit;
# - the end of the 10 % pension allowance (S0_irDeduction 0): a lever of its own (ir_abattement_pensions).
# Engine result: transition debt 1,207 Md EUR at its highest (2049), 914 in 2056, repaid around 2070.
# Ratios are expressed against THIS module's diverted base. Fitted year by year to the engine's own
# flows with tools/fit_chile_transition.mjs (see docs/PENSION_TRANSITION_CALIBRATION.md). A
# different demography, return or employment assumption needs a refit.
#
# 100 % of payroll pension contributions are diverted to funded accounts from 2027; the
# engine's base is 367 Md EUR in 2027 vs this module's 452 Md EUR, hence the scope factor.
CHILE_SCOPE: float = 0.81
# CapiModel's wages grow by 0.7 % a year after inflation (2.0 %), when the ratios below were fitted
# with GDP at +1.1 %: 0.4 point less than GDP. Kept relative to GDP, so that the switch costs the same
# share of GDP on any growth and inflation path.
CONTRIBUTIONS_VS_GDP_GROWTH: float = 1.027 / 1.031
# Cost of the switch to the public accounts, against no reform (contributions lost, plus
# recognition-bond redemptions, less the run-off of PAYG pensions), as a share of diverted contributions. HLM sale
# proceeds are EXCLUDED here (they are ESA 2010 financing, lever #16, debt only).
CHILE_COST_RATIO_KNOTS: dict[int, float] = {
    2027: 0.966,
    2029: 0.971,
    2032: 0.962,
    2035: 0.952,
    2038: 0.946,
    2041: 0.940,
    2043: 0.934,
    2045: 0.916,
    2047: 0.884,
    2050: 0.810,
    2053: 0.701,
    2056: 0.565,
    2060: 0.372,
    2063: 0.238,
    2065: 0.163,
    2068: 0.083,
    2075: 0.045,
}
# The ratios above were fitted with Équinoxe 2025 savings of 17.7 Md EUR a year in this module, so that
# the switch AND Équinoxe 2025 together match CapiModel, whose run includes its own Équinoxe 2025 cuts. If
# EQUINOXE_SAVINGS_MD changes, the difference is taken off the cost of the switch and the total stays.
CHILE_FIT_EQUINOXE_MD: float = 17.7
# Levies on funded capital that repay the transition debt (30 % lambda levy on inflows,
# tauK 2.5 % of the fund, levy on fund growth above 1 %/yr), as a share of diverted
# contributions. They apply only while transition debt is outstanding. The last two stop in 2059, when
# the fund reaches what it owes to pensioners. Constant after 2064: the debt itself is then the limit.
CHILE_LEVY_RATIO_KNOTS: dict[int, float] = {
    2027: 0.025,
    2028: 0.228,
    2029: 0.530,
    2030: 0.716,
    2031: 0.808,
    2032: 0.854,
    2034: 0.888,
    2038: 0.906,
    2042: 0.900,
    2043: 0.922,
    2046: 0.911,
    2048: 0.887,
    2051: 0.819,
    2056: 0.693,
    2057: 0.686,
    2058: 0.621,
    2059: 0.306,
    2064: 0.300,
}


@dataclass(frozen=True)
class PensionYearRow:
    year: int
    payg_balance_md: float
    transition_debt_md: float
    capi_fund_md: float
    repay_fund_md: float
    hlm_financing_md: float
    abm_factor: float
    age_effect_md: float  # age-lever component of reform_effect_md (for behavioural erosion)
    tauk_sweep_md: float  # funded-capital sweep repaying transition debt (APU revenue)
    # Levies the funded accounts could pay this year (Chile mode), before the debt cap; used
    # when the transition is tax-financed, so the tax covers only the NET cost
    levy_capacity_md: float
    # Flows into the consolidated APU accounts, vs the status-quo pension system (nominal Md):
    # savings from age, indexation, Équinoxe 2025 and ABM (+ = better balance)
    reform_effect_md: float
    # Income tax and CSG lost (and means-tested benefits added) because pensions are lower.
    # A cost of the APU as a whole, not of the pension system: reform_effect_md stays gross.
    # The legal-age saving is NOT reduced here: its total, growth included, was calibrated on the
    # COR's results (docs/OPEN_CALIBRATION_ITEMS.md, item 11). AGE_EROSION_SHARE is something else:
    # the saving that moves to unemployment, sickness and minimum-income benefits.
    tax_return_md: float
    transition_cost_md: float  # diverted contributions net of PAYG phase-out (- = cost)
    state_transfer_memo_md: float  # intra-APU transfer: nets to zero, NOT in the balance


@dataclass(frozen=True)
class PensionTailSummary:
    rows: list[PensionYearRow]
    debt_2056_md: float
    capi_2056_md: float
    peak_debt_md: float
    peak_debt_year: int
    debt_free_year: int | None
    solvency_ratio_2056: float


def legal_age_savings_md(age_legal: float, progress: float = 1.0) -> float:
    """Pensions saved a year by this legal age instead of 64, 2026 euros; two years lower at most."""
    shift = max(age_legal - 64.0, -2.0)
    rate = AGE_LEGAL_SAVINGS_MD_PER_YEAR if shift >= 0 else AGE_LEGAL_COST_MD_PER_YEAR_DOWN
    return shift * rate * SHARED_YIELD_TO_2026 * progress  # yields are read in 2025 euros


def project_pension_module(
    *,
    pension_mode: int,
    age_legal: float,
    indexation_pensions_pp: float,
    hlm_cdc_annual_md: float,
    age_index_share: float = 0.0,
    real_return: float = 0.045,
    inflation: float = REF_INFLATION,
    rate_d: float = RATE_STAR,
) -> PensionTailSummary:
    """Project pension flows 2026–2075 and their effect on the consolidated public accounts.

    The module is the single source of pension flows for the debt path. Each row reports, vs
    the status-quo system: ``reform_effect_md`` (changes to pensions paid: age, indexation,
    Équinoxe 2025, Swedish ABM cuts; these move household income, hence demand) and
    ``transition_cost_md`` (contributions diverted to funded accounts outside general
    government, net of the later PAYG phase-out; no demand effect). ``transition_debt_md``
    is a memo of the pension system alone, before ``tax_return_md`` (tax lost on the pensions cut,
    deducted by the simulator): the cumulative debt of the switch alone (Équinoxe 2025 or ABM savings
    plus the funded transition cost, excluding the separate age and indexation levers), at
    ``rate_d``.

    The State's "CPI-indexed transfer" to the pension system in Chile mode is an intra-APU
    flow: it nets to zero in consolidated Maastricht accounts and is reported as a memo only
    (it previously entered the pension balance with no payer).

    Modes:
      0 = Status quo PAYG
      1 = Équinoxe 2025 balanced PAYG
      2 = Sweden NDC + 4% PPM funded pillar + ABM
      3 = Chile financed capitalisation, calibrated to CapiModel chili_finance (levies on
          funded capital repay the transition debt; see docs/PENSION_TRANSITION_CALIBRATION.md)
    Note: ``hlm_cdc_annual_md`` (#16) is strictly ESA 2010 financing (reduces gross transition
    debt / feeds bond redemptions without counting as Maastricht deficit reduction).
    """
    years = list(range(START_YEAR, TAIL_END_YEAR + 1))
    d_t = 0.0
    k_t = 0.0
    repay_fund = 0.0
    nominal_r = (1.0 + real_return) * (1.0 + inflation) - 1.0

    rows: list[PensionYearRow] = []
    for t, y in enumerate(years):
        # Nominal-GDP scaling, same convention as every other lever in the simulator, so a
        # measure held constant as a share of GDP gives no demand impulse
        i_factor = gdp_index(y)
        # PAYG demographic drift: COR June 2026 pension-system balance, the SAME table the
        # reference path uses (macro/reference_path.py), in 2026-GDP-scale Md EUR
        demo_drift_md = -pension_ageing_cost_pct(y) / 100.0 * GDP_2026_MD

        # Loi 2025-1403: 2026–2027 suspension, full age_legal ramp from 2028
        age_savings_md = legal_age_savings_md(age_legal, min(max(t - 1, 0) / 6.0, 1.0))
        if age_index_share:
            # Later years follow life expectancy (macro/age_indexation.py): what the age reached adds
            base = max(age_legal, 62.0)  # two years below current law at most, as for the savings
            reached = base + float(years_added_in(y, base, age_index_share))
            age_savings_md += legal_age_savings_md(reached) - legal_age_savings_md(base)
        index_savings_md = (
            -indexation_pensions_pp * PENSION_INDEXATION_MD_PER_PP * min(t / 4.0, 1.0)
        )

        equinoxe_ramp = min(t / 10.0, 1.0)
        equinoxe_savings_md = EQUINOXE_SAVINGS_MD * equinoxe_ramp if pension_mode in (1, 3) else 0.0
        state_transfer_memo_md = 45.0 * max(0.0, 1.0 - t / 48.0) if pension_mode == 3 else 0.0

        # Active pension contributions (~440 Md in 2026) grow a little more slowly than GDP
        contrib_base_md = 440.0 * i_factor * CONTRIBUTIONS_VS_GDP_GROWTH**t
        # Reforms act from 2027 (t >= 1), like every other lever
        capi_share = (
            0.0 if pension_mode in (0, 1) or t == 0 else (0.14 if pension_mode == 2 else 1.0)
        )
        diverted_contrib_md = (
            contrib_base_md * capi_share * (CHILE_SCOPE if pension_mode == 3 else 1.0)
        )
        # Mode-specific part (the pension-system switch itself) vs parametric levers (age,
        # indexation), which are separate levers in France 2040
        mode_effect_md = equinoxe_savings_md * i_factor
        reform_effect_md = (age_savings_md + index_savings_md) * i_factor + mode_effect_md
        tax_return_md = (
            BENEFIT_TAX_RETURN_SHARE * index_savings_md
            + HIGH_PENSION_TAX_RETURN_SHARE * equinoxe_savings_md
        ) * i_factor
        if pension_mode == 3:
            # Gross cost net of the PAYG run-off (CapiModel calibration, see above)
            fit_gap_md = (CHILE_FIT_EQUINOXE_MD - EQUINOXE_SAVINGS_MD) * equinoxe_ramp * i_factor
            transition_cost_md = (
                -interp_table(CHILE_COST_RATIO_KNOTS, y) * diverted_contrib_md + fit_gap_md
            )
            levy_capacity_md = interp_table(CHILE_LEVY_RATIO_KNOTS, y) * diverted_contrib_md
        else:
            # Sweden (4 % PPM pillar): SWEDEN_COST_FACTOR is explicitly tagged as `assumption`
            # in `france_2040.parameters` pending a detailed CapiModel calibration fit.
            transition_cost_md = -diverted_contrib_md * SWEDEN_COST_FACTOR
            levy_capacity_md = 0.0
        payg_net_flow = demo_drift_md * i_factor + reform_effect_md + transition_cost_md

        # Sweden ABM cuts indexation automatically instead of accumulating debt; the cut is a
        # reduction in pensions paid, so it belongs to the reform effect
        abm_factor = 1.0
        if pension_mode == 2 and t >= 1 and payg_net_flow < 0:
            abm_factor = max(0.92, 1.0 + payg_net_flow / max(440.0 * i_factor, 1.0))
            capped = max(payg_net_flow, -2.0 * i_factor)
            reform_effect_md += capped - payg_net_flow
            mode_effect_md += capped - payg_net_flow
            tax_return_md += BENEFIT_TAX_RETURN_SHARE * (capped - payg_net_flow)
            payg_net_flow = capped

        # Memo: cumulative debt of the pension-system SWITCH (Équinoxe 2025/ABM savings + funded
        # transition cost), excluding the separate age and indexation levers; single pocket.
        # HLM/CDC proceeds (#16) are financing (ESA 2010): they repay debt, never the deficit.
        reform_flow = mode_effect_md + transition_cost_md
        interest_d = d_t * rate_d
        net_after_int = reform_flow - interest_d
        hlm_fin = (hlm_cdc_annual_md * i_factor) if (pension_mode == 3 and 1 <= t < 20) else 0.0

        if net_after_int < 0:
            net_borrow = max(0.0, -net_after_int - hlm_fin)
            repay_added = max(0.0, hlm_fin - max(0.0, -net_after_int))
            d_t += net_borrow
            repay_fund += repay_added
        else:
            repay_added = net_after_int + hlm_fin
            repay_fund += repay_added
        repay_draw = min(d_t, repay_fund)
        d_t -= repay_draw
        repay_fund -= repay_draw

        # Funded pot growth & tauK (2.5% sweep on surplus above floor in Chile mode). The
        # sweep moves funded (private) capital into repaying transition debt, so it is APU
        # revenue with no demand effect, booked in the debt path via ``tauk_sweep_md``.
        k_growth = k_t * nominal_r
        k_t = (
            k_t
            + k_growth
            + diverted_contrib_md * (1.0 if pension_mode == 3 else SWEDEN_COST_FACTOR)
        )
        tau_k_sweep = 0.0
        if pension_mode == 3 and t >= 1 and d_t > 0.0:
            tau_k_sweep = min(d_t, levy_capacity_md, max(0.0, k_t))
            k_t -= tau_k_sweep
            d_t -= tau_k_sweep

        rows.append(
            PensionYearRow(
                year=y,
                payg_balance_md=round(payg_net_flow, 2),
                transition_debt_md=round(d_t, 2),
                capi_fund_md=round(k_t, 2),
                repay_fund_md=round(repay_fund, 2),
                hlm_financing_md=round(hlm_fin, 2),
                abm_factor=round(abm_factor, 4),
                age_effect_md=age_savings_md * i_factor,
                tauk_sweep_md=tau_k_sweep,
                levy_capacity_md=levy_capacity_md,
                reform_effect_md=reform_effect_md,
                tax_return_md=tax_return_md,
                transition_cost_md=transition_cost_md,
                state_transfer_memo_md=round(state_transfer_memo_md, 2),
            )
        )

    row_2056 = next(r for r in rows if r.year == END_YEAR)
    peak_row = max(rows, key=lambda r: r.transition_debt_md)
    debt_free_year: int | None = None
    # Permanent clearance check after peak
    peak_idx = rows.index(peak_row)
    for r in rows[peak_idx:]:
        if r.transition_debt_md < 1.0 and all(
            x.transition_debt_md < 1.0 for x in rows[rows.index(r) :]
        ):
            debt_free_year = r.year
            break
    solvency_2056 = row_2056.capi_fund_md / max(row_2056.transition_debt_md, 1.0)
    return PensionTailSummary(
        rows=rows,
        debt_2056_md=row_2056.transition_debt_md,
        capi_2056_md=row_2056.capi_fund_md,
        peak_debt_md=peak_row.transition_debt_md,
        peak_debt_year=peak_row.year,
        debt_free_year=debt_free_year,
        solvency_ratio_2056=round(solvency_2056, 3),
    )
