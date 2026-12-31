# Goals for 2040, and what the model says can reach them

**Status (30 December 2026).** The searched mixes are not proposals. The less extreme package has limits agreed by Patrick on 30 December. Code: `src/france_2040/dynamic/goals.py` and
`tools/search_packages.py`. Figures: `docs/goals.json`, ten draws of the population, no gains from AI.

## The goals

| Goal in 2040 | Threshold |
|---|---|
| Median living standard, prices taken out | 15 % above 2026 |
| People under 40 | Most are better off than without reform |
| Poverty | No more people than today (14.5 %) under today's line, prices taken out |
| Debt | Under 100 % of GDP and falling, in two draws out of three ([UNCERTAINTY](UNCERTAINTY.md)) |

## Answer

- **15 % is most likely missed, by about a point.** Without reform the median rises by 10 %, and debt reaches 173 % of GDP. The mix with debt near 108 % brings it to
  14 %: 13.5 to 15.1 % in ten draws of the population. With debt under 100 %, 12 %. No mix reaches all four goals ([how firm is this](#how-firm-is-the-median)).
- **The debt goal is the furthest away.** The best chance is about one in three, with the full package as published and the two new levers. The draws do not assume
  that all the planned savings are made: the central figure hides that.
- **The goals on the median and on the under 40 go together.** So does poverty. After rent, more people under 40 gain than before it:
  more homes lower rents, and the same gain weighs more once rent is paid.
- **The less extreme package is popular but does not hold debt.** The median rises by 11 %, seven people under 40 out of ten gain, few lose. Debt reaches 144 % of GDP and still rises by 3
  points a year ([below](#the-less-extreme-package)).
- **In the searched mixes, people of 65 and over pay for it:** about half of them lose or more, against less than one in ten under 65.
- **Measures for the under-25s** raise the median and lower poverty, and add about 1.5 points of debt by 2040. The search leaves them out for that reason.

<!-- table: goals -->
| Package | Median against 2026, % | Median after rent or loan, % | Under 40 better off, % | The same after rent or loan, % | Under the poverty line of 2026, % | Debt, % of GDP | Change in the year, points | Debt under 100 % and falling, % of draws | Debt falling, % of draws | Lose, under 65, % | Lose, 65 and over, % | GDP against no reform, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No reform | 9.7 | 9.8 | 0.0 | 0.0 | 10.1 | 173.4 | 6.3 | 0 | 0 | 0.0 | 0.0 | 0.0 |
| Full package, as published | 3.7 | 4.0 | 2.2 | 7.4 | 12.2 | 91.6 | -2.3 | 30 | 68 | 91.1 | 95.8 | 2.3 |
| - with competition in services and work of the under-25s | 4.1 | 4.6 | 4.5 | 9.6 | 11.9 | 91.0 | -2.4 | 34 | 70 | 89.0 | 95.6 | 3.2 |
| Searched, debt near 100 % | 11.7 | 12.8 | 66.5 | 78.1 | 10.0 | 99.0 | -1.4 | 23 | 52 | 10.1 | 65.8 | 6.2 |
| Searched, debt near 108 % | 14.3 | 15.9 | 86.2 | 90.7 | 9.4 | 109.1 | -0.5 | 13 | 36 | 6.4 | 53.7 | 6.9 |
| - the same, prudent band | 12.8 | 14.0 | 82.3 | 88.3 | 9.8 | 128.2 | 1.1 |  |  | 7.6 | 56.6 | 2.9 |
| - half of the public savings | 14.3 | 15.9 | 86.2 | 90.8 | 9.4 | 125.4 | 1.1 | 5 | 22 | 6.4 | 53.7 | 7.0 |
| - no tax comes back from the cut in contributions | 13.2 | 14.5 | 85.3 | 89.9 | 9.4 | 119.3 | 0.5 |  |  | 7.0 | 54.0 | 6.9 |
| - with the measures for the under-25s too | 14.6 | 16.2 | 86.8 | 91.0 | 9.2 | 110.6 | -0.4 | 11 | 35 | 6.3 | 53.4 | 7.3 |
| - corporate and flat taxes unchanged | 14.4 | 16.0 | 86.8 | 91.1 | 9.3 | 113.0 | -0.2 | 9 | 32 | 6.2 | 52.1 | 7.3 |
| Less extreme package | 11.4 | 12.1 | 70.3 | 82.9 | 9.9 | 144.1 | 3.0 | 0 | 5 | 5.8 | 23.0 | 3.5 |
| - the same, prudent band | 10.8 | 11.2 | 60.2 | 75.9 | 10.1 | 154.8 | 4.1 |  |  | 6.5 | 23.9 | 1.7 |
| - no tax comes back from the cut in contributions | 10.9 | 11.4 | 65.0 | 80.6 | 9.9 | 150.4 | 3.7 |  |  | 6.3 | 23.0 | 3.5 |
| - growth levers at half strength | 11.3 | 11.8 | 67.8 | 80.6 | 9.9 | 146.5 | 3.3 | 0 | 3 | 6.0 | 22.8 | 3.1 |
| - with retirement at 67, administration -15 % and Équinoxe 2025 (on the Atlas) | 11.0 | 11.9 | 70.3 | 82.6 | 9.9 | 120.4 | 0.4 | 4 | 25 | 7.2 | 51.1 | 4.5 |
| - and VAT +3 points | 9.8 | 10.4 | 39.3 | 59.5 | 10.2 | 115.2 | 0.0 | 7 | 31 | 11.4 | 66.9 | 4.1 |
<!-- end -->

"Lose" and "better off": more than 1 % of income, against no reform. Until the evening of 28 December any gain counted, however small: a reform that did nothing could
show 99 % better off. After rent or loan payment: [RENTS](RENTS.md), [HOME_LOANS](HOME_LOANS.md). The rows with a dash change one thing in the mix of the row above them. Chances
are not given for the prudent band and for the case without tax return: the draws already vary the first.

## How firm is the median

Ten draws of the population, rise of the median by 2040, %:

| | Mean | Lowest to highest | Gap with no reform: mean (from draw to draw) |
|---|---|---|---|
| No reform | 9.7 | 9.1 to 10.3 | |
| Full package, as published | 3.7 | 3.1 to 4.1 | -6.0 (± 0.3) |
| Searched, debt near 100 % | 11.7 | 10.9 to 12.3 | +2.0 (± 0.3) |
| Searched, debt near 108 % | 14.3 | 13.5 to 15.1 | +4.6 (± 0.4) |
| Less extreme package | 11.4 | 10.7 to 12.1 | +1.8 (± 0.2) |
| - on the Atlas | 11.0 | 10.2 to 11.8 | +1.4 (± 0.2) |

**The gap between packages is firm. The level is less so:** one draw varies by 0.3 to 0.5 point, the mean of ten by 0.15 (twice as much before records were put in finer order on 31 December). All draws also start from the same population of 2026, so this is not the whole error.

**It depends on how families change.** On 30 December, eleven draws gave 10.9 % without reform and 15.3 % for the best mix. The first corrections of 31 December (couples became rarer faster than we had measured, mothers' ages, lone parents)
came with a fall of 1.2 to 1.5 points in every package ([HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md)). The next ones (people hosted, separations after 60) changed little: 0 to +0.4 point. We think the main reason is that more people live alone, and one person alone needs more income for the same
standard of living. We have not measured each correction apart.
The earlier figures on this page rested on four draws. Its search for mixes was not run again on this population: a slightly better mix may exist.

## What the searched mixes contain

Both: legal age 67, public administration -15 %, health -4 %, education and other State services -5 %, unemployment benefit -20 %, pensions
-3 points and Équinoxe 2025, employers' contributions -8 points, income tax -30 %, corporate tax +5 points, flat tax +10 points, land value
tax at equal yield, building, energy and immigration levers at full strength, and competition in services. VAT: +3 points (debt near 100 %) or -3 (near 108 %).

Since 29 December every package also has a legal age that follows life expectancy ([AGE_INDEXATION](AGE_INDEXATION.md)): the table counts it, a quarter of a year by 2040,
which changes almost nothing. The mixes were found before. The search was run again on 30 December, after the change in how
couples form: it finds nearly the same mixes, and no higher median (one draw). Not run again after deaths and couples were set apart for women and men.

**These are the ends of the levers, not advice.** Why to distrust them:

1. **Cuts in public services cost nothing here.** They bring about 38 points of debt, and no goal counts what people lose. With half
   of them, debt is 16 points higher and rises.
2. **Effects are stretched far from where they were measured.** A cut of 30 % in income tax or of 8 points in contributions is given the effect of a small
   one, times its size. In the model these cuts almost pay for themselves. We know of no such experience at this scale.
3. **Rises in corporate and flat taxes are picked because they look cheap here:** their effect on GDP is small or nil. Without them the median is the same and
   debt 4 points higher.
4. **The search is approximate** (effects are added up, then checked by the full model on one draw), and other mixes come out nearly equal. An earlier search
   cut pensions by 1.5 points instead of 3: same debt, a slightly lower median, and 42 % of people of 65 and over lose instead of about 55.

## The less extreme package

Limits agreed by Patrick on 30 December: retirement at 65, then linked to life expectancy; public administration −8 %; income tax −10 %; employers' contributions −4 points; pensions 1.5
points under prices, once; no cut to health or education. **Our choice for the rest:** land value tax S1 at equal yield, unemployment benefit −10 %, building, energy, immigration and competition
levers at full strength, no rise in any tax. Code: `MODERATE` in `goals.py`.

**Against the goals:** the median misses 15 % by two points; most people under 40 gain; poverty falls; debt fails in practically every draw.

What each part does alone, one draw, against no reform in 2040:

| Measure | Median, points | Debt, points of GDP |
|---|---|---|
| Administration −8 % | 0.0 | −14.7 |
| Retirement at 65 | +0.2 | −5.5 |
| Unemployment benefit −10 % | 0.0 | −4.3 |
| Competition in services | +0.3 | −3.6 |
| Pensions −1.5 points | −0.4 | −3.1 |
| Immigration, energy, building | 0 to +0.1 | −2.2, −1.2, −0.9 |
| Employers' contributions −4 points | +1.1 | −1.1 |
| Land value tax, equal yield | +0.1 | −0.6 |
| Income tax −10 % | +0.9 | +0.1 |

Added up, these lines make −37 points; the whole package makes −30. One reason: the rate on new debt rises with debt, so the first savings cut interest most.

**The two tax cuts look free, and that is the weakest point.** The model says that growth pays for them. If no tax comes back from the cut in contributions, debt is 6 points higher in 2040.

**What would stop debt.** One change at a time to the package, one draw, debt in 2040:

| Change | Debt, points of GDP |
|---|---|
| Administration −15 % instead of −8 | −12 |
| Retirement at 67 instead of 65 | −8 |
| Education and other State services −5 % | −7 |
| VAT +3 points | −6 |
| Health −4 % | −4 |
| Équinoxe 2025 (cuts in the higher pensions) | −4 |
| Pensions −3 points instead of −1.5 | −2 |

None is enough alone. With retirement at 67, administration −15 % and Équinoxe 2025, health and education untouched, debt is almost steady at 120 % of GDP in 2040 (it rises
again later: 142 % in 2056). Adding 3 points of VAT stops it at 115 %, but then only 40 % of people under 40 gain. These two are the last lines of the table above.

**On the Atlas** since 30 December (Patrick): the version at 120 %, as « Paquet allégé ». Its weak points: that figure counts every planned saving. When growth, rates, recessions and savings
vary together, debt is 135 % in 2040 in the middle draw, falls that year in one draw out of four, and is stabilised in 2056 in 3 draws out of 100 ([UNCERTAINTY](UNCERTAINTY.md)).

A cut of 8 % in administration costs nothing in services here, as for the searched mixes.

## Where more could come from

Competition in services is now in the searched mixes (+0.5 % of GDP). Better schools would act after 2040. The evidence is in
[GROWTH_REFORMS_REVIEW](GROWTH_REFORMS_REVIEW.md). Growth that comes late hardly reaches pay by 2040: pay gets about two thirds of a gain in productivity after
ten years. The same goals a few years later would be easier for the median, not for debt.

## Run again

`python tools/search_packages.py 100 108` (needs scipy), then `python -m france_2040.dynamic.goals`.
