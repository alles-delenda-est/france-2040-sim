# Goals for 2040, and what the model says can reach them

**Status (28 December 2026).** A search, not a proposal. Code: `src/france_2040/dynamic/goals.py` and
`tools/search_packages.py`. Figures: `docs/goals.json`, four draws of the population, no gains from AI.

## The goals

| Goal in 2040 | Threshold |
|---|---|
| Median living standard, prices taken out | 15 % above 2026 |
| People under 40 | Most are better off than without reform |
| Poverty | No more people than today (14.3 %) under today's line, prices taken out |
| Debt | Under 100 % of GDP and falling, in two draws out of three ([UNCERTAINTY](UNCERTAINTY.md)) |

## Answer

- **No mix of today's levers reaches all four.** Without reform the median already rises by 11 %, but debt reaches 173 % of GDP. The best mix found adds 3
  points of median with debt near 108 % and falling.
- **The debt goal is the furthest away.** The best chance is about one in three, with the full package as published. It is so for a
  reason that the central figure hides: the draws do not assume that all the planned savings are made.
- **The goals on the median and on the under 40 go together.** So does poverty.
- **People of 65 and over pay for it:** more than half of them lose, against about one in ten under 65.

<!-- table: goals -->
| Package | Median against 2026, % | Under 40 better off, % | Under the poverty line of 2026, % | Debt, % of GDP | Change in the year, points | Debt under 100 % and falling, % of draws | Debt falling, % of draws | Lose, under 65, % | Lose, 65 and over, % | GDP against no reform, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No reform | 11.2 | 0.0 | 10.6 | 173.4 | 6.3 | 0 | 0 | 0.0 | 0.0 | 0.0 |
| Full package, as published | 4.7 | 3.1 | 12.5 | 91.1 | -2.3 | 31 | 68 | 91.0 | 95.9 | 2.1 |
| Searched, debt near 100 % | 12.7 | 73.7 | 10.6 | 100.6 | -1.2 | 19 | 46 | 11.2 | 65.4 | 5.6 |
| Searched, debt near 108 % | 14.5 | 90.0 | 10.1 | 107.4 | -0.6 | 13 | 36 | 8.1 | 55.6 | 6.1 |
| - the same, prudent band | 13.2 | 88.0 | 10.5 | 124.5 | 0.8 |  |  | 9.5 | 59.1 | 2.5 |
| - half of the public savings | 14.5 | 90.0 | 10.1 | 123.7 | 1.0 | 5 | 22 | 8.1 | 55.6 | 6.1 |
| - no tax comes back from the cut in contributions | 13.5 | 89.0 | 10.1 | 117.3 | 0.4 |  |  | 8.8 | 55.9 | 6.1 |
| - corporate and flat taxes unchanged | 14.6 | 90.5 | 10.1 | 111.4 | -0.3 | 10 | 31 | 7.8 | 53.7 | 6.5 |
<!-- end -->

"Lose": more than 1 % of income, against no reform. The rows with a dash change one thing in the mix of the row above them. Chances
are not given for the prudent band and for the case without tax return: the draws already vary the first.

## What the searched mixes contain

Both: legal age 67, public administration -15 %, health -4 %, education and other State services -5 %, unemployment benefit -20 %, pensions
-3 points and Équinoxe 2025, employers' contributions -8 points, income tax -30 %, corporate tax +5 points, flat tax +10 points, land value
tax at equal yield, building, energy and immigration levers at full strength. VAT: +3 points (debt near 100 %) or -1 (near 108 %).

**These are the ends of the levers, not advice.** Why to distrust them:

1. **Cuts in public services cost nothing here.** They bring about 38 points of debt, and no goal counts what people lose. With half
   of them, debt is 16 points higher and rises.
2. **Effects are stretched far from where they were measured.** A cut of 30 % in income tax or of 8 points in contributions is given the effect of a small
   one, times its size. In the model these cuts almost pay for themselves. We know of no such experience at this scale.
3. **Rises in corporate and flat taxes are picked because they look cheap here:** their effect on GDP is small or nil. Without them the median is the same and
   debt 4 points higher.
4. **The search is approximate** (effects are added up, then checked by the full model), and other mixes come out nearly equal. The table holds the mixes found before the
   population was corrected on 28 December. Run again after it (one draw), the search kept the same levers but cut pensions by 1.5 points instead of 3
   and left VAT alone: same debt, median 14 % above 2026, and 42 % of people of 65 and over lose instead of about 56.

## Where more could come from

The levers on building, energy, immigration and corporate tax add less than 1 % of GDP together in the central case. Reaching 15 % with less
debt needs more growth than they give, or reforms that the model does not have: competition and regulated professions, quality of
education, building on a larger scale, work of the under-25s. The evidence on them is reviewed in
[GROWTH_REFORMS_REVIEW](GROWTH_REFORMS_REVIEW.md): about 0.9 % of GDP in 2040 in the centre (0.2 to 2.8), not in the model, and not enough for all the goals.

## Run again

`python tools/search_packages.py 100 108` (needs scipy), then `python -m france_2040.dynamic.goals`.
