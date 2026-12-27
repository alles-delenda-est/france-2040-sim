# What a VAT or CSG rise really brings in

This note covers every use of the two taxes: the VAT and CSG levers, the VAT or CSG that finances a tax cut, and the tax that
finances the Chile transition. Since 2026-12-24 all three follow the same rule (next section). Before, only the last one did, so a point
of VAT was worth more as a lever than as financing.

## The rule for the levers and for tax cuts

| Per point | VAT | CSG |
|---|---|---|
| Yield | 7.50 Md€ | 17.00 Md€ |
| Lost to fraud (VAT, 3 %) or avoidance (CSG, 0.3 %) | −0.23 | −0.05 |
| Paid back through indexed pensions and benefits (20 %), from the next year | −1.50 | 0 |
| **Net, full effect** | **5.78** | **16.95** |

**Full package, 2026 euros a year, to check by hand:**

| | Calculation | Md€ |
|---|---|---|
| VAT rise of 3 points, gross (7.5 Md€ a point in 2025 = 7.71 in 2026) | 3 × 7.71 | 23.14 |
| VAT that finances the minimum-wage relief, gross | 2.14 / (1 − 0.03 − 0.20) | 2.78 |
| Fraud on VAT | 25.92 × 3 % | −0.78 |
| Indexation | 25.92 × 20 % | −5.18 |
| Avoidance on CSG (17.0 in 2025 = 17.49 in 2026) | 1.5 × 17.49 × 0.3 % | −0.08 |
| **Change in the balance** | 2.78 − 2.14 − 0.78 − 5.18 − 0.08 | **−5.40** |

The rate that finances a tax cut is set so that what is left covers the whole cost: 0.36 point of VAT for the relief, instead of 0.28.
Indexation follows the rise with a one-year lag: 25 % of the full amount in 2028, 100 % from 2031. The rate is set for full
indexation, so it collects a little too much until then. A cut in VAT or CSG works the same
way, with the opposite sign. Demand falls with the net tax only.

**Why 0.3 % for CSG.** The total response is about 3.4 % at the rate after the rise: our calculation from the mean elasticity in
Neisser (2021), 0.296. That includes people working less, and 3.1 points of it are already counted as lower growth (−0.34 % of GDP per
point × 9.2 % of CSG). What is left is avoidance: 0.3 %. Patrick confirmed the rule on 2026-12-24, with 1.2 % at the time. The rule gives
0.3 % since 2026-12-25, because the growth effect went from −0.24 to −0.34; Patrick confirmed the new value the same day. Keeping 1.2 %
would count the same lost work twice. `budget_fr_sim_test` applies the same rule and gets 0.3 % (without its household simulation, which finds about 6 %).

The 0.3 % is worked out for a rise of one point. The same rule gives 0.1 % for half a point, 0.5 % for the package's 1.5 points, nothing for a cut, and
about 9 % for the 19 points of the Chile switch in 2027. We keep one share for all of them (see the limits below).

Range: 0 (all of it is lost work) to about 3 % (none is). For the full package in 2040, that is a debt range of about 0.3 point. With the
median elasticity (0.203), or the higher growth cost of the prudent band and the very pessimistic case (−0.54), nothing is left; we keep
0.3 % there too. Jobs lost to the tax are counted on top (−0.16 % of GDP per point) and change nothing here: the studies behind the
3.4 % cover people who have a job. VAT is different: its 3 % measures fraud only.

**Why 20 % for indexation.** The Institut des politiques publiques ([June 2025](https://www.ipp.eu/wp-content/uploads/2025/06/chapitre_2_fiscalite_web.pdf),
tables 2.1 and A2.3) simulates one more point on all VAT rates. Md€:

| Share of the rise passed on to prices | 80 % | 100 % |
|---|---|---|
| Yield | 12.7 | 13.0 |
| less VAT paid by public bodies | −1.9 | −2.0 |
| = yield on the same basis as our 7.5 | 10.8 | 11.0 |
| Pensions / other benefits indexed on prices | 1.8 + 0.5 | 2.2 + 0.6 |
| **Share paid back** | **21 %** | **25 %** |

These figures are for all four rates together. With IPP's price weights (table A2.2), our own calculation gives 18 to 22 % for the standard rate
alone, and about 16 % for all rates if only 60 % of the rise reaches prices. So 20 % is central and the range is 15 to 25 %. The Treasury's 7.5 Md€ is already net of the VAT paid by public bodies: the gross yield is
8.9 Md€ ([FIPECO](https://www.fipeco.fr/fiche/La-taxe-sur-la-valeur-ajout%C3%A9e), citing the Treasury's 2025 study). So that VAT must
not be deducted again.

**Effect of this change alone**, on 2026-12-24 (Commission reference; balance / debt, % of GDP). Current results are in [METHODOLOGIE](METHODOLOGIE.md):

| | Before | After |
|---|---|---|
| Full package, central, 2040 | +2.3 / 71.1 | +2.1 / 73.0 |
| Full package, central, 2056 | +3.5 / 4.2, stabilised | +3.2 / 9.0, stabilised |
| Full package, very pessimistic, 2056 | −5.3 / 131.8, not stabilised | −5.9 / 139.1, not stabilised |
| Share of the savings needed there | about 74 % | about 80 % |
| Chile variant, borrowing, central, 2056 | −2.8 / 68.8, not stabilised | −3.1 / 74.2, not stabilised |
| Conventional consolidation, central, 2056 | −10.8 / 190.1, not stabilised | −11.2 / 194.0, not stabilised |

No conclusion changes. Full package, 2040 debt: about 0.4 point lower with 15 % paid back, 0.4 higher with 25 %.

**Left out:**
- income-tax thresholds also follow prices. IPP puts that loss at 0.4 Md€ per point if wages do not follow, about 4 % of the yield;
- higher pensions also pay more income tax and CSG. At the 21 % used elsewhere in the model, that gives back about 3 % of the yield, so
  these first two roughly cancel out;
- inflation-linked government bonds and the minimum wage also follow prices;
- in the other direction, higher prices raise nominal GDP, which lowers the debt ratio a little.

**In the household table** (since 2026-12-24, `tax_benefit/household_vat.py`). Md€ of 2025 a year:

| | One point of VAT | Full package (3.36 points) |
|---|---|---|
| Budget yield, net of the VAT paid by public bodies | 7.50 | 25.2 |
| Paid by households: 65.1 / (100 − 14.1) = 75.8 % | 5.68 | 19.1 |
| Given back by indexation: 20 % of the yield | 1.50 | 5.0 |
| = rise of every pension and indexed benefit | +0.31 % | +1.03 % |
| **Net loss of households** | **4.18** | **14.1** |

Before, the table charged households 65.1 % of the yield (16.5 Md€ in the full package) and gave nothing back. The 65.1 % is their share of
all VAT, public bodies included, while the yield leaves public bodies out. All pensions and indexed benefits (family allowances, RSA,
activity bonus, minimum old-age pension) rise by the same percentage, as in reality. That percentage is close to the rise in prices that
IPP's figures imply for 3.36 points: about 1.0 %. Limits:
- it is a full-year figure: in the first year of a rise, nothing has been given back yet;
- the panel has no housing benefit and no disability allowance (AAH), so the poorest get back a little too little;
- the panel has too many high pensions, so the top tenth gets back too much.

# Financing the pension transition by VAT or by CSG

When the user finances the funded-pension transition by a tax instead of borrowing, the levies on
funded capital cover the cost first. A VAT rise or a CSG rise covers the remaining **net** cost.
The two taxes now differ in five ways. Code: `src/france_2040/macro/tax_financing.py`.

## Parameters (per +1 point of rate)

| | VAT (standard 20 % rate) | CSG (all bases) | Source | Confidence |
|---|---|---|---|---|
| Yield, 2025 € | 7.5 Md€ | 17.0 Md€ | DG Trésor via budget_fr_sim_test `params.js`; FIPECO | Medium |
| Leakage (never collected) | 3 % | 0.3 % | EU VAT compliance gap (EC DG TAXUD); Neisser (2021), without the lost work, which is booked below | Medium |
| Clawback through CPI indexation (from year 2) | 20 % of yield | 0 | IPP (June 2025): 21 % at a pass-through of 0.80, see above | Medium |
| Long-run GDP level effect | −0.12 % | −0.34 % | budget_fr_sim_test `sigma-fiscal.md` (e_L = 0.25; CSG: its section 11). Builds up over 5 years (partial adjustment) | Medium |
| Long-run effect on GDP through jobs | 0 | −0.16 % | budget_fr_sim_test, from Bassanini and Duval (2006). Two thirds after 10 years; lost jobs also cost unemployment benefits. High case: −0.08 and −0.32 | Medium |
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
| CSG gross | 100 / 0.997 = 100.3 Md€ | 100.3 Md€ |
| CSG points | 100.3 / 17 = 5.9 | 5.9 |
| CSG supply effect | −0.34 × 5.90 / 5 = −0.40 % | −0.40 + (−2.01 + 0.40) / 5 = −0.72 % |
| CSG jobs effect | −0.16 × 5.90 / 10 = −0.09 % | −0.09 + (−0.94 + 0.09) / 10 = −0.18 % |

Per **gross** euro raised, CSG costs more growth in the long run: −0.029 % of GDP per Md€ (−0.020 without jobs), against −0.016 % for VAT.
Per **net** euro the gap is smaller (CSG −0.030, VAT −0.021), because fraud and the clawback mean about 29 % more gross revenue from VAT for
the same net need. Until 2026-12-25 the two were close: the CSG effect left out part of what a worker loses. The largest difference is **who pays**: VAT is regressive and reaches pensioners, while CSG spares the bottom
two deciles.

Timing details:
- The clawback starts in the second **consecutive** year the tax is in force, and restarts after a gap.
- The supply cost adjusts by 1/5 of the gap each year. It therefore peaks a year or two after the rate (2029 rather
  than 2027) and fades as the rate falls.
- The tax is fixed in euros. The GDP loss reaches the public accounts through the automatic stabilisers, not by
  shrinking the tax base.
- The 2040 tier breakdown reports the tax **net** of leakage and clawback, so the tiers add up to the balance. The
  gross figure is in the Atlas tax panel.

## Results (Chile variant, very pessimistic case, Commission reference)

Pension calibration: CapiModel with the double-count fix (see PENSION_TRANSITION_CALIBRATION.md).

*Generated from the published export (`python -m france_2040.doc_tables`); a test fails if it is out of date.*

Balance / debt, % of GDP.

<!-- table:transition -->
| Financing | 2040 | 2056 | Tax in 2027 / 2030 / 2040 / 2056 |
|---|---|---|---|
| Borrowing | −10.1 % / 184.4 % | restructured in 2050 | — |
| Standard VAT rate rise | −8.2 % / 159.2 % | restructured in 2055 | 44.6 / 14.9 / 2.2 / 0.0 points |
| Removing reduced VAT rates | −9.4 % / 176.7 % | restructured in 2051 | 100.0 / 100.0 / 32.2 / 0.0 % aligned |
| CSG rise | −8.7 % / 164.1 % | restructured in 2054 | 19.2 / 5.1 / 0.8 / 0.0 points |
<!-- /table:transition -->

"% aligned" is the way to removing every reduced rate (third option, below). No option stabilises debt in
this case. In the central and ambitious bands, all four do. In the prudent band, none does: the deficit in 2056 is between 5.7 and
7.9 % of GDP, for a limit of 3 %. With AI gains counted, still none does (4.6 to 5.5 %).

The tax is needed until 2044. After that the levies on funded capital cover the whole cost.

## Limits, to read before quoting these numbers

- **The rates in the first years are far outside any observed range.** About 45 VAT points or
  19 CSG points in 2027.
  Leakage that rises with the rate, cross-border shopping and evasion at such rates are not modelled. The Atlas flags
  every year beyond the validated range. In practice a tax-financed switch would need to be phased in, or combined
  with borrowing.
- The VAT clawback comes from a one-point rise (IPP). At the rates of the first years it is an extrapolation. It also ignores SMIC indexation.
- The decile burdens are static: no behaviour, and for VAT no indexation offset. They overstate what pensioners and
  benefit recipients pay under VAT.
- The household microsimulation shown elsewhere in the Atlas is for the borrowing case.

Still needed:
- VAT incidence by worker, retiree and capital owner;
- a French estimate of the VAT vs CSG multiplier gap;
- leakage that rises with the rate.

## Third option: removing the reduced VAT rates (base broadening)

Patrick asked on 2026-12-18 to separate this from a rise in the standard rate. It is the option
`tva_assiette` in `macro/tax_financing.py`.

**What it does.** It moves the reduced rates (10 %, 5.5 %, 2.1 %) towards 20 %. One "point" is
1 % of the way to full alignment, and 100 means every reduced rate is at 20 %. **Exemptions
are not included.** Health, education, finance and residential rents are mostly exempt by
obligation under the EU VAT Directive (arts. 132 and 135), and rents are partly imputed.

**Ceiling.** Full alignment yields at most **53 Md€** (2025 euros). It is a hard limit: whatever
the tax cannot cover is **borrowed**. Spare levy capacity on the funded accounts repays that
borrowing when there is any. In the Chile run (very pessimistic case) it repays 424 Md€ of the 720 Md€ borrowed by 2056.
- Conseil des prélèvements obligatoires (Feb 2023): 47 Md€ forgone through all reduced rates,
  of which only 17 Md€ is classed as tax expenditure. Scaled to 2025 household consumption
  (×1.13), this gives 53 Md€ (medium confidence).
- Cour des comptes: about 50 Md€ (an older estimate); the intermediate rate alone, about
  12.5 Md€.
- Cross-check: the INSEE Budget de Famille basket in policyengine-fr
  (`insee_bdf_vat_shares.json`) gives 65 Md€ static, households only. The same basket
  reproduces household VAT receipts: 147.6 Md€ implied, against 150 Md€ actual.

| Parameter | Standard rate +1 pt | Base broadening (per 7.5 Md€ raised) | Confidence |
|---|---|---|---|
| Leakage | 3 % | **5 %** (restaurants and renovation are cash-intensive) | Low |
| CPI indexation clawback (year 2+) | 20 % | 20 %, probably a little low: with IPP's weights, removing the reduced rates raises prices about 28 % more per euro, which gives 23 to 28 % | Low |
| Long-run GDP effect | −0.12 % | −0.12 % (conservative: the Mirrlees Review argues a uniform rate is *more* efficient) | Low |
| Burden, D1 (% of disposable income) | 0.41 | **0.60** (×1.47) | Medium |
| Burden, D10 (% of disposable income) | 0.21 | **0.16** (×0.76) | Medium |

**Incidence.** Per euro raised, removing the reduced rates is **more regressive** than raising
the standard rate. Food, energy and transport, which are taxed at reduced rates, weigh more in
the budgets of modest households. The figures come from the BDF basket by decile in
policyengine-fr, applied to its standard-rate vector. In euros, richer households lose more,
which is why reduced rates are called "poorly targeted". As a share of income, the poor lose
more.

**Results:** see the table in "Results" above. Removing the reduced rates reduces debt less than the
two rate rises, because its yield is capped.

The ceiling binds for five years, from 2027 to 2031. In those years about 720 Md€ in total is borrowed. Base broadening is a credible way to raise tens
of billions, but it cannot by itself finance a transition that costs hundreds of billions a year.

**Not modelled:**
- sector-specific employment effects (restaurants, construction);
- partial alignment by bucket, for example the intermediate rate only. The lever moves all
  three reduced rates in proportion.
