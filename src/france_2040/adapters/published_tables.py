"""Open, 100% reproducible calibration tables from DGFiP, Insee, WID & LVTShift."""

from __future__ import annotations

from france_2040.config import N_HOUSEHOLDS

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
                "salaires_declares_meur": 1_045_000.0,
                "pensions_brutes_meur": 435_000.0,
                "sol_menages_meur": 4_221_000.0,
                # Rental income declared on income-tax returns (revenus 2023), DGFiP statistics
                # as reported by Moneyvox (Apr. 2024): ~30 Md EUR. IFI households declare
                # 23,200 EUR of rental income on average, other households 500 EUR (DGFiP,
                # IFI 2024, via Moneyvox). Secondary sources: to verify against DGFiP tables.
                # Likely NET of charges; the bridge passes it to policyengine-fr as gross rents
                # with no charges, so disposable income gets the net amount, but small
                # landlords (micro-foncier) also get the 30 % allowance: their income tax is
                # slightly understated (review 2026-12-21).
                "revenus_fonciers_meur": 30_000.0,
                "revenus_fonciers_moyen_foyers_ifi_eur": 23_200.0,
                "foyers_ifi": 186_000.0,
                "ir_net_meur": 95_000.0,
                "taxe_fonciere_meur": 31_129.0,
                "thrs_meur": 3_017.0,
                "dmto_meur": 13_765.0,
            },
        )
