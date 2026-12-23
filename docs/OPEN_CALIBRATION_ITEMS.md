# Open Calibration Items (Tracked Audit Checklist)

Items carried over from `weekend-review/france-2040/review_notes_round2.md` §I for independent primary-source verification prior to formal campaign publication:

1. **WID / GGP top-wealth shares:** Replace placeholder wealth Pareto `alpha = 1.60` with verified French top 1% / 0.1% wealth shares from WID / Garbinti–Goupille-Lebret–Piketty series.
2. **DGFiP *Analyses* n°08 xlsx overlap:** Extract exact joint income × real-estate wealth quantiles from DGFiP *Analyses* n°08 (`revenus 2022`) to tighten the copula `rho` and `t`-tail degrees of freedom.
3. **Bozio–Wasmer (Oct 2024) & CAE *Focus* (June 2026) elasticities:** Pin exact skill-specific labour-cost elasticities for employer contribution cuts (#8) and RGDU slope reshaping (#12). Since 2026-12-22 lever #12 is a linear relief to 2.5 SMIC with the SMIC rate cut by 4.05 points (static cost ~2.1 Md€, `macro/rgdu_cost.py`); its supply-side effect was recalibrated the same day from the Bozio-Wasmer central scenario (+9,460 FTE; +2.7–5.5 Md€ wage bill of uncertain size): `RGDU_SUPPLY_GDP_PCT_AT_FULL_INTENSITY` = 0.10 % of GDP (range 0.03–0.20), no reallocation or AI-capture effect. Still open: a proper skill-specific elasticity model, and the shape across intensities (at low intensity the SMIC rate cut comes before the mid-scale gains).
4. **Fertility elasticities (#2):** Extract empirical child-benefit TFR elasticities (Laroque & Salanié, Milligan, Lalive & Zweimüller, Raute) before adding the post-2048 fertility channel planned in the specification (not implemented).
5. **France-specific LVT capitalisation rate:** Expand empirical evidence beyond Palmon & Smith (1998) for the `60%–100%` capitalisation sensitivity band.
6. **ARE 2026 decree citations:** Reconcile exact statutory instrument numbers for the 2026 Unédic convention / *rupture conventionnelle* cap.
7. **Insee national-accounts classification of OPH:** Confirm ESA 2010 general-government perimeter status for OPH social-housing asset sales (#16).
9. **AI capture rate (2026-12-23):** no source identifies the starting value, the cap or the lever weights (`docs/AI_CAPTURE.md`). The unemployment-insurance weight moved to employment protection, which has the better evidence. Open: let readers vary the starting value (deferred by Patrick); catalogue the frontier AI path (0.10 / 0.30 / 0.65 points a year).
10. **Growth effects of the reforms (2026-12-23):** the Tier-2 coefficients in `simulator.py` (`supply_channels`) have no documented derivation and are not in the parameter catalogue. In the full package they add about 4 % of GDP in 2040 (central band), more than AI. Proposed route:
    - labour taxes and unemployment insurance: labour-supply responses from policyengine-fr (hours and participation, about 0.25 in total), turned into GDP with the approved method of budget_fr_sim_test (`docs/sigma-fiscal.md`), **including the growth cost of VAT and CSG rises**, which the model ignores today;
    - retirement age: DG Trésor simulations for the COR (0.50 % of GDP per year, range 0.30–0.70);
    - corporate and production taxes: 0.20 here against 0.04 in budget_fr_sim_test, an evidence review is under way;
    - housing permits, energy and immigration: no equivalent in the linked models, literature values needed.
    Also uncatalogued: the output responses of the balance (0.44 / 0.60), the demand multiplier (0.45) and its persistence (0.70), growth (1.1 %), the rent-recapture factor (0.08) and the land constants.
