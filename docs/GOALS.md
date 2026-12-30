# Goals for 2040, and what the model says can reach them

**Status (30 December 2026).** The searched mixes are not proposals. The less extreme package has limits agreed by Patrick on 30 December. Code: `src/france_2040/dynamic/goals.py` and
`tools/search_packages.py`. Figures: `docs/goals.json`, four draws of the population, no gains from AI.

## The goals

| Goal in 2040 | Threshold |
|---|---|
| Median living standard, prices taken out | 15 % above 2026 |
| People under 40 | Most are better off than without reform |
| Poverty | No more people than today (14.5 %) under today's line, prices taken out |
| Debt | Under 100 % of GDP and falling, in two draws out of three ([UNCERTAINTY](UNCERTAINTY.md)) |

## Answer

- **15 % is within reach, but not with debt under 100 %.** Without reform the median rises by 11 %, and debt reaches 173 % of GDP. The mix with debt near 108 % brings it to
  about 16 %. No mix reaches all four goals.
- **The debt goal is the furthest away.** The best chance is about one in three, with the full package as published and the two new levers. The draws do not assume
  that all the planned savings are made: the central figure hides that.
- **The goals on the median and on the under 40 go together.** So does poverty. After rent, more people under 40 gain than before it:
  more homes lower rents, and the same gain weighs more once rent is paid.
- **The less extreme package is popular but does not hold debt.** The median rises by 13 %, two people under 40 out of three gain, few lose. Debt reaches 144 % of GDP and still rises by 3
  points a year ([below](#the-less-extreme-package)).
- **In the searched mixes, people of 65 and over pay for it:** about half of them lose or more, against less than one in ten under 65.
- **Measures for the under-25s** raise the median and lower poverty, and add about 1.5 points of debt by 2040. The search leaves them out for that reason.

<!-- table: goals -->
| Package | Median against 2026, % | Median after rent or loan, % | Under 40 better off, % | The same after rent or loan, % | Under the poverty line of 2026, % | Debt, % of GDP | Change in the year, points | Debt under 100 % and falling, % of draws | Debt falling, % of draws | Lose, under 65, % | Lose, 65 and over, % | GDP against no reform, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No reform | 11.5 | 10.2 | 0.0 | 0.0 | 10.4 | 173.4 | 6.3 | 0 | 0 | 0.0 | 0.0 | 0.0 |
| Full package, as published | 5.3 | 4.5 | 2.2 | 7.8 | 12.2 | 91.3 | -2.4 | 30 | 68 | 91.3 | 95.9 | 2.3 |
| - with competition in services and work of the under-25s | 5.8 | 5.1 | 4.4 | 10.0 | 12.0 | 90.8 | -2.4 | 34 | 70 | 89.3 | 95.6 | 3.2 |
| Searched, debt near 100 % | 13.5 | 13.2 | 64.6 | 77.3 | 10.4 | 99.0 | -1.4 | 23 | 52 | 10.7 | 66.7 | 6.2 |
| Searched, debt near 108 % | 16.0 | 16.2 | 85.0 | 89.8 | 9.7 | 109.0 | -0.5 | 13 | 36 | 6.9 | 54.4 | 6.9 |
| - the same, prudent band | 14.5 | 14.3 | 81.3 | 87.5 | 10.1 | 128.1 | 1.1 |  |  | 8.1 | 57.5 | 2.9 |
| - half of the public savings | 16.0 | 16.2 | 85.1 | 89.9 | 9.7 | 125.2 | 1.1 | 5 | 22 | 6.9 | 54.4 | 7.0 |
| - no tax comes back from the cut in contributions | 14.9 | 14.9 | 84.2 | 89.1 | 9.7 | 119.1 | 0.5 |  |  | 7.5 | 54.7 | 6.9 |
| - with the measures for the under-25s too | 16.2 | 16.5 | 85.7 | 90.2 | 9.5 | 110.4 | -0.4 | 11 | 35 | 6.7 | 54.1 | 7.3 |
| - corporate and flat taxes unchanged | 16.2 | 16.4 | 85.6 | 90.2 | 9.6 | 112.9 | -0.2 | 9 | 32 | 6.7 | 52.7 | 7.3 |
| Less extreme package | 13.1 | 12.5 | 68.3 | 82.5 | 10.2 | 143.8 | 3.0 | 0 | 5 | 6.4 | 20.7 | 3.5 |
| - the same, prudent band | 12.5 | 11.7 | 58.4 | 75.6 | 10.4 | 154.6 | 4.1 |  |  | 7.1 | 21.6 | 1.7 |
| - no tax comes back from the cut in contributions | 12.5 | 11.9 | 63.5 | 80.3 | 10.2 | 150.2 | 3.7 |  |  | 7.0 | 20.8 | 3.5 |
| - growth levers at half strength | 12.9 | 12.2 | 65.8 | 79.9 | 10.2 | 146.3 | 3.2 | 0 | 3 | 6.6 | 20.6 | 3.1 |
| - with retirement at 67, administration -15 % and Équinoxe 2025 (on the Atlas) | 12.9 | 12.4 | 68.1 | 82.2 | 10.2 | 120.3 | 0.4 | 4 | 25 | 7.7 | 52.5 | 4.5 |
| - and VAT +3 points | 11.5 | 10.9 | 38.0 | 60.0 | 10.5 | 115.1 | 0.0 | 7 | 31 | 11.9 | 67.5 | 4.1 |
<!-- end -->

"Lose" and "better off": more than 1 % of income, against no reform. Until the evening of 28 December any gain counted, however small: a reform that did nothing could
show 99 % better off. After rent or loan payment: [RENTS](RENTS.md), [HOME_LOANS](HOME_LOANS.md). The rows with a dash change one thing in the mix of the row above them. Chances
are not given for the prudent band and for the case without tax return: the draws already vary the first.

## What the searched mixes contain

Both: legal age 67, public administration -15 %, health -4 %, education and other State services -5 %, unemployment benefit -20 %, pensions
-3 points and Équinoxe 2025, employers' contributions -8 points, income tax -30 %, corporate tax +5 points, flat tax +10 points, land value
tax at equal yield, building, energy and immigration levers at full strength, and competition in services. VAT: +3 points (debt near 100 %) or -3 (near 108 %).

Since 29 December every package also has a legal age that follows life expectancy ([AGE_INDEXATION](AGE_INDEXATION.md)): the table counts it, a quarter of a year by 2040,
which changes almost nothing. The mixes were found before; the search was not run again.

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
again later: 146 % in 2056). Adding 3 points of VAT stops it at 115 %, but then only 38 % of people under 40 gain. These two are the last lines of the table above.

**On the Atlas** since 30 December (Patrick): the version at 120 %, as « Paquet allégé ». Its weak points: that figure counts every planned saving. When growth, rates, recessions and savings
vary together, debt is 135 % in 2040 in the middle draw, falls that year in one draw out of four, and is stabilised in 2056 in 3 draws out of 100 ([UNCERTAINTY](UNCERTAINTY.md)).

A cut of 8 % in administration costs nothing in services here, as for the searched mixes.

## Where more could come from

Competition in services is now in the searched mixes (+0.5 % of GDP). Better schools would act after 2040. The evidence is in
[GROWTH_REFORMS_REVIEW](GROWTH_REFORMS_REVIEW.md). Growth that comes late hardly reaches pay by 2040: pay gets about two thirds of a gain in productivity after
ten years. The same goals a few years later would be easier for the median, not for debt.

## Run again

`python tools/search_packages.py 100 108` (needs scipy), then `python -m france_2040.dynamic.goals`.
