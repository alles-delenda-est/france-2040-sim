# Blind test: 2006 to 2015

**Protocol written on 30 December 2026, before any run.** The yearly rules of `population/` will start from the France of 2006, run for
nine years, and be compared with the France of 2015. The first test ([BACKTEST.md](BACKTEST.md), 2015 to 2023) is no longer blind:
its errors led us to rewrite the rules. This one checks the rewritten rules on years that did not serve to correct them.

## What is fixed in advance

- **The rules** are those of commit `84fc902` (30 December 2026). None is changed for this test, whatever it shows. Only inputs change:
  the start population, the law of the time, and the paths of deaths, births, arrivals, labour force and unemployment.
- **The first complete run is the one published**, good or bad. If a mistake in the inputs or in the code of the test is found later, both
  results are shown, with the reason.
- **Ten random draws** for each run, as in the first test. The forecast is the figure published for 2006 moved by the simulated change.
- "Better", "same" and "worse" than a naive forecast mean what they mean in the first test: a gap of more than two standard errors.
  "No change": 2006 again. "Trend": the yearly change from 1999 to 2006, extended.

**What "blind" does not mean.** We know the published figures of 2015: they were the start of the first test. Blind means that no rule was set, or
chosen, by looking at the years 2006 to 2015.

## Two runs

| | Known in 2006 | What happened |
|---|---|---|
| Deaths | Trend of 1996-2005, by ten-year age group | As they turned out |
| Births | Rates of 2005 (1.9 children per woman, Insee's assumption too) | As they turned out |
| Net arrivals | 100,000 a year (Insee's projections of July 2006) | As they turned out; 2013, when Mayotte enters the figures, is the mean of 2012 and 2014 |
| Law on retirement | Law of 2003: legal age 60, more quarters required | The same, then the law of 2010: legal age rising to 62 |
| Unemployment | COR, March 2006: down to 4.5 % in 2015, straight line | As it turned out, the crisis of 2008 included |
| Labour force by age | Insee's projection of July 2006 | **The same projection:** giving the observed rates would test nothing |

The second run separates bad luck from bad rules: what is still wrong there cannot be blamed on the crisis.

## Which rules are blind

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

## What counts as a pass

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

## What cannot be tested

- **Poverty and standards of living.** They need the taxes and benefits of 2006 and of 2015; policyengine-fr holds those of 2024 and 2025 only.
- **Pay.** Its growth is an assumption of the model, not a rule, and no table for 2006 on the definition of 2015 was found for the first decile.
- **Wealth, inheritance, home loans, land prices:** no yearly series found on the model's definitions.
