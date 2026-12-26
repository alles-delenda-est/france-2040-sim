# Household population and its life through time

**Status (26 December 2026): first version, not used for any published result.** The Atlas still uses the older panel (`panel/`). Code: `src/france_2040/population/`. Tests: `tests/test_household_population.py`.

## What it does

- **Base year.** 10,500 households with real family structures (partner, up to five children with their ages, unrelated adults), jobs, pay, pensions, wealth, housing. It takes about 12 seconds to build.
- **Law.** policyengine-fr runs on it directly, through that repository's own code, in about 1 second.
- **Time.** Each year: deaths, children leaving home, separations, new couples, births, migration, job and pay changes, retirement, saving and inheritance. 2026 to 2056 takes about 2 seconds.

## Where the numbers come from

Insee's tables are imported by `population/import_insee.py` into `data/insee-demography.json`, with addresses and checksums:

- households by type and age, families by number of children, children at home by age (2023 census), applied to the 2026 population;
- population, deaths, births and migration by age and year to 2070 (projections 2026, central case);
- deaths by twentieth of living standards (2020-2024).

The base year meets more than 60 of these targets at once. Other sources are named in `population/tables.py`.

## Sampling by income group

Decided by Patrick on 26 December 2026.

| Group (gross income) | Records | Real households per record |
|---|---|---|
| Bottom 90 % | 6,000 | 4,755 |
| Next 9 % | 2,000 | 1,426 |
| Next 0.9 % | 1,000 | 285 |
| Next 0.09 % | 1,000 | 29 |
| Top 0.01 % | 500 | 6 |

People change group over time. A record standing for 4,755 households that entered the top 0.1 % would swamp it. Each group is therefore redrawn when its weights become uneven: heavy records are split into copies that then live different lives, light ones are drawn at random. Group sizes stay exact and totals stay right on average.

**Sampling noise** (standard deviation over 12 draws, all with 10,500 records):

| | Current split | 2,500 × 4 + 500 | Plain sample |
|---|---|---|---|
| Income of the top 0.1 % | 1.3 % | 1.3 % | about 30 % |
| Income tax of the top 0.1 % | 1.6 % | 1.5 % | about 20 % |
| Income tax, total | 0.4 % | 0.8 % | 2.5 % |
| Poverty rate (13 %) | 0.4 point | 0.6 point | 0.2 point |
| RSA, total | 2.4 % | 4.6 % | 1.7 % |
| Housing benefit, total | 1.4 % | 3.6 % | 1.7 % |

The current split is as precise at the top and clearly more precise on poverty and benefits. These figures are themselves estimates from 12 draws. For the plain sample they vary a lot from one set of draws to another: an earlier set gave 67 % on the first line.

## Cross-check with policyengine-fr and official figures

Same law, three populations. Official: Insee, DGFiP and DREES, latest year read.

| | This population | policyengine-fr's own | Official |
|---|---|---|---|
| People, millions | 65.9 | 78.5 | 69.1 in all, about 66 in the households described |
| Aged 65 and over | 22 % | 27 % | 22 % |
| Oldest person | about 100 | 73 | |
| People with a pension of their own, millions | 15.6 | 21.3 | 16.4, care homes included |
| Living alone | 39 % | 24 % | 39 % |
| Records in the top 0.01 % (equivalent) | 500 | 19 | |
| Tax units at 0 / 11 / 30 / 41 / 45 %, millions | 10.1 / 20.3 / 8.0 / 0.39 / 0.06 | 11.9 / 24.7 / 5.3 / 0.24 / 0.02 | 13.1 / 20.9 / 6.9 / 0.43 / 0.06 |
| Capital income under the flat tax, Md€ | 80 | 158 | 68 to 89 |
| CSG on earnings, Md€ | 112 | 112 | 110.7 |
| Income tax before credits, Md€ | 116 | 100 (set) | about 100 |
| RSA, Md€ | 4.7 | 2.6 | 12 |
| Ratio D9 / D1 of living standards | 3.3 | 3.4 | 3.5 (2023) |
| Poverty rate | about 13 % | 14 % | 15.4 % |

Facts about the top 0.1 % that were *not* used to build this population: 79 % live as couples (Insee: 82.3 %), mean age 57 (55.5), mean income 2.4 times the entry threshold (2.2). Insee counts tax units in 2022, this population counts households in 2026.

**To report to policyengine-fr:** its population applies the flat tax to all capital income subject to social levies, including income the flat tax does not reach, so one point brings about 1.6 Md€ instead of about 0.8. Its 45 % bracket holds about a third of the real number of tax units.

## The path to 2056

| | This population (average of 5 runs) | Insee's projection |
|---|---|---|
| Aged 65 and over, 2030 | 23.3 % | 23.7 % |
| Aged 65 and over, 2040 | 26.3 % | 26.6 % |
| Aged 65 and over, 2050 | 27.7 % | 28.0 % |
| Aged 75 and over, 2040 | 14.6 % | 14.8 % |
| Under 20, 2040 | 18.6 % | 18.6 % |
| Under 20, 2050 | 17.9 % | 17.9 % |

Up to age 84, each five-year age group stays within about 12 % of Insee's level, once the 4 % of people left out are allowed for. A test checks it.

Deaths depend on income, as Insee measures: at 60, men in the poorest twentieth die 2.2 times as often as average and men in the richest 0.35 times.

## Known failure: the legal age

One more year of legal age cuts pensions by 13 to 20 Md€ a year here. Our run of Destinie 2 (the code published by Insee; not Insee results) gives about 5, close to the shared value (4.95). Here everyone retires a full year later. In reality many people leave under other rules (long careers, disability) and those who wait get a higher pension. **Do not use this version to cost a change in the legal age;** `macro/` keeps the shared value.

## Known gaps

- **Still provisional** (marked in `population/tables.py` or beside the constant): share of couples with children by age, share retired by age, who lives outside the households described, and the yearly chances of leaving home, separating and forming a couple. Insee's census does not give the first by age; DREES publishes the second.
- Income tax about 15 % too high: too many tax units in the 30 % bracket. RSA too low and the in-work benefit too high (19 against 10 Md€): everyone entitled claims here, and very low incomes are too few.
- Wealth: the national total follows output and only each household's place changes. Inheritance tax is not taken off.
- About 4 % of people (care homes, student residences, relatives living with a family) are left out of the base year. Later years do not send anyone to a care home.
- Retired people do not work. Migration is a net flow of ordinary households.
- The very top is a model, not data: no published table describes the top 0.01 % household by household.

## Next

1. Correct the reaction to the legal age, with Destinie as the test.
2. Reduce the income-tax gap and model unclaimed benefits, then move the Atlas's household table to this population.
3. Let jobs and pay follow the macro model year by year, and the household totals feed the accounts.
