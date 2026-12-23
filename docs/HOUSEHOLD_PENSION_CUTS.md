# Pension cuts in the household table

*Added 2026-12-23. Until then the table left out the Équinoxe cuts and the later legal age, so it understated the losses
of people with high pensions. Code: `tax_benefit/pension_cuts.py` (who loses how much), `tax_benefit/policyengine_bridge.py`.*

## Method

1. **The budget sets each total.** Équinoxe: 20.5 Md€ a year. Legal age at 66.5: 2.5 years × 4.95 = 12.4 Md€, less the 20 %
   that comes back as unemployment, sickness or minimum-income benefits, so 9.9 Md€.
2. **The household panel gives the split.**
   - Équinoxe follows its rates, by monthly gross pension and person by person.
   - The legal-age saving falls on pensions paid between 64 and 66.5, in proportion to each pension.
3. **policyengine-fr computes what households really lose**: a lower pension also means less income tax and CSG, and
   sometimes more means-tested benefits. The rest of the package is already in force in this calculation.

| Monthly gross pension | Équinoxe rate, on the whole pension |
|---|---|
| up to 1,800 € | 0 |
| 1,800 to 2,000 € | 0.1 % |
| 2,000 to 2,500 € | 0.4 % |
| 2,500 to 3,000 € | 4.1 % |
| 3,000 to 4,000 € | 10 % |
| above 4,000 € | 20 % |

Source of the rates: CapiModel (`equinoxeRate`).

## Worked example

A person with 3,500 € a month: 3,500 × 12 × 10 % = 4,200 € a year. The panel has too many high pensions (see below), so
every cut is multiplied by 0.63: **2,640 €** before tax.

| Full package, Md€ a year | Équinoxe | Legal age |
|---|---|---|
| Gross total, from the budget | 20.5 | 9.9 |
| Lost by households after tax and benefits | 12.3 | 6.8 |
| Share returned as lower tax or higher benefits | **40 %** | 31 % |

**This checks a budget assumption.** The public accounts assume that 38 % of the Équinoxe cuts comes back as lower tax
(`high_pension_tax_return_share`). policyengine-fr finds 40 % on the panel, by a separate route.

## Limits

- **The legal-age loss is a maximum.** Wages earned by working longer are not counted: they belong to the growth effects,
  which the table leaves out. Most people concerned would work or receive another benefit.
- **Read averages, not individual cases.** In reality some people lose the whole pension of those years and others lose
  nothing. The table spreads the loss, about 12 % of the pensions paid at those ages.
- **The panel has too many high pensions.** Pensions above 4,000 € a month total 119 Md€ in the panel, against about 49 Md€ in
  CapiModel's table. Applied as they stand, the rates would save 32.6 Md€ instead of 20.5, hence the factor 0.63. It keeps the
  total right, but spreads the loss over too many people and makes each individual cut too small.
- Couples: 60 % of the household's pension goes to the reference person and 40 % to the spouse, as elsewhere in the table.
- Not included: the automatic cuts of the Swedish mode, and the Chile switch (taxes that may finance it are shown apart).
