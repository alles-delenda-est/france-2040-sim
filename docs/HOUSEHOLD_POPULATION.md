# Household population and its life through time

**Status (26 December 2026): the base year is used by `policyengine-fr`, which keeps a copy and adjusts its weights. The path to 2056 is not used for any published result.** The Atlas still uses the older panel (`panel/`). Code: `src/france_2040/population/`. Tests: `tests/test_household_population.py`.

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

## Pay, unemployment and pensions

Corrected on 26 December 2026, each from a published figure. Tests check them.

| | Before | Now | Published |
|---|---|---|---|
| Ninth decile of yearly pay / median | 2.7 | 2.1 (set) | 2.0 (all employees), 2.1 (men), Insee 2023 |
| Median / first decile | 2.9 | 6.4 (set) | 6.4, Insee 2023 |
| People on unemployment insurance, millions | 1.1 | 2.5 | 2.6, Unédic 2025 |
| Pensions received, 2026, Md€ | 369 | 402 | about 401 paid to households in 2025 (COR), some of them outside this population |

- **Single parents** work less often and hold fewer senior jobs. Their jobs by number and age of children: next section but one.
- The former pay curve put too many people between 50,000 and 200,000 €, the main cause of the income-tax excess.

## Who works, and for how long

Corrected on 27 December 2026. Before, 11 % of every age group worked "part of the year" on top of
the people employed at a given date. Between 25 and 49 that left almost nobody out of work all
year, and there were too few workers under 25. Benefits for people without work were therefore
far too low.

| | Before | Now | Published |
|---|---|---|---|
| People who work at some point in the year, millions | 32.4 | 31.4 | about 32 (30.4 million wage boxes on 2024 tax returns, plus the self-employed) |
| At work at a given date, 25-49 | not known | 83 % | 82.8 %, Insee 2025 |
| 50-54 / 55-59 | not known | 84 / 81 % | 83.9 / 78.8 %, Dares 2025 |
| Men / women, 25-49 | not known | 88 / 80 % | 86.2 / 79.5 %, Insee 2025 |
| No work and no pension all year, 25-64, millions | 1.5 | about 4 | no figure read |

- Each person now has a number of **months worked**. Its average over the year gives Insee's employment
  rate. Benefits that follow recent income (RSA, in-work benefit) need it.
- **Without a partner, men work less** than average (80 % of men living alone here, against 90 %
  in a couple); women hardly differ (Insee, 2020 and 2022). Adults over 25 who live with their parents work
  less than people living alone: how much less is assumed.
- **Retired people over 65** work at Insee's rate (11 % at 65-69).
- **Still assumed,** accepted as provisional by Patrick on 27 December 2026: 40 % of jobseekers do not work at all in the calendar year (23 % have been looking for a year
  or more, Insee 2024); the share of the young who only work a few weeks; who among them receives unemployment benefit.

## Families: work, pay, diploma and housing by number of children

Corrected on 27 December 2026. Poverty hardly depended on the number of children here; in France it rises
steeply. Nothing below is fitted to poverty.

"Now": mean of three random draws (`python -m france_2040.population.family_table`). One draw is not enough for the smallest groups.

| | Before | Now | Published |
|---|---|---|---|
| Mothers in a couple at work, 25-49: 2 children, none under 3 | 80 % | 87 % | 86 % (Insee, 2020) |
| 3 or more, none under 3 / one under 3 | 85 / 68 % | 70 / 48 % | 69 / 42 % |
| Mothers without a partner, 2 children, none under 3 / one under 3 | 76 % / too few | 76 / 33 % | 70 / 31 % (2 or more) |
| Yearly pay of mothers below fathers': 0, 1, 2, 3 or more children | 14, 20, 23, 15 % | 14, 23, 30, 43 % | 14, 22, 30, 42 % (calculated from Insee) |
| Couples with a child under 18: 1 / 2 / 3 or more at home | 43 / 38 / 19 % | 33 / 45 / 23 % | 33 / 45 / 23 % (Insee, 2020) |
| Single parents with a child under 18, thousands | 2,460 | 1,876 | 1,985 in 2022, fewer children since |
| Single parents who own their home / in social housing | 45 / 22 % | 38 / 36 % | 37 / 36 % (Insee, 2024) |
| Couples with 3 children or more: same | 66 / 17 % | 57 / 27 % | 56 / 29 % |

- **Work.** Insee's activity and unemployment rates by sex, partner, number and age of children (2020) move people
  around the 2025 averages by age and sex, which do not change. The source has one line for single mothers of two
  or more. Lone fathers of a child under 3 are too few to be published.
- **Pay.** The gap by number of children is a calculation: published gaps at equal time and in hours (2022, private
  sector), split between parents as in 2017. The public sector is taken as the private.
- **Diploma.** Parents without a diploma have three children or more twice as often as the others (Insee, 2011).
  Diploma is read as a rank of the lasting trait that also drives pay. Its effect on jobs is taken out of Insee's rates by family, so as
  not to count it twice.
- **Family sizes** are now matched for families with a child under 18, single parents included. Before, one large family in
  six had only grown-up children, whose pay hid the parents'.
- **Housing** follows type of household as well as age.

**Check with Destinie 2** (Insee's pension model, private repository `Destinie-test-engine`), which follows careers and family links
and played no part in the settings. Both now show mothers' employment falling with a third child (by 8 points
in Destinie, 17 here) and the pay gap widening. The former population failed three checks of five. Levels are not
closer than before, since Insee's survey is followed where the two differ. Destinie has no household taxes or benefits: it cannot
check poverty.

**Tests:** `tests/test_families_by_size.py`, on three random draws. Each correction was switched off in turn: at
least one test failed every time.

## Use by policyengine-fr

`python -m france_2040.population.export FILE.csv.gz` writes the base year. policyengine-fr stores the file with this repository's commit and its checksum, applies the law and adjusts the weights. Its `docs/ASSUMPTIONS.md` §4.11 and following compare the result with official figures.

Capital income went from 80 to 68 Md€ on 27 December 2026. The file rebuilt with the family correction (commit `5a0bb75`) has it.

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

**Written before the corrections above and before policyengine-fr adopted this population.** The columns show the first version of this one and policyengine-fr's former one. Same law, three populations. Official: Insee, DGFiP and DREES, latest year read.

| | This population | policyengine-fr's own | Official |
|---|---|---|---|
| People, millions | 65.9 | 78.5 | 69.1 in all, about 66 in the households described |
| Aged 65 and over | 22 % | 27 % | 22 % |
| Oldest person | about 100 | 73 | |
| People with a pension of their own, millions | 15.6 | 21.3 | 16.4, care homes included |
| Living alone | 39 % | 24 % | 39 % |
| Records in the top 0.01 % (equivalent) | 500 | 19 | |
| Tax units at 0 / 11 / 30 / 41 / 45 %, millions | 10.7 / 19.9 / 7.4 / 0.50 / 0.08 | 11.9 / 24.7 / 5.3 / 0.24 / 0.02 | 13.1 / 20.9 / 6.9 / 0.43 / 0.06 |
| Capital income under the flat tax, Md€ | 80 (68 since 27 December) | 158 | 61 to 81 |
| CSG on earnings, Md€ | 112 | 112 | 110.7 |
| Income tax before credits, Md€ | 125 | 100 (set) | about 100 |
| RSA, Md€ | 5.0 | 2.6 | 12 |
| Ratio D9 / D1 of living standards | 3.5 | 3.4 | 3.5 (2023) |
| Poverty rate | about 13 % | 14 % | 15.4 % |

Facts about the top 0.1 % that were *not* used to build this population: 79 % live as couples (Insee: 82.3 %), mean age 57 (55.5), mean income 2.4 times the entry threshold (2.2). Insee counts tax units in 2022, this population counts households in 2026.

**Reported to policyengine-fr** ([PR 68](https://github.com/alles-delenda-est/policyengine-fr/pull/68)): its population applies the flat tax to all capital income subject to social levies, including income the flat tax does not reach, so one point brings about 1.6 Md€ instead of about 0.8. Its 45 % bracket holds about a third of the real number of tax units.

## Earnings at the top: two rankings, two shares

Insee's 1.9 % and the tax data look inconsistent but describe different groups. Insee ranks **employees by wage**. Tax data rank **households by total income**, and many of those are there because of dividends, not pay.

| Top 0.1 % | Share of all earnings | Declared earnings each |
|---|---|---|
| Ranked by wage, employees only (Insee, 2022) | 1.9 % | |
| Ranked by earnings, self-employed included (our estimate) | 2.4 % | |
| Households ranked by total income (tax data, 2024) | 1.5 % | 0.47 M€ |
| **This population, ranked by earnings** | 2.2 % (set, within 1.9 to 2.4) | |
| **This population, ranked by total income** | about 1.5 % | 0.47 M€ on average (set through the line above) |

- **2.4 %:** the self-employed are 8 % of people in work, 40 % of the top 1 % of earners and 48 % of the top 0.1 % (Insee). Adding them raises Insee's shares from 1.9 to 2.4 % and from 6.9 to 8.3 %, if their earnings have the same tail as employees'. "Wages" here stand for all earnings.
- **0.47 M€:** DGFiP's IRCOM file gives 0.365 M€ of declared wages for each of the 31,700 tax units with the highest reference income. Self-employment income is added in the proportion of DGFiP Analyses n° 8 (10.5 for 35.5).

Income as a whole is also spread as in the tax data, which were not used: tax units above 100,000, 50,000 and 30,000 € hold 21, 48 and 72 % of reference income here, and 21, 48 and 72 % in IRCOM.

Taxable or economic income? The definition does not explain the gap, since pay is the same in both. It matters for *who* is at the top: counting undistributed profits and unrealised gains, as in Haig-Simons income, brings in more business owners and lowers the share of pay further. This population uses taxable income.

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

## Legal age: better, still not good enough

Only people who retire at the legal age now wait for a new one. Those who leave earlier (long careers, disability: 35 % of new private-sector pensions in 2025) or later do not move. With one more year, 21 % of an age group waits, close to the 25 % or so who leave exactly at the legal age (CNAV figures for 2025, by difference). Those who wait get a pension 2 % higher per year (our estimate from the rules, 1 to 3 %). Neither figure was set on Destinie.

Change in pension spending, points of GDP, average of 129 pairs of runs (standard error 0.01 to 0.02), against our run of Destinie 2 (Insee's published code, not Insee results):

| | 2033-37 | 2043-47 | 2053-56 |
|---|---|---|---|
| One more year, here | -0.10 | -0.09 | -0.08 |
| Destinie (accepted gap) | -0.18 (0.03) | -0.16 (0.02) | -0.11 (0.02) |
| One year less, here | +0.12 | +0.08 | +0.07 |
| Destinie (accepted gap) | +0.13 (0.02) | +0.13 (0.02) | +0.09 (0.01) |

These runs predate the pay and pension corrections above. After most of them (before single parents' pay and unemployment benefit were last adjusted), 49 pairs of runs give -2.9, -3.2 and -1.5 Md€ for one more year (standard error 0.5, 0.9 and 1.0): the same conclusion, less precisely.

In euros, one more year saves about 3 Md€ a year, against 13 to 20 before and 4.95 in the shared values. The first version was three times too strong; this one is about half as strong as it should be for a rise. **Do not use it to cost a change in the legal age;** `macro/` keeps the shared value. The likely causes are the share retired by age, which is still provisional, and career lengths, which this population does not follow.

Also to correct: people made to wait work as often here (77 %) as others not yet retired. Some studies of the 2010 reform find fewer.

## Known gaps

- **Still provisional** (marked in `population/tables.py` or beside the constant): share of couples with children by age, share retired by age, who lives outside the households described, and the yearly chances of leaving home, separating and forming a couple. Insee's census does not give the first by age; DREES publishes the second.
- Income tax: on this population's own weights, policyengine-fr's law gives about 9 % more than the tax data, once untaxed pay is allowed for. The RSA is still too low (policyengine-fr, §4.12): adults hosted by relatives and the overseas departments, where many recipients live, are poorly described.
- Adult children who live with very old parents get an assumed pension in the exported file only.
- Too many poor among people living alone (28 % for 20 %), and still too few among large families: about 30 % of single parents of two or more for 39 %, 18 % of couples with three or more for 26 % (policyengine-fr, §4.17).
- Wealth: the national total follows output and only each household's place changes. Inheritance tax is not taken off.
- About 4 % of people (care homes, student residences, relatives living with a family) are left out of the base year. Later years do not send anyone to a care home.
- Retired people under 65 do not work. Migration is a net flow of ordinary households.
- The very top is a model, not data: no published table describes the top 0.01 % household by household.

## Next

1. Get the share retired by age from DREES and follow career lengths, so that the legal age passes the Destinie test.
2. Move the Atlas's household table to this population, through policyengine-fr once its version is merged and pinned here. Add disability benefits.
3. Let jobs and pay follow the macro model year by year, and the household totals feed the accounts.
