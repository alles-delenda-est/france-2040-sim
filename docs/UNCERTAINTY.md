# How likely is each package to reach its goals?

*27 December 2026. Code: `src/france_2040/uncertainty.py`; results: `docs/uncertainty.json`. One command redoes the study and every figure
and table on this page: `python -m france_2040.uncertainty_report` (about 8 minutes). Patrick left us the choice of showing the chances on the Atlas
(27 December): they are there, calculated in advance, in their own section. The rest of the Atlas still has no random draws.*

## In short

- **The full package has <!-- v:odds -->about 1 chance in 4<!-- /v --> of having stabilised debt in 2056** (<!-- v:stabilised -->24 %<!-- /v -->), and three in ten at best with a kinder rule for recessions. The
  published central run says it does. That run assumes that every planned saving happens and that there is never a recession.
- **When it stabilises debt, rising costs often undo it later.** The same test is passed in <!-- v:in-2036 -->58 %<!-- /v --> of the draws in 2036, <!-- v:in-2040 -->50 %<!-- /v --> in 2040 and <!-- v:in-2056 -->24 %<!-- /v --> in 2056. Without
  any package, the balance before interest worsens by 2.6 points of GDP from 2028 to 2056: health and long-term care 0.9, other public spending 0.8, fuel and gas taxes that
  fade 0.5, pensions 0.4. A package passed once does not follow those costs, except that the legal age now
  follows life expectancy ([AGE_INDEXATION](AGE_INDEXATION.md)), whose future is not drawn at random here.
- **It usually avoids a restructuring, less so if markets panic:** none by 2056 in <!-- v:never -->91 %<!-- /v --> of the draws, but <!-- v:panic -->77 %<!-- /v --> if lenders panic above 150 % of GDP. Without
  reform: <!-- v:never-none -->7 %<!-- /v -->.
- **In 2040 it is close to a coin toss** for a deficit of 3 % or less (<!-- v:deficit-2040 -->52 %<!-- /v -->) and for debt below its end-2025 level (<!-- v:below-today-2040 -->56 %<!-- /v -->).
- **Neither the classic consolidation nor the supply shock stabilises debt** in as many as 1 % of the draws.
- **The Chile variant** has about the same chance of stabilising debt in 2056 (<!-- v:stabilised-chile -->22 %<!-- /v -->) but a much higher risk of a restructuring on the way
  (<!-- v:crisis-chile -->31 %<!-- /v --> against <!-- v:crisis -->9 %<!-- /v -->).
- **GDP per head at Germany's level of today by 2040:** <!-- v:germany -->32 %<!-- /v --> with the full package, <!-- v:germany-none -->11 %<!-- /v --> without reform.

## Chances

Share of 5,000 draws in which each goal is reached.

<!-- table:goals -->
| Goal | No reform | Classic consolidation | Supply shock | Lighter package | Full package | Full package, Chile variant |
|---|---|---|---|---|---|---|
| Debt stabilised or falling in 2056 | under 1 % | under 1 % | under 1 % | 3 % | 24 % | 22 % |
| Debt never restructured by 2056 | 7 % | 18 % | 29 % | 64 % | 91 % | 69 % |
| The same, if markets panic above 150 % of GDP | under 1 % | 4 % | 9 % | 39 % | 77 % | 45 % |
| Debt in 2040 below its end-2025 level | under 1 % | under 1 % | 2 % | 20 % | 56 % | 8 % |
| Deficit of 3 % of GDP or less in 2030 | 1 % | 4 % | 5 % | 11 % | 49 % | under 1 % |
| Deficit of 3 % of GDP or less in 2040 | under 1 % | under 1 % | 2 % | 16 % | 52 % | 24 % |
| Deficit of 3 % of GDP or less in 2056 | under 1 % | under 1 % | under 1 % | 4 % | 26 % | 24 % |
| GDP per head in 2040 above no reform | under 1 % | 1 % | over 99 % | over 99 % | over 99 % | over 99 % |
| GDP per head in 2040 above no reform by a year of growth or more | under 1 % | under 1 % | over 99 % | over 99 % | over 99 % | over 99 % |
| GDP per head in 2040 at Germany's level of 2025 | 11 % | 10 % | 27 % | 59 % | 32 % | 32 % |
| Employment rate at 20-64 of 78 % or more in 2040 | 43 % | 40 % | 56 % | 61 % | 54 % | 54 % |
| Employment rate at 20-64 in 2040 at Germany's level of 2025 | under 1 % | under 1 % | 3 % | 5 % | 2 % | 2 % |
| Median living standard in 2040 above no reform | to come | to come | to come | to come | to come | to come |
| Poverty rate in 2040 no higher than without reform | to come | to come | to come | to come | to come | to come |
<!-- /table:goals -->

- **"GDP per head above no reform: over 99 %" is not proof that growth is certain.** All the published ranges for growth-friendly
  reforms start at zero or above, so no draw can find that one of them backfires. The answer is mostly in the question. When every reform effect gets the
  same luck, the full package's chance falls to <!-- v:gain-common -->85 %<!-- /v --> (table further down).
- **Employment.** The target of 78 % is almost what the COR (pensions advisory council) expects in 2040 without reform (77.7 % after our conversion),
  so half a chance says little about the packages. Jobs kept by a legal age above 64 are not counted: these
  people are over 64, and the target is about ages 20 to 64.
- **Living standards and poverty** will come from the household simulation (see "Household goals" below).

## At which date?

"Stabilised" is the Atlas's test, applied at each date: deficit of 3 % of GDP or less, debt at most 0.5 point above its level five years before, no restructuring so far.

<!-- table:dates -->
|  | 2036 | 2040 | 2045 | 2050 | 2056 |
|---|---|---|---|---|---|
| No reform: debt stabilised | under 1 % | under 1 % | under 1 % | under 1 % | under 1 % |
| No reform: debt lower than in 2026 | under 1 % | under 1 % | under 1 % | under 1 % | under 1 % |
| Classic consolidation: debt stabilised | 1 % | under 1 % | under 1 % | under 1 % | under 1 % |
| Classic consolidation: debt lower than in 2026 | 2 % | under 1 % | under 1 % | under 1 % | under 1 % |
| Supply shock: debt stabilised | 3 % | 2 % | under 1 % | under 1 % | under 1 % |
| Supply shock: debt lower than in 2026 | 5 % | 3 % | 1 % | under 1 % | under 1 % |
| Lighter package: debt stabilised | 22 % | 14 % | 9 % | 6 % | 3 % |
| Lighter package: debt lower than in 2026 | 29 % | 23 % | 17 % | 12 % | 8 % |
| Full package: debt stabilised | 58 % | 50 % | 42 % | 32 % | 24 % |
| Full package: debt lower than in 2026 | 60 % | 60 % | 56 % | 51 % | 43 % |
| Full package, Chile variant: debt stabilised | 25 % | 24 % | 24 % | 21 % | 22 % |
| Full package, Chile variant: debt lower than in 2026 | 3 % | 10 % | 17 % | 19 % | 20 % |
<!-- /table:dates -->

- Debt can be lower than in 2026 and already rising again, or higher and stable. That is why the two lines differ.
- 2056 is a hard date: the deficit of one single year counts, and one recession just before is enough to fail.

## Why this is less favourable than the published figures

<!-- table:published -->
| Package | Published debt in 2040 | Median of the draws | Draws with lower debt |
|---|---|---|---|
| No reform | 173 | 180 | 41 % |
| Classic consolidation | 157 | 168 | 34 % |
| Supply shock | 148 | 158 | 35 % |
| Lighter package | 122 | 135 | 30 % |
| Full package | 95 | 112 | 20 % |
| Full package, Chile variant | 128 | 148 | 22 % |
<!-- /table:published -->

"Draws with lower debt": how often the draws do better than the published run. For the full package, three things explain the gap:

1. **Savings.** The published run counts 100 % of the planned spending savings. The draws take 60 % in the middle, 38 to 82 % around it.
   With all the savings, median debt in 2040 is <!-- v:median-2040-all-savings -->101<!-- /v --> % of GDP instead of <!-- v:median-2040 -->112<!-- /v -->.
2. **Bad news weighs more than good news.** Health and long-term care could cost three times the central figure, but not much less than
   half of it. High debt also raises the interest rate, while low debt does not lower it.
3. **Recessions cost the public accounts more than good years bring back**, because emergency spending is never recovered. This takes about <!-- v:drag -->0.4<!-- /v --> point of GDP a year
   from the balance on average (see "Recessions").

## The range of results

Each line gives the values below which 5, 25, 50, 75 and 95 % of the draws fall. "Restructured": in that share of the draws, nobody lends any more
(debt above 250 % of GDP, or new debt at 14.5 %), so there is no figure.

**Debt, % of GDP**

<!-- table:fan-debt -->
| Package | Year | 5 % | 25 % | 50 % | 75 % | 95 % |
|---|---|---|---|---|---|---|
| No reform | 2030 | 119 | 123 | 127 | 133 | 148 |
| No reform | 2040 | 143 | 163 | 180 | 202 | 239 |
| No reform | 2056 | 238 | restructured | restructured | restructured | restructured |
| Classic consolidation | 2030 | 118 | 122 | 126 | 131 | 147 |
| Classic consolidation | 2040 | 131 | 151 | 168 | 189 | 226 |
| Classic consolidation | 2056 | 194 | restructured | restructured | restructured | restructured |
| Supply shock | 2030 | 117 | 121 | 124 | 130 | 145 |
| Supply shock | 2040 | 122 | 141 | 158 | 178 | 213 |
| Supply shock | 2056 | 166 | 237 | restructured | restructured | restructured |
| Lighter package | 2030 | 113 | 117 | 121 | 127 | 141 |
| Lighter package | 2040 | 102 | 119 | 135 | 154 | 188 |
| Lighter package | 2056 | 107 | 156 | 212 | restructured | restructured |
| Full package | 2030 | 111 | 115 | 119 | 125 | 140 |
| Full package | 2040 | 81 | 97 | 112 | 130 | 162 |
| Full package | 2056 | 53 | 94 | 126 | 178 | restructured |
| Full package, Chile variant | 2030 | 136 | 141 | 145 | 151 | 166 |
| Full package, Chile variant | 2040 | 111 | 130 | 148 | 171 | 212 |
| Full package, Chile variant | 2056 | 78 | 127 | 180 | restructured | restructured |
<!-- /table:fan-debt -->

**Public balance, % of GDP** (here the left-hand columns are the bad cases)

<!-- table:fan-balance -->
| Package | Year | 5 % | 25 % | 50 % | 75 % | 95 % |
|---|---|---|---|---|---|---|
| No reform | 2030 | −11.8 | −7.9 | −6.4 | −5.2 | −3.8 |
| No reform | 2040 | −21.6 | −15.3 | −12.0 | −9.4 | −6.5 |
| No reform | 2056 | restructured | restructured | restructured | restructured | −15.0 |
| Classic consolidation | 2030 | −11.2 | −7.2 | −5.7 | −4.5 | −3.1 |
| Classic consolidation | 2040 | −19.1 | −13.3 | −10.2 | −7.8 | −5.0 |
| Classic consolidation | 2056 | restructured | restructured | restructured | restructured | −10.7 |
| Supply shock | 2030 | −11.0 | −7.1 | −5.6 | −4.4 | −3.0 |
| Supply shock | 2040 | −17.3 | −11.8 | −8.9 | −6.6 | −4.1 |
| Supply shock | 2056 | restructured | restructured | restructured | −16.0 | −8.3 |
| Lighter package | 2030 | −10.3 | −6.5 | −5.0 | −3.8 | −2.5 |
| Lighter package | 2040 | −13.6 | −8.6 | −5.9 | −3.9 | −1.6 |
| Lighter package | 2056 | restructured | restructured | −13.7 | −8.0 | −3.5 |
| Full package | 2030 | −8.6 | −4.6 | −3.1 | −1.9 | −0.4 |
| Full package | 2040 | −9.8 | −5.2 | −2.8 | −1.1 | 1.0 |
| Full package | 2056 | restructured | −10.7 | −5.8 | −2.8 | 0.3 |
| Full package, Chile variant | 2030 | −13.0 | −8.9 | −7.3 | −6.0 | −4.4 |
| Full package, Chile variant | 2040 | −15.1 | −8.8 | −5.4 | −3.0 | −0.6 |
| Full package, Chile variant | 2056 | restructured | restructured | −8.5 | −3.3 | 0.5 |
<!-- /table:fan-balance -->

**GDP compared with no reform, %**

<!-- table:fan-gdp -->
| Package | Year | 5 % | 25 % | 50 % | 75 % | 95 % |
|---|---|---|---|---|---|---|
| Classic consolidation | 2030 | −0.8 | −0.7 | −0.5 | −0.4 | −0.3 |
| Classic consolidation | 2040 | −0.6 | −0.4 | −0.3 | −0.2 | −0.1 |
| Classic consolidation | 2056 | −0.3 | 0.0 | 0.2 | 0.3 | 0.6 |
| Supply shock | 2030 | 0.4 | 0.6 | 0.7 | 0.9 | 1.1 |
| Supply shock | 2040 | 1.4 | 1.7 | 2.0 | 2.3 | 2.7 |
| Supply shock | 2056 | 1.9 | 2.2 | 2.5 | 2.9 | 3.4 |
| Lighter package | 2030 | 1.6 | 2.1 | 2.4 | 2.7 | 3.3 |
| Lighter package | 2040 | 3.5 | 4.3 | 5.0 | 5.6 | 6.7 |
| Lighter package | 2056 | 3.8 | 4.8 | 5.5 | 6.2 | 7.3 |
| Full package | 2030 | −0.8 | −0.2 | 0.2 | 0.6 | 1.0 |
| Full package | 2040 | 1.5 | 2.1 | 2.5 | 2.9 | 3.5 |
| Full package | 2056 | 1.9 | 2.6 | 3.0 | 3.5 | 4.3 |
| Full package, Chile variant | 2030 | −0.8 | −0.2 | 0.2 | 0.6 | 1.0 |
| Full package, Chile variant | 2040 | 1.5 | 2.1 | 2.5 | 2.9 | 3.5 |
| Full package, Chile variant | 2056 | 1.9 | 2.6 | 3.0 | 3.5 | 4.3 |
<!-- /table:fan-gdp -->

**Chance that debt has been restructured**

<!-- table:restructuring -->
| Package | By 2040 | By 2045 | By 2050 | By 2056 |
|---|---|---|---|---|
| No reform | 3 % | 33 % | 73 % | 93 % |
| Classic consolidation | 2 % | 20 % | 54 % | 82 % |
| Supply shock | under 1 % | 12 % | 39 % | 71 % |
| Lighter package | under 1 % | 3 % | 15 % | 36 % |
| Full package | under 1 % | under 1 % | 3 % | 9 % |
| Full package, Chile variant | 1 % | 6 % | 18 % | 31 % |
<!-- /table:restructuring -->

Every year from 2026 to 2056 is in `docs/uncertainty.json`, with real GDP as well.

### The first years look too certain

Between the 10th and the 90th percentile, debt without reform differs by <!-- v:width-2027 -->4<!-- /v --> points of GDP in 2027, <!-- v:width-2028 -->11<!-- /v --> in 2028 and <!-- v:width-2030 -->21<!-- /v --> in 2030. Others find, about five years ahead
for France:

| Source | Width, points of GDP | Read |
|---|---|---|
| European Commission, Debt Sustainability Monitor 2025, for 2030 | 18 | Yes, page on France |
| Banque de France, Working Paper 1019 (2025), for 2028 | 25 to 29, depending on the method | Yes, Table 5 |
| ECB, for 2028 | 38 | As quoted by the Banque de France, Table 5 |
| IMF, 2025 report on France | 31 | In a machine-made summary of the report only |

Ours is close to the Commission's, the narrowest of the four. **Up to 2030, read the range as too narrow.** Growth and prices of 2026 and 2027 are taken as known, and inflation is never drawn.

## What matters most

### For the chance of stabilising debt

Chance that the full package stabilises debt in 2056 when one input is held at its 10 % value, then at its 90 % value, and all the others are drawn. Inputs that move it by less than 5 points are
left out. For recessions and budget surprises, which are whole paths, we use the draws close to those percentiles. Sampling error: about 1.5 points, 2 for these two.

<!-- table:low-to-high -->
| Input | At its 10 % value | At its 90 % value |
|---|---|---|
| Interest rate on new debt | 41 % | 7 % |
| Drift of other public spending | 39 % | 7 % |
| Recessions | 37 % | 9 % |
| Health and long-term care costs | 35 % | 9 % |
| Ordinary budget surprises | 14 % | 39 % |
| Trend productivity | 12 % | 34 % |
| Share of planned savings achieved | 14 % | 33 % |
| Growth effect of the pension age | 19 % | 29 % |
| Tax collected on extra GDP | 19 % | 27 % |
<!-- /table:low-to-high -->

- **No single input decides.** The interest rate and the costs that rise year after year (health, other spending) weigh at least as much as growth or the savings achieved.
- **A government does not control the first ones much**, except "other public spending", which is a choice made every year.

### For the spread of the results

Share of the spread of debt explained by each input (squared rank correlation, as a share of the total). It is about debt, not about the chance above. It is a ranking, not an exact split.

**Debt in 2040**

<!-- table:importance-2040 -->
| Package | First | Second | Third | Fourth |
|---|---|---|---|---|
| No reform | Recessions (46 %) | Interest rate on new debt (25 %) | Ordinary budget surprises (21 %) | Trend productivity (4 %) |
| Classic consolidation | Recessions (47 %) | Interest rate on new debt (24 %) | Ordinary budget surprises (21 %) | Trend productivity (4 %) |
| Supply shock | Recessions (46 %) | Interest rate on new debt (23 %) | Ordinary budget surprises (21 %) | Trend productivity (4 %) |
| Lighter package | Recessions (44 %) | Interest rate on new debt (20 %) | Ordinary budget surprises (20 %) | Trend productivity (3 %) |
| Full package | Recessions (48 %) | Ordinary budget surprises (21 %) | Interest rate on new debt (17 %) | Share of planned savings achieved (5 %) |
| Full package, Chile variant | Recessions (39 %) | Interest rate on new debt (26 %) | Ordinary budget surprises (19 %) | Share of planned savings achieved (4 %) |
<!-- /table:importance-2040 -->

**Debt in 2056** (a restructuring counts as worse than any debt, and an early one as worse than a late one)

<!-- table:importance-2056 -->
| Package | First | Second | Third | Fourth |
|---|---|---|---|---|
| No reform | Interest rate on new debt (37 %) | Recessions (28 %) | Risk premium slope (13 %) | Ordinary budget surprises (11 %) |
| Classic consolidation | Interest rate on new debt (37 %) | Recessions (27 %) | Risk premium slope (12 %) | Ordinary budget surprises (11 %) |
| Supply shock | Interest rate on new debt (36 %) | Recessions (26 %) | Ordinary budget surprises (11 %) | Risk premium slope (10 %) |
| Lighter package | Interest rate on new debt (32 %) | Recessions (25 %) | Ordinary budget surprises (12 %) | Trend productivity (7 %) |
| Full package | Recessions (29 %) | Interest rate on new debt (26 %) | Ordinary budget surprises (14 %) | Trend productivity (7 %) |
| Full package, Chile variant | Interest rate on new debt (37 %) | Recessions (23 %) | Ordinary budget surprises (11 %) | Trend productivity (7 %) |
<!-- /table:importance-2056 -->

**GDP gained in 2040**

<!-- table:importance-gdp -->
| Package | First | Second | Third | Fourth |
|---|---|---|---|---|
| Classic consolidation | Response of hours worked to taxes (72 %) | Growth effect of the pension age (12 %) | Response of jobs to taxes on work (8 %) | Response of jobs to VAT (7 %) |
| Supply shock | Response of jobs to taxes on work (30 %) | Response of hours worked to taxes (30 %) | Growth effect of housing (16 %) | Growth effect of unemployment insurance (10 %) |
| Lighter package | Growth effect of the pension age (27 %) | Response of hours worked to taxes (27 %) | Growth effect of competition in services (20 %) | Response of jobs to taxes on work (15 %) |
| Full package | Growth effect of the pension age (55 %) | Growth effect of housing (12 %) | Growth effect of unemployment insurance (9 %) | Growth effect of skilled immigration (5 %) |
| Full package, Chile variant | Growth effect of the pension age (55 %) | Growth effect of housing (12 %) | Growth effect of unemployment insurance (9 %) | Growth effect of skilled immigration (5 %) |
<!-- /table:importance-gdp -->

## Reaching Germany

At purchasing power, Germany's GDP per head was 19.4 % above France's in 2025 (Eurostat: 48,622 against 40,716). Two different questions:

**Reaching in 2040 the level Germany has today** takes growth of 1.19 % a year per head for 15 years.

<!-- table:germany -->
|  | Growth per head a year, 2025-2040 | GDP per head in 2040, Germany 2025 = 100 |
|---|---|---|
| Needed | 1.19 % | 100 % |
| No reform | 0.92 % | 96 % |
| Classic consolidation | 0.89 % | 96 % |
| Supply shock | 1.05 % | 98 % |
| Lighter package | 1.24 % | 101 % |
| Full package | 1.08 % | 98 % |
| Full package, Chile variant | 1.08 % | 98 % |
<!-- /table:germany -->

**Catching up with a Germany that keeps growing** takes 1.19 points a year *more* than Germany for 15 years. In 2015-2025 France grew by 0.81 % a
year per head and Germany by 0.56 % (Eurostat, `nama_10_pc`, volumes): a lead of 0.25 point. At that pace, closing the gap takes about 70 years.
No package here comes near it by 2040.

## How it works

1. **One draw** gives a value to every uncertain input: 29 numbers, plus the years and depth of recessions and small yearly surprises on the budget. The random seed is fixed, so results are
   the same each time.
2. **The same draw is applied without reform and with each package.** Differences between them come only from the package.
3. **Each draw runs the model itself** (`run_simulation` without its household panel, which the accounts do not use). Nothing is copied or simplified. With central
   values, no recession, no surprise and all the savings, it gives the published accounts exactly; a test checks this for every package and year.
4. **Low, central and high values are read as the 10th, 50th and 90th percentiles.** This is a choice: the sources rarely say what
   their ranges mean. Reading them as 5 to 95 % would narrow the results. Between them we use two half-normal curves, so that a lopsided range
   stays lopsided. Values beyond the 1st and 99th percentiles are held there.
5. With 5,000 draws, chance alone moves a figure by about 1.4 points at most (95 % interval); the tests below use fewer draws, all taken from the 5,000. We give the main result plus
   the difference made on the draws they share, so chance matters less for the difference than for the level.

### Which inputs move together

- **Main result.** Effects that rest on the same estimate get the same draw. The effect on hours worked of employer contributions, CSG, VAT and
  income tax comes from one labour-supply elasticity; the effect on jobs of contributions, CSG and income tax from one OECD estimate. If
  people respond strongly to tax, cuts bring more *and* rises cost more. Everything else is drawn separately.
- **Every effect on its own:** no link at all.
- **The same luck everywhere:** one draw for all reform inputs, always in the package's favour or always against it. This is the idea behind the
  "prudent" and "ambitious" bands of the site. The state of the world (growth, interest rates, recessions) stays separate.

**Public finances of the full package** (the first line has 5,000 draws, the others 2,000)

<!-- table:dependence -->
| Full package | Debt stabilised in 2056 | Never restructured | Debt under 115.7 % in 2040 | Deficit 3 % or less in 2040 | Median debt in 2040 |
|---|---|---|---|---|---|
| **Main result** | 24 % | 91 % | 56 % | 52 % | 112 |
| Every effect drawn on its own | 24 % | 91 % | 56 % | 52 % | 112 |
| The same luck for every reform effect | 28 % | 84 % | 53 % | 49 % | 114 |
<!-- /table:dependence -->

**GDP in 2040 compared with no reform, %**

<!-- table:gdp-dependence -->
| Package | Draws | 5 % | 50 % | 95 % | Chance of a gain |
|---|---|---|---|---|---|
| Classic consolidation | Main result | −0.6 | −0.3 | −0.1 | 1 % |
| Classic consolidation | Every effect drawn on its own | −0.6 | −0.3 | −0.1 | under 1 % |
| Classic consolidation | The same luck for every reform effect | −0.9 | −0.3 | 0.1 | 8 % |
| Supply shock | Main result | 1.4 | 2.0 | 2.7 | over 99 % |
| Supply shock | Every effect drawn on its own | 1.4 | 2.0 | 2.7 | over 99 % |
| Supply shock | The same luck for every reform effect | 0.6 | 1.7 | 3.9 | over 99 % |
| Lighter package | Main result | 3.5 | 5.0 | 6.7 | over 99 % |
| Lighter package | Every effect drawn on its own | 3.6 | 5.0 | 6.5 | over 99 % |
| Lighter package | The same luck for every reform effect | 2.5 | 4.5 | 8.6 | over 99 % |
| Full package | Main result | 1.5 | 2.5 | 3.5 | over 99 % |
| Full package | Every effect drawn on its own | 1.3 | 2.5 | 3.7 | over 99 % |
| Full package | The same luck for every reform effect | −1.4 | 2.2 | 6.5 | 85 % |
| Full package, Chile variant | Main result | 1.5 | 2.5 | 3.5 | over 99 % |
| Full package, Chile variant | Every effect drawn on its own | 1.3 | 2.5 | 3.7 | over 99 % |
| Full package, Chile variant | The same luck for every reform effect | −1.4 | 2.2 | 6.5 | 85 % |
<!-- /table:gdp-dependence -->

The link hardly changes the public finances, because recessions and interest rates dominate them. It changes the range of growth effects a lot.

### Recessions

- **How often:** 5 in the 56 years from 1970 to 2025 (dating committee of the French economic association, AFSE, 2021), so about 9 % a year and 2.7
  by 2056. Any year from 2027 can be hit.
- **How deep:** one of the five past ones, at random. GDP fell against its trend by 3.0 % in 1992-93, 4.7 % in 2008-09 and 9.0 % in 2020 (our
  calculation on the OECD's output gap), and by 2.8 % in 1980 (against the trend of the five years before, Eurostat). For 1974-75 we found no yearly series and assume 4.7 %.
- **How long:** 70 % of the loss is still there a year later, as elsewhere in the model. In the OECD series it is 69 % on average.
- **Good years.** Since 1985 the OECD's gap has averaged −0.07 %: recessions were made up for by years above trend. The draws do the same. Without
  this, the full package's chance of stabilising debt would fall to <!-- v:if-no_good_years -->12 %<!-- /v -->.
- **Cost:** 0.83 point of deficit for each point of GDP lost. This is what happened in 2009 (4.4 points for 4.7) and in 2020 (6.5 for 9.0), emergency spending included.
- **What good years bring back:** 0.60 point for each point above trend, the model's usual value. **So the cycle is not neutral.** Emergency spending is never
  recovered, and this alone takes about <!-- v:drag -->0.4<!-- /v --> point of GDP a year from the balance. It fits France's record, but it rests on two recessions. With 0.60 both ways, the full
  package's chance is <!-- v:if-cycle_060 -->28 %<!-- /v -->; with 0.83 both ways, <!-- v:if-cycle_083 -->30 %<!-- /v -->. Hence "three in ten at best".
- **Limit:** the simulated gap varies a little more than the historical one (standard deviation of 2.2 points against 1.6).

### Ordinary budget surprises

The deficit also moves for reasons that have nothing to do with recessions. In 1995-2025, once the cycle is taken out, 80 % of a deviation was still there a year later, and yearly
changes had a standard deviation of 0.68 point of GDP (our calculation on Eurostat and OECD data, leaving out 2009-10 and 2020-21, already counted as recessions). The draws add surprises of that size
from 2027, zero on average. They widen the first years and hardly change the result: <!-- v:if-no_budget_shocks -->24 %<!-- /v --> without them.

### Interest rates

The catalogue's range (3.75 to 4.4 %) describes the rate paid today. The average rate over 30 years is much less certain: since 1986, the 30-year averages of
France's real 10-year rate have a standard deviation of 0.75 point (our calculation on Eurostat; only 11 overlapping windows, so a weak
basis). We use 3 to 5 %. The Commission's own stress test is also 1 point, according to [RISK_PREMIUM](RISK_PREMIUM.md) (not read again). Each draw keeps one rate for 30 years.

## If we change one assumption

**Full package** (1,500 draws for each line after the first)

<!-- table:sensitivity -->
| Full package | Debt stabilised in 2056 | Never restructured | Debt under 115.7 % in 2040 | Deficit 3 % or less in 2040 | Median debt in 2040 |
|---|---|---|---|---|---|
| **Main result** | 24 % | 91 % | 56 % | 52 % | 112 |
| Recessions cost 0.60 a point, as good years bring in | 28 % | 95 % | 62 % | 58 % | 108 |
| Good years bring in 0.83 a point, as recessions cost | 30 % | 93 % | 61 % | 58 % | 108 |
| Education spending falls with the number of pupils, as the Commission expects | 33 % | 94 % | 62 % | 61 % | 108 |
| All the planned savings happen | 45 % | 97 % | 73 % | 70 % | 101 |
| Half of the planned savings happen | 18 % | 90 % | 51 % | 48 % | 116 |
| None of the planned savings happen | 6 % | 71 % | 24 % | 21 % | 131 |
| Growth slows as the COR expects | 18 % | 86 % | 53 % | 52 % | 114 |
| Productivity 0.4, 0.7, 1.0 or 1.3 %, equally likely | 29 % | 92 % | 59 % | 54 % | 110 |
| Rate on new debt from 3.75 to 4.4 % only | 21 % | 93 % | 56 % | 53 % | 113 |
| Rate on new debt one point higher | 11 % | 74 % | 36 % | 32 % | 126 |
| Rates move one for one with trend growth | 23 % | 91 % | 56 % | 53 % | 112 |
| No recessions, no good years | 28 % | 97 % | 69 % | 60 % | 108 |
| Recessions never made up for | 12 % | 80 % | 36 % | 34 % | 125 |
| No ordinary budget surprises | 24 % | 92 % | 55 % | 54 % | 113 |
| A quarter of each recession is never made up | 11 % | 80 % | 47 % | 42 % | 118 |
<!-- /table:sensitivity -->

**Full package, Chile variant**

<!-- table:sensitivity-chile -->
| Full package, Chile variant | Debt stabilised in 2056 | Never restructured | Debt under 115.7 % in 2040 | Deficit 3 % or less in 2040 | Median debt in 2040 |
|---|---|---|---|---|---|
| **Main result** | 22 % | 69 % | 8 % | 24 % | 148 |
| Recessions cost 0.60 a point, as good years bring in | 27 % | 76 % | 10 % | 27 % | 144 |
| Good years bring in 0.83 a point, as recessions cost | 27 % | 74 % | 12 % | 29 % | 144 |
| Education spending falls with the number of pupils, as the Commission expects | 30 % | 76 % | 13 % | 32 % | 143 |
| All the planned savings happen | 41 % | 85 % | 21 % | 43 % | 135 |
| Half of the planned savings happen | 18 % | 64 % | 6 % | 18 % | 152 |
| None of the planned savings happen | 5 % | 40 % | under 1 % | 3 % | 170 |
| Growth slows as the COR expects | 16 % | 61 % | 7 % | 23 % | 151 |
| Productivity 0.4, 0.7, 1.0 or 1.3 %, equally likely | 28 % | 74 % | 11 % | 27 % | 145 |
| Rate on new debt from 3.75 to 4.4 % only | 18 % | 72 % | 5 % | 18 % | 149 |
| Rate on new debt one point higher | 7 % | 41 % | 2 % | 6 % | 169 |
| Rates move one for one with trend growth | 21 % | 70 % | 8 % | 24 % | 148 |
| No recessions, no good years | 27 % | 77 % | 8 % | 22 % | 144 |
| Recessions never made up for | 10 % | 51 % | 2 % | 10 % | 164 |
| No ordinary budget surprises | 23 % | 70 % | 5 % | 20 % | 149 |
| A quarter of each recession is never made up | 11 % | 55 % | 5 % | 15 % | 156 |
<!-- /table:sensitivity-chile -->

- **All the savings do not suffice:** the chance is then <!-- v:if-savings_100 -->45 %<!-- /v -->. With none, it is <!-- v:if-savings_0 -->6 %<!-- /v -->.
- **Education: a decision for Patrick.** The Commission expects France to spend less on education as pupils become fewer: 0.5 point of GDP by 2036 (Debt Sustainability Monitor 2025, table for
  France). The path without reform leaves it out. With it, the chance is <!-- v:if-education -->33 %<!-- /v -->. The money is only saved if fewer teachers are paid, which is itself a choice.
- **Growth may be too high in the path without reform.** The model has 1.05 % a year until 2056. The COR's reference case (June 2026, table 1.2), with
  the same productivity of 0.7 %, has 0.8 % in 2034-2044 and 0.3 % in 2045-2055, because the workforce shrinks. The model takes the
  COR's pension costs but not its growth: the two do not match. With the COR's growth, the full package's chance is <!-- v:if-cor_growth -->18 %<!-- /v --> instead of <!-- v:stabilised -->24 %<!-- /v -->. The other way round,
  if growth really is faster than the COR thinks, pensions should weigh less than the model says.
- **Productivity of 1.3 %** is no longer one of the COR's variants in 2026 (0.4, 0.7 and 1.0). The line with four equally likely
  values is there because earlier reports used it. It raises average growth, hence the better result.

## The inputs

<!-- table:inputs -->
| Input | 10 % | 50 % | 90 % | Unit | Source |
|---|---|---|---|---|---|
| productivity | 0.4 | 0.7 | 1 | % a year from 2028 | COR, Rapport annuel, June 2026, part 1, ch. 1, section on productivity: reference 0.7, variants 0.4 and 1.0; the averages of the last 25, 15 and 35 years. PDF and data file read |
| new debt rate | 3 | 4 | 5 | %, before the risk premium | Centre: dette.taux_base. Width: our calculation on Eurostat (irt_lt_mcby_a, nama_10_gdp): the 30-year averages of France's real 10-year rate since 1986 have a standard deviation of 0.75 point (11 overlapping windows), so 1 point each side. The catalogue's own range (3.75 to 4.4) is about today's rate, not a 30-year average |
| premium slope | 1 | 3 | 5 | basis points per point of debt above 119 % | budget_fr_sim_test, dette.beta (docs/RISK_PREMIUM.md) |
| health ageing | 0.0147 | 0.0304 | 0.0947 | point of GDP a year | budget_fr_sim_test, ref.derive.a_sante: European Commission, 2024 Ageing Report. Low: health alone; high: the report's risk scenario |
| other spending | 0 | 0.03 | 0.09 | point of GDP a year | budget_fr_sim_test, ref.derive.b_autres (internal estimate on Eurostat data) |
| tax take | 0.34 | 0.436 | 0.47 | euro of balance per euro of lasting GDP | budget_fr_sim_test, fisc.eps_offre |
| multiplier | 0.2 | 0.45 | 0.8 | euro of GDP lost at first per euro of savings | budget_fr_sim_test, dem.m.prestations (same centre as the model's 0.45) |
| unemployment 2040 | 5 | 7 | 10 | % of the labour force; employment goal only | COR, June 2026, figure 1.11: reference 7, variants 5 and 10. Data file read |
| savings share | 0.38 | 0.6 | 0.82 | share of planned spending savings that happen | UK National Audit Office, HC 291, 20 July 2010, summary, paragraph 7 (PDF read): of 2.8 bn pounds of reported savings reviewed, 38 % were real and lasting, 44 % uncertain, 18 % not real or much overstated. Low: the 38 %; high: 38 + 44; centre: half of the uncertain ones |
| growth, cotis patronales delta | 0.11 | 0.18 | 0.29 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, csg activite delta | 0.2 | 0.34 | 0.54 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, tva normal | 0.07 | 0.12 | 0.19 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, ir bareme delta | 0.015 | 0.038 | 0.069 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, is impots prod | 0.04 | 0.1 | 0.2 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, travail assurance chomage | 0.017 | 0.032 | 0.049 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, age legal | 0.3 | 0.5 | 0.7 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, smic rgdu slope | 0.03 | 0.1 | 0.2 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, logement offre plu | 0.05 | 0.08 | 0.6 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, energie deregulation | 0 | 0.1 | 0.3 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, immigration selection | 0 | 0.2 | 0.45 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, services concurrence | 0.2 | 0.5 | 1.3 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| growth, emploi jeunes | 0 | 0.4 | 1 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| jobs, cotis patronales delta | 0.06 | 0.12 | 0.25 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| jobs, csg activite delta | 0.08 | 0.16 | 0.32 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| jobs, tva normal | 0 | 0 | 0.08 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| jobs, ir bareme delta | 0.006 | 0.012 | 0.024 | % of GDP per unit of the lever | docs/GROWTH_EFFECTS.md |
| vat leakage | 0 | 0.03 | 0.08 | share of the yield | budget_fr_sim_test, comp.theta.tva |
| vat indexation | 0.15 | 0.2 | 0.25 | share of the yield | budget_fr_sim_test, comp.offset.tva_indexation |
| profit shifting | 0.15 | 0.2 | 0.3 | share of the yield | budget_fr_sim_test, comp.theta.is |
| profit return | 0 | 0.5 | 1 | reaction to a cut, relative to a rise | budget_fr_sim_test, comp.is.asym_baisse |
| pension age leakage | 0.15 | 0.2 | 0.33 | share of the saving paid as other benefits | budget_fr_sim_test, comp.offset.age_legal |
<!-- /table:inputs -->

**Share of savings achieved.** The weakest and most important reform input. The UK's National Audit Office reviewed 2.8 billion pounds of savings that departments
had already *reported*: 38 % were real and lasting, 44 % uncertain, 18 % not real or much overstated. That is another country, and
savings that never started are not in it, so it may be too kind. The other way: the 2012 review of France's RGPP expected 11.9 of the 12.3 billion
euros announced for 2012 to be reached, or 97 %. But that target dated from December 2011, a few months before, and the same review says that ministries often replaced
planned measures by other cuts. We found no French study that measures the share really achieved.

**Read directly:** COR report (chapter 1 of part 1, and its data file), NAO summary, RGPP review (budget section), AFSE press release, Eurostat and OECD series, the Commission's page on the 2030
targets. **Not read again here:** the sources behind the ranges of `budget_fr_sim_test` and [GROWTH_EFFECTS](GROWTH_EFFECTS.md).

## What these figures are not

**They are not the real chance that a policy works.** They say how often the goal is reached *if this model is right* and only these numbers are
uncertain. The real uncertainty is wider. Left out:

- **Errors in the model itself.** Its equations are the same in every draw: how debt sets the interest rate, how fast reforms act, effects that
  simply add up. The limits for a restructuring (250 % of GDP, 14.5 %) are choices.
- **What nobody has thought of.** War, a banking crisis, a euro crisis, a faster climate shock, or a technology that changes everything. Gains from
  AI are off, as on the site.
- **Politics.** Every package is passed in full in 2027 and never undone, and nobody reacts. A government facing 200 % of
  debt would act before 2056: "no reform" is a yardstick, not a forecast.
- **Reforms that backfire.** The ranges never change sign.
- **Growth lost to spending cuts** in the long run (health, education, research). The model does not count any.
- **Costing errors.** What one point of tax or one year of legal age brings in stays at its central value. So do demography (beyond the ranges for ageing costs), inflation, and the 2026-2028
  deficits. For these the catalogue only allows for rounding, although official forecasts have missed by more than a point ([REFERENCE_PATH](REFERENCE_PATH.md)).
- **Links between crises.** A recession does not raise interest rates here, and it does not change how much of the savings gets done. In practice bad news often
  comes together, which would widen the bad side.

Most of these would lower the chances of reaching the goals, or widen the range. Read <!-- v:stabilised -->24 %<!-- /v --> as "unlikely", not as a measurement.

## Household goals

Two goals wait for the household simulation: median living standard, and poverty, in 2040 against no reform.

- `run_draws(..., households=HouseholdFeedback(...))` and `run_study(households={package: feedback})` pass the loop's results to the public accounts. The same feedback
  is then used in every draw.
- To run the loop under a draw, put it inside `with applied(draws, k):`. It needs far more time than the accounts, so a few dozen draws are enough to start. Not safe with threads.
- `HouseholdDraws(draw_ids, median change, poverty change)` then fills the two goals in `probabilities(...)`.

After any change to the model, run `python -m france_2040.uncertainty_report` again: `tests/test_uncertainty.py` fails when the file is out of date.
The command also updates [CRISIS_COST](CRISIS_COST.md) and the two files of the Atlas.

## Sources

- COR, *Rapport annuel*, June 2026: [part 1, chapter 1](https://www.cor-retraites.fr/sites/default/files/2026-06/RA_Part1_Chap1.pdf) (productivity, table 1.2, figures 1.10 to 1.12) and
  its [data file](https://www.cor-retraites.fr/sites/default/files/2026-06/Donn%C3%A9es_RA2026_P1.xlsx)
- National Audit Office, *Progress with VFM savings and lessons for cost reduction programmes*, HC 291, 20 July 2010, [summary](https://www.nao.org.uk/wp-content/uploads/2010/07/1011291es.pdf), paragraph 7
- IGA, IGF and IGAS, *Bilan de la RGPP*, September 2012, [section 2.5](https://www.vie-publique.fr/files/rapport/pdf/124000520.pdf)
- AFSE, dating committee, [press release of 10 June 2021](https://economix.fr/uploads/source/doc/Communique_de_presse_CDCEF_10.06.2021_Def.pdf)
- OECD, Economic Outlook database, output gap of France (`FRA.GAP.A`), read on 27 December 2026
- European Commission, *Debt Sustainability Monitor 2025*, [Institutional Paper 332](https://economy-finance.ec.europa.eu/document/download/39b3b61d-42c1-46d7-8088-0aad82e8731e_en?filename=ip332_en.pdf), pages on France
- Baret, Bec and Cochard, *Quantifying Uncertainty in France's Debt Trajectory*, Banque de France, Working Paper 1019, November 2025
- IMF, 2025 Article IV report on France, debt module (summary read)
- Eurostat, read on 27 December 2026: `nama_10_gdp`, `nama_10_pc`, `nama_10_pe`, `lfsi_emp_a`, `irt_lt_mcby_a`, `gov_10dd_edpt1`
- European Commission, [national targets for 2030](https://employment-social-affairs.ec.europa.eu/news/commission-welcomes-member-states-targets-more-social-europe-2030-2022-06-17_fr), 17 June 2022 (78 % of people aged 20 to 64 in work)
