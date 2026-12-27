"""Open, 100% reproducible calibration tables from DGFiP, Insee, WID & LVTShift."""

from __future__ import annotations

from france_2040.config import N_HOUSEHOLDS
from france_2040.parameters import (
    CAPITAL_INCOME_SHARE_TOP_0_1,
    CAPITAL_INCOME_TOTAL_MEUR,
    GROSS_PER_DECLARED_WAGE,
    IFI_YIELD_TARGET_MEUR,
    WAGE_SHARE_TOP_0_1,
)

from .base import CalibrationTables


class PublishedTablesAdapter:
    """Default open-data adapter (Filosofi, DGFiP IRCOM/IFI, WID, Insee, LVTShift).

    No restricted microdata (HVP/Filosofi CASD/POTE) is touched; a drop-in
    restricted adapter implementing ``CalibrationSourceAdapter`` can be plugged
    into ``build_synthetic_panel(adapter=...)`` later without pipeline changes.
    """

    def load_tables(self) -> CalibrationTables:
        return CalibrationTables(
            source_name="published_tables (DGFiP / Insee Filosofi / WID / LVTShift)",
            n_households=N_HOUSEHOLDS,
            # Household pre-tax fiscal income: median ~33,500 EUR, P90 ~67,700 EUR,
            # DGFiP P99.9 mean/threshold = 2.2 -> Pareto alpha = 2.2 / (2.2 - 1) = 1.833.
            income_lognorm_mu=10.42,
            income_lognorm_sigma=0.55,
            income_pareto_alpha=1.833,
            # Net household wealth (Insee + WID Garbinti/Piketty anchor; alpha = 1.60
            # tracked in docs/OPEN_CALIBRATION_ITEMS.md #1).
            wealth_lognorm_mu=11.65,
            wealth_lognorm_sigma=1.30,
            wealth_pareto_alpha=1.60,
            # Rank correlation calibrated so ~83% of top-1% wealth households fall
            # outside top-1% income (DGFiP Analyses n°08).
            copula_rho=0.55,
            copula_df=None,
            homeowner_share=0.575,
            hlm_tenant_share=0.170,
            private_tenant_share=0.255,
            tight_zone_share=0.34,
            macro_targets_2026={
                "menages_total": float(N_HOUSEHOLDS),
                # Earnings on tax returns: 1,017 Md EUR in 2025 (DGFiP Statistiques n°53),
                # raised to 2026. The panel and policyengine-fr work with gross pay.
                "salaires_declares_meur": 1_045_000.0,
                "salaires_bruts_meur": GROSS_PER_DECLARED_WAGE * 1_045_000.0,
                "salaires_part_top_0_1": WAGE_SHARE_TOP_0_1,
                "pensions_brutes_meur": 435_000.0,
                "sol_menages_meur": 4_221_000.0,
                # Rental income declared on income-tax returns (revenus 2023): ~30 Md EUR NET
                # taxable income (after the micro-foncier allowance or real charges, and after
                # rental deficits), DGFiP Statistiques n°32 (2025). The bridge passes it to
                # policyengine-fr as income under the real regime with no charges, so both the
                # taxable and the disposable amount equal it (review 2026-12-22).
                # IFI households declare 33,200 EUR of rental income on average (DGFiP
                # Statistiques n°45, 2026, Tableau 2, revenus 2024; the 23,200 EUR once used
                # came from a press summary).
                "revenus_fonciers_meur": 30_000.0,
                "revenus_fonciers_moyen_foyers_ifi_eur": 33_200.0,
                # Capital income in policyengine-fr's PFU base (revenus_capital): dividends,
                # interest and other RCM plus capital gains on securities declared to income
                # tax, gross. DGFiP open data, tax return boxes 2DC, 2TR, 2TS and 3VG: 60.8 Md EUR
                # in 2023, 80.7 in 2024 (partly brought forward before the CDHR), about 66 in 2025
                # (from the flat-tax revenue). 68 Md EUR, range 61-81. Life insurance, PEA and
                # regulated savings are not in this base.
                "revenus_capital_meur": CAPITAL_INCOME_TOTAL_MEUR,
                # Shares by household gross income (France Strategie 2023: the top 0.1 % of
                # foyers declare 62 % of dividends, the top 1 % 96 %; the top 0.01 % 70 % of
                # ordinary securities gains; DGFiP Analyses n°8 / Insee FPS 2025: RCM = 47 %
                # of the top 0.1 %'s declared income). Bottom 90 % gets the remaining 7 %.
                "revenus_capital_part_top_0_1": CAPITAL_INCOME_SHARE_TOP_0_1,
                "revenus_capital_part_p99_p99_9": 0.32,
                "revenus_capital_part_p90_p99": 0.11,
                # IFI 2024 (DGFiP Statistiques n°33, 2025): 186,094 foyers, 2,159 M EUR; share
                # of foyers and mean IFI paid by net taxable base (1.3-2.57 / 2.57-5 / 5-10 /
                # over 10 M EUR).
                "foyers_ifi": 186_094.0,
                "ifi_meur": IFI_YIELD_TARGET_MEUR,
                "ifi_part_foyers_1_3_2_57m": 0.740,
                "ifi_part_foyers_2_57_5m": 0.205,
                "ifi_part_foyers_5_10m": 0.044,
                "ifi_part_foyers_10m_plus": 0.0114,
                "ifi_moyen_1_3_2_57m_eur": 5_336.0,
                "ifi_moyen_2_57_5m_eur": 17_462.0,
                "ifi_moyen_5_10m_eur": 49_124.0,
                "ifi_moyen_10m_plus_eur": 168_878.0,
                "ir_net_meur": 95_000.0,
                "taxe_fonciere_meur": 31_129.0,
                "thrs_meur": 3_017.0,
                "dmto_meur": 13_765.0,
            },
        )
