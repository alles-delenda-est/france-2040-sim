# Household population and its life through time

**Status (26 December 2026): the base year is used by `policyengine-fr`, which keeps a copy and adjusts its weights. The path to 2056 gives the year-by-year results ([DYNAMIC](DYNAMIC.md), [GOALS](GOALS.md)).** The older panel (`panel/`) is only a cross-check. Code: `src/france_2040/population/`. Tests: `tests/test_household_population.py`.

## What it does

- **Base year.** 10,500 households with real family structures (partner, up to five children with their ages, unrelated adults), jobs, pay, pensions, wealth, housing. It takes about 12 seconds to build.
- **Law.** policyengine-fr runs on it directly, through that repository's own code, in about 1 second.
- **Time.** Each year: deaths, children leaving home, separations, new couples, births, migration, job and pay changes, retirement, saving and inheritance. 2026 to 2056 takes about 2 seconds.

## Where the numbers come from

Insee's tables are imported by `population/import_insee.py` into `data/insee-demography.json`, with addresses and checksums:

- households by type and age, families by number of children, children at home by age (2023 census), applied to the 2026 population;
- people by place in the household and age (2010, 2015 and 2023 censuses);
- population, deaths, births and migration by age and year to 2070 (projections 2026, central case);
- deaths by twentieth of living standards (2020-2024).

The base year meets more than 60 of these targets at once. Other sources are named in `population/tables.py`.

## Pay, unemployment and pensions

Corrected on 26 December 2026, each from a published figure. Tests check them.

| | Before | Now | Published |
|---|---|---|---|
| Ninth decile of yearly pay / median | 2.7 | 2.1 (set) | 2.0 (all employees), 2.1 (men), Insee 2023 |
| Median / first decile | 2.9 | 6.4 (set) | 6.4, Insee 2023 |
| People on unemployment insurance, millions | 1.1 | 2.5 over the year; since 31 December 1.9 at any time, 4.2 over the year | 2.6 at any time, half of whom also work in the month, Unédic 2025 |
| Pensions received, 2026, Md€ | 369 | 402 | about 401 paid to households in 2025 (COR), some of them outside this population |

- **Pay by age, part of the year, survivors' pensions:** corrected on 31 December ([below](#low-pay-and-poverty-by-type-of-household-31-december-2026)).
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
- How many people of 25 and over work part of the year was assumed too, and too low: see the next section.

## Low pay and poverty by type of household: 31 December 2026

Too many people alone and couples without a child were poor here, too few families. Five causes, each corrected with a published figure, in part only for work during part of the year. **Poverty is not fitted: it is the test.**

| | Before | Now | Published |
|---|---|---|---|
| Mean yearly pay, share of the mean: under 25, 25-39, 40-49, 50-54, 55 and over | 0.45 / 0.87 / 1.09 / 1.29 / 1.28 | 0.43 / 0.94 / 1.13 / 1.24 / 1.14 | 0.41 / 0.94 / 1.17 / 1.24 / 1.15 (Insee, 2023) |
| At work all year, among those who work, 24-62 | 90 % | 80 % | 71 % of private employees, 2019; no figure read for the others, who hold steadier jobs |
| Lowest fifth of yearly pay, among those who worked 1-4 / 4-8 / 8-12 months / all year | 97 / 87 / 65 / 13 % | 69 / 57 / 33 / 12 % | 75 / 66 / 22 / 9 % (the same source; low for two years running) |
| Mean unemployment benefit, gross, months without work | 2,000 € | 1,600 € | 1,337 € (rights in September 2025, France Travail, quoted by [Unédic](https://www.unedic.org/publications/comprendre-le-montant-dindemnisation-chomage)). Still too high here: the same total spending goes to fewer people, because those paid while they work are not modelled |
| Survivor's pension, women / men, a month in 2026 | 710 / 710 € | 900 / 440 € | 780 / 381 € at the end of 2020 (DREES), raised by 15 % |
| Supplement to the disability benefit for independent living | none | 104.77 € a month | the law (policyengine-fr) |

Sources: Insee, *Revenu salarial*, 2023 (8733097); Insee-Dares, *Emploi, chômage, revenus du travail* 2024, dossier 3, table 1; DREES, *Les retraités et les retraites* 2025, sheets 3 and 5.

**Poor people by type of household, %** (law of 2025, base year, one draw; a small group moves by 1 to 2 points from one draw to the next):

| | Before | Now | Insee, 2024 |
|---|---|---|---|
| Alone, under 65 | 26.7 | 24.3 | 20.2 |
| Lone parents, under 65 | 27.2 | 27.5 | 34.0 |
| Couples without a child, under 65 | 12.7 | 10.9 | 6.9 |
| Couples with children | 11.2 | 11.4 | 14.3 |
| 65 and over, no partner | 19.9 | 18.0 | 17.0 |
| 65 and over, couples | 5.4 | 6.6 | 6.7 |
| **Everyone** | 14.7 | 14.4 | 15.4 |

People alone, childless couples and people of 65 and over are closer to Insee. Families hardly move: less than one draw varies. The total is a little further: two errors that offset each other were not the same size.

**What remains.** Living standards spread too much among people alone, too little among large families: many of them are poor here, but not enough. Of the
people alone without any work in the year, three quarters are poor here. Insee does not publish the same group. We have not found a published figure that would settle it.

## Parents without a job: 1 January 2027

Too few families had no parent at work: 9 % of children under 18, for 12 % published. Two partners were out of work together hardly more often than by chance, and
too many lone parents worked. Both are now set on Insee's figures. **Poverty is still not fitted.**

| Children under 18 whose parents have no job, % | Before | Now | Aim for 2025 | Published, 2019 |
|---|---|---|---|---|
| All | 9.4 | 11.5 | 11.3 | 12.2 |
| With a couple | 3.8 | 5.2 | 5.0 | 6.2 |
| With one parent | 28.3 | 33.0 | 33 | 35.4 |
| One / two / three children or more at home | 9.7 / 7.6 / 11.5 | 11.8 / 7.3 / 16.6 | 11.4 / 7.7 / 16.5 | 12.3 / 8.3 / 17.8 |

Source: Insee, *France, portrait social* 2020, [Un enfant sur huit n'a aucun parent en emploi](https://www.insee.fr/fr/statistiques/4797654). The aim moves the figure of 2019 as it moved with employment between 2015 and 2019 [calculated]. Mean of three draws before, six now.

**Poor people by type of household, %** (law of 2025, base year, mean of four draws):

| | Before | Now | Insee, 2024 |
|---|---|---|---|
| Lone parents, under 65 | 28.1 | 29.8 | 34.0 |
| Couples with children | 11.0 | 11.5 | 14.3 |
| - three children or more | 18.0 | 19.2 | 25.5 |
| Couples without a child, under 65 | 11.5 | 11.6 | 6.9 |
| Alone, under 65 | 24.5 | 24.5 | 20.2 |
| **Everyone** | 14.4 | 14.8 | 15.4 |

Lone parents of three or more: the change (17 points less than the first table by family) was set on the children's figures. Together, mothers alone with two or more children are at work about as often as Insee says (72 for 70 %).

**What remained then.** Too few poor among lone parents and large families, too many among childless couples and people alone; the next section explains part of it. The link between partners is set for parents only: no figure read for the others.

## Weights that leave families where the census puts them: 1 January 2027

policyengine-fr adjusts the weight of each household so that taxes and pay meet their published totals. The population gives 7.5 % too much income
tax, and the weights absorbed it by moving families up the income scale and people alone down. **In this file 23 % of children are poor; after the
weights, 18 % were, and 22 % are now.** Since policyengine-fr #86 and #87 the weights hold each type of household, children, people at work, owners and households without income in each of the nine lower tenths (its `docs/ASSUMPTIONS.md` §4.24).

**Poor people by type of household, %** (law of 2025, base year, mean of the same four draws; they are not the draws of the section above, so "Before" differs a little from "Now" there):

| | Before | Now | Insee, 2024 |
|---|---|---|---|
| Alone, under 65 | 24.2 | 19.3 | 20.2 |
| - at work or paid unemployment benefit | 16.8 | 12.8 | 13 (2021) |
| Lone parents, under 65 | 29.7 | 30.4 | 34.0 |
| Couples with children | 11.6 | 14.9 | 14.3 |
| - one / two / three children or more | 7.9 / 9.6 / 19.6 | 9.3 / 11.7 / 27.4 | 7.6 / 9.0 / 25.5 |
| Couples without a child, under 65 | 10.5 | 10.8 | 6.9 |
| 65 and over: no partner / couples | 18.0 / 6.1 | 14.1 / 5.5 | 17.0 / 6.7 |
| **Everyone** | 14.6 | 15.2 | 15.4 |
| Gini | 0.303 | 0.309 | 0.302 |

Worse: people of 65 and over, couples with one or two children, the Gini, and housing benefit (15.1 Md€ instead of 15.3, for 16.4 paid). Poverty now mostly tests this file, no longer the weights.

**Children by work of the parents** (same four draws; the work of part-year workers counted by month), beside [Insee, 2021](https://www.insee.fr/fr/statistiques/7941395):

| | Share of children, % | Insee | Poor, % | Insee |
|---|---|---|---|---|
| Couple, both at work | 53 | 52 | **8.3** | 4.3 |
| Couple, one at work | 21 | 21 | 34 | 32 |
| Couple, none | 4 | 5 | 69 | 70 |
| Lone parent at work | 16 | 13 | 21 | 21 |
| Lone parent without work | 7 | 6 | **67** | 80 |

Insee leaves out 4 % of children, in other households. The split by work is close, with somewhat too many children of lone parents. Poverty is close in three groups of five.
**Too many children of two working parents are poor here,** and too few of those whose lone parent has no work. Working couples are poor here when one of them earns very little: 6 % of people who work
all year have less than half a minimum wage. Whether that is too many, we do not know: no figure read.

## Small pensions: 1 January 2027

Each sex's pensions followed one narrow curve, so very small ones hardly existed: 1.4 % of retired women had less than 500 € a month of their own. Few people could receive the minimum old-age
benefit (ASPA). For people already retired in the base year, the shape now comes from DREES (*Les retraités et les retraites* 2025, [sheet 5](https://drees.solidarites-sante.gouv.fr/sites/default/files/2025-07/Fiche%2005%20-%20Le%20niveau%20des%20pensions.pdf)).

| Own pension, gross, end of 2020, living in France | Women | Men |
|---|---|---|
| Under 1,000 € | 49 % | 15 % |
| Over 3,000 € | 3 % | 14 % |
| Under 500 €, living abroad included (DREES open data, read second-hand) | 24.4 % | 9.8 % |
| Under 500 €, living in France [calculated, provisional] | 21 % | 4 % |

The last line takes off 1.1 million people abroad: two thirds of them men, three quarters under 500 € [assumed].

**Check.** The curve is set on these shares alone. It then gives four of DREES's figures on which it was not set: mean of 1,518 € (1,532), women 41 % below men (40), 3.1 % of men over 4,500 € (3.3),
0.9 % of all over 5,150 € (1).

**Who has them.** Two findings decide, apart from sex:

- *Marital status* ([IPP](https://www.ipp.eu/le-systeme-de-retraite-doit-il-tenir-compte-du-couple/), pensions begun in 2020, net): married women 1,330 € a month, divorced and single ones 1,500 to 1,600; married men 2,160, divorced 1,830, single 1,360.
- *The partner* ([COR, October 2026](https://www.cor-retraites.fr/sites/default/files/2026-10/Doc_01_Note%20pr%C3%A9sentation%20g%C3%A9n%C3%A9rale_2026_10.pdf)): whatever their own pension, 30 % of men have a wife with a small one. So a woman's short career is drawn almost apart from the skill that partners share.

| In the population | Before | Now | Published |
|---|---|---|---|
| Women under 500 / 1,000 € (of 2020, with legal rises) | 3 / 36 % | 16 / 41 % | 21 / 49 % |
| Men, same | 0.2 / 9 % | 4 / 13 % | 4 / 15 % |
| Women / men over 3,000 € | 2.6 / 17.1 % | 5.5 / 18.6 % | 3 / 14 % |
| Alone and not widowed against married: women / men | 1.04 / 1.02 | 1.13 / 0.79 | 1.17 / 0.76 |
| People in couples under 922 €: partner over 3,293 € (pensions of 2024, COR as quoted in the press) | 8 % | 14 % | 26 % |
| People in couples over 3,293 €: partner under 922 € | 9 % | 23 % | 24 % |

**Why too few small ones remain.** Pensions add up to the national total, which gives a mean a tenth above DREES's with legal rises. We do not know which is wrong: the number of pensioners described or the total. Putting the
excess on large pensions was tried: small ones are then right, but 7 % of women are over 3,000 €, and mean income by tenth moves away from tax returns.

**Not changed:** people who retire after 2026 still get a pension from their career and pay, with fewer very small ones, and no link with marital status. Small pensions therefore become rarer over time here, perhaps too fast.

**Poor people by type of household, %** (law of 2025, base year, mean of four draws; not fitted):

| | Before | Now | Insee, 2024 |
|---|---|---|---|
| 65 and over: no partner / couples | 14.1 / 5.5 | 19.9 / 8.2 | 17.0 / 6.7 |
| Alone, under 65 | 19.3 | 19.3 | 20.2 |
| Lone parents, under 65 | 30.4 | 30.7 | 34.0 |
| Couples with children | 14.9 | 14.2 | 14.3 |
| Couples without a child, under 65 | 10.8 | 10.7 | 6.9 |
| **Everyone** | 15.2 | 15.8 | 15.4 |
| Gini | 0.309 | 0.312 | 0.302 |
| ASPA, Md€ (4.9 paid) | 0.7 | 1.5 | |

Too few people of 65 and over were poor; now too many are, by about as much. The Gini is further away. We keep the change because pensions themselves are closer to DREES's figures, and because a reform of small pensions or of the ASPA
could not be read before. Two other gaps grow: men of 25 to 49 at work at a given date, 84.4 % (85.3 before, Insee 86.2), and lone mothers of two children, 81 % (78 before, Insee 70, about 80 records a draw). The weights that restore
income by tenth are the likely cause [not measured apart]. Measured by policyengine-fr, whose weights differ, the same file gives 16.3 and 7.1 % at 65 and over, and 15.4 % for everyone.

## Poverty and number of people at work: Insee's tables for 2023

Insee's file on poverty in 2023 (survey ERFS, [tables TP13 and TP19](https://www.insee.fr/fr/statistiques/8731697)) gives what was missing above. Here, somebody who works part of the year counts in part as at work. Mean of four draws:

| Poor, % (people, millions) | None at work | Insee | One | Insee | Two or more | Insee |
|---|---|---|---|---|---|---|
| Alone | 29 (6.6) | 27 (6.6) | 10 (5.3) | 10 (5.0) | | |
| Couples without a child | **11** (8.1) | 8 (7.9) | 11 (4.0) | 8 (2.9) | 5 (4.0) | 3 (4.7) |
| Couples with children | **35** (2.3) | 62 (1.3) | 24 (7.7) | 30 (6.1) | 7 (18.9) | 5 (19.9) |
| Lone parents | **46** (2.9) | 72 (1.5) | 18 (5.1) | 24 (3.5) | | 13 (1.1) |

The gaps in bold for families come partly from grown children's jobs, which are not counted here: a family living on a child's pay is "none at work". By the parents' work alone, children under 18 compare better (Insee's groups put together from TP19 [calculated]):

| Poor children, % | Here | Insee, 2023 |
|---|---|---|
| Couple, both at work | **8.7** | 5.4 |
| Couple, one at work | 30 | 35 |
| Couple, none | 71 | 77 |
| Lone parent at work / without work | 22 / 70 | 25 / 83 |

**Too many children of two working parents are still poor here, by 3 points** (not 4, as written above from the figures of 2021). Two thirds of them have a parent who works part of the year only. Not corrected: nothing read says how the pay of
one partner goes with the other's months of work.

## Families: work, pay, diploma and housing by number of children

Corrected on 27 December 2026. Poverty hardly depended on the number of children here; in France it rises
steeply. Nothing below is fitted to poverty.

"Now" (1 January 2027): mean of three random draws (`python -m france_2040.population.family_table`). One draw is not enough for the smallest groups.

| | Before | Now | Published |
|---|---|---|---|
| Mothers in a couple at work, 25-49: 2 children, none under 3 | 80 % | 89 % | 86 % (Insee, 2020) |
| 3 or more, none under 3 / one under 3 | 85 / 68 % | 72 / 39 % | 69 / 42 % |
| Mothers without a partner, 2 or more children, none under 3 / one under 3 | not measured | 72 / 36 % (the second on about 80 people a draw) | 70 / 31 % |
| - 2 children / 3 or more, none under 3 | 76 % / not measured | 78 / 59 % | not read separately |
| Yearly pay of mothers below fathers': 0, 1, 2, 3 or more children | 14, 20, 23, 15 % | 15, 22, 30, 45 % | 14, 22, 30, 42 % (calculated from Insee) |
| Couples with a child under 18: 1 / 2 / 3 or more at home | 43 / 38 / 19 % | 32 / 45 / 23 % | 33 / 45 / 23 % (Insee, 2020) |
| Single parents with a child under 18, thousands | 2,460 | 1,920 | 1,985 in 2022, fewer children since |
| Single parents who own their home / in social housing | 45 / 22 % | 37 / 38 % | 37 / 36 % (Insee, 2024) |
| Couples with 3 children or more: same | 66 / 17 % | 58 / 27 % | 56 / 29 % |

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

## Property and income: who owns what

Corrected on 27 December 2026. Property was a fixed share of wealth, so the largest properties and the largest
portfolios, whose income makes the highest incomes, were in the same hands. Any property tax reform looked far too good for the richest 0.1 % by income.

**What changed** (`households.py`). (1) Among people of the same age, wealth follows income per person more closely than
before at the top: that link was too *weak* in the top tenth. From 27 to 29 December it was made close for everybody, which was wrong: see "Homes by income" below. (2) Among owners, the same amounts of property are then handed out again,
with a looser link to wealth. (3) Rents follow property, no longer wealth. Financial wealth is adjusted so that total wealth keeps Insee's thresholds.

Measured with policyengine-fr's law, 2025 (branch of its §4.19), mean of three draws; one draw varies by 1 to 3 points:

| | Before | Now | Published | Use |
|---|---|---|---|---|
| Tax units in the top 0.1 % by income and by property, thousands | 19.3 | 6.1 | 6.9 (2022) [1] | **set** |
| Property wealth tax paid by the top 0.1 % by income | 45 % | 22 % (19 to 23) | 15 % (2022) [1] | **set, not reached** |
| Households in the top tenth by wealth and by standard of living | 2.6 % | 5.1 % | 5.3 % (2021) [2] | **set** |
| Of these, in the top twentieth both ways | 46 % | 45 % | 45 % [2] | test |
| Income below which are 20 / 40 / 60 / 80 % of payers, thousands of € | 80 / 101 / 179 / 340 | 70 / 93 / 123 / 212 | 62 / 98 / 146 / 257 (2022) [3] | test |
| Mean income by bracket of property, thousands of € | 149 / 472 / 1,197 / 5,684 | 165 / 289 / 488 / 1,490 | 208 / 411 / 858 / 2,539 (2022) [3] | test, missed |

[1] National Assembly, inquiry report n° 3056 (2026), pp. 21 and 143-144, from DGFiP: read. [2] Insee, *France, portrait social* 2025, "Les ménages à haut patrimoine et
haut niveau de vie", figure 1: read; gross wealth there, net here, and our living standard is before tax.
[3] Comité d'évaluation des réformes de la fiscalité du capital, October 2023, tables A17 and A23: taken from policyengine-fr's documentation, not read again.

- **Why 22 % and not 15 %.** A looser link would lower it, but also the number of tax units rich both ways, already
  below the published one, and the income of payers in the upper brackets, already too low. The value kept lies between.
  Part of the gap is one of definition: the 0.1 % with the most property pay 49 % of the tax in the report, 61 % here by bracket.
- **The report also prints** that 81, 9 and 7 % of the top 10, 1 and 0.1 % by property are in the same group by income. This contradicts
  its own 6,900 out of 40,750 (17 %). Not used.
- **Financial wealth: left as it is.** 48 % of the 0.1 % with the most of it are in the top 0.1 % by income. No published figure was found to judge.
  The taxed income it brings is set on tax data.
- **Property, wealth and income taken alone** do not move: Insee's wealth thresholds are met within 3 %, except the lowest.
- **Over time** the top stays loose: 4,000 to 6,000 tax units rich both ways up to 2056. In the top tenth the link weakens, from 5.1 % of
  households to about 3.6 % in 2040 and 2.7 % in 2056. The cause seems to be old people, whose income falls while they keep saving: between 40 and 59 the link holds. Since the correction of savings: 4.1 % in 2040 and 3.7 % in 2056.

**Records.** Most payers are outside the top 1 % by income, where one record stands for up to 4,755 households. A tenth of the records of each income group is
now kept for the 1 % of households with the most property, with smaller weights. Group sizes and totals do not change;
the other records of the bottom 90 % weigh about 10 % more, so poverty is slightly noisier.

## Homes by income

Corrected on 29 December 2026. **The fault:** on 27 December one close link between income and wealth (0.80) replaced a loose one. It was set on the top tenth
only. Below, it left almost no low-income household owning its home: 1.1 million poor tenants too many, and housing benefit of 19.6 Md€ for 16.4 paid. It was in the
Atlas's household section on 28 and 29 December.

**Now** the link is loose for most people (0.30) and closer for the richest quarter (slope 1.8 from 0.7 standard deviation above the mean). Three
settings, on the figures marked **set**. Mean incomes here are before tax and benefits, those published after.

| Share of households who own their home, by quarter of standard of living | Poorest | 2nd | 3rd | Richest | Use |
|---|---|---|---|---|---|
| Insee, survey of 2015 ([5371267](https://www.insee.fr/fr/statistiques/5371267?sommaire=5371304)) | 36 % | 53 % | 69 % | 82 % | **set** |
| With the close link | 15 % | 57 % | 73 % | 90 % | |
| Now, 2026 | 33 % | 58 % | 64 % | 82 % | |
| Now, 2040 / 2056 | 31 / 34 % | 56 / 57 % | 67 / 68 % | 83 / 85 % | test |

| Share of people, students living alone left out | Poor | Up to the 4th tenth | Above | Use |
|---|---|---|---|---|
| Social tenants: DREES, survey of 2019 ([sheet 1](https://drees.solidarites-sante.gouv.fr/sites/default/files/2023-09/MS2023-Fiche%2001%20-%20Les%20caract%C3%A9ristiques%20des%20personnes%20pauvres%20et%20des%20personnes%20modestes.pdf)) | 37 % | 25 % | 6 % | test |
| with the close link / now | 54 / 35 % | 25 / 23 % | 5 / 10 % | |
| Private tenants and people housed for free: DREES | 36 % | 29 % | 19 % | test |
| with the close link / now | 36 / 32 % | 30 / 22 % | 13 / 15 % | |

- **Housing benefit**, set nowhere: 16.1 Md€ when this was written (15.6 to 16.4 in four other draws), 15.1 since 1 January 2027; 16.4 paid in 2025.
- **The top is as good or better:** 5.2 % of households in the top tenth both ways (5.3 published); about 4,700 tax units in the top 0.1 % both by income and by property (6,900); 15 % of the
  property wealth tax paid by the top 0.1 % by income (15). Payers' incomes: 72, 100, 137 and 236 thousand € (62, 98, 146 and 257), closer than before and not used to set anything.
- **Couples** lead in the order of wealth by 0.60 standard deviation instead of 0.35. The closer link at the top had cut their share of the top 0.1 % of incomes from 80 to 75 % (Insee: 82 %); it is 79 % again.
- **Large properties:** the 1, 0.1 and 0.01 % of households with the most property get at least 4, 3 and 10 % of the records of their income group, with smaller weights. The 2,300 tax units above 10 M€, who pay a fifth of the
  property wealth tax, had 80 records; they have about 200.
- **Over time** private tenants no longer drift away: their median income goes from 76 to 84 % of everybody's by 2040 and stays there. It gained 18 % before, 10 % now.
- **Left:** social tenants a little too numerous above the 4th tenth, private ones too few.
- **A second fault, in our tools:** `on_policyengine_fr` was meant to apply the law to the population of the day, but read the file kept by policyengine-fr. The
  test that would have caught the first fault therefore passed. Published results do not use that function.

## Who lives with whom

Corrected on 27 December 2026. People under 30 living alone went from 1.86 to 2.87 million between 2026 and 2040. **Causes:** yearly chances of leaving home
and of forming a couple were assumed, and too high; people sharing a home were never replaced; young people who leave
France were not taken out; the starting population had too few people of 18 and 19 at their parents' and too many in a couple.

**Where the chances come from now** (`living.py`):

- **Leaving home, forming a couple, sharing a home:** calculated from Insee's censuses of 2010 and 2015. People of 20-24 in 2010 are those of 25-29 in 2015: the change
  gives the yearly chances. Our calculation, on published tables. Since 30 December they also move with time (next section).
- **Separations by age:** Insee's panel, 2014-2020: 8.3 % a year under 30, 3.8, 2.8, 2.5 % at 30, 40 and 50, then 1.4 and 1.0 %. Published for Île-de-France only;
  its total, 2.7 %, is close to that of France (2.6 %, 425,000 a year in 2011-2014). More often with a child under 18, so that half of separations are in families, as published.
- **Single parents who form a couple again:** 40 % in four years (Insee, 2019), extended by us to twelve.
- **Births by rank:** 43 % first, 35 % second, 15 % third, 7 % beyond (Insee, births of 2012), assumed constant.
  Before, families with two children or more fell faster than children.
- **Arrivals and departures** follow Insee's net balance by age: children and people of 25 to 40 arrive, people of 17 to 24 leave.
- **The start** follows the 2023 census by place in the household and age (table MEN7), which replaces an assumed profile of people living elsewhere.

| Yearly chance | 18-19 | 20-24 | 25-29 | 30-34 | 35-39 | 40-49 | 50-59 | 60 and over |
|---|---|---|---|---|---|---|---|---|
| Leaving home: before | 10 % | 20 % | 26 % | 12 % | 12 % | 12 % | 12 % | 12 % |
| now | 16 % | 13 % | 22 % | 11 % | 5 % | 5, then 3 % | 3 % | 3 % |
| Forming a couple, without partner: before | 14 % | 14 % | 29 % | 26 % | 26 % | 16 % | 8 % | 8, then 1 % |
| now | 18 % | 18 % | 27 % | 15 % | 13 % | 6 % | 6 % | 4 % |

*The two tests below are those of 27 December. See the next section and [BACKTEST.md](BACKTEST.md) for the present rules.*

**Test 1: 2015 to 2023.** The rules start from 2015 with the observed births, deaths and arrivals (tool of the branch `feat/backtest`; before: ten draws, now: three).

| Error in 2023 | Before | Now |
|---|---|---|
| Households, millions | +0.36 | +0.28 |
| People alone under 40 / 40-64 / 65-79 / 80 and over, millions | +0.29 / -0.65 / +0.14 / +0.40 | +0.02 / +0.19 / -0.03 / +0.18 |
| Couples without a child / with one, millions | +0.72 / +0.12 | +0.12 / -0.22 |
| Single parents, millions | -0.33 | -0.05 |
| Homes shared by people who are not a family, millions | -0.32 | +0.08 |
| Living with their parents at 20-24 / 25-34, points | -10.6 / -5.4 | -5.9 / -1.4 |

**Test 2: Insee's projection** (Insee Focus n° 317 and SDES, 2024, central scenario; SDES covers metropolitan France in 2020, 2030 and 2050, straight lines between).
Not used to set anything. Millions; mean of four runs for "now", one run for "before".

| | 2026 before / now | 2040 before / now | Change 2026-2040 before / now | Projection | 2050 now | Projection, 2026-2050 |
|---|---|---|---|---|---|---|
| All households | 31.7 / 31.7 | 35.3 / 34.7 | +11 / +9 % | +7 % | 35.2 | +8 % |
| Alone, 30 or less | 2.03 / 2.16 | 3.16 / 2.41 | +56 / +12 % | +6 % | 2.11 | +6 % |
| Alone, 31 to 60 | 4.60 / 4.47 | 3.82 / 5.08 | -17 / +14 % | +10 % | 5.24 | +15 % |
| Alone, over 60 | 5.82 / 5.82 | 8.17 / 7.58 | +40 / +30 % | +17 % | 8.25 | +27 % |
| Single parents | 3.18 / 3.18 | 2.72 / 3.04 | -14 / -4 % | +9 % | 2.88 | +14 % |
| Couples with a child at home | 7.43 / 7.43 | 6.55 / 5.87 | -12 / -21 % | -5 % | 5.61 | -8 % |
| Families with two children under 18 or more | 4.3 / 4.3 | not measured / 3.6 | -28 (code review) / -16 % | none; children under 18: -18 % | 3.4 | |

People under 30 alone: 1.96 million in 2026, 2.23 in 2040, 1.95 in 2050, 1.74 in 2056. Insee's projection stops in 2050.

**Reading the gaps.** That projection rests on the population projected in 2021, with 1.8 children per woman; ours follows Insee's of 2026, with 1.45. Hence far fewer families here.
It also extends the trend of 2008-2018 towards living alone; our chances are constant.

**What remains wrong**

- **Too many people alone over 60, and 0.8 million households too many in 2040**: nobody enters a care home yet (branch `feat/care-homes-jobs-savings`).
- Leaving home between 20 and 24 was still too early: corrected on 30 December (next section).
- Still assumed: how long people share a home, the share of children who stay with their mother (75 %), births to women without a partner,
  the shape of the time between children, and that people under 18 all live with a parent.
- Rank of birth is read from the children at home, so a mother whose eldest has left counts as having fewer.
- Couples hosted by relatives are not described; adults hosted by a family are counted beside since 31 December ([below](#the-remaining-population-gaps-31-december-2026)).

**Tests:** `tests/test_property_and_living.py`. Each correction was undone in turn (eight trials): at least one test failed every time.

## How couples form: corrected on 30 December 2026

The blind test ([BLIND_TEST.md](BLIND_TEST.md)) found too few couples, too many single parents and too many couples over 80. Three faults, in `population/dynamics.py`:

| Fault | Now |
|---|---|
| As many couples formed as the smaller of the numbers of men and women ready to: about 13 % below the census chances | Half of all people ready to form one, men and women in equal numbers |
| Single parents form a couple less often, but the chance of the others was not raised | The mean at each age is that of the census |
| After 70, people without a partner formed a couple as often as at 60 (4 % a year) | Less often, and less for women than for men: Ined's figures since 31 December ([below](#the-remaining-population-gaps-31-december-2026)) |

**The chances now move with time** (`living.py`). The same calculation on three pairs of censuses gives multiples of the chances of 2010-2015:

| | 2006 to 2010 | 2010 to 2015 | 2015 to 2023 | A year |
|---|---|---|---|---|
| Leaving home | 1.08 | 1 | 0.93 | -1.35 %, then constant from 2019: nothing says how it goes on |
| Forming a couple | 1.08 | 1 | 0.90 | -1.6 % to 2023 |

**After 2023, couples go on becoming rarer, more slowly than before.** Patrick decided this on 30 December 2026. *Half* the past pace, 0.8 % a year, is our reading of it, which he confirmed. (The past pace was first measured at 1.0 %: a fault in the files, [below](#lone-parents-and-the-ages-of-children-31-december-2026).) The two other paths are a variant (`DynamicsSettings.couples`):

| Mean of three draws, millions | 2026 | 2040: constant / **central** / past pace | 2056: constant / **central** / past pace |
|---|---|---|---|
| Households | 32.0 | 34.0 / **34.4** / 34.7 | 34.1 / **35.0** / 35.8 |
| People living alone | 12.6 | 14.6 / **15.2** / 15.7 | 15.4 / **16.8** / 18.2 |
| Single parents | 3.2 | 2.9 / **3.1** / 3.2 | 2.7 / **3.1** / 3.3 |
| Couples without a child at home | 8.1 | 9.3 / **9.0** / 8.7 | 9.4 / **8.6** / 7.9 |
| Couples with a child at home | 7.5 | 6.6 / **6.4** / 6.3 | 6.0 / **5.8** / 5.7 |
| Home owners, % of households | 59.0 | 60.3 / **59.9** / 59.5 | 61.8 / **60.5** / 59.4 |

This table is that of 31 December, all corrections included. The comparison with Insee's projection is [below](#the-remaining-population-gaps-31-december-2026).

**Limits.** Separations stay constant, with a panel that starts in 2014. The census of 2006 is the first of the new kind: its comparison with 2010 is fragile. Couples of the same sex are not described.
Tests: `tests/test_property_and_living.py`.

## Deaths and new couples, women and men apart: 30 December 2026

People alone over 60 grew twice as fast here as in Insee's projection. By age, nearly all of the gap was men of 75 and over. The two tests on the past showed the same fault. Three rules were wrong:

| Fault | Now |
|---|---|
| A death depended on sex, age and living standard, not on having a partner | People without a partner die more often from 40 on (`population/partner_deaths.py`, table below) |
| Women and men had the same chance of forming a couple at each age | One chance each, by the same calculation on the women and the men of the censuses of 2010 and 2015. After 60, men's is three times women's |
| Adult children who leave home were half daughters, half sons at every age | Daughters leave earlier, as in the census: at 30-34 in 2015, 75,000 daughters and 182,000 sons still lived with a parent |

Lone parents: their lower chance of forming a couple was one figure for both sexes. It is now 0.75 of that of other women for mothers, 0.94 of that of other men for fathers (Insee, *Femmes et hommes, l'égalité en
question*, 2017, sheet 1.2, from the Épic survey: six years after separating at 35-49, 30 % of mothers and 36 % of other women are in a couple again; 50 and 52 % of men).

**Death rate without a partner, over the rate with one.** Our calculation from Insee's deaths by marital status and population by way of living, 2019 and 2022, less residents of care homes:

| Age | 40-49 | 50-59 | 60-64 | 65-69 | 70-74 | 75-79 | 80-84 | 85 and over |
|---|---|---|---|---|---|---|---|---|
| Men | 3.5 | 3.3 | 3.0 | 2.6 | 2.2 | 1.7 | 1.4 | 1.1 |
| Women | 2.7 | 2.6 | 2.3 | 1.9 | 1.6 | 1.2 | 1.0 | 1.0 |

The two years agree within 0.2, up to 85. The last column is calculated on 85-89. The total number of deaths by sex and age, and the gap between rich and poor, stay as published: the three hold together, none is added on top of another. The ratio is
a difference between groups, not the effect of living alone: people in poor health also find a partner less often.
**From 75, the figures depend on how care-home residents are taken out**, and so on how often they die. With deaths of residents 20 % higher or lower, women of 75-79 go from 1.1 to 1.3 and men of 80-84 from 1.25 to 1.5.
For women of 80 and over, the calculation gives *fewer* deaths without a partner (0.9, then 0.7); with residents left in, more (1.4, then 1.1). We assume no difference.

**A check nothing forces.** The chances of women and of men come from separate calculations. Applied to 2026, they give 502,000 to 505,000 women and 501,000 men, by draw, who form a couple.

**People alone, error of the simulated change, thousands** (ten draws, observed deaths, births and arrivals; before / now; one draw varies by 40 to 100):

| | 2015-2023 | 2006-2015 |
|---|---|---|
| Men of 65 and over | +188 / +63 | +233 / +120 |
| Women of 65 and over | +10 / +49 | +107 / +144 |
| Men, sum of the errors of seven age groups | 495 / 238 | 470 / 312 |
| Women, the same | 609 / 495 | 562 / 437 |

Men are clearly better; women of 65 and over slightly worse, within the noise. With the deaths and arrivals *known in 2015*, people alone over 65 do not improve ([BACKTEST](BACKTEST.md)). Both periods had been seen
before: this is a mend, not a blind test. *Measured before the corrections of the next section.*

**What remains.**

- **Beside Insee's projection for 2040**, by age (one-adult households, SDES simulator, with the overseas departments): equal in 2030 (8.5 million people of 55 and over in both), then 9.9 million here for 9.5. Men of 75 to 84: 32 % here, 23 % there.
  That projection goes from 27 % of men at 55-74 in 2030 to 24 % at 75-84 in 2050: it extends the trend of each age, not of each generation. We think this explains part of the gap. Not shown.
- **Women of 40 to 54:** too many alone and too few lone mothers. Explained in part on 31 December: next section.
- Couples of the same sex are not described. Before 40, deaths do not depend on having a partner.

Tests: `tests/test_partner_deaths.py`, `tests/test_property_and_living.py`.

## Lone parents and the ages of children: 31 December 2026

The simulation had too few lone mothers of 40 to 54 and too many of 55 to 64, in both tests on the past. Three faults:

| Fault | Effect | Now |
|---|---|---|
| **Mothers too old.** Ages of children were drawn from a rule of ours | Teenagers had mothers 33 years older than them; one in six had a mother more than 40 years older | Drawn from, then fitted to, Insee's births by age of the mother, for each year since 1975 (table T48bis): 30 years, and 3 to 4 % |
| **Lone parents by the wrong age.** Since the census of 2016, a working child who lives with a retired parent is the "reference person" and gives the household its age (Insee, 4172214) | 167,000 lone parents of 65 and over in the starting population, for 473,000 in the census of 2023 | The parent's own age, from the table of people (MEN7) |
| **Three cities counted twice.** The files by town of 2010 and 2015 list Paris, Lyon and Marseille as towns and by district | Too many people alone in both years. The chances of leaving home and of forming a couple, and above all their past fall, were wrong | Counted once. Couples became rarer by 1.6 % a year, not 1.0 %; leaving home by 1.35 %, not 1.7 % |

Couples are no longer fitted to the age of the reference person either, for the same reason: only to the age of each partner.

**Lone parents, error of the simulated change by age, thousands** (ten draws, observed deaths, births and arrivals; before / now; parent's own age in 2015-2023, age of the reference person in 2006-2015, before that rule changed):

| | 2015-2023 | 2006-2015 |
|---|---|---|
| Lone mothers of 40 to 54 | -194 / -29 | -170 / -24 |
| Lone mothers of 55 to 64 | +109 / -20 | +136 / +21 |
| Lone mothers, sum of the errors of seven age groups | 430 / 207 | 410 / 160 |
| Lone fathers, the same | 131 / 163 | 67 / 104 |
| Women alone, the same | 495 / 571 | 437 / 495 |
| Men alone, the same | 238 / 157 | 312 / 290 |

**Children after a separation: 75 % go with the mother, kept.** Insee counts 82 % of the minors of separated parents with her (86 %, and half of the 11.5 % who alternate; Insee Première n° 1841, 2021).
We tried it, before the cities were counted once: it left still fewer lone fathers than the censuses. That figure also covers children whose parents never lived together, nearly all with their mother.

**What remains.**

- **Fathers alone** stand for a mother two years younger in this fit.
- **Births by age** are those of the whole country. Children born abroad, whose mothers were often younger, are counted like the others.

Tests: `test_lone_parents_by_their_own_age`, `test_children_were_born_at_the_ages_insee_counts`, `test_births_file_covers_every_year`, `test_census_files_count_big_cities_once`.

## The remaining population gaps: 31 December 2026

The two past tests still showed gaps by age that came back in both periods: older people alone, old mothers with an adult child, women of 40 to 54, young people alone, too few households. Seven causes:

| Fault | Effect | Now |
|---|---|---|
| **The start.** Couples were fitted by age for both sexes together, people alone by wide age groups | 100,000 to 220,000 women of 50 to 54 missing in 2006 and 2015, in every draw | Couples, people alone, lone parents: each sex by five-year age group (census, table MEN7) |
| **The start again.** Everything was scaled to a round 31.7 million households | 0.9 % of people missing | The census rates applied to 2026: 31.98 million |
| **1.2 million adults left out:** hosted by a family, or in student residences, hostels, barracks, prisons. They never came back | Their generation stayed too small: people in their thirties were missing nine years later | Kept beside the households, at the census share of each sex and age (`population/beside.py`) |
| **A parent's death counted twice.** The census chance of no longer living with a parent already holds it | Too few adult children living with an old parent | Taken off, by age. From 45, more lose their last parent than the census says leave: the difference goes back to live with a parent (10,000 to 15,000 a year) |
| **Too many separations after 60:** 1.4 then 1.0 % a year, from a panel of tax returns of Île-de-France | Some 59,000 couples of 60 and over a year; too many people of 70 and over alone | 0.5 then 0.3 %, from divorces (below) |
| **Couples late in life:** one guess for both sexes | The same | From Ined's figures: at 70, nearly five times fewer chances than at 50 for women, more than twice fewer for men |
| **Mothers half a year too young** | | Half of the mothers have a birthday between the birth and the next 1 January: allowed for |

**Separations after 60.** In 2014, 8,606 women and 13,677 men of 60 and over divorced (metropolitan France, Insee, table T28), out of some 9.6 million people of that age who live with a partner: 0.2 % a year. Unmarried couples, about 7 % of them, are
**assumed** to separate at 4 % a year. That makes 0.5 % in all. In tax returns, a partner who goes into a care home may look like a separation; we think this explains the panel's figure. Each partner's own age now counts, not the older one's.
Couples with a child under 18 separate 0.9 times as often as others of their age (1.6 before): that still gives half of separations, as published. In all, 412,000 separations in 2015, for 425,000 published for 2011-2014; none of this was fitted to the past tests.

**Noise.** Records are now put in order by five-year age groups before each redraw. In the starting population, one draw moves people alone of a given sex and age by 3,000, instead of some 40,000.

**Error of the simulated change, thousands** (ten draws, observed deaths, births and arrivals; before / now; parents at their own age. One draw varies by 40 to 100, the mean of ten by 15 to 30):

| | 2015-2023 | 2006-2015 |
|---|---|---|
| Women alone, 65 and over | +155 / +55 | +199 / +58 |
| Men alone, 65 and over | +66 / +2 | +119 / +37 |
| Women alone, 40 to 54 | +102 / +63 | +156 / +145 |
| Lone mothers, 80 and over | -72 / -30 | -59 / -8 |
| Women in a couple, 25 to 39 | -130 / -133 | -250 / -58 |
| Women in a couple, 40 to 54 | +195 / +91 | +304 / +92 |
| Men in a couple, 40 to 54 | -120 / +20 | -228 / -15 |
| **Sum of all errors**, by sex, five-year age group and place | 3,260 / 2,262 | 3,560 / 2,406 |

Pure chance alone would give a sum of about 1,100 on these ten draws [calculated from the spread of the draws]. Less good than before: people alone under 25 (about 220,000 too few in 2023, 140,000 before; 115,000 too few in 2015, 24,000 too many before), lone mothers of 40 to 54 (70,000 too few, 30,000 before).

**Beside Insee's projection** (same source as above), 2026 to 2040, mean of four draws, before / now / projection:

| | Before | Now | Projection |
|---|---|---|---|
| All households | +8 % | +8 % | +7 % |
| Alone, 30 or less | +13 % | +10 % | +6 % |
| Alone, 31 to 60 | +16 % | +18 % | +10 % |
| Alone, over 60 | +36 % | +29 % | +17 % |
| Single parents | -8 % | -5 % | +9 % |
| Couples with a child at home | -16 % | -14 % | -5 % |

At 75 to 84, 29 % of men live alone or as lone parents in 2040, for 31 % before and 23 % in the SDES projection; 49 % of women, unchanged, for 44 %. Nothing here is set on that projection, which has more births and more stable couples.

**What remains.**

- **Households in 2023:** 0.4 million too few with what happened, while 2015 is right (0.03 million too many). Most are people alone under 40, and couples without a child. The census counts 1.6 million people living with others in 2023, for 2.2 in 2015, after a slow fall from 2.36 in 2006.
  Its form changed in 2018 and its way of finding families in 2021 (Insee, *Information sur les nouveautés du recensement 2021*). We think part of the gap is this change of definition. Not shown. The same change may make the fall in new couples from 2015 to 2023 look a little too fast.
- **People over 80** in the past tests: some 75,000 to 105,000 too many of each sex in a couple. Those tests use the care homes of 2023, and there were more residents then (known before, [BACKTEST](BACKTEST.md)). It does not concern the years after 2023.
- **People alone over 60 in 2040:** still more than in Insee's projection (+29 % for +17). We think most of what is left comes from couples, which become rarer here (chosen pace) and not there. Not shown.
- **Assumed:** constant shares beside the households, people beside like those of their age who live alone, and a parent 20 to 40 years older for those who go back.
- People hosted have no income in the results: the living standard of their hosts leaves them out.
- The older panel still counts 31.7 million households (`config.N_HOUSEHOLDS`). Amounts "per household" now use the 31.98 million here (`config.HOUSEHOLDS_2026`); Insee counts 31.93 million main homes on 1 January 2026 (Insee Focus n° 388).
- Both past periods had been looked at before: this is a mend, not a blind test.

Tests: `tests/test_beside.py`.

## Care homes, work after 2026, savings

Corrected on 27 and 28 December 2026: three faults of the yearly simulation, found by the 2015-2023 backtest and by a review.
Tests: `tests/test_care_work_savings.py`.

### The merged model

*Before the couples of 30 December: households and people alone are updated in the section above.*

Mean of three draws, central settings, with property by income, living arrangements and careers. One draw moves the number of people in work by about 0.2 million.

| | 2026 | 2040 | 2056 |
|---|---|---|---|
| Households, millions | 31.7 | 34.1 | 34.3 |
| People alone under 30 / 60 and over, millions | 1.96 / 6.0 | 2.2 / 7.0 | 1.8 / 7.9 |
| People of 80 and over in ordinary households, millions | 3.6 | 5.7 | 7.0 |
| Residents of care homes, thousands | 626 | 785 | 892 |
| In work on an average day, millions: low / **central** / high | 28.2 | 28.4 / **29.5** / 30.1 | 27.3 / **28.1** / 28.9 |
| Living standard of retirees / everyone, after tax and benefits | 0.97 | 0.98 | 0.94 |
| - the COR's figure (June 2026) | 1.03 | not read | 0.90 in 2070 |
| Share of taxed capital income and rents received by households of 65 and over | 32 % | 53 % | 54 % |
| - their share of households | 30 % | 35 % | 38 % |
| Households in the top 0.1 % by income and by property, thousands | 4.9 | 5.4 | 5.1 |
| Households in the top tenth by wealth and by living standard | 4.9 % | 4.1 % | 3.7 % |

- **Retirees against the COR: not solved.** Theirs falls from 1.03 in 2025-26 to 0.90 in 2070 (read), by way of about 0.96 in 2045 (quoted by the review from a chart, not checked). Ours starts 6 points lower and is
  still 0.97 in 2045: it falls later, and less. Not used to set anything. The living standard is computed with policyengine-fr's law, thresholds following pay.
- In work: 28.2 million here for 29.4 published in 2025 (COR), partly because about 4 % of people are not described.

### Care homes

Nobody ever entered one. Code: `population/care_homes.py`.

- **Entry.** The share of each age and sex living in a home (DREES, EHPA 2023 survey, tables 1 and 2, less service flats, « résidences autonomie ») gives the yearly
  chance of entering, from 65. People without a partner enter more often. Residents leave the households described and are only counted.
- **Deaths.** 182,500 residents died in 2023 (table 31), 30 % of them. Insee's deaths by age are now split between homes and households.
- **Later years.** Shares by age fall as in DREES's LIVIA projections, middle case (our calculation: less 16 to 21 % by 2056). Setting `care_homes`: "low" (its favourable case) or
  "constant" (today's shares, more residents).
- **Check.** DREES has 1.32 times as many residents of 60 and over in 2040 as in 2026, and 1.49 in 2056. Here: 1.25 and 1.42. Too few: the simulation has about 5 % too few people over 80.
- **In the yearly summary:** `residents_ehpa` (all ages; 602,900 at the end of 2023), `residents_ehpa_85_plus`, `pensions_residents_eur`, `entrees_ehpa`, `deces_ehpa`.
- **Assumed:** residents' pensions and savings at the start are those of people of 80 and over living alone; a partner left behind gets a survivor's pension at once.

### Work after 2026

Employment rates by age never moved. Code: `population/work_path.py`; setting `work`: "low", "central" or "high". **The choice is Patrick's.**

- **People in the labour force, by age and sex:** Insee's projections (2022; 2023 update at 55-59 and 65-69), the source of the COR's June 2026 report. Hardly any change between 25 and 54.
  Between 60 and 64, the age of retirement decides.
- **Unemployment:** 7.7 % in 2025, 8.4 % in 2027, 8.0 % in 2029 (as in the no-reform accounts), then from 2040 the COR's reference (7 %) or its two variants (10 % for "low", 5 % for "high").
- **Check:** about 71.5 % of people aged 15-64 at work after 2045; the COR has a little under 72 %.
- **The past was better than any of these.** Employment at 25-49 rose by 2.5 points from 2015 to 2023. No published path extends this.
- At 65-69, 15 % worked in the base year instead of 10.8 % (Insee): people not yet retired were added to retired people who work. Corrected, so **the base-year file changes**.

**What it means for growth without reform.** Growth in jobs here, plus 0.7 % a year of real pay (a calculation, % a year):

| | 2034-44 | 2045-55 | 2028-56 |
|---|---|---|---|
| Jobs, central (low / high) | 0.0 (-0.1 / 0.2) | -0.3 (-0.3 / -0.2) | 0.0 |
| **Jobs + 0.7** | **0.7** | **0.4** | **0.7** |
| COR, real GDP, reference scenario (table 1.2) | 0.8 | 0.3 | |
| No-reform accounts | 1.05 | 1.05 | 1.05 |

The households agree with the COR; the accounts do not. They grow about 0.35 to 0.4 point a year faster than either: about 10 % more GDP in 2056. Even the high path does not close the gap.

### Work before 25, and social housing (28 December 2026, evening)

- **Work before 25.** Insee's rate for 15-24 (34.5 %) was given to people of 18 to 24, and nobody under 18 worked: only 25 % of 15-24 were in work, 0.75 million jobs too
  few. Now 7 % work at 15-17, 27 % at 18-19 and 56 % at 20-24. Published: 15 % at 15-19 (Haut-commissariat à la stratégie et au plan, December 2026) and 34.5 % at 15-24; the
  rest follows from them, except the split of 15-19, assumed. People of 15 to 17 earn a fifth of average pay (assumption: apprentices above all).
- **Check.** 29.0 million people in work on an average day in 2026, for 29.4 published. The table above and the figures of "The merged model" were
  made before. Employment at 15-64 goes from 69.0 % in 2026 to 72.6 % in 2045 (four draws); the COR has 69.3 and a little under 72.
- **Social housing.** Its tenants leave and are replaced, so it keeps its share of households: [RENTS](RENTS.md).
- **Buyers** are those with high incomes, not only with savings.

### Savings, gifts and inheritance

Households of 65 and over went from 37 to 88 % of capital income by 2056. Code: `population/savings.py`. What was wrong:

1. **A yield for life.** Capital income and rents stayed with the households that were rich in 2026 and grew old with them; those who saved later received none. They now follow what each household owns, by the rules of the base year.
2. **Estates were spread** evenly over 5 % of households aged 45 to 69, which dissolved fortunes. Each estate now goes to its own two heirs, at the ages seen in property transfers (Insee Analyses n° 125: 54 on average).
3. **No gifts.** Added: 183 homes given for 519 inherited (same source); receivers are 48 on average.
4. **Wealth of each generation drifted.** See below.

**The old do not spend their savings.** The review expected it; the evidence says otherwise. At 70 and over, households save 25 % of their income, the highest rate of all ages (Insee Première n° 1815, 2017),
and the COR finds that wealth hardly falls before 75. These rates are used, by age and by fifth of living standard.

**One correction is fitted, on wealth and not on income.** With published flows alone, people in their thirties gain too little and those over 60 too much. A drift by age (`DRIFT`) makes the mean wealth of
each generation follow Insee's surveys of 1998, 2010 and 2021 (overview of *Les revenus et le patrimoine des ménages* 2024, figure 6; gross wealth). It is large, from +15 % a year under 30, on small amounts, to -7 % around 60. It stands for homes bought on credit,
firms, and what children receive when the first parent dies; and it probably shows that saving by the old is overstated. Rebuild: `tools/fit_wealth_by_age.py`.

| Wealth relative to everyone's | 2026 | 2056 before | 2056 now, before the merge |
|---|---|---|---|
| Reference person 30-39 | 0.61 | 0.16 | 0.74 |
| 40-49 | 1.0 | 0.37 | 1.1 |
| 70-79 | 1.15 | 1.77 | 1.19 |

- **Distribution of wealth: an assumption.** Its shape is kept, as for pay: only places change. The top 1 % keeps 20 %. Insee's surveys show 15 to 16 % from 2015 to 2024 (gross wealth), without a trend.
- Capital income per adult of 65 and over, relative to pay: +37 % by 2056, against +100 % before.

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

Facts about the top 0.1 %: 79 % live as couples (Insee: 82.3 %; since 29 December this has set couples' lead in wealth). *Not* used to build this population: mean age 55 (55.5), mean income 2.3 times the entry threshold (2.2). Insee counts tax units in 2022, this population counts households in 2026.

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

Written before people entered care homes and before the living arrangements were corrected: not run again.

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

## Legal age: who waits, and what they do

Code: `population/retirement.py`. Each adult has one lasting number: their place in the order in which a generation completes its career. It gives the age at which they have the years required, and the rules decide the rest.

| Route to retirement (generation of 1960) | Women | Men | When the legal age rises by a year |
|---|---|---|---|
| Hazardous public jobs, armed forces | 4 % | 6 % | nothing changes |
| Unfit for work, disabled: 62 | 16 % | 14 % | nothing changes (62 was kept by the 2023 law) |
| Long career | 11 % | 26 % | leave up to a year later (as in 2023; can be switched off) |
| At the legal age, career complete | 15 % | 10 % | wait a year |
| At the legal age, with a penalty | 10 % | 7 % | wait a year, smaller penalty |
| Later: career completed later, or by choice | 31 % | 29 % | wait only if they left less than a year after the legal age |
| At 67 or after, career incomplete | 13 % | 8 % | nothing changes |

**Set on published figures**

- Shares retired at each age from 59 to 69, by sex, end of 2024 (COR, June 2026, figure 4.6, from DREES). Mean gap about 1 point, largest about 3 (men at 60).
- Routes, pensions and years by route for people born in 1953 (DREES open data, EIR 2020). The share leaving exactly at the legal age (target 27 % of women, 18 % of men) is our reading of departures at 61 in that file.
- Legal age, long-career age and years required by generation, after the 2026 suspension (COR, tables 1.4 and 1.5).
- Later careers: quarters validated by age 30 fall from 39 (born in 1960) to 32 (1976). Men do not make it up between 30 and 49, women make up about 60 % (calculation from DREES 2026, sheet 12).

**Not used to set it, so a real test**

| | Here | Published |
|---|---|---|
| Mean age of retirement, born in 1960 | 62.8 | 62.4 (COR) |
| Born in 1970 | 64.2 | 64.2 (COR projection) |
| Born in 1980 | 64.3 | 64.4 (COR projection) |
| Worked at 60-64, 2035 (here: at some point in the year) | 58 % | 55 % (COR projection, at a given date) |
| Gini of new pensions | 0.32 | 0.345 (DREES, born in 1953) |

Change in pension spending, points of GDP, average of 20 runs (standard error 0.002 to 0.003), against our run of Destinie 2 (Insee's published code, not Insee's results). For this comparison only, the new age is reached in two generations, as in that run:

| | 2033-37 | 2043-47 | 2053-56 |
|---|---|---|---|
| One more year, here | -0.20 | -0.15 | -0.11 |
| Destinie (accepted gap) | -0.18 (0.03) | -0.16 (0.02) | -0.11 (0.02) |
| One year less, here | +0.14 | +0.07 | +0.04 |
| Destinie (accepted gap) | +0.13 (0.02) | +0.13 (0.02) | +0.09 (0.01) |

- **One more year passes in the three periods**, just inside the limit in the first. It saves 6.5 to 7 Md€ a year in 2033-37, about 6 in 2043-47 and 4.3 in 2053-56 (2026 euros, new age reached in five generations). The shared value is 4.95 (4.2 to 6.1). The saving shrinks because those who wait get about 2.5 % more for life.
- **One year less passes only in the first period.** Later, the cost is about half of Destinie's. One cause: here, people who leave with a penalty would leave a year earlier with a larger one, for life, while our Destinie runs assume that people wait for a full pension. If they kept their date, the cost would be 2.8 Md€ a year instead of 1.7 in the 2050s, but only 3.0 instead of 2.6 in the 2040s: the rest is not explained. We do not know which assumption is right: **do not use it to cost a lower legal age after 2040.**
- If long careers do not move, one more year saves about 4 Md€ until the 2040s and 2.7 in the 2050s.
- While building this, two mistakes were found by reading the rules again (people pushed beyond the new age; pay changing with the route). Before they were corrected, the saving was up to 2.5 times Destinie's. No value was changed to come closer to Destinie.

**What people held back do** (first line: those who would have left at the legal age or later; long careers: 93 % work, 71 % in the low case)

| | At work | Unemployed | Sickness, disability, minimum income | Nothing |
|---|---|---|---|---|
| Low: 2010 reform, long careers aside (IPP, report 61, 2025) | 50 % | 25 % | 15 % | 10 % |
| **Central:** what people born in 1954 did before leaving at the legal age (DREES 2026, sheet 21), less those unfit for work | 66 % | 18 % | 5 % | 11 % |
| High: women, 2010 reform (Dubois and Koubi, Insee, 2017) | 73 % | 27 % | 0 % | 0 % |

IPP gives the first two numbers of the low line; how the last quarter is split, and the 5 % of the central line, are assumptions. Rabaté and Rochut find fewer still at work (14 points of 34, unfit people included; read in a Dares note, not in the article). All together, about 74 % of those held back work in the central case. Average benefits come from Dares and DREES (COR, January 2022): 18,300 € for unemployment, 11,900 € for the others, raised to 2026 prices by about 18 % (approximate).

**Use:** `legal_age_change(pop, legal_age)` gives, on one population that lived under current law, who would be retired or not, their pension, pay, benefit and status. It takes 0.03 second and needs no second simulation. With 64, nothing changes. One year of one run is only known to within about 15 % (one standard deviation): average several years or runs.

**Limits**

- The base year still has its own provisional table and was not changed. Against the end of 2024 it has too many retired people at 60 (15 % for 9 %), 61 (22 for 19), 65 (88 for 85), 66 (93 for 87) and 67 (97 for 94), and too few at 63 (66 for 71): about 0.1 million too many in all. Later years join the published shares from 2027.
- One year more with a complete career raises the pension by 1.5 % (1.0 to 3.0): 1.0 is a calculation, the rest an assumption. At 3.0, the saving in the 2050s falls from 4.3 to 2.3 Md€.
- Careers are not followed job by job: pay, unemployment and children do not change the years validated. Pay is unrelated to the route once years are counted, except for a fixed gap by route.
- The rise in jobs is probably at the top of what is plausible: about 220,000 for one more year, against 160,000 to 250,000 after ten years in COR's review. Part-time work, common at that age, is not described.
- People held back on sickness or minimum income: their benefit is in the result, not in `Population`.
- Nobody retires before 59 (3 % do) or after 70. No effect on work before 60, although IPP finds one.

### Pay of people held back, and more than one year (28 December 2026)

People held back who work earned 63,000 € a year on average, against 43,000 for everyone at work: they were all ranked at the top of
the age scale, at full time. Their pay now comes from their own pension and the published replacement rate (75.4 %, net, DREES 2026), and
part-time work has the share seen after the 2010 reform (7 women in 16, 3 men in 17: Dubois and Koubi, quoted by Dares). They earn about 40,000 €.

The saving grows more than in proportion to the age (three draws, billions of 2026 euros of pay):

| Legal age instead of 64 | 65 | 66 | 66.5 | 67 |
|---|---|---|---|---|
| Pensions saved in 2040 | 6.3 | 13.9 | 18.8 | 24.3 |
| Pensions saved in 2056 | 3.5 | 9.3 | 13.7 | 17.8 |
| People held back who work in 2040, thousands | 236 | 507 | 664 | 838 |

Reason: each further year also reaches people who already left after 64. The shared accounts count 4.95 billion for each year of age, so 12.4 for 66.5. We found
no published figure for 66 or 67 to test this, so the accounts keep their value and the household results are scaled to it (`DYNAMIC.md`).

## Known gaps

- **Still provisional** (marked in `population/tables.py` or beside the constant): share of couples with children by age, share retired by age in the base year, and who lives outside the households described after 80, by age.
- Income tax: on this population's own weights, policyengine-fr's law gives 7.5 % more than the tax data, once untaxed pay is allowed for. The RSA is still too low (policyengine-fr, §4.12): adults hosted by relatives and the overseas departments, where many recipients live, are poorly described.
- Adult children who live with very old parents get an assumed pension in the exported file only.
- Too many poor among childless couples (11 % for 7 %), people of 65 and over (20 and 8 % for 17 and 7) and children of two working parents (9 % for 5), too few among single parents of two children or more (34 % for 39 %) ([above](#small-pensions-1-january-2027)).
- Wealth: the national total follows output, its distribution keeps its shape and only each household's place changes. Inheritance tax is not taken off. A large part of what moves wealth between generations is fitted, not explained.
- **Earnings of the 0.1 % with the highest income: 0.59 M€ for 0.47 in tax data**, since property left their hands. Its test is marked as an expected failure.
- Pensions received in the base year are 1 to 3 % below the published total, and people over 80 about 5 % too few.
- About 4 % of people (care homes, student residences, relatives living with a family) are not described as households. They are followed beside them.
- Retired people under 65 do not work. Migration is a net flow of ordinary households.
- The very top is a model, not data: no published table describes the top 0.01 % household by household.

## Next

1. Get the share retired by age from DREES and follow career lengths, so that the legal age passes the Destinie test.
2. ~~Move the Atlas's household table to this population.~~ Done on 29 December 2026.
3. Let jobs and pay follow the macro model year by year, and the household totals feed the accounts.
