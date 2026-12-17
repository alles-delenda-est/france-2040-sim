"""CapiModel-aligned pension transition module (2026–2056 + 2057–2075 solvency tail)."""

from __future__ import annotations

from dataclasses import dataclass

from france_2040.config import END_YEAR, START_YEAR, TAIL_END_YEAR


@dataclass(frozen=True)
class PensionYearRow:
    year: int
    payg_balance_md: float
    transition_debt_md: float
    capi_fund_md: float
    repay_fund_md: float
    hlm_financing_md: float
    abm_factor: float


@dataclass(frozen=True)
class PensionTailSummary:
    rows: list[PensionYearRow]
    debt_2056_md: float
    capi_2056_md: float
    peak_debt_md: float
    peak_debt_year: int
    debt_free_year: int | None
    solvency_ratio_2056: float


def project_pension_module(
    *,
    pension_mode: int,
    age_legal: float,
    indexation_pensions_pp: float,
    hlm_cdc_annual_md: float,
    real_return: float = 0.045,
    inflation: float = 0.020,
    rate_d: float = 0.0438,
) -> PensionTailSummary:
    """Project pension flows 2026–2075 with single-pocket conservation & CPI-indexed transfers.

    Modes:
      0 = Status quo PAYG
      1 = Équinoxe balanced PAYG
      2 = Sweden NDC + 4% PPM funded pillar + ABM
      3 = Chile financed capitalisation (recognition bonds + single-pocket repayFund + tauK=2.5%)
    Note: ``hlm_cdc_annual_md`` (#16) is strictly ESA 2010 financing (reduces gross transition
    debt / feeds bond redemptions without counting as Maastricht deficit reduction).
    """
    years = list(range(START_YEAR, TAIL_END_YEAR + 1))
    d_t = 0.0
    k_t = 0.0
    repay_fund = 0.0
    nominal_r = (1.0 + real_return) * (1.0 + inflation) - 1.0

    # Baseline COR 2026 PAYG structural drift (% of 2026 pensions ~435 Md EUR)
    rows: list[PensionYearRow] = []
    for t, y in enumerate(years):
        i_factor = (1.0 + inflation) ** t
        # Demographic dependency drift peaking around 2050–2065
        demo_drift_md = -12.0 * min(t / 12.0, 1.0) - 22.0 * max(0.0, min((t - 8) / 25.0, 1.0))

        # Loi 2025-1403: 2026–2027 suspension, full age_legal ramp from 2028
        age_shift = max(age_legal - 64.0, -2.0)
        age_savings_md = (age_shift * 9.5 * min(max(t - 1, 0) / 6.0, 1.0)) if t >= 2 else 0.0
        index_savings_md = -indexation_pensions_pp * 8.2 * min(t / 4.0, 1.0)

        equinoxe_savings_md = (26.0 * min(t / 10.0, 1.0)) if pension_mode in (1, 3) else 0.0
        cpi_transfer_md = 45.0 * max(0.0, 1.0 - t / 48.0) if pension_mode == 3 else 0.0

        # Active pension contributions (~440 Md in 2026 growing with nominal wages)
        contrib_base_md = 440.0 * ((1.0 + inflation + 0.007) ** t)
        capi_share = (
            0.0
            if pension_mode in (0, 1)
            else (0.14 if pension_mode == 2 else min(1.0, 0.08 + 0.92 * min(t / 35.0, 1.0)))
        )
        diverted_contrib_md = contrib_base_md * capi_share * (0.28 if pension_mode == 3 else 1.0)

        # Single-pocket PAYG net flow (CPI-indexed transfers + cohort phaseout in Chile mode)
        payg_phaseout_relief = (
            diverted_contrib_md * 0.45 * min(1.0, max(0.0, (t - 15) / 28.0))
            if pension_mode == 3
            else 0.0
        )
        payg_net_flow = (
            demo_drift_md * i_factor
            + (age_savings_md + index_savings_md + equinoxe_savings_md + cpi_transfer_md) * i_factor
            - diverted_contrib_md * 0.45
            + payg_phaseout_relief
        )

        # Sweden ABM cuts indexation automatically instead of accumulating debt
        abm_factor = 1.0
        if pension_mode == 2 and payg_net_flow < 0:
            abm_factor = max(0.92, 1.0 + payg_net_flow / max(440.0 * i_factor, 1.0))
            payg_net_flow = max(payg_net_flow, -2.0 * i_factor)

        # Single-pocket conservation (CapiModel PR #69): repay_fund receives ONLY residual surplus
        interest_d = d_t * rate_d
        net_after_int = payg_net_flow - interest_d
        hlm_fin = (hlm_cdc_annual_md * i_factor) if (pension_mode == 3 and t < 20) else 0.0

        if net_after_int < 0:
            # Any HLM/CDC proceeds offset gross borrowing without double-counting PAYG surplus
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

        # Funded pot growth & tauK (2.5% sweep on surplus above floor in Chile mode)
        k_growth = k_t * nominal_r
        k_t = k_t + k_growth + diverted_contrib_md * 0.45
        if pension_mode == 3 and k_t > 200.0 * i_factor and d_t > 0.0:
            tau_k_sweep = min(d_t, 0.025 * max(0.0, k_t - 200.0 * i_factor), max(0.0, k_growth))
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
