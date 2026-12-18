# Financing the pension transition by VAT or by CSG

When the user finances the funded-pension transition by a tax instead of borrowing, the levies on
funded capital cover the cost first. A VAT rise or a CSG rise covers the remaining **net** cost.
The two taxes now differ in five ways. Code: `src/france_2040/macro/tax_financing.py`.

## Parameters (per +1 point of rate)

| | VAT (standard 20 % rate) | CSG (all bases) | Source | Confidence |
|---|---|---|---|---|
| Yield, 2025 € | 7.5 Md€ | 17.0 Md€ | DG Trésor via budget_fr_sim_test `params.js`; FIPECO | Medium |
| Leakage (never collected) | 3 % | 3 % | EU VAT compliance gap (EC DG TAXUD); Neisser (2021). The CSG figure is valid only because the labour-supply response is booked separately, below | Medium |
| Clawback through CPI indexation (from year 2) | 20 % of yield | 0 | VAT pass-through 0.80 (Banque de France; IMF WP 15/214) gives +0.39 % CPI per point. Pensions (422 Md€) and CPI-indexed benefits are revalued, which pays back about 1.8 Md€ of 7.5. Our own estimate | **Low** |
| Long-run GDP level effect | −0.12 % | −0.24 % | budget_fr_sim_test `sigma-fiscal.md` (e_L = 0.25). Builds up over 5 years (partial adjustment) | Medium |
| Short-run demand multiplier | 0.45 | 0.45 | Same for both on purpose. Mésange gives VAT 0.32 vs CSG 0.41; Coenen et al. give the opposite order. No stable difference | — |
| Burden by decile, D1…D10 (% of disposable income) | 0.41 0.40 0.38 0.38 0.38 0.37 0.36 0.34 0.32 0.21 | 0.08 0.26 0.63 1.04 1.13 1.10 1.14 1.13 1.09 1.23 | policyengine-fr microsimulation, static | Medium |
| Validated range | ≤ 5 points | ≤ 4 points | The lever ranges | — |

**The rule.** The gross tax is set so that, after leakage and clawback, the net revenue equals the net need:
`gross = net need / (1 − leakage − clawback)`, and `points = gross / (yield per point × nominal GDP scale since 2025)`.
In the public accounts, the gross tax is booked as financing, and leakage plus clawback as behavioural erosion. The
demand impulse uses the net tax. The supply effect is added to the structural GDP level.

## Worked example (100 Md€ net need each year, GDP scale 1)

| | Year 1 | Year 2 |
|---|---|---|
| VAT gross | 100 / 0.97 = 103.1 Md€ | 100 / (1 − 0.03 − 0.20) = 129.9 Md€ |
| VAT points | 103.1 / 7.5 = 13.7 | 129.9 / 7.5 = 17.3 |
| VAT supply effect | −0.12 × 13.7 / 5 = −0.33 % of GDP | −0.33 + (−0.12 × 17.3 + 0.33) / 5 = −0.68 % |
| CSG gross | 103.1 Md€ | 103.1 Md€ |
| CSG points | 103.1 / 17 = 6.1 | 6.1 |
| CSG supply effect | −0.24 × 6.1 / 5 = −0.29 % | −0.29 + (−1.46 + 0.29) / 5 = −0.52 % |

Per **gross** euro raised, the long-run supply cost is similar: VAT −0.016 % of GDP per Md€, CSG −0.014 %. Per **net**
euro VAT costs more from year 2, because the clawback means about 26 % more gross revenue (and points) for the same
net need. The largest difference is **who pays**: VAT is regressive and reaches pensioners, while CSG spares the bottom
two deciles.

Timing details:
- The clawback starts in the second **consecutive** year the tax is in force, and restarts after a gap.
- The supply cost adjusts by 1/5 of the gap each year. It therefore peaks a year or two after the rate (2029 rather
  than 2027) and fades as the rate falls.
- The tax is fixed in euros. The GDP loss reaches the public accounts through the automatic stabilisers, not by
  shrinking the tax base.
- The 2040 tier breakdown reports the tax **net** of leakage and clawback, so the tiers add up to the balance. The
  gross figure is in the Atlas tax panel.

## Results (full package, prudent floor, AI = 0, Commission reference)

> Since 2026-12-18 the flagship package `paquet_complet_2040` uses Équinoxe (pension_mode 1). The figures in this section are for the Chile switch, now the preset `paquet_complet_variante_chili`.

Pension calibration: CapiModel with the double-count fix (see PENSION_TRANSITION_CALIBRATION.md).

| Financing | Balance 2056 | Debt 2056 | Rate rise 2027 / 2030 / 2040 / 2056 |
|---|---|---|---|
| Borrowing | −5.9 % | 117 % | — |
| VAT | +0.2 % | 47 % | 51.4 / 15.5 / 3.5 / **23.4** points |
| CSG | +0.5 % | 43 % | 22.7 / 5.4 / 1.2 / **8.2** points |

The second rise in the mid-2050s comes from the levies on funded capital: they fall to about 30 % of diverted
contributions from 2053, while the transition cost is still about 75 %.

## Limits, to read before quoting these numbers

- **The rates in the first years, and again from 2053, are far outside any observed range.** About 51 VAT points or
  23 CSG points in 2027.
  Leakage that rises with the rate, cross-border shopping and evasion at such rates are not modelled. The Atlas flags
  every year beyond the validated range. In practice a tax-financed switch would need to be phased in, or combined
  with borrowing.
- The VAT clawback is our own Low-confidence estimate. It also ignores SMIC indexation.
- The decile burdens are static: no behaviour, and for VAT no indexation offset. They overstate what pensioners and
  benefit recipients pay under VAT.
- The household microsimulation shown elsewhere in the Atlas is for the borrowing case.
- The existing tax-cut financing levers still use the older yields (VAT 5.6, CSG 11.2 Md€ per point). These are
  aligned in the parameter-catalogue PR.

Still needed:
- VAT incidence by worker, retiree and capital owner;
- a French estimate of the VAT vs CSG multiplier gap;
- sourced CPI-indexed spending shares;
- leakage that rises with the rate.
