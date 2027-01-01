# Blind test: 2006 to 2015

The yearly rules of `population/` start from the France of 2006, run for nine years, and are compared with the France of 2015.
The first test ([BACKTEST.md](BACKTEST.md), 2015 to 2023) is no longer blind: its errors led us to rewrite the rules. This one checks
the rewritten rules on years that did not serve to correct them. Code: `population/blind_test.py`. Results: `docs/blind-test.json`. Rebuild
(four minutes): `python -m france_2040.population.blind_test`.

**Order of events, 30 December 2026.** Protocol: commit `0ca1941`. Inputs of 2006 and code: commit `864d113`. First run: after both. Its
results are the ones below, kept as they came. (It stopped while writing its file, on a type of number;
that line was mended and the same draws run again.)

## In short

- **Passed, but narrowly.** As known in 2006, the rules just reach the two scores asked: 9 items of 13 better than "no change", 5 of 9 not worse than the
  trend.
- **Good:** ageing and pensioners. With the law and the crisis that really came, the number of pensioners is right to 0.1 %, and work at 60-64 rises by 11 points for 13
  observed.
- **Jobs: wrong forecast, better rules.** With what was known in 2006, 0.8 million jobs too many: unemployment was to fall to 4.5 %, it rose to 10.4 %.
  With the real unemployment, 0.6 million too few (2.3 %, just outside our limit). The rise in work at 55-59 is missing: Insee did not expect it either.
- **Incomes: weak.** The share of the top 10 % falls by 1.1 points in the model and by 0.3 in the tax tables. "Nothing changes" does better.
- **Bad: ways of living** (corrected since, table "After the test"). They do not count in the verdict, as their rules were set on the censuses of 2010 and 2015. **Even so, they fail:** 0.9
  million too many people alone (9 %), 0.35 million too many single parents, 0.5 million too few couples with a child, and 1.8 points too few home owners. The
  good scores of 2015-2023 on these items owe something to the period.
- **For 2040:** trust totals by age, pensioners and jobs at a given unemployment more than the number of people alone, single parents or owners.

## Result

<!-- table: verdict -->
|  | Asked before the run | Got | Met? |
| --- | --- | --- | --- |
| Naive forecasts, « Known in 2006 » | better than no change on 9 of 13, not worse than the trend on 5 of 9 | 9 of 13, 5 of 9 | yes |
| Naive forecasts, « What happened » | better than no change on 9 of 13, not worse than the trend on 5 of 9 | 10 of 13, 8 of 9 | yes |
| People in households | within 1.0 % | +0.4 % | yes |
| Aged 65 and over | within 0.3 point | +0.3 point | yes |
| People in work | within 2.0 % | -2.3 % | **no** |
| Employment rate, 60-64 | within 3.0 point | -2.4 point | yes |
| People aged 60 and over with a pension | within 3.0 % | -0.1 % | yes |
| Share of taxable income, top 1 % | within 0.7 point | +0.4 point | yes |
| Households (for information) | within 1.5 % | +2.0 % | **no** |
| People living alone (for information) | within 3.0 % | +9.0 % | **no** |
| Home owners (for information) | within 1.0 point | -1.8 point | **no** |
| **Whole test** | both runs, and 4 of the 6 tolerances | 5 of 6 tolerances | **passed** |
<!-- end -->

**How solid is the pass?** As known in 2006, one item less and it fails. Ten other random draws, run afterwards, pass too, again with 9 of 13
and 5 of 9, but with 4 tolerances of 6 instead of 5: work at 60-64 is then 3.1 points too low. So the pass does not hang on luck in the draws, and it is narrow.

## Known in 2006

What a forecaster using the model would have got. Blind items first, then the others.

<!-- table: known_in_2006_blind -->
|  | 2006 | Model 2015 | Published 2015 | Error (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| People in households (million) | 61.70 | 64.59 | 64.71 | -0.12 (± 0.09) | -3.01 | +0.62 | yes / yes |
| Aged under 20 (%) | 25.3 | 24.2 | 24.7 | -0.4 (± 0.2) | +0.6 | -0.3 | yes / **no** |
| Aged 65 and over (%) | 15.9 | 18.3 | 18.0 | +0.3 (± 0.2) | -2.1 | -1.8 | yes / yes |
| Aged 75 and over (%) | 7.6 | 8.6 | 8.5 | +0.0 (± 0.2) | -0.9 | -0.0 | yes / same |
| Aged 80 and over (%) | 4.1 | 5.4 | 5.2 | +0.2 (± 0.1) | -1.1 | -0.5 | yes / yes |
| People in work (million) | 25.92 | 27.46 | 26.69 | +0.77 (± 0.21) | -0.77 | +1.55 | same / yes |
| Employment rate, 15-24 (%) | 29.9 | 36.7 | 28.3 | +8.4 (± 1.5) | +1.6 | +3.5 | **no** / **no** |
| Employment rate, 25-49 (%) | 81.7 | 85.2 | 79.9 | +5.3 (± 1.1) | +1.8 | +4.0 | **no** / **no** |
| Employment rate, 50-64 (%) | 54.3 | 56.3 | 60.6 | -4.3 (± 1.2) | -6.3 | -0.0 | yes / **no** |
| Employment rate, 60-64 (%) | 15.4 | 19.7 | 28.8 | -9.1 (± 2.3) | -13.4 | - | yes / - |
| People aged 60 and over with a pension (million) | 11.80 | 14.83 | 14.38 | +0.44 (± 0.21) | -2.58 | - | yes / - |
| Share of taxable income, top 10 % (%) | 30.5 | 29.3 | 30.1 | -0.8 (± 0.1) | +0.3 | - | **no** / - |
| Share of taxable income, top 1 % (%) | 9.4 | 9.1 | 8.7 | +0.3 (± 0.1) | +0.7 | - | yes / - |
<!-- end -->

<!-- table: known_in_2006_not_blind -->
|  | 2006 | Model 2015 | Published 2015 | Error (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Households (million) | 26.70 | 29.60 | 29.01 | +0.59 (± 0.06) | -2.32 | +0.71 | yes / yes |
| People per household | 2.31 | 2.18 | 2.23 | -0.05 (± 0.00) | +0.08 | -0.06 | yes / yes |
| People living alone (million) | 8.77 | 11.29 | 10.25 | +1.05 (± 0.08) | -1.48 | +0.16 | yes / **no** |
| - under 40 (million) | 2.65 | 3.37 | 2.74 | +0.63 (± 0.07) | -0.09 | - | **no** / - |
| - 40 to 64 (million) | 2.85 | 4.08 | 3.62 | +0.45 (± 0.08) | -0.77 | - | yes / - |
| - 65 to 79 (million) | 2.01 | 2.33 | 2.24 | +0.10 (± 0.04) | -0.23 | - | yes / - |
| - 80 and over (million) | 1.26 | 1.51 | 1.65 | -0.14 (± 0.04) | -0.39 | - | yes / - |
| Couples without a child at home (million) | 7.20 | 7.69 | 7.69 | +0.00 (± 0.12) | -0.49 | +0.70 | yes / yes |
| Couples with a child at home (million) | 7.76 | 7.06 | 7.65 | -0.59 (± 0.08) | +0.11 | -0.26 | **no** / **no** |
| Single parents (million) | 2.36 | 3.15 | 2.83 | +0.32 (± 0.08) | -0.47 | -0.04 | yes / **no** |
| Households of people who are not a family (million) | 0.75 | 0.57 | 0.74 | -0.17 (± 0.05) | +0.00 | +0.32 | **no** / yes |
| Living with their parents, 20-24 (%) | 45.7 | 46.3 | 47.0 | -0.7 (± 1.6) | -1.3 | - | same / - |
| Living with their parents, 25-34 (%) | 10.8 | 12.8 | 11.6 | +1.2 (± 0.9) | -0.8 | - | same / - |
| Home owners (%) | 57.2 | 55.4 | 57.6 | -2.2 (± 0.3) | -0.4 | +1.8 | **no** / **no** |
<!-- end -->

## What happened

With the deaths, births, arrivals and unemployment observed, and the law of 2010. The labour force still follows the projection of 2006.

<!-- table: what_happened_blind -->
|  | 2006 | Model 2015 | Published 2015 | Error (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| People in households (million) | 61.70 | 64.98 | 64.71 | +0.27 (± 0.11) | -3.01 | +0.62 | yes / yes |
| Aged under 20 (%) | 25.3 | 24.9 | 24.7 | +0.2 (± 0.3) | +0.6 | -0.3 | yes / same |
| Aged 65 and over (%) | 15.9 | 18.2 | 18.0 | +0.3 (± 0.2) | -2.1 | -1.8 | yes / yes |
| Aged 75 and over (%) | 7.6 | 8.6 | 8.5 | +0.1 (± 0.2) | -0.9 | -0.0 | yes / same |
| Aged 80 and over (%) | 4.1 | 5.4 | 5.2 | +0.2 (± 0.1) | -1.1 | -0.5 | yes / yes |
| People in work (million) | 25.92 | 26.07 | 26.69 | -0.61 (± 0.29) | -0.77 | +1.55 | same / yes |
| Employment rate, 15-24 (%) | 29.9 | 29.6 | 28.3 | +1.3 (± 1.5) | +1.6 | +3.5 | same / yes |
| Employment rate, 25-49 (%) | 81.7 | 80.7 | 79.9 | +0.8 (± 0.6) | +1.8 | +4.0 | yes / yes |
| Employment rate, 50-64 (%) | 54.3 | 57.2 | 60.6 | -3.4 (± 1.3) | -6.3 | -0.0 | yes / **no** |
| Employment rate, 60-64 (%) | 15.4 | 26.4 | 28.8 | -2.4 (± 2.1) | -13.4 | - | yes / - |
| People aged 60 and over with a pension (million) | 11.80 | 14.37 | 14.38 | -0.01 (± 0.20) | -2.58 | - | yes / - |
| Share of taxable income, top 10 % (%) | 30.5 | 29.4 | 30.1 | -0.7 (± 0.2) | +0.3 | - | **no** / - |
| Share of taxable income, top 1 % (%) | 9.4 | 9.2 | 8.7 | +0.4 (± 0.1) | +0.7 | - | yes / - |
<!-- end -->

<!-- table: what_happened_not_blind -->
|  | 2006 | Model 2015 | Published 2015 | Error (± one draw) | Error: no change | Error: trend | Better than no change / trend? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Households (million) | 26.70 | 29.59 | 29.01 | +0.57 (± 0.06) | -2.32 | +0.71 | yes / yes |
| People per household | 2.31 | 2.20 | 2.23 | -0.03 (± 0.01) | +0.08 | -0.06 | yes / yes |
| People living alone (million) | 8.77 | 11.16 | 10.25 | +0.92 (± 0.10) | -1.48 | +0.16 | yes / **no** |
| - under 40 (million) | 2.65 | 3.24 | 2.74 | +0.50 (± 0.09) | -0.09 | - | **no** / - |
| - 40 to 64 (million) | 2.85 | 4.11 | 3.62 | +0.49 (± 0.14) | -0.77 | - | yes / - |
| - 65 to 79 (million) | 2.01 | 2.30 | 2.24 | +0.07 (± 0.09) | -0.23 | - | yes / - |
| - 80 and over (million) | 1.26 | 1.50 | 1.65 | -0.15 (± 0.05) | -0.39 | - | yes / - |
| Couples without a child at home (million) | 7.20 | 7.65 | 7.69 | -0.03 (± 0.07) | -0.49 | +0.70 | yes / yes |
| Couples with a child at home (million) | 7.76 | 7.18 | 7.65 | -0.47 (± 0.09) | +0.11 | -0.26 | **no** / **no** |
| Single parents (million) | 2.36 | 3.18 | 2.83 | +0.35 (± 0.07) | -0.47 | -0.04 | yes / **no** |
| Households of people who are not a family (million) | 0.75 | 0.57 | 0.74 | -0.17 (± 0.07) | +0.00 | +0.32 | **no** / yes |
| Living with their parents, 20-24 (%) | 45.7 | 45.2 | 47.0 | -1.8 (± 1.7) | -1.3 | - | same / - |
| Living with their parents, 25-34 (%) | 10.8 | 12.8 | 11.6 | +1.2 (± 0.8) | -0.8 | - | same / - |
| Home owners (%) | 57.2 | 55.8 | 57.6 | -1.8 (± 0.4) | -0.4 | +1.8 | **no** / same |
<!-- end -->

## After the test: rules corrected

On 30 December, after this first run, we corrected how couples form, and made two chances fall with time; then deaths by having a partner or not, couples by sex and the ages of children; on 31 December, adults living beside the households, old parents and separations after 60; on 1 January 2027, children whose parents have no job, set on 2019 ([HOUSEHOLD_POPULATION.md](HOUSEHOLD_POPULATION.md)). The fall was measured on censuses that include 2006 to 2015.
**So this second table is no longer blind,** and the verdict above does not move. `docs/blind-test-after.json`, run "What happened":

<!-- table: after -->
|  | Published 2015 | Error: first run | Error: present rules | Error: no change |
| --- | --- | --- | --- | --- |
| People in households (million) (blind) | 64.71 | +0.27 | +0.46 | -3.01 |
| Households (million) | 29.01 | +0.57 | -0.00 | -2.32 |
| People per household | 2.23 | -0.03 | +0.02 | +0.08 |
| Aged under 20 (%) (blind) | 24.7 | +0.2 | +0.6 | +0.6 |
| Aged 65 and over (%) (blind) | 18.0 | +0.3 | +0.1 | -2.1 |
| Aged 75 and over (%) (blind) | 8.5 | +0.1 | +0.1 | -0.9 |
| Aged 80 and over (%) (blind) | 5.2 | +0.2 | +0.1 | -1.1 |
| People living alone (million) | 10.25 | +0.92 | +0.25 | -1.48 |
| - under 40 (million) | 2.74 | +0.50 | -0.07 | -0.09 |
| - 40 to 64 (million) | 3.62 | +0.49 | +0.22 | -0.77 |
| - 65 to 79 (million) | 2.24 | +0.07 | +0.09 | -0.23 |
| - 80 and over (million) | 1.65 | -0.15 | +0.01 | -0.39 |
| Couples without a child at home (million) | 7.69 | -0.03 | +0.09 | -0.49 |
| Couples with a child at home (million) | 7.65 | -0.47 | -0.00 | +0.11 |
| Single parents (million) | 2.83 | +0.35 | -0.08 | -0.47 |
| Households of people who are not a family (million) | 0.74 | -0.17 | -0.25 | +0.00 |
| Living with their parents, 20-24 (%) | 47.0 | -1.8 | -1.9 | -1.3 |
| Living with their parents, 25-34 (%) | 11.6 | +1.2 | -1.2 | -0.8 |
| People in work (million) (blind) | 26.69 | -0.61 | -0.71 | -0.77 |
| Employment rate, 15-24 (%) (blind) | 28.3 | +1.3 | -0.3 | +1.6 |
| Employment rate, 25-49 (%) (blind) | 79.9 | +0.8 | +1.2 | +1.8 |
| Employment rate, 50-64 (%) (blind) | 60.6 | -3.4 | -4.1 | -6.3 |
| Employment rate, 60-64 (%) (blind) | 28.8 | -2.4 | -2.2 | -13.4 |
| People aged 60 and over with a pension (million) (blind) | 14.38 | -0.01 | +0.01 | -2.58 |
| Home owners (%) | 57.6 | -1.8 | +0.1 | -0.4 |
| Share of taxable income, top 10 % (%) (blind) | 30.1 | -0.7 | -0.8 | +0.3 |
| Share of taxable income, top 1 % (%) (blind) | 8.7 | +0.4 | +0.4 | +0.7 |
<!-- end -->

## Why it is wrong where it is wrong

1. **People alone, single parents, couples.** Not the yearly chances, but how the simulation uses them. The chances of leaving home, forming a couple and sharing a home turn the
   census of 2010 into that of 2015. Applied by calculation to the census of 2006, they also give the couples of 2015, within half a point at nearly all ages from 20 to 64 (1.4 points
   too few at 25-29). The simulation forms fewer couples than they say, for two reasons: it takes the smaller of the numbers of men and women ready to form a couple (about 13 %
   below the mean of the two), and it lowers the chance of single parents without raising that of the others. A third fault works the other way after 70: people who lost their partner
   form a couple as often as at 60, hence too many couples and too few people alone over 80. Corrected after this run.
2. **Home owners.** Each age and type of household keeps its share of owners. When the model makes too many people alone, who own less often, owners fall. In the
   survey they rose by 0.4 point.
3. **Work at 50-64.** Between 2006 and 2015, employment at 55-59 went from 56 to 70 %. Insee's projection of 2006 had the labour force of that age gain 3 to 7 points. The end of
   early retirement schemes and of the exemption from looking for work probably played a part. No rule of the model describes them.
4. **Top 10 %.** Its share falls in the model in the first test too. Still not explained.

## Protocol

*Written before the run. This section, down to "What cannot be tested", has the wording of commit `0ca1941`.*

### What is fixed in advance

- **The rules** are those of commit `84fc902` (30 December 2026). None is changed for this test, whatever it shows. Only inputs change:
  the start population, the law of the time, and the paths of deaths, births, arrivals, labour force and unemployment.
- **The first complete run is the one published**, good or bad. If a mistake in the inputs or in the code of the test is found later, both
  results are shown, with the reason.
- **Ten random draws** for each run, as in the first test. The forecast is the figure published for 2006 moved by the simulated change.
- "Better", "same" and "worse" than a naive forecast mean what they mean in the first test: a gap of more than two standard errors.
  "No change": 2006 again. "Trend": the yearly change from 1999 to 2006, extended.

**What "blind" does not mean.** We know the published figures of 2015: they were the start of the first test. Blind means that no rule was set, or
chosen, by looking at the years 2006 to 2015.

### Two runs

| | Known in 2006 | What happened |
|---|---|---|
| Deaths | Trend of 1996-2005, by ten-year age group | As they turned out |
| Births | Rates of 2005 (1.9 children per woman, Insee's assumption too) | As they turned out |
| Net arrivals | 100,000 a year (Insee's projections of July 2006) | As they turned out; 2013, when Mayotte enters the figures, is the mean of 2012 and 2014 |
| Law on retirement | Law of 2003: legal age 60, more quarters required | The same, then the law of 2010: legal age rising to 62 |
| Unemployment | COR, March 2006: down to 4.5 % in 2015, straight line | As it turned out, the crisis of 2008 included |
| Labour force by age | Insee's projection of July 2006 | **The same projection:** giving the observed rates would test nothing |

The second run separates bad luck from bad rules: what is still wrong there cannot be blamed on the crisis.

### Which rules are blind

**Blind:** set on data from outside 2006-2015, or arithmetic only.

- Ageing: number of people, share aged under 20, 65, 75 and 80 and over. The easy part: births and deaths do most of the work.
- Work: people in work, employment rates at 15-24, 25-49, 50-64 and 60-64.
- People aged 60 and over with a pension. Who leaves when, at a given legal age, was set on the end of 2024.
- Share of taxable income of the top 10 % and of the top 1 %.

Some of these rules use later data (retirement: 2020 and 2024; care homes: 2023; work by number of children: 2020 and 2022). A
forecaster of 2006 could not have had them. The test shows whether they hold under another law and in other years.

**Not blind:** reported apart, and never counted in the verdict.

| Rule | Why |
|---|---|
| Leaving home, forming a couple, sharing a home | Set on the censuses of 2010 and 2015 |
| Separations | Panel of 2014-2020, total of 2011-2014 |
| Births by rank | Births of 2012 |
| Home owners keep their share by age and type of household | Chosen knowing that owners were 57.7 % in 2010 and 57.6 % in 2015 |

So households, people living alone, couples, single parents, young adults at their parents' and home owners are not a blind test here.

### What counts as a pass

Set before the run. The tolerances are about the size of the errors of the first test with observed flows.

**1. Against naive forecasts** (13 blind items, both runs). Better than "no change" on at least 9 of the 13; better than, or the same as, the trend on
at least 5 of the 9 that have one (no figures for 1999 on pensions and on work at 60-64; tax incomes are not comparable before 2006).

**2. Size of the errors in 2015** (run "What happened"). At least four of these six:

| Item | Tolerance |
|---|---|
| People in households | 1 % |
| Aged 65 and over | 0.3 point |
| People in work | 2 % |
| Employment rate at 60-64 | 3 points |
| People aged 60 and over with a pension | 3 % |
| Share of taxable income, top 1 % | 0.7 point |

The test is passed if both hold, and failed otherwise. Each item is also judged alone: passing on average does not excuse a rule that fails.

For information, not blind: households within 1.5 %, people living alone within 3 %, home owners within 1 point.

### What cannot be tested

- **Poverty and standards of living.** They need the taxes and benefits of 2006 and of 2015; policyengine-fr holds those of 2024 and 2025 only.
- **Pay.** Its growth is an assumption of the model, not a rule, and no table for 2006 on the definition of 2015 was found for the first decile.
- **Wealth, inheritance, home loans, land prices:** no yearly series found on the model's definitions.

## The inputs of 2006

Same method as in the first test, from the tables of 2006 (sources below). What differs:

- **Pensioners by age:** no table found for 2005. The profile of 2022 is moved by the change in the mean age of retirement (60.55 years in 2005, 62.68 in 2022), and the
  shares from 67 are lowered by 3 % to give the published total. Check: 61 and 74 % retired at 60 and 61, against 64 and 76 % in 2010, before the legal age rose (DREES).
- **Full pension without penalty** at 65, the law of the time, instead of 67.
- **Labour force expected in 2006:** by five-year age group, only graphs were published. We read them, within about half a point.
- **Children at home:** 2007, the first year published. **Pay, first decile:** that of 2015.
- **Later data kept in the start,** as in the first test: work and pay by number of children, housing by type of household, deaths by income, wealth and top pay.

## Limits

- One period of nine years. A single pass proves little, all the more as ageing makes up five items of the 13.
- **Top 1 % in 2006:** the tax table stops at 97,500 euros, and 1 % of households are above. The rest is extended by a Pareto law. The same cut on the table of 2015 gives 8.4 or 8.5 %
  instead of 8.7: the figure for 2006 may be 0.3 point too low, and the error of the model that much larger, at the edge of the limit. The verdict would not change.
- **Pensioners:** DREES's series has breaks in 2008 and 2012.
- **Employment at 60-64:** Eurostat, plus Insee's correction for all people of 50-64 (1.0 point in 2006, 1.1 in 2015). A calculation.
- The households of 2006 have 1.8 % fewer people than the census, mostly adults hosted by a family. The first run left them out; since 31 December they are followed beside the households.

## Sources

Addresses and checksums are in `src/france_2040/data/blind-test-2006.json`; `import_blind_test.py` rebuilds it. The figures of 2015 are those of [BACKTEST.md](BACKTEST.md).

| What | Source |
|---|---|
| Households, families, people by way of living, 2006 | Insee, census 2006, tables MEN5, MEN7 (2120397) and FAM1 (2120428) |
| Households by type, 1999 | Insee, main indicators (2044600) |
| Population, deaths, fertility by age | Insee, projections 2026, file of the central case (8990852) |
| Children at home, employment, owners by year | Insee, 2381504, 2490449, 2415555 |
| Owners by age, 2006 | Insee, housing survey 2006, table CAR_T7 (1912092) |
| Employment and activity from 50; unemployment | Eurostat, `lfsa_ergan`, `lfsa_argan`, `une_rt_a`, read on 30 December 2026 |
| Pensioners, mean age of retirement | DREES, tables 1.1-b and 3.1-b |
| Tax units by income, 2006 | DGFiP, IRCOM, incomes of 2006 |
| Labour force expected in 2006 | Insee, working paper F0704 (1380754), table B and graphs A1 to A4 |
| Births and arrivals expected in 2006 | Insee, *Économie et Statistique* 408-409, 2007 (1377211) |
| Unemployment expected in 2006 | COR, third report, March 2006, main scenario |
