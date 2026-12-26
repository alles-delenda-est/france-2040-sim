# Household population and its life through time

**Status (26 December 2026): first version, not used for any published result.** The Atlas still uses the older panel (`panel/`). Code: `src/france_2040/population/`. Tests: `tests/test_household_population.py`.

## What it does

- **Base year.** 10,500 households with real family structures (partner, up to five children with their ages, unrelated adults), jobs, pay, pensions, wealth, housing. It takes about 10 seconds to build.
- **Law.** policyengine-fr runs on it directly, through that repository's own code, in about 1 second.
- **Time.** Each year: deaths, children leaving home, separations, new couples, births, migration, job and pay changes, retirement, saving and inheritance. 2026 to 2056 takes about 1.5 seconds.

## Sampling by income group

Set by Patrick on 26 December 2026: about 2,500 records in each of the first four groups. They stop at the top 0.01 %, which has its own group.

| Group (gross income) | Records | Real households per record |
|---|---|---|
| Bottom 90 % | 2,500 | 11,400 |
| Next 9 % | 2,500 | 1,140 |
| Next 0.9 % | 2,500 | 114 |
| Next 0.09 % | 2,500 | 11 |
| Top 0.01 % | 500 | 6 |

People change group over time. A record standing for 11,400 households that entered the top 0.1 % would swamp it. Each group is therefore redrawn when its weights become uneven: heavy records are split into copies that then live different lives, light ones are drawn at random. Group sizes stay exact and totals stay right on average.

**Sampling noise** (standard deviation over 12 draws, all with 10,500 records):

| | 2,500 × 4 + 500 (current) | 6,000 / 2,000 / 1,000 / 1,000 / 500 | Plain sample |
|---|---|---|---|
| Income of the top 0.1 % | 1.4 % | 1.4 % | 40 % |
| Income tax of the top 0.1 % | 1.4 % | 1.5 % | 38 % |
| Wealth tax (IFI) | 4.4 % | 3.9 % | 40 % |
| Income tax, total | 0.5 % | 0.4 % | 2.3 % |
| Poverty rate (13 %) | 0.7 point | 0.3 point | 0.3 point |
| RSA, total | 4.2 % | 3.0 % | 1.9 % |

The second split is as precise at the top and more than twice as precise on poverty. **To decide.**

## Cross-check with policyengine-fr and official figures

Same law, three populations. Official: Insee, DGFiP and DREES, latest year read.

| | This population | policyengine-fr's own | Official |
|---|---|---|---|
| People, millions | 66.5 | 78.5 | 67.8 in households (31.7 M × 2.14) |
| Aged 65 and over | 22 % | 27 % | about 22 % |
| Oldest person | 99 | 73 | |
| People with a pension of their own, millions | 16.1 | 21.3 | 16.4 |
| Living alone | 38 % | 24 % | 38 % |
| Records in the top 0.01 % (equivalent) | 500 | 19 | |
| Tax units at 0 / 11 / 30 / 41 / 45 %, millions | 10.2 / 20.6 / 8.2 / 0.40 / 0.05 | 11.9 / 24.7 / 5.3 / 0.24 / 0.02 | 13.1 / 20.9 / 6.9 / 0.43 / 0.06 |
| Capital income under the flat tax, Md€ | 80 | 158 | 68 to 89 |
| CSG on earnings, Md€ | 111 | 112 | 110.7 |
| Income tax before credits, Md€ | 117 | 100 (set) | about 100 |
| RSA, Md€ | 4.2 | 2.6 | 12 |
| Ratio D9 / D1 of living standards | 3.3 | 3.4 | 3.5 (2023) |
| Poverty rate | 13 % | 14 % | 15.4 % |

Facts about the top 0.1 % that were *not* used to build this population: 81 % live as couples (Insee: 82.3 %), mean age 57 (55.5), mean income 2.4 times the entry threshold (2.2). Insee counts tax units in 2022, this population counts households in 2026.

**To report to policyengine-fr:** its population applies the flat tax to all capital income subject to social levies, including income the flat tax does not reach, so one point brings about 1.6 Md€ instead of about 0.8. Its 45 % bracket holds about a third of the real number of tax units.

## Cross-check with Destinie 2

Our run of the code published by Insee; not Insee results.

| | This population | Destinie |
|---|---|---|
| Aged 65 and over, 2040 | 26.3 % | 26.5 % |
| Aged 65 and over, 2050 | 27.3 % | 27.6 % |
| Pensions, legal age one year later, 2040s | −10 to −16 Md€ | about −5 Md€ |

**The last line is a failure.** Here everyone retires a full year later. In reality many people leave under other rules (long careers, disability) and those who wait get a higher pension. Do not use this version to cost a change in the legal age; `macro/` keeps the shared value (4.95 Md€).

## Known gaps

- **Provisional tables** (`population/tables.py` marks each one): couples by age, number of children, age pyramid, share retired by age, and the yearly chances of leaving home, separating and forming a couple by age. Published Insee and DREES tables exist and should replace them.
- Income tax about 15 % too high: too many tax units in the 30 % bracket. RSA too low and the in-work benefit too high (19 against 10 Md€): everyone entitled claims here, and very low incomes are too few.
- No effect of income on life expectancy, though the gap between rich and poor is large. It matters most for the top groups. Insee publishes the table (8670204).
- Wealth: the national total follows output and only each household's place changes. Inheritance tax is not taken off.
- Retired people do not work. Migration is a net flow of ordinary households.
- The very top is a model, not data: no published table describes the top 0.01 % household by household.

## Next

1. Replace the provisional tables.
2. Correct the reaction to the legal age, with Destinie as the test.
3. Decide the split between groups, then move the Atlas's decile table to this population.
4. Let jobs and pay follow the macro model year by year, and the household totals feed the accounts.
