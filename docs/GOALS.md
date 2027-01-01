# Goals for 2040, and what the model says can reach them

**Status (1 January 2027; new search on 31 December 2026, on the corrected population of that day, with tax thresholds that follow prices and low pay that follows the minimum wage).** The searched mixes are not proposals. The less extreme package has limits agreed by Patrick on 30 December. Code: `src/france_2040/dynamic/goals.py` and
`tools/search_packages.py`. Figures: `docs/goals.json`, ten draws of the population, no gains from AI.

## The goals

| Goal in 2040 | Threshold |
|---|---|
| Median living standard, prices taken out | 15 % above 2026 |
| People under 40 | Most are better off than without reform |
| Poverty | No more people than today (15.1 %) under today's line, prices taken out |
| Debt | Under 100 % of GDP and falling, in two draws out of three ([UNCERTAINTY](UNCERTAINTY.md)) |

## Answer

- **15 % is missed by about three and a half points.** Without reform the median rises by 7 %, and debt reaches 170 % of GDP. The mix with debt near 108 % brings it to
  11.5 %: 10.8 to 12.2 % in ten draws of the population. With debt under 100 %, 9 %. No mix reaches all four goals ([how firm is this](#how-firm-is-the-median)).
- **The rule for tax thresholds costs every package about 1.5 to 2 points of median, and lowers every debt.** They follow prices since 31 December ([DYNAMIC](DYNAMIC.md)). It hardly changes the gap between packages.
- **Low pay now follows the minimum wage, which gains less than other pay** (31 December, evening): half a point less on the median of every package, debt unchanged. If anything, that loss is overstated ([DYNAMIC](DYNAMIC.md)). Better figures for low pay, work during part of the year, parents without a job, rents of companies and weights, in the following
  night, take 0.2 to 0.8 point off the median of every package before rent. After rent or loan, 1.2 to 1.7 point, without reform too: people of 25 to 39 are now better paid here, so they borrow more to buy, and repayments in 2040 are higher.
- **The debt goal is the furthest away.** The best chance is a little over one in three, with the full package as published and the two new levers. The draws do not assume
  that all the planned savings are made: the central figure hides that.
- **The goals on the median and on the under 40 go together.** So does poverty. After rent, more people under 40 gain than before it:
  more homes lower rents, and the same gain weighs more once rent is paid.
- **People of 65 and over need not pay for it.** In the mix the search prefers, half of them lose, because pensions fall by 3 points under prices to pay for a cut in VAT. Without either of the two, only 18 % lose, debt is
  the same and so is the median.
- **The less extreme package is popular but does not hold debt.** The median rises by 8.5 %, seven people under 40 out of ten gain, few lose. Debt reaches 141 % of GDP and still rises by 2.5
  points a year ([below](#the-less-extreme-package)). With three more measures (on the Atlas), debt stops at 117 %.
- **Since 1 January 2027, half a point of the full package's loss has moved into the year 2026.** The 2027 budget law already caps the tax allowance of retirees, so everyone starts from a slightly lower median: the
  full package gains 1.2 % by 2040 instead of 0.7, without being better for anyone.
- **The search now takes the measures for the under-25s:** they raise the median and lower poverty.

<!-- table: goals -->
| Package | Median against 2026, % | Saved on public services, € a year per household (not in the other columns) | Median after rent or loan, % | Under 40 better off, % | The same after rent or loan, % | Under the poverty line of 2026, % | Debt, % of GDP | Change in the year, points | Debt under 100 % and falling, % of draws | Debt falling, % of draws | Lose, under 65, % | Lose, 65 and over, % | GDP against no reform, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No reform | 6.9 | 0 | 6.0 | 0.0 | 0.0 | 13.0 | 169.8 | 5.7 | 0 | 1 | 0.0 | 0.0 | 0.0 |
| Full package, as published | 1.2 | 2640 | 0.8 | 2.7 | 7.5 | 14.9 | 88.7 | -2.8 | 34 | 74 | 90.5 | 94.9 | 2.3 |
| - with competition in services and work of the under-25s | 1.6 | 2640 | 1.4 | 4.9 | 9.9 | 14.6 | 88.1 | -2.8 | 37 | 75 | 88.2 | 94.6 | 3.2 |
| Searched, debt near 100 % | 9.4 | 2860 | 10.1 | 72.7 | 82.5 | 12.5 | 98.3 | -1.6 | 24 | 55 | 8.6 | 57.7 | 6.7 |
| Searched, debt near 108 % | 11.5 | 2860 | 12.6 | 89.1 | 92.8 | 11.8 | 107.5 | -0.8 | 15 | 42 | 5.0 | 49.6 | 7.5 |
| - the same, prudent band | 9.9 | 2860 | 10.5 | 84.4 | 89.5 | 12.6 | 128.2 | 1.0 |  |  | 6.8 | 52.5 | 3.0 |
| - half of the public savings | 11.6 | 1430 | 12.6 | 89.1 | 92.8 | 11.8 | 123.6 | 0.8 | 7 | 27 | 5.0 | 49.6 | 7.5 |
| - no tax comes back from the cut in contributions | 10.6 | 2860 | 11.5 | 88.1 | 92.0 | 11.9 | 117.7 | 0.2 |  |  | 5.5 | 49.8 | 7.5 |
| - pensions indexed as today, VAT unchanged | 11.4 | 2860 | 12.5 | 84.0 | 90.0 | 11.9 | 106.7 | -0.9 | 15 | 42 | 5.3 | 18.5 | 7.1 |
| - corporate and flat taxes unchanged | 11.7 | 2860 | 12.8 | 89.6 | 93.1 | 11.8 | 111.4 | -0.5 | 12 | 37 | 4.7 | 48.1 | 7.9 |
| Less extreme package | 8.5 | 1050 | 8.5 | 72.7 | 84.0 | 12.6 | 140.3 | 2.4 | 1 | 10 | 4.9 | 15.2 | 3.5 |
| - the same, prudent band | 8.0 | 1050 | 7.7 | 63.1 | 76.9 | 12.9 | 151.1 | 3.5 |  |  | 6.1 | 15.7 | 1.7 |
| - no tax comes back from the cut in contributions | 8.1 | 1050 | 7.9 | 67.1 | 81.1 | 12.7 | 146.7 | 3.2 |  |  | 5.5 | 15.3 | 3.5 |
| - growth levers at half strength | 8.4 | 1050 | 8.2 | 70.2 | 81.6 | 12.7 | 142.7 | 2.7 | 1 | 7 | 5.0 | 14.9 | 3.1 |
| - with retirement at 67, administration -15 % and Équinoxe 2025 (on the Atlas) | 7.9 | 1970 | 8.3 | 72.5 | 83.7 | 12.6 | 116.9 | -0.1 | 8 | 33 | 6.3 | 49.0 | 4.5 |
| - and VAT +3 points | 6.8 | 1970 | 6.8 | 43.3 | 62.2 | 13.1 | 111.9 | -0.5 | 11 | 39 | 11.7 | 61.3 | 4.1 |
<!-- end -->

"Saved on public services": administration, health, education and other State services, in euros of 2026, before what the under-25s measures cost. "Lose" and "better off": more than 1 % of income, against no reform. Until the evening of 28 December any gain counted, however small: a reform that did nothing could
show 99 % better off. After rent or loan payment: [RENTS](RENTS.md), [HOME_LOANS](HOME_LOANS.md). The rows with a dash change one thing in the mix of the row above them. Chances
are not given for the prudent band and for the case without tax return: the draws already vary the first.

## How firm is the median

Ten draws of the population, rise of the median by 2040, %:

<!-- table: firm -->
| Package | Mean | Lowest to highest | Gap with no reform: mean (from draw to draw) |
| --- | --- | --- | --- |
| No reform | 6.9 | 5.8 to 8.0 |  |
| Full package, as published | 1.2 | 0.4 to 1.8 | -5.7 (± 0.3) |
| Searched, debt near 100 % | 9.4 | 8.6 to 10.2 | +2.5 (± 0.3) |
| Searched, debt near 108 % | 11.5 | 10.8 to 12.2 | +4.7 (± 0.4) |
| - pensions indexed as today, VAT unchanged | 11.4 | 10.6 to 12.1 | +4.6 (± 0.3) |
| Less extreme package | 8.5 | 7.4 to 9.3 | +1.6 (± 0.2) |
| - with retirement at 67, administration -15 % and Équinoxe 2025 (on the Atlas) | 7.9 | 7.0 to 8.6 | +1.1 (± 0.3) |
<!-- end -->

**The gap between packages is firm. The level is less so:** one draw varies by 0.5 to 0.7 point, the mean of ten by about 0.2. This spread is itself poorly known from ten draws: 0.35, 0.8, 0.6, then 0.7 without reform in the last four series. All draws also start from the same population of 2026, so this is not the whole error.

**It depends on how families change.** On 30 December, eleven draws gave 10.9 % without reform and 15.3 % for the best mix. The first corrections of 31 December (couples became rarer faster than we had measured, mothers' ages, lone parents)
came with a fall of 1.2 to 1.5 points in every package ([HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md)). The next ones (people hosted, separations after 60) changed little: 0 to +0.4 point. The rules for thresholds and low pay, the same day, are changes in the law applied, not in families. We think the main reason is that more people live alone, and one person alone needs more income for the same
standard of living. We have not measured each correction apart.

## What the searched mixes contain

Both: legal age 67, public administration -15 %, health -4 %, education and other State services -5 %, unemployment benefit -20 %, pensions
-3 points and Équinoxe 2025, employers' contributions -8 points, income tax -30 %, corporate tax +5 points, flat tax +10 points, land value
tax at equal yield, building, energy and immigration levers at full strength, and competition in services. The measures for the under-25s too. VAT: +2.5 points (debt near 100 %) or -3 (near 108 %).

Since 29 December every package also has a legal age that follows life expectancy ([AGE_INDEXATION](AGE_INDEXATION.md)): the table counts it, a quarter of a year by 2040,
which changes almost nothing. The search was run again on 31 December: it finds the same mixes, plus the measures for the under-25s.

**These are the ends of the levers, not advice.** Why to distrust them:

1. **Cuts in public services cost nothing here.** They save 91 Md€ a year, about 2,900 € for each household, and no goal counts what people lose with them (first column after the median, in the table). They bring about
   38 points of debt. With half of them, debt is 16 points higher and still rises. The two amounts should not be added up: a service can be worth more or less to people than it costs.
2. **Effects are stretched far from where they were measured.** A cut of 30 % in income tax or of 8 points in contributions is given the effect of a small
   one, times its size. In the model these cuts almost pay for themselves. We know of no such experience at this scale.
3. **Rises in corporate and flat taxes are picked because they look cheap here:** their effect on GDP is small or nil. Without them the median is the same and
   debt 4 points higher.
4. **The search is approximate** (effects are added up, then checked by the full model on one draw), and other mixes come out nearly equal: the one without a cut in pensions or VAT is the best example.

## The less extreme package

Limits agreed by Patrick on 30 December: retirement at 65, then linked to life expectancy; public administration −8 %; income tax −10 %; employers' contributions −4 points; pensions 1.5
points under prices, once; no cut to health or education. **Our choice for the rest:** land value tax S1 at equal yield, unemployment benefit −10 %, building, energy, immigration and competition
levers at full strength, no rise in any tax. Code: `MODERATE` in `goals.py`.

**Against the goals:** the median misses 15 % by six and a half points; most people under 40 gain; poverty falls; debt fails in practically every draw.

What each part does alone, one draw, against no reform in 2040 (30 December, before the new rule for thresholds):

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

**The two tax cuts look free, and that is the weakest point.** The model says that growth pays for them. If no tax comes back from the cut in contributions, debt is 6 points higher in 2040. Every debt here also counts on tax thresholds that follow prices.

**What would stop debt.** One change at a time to the package, one draw, debt in 2040 (30 December too):

| Change | Debt, points of GDP |
|---|---|
| Administration −15 % instead of −8 | −12 |
| Retirement at 67 instead of 65 | −8 |
| Education and other State services −5 % | −7 |
| VAT +3 points | −6 |
| Health −4 % | −4 |
| Équinoxe 2025 (cuts in the higher pensions) | −4 |
| Pensions −3 points instead of −1.5 | −2 |

None is enough alone. With retirement at 67, administration −15 % and Équinoxe 2025, health and education untouched, debt is steady at 117 % of GDP in 2040 (it rises
again later: 125 % in 2056). Adding 3 points of VAT brings it to 112 %, but then only 44 % of people under 40 gain. These two are the last lines of the table above.

**On the Atlas** since 30 December (Patrick): the version at 120 %, as « Paquet allégé » (118 % since the new rule for thresholds). Its weak points: that figure counts every planned saving. When growth, rates, recessions and savings
vary together, debt is 132 % in 2040 in the middle draw, falls that year in one draw out of three, and is stabilised in 2056 in 12 draws out of 100 ([UNCERTAINTY](UNCERTAINTY.md)).

A cut of 8 % in administration costs nothing in services here, as for the searched mixes.

## Where more could come from

Competition in services is now in the searched mixes (+0.5 % of GDP). Better schools would act after 2040. The evidence is in
[GROWTH_REFORMS_REVIEW](GROWTH_REFORMS_REVIEW.md). Growth that comes late hardly reaches pay by 2040: pay gets about two thirds of a gain in productivity after
ten years. The same goals a few years later would be easier for the median, not for debt.

## Run again

`python tools/search_packages.py 100 108` (needs scipy), then `python -m france_2040.dynamic.goals`.
