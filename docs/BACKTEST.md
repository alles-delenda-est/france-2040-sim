# Backtest: 2015 to 2023

**Status (31 December 2026).** A test, not a result. The yearly rules of `population/` start from the France of 2015, run
for eight years, and are compared with the France of 2023. Code: `population/backtest.py`. Results: `docs/backtest.json`;
those of 27 December, before the corrections: `docs/backtest-before.json`. Three more rules were corrected on the evening of
28 December: home owners, income from capital, work after 60; then work before 25 and social housing. On 30 December, how couples form, when young people leave home, and deaths of people with and without a partner; on 31 December, the ages of children, lone parents, adults living beside the households and separations after 60. Rebuild (about three minutes):
`python -m france_2040.population.backtest`.

**This is no longer a blind test.** The first run, on 27 December, was. It showed which rules were wrong, and they were then rewritten.
Some were set on data up to 2015 only, others not (next section). A good score now shows that the corrections work on the
period that prompted them. It does not show that they will hold after 2026.

## In short

- **Better:** the error fell on 18 items of 27 and rose on 7 (known in 2015). The model now beats "nothing changes" on
  21 items of 28, against 16 before, and the plain trend on 10 of 21, against 8 of 20.
- **Mended:** leaving home, single parents, couples over 80, homes shared, people alone from 40 to 64, the number of people over 80 (mostly), home owners (0.3 to 0.6 point too many).
- **People alone, by age:** from 40 on, within 0.06 million at every age since 31 December (0.15 too many at 80 and over before).
- **Still too few:** households (0.7 million, 0.4 with what happened) and people alone under 40 (0.4, 0.25 with what happened). The clean test of 2006 to 2015 does not show it ([BLIND_TEST](BLIND_TEST.md)). The census changed its form in 2018: we
  think part of it is a change of definition ([HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md#the-remaining-population-gaps-31-december-2026)).
- **Jobs as a whole:** 0.9 to 1.2 million too few in 2023. Work before 25 was wrong from the start (25 % instead of 34.5 in 2026) and was mended on 28 December. What is
  left at 15-24, 5 points, is the rise that nobody forecast in 2015.
- **The rise in the share of income of the richest is not found again.** Up to half of it has a known cause that the model is not given: with the flat tax of 2018, dividends declared by
  households went from 14 to 23 billion € in one year, and a very small number of households receive them ([France Stratégie, 2020](https://www.vie-publique.fr/sites/default/files/rapport/pdf/276598.pdf)).
  Nine billion is some 0.8 point of taxable income [calculated, as if all of it went to the top 1 %]; their share rose by 1.5 points. The rest is not explained.
- **Jobs owe much to one forecast** that turned out nearly right: the fall in unemployment expected in 2015. Had unemployment stayed at 10 %, the model
  would miss about 2 million jobs instead of 1.2.

## Which rules knew the future

| Rule | Set on | Known in 2015? |
|---|---|---|
| Leaving home, forming a couple, sharing a home | Censuses of 2010 and 2015; since 30 December, their fall over time from the censuses of 2006 to 2023 | **No:** the fall is set on the years tested |
| Deaths with and without a partner | Deaths of 2019 and 2022 | **No** |
| New couples after 70 | Share of women over 80 in a couple in 2015 and 2023 | **No** |
| Births by rank | Births of 2012; spacing assumed | Yes |
| Ages of children at the start | Births by age of the mother, 1975 to 2014 | Yes |
| Law on retirement, by generation | Laws of 2010 and 2014, decree of 2012 | Yes |
| Labour force by age | Insee's projection of April 2011, from the level of 2015 | Yes |
| Unemployment | COR, June 2015, middle scenario: 7 % in 2025; straight line assumed | Yes |
| Separations | Panel 2014-2020; total of 2011-2014 | **No,** in part |
| Single parents who form a couple again | Survey of 2013-2014, published in 2017 | **No** |
| Who retires when, at a given legal age | Shares retired at the end of 2024, survey of 2020 | **No** |
| Entry into care homes, residents' deaths | Survey of 2023; its shares by age are used for all years | **No** |
| Savings, gifts, inheritance | 2017 to 2023 | **No** |
| Home owners by age and type of household | Held at the level of the start; surveys of 2013 and 2024 | **No,** in part |
| Who receives income from capital | Share of the top 1 % held at the level of the start | Yes |
| Work of people who wait longer for their pension | People born in 1954, the year before they left (DREES, 2026) | **No** |
| Parents without a job (1 January 2027) | Children whose parents have no job, 2019, moved to 2025 | **No** |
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
number of children (2020 and 2022), children whose parents have no job (2019), housing by type of household (2024), deaths by income (2020-2024), wealth and
top pay (2022-2024). Real pay grows by 0.7 % a year, the model's present setting, not a forecast of 2015.

## Known in 2015

"Before": the rules of 27 December. "(set)": fixed by an input, with no rule to make it change; left out of the count.

<!-- table: known_in_2015 -->
Before: against no change, better on 16, same on 2, worse on 9 of 27; against the trend, better on 8, same on 2, worse on 10 of 20.  
Now: against no change, better on 21, same on 3, worse on 4 of 28; against the trend, better on 10, same on 1, worse on 10 of 21.  
The error fell on 18 items and rose on 7.

|  | 2015 | Before | Now | Observed 2023 | Error now (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| People in households (million) | 64.71 | 67.43 | 67.17 | 66.68 | +0.48 (± 0.09) | -1.97 | +0.56 | yes / yes |
| Households (million) | 29.01 | 31.51 | 30.61 | 31.27 | -0.67 (± 0.06) | -2.26 | -0.30 | yes / **no** |
| People per household | 2.23 | 2.14 | 2.19 | 2.13 | +0.06 (± 0.00) | +0.10 | +0.03 | yes / **no** |
| Aged under 20 (%) | 24.7 | 24.2 | 24.7 | 23.4 | +1.4 (± 0.2) | +1.3 | +1.1 | same / **no** |
| Aged 65 and over (%) | 18.0 | 21.4 | 20.9 | 20.7 | +0.2 (± 0.1) | -2.8 | -0.6 | yes / yes |
| Aged 75 and over (%) | 8.5 | 10.2 | 9.8 | 9.5 | +0.3 (± 0.1) | -1.0 | -1.3 | yes / yes |
| Aged 80 and over (%) | 5.2 | 6.1 | 5.7 | 5.4 | +0.3 (± 0.1) | -0.2 | -0.2 | same / **no** |
| People living alone (million) | 10.25 | 12.33 | 11.72 | 12.22 | -0.50 (± 0.09) | -1.98 | -0.62 | yes / yes |
| - under 40 (million) | 2.74 | 3.47 | 2.90 | 3.34 | -0.44 (± 0.04) | -0.60 | - | yes / - |
| - 40 to 64 (million) | 3.62 | 3.48 | 4.08 | 4.12 | -0.04 (± 0.09) | -0.49 | - | yes / - |
| - 65 to 79 (million) | 2.24 | 3.19 | 2.99 | 3.02 | -0.03 (± 0.09) | -0.78 | - | yes / - |
| - 80 and over (million) | 1.65 | 2.20 | 1.76 | 1.75 | +0.01 (± 0.05) | -0.10 | - | yes / - |
| Couples without a child at home (million) | 7.69 | 8.62 | 7.62 | 8.05 | -0.42 (± 0.07) | -0.36 | +0.00 | **no** / **no** |
| Couples with a child at home (million) | 7.65 | 7.53 | 7.70 | 7.37 | +0.33 (± 0.11) | +0.28 | +0.20 | same / **no** |
| Single parents (million) | 2.83 | 2.96 | 3.13 | 3.27 | -0.13 (± 0.09) | -0.44 | +0.10 | yes / same |
| Households of people who are not a family (million) | 0.74 | 0.22 | 0.59 | 0.54 | +0.05 (± 0.06) | +0.21 | +0.22 | yes / yes |
| Living with their parents, 20-24 (%) | 47.0 | 38.5 | 50.3 | 49.6 | +0.8 (± 1.5) | -2.6 | - | yes / - |
| Living with their parents, 25-34 (%) | 11.6 | 8.7 | 12.2 | 13.6 | -1.4 (± 0.7) | -2.0 | - | yes / - |
| People in work (million) | 26.69 | 26.94 | 27.67 | 28.87 | -1.20 (± 0.18) | -2.18 | -1.91 | yes / yes |
| Employment rate, 15-24 (%) | 28.3 | - | 29.6 | 34.9 | -5.3 (± 1.5) | -6.6 | -9.3 | yes / yes |
| Employment rate, 25-49 (%) | 79.9 | 80.3 | 82.0 | 82.4 | -0.4 (± 0.5) | -2.5 | -5.9 | yes / yes |
| Employment rate, 50-64 (%) | 60.6 | 64.7 | 65.0 | 66.8 | -1.8 (± 0.7) | -6.2 | +2.8 | yes / yes |
| Employment rate, 60-64 (%) | 28.8 | 41.4 | 38.1 | 38.9 | -0.8 (± 2.4) | -10.1 | +5.9 | yes / yes |
| People aged 60 and over with a pension (million) | 14.38 | 16.59 | 16.10 | 15.84 | +0.27 (± 0.15) | -1.45 | +0.13 | yes / **no** |
| Home owners (%) | 57.6 | 56.4 | 58.1 | 57.5 | +0.6 (± 0.3) | +0.1 | -0.1 | **no** / **no** |
| Median yearly pay, 2023 euros | 21,608 | 22,964 | 22,818 | 22,270 | +548 (± 155) | -662 | - | yes / - |
| Pay: ninth decile / median (set) | 2.02 | 2.02 | 2.03 | 2.00 | +0.03 (± 0.03) | +0.02 | - | same / - |
| Pay: median / first decile (set) | 7.44 | 7.66 | 7.37 | 6.42 | +0.95 (± 0.35) | +1.02 | - | same / - |
| Share of taxable income, top 10 % (%) | 30.1 | 29.5 | 29.4 | 31.5 | -2.1 (± 0.1) | -1.4 | -1.1 | **no** / **no** |
| Share of taxable income, top 1 % (%) | 8.7 | 8.7 | 8.6 | 10.2 | -1.6 (± 0.1) | -1.5 | -1.3 | **no** / **no** |
<!-- end -->

## With the observed deaths, births and arrivals

<!-- table: observed_flows -->
Before: against no change, better on 15, same on 2, worse on 10 of 27; against the trend, better on 10, same on 1, worse on 9 of 20.  
Now: against no change, better on 23, same on 2, worse on 3 of 28; against the trend, better on 11, same on 3, worse on 7 of 21.  
The error fell on 18 items and rose on 6.

|  | 2015 | Before | Now | Observed 2023 | Error now (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| People in households (million) | 64.71 | 67.46 | 66.99 | 66.68 | +0.31 (± 0.07) | -1.97 | +0.56 | yes / yes |
| Households (million) | 29.01 | 31.64 | 30.84 | 31.27 | -0.44 (± 0.06) | -2.26 | -0.30 | yes / **no** |
| People per household | 2.23 | 2.13 | 2.17 | 2.13 | +0.04 (± 0.00) | +0.10 | +0.03 | yes / **no** |
| Aged under 20 (%) | 24.7 | 23.9 | 24.2 | 23.4 | +0.8 (± 0.3) | +1.3 | +1.1 | yes / yes |
| Aged 65 and over (%) | 18.0 | 21.2 | 20.7 | 20.7 | -0.0 (± 0.1) | -2.8 | -0.6 | yes / yes |
| Aged 75 and over (%) | 8.5 | 10.1 | 9.7 | 9.5 | +0.2 (± 0.1) | -1.0 | -1.3 | yes / yes |
| Aged 80 and over (%) | 5.2 | 6.1 | 5.6 | 5.4 | +0.2 (± 0.1) | -0.2 | -0.2 | same / same |
| People living alone (million) | 10.25 | 12.39 | 11.97 | 12.22 | -0.25 (± 0.12) | -1.98 | -0.62 | yes / yes |
| - under 40 (million) | 2.74 | 3.63 | 3.09 | 3.34 | -0.25 (± 0.06) | -0.60 | - | yes / - |
| - 40 to 64 (million) | 3.62 | 3.46 | 4.12 | 4.12 | +0.00 (± 0.11) | -0.49 | - | yes / - |
| - 65 to 79 (million) | 2.24 | 3.16 | 3.04 | 3.02 | +0.02 (± 0.07) | -0.78 | - | yes / - |
| - 80 and over (million) | 1.65 | 2.14 | 1.72 | 1.75 | -0.02 (± 0.06) | -0.10 | - | yes / - |
| Couples without a child at home (million) | 7.69 | 8.76 | 7.83 | 8.05 | -0.22 (± 0.14) | -0.36 | +0.00 | yes / **no** |
| Couples with a child at home (million) | 7.65 | 7.48 | 7.54 | 7.37 | +0.17 (± 0.09) | +0.28 | +0.20 | yes / same |
| Single parents (million) | 2.83 | 2.94 | 3.07 | 3.27 | -0.20 (± 0.10) | -0.44 | +0.10 | yes / **no** |
| Households of people who are not a family (million) | 0.74 | 0.22 | 0.58 | 0.54 | +0.04 (± 0.06) | +0.21 | +0.22 | yes / yes |
| Living with their parents, 20-24 (%) | 47.0 | 39.0 | 50.2 | 49.6 | +0.7 (± 1.6) | -2.6 | - | yes / - |
| Living with their parents, 25-34 (%) | 11.6 | 8.2 | 12.2 | 13.6 | -1.4 (± 0.6) | -2.0 | - | yes / - |
| People in work (million) | 26.69 | 27.24 | 28.02 | 28.87 | -0.85 (± 0.19) | -2.18 | -1.91 | yes / yes |
| Employment rate, 15-24 (%) | 28.3 | - | 29.6 | 34.9 | -5.3 (± 1.3) | -6.6 | -9.3 | yes / yes |
| Employment rate, 25-49 (%) | 79.9 | 80.1 | 82.0 | 82.4 | -0.4 (± 0.4) | -2.5 | -5.9 | yes / yes |
| Employment rate, 50-64 (%) | 60.6 | 64.9 | 65.5 | 66.8 | -1.3 (± 1.1) | -6.2 | +2.8 | yes / yes |
| Employment rate, 60-64 (%) | 28.8 | 41.4 | 38.4 | 38.9 | -0.5 (± 2.0) | -10.1 | +5.9 | yes / yes |
| People aged 60 and over with a pension (million) | 14.38 | 16.40 | 15.97 | 15.84 | +0.14 (± 0.13) | -1.45 | +0.13 | yes / same |
| Home owners (%) | 57.6 | 56.1 | 57.8 | 57.5 | +0.3 (± 0.4) | +0.1 | -0.1 | **no** / **no** |
| Median yearly pay, 2023 euros | 21,608 | 22,962 | 22,814 | 22,270 | +544 (± 190) | -662 | - | same / - |
| Pay: ninth decile / median (set) | 2.02 | 2.02 | 2.03 | 2.00 | +0.03 (± 0.03) | +0.02 | - | same / - |
| Pay: median / first decile (set) | 7.44 | 7.71 | 7.27 | 6.42 | +0.86 (± 0.30) | +1.02 | - | same / - |
| Share of taxable income, top 10 % (%) | 30.1 | 29.5 | 29.4 | 31.5 | -2.2 (± 0.1) | -1.4 | -1.1 | **no** / **no** |
| Share of taxable income, top 1 % (%) | 8.7 | 8.7 | 8.6 | 10.2 | -1.7 (± 0.1) | -1.5 | -1.3 | **no** / **no** |
<!-- end -->

## What is still wrong, by order of importance

The order is ours: size of the error, and weight in the public accounts.

1. **Jobs.** Still 0.9 to 1.2 million too few. Employment at 25-49 is right, but only if unemployment falls as forecast in 2015. The rise at 15-24 (from
   28.3 to 34.9 %) was not expected: the labour force of these ages was projected flat. Read results after 2026 with the low and high cases side by side.
2. **Concentration of income.** The share of the top 1 % rose from 8.7 to 10.2 %; here it stays near 8.6 %. It used to fall, because high incomes and large
   portfolios drifted apart in the simulation: the top 1 % now keep their share of income from capital. Up to
   half of the rise may come from the flat tax of 2018 (see above).
3. **Home owners.** 0.3 to 0.6 point too many. Each age and type of household buys until it has its share again (`population/homes.py`). Until 28 December one assumed rate of purchase stood for all ages, and the start
   had a jump at 65 (59 % of owners at 60-64, 83 % at 65-69).
4. **Work at 60-64.** Right within the noise (38 for 38.9 %; one draw moves by about three points). People who wait longer for their pension than at the start
   work less than the others: 66 % instead of 77 %, the figure already used for a later legal age.
5. **Leaving home at 20-24.** Now right within the noise, against 5 points too few at their parents' before 30 December. The chance now falls with time, as in the censuses.
6. **People over 80.** Those living alone are now right, after too few by 0.2 million. Their total is slightly
   too high. Until 30 December they formed new couples as often as people of 60.
7. **Children.** People under 20 are too many by about one point, 1.4 as known in 2015. Fertility fell from 2.00 to 1.78 children per woman, which
   nobody had to foresee; but 0.8 remains with the observed births.
8. **Low pay.** The first decile came closer to the median (7.4 to 6.4 times below). The shape of pay is fixed.

Households are 0.4 million too few with the observed flows, and people alone under 40, 0.25 million too few.

## Where the simulated 2015 differs from the published one

Items off by more than 2 % (one point for shares). The last columns give the error without our
correction, simulated 2023 less published 2023.

<!-- table: start -->
|  | Published 2015 | Simulated 2015 | Uncorrected error 2023, known in 2015 | same, observed flows |
| --- | --- | --- | --- | --- |
| Single parents (million) | 2.83 | 2.76 | -0.22 | -0.28 |
| Living with their parents, 20-24 (%) | 47.0 | 48.7 | +2.5 | +2.4 |
| Employment rate, 15-24 (%) | 28.3 | 30.4 | -3.2 | -3.2 |
| Employment rate, 25-49 (%) | 79.9 | 78.6 | -1.7 | -1.7 |
| People aged 60 and over with a pension (million) | 14.38 | 13.65 | -0.55 | -0.68 |
| Pay: ninth decile / median | 2.02 | 2.16 | +0.17 | +0.16 |
| Pay: median / first decile | 7.44 | 7.04 | +0.56 | +0.46 |
<!-- end -->

- **Pensioners:** the published figure counts care homes, the simulation does not.
- **Pay:** the simulation includes the self-employed. Its pay is gross, Insee's is net.

## Limits

- One period, eight years, with Covid at the end. **A blind test needs another one:** see [BLIND_TEST.md](BLIND_TEST.md), 2006 to 2015.
- It says nothing of reforms, taxes or benefits. Not tested: wealth, inheritance, poverty, pensions in euros, pay by age, moves between income groups.
- Full pension without penalty: the model has 67 for all generations; it was 65 to 66 years and 7 months for those born before 1955.
- The reference person of a household was redefined between the two censuses. Insee found little effect on ages as a whole, but it is large for lone parents
  ([HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md)). Lone parents are now counted by their own age.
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
