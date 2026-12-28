# Backtest: 2015 to 2023

**Status (28 December 2026).** A test, not a result. The yearly rules of `population/` start from the France of 2015, run
for eight years, and are compared with the France of 2023. Code: `population/backtest.py`. Results: `docs/backtest.json`;
those of 27 December, before the corrections: `docs/backtest-before.json`. Rebuild (about three minutes):
`python -m france_2040.population.backtest`.

**This is no longer a blind test.** The first run, on 27 December, was. It showed which rules were wrong, and they were then rewritten.
Some were set on data up to 2015 only, others not (next section). A good score now shows that the corrections work on the
period that prompted them. It does not show that they will hold after 2026.

## In short

- **Better:** the error fell on 18 items of 27 and rose on 8 (known in 2015). The model now beats "nothing changes" on
  19 items, against 16 before, and the plain trend on 10 of 20, against 8.
- **Mended:** leaving home at 25-34 (mostly), single parents, couples, people alone from 40 to 64, homes shared, the number of people over 80 (mostly), jobs before 60.
- **Worse:** home owners. The model loses 2 to 3 points when nothing moved: twice the former error. Also work at 60-64 (five points too
  high, against two or three) and the share of people under 20.
- **Never touched:** the share of income of the richest, which still falls a little when it rose.
- **Jobs owe much to one forecast** that turned out nearly right: the fall in unemployment expected in 2015. Had unemployment stayed at 10 %, the model
  would miss 1.8 million jobs instead of 1.0, nearly as many as before.

## Which rules knew the future

| Rule | Set on | Known in 2015? |
|---|---|---|
| Leaving home, forming a couple, sharing a home | Censuses of 2010 and 2015 | **Nearly:** the 2015 census averages surveys from 2013 to 2017 |
| Births by rank | Births of 2012; spacing assumed | Yes |
| Law on retirement, by generation | Laws of 2010 and 2014, decree of 2012 | Yes |
| Labour force by age | Insee's projection of April 2011, from the level of 2015 | Yes |
| Unemployment | COR, June 2015, middle scenario: 7 % in 2025; straight line assumed | Yes |
| Separations | Panel 2014-2020; total of 2011-2014 | **No,** in part |
| Single parents who form a couple again | Published in 2019 | **No** |
| Who retires when, at a given legal age | Shares retired at the end of 2024, survey of 2020 | **No** |
| Entry into care homes, residents' deaths | Survey of 2023; its shares by age are used for all years | **No** |
| Savings, gifts, inheritance | 2017 to 2023 | **No** |
| **The choice of what to correct** | The gaps with 2023 | **No, for all of them** |

Of the big gains, only those on families and on jobs rest on data of the time. That on people over 80 and part of that on
pensioners rest on later surveys.

**Jobs in the second run.** We keep the paths known in 2015. Giving the model the employment rates observed afterwards
would have been cheating: it would have found them again.

## Design

**Start.** 10,500 simulated households, drawn as for 2026 but from the tables of 2015: census (households by type and
age, people by place in the household, families by number of children), population by age, employment by age, pensioners, owners,
spread of pay, earnings and pensions on tax returns.

**Two runs, ten random draws each.**

| Run | Deaths, births, arrivals | What its error shows |
|---|---|---|
| Known in 2015 | Trend of death rates 2005-2014, fertility of 2014, mean net arrivals of 2010-2014 | What a forecaster would have got |
| Observed flows | As they turned out from 2015 to 2022, Covid included | The rules, and the job paths of 2015 |

Net arrivals by age are a calculation (change in population less deaths), so they hold Insee's
statistical adjustments too. 2013 is left out: Mayotte enters the figures that year.

**The forecast** is the figure published for 2015, moved by the simulated change. The simulated 2015 is not
exactly the published one (table further down).

**Two naive forecasts.** "No change": 2015 again. "Trend": the change of 2010-2015, extended. "Better" ("yes") and "no"
mean a gap of more than two standard errors; "same" is in between. "± one draw" is the standard deviation between
draws: the noise of a single run.

**Other hindsight in the start:** pensioners by age (2022, moved back so as to give the published total of 2014), work and pay by
number of children (2020 and 2022), housing by type of household (2024), deaths by income (2020-2024), wealth and
top pay (2022-2024). Real pay grows by 0.7 % a year, the model's present setting, not a forecast of 2015.

## Known in 2015

"Before": the rules of 27 December. "(set)": fixed by an input, with no rule to make it change; left out of the count.

<!-- table: known_in_2015 -->
Before: against no change, better on 16, same on 2, worse on 9 of 27; against the trend, better on 8, same on 2, worse on 10 of 20.  
Now: against no change, better on 19, same on 1, worse on 7 of 27; against the trend, better on 10, same on 4, worse on 6 of 20.  
The error fell on 18 items and rose on 8.

|  | 2015 | Before | Now | Observed 2023 | Error now (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| People in households (million) | 64.71 | 67.43 | 67.05 | 66.68 | +0.37 (± 0.09) | -1.97 | +0.56 | yes / yes |
| Households (million) | 29.01 | 31.51 | 30.96 | 31.27 | -0.31 (± 0.08) | -2.26 | -0.30 | yes / same |
| People per household | 2.23 | 2.14 | 2.17 | 2.13 | +0.03 (± 0.01) | +0.10 | +0.03 | yes / same |
| Aged under 20 (%) | 24.7 | 24.2 | 24.8 | 23.4 | +1.4 (± 0.1) | +1.3 | +1.1 | **no** / **no** |
| Aged 65 and over (%) | 18.0 | 21.4 | 20.9 | 20.7 | +0.2 (± 0.2) | -2.8 | -0.6 | yes / yes |
| Aged 75 and over (%) | 8.5 | 10.2 | 9.8 | 9.5 | +0.3 (± 0.2) | -1.0 | -1.3 | yes / yes |
| Aged 80 and over (%) | 5.2 | 6.1 | 5.7 | 5.4 | +0.3 (± 0.0) | -0.2 | -0.2 | **no** / **no** |
| People living alone (million) | 10.25 | 12.33 | 11.98 | 12.22 | -0.24 (± 0.14) | -1.98 | -0.62 | yes / yes |
| - under 40 (million) | 2.74 | 3.47 | 3.19 | 3.34 | -0.15 (± 0.09) | -0.60 | - | yes / - |
| - 40 to 64 (million) | 3.62 | 3.48 | 4.28 | 4.12 | +0.16 (± 0.14) | -0.49 | - | yes / - |
| - 65 to 79 (million) | 2.24 | 3.19 | 2.94 | 3.02 | -0.08 (± 0.08) | -0.78 | - | yes / - |
| - 80 and over (million) | 1.65 | 2.20 | 1.58 | 1.75 | -0.17 (± 0.08) | -0.10 | - | **no** / - |
| Couples without a child at home (million) | 7.69 | 8.62 | 8.00 | 8.05 | -0.04 (± 0.12) | -0.36 | +0.00 | yes / same |
| Couples with a child at home (million) | 7.65 | 7.53 | 7.34 | 7.37 | -0.03 (± 0.14) | +0.28 | +0.20 | yes / yes |
| Single parents (million) | 2.83 | 2.96 | 3.20 | 3.27 | -0.06 (± 0.11) | -0.44 | +0.10 | yes / same |
| Households of people who are not a family (million) | 0.74 | 0.22 | 0.59 | 0.54 | +0.06 (± 0.06) | +0.21 | +0.22 | yes / yes |
| Living with their parents, 20-24 (%) | 47.0 | 38.5 | 43.6 | 49.6 | -5.9 (± 2.3) | -2.6 | - | **no** / - |
| Living with their parents, 25-34 (%) | 11.6 | 8.7 | 12.2 | 13.6 | -1.4 (± 1.1) | -2.0 | - | same / - |
| People in work (million) | 26.69 | 26.94 | 27.83 | 28.87 | -1.04 (± 0.25) | -2.18 | -1.91 | yes / yes |
| Employment rate, 25-49 (%) | 79.9 | 80.3 | 82.2 | 82.4 | -0.2 (± 0.6) | -2.5 | -5.9 | yes / yes |
| Employment rate, 50-64 (%) | 60.6 | 64.7 | 66.6 | 66.8 | -0.2 (± 1.0) | -6.2 | +2.8 | yes / yes |
| Employment rate, 60-64 (%) | 28.8 | 41.4 | 44.0 | 38.9 | +5.1 (± 1.2) | -10.1 | +5.9 | yes / yes |
| People aged 60 and over with a pension (million) | 14.38 | 16.59 | 16.15 | 15.84 | +0.31 (± 0.09) | -1.45 | +0.13 | yes / **no** |
| Home owners (%) | 57.6 | 56.4 | 55.2 | 57.5 | -2.3 (± 0.5) | +0.1 | -0.1 | **no** / **no** |
| Median yearly pay, 2023 euros | 21,608 | 22,964 | 22,790 | 22,270 | +520 (± 76) | -662 | - | yes / - |
| Pay: ninth decile / median (set) | 2.02 | 2.02 | 2.03 | 2.00 | +0.03 (± 0.02) | +0.02 | - | same / - |
| Pay: median / first decile (set) | 7.44 | 7.66 | 7.27 | 6.42 | +0.85 (± 0.30) | +1.02 | - | same / - |
| Share of taxable income, top 10 % (%) | 30.1 | 29.5 | 29.3 | 31.5 | -2.2 (± 0.2) | -1.4 | -1.1 | **no** / **no** |
| Share of taxable income, top 1 % (%) | 8.7 | 8.7 | 8.3 | 10.2 | -1.9 (± 0.1) | -1.5 | -1.3 | **no** / **no** |
<!-- end -->

## With the observed deaths, births and arrivals

<!-- table: observed_flows -->
Before: against no change, better on 15, same on 2, worse on 10 of 27; against the trend, better on 10, same on 1, worse on 9 of 20.  
Now: against no change, better on 19, same on 3, worse on 5 of 27; against the trend, better on 12, same on 4, worse on 4 of 20.  
The error fell on 20 items and rose on 7.

|  | 2015 | Before | Now | Observed 2023 | Error now (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| People in households (million) | 64.71 | 67.46 | 66.94 | 66.68 | +0.26 (± 0.07) | -1.97 | +0.56 | yes / yes |
| Households (million) | 29.01 | 31.64 | 31.23 | 31.27 | -0.05 (± 0.10) | -2.26 | -0.30 | yes / yes |
| People per household | 2.23 | 2.13 | 2.15 | 2.13 | +0.01 (± 0.01) | +0.10 | +0.03 | yes / yes |
| Aged under 20 (%) | 24.7 | 23.9 | 24.3 | 23.4 | +0.9 (± 0.2) | +1.3 | +1.1 | yes / yes |
| Aged 65 and over (%) | 18.0 | 21.2 | 20.7 | 20.7 | -0.0 (± 0.3) | -2.8 | -0.6 | yes / yes |
| Aged 75 and over (%) | 8.5 | 10.1 | 9.6 | 9.5 | +0.1 (± 0.2) | -1.0 | -1.3 | yes / yes |
| Aged 80 and over (%) | 5.2 | 6.1 | 5.6 | 5.4 | +0.2 (± 0.1) | -0.2 | -0.2 | same / same |
| People living alone (million) | 10.25 | 12.39 | 12.19 | 12.22 | -0.03 (± 0.16) | -1.98 | -0.62 | yes / yes |
| - under 40 (million) | 2.74 | 3.63 | 3.35 | 3.34 | +0.01 (± 0.09) | -0.60 | - | yes / - |
| - 40 to 64 (million) | 3.62 | 3.46 | 4.35 | 4.12 | +0.23 (± 0.18) | -0.49 | - | yes / - |
| - 65 to 79 (million) | 2.24 | 3.16 | 2.93 | 3.02 | -0.09 (± 0.08) | -0.78 | - | yes / - |
| - 80 and over (million) | 1.65 | 2.14 | 1.57 | 1.75 | -0.18 (± 0.08) | -0.10 | - | **no** / - |
| Couples without a child at home (million) | 7.69 | 8.76 | 8.19 | 8.05 | +0.15 (± 0.14) | -0.36 | +0.00 | yes / **no** |
| Couples with a child at home (million) | 7.65 | 7.48 | 7.14 | 7.37 | -0.23 (± 0.11) | +0.28 | +0.20 | same / same |
| Single parents (million) | 2.83 | 2.94 | 3.25 | 3.27 | -0.02 (± 0.11) | -0.44 | +0.10 | yes / yes |
| Households of people who are not a family (million) | 0.74 | 0.22 | 0.61 | 0.54 | +0.07 (± 0.06) | +0.21 | +0.22 | yes / yes |
| Living with their parents, 20-24 (%) | 47.0 | 39.0 | 44.0 | 49.6 | -5.5 (± 1.1) | -2.6 | - | **no** / - |
| Living with their parents, 25-34 (%) | 11.6 | 8.2 | 11.7 | 13.6 | -2.0 (± 0.4) | -2.0 | - | same / - |
| People in work (million) | 26.69 | 27.24 | 28.25 | 28.87 | -0.62 (± 0.25) | -2.18 | -1.91 | yes / yes |
| Employment rate, 25-49 (%) | 79.9 | 80.1 | 82.3 | 82.4 | -0.1 (± 0.8) | -2.5 | -5.9 | yes / yes |
| Employment rate, 50-64 (%) | 60.6 | 64.9 | 66.9 | 66.8 | +0.1 (± 1.3) | -6.2 | +2.8 | yes / yes |
| Employment rate, 60-64 (%) | 28.8 | 41.4 | 44.0 | 38.9 | +5.1 (± 2.4) | -10.1 | +5.9 | yes / same |
| People aged 60 and over with a pension (million) | 14.38 | 16.40 | 16.03 | 15.84 | +0.19 (± 0.16) | -1.45 | +0.13 | yes / same |
| Home owners (%) | 57.6 | 56.1 | 54.8 | 57.5 | -2.7 (± 0.3) | +0.1 | -0.1 | **no** / **no** |
| Median yearly pay, 2023 euros | 21,608 | 22,962 | 22,808 | 22,270 | +538 (± 75) | -662 | - | yes / - |
| Pay: ninth decile / median (set) | 2.02 | 2.02 | 2.02 | 2.00 | +0.02 (± 0.01) | +0.02 | - | same / - |
| Pay: median / first decile (set) | 7.44 | 7.71 | 7.34 | 6.42 | +0.93 (± 0.38) | +1.02 | - | same / - |
| Share of taxable income, top 10 % (%) | 30.1 | 29.5 | 29.2 | 31.5 | -2.3 (± 0.1) | -1.4 | -1.1 | **no** / **no** |
| Share of taxable income, top 1 % (%) | 8.7 | 8.7 | 8.2 | 10.2 | -2.0 (± 0.1) | -1.5 | -1.3 | **no** / **no** |
<!-- end -->

## What is still wrong, by order of importance

The order is ours: size of the error, and weight in the public accounts.

1. **Home owners.** The model loses 2.3 to 2.7 points in eight years; France lost 0.1. It did worse than before the corrections. The yearly chance of
   buying (`_BUY_HOME`) is assumed and has no source, and one of the two partners always loses the home when a couple separates. Property
   taxes and housing benefit depend on it. We did not isolate the cause of the worsening.
2. **Concentration of income.** The share of the top 1 % rose from 8.7 to 10.2 %; here it falls to 8.2 or 8.3 %. No rule can raise it. Part of the
   rise may come from the flat tax of 2018: not measured.
3. **Jobs.** Still 0.6 to 1.0 million too few. Employment at 25-49 is right, but only if unemployment falls as forecast in 2015. The rise at 15-24 (from
   28.3 to 34.9 %) was not expected: the labour force of these ages was projected flat. Read results after 2026 with the low and high cases side by side.
4. **Work at 60-64.** Five points too high (44 for 38.9 %). People not yet retired are all given the same high chance of a job, which
   does not fall as retirement comes later. A reform of the legal age uses other figures for the people it holds back (`retirement.HELD_BACK`): this
   concerns the path without reform.
5. **Leaving home at 20-24.** Still 5 to 6 points too few at their parents'. Part of it is a start that has too many (table below). Young people
   left later after 2015; the chances are constant.
6. **People over 80.** Those living alone are now too few by 0.2 million, when they were too many by 0.4. Their total is slightly
   too high. So too many live as a couple or with others: the balance between the two needs a look.
7. **Children.** People under 20 are too many by about one point, 1.4 as known in 2015. Fertility fell from 2.00 to 1.78 children per woman, which
   nobody had to foresee; but 0.9 remains with the observed births.
8. **Low pay.** The first decile came closer to the median (7.4 to 6.4 times below). The shape of pay is fixed.

People living alone and the number of households look slightly worse as known in 2015 than before. Before, large errors cancelled out; now each age is close, except after 80.

## Where the simulated 2015 differs from the published one

Items off by more than 2 % (one point for shares). The last columns give the error without our
correction, simulated 2023 less published 2023.

<!-- table: start -->
|  | Published 2015 | Simulated 2015 | Uncorrected error 2023, known in 2015 | same, observed flows |
| --- | --- | --- | --- | --- |
| Single parents (million) | 2.83 | 2.75 | -0.15 | -0.11 |
| Living with their parents, 20-24 (%) | 47.0 | 50.4 | -2.5 | -2.1 |
| People in work (million) | 26.69 | 25.58 | -2.19 | -1.79 |
| Employment rate, 25-49 (%) | 79.9 | 78.9 | -1.2 | -1.1 |
| People aged 60 and over with a pension (million) | 14.38 | 13.52 | -0.66 | -0.77 |
| Pay: ninth decile / median | 2.02 | 2.15 | +0.15 | +0.14 |
<!-- end -->

- **Pensioners:** the published figure counts care homes, the simulation does not.
- **Pay:** the simulation includes the self-employed. Its pay is gross, Insee's is net.

## Limits

- One period, eight years, with Covid at the end. **A blind test needs another one:** 2006 to 2015, or the years after 2023 as they are published.
- It says nothing of reforms, taxes or benefits. Not tested: wealth, inheritance, poverty, pensions in euros, pay by age, moves between income groups.
- Full pension without penalty: the model has 67 for all generations; it was 65 to 66 years and 7 months for those born before 1955.
- The reference person of a household was redefined between the two censuses. Insee found little effect on ages.
  We use people rather than reference persons wherever we can.
- The employment survey was revised in 2021. Insee's long series is corrected; at 55-64 we add its correction for all people
  aged 50-64 (1.1 points). A calculation.
- The trend for ages uses the whole population, as households by age were not read for 2010.

## Sources

Files downloaded and read on 27 and 28 December 2026. Addresses and checksums are in
`src/france_2040/data/backtest-2015.json`; `import_backtest.py` rebuilds it. The figures for jobs expected in 2015 are typed in `backtest.py`.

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
| Activity rates projected in 2011 | Insee Première n° 1345, workbook (1281165) |
| Activity rates of 2015 at 55-59 and 65-69 | Eurostat, `lfsa_argan` |
| Unemployment expected in 2015 | COR, annual report of June 2015, section 1.2 (document 2822) |
| Rules corrected since, and their sources | `docs/HOUSEHOLD_POPULATION.md` |
