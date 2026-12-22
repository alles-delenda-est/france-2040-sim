# Open Calibration Items (Tracked Audit Checklist)

Items carried over from `weekend-review/france-2040/review_notes_round2.md` §I for independent primary-source verification prior to formal campaign publication:

1. **WID / GGP top-wealth shares:** Replace placeholder wealth Pareto `alpha = 1.60` with verified French top 1% / 0.1% wealth shares from WID / Garbinti–Goupille-Lebret–Piketty series.
2. **DGFiP *Analyses* n°08 xlsx overlap:** Extract exact joint income × real-estate wealth quantiles from DGFiP *Analyses* n°08 (`revenus 2022`) to tighten the copula `rho` and `t`-tail degrees of freedom.
3. **Bozio–Wasmer (Oct 2024) & CAE *Focus* (June 2026) elasticities:** Pin exact skill-specific labour-cost elasticities for employer contribution cuts (#8) and RGDU slope reshaping (#12). Since 2026-12-22 lever #12 is a linear relief to 2.5 SMIC with the SMIC rate cut by 4.05 points (static cost ~2.1 Md€, `macro/rgdu_cost.py`); its supply-side coefficients in `simulator.py` (0.35 % of GDP labour wedge, 0.35 reallocation, AI-path input) were set for the previous, ~32 Md€ flattening and must be recalibrated: the SMIC rate cut lowers low-wage employment, the flatter slope helps wage progression.
4. **Fertility elasticities (#2):** Extract empirical child-benefit TFR elasticities (Laroque & Salanié, Milligan, Lalive & Zweimüller, Raute) before activating the optional post-2048 demographic fertility channel by default.
5. **France-specific LVT capitalisation rate:** Expand empirical evidence beyond Palmon & Smith (1998) for the `60%–100%` capitalisation sensitivity band.
6. **ARE 2026 decree citations:** Reconcile exact statutory instrument numbers for the 2026 Unédic convention / *rupture conventionnelle* cap.
7. **Insee national-accounts classification of OPH:** Confirm ESA 2010 general-government perimeter status for OPH social-housing asset sales (#16).
