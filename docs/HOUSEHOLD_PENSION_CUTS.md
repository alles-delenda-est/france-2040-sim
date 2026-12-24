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
| Lost by households after tax and benefits | 12.7 | 7.0 |
| Share returned as lower tax or higher benefits | **38 %** | 30 % |

**This 38 % is an upper estimate; the budget uses 32 %** (`high_pension_tax_return_share`, decision of 2026-12-24). The panel has
too many high pensions, which are taxed more. Under today's tax law, without the rest of the package, it also gives about
38 %. IPP Note 129, which simulates taxes on administrative pension records, gives less: 25.5 % for pensioners above 2,000 € a
month and 31.6 % above 3,000 € (both read from the bars of its figure 1). Équinoxe takes mostly from pensions above 3,000 €, hence 32 %. `budget_fr_sim_test` chose 26 %
for its own lever, which starts at 2,000 €. So the public accounts keep 13.9 Md€ of the 20.5 saved, while households lose 12.7
in this table: the gap of 1.2 Md€ is the difference between the two rates.

## Limits

- **The legal-age loss is a maximum.** Wages earned by working longer are not counted: they belong to the growth effects,
  which the table leaves out. Most people concerned would work or receive another benefit.
- **Read averages, not individual cases.** In reality some people lose the whole pension of those years and others lose
  nothing. The table spreads the loss, about 12 % of the pensions paid at those ages.
- **The panel has too many high pensions.** Pensions above 4,000 € a month total 119 Md€ in the panel. CapiModel implies 49 Md€
  in its review note (`critique.md`: 9.8 Md€ saved at 20 %) and about 70 Md€ in its code (`DREES_DECILES`, 18 million retirees). Applied as they stand, the rates would save 32.6 Md€ instead of 20.5, hence the factor 0.63. It keeps the total
  right, but spreads the loss over too many people and makes each individual cut too small.
- **Whether the ninth or the top tenth loses most is uncertain.** It depends on how much of the Équinoxe cut falls on pensions
  above 4,000 €, and CapiModel's two sources disagree. The table lies between them:

| Share of the cut on pensions above 4,000 € | Ninth tenth | Top tenth | Top 1 % |
|---|---|---|---|
| 48 % (CapiModel, `critique.md`) | −8.7 % | −7.7 % | −5.6 % |
| **73 % (this table)** | **−7.9 %** | **−8.2 %** | **−6.3 %** |
| 79 % (CapiModel, code) | −7.8 % | −8.2 % | −6.5 % |

- Couples: 60 % of the household's pension goes to the reference person and 40 % to the spouse, as elsewhere in the table.
- A legal age below 64 can be simulated, but the gain goes to people of 62 and 63 who already draw a pension, not to new
  retirees. No published package uses it.
- Not included: the automatic cuts of the Swedish mode, and the Chile switch (taxes that may finance it are shown apart).
