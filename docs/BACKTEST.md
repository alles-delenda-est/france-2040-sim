# Backtest: 2015 to 2023

**Status (27 December 2026).** A test, not a result. The yearly rules of `population/dynamics.py` start from
the France of 2015, run for eight years, and are compared with the France of 2023. No rule was changed or
tuned for this. Code: `population/backtest.py`. Results: `docs/backtest.json`. Rebuild (about four minutes):
`python -m france_2040.population.backtest`.

## In short

- **Good:** number of households, people per household, people living alone in total, work at 60-64. The model
  does better there than "nothing changes" and than extending the trend, or as well.
- **Bad:** young adults leave their parents much too early; work before 60 does not rise, though it did;
  too many people over 80, partly for want of care homes; too few people alone and single parents between 40 and 64;
  too many pensioners; owners fall when they did not; the share of the top 1 % does not move.
- **The right total of people living alone hides errors that cancel out**: too many under 40 and over 80, too few
  in between.
- **Against a plain trend, the model wins less than half the time** (7 items of 19 as known in 2015, 9 with the
  observed births and deaths). For the population, single parents,
  couples without a child, pensioners, owners and top incomes, extending 2010-2015 was closer.
- Eight years say little about thirty. Errors that grow every year, such as the first two, will be larger in 2056.

## Design

**Start.** 10,500 simulated households, drawn as for 2026 but from the tables of 2015: census (households by type and
age, families by number of children), population by age, children at home, employment by age, pensioners,
owners, spread of pay, earnings and pensions on tax returns.

**Two runs, ten random draws each.**

| Run | Deaths, births, arrivals | What its error shows |
|---|---|---|
| Known in 2015 | Trend of death rates 2005-2014, fertility of 2014, mean net arrivals of 2010-2014 | What a forecaster would have got |
| Observed flows | As they turned out from 2015 to 2022, Covid included | The rules alone |

Net arrivals by age are a calculation (change in population less deaths), so they hold Insee's
statistical adjustments too. 2013 is left out: Mayotte enters the figures that year.

**The forecast** is the figure published for 2015, moved by the simulated change. The simulated 2015 is not
exactly the published one (table further down).

**Two naive forecasts.** "No change": 2015 again. "Trend": the change of 2010-2015, extended. "Better" and "no"
mean a gap of more than two standard errors; "same" is in between. "± one draw" is the standard deviation between
draws: the noise of a single run.

**Where hindsight remains.** The test is therefore a little too kind:

- The rules and their yearly chances were written in 2026. One was set to keep the share of single parents near
  today's.
- Some inputs of the start were found only for later years: pensioners by age (2022, moved back so as to give the published
  total of 2014), work and pay by number of children (2020 and 2022), housing by type of household (2024),
  deaths by income (2020-2024), wealth and top pay (2022-2024). Their level is that of 2015 where it is
  published.
- Real pay grows by 0.7 % a year, the model's present setting, not a forecast of 2015. The rise in the
  legal age from 61 years and 2 months to 62 was law in 2015.

## Known in 2015

"(set)": fixed by an input of the model, which has no rule to make it change; left out of the count.

<!-- table: known_in_2015 -->
Against no change: better on 15, same on 2, worse on 9 of 26; against the trend: better on 7, same on 2, worse on 10 of 19.

|  | 2015 | Model 2023 | Observed 2023 | Error (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| People in households (million) | 64.71 | 67.43 | 66.68 | +0.75 (± 0.08) | -1.97 | +0.56 | yes / **no** |
| Households (million) | 29.01 | 31.51 | 31.27 | +0.23 (± 0.11) | -2.26 | -0.30 | yes / yes |
| People per household | 2.23 | 2.14 | 2.13 | +0.01 (± 0.01) | +0.10 | +0.03 | yes / yes |
| Aged under 20 (%) | 24.7 | 24.2 | 23.4 | +0.8 (± 0.3) | +1.3 | +1.1 | yes / yes |
| Aged 65 and over (%) | 18.0 | 21.4 | 20.7 | +0.7 (± 0.1) | -2.8 | -0.6 | yes / **no** |
| Aged 75 and over (%) | 8.5 | 10.2 | 9.5 | +0.7 (± 0.1) | -1.0 | -1.3 | yes / yes |
| Aged 80 and over (%) | 5.2 | 6.1 | 5.4 | +0.7 (± 0.1) | -0.2 | -0.2 | **no** / **no** |
| People living alone (million) | 10.25 | 12.33 | 12.22 | +0.11 (± 0.16) | -1.98 | -0.62 | yes / yes |
| - under 40 (million) | 2.74 | 3.47 | 3.34 | +0.13 (± 0.10) | -0.60 | - | yes / - |
| - 40 to 64 (million) | 3.62 | 3.48 | 4.12 | -0.64 (± 0.13) | -0.49 | - | **no** / - |
| - 65 to 79 (million) | 2.24 | 3.19 | 3.02 | +0.17 (± 0.15) | -0.78 | - | yes / - |
| - 80 and over (million) | 1.65 | 2.20 | 1.75 | +0.45 (± 0.10) | -0.10 | - | **no** / - |
| Couples without a child at home (million) | 7.69 | 8.62 | 8.05 | +0.58 (± 0.11) | -0.36 | +0.00 | **no** / **no** |
| Couples with a child at home (million) | 7.65 | 7.53 | 7.37 | +0.16 (± 0.08) | +0.28 | +0.20 | yes / same |
| Single parents (million) | 2.83 | 2.96 | 3.27 | -0.31 (± 0.09) | -0.44 | +0.10 | yes / **no** |
| Households of people who are not a family (million) | 0.74 | 0.22 | 0.54 | -0.32 (± 0.02) | +0.21 | +0.22 | **no** / **no** |
| Living with their parents, 20-24 (%) | 47.0 | 38.5 | 49.6 | -11.0 (± 1.3) | -2.6 | - | **no** / - |
| Living with their parents, 25-34 (%) | 11.6 | 8.7 | 13.6 | -4.9 (± 0.5) | -2.0 | - | **no** / - |
| People in work (million) | 26.69 | 26.94 | 28.87 | -1.93 (± 0.22) | -2.18 | -1.91 | yes / same |
| Employment rate, 25-49 (%) (set) | 79.9 | 80.3 | 82.4 | -2.1 (± 0.4) | -2.5 | -5.9 | yes / yes |
| Employment rate, 50-64 (%) | 60.6 | 64.7 | 66.8 | -2.1 (± 0.9) | -6.2 | +2.8 | yes / yes |
| Employment rate, 60-64 (%) | 28.8 | 41.4 | 38.9 | +2.5 (± 1.8) | -10.1 | +5.9 | yes / yes |
| People aged 60 and over with a pension (million) | 14.38 | 16.59 | 15.84 | +0.75 (± 0.09) | -1.45 | +0.13 | yes / **no** |
| Home owners (%) | 57.6 | 56.4 | 57.5 | -1.1 (± 0.4) | +0.1 | -0.1 | **no** / **no** |
| Median yearly pay, 2023 euros | 21,608 | 22,964 | 22,270 | +694 (± 140) | -662 | - | same / - |
| Pay: ninth decile / median (set) | 2.02 | 2.02 | 2.00 | +0.02 (± 0.02) | +0.02 | - | same / - |
| Pay: median / first decile (set) | 7.44 | 7.66 | 6.42 | +1.25 (± 0.27) | +1.02 | - | **no** / - |
| Share of taxable income, top 10 % (%) | 30.1 | 29.5 | 31.5 | -2.0 (± 0.2) | -1.4 | -1.1 | **no** / **no** |
| Share of taxable income, top 1 % (%) | 8.7 | 8.7 | 10.2 | -1.5 (± 0.1) | -1.5 | -1.3 | same / **no** |
<!-- end -->

## With the observed deaths, births and arrivals

<!-- table: observed_flows -->
Against no change: better on 15, same on 1, worse on 10 of 26; against the trend: better on 9, same on 1, worse on 9 of 19.

|  | 2015 | Model 2023 | Observed 2023 | Error (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| People in households (million) | 64.71 | 67.46 | 66.68 | +0.78 (± 0.05) | -1.97 | +0.56 | yes / **no** |
| Households (million) | 29.01 | 31.64 | 31.27 | +0.36 (± 0.10) | -2.26 | -0.30 | yes / same |
| People per household | 2.23 | 2.13 | 2.13 | +0.00 (± 0.01) | +0.10 | +0.03 | yes / yes |
| Aged under 20 (%) | 24.7 | 23.9 | 23.4 | +0.5 (± 0.2) | +1.3 | +1.1 | yes / yes |
| Aged 65 and over (%) | 18.0 | 21.2 | 20.7 | +0.4 (± 0.2) | -2.8 | -0.6 | yes / yes |
| Aged 75 and over (%) | 8.5 | 10.1 | 9.5 | +0.6 (± 0.1) | -1.0 | -1.3 | yes / yes |
| Aged 80 and over (%) | 5.2 | 6.1 | 5.4 | +0.6 (± 0.1) | -0.2 | -0.2 | **no** / **no** |
| People living alone (million) | 10.25 | 12.39 | 12.22 | +0.17 (± 0.14) | -1.98 | -0.62 | yes / yes |
| - under 40 (million) | 2.74 | 3.63 | 3.34 | +0.29 (± 0.10) | -0.60 | - | yes / - |
| - 40 to 64 (million) | 3.62 | 3.46 | 4.12 | -0.65 (± 0.13) | -0.49 | - | **no** / - |
| - 65 to 79 (million) | 2.24 | 3.16 | 3.02 | +0.14 (± 0.08) | -0.78 | - | yes / - |
| - 80 and over (million) | 1.65 | 2.14 | 1.75 | +0.40 (± 0.07) | -0.10 | - | **no** / - |
| Couples without a child at home (million) | 7.69 | 8.76 | 8.05 | +0.72 (± 0.14) | -0.36 | +0.00 | **no** / **no** |
| Couples with a child at home (million) | 7.65 | 7.48 | 7.37 | +0.12 (± 0.08) | +0.28 | +0.20 | yes / yes |
| Single parents (million) | 2.83 | 2.94 | 3.27 | -0.33 (± 0.08) | -0.44 | +0.10 | yes / **no** |
| Households of people who are not a family (million) | 0.74 | 0.22 | 0.54 | -0.32 (± 0.03) | +0.21 | +0.22 | **no** / **no** |
| Living with their parents, 20-24 (%) | 47.0 | 39.0 | 49.6 | -10.6 (± 1.4) | -2.6 | - | **no** / - |
| Living with their parents, 25-34 (%) | 11.6 | 8.2 | 13.6 | -5.4 (± 0.7) | -2.0 | - | **no** / - |
| People in work (million) | 26.69 | 27.24 | 28.87 | -1.63 (± 0.22) | -2.18 | -1.91 | yes / yes |
| Employment rate, 25-49 (%) (set) | 79.9 | 80.1 | 82.4 | -2.3 (± 0.3) | -2.5 | -5.9 | same / yes |
| Employment rate, 50-64 (%) | 60.6 | 64.9 | 66.8 | -1.9 (± 0.9) | -6.2 | +2.8 | yes / yes |
| Employment rate, 60-64 (%) | 28.8 | 41.4 | 38.9 | +2.5 (± 2.5) | -10.1 | +5.9 | yes / yes |
| People aged 60 and over with a pension (million) | 14.38 | 16.40 | 15.84 | +0.56 (± 0.13) | -1.45 | +0.13 | yes / **no** |
| Home owners (%) | 57.6 | 56.1 | 57.5 | -1.4 (± 0.5) | +0.1 | -0.1 | **no** / **no** |
| Median yearly pay, 2023 euros | 21,608 | 22,962 | 22,270 | +692 (± 96) | -662 | - | same / - |
| Pay: ninth decile / median (set) | 2.02 | 2.02 | 2.00 | +0.01 (± 0.01) | +0.02 | - | same / - |
| Pay: median / first decile (set) | 7.44 | 7.71 | 6.42 | +1.29 (± 0.33) | +1.02 | - | **no** / - |
| Share of taxable income, top 10 % (%) | 30.1 | 29.5 | 31.5 | -2.1 (± 0.2) | -1.4 | -1.1 | **no** / **no** |
| Share of taxable income, top 1 % (%) | 8.7 | 8.7 | 10.2 | -1.6 (± 0.1) | -1.5 | -1.3 | **no** / **no** |
<!-- end -->

Knowing the births and deaths hardly helps: **most of the error comes from the rules**, not from the demographic projection.
Births are the exception. Fertility fell from 2.00 to 1.78 children per woman, so the forecast has 0.3 to 0.4
million births too many over eight years.

## What to change, by order of importance

The order is ours: size of the error, and weight in the public accounts.

1. **Work before 60.** The model keeps the employment rates by age of its first year. They rose from 79.9 to 82.4 % at 25-49 and
   from 28.3 to 34.9 % at 15-24. The model finds a small part of the 2.2 million extra people in work. Rates need a path,
   with a low and a high case. No run to 2056 should be read without it.
2. **Leaving home.** The yearly chances (10 to 26 %) are assumed, and too high. The share of people aged 25-34 at
   their parents' falls by a quarter or more in the model; it rose. Three quarters of these chances would bring the
   right share (next table). It would also mend most of the errors on couples without a child and on owners.
3. **Care homes.** Nobody ever enters one here. The model puts 4.1 million people over 80 in households, which is
   Insee's figure for the whole population, care homes included; the census finds 3.6 million in households.
   This is very probably why 0.4 million too many live alone after 80.
4. **New couples and separations from 40 to 64.** Too few people alone and too few single parents. Fewer new
   couples at these ages would mend it (next table); more separations would also help, less well. The published figures
   do not say which: flows by age are needed.
5. **Age of retirement.** The model moves it by the legal age alone, 10 months over the period. DREES's mean age rose by 1.3
   years, and our calculation gives 1.2. Longer careers, asked for by law, count too. Part of the excess of pensioners is point 3.
   `retired_by_age`, still provisional in `tables.py`, can now be read: DREES publishes pensioners by single
   year of age (end of 2022). At 65 and 66 it gives 83 and 87 %. The model has 88 and 93 % for 2026, though
   the legal age has risen since.
6. **Concentration of income.** The share of the 1 % rose from 8.7 to 10.2 %. Nothing in the model can move it. Part of the rise may come
   from the flat tax of 2018, which changed dividends: we did not measure it. A fixed share should be called an assumption.
7. **People who share a home without being a family.** In the model they separate and are never replaced. Their
   households fall by 70 %; the census has them down by 28 %.
8. **Arrivals** come as copies of settled households, with small children. In reality most are young adults. The age
   groups 0-4 and 40-44 are too large, 30-34 too small. Seen on one draw only.
9. **Low pay.** The first decile came closer to the median (from 7.4 to 6.4 times below). The shape of pay is fixed here.

### Two trials

The observed flows again, with other yearly chances. The multiples were chosen by looking at 2023: **they show where the
errors come from, they do not validate new values.** These should come from published flows, then be tested on another period.

<!-- table: what_if -->
| Error in 2023 | Rules as they are | Leaving home x 0.75 | and new couples at 40-64 x 0.6 |
| --- | --- | --- | --- |
| Households (million) | +0.36 | -0.31 | +0.25 |
| People living alone (million) | +0.17 | -0.42 | +0.52 |
| - under 40 (million) | +0.29 | -0.20 | -0.18 |
| - 40 to 64 (million) | -0.65 | -0.75 | +0.05 |
| Couples without a child at home (million) | +0.72 | +0.14 | -0.24 |
| Couples with a child at home (million) | +0.12 | +0.37 | +0.18 |
| Single parents (million) | -0.33 | -0.09 | +0.10 |
| Living with their parents, 20-24 (%) | -10.6 | -0.4 | -1.2 |
| Living with their parents, 25-34 (%) | -5.4 | +0.1 | +0.2 |
| Home owners (%) | -1.4 | -0.4 | -1.0 |
<!-- end -->

## Where the simulated 2015 differs from the published one

Items off by more than 2 % (one point for shares). The last columns give the error without our
correction, simulated 2023 less published 2023.

<!-- table: start -->
|  | Published 2015 | Simulated 2015 | Uncorrected error 2023, known in 2015 | same, observed flows |
| --- | --- | --- | --- | --- |
| Single parents (million) | 2.83 | 2.75 | -0.38 | -0.41 |
| Living with their parents, 20-24 (%) | 47.0 | 52.0 | -6.0 | -5.6 |
| People in work (million) | 26.69 | 25.82 | -2.81 | -2.52 |
| Employment rate, 25-49 (%) | 79.9 | 78.8 | -3.3 | -3.5 |
| People aged 60 and over with a pension (million) | 14.38 | 13.51 | -0.25 | -0.43 |
| Pay: ninth decile / median | 2.02 | 2.14 | +0.14 | +0.14 |
| Pay: median / first decile | 7.44 | 7.17 | +0.98 | +1.02 |
<!-- end -->

- **Pensioners:** the published figure counts care homes, the simulation does not.
- **Living with their parents at 20-24:** too many at the start, so part of the fall is a correction. Uncorrected, the error
  is about half as large, and still worse than no change.
- **Pay:** the simulation includes the self-employed. Its pay is gross, Insee's is net.

## Limits

- One period, eight years, with Covid at the end. It says nothing of reforms, taxes or benefits.
- The census of a year averages five yearly surveys (2013 to 2017 for 2015).
- The reference person of a household was redefined between the two censuses. Insee found little effect on ages.
  We use people rather than reference persons wherever we can.
- The employment survey was revised in 2021. Insee's long series is corrected; at 60-64 we add its correction for all people
  aged 50-64 (1.1 points). A calculation.
- The trend for ages uses the whole population, as households by age were not read for 2010.
- Not tested: wealth, inheritance, poverty, pensions in euros, pay by age, moves between income groups.

## Sources

All files were downloaded and read on 27 December 2026. Addresses and checksums are in
`src/france_2040/data/backtest-2015.json`; `import_backtest.py` rebuilds it.

| What | Source |
|---|---|
| Households, families, people by way of living, 2015 and 2010 | Insee, census 2015, tables MEN5, MEN7, FAM1 (3565602, 3565612) and main indicators (3565598) |
| The same, 2023 | Insee, census 2023, tables MEN5 and MEN7 (9005648, 9005652) |
| Population, deaths, fertility by age | Insee, projections 2026, file of the central case, which starts in 1962 (8990852) |
| Children at home by age | Insee, 2381504 |
| Employment by age | Insee, 2490449; Eurostat, `lfsa_ergan`, for 50-54, 55-59 and 60-64 |
| Pensioners by year and by age | DREES, data to 2022, tables 1.1-b, 1.2-d and 3.1-b |
| Owners | Insee, 2415555; by age in 2013, 3197283 (only three figures are printed, the others are those of 2020) |
| Pay | Insee, 3646128 (2015) and 8733097 (2023) |
| Tax units by income | DGFiP, IRCOM, incomes of 2010, 2015 and 2023 |
| Change in the reference person | Insee, 4172214 |
