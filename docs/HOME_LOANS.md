# Home loans and purchase prices

**Status (29 December 2026).** First version: who repays, how much, and what cheaper homes change for those who buy later. Code:
`src/france_2040/population/loans.py`, `dynamic/rents.py`, `dynamic/law.py`. Tests: `tests/test_home_loans.py`. Asked for by Patrick.

## Why

When more homes are built, prices fall as well as rents. Tenants gain from rents ([RENTS](RENTS.md)); the results did not show what later buyers gain.
Living standard, as Insee defines it, leaves out both rent and loan payments. The results "after housing" now take off both.

## What owners repay

| | Used | Source |
|---|---|---|
| Owners who still repay, by age: under 40, 40-49, 50-64, 65 and over | 92 / 78 / 31 / 4 % | Our calculation from Insee, *Revenus et patrimoine des ménages* 2024, sheet 2.8 (as in policyengine-fr) |
| Payments, share of the income of those who repay | 17.6 % | Insee Première n° 2128, housing survey 2023-2024: search extract |
| 1 % more income means more payment by | 0.87 % | Our calculation from housing costs by quarter of income (Insee, 2022): 20 % of income in the poorest quarter of buyers, 17 % in the richest |
| Years from purchase to the last payment | 11 to 28 | Set so that the shares by age hold later. New loans last 22 years and 8 months (Banque de France, September 2026), and many are repaid early |
| Part of the price that is borrowed | 83 % | Loans of 191,000 € on average, down payments under 40,000 € (Banque de France, 2026): search extracts |

- **The payment is fixed on the day of purchase**, in euros. Inflation then makes it lighter each year.
- Buyers are those of the simulation ([HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md)), above all tenants with a high income.
- Nothing else in the simulation depends on loans: population, taxes and benefits are the same as before.

**Tests that are not fitted**

| | Here | Published |
|---|---|---|
| Households who repay, 2026 | 21.8 % | 20 % (start of 2024), 19.8 % (2026) |
| Payment of recent buyers, share of income | 20 % (before tax) | 24.8 % (after tax, 2013) |
| Owners who still repay in 2040, by age as above | 91 / 68 / 40 / 5 % | today: 92 / 78 / 31 / 4 % |

The last line shows the main weakness: here nobody sells one home to buy another, so too few owners repay at 40-49. Too many still do at 50-64.

## What building changes

1 % more homes lowers prices by 1.5 % (1 to 2 %), like private rents: Friggit's evidence for France is on prices. For each year of purchase, the loan bears the whole
fall, because buyers put in the same amount of their own money: a price 1 % lower lowers the payment by 1.2 %.

100,000 more homes started a year, central case, one draw:

| Against no reform | 2040 | 2050 |
|---|---|---|
| Price of homes and private rents | −3.7 % | −6.7 % |
| Saved each year by those who bought since 2027 | 1.5 Md€ | 4.9 Md€ |
| Saved by private tenants | 2.5 Md€ | 4.7 Md€ |
| Value of all homes owned by households | −245 Md€ | −489 Md€ |
| Median living standard after housing: those who bought since 2027 | +1.0 % | +1.3 % |
| the same, tenants | +0.7 % | +1.5 % |

In the published packages (four draws, central band, against no reform, after rent or loan payment):

| | Median | Those who bought since 2027 | Under 40 better off by more than 1 % |
|---|---|---|---|
| Supply shock and State reform, 2040 | −0.8 % | 0.0 % | 50 % (42 % when loans were left out) |
| the same, 2050 | +0.1 % | +0.4 % | 59 % |
| Full package, 2040 | −5.6 % | −4.7 % | 7 % |
| the same, 2050 | −4.4 % | −4.0 % | 9 % |

Part of the rise among the under-40s is arithmetic: the same gain is a larger share of what is left once the loan is paid.

**The value of homes falls by far more than buyers save in a year.** It is a loss only for those who sell without buying again, and for heirs. It is shown apart, not in living standards.
In the very pessimistic case, prices do not fall.

## Not counted

- **Interest rates.** Without reform, the State borrows at a rising rate (4 % in 2026, about 7 % in 2045 here). Home loans usually follow. A loan at 6.3 % instead of 3.3 % costs 33 % more a year over
  22 years and 8 months, for the same price; but prices would then fall, by an amount we have not established. This could matter more than building.
- **The land value tax.** It lowers the price of land, so later buyers pay less for the home and more tax. Here they pay the tax without the lower price: the
  reform looks too costly for the young.
- Transfer duties, which some packages abolish: about 6 % of the price (not checked), paid in cash by buyers.
- Owners who move and borrow again; loans on second homes and homes let; insurance that repays the loan at death.
- That cheaper homes let more people buy: the number of buyers does not change.
- Where homes are built: one fall for the whole country.
