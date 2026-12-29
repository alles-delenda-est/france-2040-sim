# Home loans and purchase prices

**Status (29 December 2026).** Who repays, how much, and what more homes, land taxes and interest rates change for those who buy later. Code:
`src/france_2040/population/loans.py`, `dynamic/home_prices.py`, `dynamic/law.py`. Tests: `tests/test_home_loans.py`. Asked for by Patrick.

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

**The value of homes falls by far more than buyers save in a year.** It is a loss only for those who sell without buying again, and for heirs. It is shown apart, not in living standards.
In the very pessimistic case, prices do not fall.

## What a land tax changes

Asked for by Patrick on 29 December. A tax on land lasts for ever, so a buyer takes it off the price. Before this, later buyers paid the tax here without the
cheaper home, and the reform looked too costly for the young.

| | Central | Range | Source |
|---|---|---|---|
| Part of a lasting tax that shows in the price | 80 % | 60 to 100 % | Budget simulator, decision D12: Palmon and Smith (1998) find 62 %, a Danish study all of it |
| Real discount rate | 3.5 % | 3 to 4 % | The same |
| Part of land in the value of homes | 45 % | 43 to 60 % | Insee, wealth of households at the end of 2025 |

Two taxes count, in full from 2027 because buyers know of them:

- **The swap at equal yield.** Owners stop paying property tax and transfer duties, and pay the land tax instead. For someone whose only property is their home, the household file gives how much more or less a year.
- **The extra land tax** that finances cuts in contributions, on land alone.

| Fall in the price of homes because of land taxes | |
|---|---|
| Supply shock and State reform | −6.9 % |
| Full package | −9.2 % |

- **This is not a gain for society.** The buyer pays less now and the tax later; today's owners bear the fall. Because a loan is repaid in about 20 years and the
  tax goes on, results after housing flatter the first years.
- The accounts use another share: all of the tax shows in the price of land (100 %), which lowers the base of the tax. That is the cautious choice for receipts, as 80 % is here for buyers. One value for both would be better.
- Rents do not move with the land tax here.

## Option: loans that follow the rate of the State

Off by default, asked for by Patrick. New loans cost 3.32 % in 2026 (Banque de France, September). In the option this rate moves as much as the one at which the State borrows, with and without reform.

| Yearly payment for the same loan, against 2026 | 2030 | 2035 | 2040 | 2045 |
|---|---|---|---|---|
| Without reform | +2 % | +7 % | +15 % | +27 % |
| Supply shock and State reform | +1 % | +3 % | +7 % | +13 % |
| Full package | 0 % | 0 % | 0 % | 0 % |

**An upper bound.** Prices do not react here, though dearer loans would lower them: we found no solid figure for France. Fewer people could borrow, since payments
may not go over 35 % of income: not counted either. The option stops the year before the debt is restructured without reform (2049), when the rate loses its meaning.

## Results

Four draws, central band, against no reform, after rent or loan payment. In brackets: with loans that follow the rate of the State.

| | Price of homes | Median | Those who bought since 2027 | Under 40 better off by more than 1 % |
|---|---|---|---|---|
| Supply shock and State reform, 2040 | −9.5 % | −0.1 % (+0.3) | +1.8 % (+3.0) | 58 % (60) |
| the same, 2045 | −10.6 % | +0.5 % (+1.1) | +1.6 % (+4.3) | 64 % (67) |
| Full package, 2040 | −12.5 % | −4.9 % (−4.4) | −2.3 % (−0.5) | 11 % (18) |
| the same, 2045 | −14.0 % | −3.8 % (−2.8) | −2.4 % (+1.7) | 15 % (27) |

- With building alone counted, 50 and 7 % of people under 40 were better off in 2040; with rents alone, 42 and 7 %. Part of the rise from rents to loans is
  arithmetic: the same gain is a larger share of what is left once the loan is paid.
- **The other side:** homes owned by households lose 632 Md€ of value in 2040 with the first package, 838 with the second. Later buyers save 7 and 9 Md€ a year.

## Not counted

- Transfer duties, which some packages abolish, are spread over all owners and all years, instead of falling on buyers in cash on the day.
- Owners who move and borrow again; loans on second homes and homes let; insurance that repays the loan at death.
- That cheaper homes let more people buy: the number of buyers does not change.
- Where homes are built: one fall for the whole country.
