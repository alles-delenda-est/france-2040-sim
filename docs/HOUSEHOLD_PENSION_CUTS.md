# Pension cuts in the household table

**Since 29 December 2026 this table is no longer published** (it was the picture of 2025 on the old panel). The split of the Équinoxe 2025 cut described here is still used in the household results ([DYNAMIC](DYNAMIC.md)).

*Added 2026-12-23. Until then the table left out the Équinoxe 2025 cuts and the later legal age, so it understated the losses
of people with high pensions. Équinoxe 2025 amount and split revised on 2026-12-24 with DREES data. Code: `tax_benefit/pension_cuts.py` (who loses how much), `tax_benefit/policyengine_bridge.py`.*

## Method

1. **The budget sets each total.** Équinoxe 2025: 17.7 Md€ a year (next section). Legal age at 66.5: 2.5 years × 4.95 = 12.4 Md€, less the 20 %
   that comes back as unemployment, sickness or minimum-income benefits, so 9.9 Md€.
2. **The household panel gives the split.**
   - Équinoxe 2025: DREES gives the share of each pension bracket, because the panel has too many high pensions. Inside a
     bracket, each person loses in proportion to their pension.
   - The legal-age saving falls on pensions paid between 64 and 66.5, in proportion to each pension.
3. **policyengine-fr computes what households really lose**: a lower pension also means less income tax and CSG, and
   sometimes more means-tested benefits. The rest of the package is already in force in this calculation.

## The Équinoxe 2025 saving, bracket by bracket

The rate applies to the whole pension. Saving = rate × pensions paid in the bracket, 2026 euros.

| Monthly gross pension | Rate | Retirees (17.2 M) | Pensions paid, Md€ a year | Saving, Md€ | Share |
|---|---|---|---|---|---|
| up to 1,800 € | 0 | 57.4 % | 121.1 | 0 | 0 |
| 1,800 to 2,000 € | 0.1 % | 7.0 % | 27.3 | 0.03 | 0.2 % |
| 2,000 to 2,500 € | 0.4 % | 14.4 % | 66.3 | 0.27 | 1.5 % |
| 2,500 to 3,000 € | 4.1 % | 9.0 % | 50.9 | 2.09 | 11.8 % |
| 3,000 to 4,000 € | 10 % | 7.7 % | 54.3 | 5.43 | 30.7 % |
| above 4,000 € | 20 % | 4.5 % | 49.3 | 9.86 | 55.8 % |
| **Total** | | | | **17.7** | |

- **Rates:** CapiModel (`equinoxeRate`).
- **Pensions:** DREES, *Les retraités et les retraites*, [2026 edition](https://www.vie-publique.fr/files/rapport/pdf/305111.pdf), chart 4a:
  retirees by 100 € bracket of gross direct pension, end 2020. We read the bars, and used
  two figures DREES prints: the top 1 % starts at 5,150 € and averages 6,470 €. Every pension is then raised by 16.5 %, to 2026.
- **Check against the text of the same page:** mean 1,535 € (DREES: 1,532 €); 33.4 % of retirees at 1,000 € or less (DREES: 34 %);
  but only 7.2 % above 3,000 € (DREES: 8 %). Counted from 2,900 €, the bars give the three shares DREES prints
  (8 % of retirees, 3 % of women, 14 % of men), so its sentence may include one bracket too many; this is not confirmed. If 8 % is
  right, the saving would be about 18.8 Md€ instead of 17.7, with about the same split (57 % above 4,000 €).
- **Range: 16.6 to 20.5 Md€.** Low: pensions raised to the end of 2024 only. High: the former value, from a CapiModel note
  since corrected to 17.7; kept as the top of the range because of the next point and the gap above. CapiModel's code gives 16.7 with 17 million retirees and 17.7 with 18 million.
- **Survivors' pensions are left out**, so the true saving may be higher.

## Worked example

The panel pays more in each bracket than DREES reports, so each cut is reduced to keep the bracket's total right:

| Bracket | Panel, Md€ | DREES, Md€ | Factor |
|---|---|---|---|
| 1,800 to 2,000 € | 34.0 | 27.3 | 0.80 |
| 2,000 to 2,500 € | 78.6 | 66.3 | 0.84 |
| 2,500 to 3,000 € | 57.9 | 50.9 | 0.88 |
| 3,000 to 4,000 € | 61.5 | 54.3 | 0.88 |
| above 4,000 € | 118.7 | 49.3 | 0.42 |

- 3,500 € a month: 3,500 × 12 × 10 % × 0.884 = **3,710 €** a year before tax, instead of 4,200 €.
- 5,000 € a month: 5,000 × 12 × 20 % × 0.416 = **4,990 €**, instead of 12,000 €.

| Full package, Md€ a year | Équinoxe 2025 | Legal age |
|---|---|---|
| Gross total, from the budget | 17.7 | 9.9 |
| Lost by households after tax and benefits | 11.1 | 7.0 |
| Share returned as lower tax or higher benefits | **37 %** | 30 % |

**This 37 % is an upper estimate; the budget uses 32 %** (`high_pension_tax_return_share`, decision of 2026-12-24). In the
panel, high pensions often come with other income, which is taxed more. IPP Note 129, which simulates taxes on administrative
pension records, gives less: 25.5 % for pensioners above 2,000 € a month and 31.6 % above 3,000 € (both read from the bars of its
figure 1). Équinoxe 2025 takes mostly from pensions above 3,000 €, hence 32 %. `budget_fr_sim_test` chose 26 % for its own lever,
which starts at 2,000 €. So the public accounts keep 12.0 Md€ of the 17.7 saved, while households lose 11.1 in this table: the
gap of 0.9 Md€ is the difference between the two rates.

## Limits

- **The legal-age loss is a maximum.** Wages earned by working longer are not counted: they belong to the growth effects,
  which the table leaves out. Most people concerned would work or receive another benefit.
- **Read averages, not individual cases.** In reality some people lose the whole pension of those years and others lose
  nothing. The table spreads the loss, about 12 % of the pensions paid at those ages.
- **The panel has too many high pensions:** 119 Md€ a year above 4,000 € a month, against 49 in DREES. Bracket totals are
  right, but above 4,000 € each cut is spread over too many people and is less than half its real size for each.
- **The same excess skews the VAT line of the table.** Pensions and benefits rise with prices after a VAT rise, and the total given
  back (5.0 Md€ in the full package) is shared in proportion to them. The panel holds about 491 Md€ of such income, too much of it at the
  top: the top tenth gets back about 485 € a year per household, against 85 € for the bottom tenth. The total is right; the
  top tenth's share is too high. Housing benefit and the disability allowance (AAH), missing from the panel, would raise the
  bottom tenth's.
- **Inside the panel, a pension just above 4,000 € is cut slightly less than one just below:** 20 % × 0.42 = 8.3 %, against
  10 % × 0.88 = 8.8 %. The real rates are 20 and 10 %. Use the table for groups, never for one person.
- **The ninth tenth loses more than the top tenth, as a share of income.** The top tenth has more income from other
  sources. In euros it still loses far more from Équinoxe 2025 (about 2,210 € a year per household, against 850 €). The gap depends on
  how much of the cut falls on pensions above 4,000 €, but the order does not. Same total (17.7 Md€), the other brackets keeping DREES's proportions
  (measured again on 2026-12-26, after the correction of gross wages). The other rows were measured with capital income at 80 Md€, before 2026-12-27; the DREES row uses 68.

| Share of the cut on pensions above 4,000 € | Ninth tenth | Top tenth | Top 1 % |
|---|---|---|---|
| 48 % (CapiModel's note, before its correction) | −8.0 % | −5.7 % | −2.2 % |
| **56 % (DREES, this table)** | **−7.7 %** | **−5.9 %** | **−2.2 %** |
| 73 % (the panel's own pensions, used until 2026-12-24) | −7.1 % | −6.2 % | −2.5 % |
| 79 % (CapiModel, code) | −6.9 % | −6.3 % | −2.5 % |

- Couples: 60 % of the household's pension goes to the reference person and 40 % to the spouse, as elsewhere in the table.
- A legal age below 64 can be simulated, but the gain goes to people of 62 and 63 who already draw a pension, not to new
  retirees. No published package uses it.
- Not included: the automatic cuts of the Swedish mode, and the Chile switch (taxes that may finance it are shown apart).
