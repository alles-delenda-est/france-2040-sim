# Goals for 2040, and what the model says can reach them

**Status (28 December 2026, measured again on the 29th with the corrected homes by income).** A search, not a proposal. Code: `src/france_2040/dynamic/goals.py` and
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
- **People of 65 and over pay for it:** about half of them lose or more, against less than one in ten under 65.
- **Measures for the under-25s** raise the median and lower poverty, and add about 1.5 points of debt by 2040. The search leaves them out for that reason.

<!-- table: goals -->
| Package | Median against 2026, % | Median after rent or loan, % | Under 40 better off, % | The same after rent or loan, % | Under the poverty line of 2026, % | Debt, % of GDP | Change in the year, points | Debt under 100 % and falling, % of draws | Debt falling, % of draws | Lose, under 65, % | Lose, 65 and over, % | GDP against no reform, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No reform | 11.5 | 10.2 | 0.0 | 0.0 | 10.4 | 173.4 | 6.3 | 0 | 0 | 0.0 | 0.0 | 0.0 |
| Full package, as published | 5.3 | 4.8 | 2.2 | 10.6 | 12.2 | 91.3 | -2.4 | 30 | 68 | 91.3 | 95.9 | 2.3 |
| - with competition in services and work of the under-25s | 5.8 | 5.3 | 4.4 | 13.6 | 12.0 | 90.8 | -2.4 | 34 | 70 | 89.3 | 95.6 | 3.2 |
| Searched, debt near 100 % | 13.5 | 13.3 | 64.6 | 77.6 | 10.4 | 99.0 | -1.4 | 23 | 52 | 10.7 | 66.7 | 6.2 |
| Searched, debt near 108 % | 16.0 | 16.3 | 85.0 | 89.9 | 9.7 | 109.0 | -0.5 | 13 | 36 | 6.9 | 54.4 | 6.9 |
| - the same, prudent band | 14.5 | 14.4 | 81.3 | 87.5 | 10.1 | 128.1 | 1.1 |  |  | 8.1 | 57.5 | 2.9 |
| - half of the public savings | 16.0 | 16.3 | 85.1 | 90.0 | 9.7 | 125.2 | 1.1 | 5 | 22 | 6.9 | 54.4 | 7.0 |
| - no tax comes back from the cut in contributions | 14.9 | 14.9 | 84.2 | 89.2 | 9.7 | 119.1 | 0.5 |  |  | 7.5 | 54.7 | 6.9 |
| - with the measures for the under-25s too | 16.2 | 16.6 | 85.7 | 90.3 | 9.5 | 110.4 | -0.4 | 11 | 35 | 6.7 | 54.1 | 7.3 |
| - corporate and flat taxes unchanged | 16.2 | 16.5 | 85.6 | 90.2 | 9.6 | 112.9 | -0.2 | 9 | 32 | 6.7 | 52.7 | 7.3 |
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

## Where more could come from

Competition in services is now in the searched mixes (+0.5 % of GDP). Better schools would act after 2040. The evidence is in
[GROWTH_REFORMS_REVIEW](GROWTH_REFORMS_REVIEW.md). Growth that comes late hardly reaches pay by 2040: pay gets about two thirds of a gain in productivity after
ten years. The same goals a few years later would be easier for the median, not for debt.

## Run again

`python tools/search_packages.py 100 108` (needs scipy), then `python -m france_2040.dynamic.goals`.
