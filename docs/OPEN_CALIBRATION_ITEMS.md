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
10. **Growth effects of the reforms (values set 2026-12-23, [GROWTH_EFFECTS](GROWTH_EFFECTS.md)).** Remaining:
    - **Patrick to decide** the housing value (0.40 at full intensity) and how many extra homes a year full intensity means. Energy and industrial permits (0.10) and skilled immigration (0.20): confirmed on 2026-12-24;
    - **Patrick to confirm** the income-tax avoidance share, 11 % instead of 20 % (no published package uses it);
    - the growth gain of a later legal age starts in 2027, one year before the reform and its savings (older than this change);
    - corporate and production taxes share one coefficient; the evidence review recommends two;
    - whether the reference already contains the CVAE phase-out (then lever #23 would count it twice);
    - labour taxes: compare with policyengine-fr's labour-supply responses (hours and participation, about 0.25 in total);
    - no growth effect for the land tax, the pension allowance, the flat tax on capital income or spending cuts.
    Also uncatalogued: the output responses of the balance (0.436 / 0.60), the demand multiplier (0.45) and its persistence (0.70), growth (1.1 %), the rent-recapture factor (0.08) and the land constants.
11. **Benefit savings net of the tax they lose (fixed 2026-12-23, values confirmed 2026-12-24):** 21 % in general (pension indexation, unemployment insurance, Swedish automatic cuts) and 32 % for Équinoxe, from IPP Note 129. They replace 20 % and 38 %. Each 5 points on Équinoxe is about 1 Md€ a year ([HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md)). Remaining:
    - 21.3, 25.5 and 31.6 % were read from the bars of figure 1 in IPP Note 129; the published net yields (6.6 Md€ gross, 5.2 net) confirm the first. The exact figures are worth asking IPP for;
    - 32 % is IPP's figure for everyone above 3,000 € a month. Between 48 and 79 % of the Équinoxe cut falls above 4,000 €, depending on the source, where tax is higher, so 32 % may be a little low;
    - the household panel holds too many pensions above 4,000 € a month (119 Md€ against 49 to 70 in CapiModel), so the split of the Équinoxe cuts between the top two tenths is uncertain;
    - **unemployment insurance:** policyengine-fr measures a return of about 35 %, not 21 % (about 0.8 Md€ a year in the flagship);
    - **legal age:** pensions not paid also lose tax (about 2.6 Md€ a year in the flagship at 21 %). Not deducted: budget_fr_sim_test calibrated the total effect, growth included, on the COR (+0.35 % of GDP per year of age, COR +0.3 to +0.6). In the very pessimistic case, which has no growth gain, the taxes on the extra wages are left out too;
    - demand uses the legal-age saving before its 20 % spill-over to other benefits, and the tier breakdown omits the small land-value recapture (0.11 Md€): both older than this change;
    - `transition_debt_md` (memo of the pension system alone) still uses gross savings, as CapiModel does;
12. **VAT and CSG net of what they lose (fixed 2026-12-24):** VAT loses 3 % to fraud and 20 % through indexed pensions and benefits, CSG 1.2 % to avoidance, for the levers and for the taxes that finance tax cuts, as already for the Chile transition ([TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md)). Remaining:
    - household table: since 2026-12-24 it charges households 75.8 % of the yield (65.1 / 85.9, the yield being net of the VAT paid by public bodies) and gives back the indexed pensions and benefits. Left out: the tax on those higher pensions, and the minimum wage, which also follows prices;
    - the "effort by tenth" of the Chile transition panel uses the VAT incidence table as published, not scaled to the budget yield as in the household table. On the panel it adds up to about 59 % of the yield, against 75.8 %: that panel may understate the effort by about a fifth. To be checked;
    - income-tax thresholds follow prices too: about 4 % of the VAT yield if wages do not follow (IPP), not deducted. The tax recovered on higher pensions is not added either; the two roughly cancel out;
    - 1.2 % for CSG instead of 3 % (confirmed by Patrick on 2026-12-24): it leaves out the lost work, already counted in growth. Same rule as in `budget_fr_sim_test`. The true value may be lower, even 0 in the prudent band and the very pessimistic case;
    - an income-tax cut financed by VAT or CSG is over-financed by 11 %: the avoidance it removes is not netted from its cost. No published package does this.
