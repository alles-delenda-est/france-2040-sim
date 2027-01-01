# How likely is each package to reach its goals?

*27 December 2026. Code: `src/france_2040/uncertainty.py`; results: `docs/uncertainty.json`. One command redoes the study and every figure
and table on this page: `python -m france_2040.uncertainty_report` (about 8 minutes). Patrick left us the choice of showing the chances on the Atlas
(27 December): they are there, calculated in advance, in their own section. The rest of the Atlas still has no random draws.*

## In short

- **The full package has <!-- v:odds -->about 1 chance in 2<!-- /v --> of having stabilised debt in 2056** (<!-- v:stabilised -->43 %<!-- /v -->), and still one in two with a kinder rule for recessions. The
  published central run says it does. That run assumes that every planned saving happens and that there is never a recession.
- **When it stabilises debt, rising costs often undo it later.** The same test is passed in <!-- v:in-2036 -->64 %<!-- /v --> of the draws in 2036, <!-- v:in-2040 -->60 %<!-- /v --> in 2040 and <!-- v:in-2056 -->43 %<!-- /v --> in 2056. Without
  any package, the balance before interest worsens by 1.5 points of GDP from 2028 to 2056: health and long-term care 0.9, other public spending 0.8, fuel and gas taxes that
  fade 0.5, pensions 0.4, less 1.1 of receipts that grow because tax thresholds follow prices, not pay. A package passed once does not follow those costs, except that the legal age now
  follows life expectancy ([AGE_INDEXATION](AGE_INDEXATION.md)), whose future is not drawn at random here.
- **It usually avoids a restructuring, less so if markets panic:** none by 2056 in <!-- v:never -->94 %<!-- /v --> of the draws, but <!-- v:panic -->86 %<!-- /v --> if lenders panic above 150 % of GDP. Without
  reform: <!-- v:never-none -->12 %<!-- /v -->.
- **In 2040 it has about six chances in ten** for a deficit of 3 % or less (<!-- v:deficit-2040 -->63 %<!-- /v -->) and for debt below its end-2025 level (<!-- v:below-today-2040 -->64 %<!-- /v -->).
- **The classic consolidation stabilises debt** in less than 1 % of the draws, **the supply shock** in 2 %.
- **These chances were half as high until 31 December 2026** (24 % for the full package). Most of the gain is the rule for tax thresholds, a tax rise that nobody votes: the low end of its range
  (0, thresholds follow pay) is among the draws. The rest is the tax that households send back ([DYNAMIC](DYNAMIC.md)).
- **The Chile variant** has about the same chance of stabilising debt in 2056 (<!-- v:stabilised-chile -->39 %<!-- /v -->) but a much higher risk of a restructuring on the way
  (<!-- v:crisis-chile -->21 %<!-- /v --> against <!-- v:crisis -->6 %<!-- /v -->).
- **GDP per head at Germany's level of today by 2040:** <!-- v:germany -->32 %<!-- /v --> with the full package, <!-- v:germany-none -->11 %<!-- /v --> without reform.

## Chances

Share of 5,000 draws in which each goal is reached.

<!-- table:goals -->
| Goal | No reform | Classic consolidation | Supply shock | Lighter package | Full package | Full package, Chile variant |
|---|---|---|---|---|---|---|
| Debt stabilised or falling in 2056 | under 1 % | under 1 % | 2 % | 12 % | 43 % | 39 % |
| Debt never restructured by 2056 | 12 % | 26 % | 42 % | 73 % | 94 % | 79 % |
| The same, if markets panic above 150 % of GDP | 2 % | 8 % | 18 % | 50 % | 86 % | 56 % |
| Debt in 2040 below its end-2025 level | under 1 % | 1 % | 5 % | 25 % | 64 % | 14 % |
| Deficit of 3 % of GDP or less in 2030 | 1 % | 5 % | 6 % | 13 % | 56 % | under 1 % |
| Deficit of 3 % of GDP or less in 2040 | under 1 % | 1 % | 4 % | 22 % | 63 % | 34 % |
| Deficit of 3 % of GDP or less in 2056 | under 1 % | under 1 % | 2 % | 13 % | 47 % | 41 % |
| GDP per head in 2040 above no reform | under 1 % | under 1 % | over 99 % | over 99 % | over 99 % | over 99 % |
| GDP per head in 2040 above no reform by a year of growth or more | under 1 % | under 1 % | over 99 % | over 99 % | over 99 % | over 99 % |
| GDP per head in 2040 at Germany's level of 2025 | 11 % | 9 % | 27 % | 59 % | 32 % | 32 % |
| Employment rate at 20-64 of 78 % or more in 2040 | 41 % | 38 % | 55 % | 60 % | 53 % | 53 % |
| Employment rate at 20-64 in 2040 at Germany's level of 2025 | under 1 % | under 1 % | 2 % | 4 % | 2 % | 2 % |
| Median living standard in 2040 above no reform | to come | to come | to come | to come | to come | to come |
| Poverty rate in 2040 no higher than without reform | to come | to come | to come | to come | to come | to come |
<!-- /table:goals -->

- **"GDP per head above no reform: over 99 %" is not proof that growth is certain.** All the published ranges for growth-friendly
  reforms start at zero or above, so no draw can find that one of them backfires. The answer is mostly in the question. When every reform effect gets the
  same luck, the full package's chance falls to <!-- v:gain-common -->86 %<!-- /v --> (table further down).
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
| Classic consolidation: debt stabilised | 2 % | 1 % | under 1 % | under 1 % | under 1 % |
| Classic consolidation: debt lower than in 2026 | 3 % | 2 % | 1 % | under 1 % | under 1 % |
| Supply shock: debt stabilised | 6 % | 4 % | 2 % | 2 % | 2 % |
| Supply shock: debt lower than in 2026 | 9 % | 6 % | 4 % | 3 % | 2 % |
| Lighter package: debt stabilised | 27 % | 21 % | 18 % | 13 % | 12 % |
| Lighter package: debt lower than in 2026 | 32 % | 28 % | 25 % | 21 % | 18 % |
| Full package: debt stabilised | 64 % | 60 % | 56 % | 49 % | 43 % |
| Full package: debt lower than in 2026 | 66 % | 68 % | 67 % | 65 % | 61 % |
| Full package, Chile variant: debt stabilised | 32 % | 34 % | 37 % | 36 % | 39 % |
| Full package, Chile variant: debt lower than in 2026 | 6 % | 16 % | 27 % | 30 % | 34 % |
<!-- /table:dates -->

- Debt can be lower than in 2026 and already rising again, or higher and stable. That is why the two lines differ.
- 2056 is a hard date: the deficit of one single year counts, and one recession just before is enough to fail.

## Why this is less favourable than the published figures

<!-- table:published -->
| Package | Published debt in 2040 | Median of the draws | Draws with lower debt |
|---|---|---|---|
| No reform | 170 | 177 | 40 % |
| Classic consolidation | 154 | 165 | 34 % |
| Supply shock | 142 | 153 | 34 % |
| Lighter package | 118 | 132 | 28 % |
| Full package | 89 | 107 | 20 % |
| Full package, Chile variant | 122 | 143 | 22 % |
<!-- /table:published -->

"Draws with lower debt": how often the draws do better than the published run. For the full package, three things explain the gap:

1. **Savings.** The published run counts 100 % of the planned spending savings. The draws take 60 % in the middle, 38 to 82 % around it.
   With all the savings, median debt in 2040 is <!-- v:median-2040-all-savings -->95<!-- /v --> % of GDP instead of <!-- v:median-2040 -->107<!-- /v -->.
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
| No reform | 2030 | 119 | 123 | 127 | 132 | 147 |
| No reform | 2040 | 138 | 159 | 177 | 197 | 237 |
| No reform | 2056 | 210 | restructured | restructured | restructured | restructured |
| Classic consolidation | 2030 | 118 | 122 | 126 | 131 | 147 |
| Classic consolidation | 2040 | 126 | 147 | 165 | 184 | 223 |
| Classic consolidation | 2056 | 166 | 246 | restructured | restructured | restructured |
| Supply shock | 2030 | 116 | 120 | 123 | 129 | 144 |
| Supply shock | 2040 | 116 | 136 | 153 | 172 | 209 |
| Supply shock | 2056 | 134 | 205 | restructured | restructured | restructured |
| Lighter package | 2030 | 113 | 117 | 121 | 126 | 141 |
| Lighter package | 2040 | 97 | 116 | 132 | 150 | 185 |
| Lighter package | 2056 | 83 | 133 | 184 | 260 | restructured |
| Full package | 2030 | 110 | 115 | 118 | 124 | 139 |
| Full package | 2040 | 74 | 92 | 107 | 124 | 156 |
| Full package | 2056 | 24 | 69 | 104 | 146 | 262 |
| Full package, Chile variant | 2030 | 136 | 140 | 144 | 150 | 166 |
| Full package, Chile variant | 2040 | 104 | 125 | 143 | 164 | 206 |
| Full package, Chile variant | 2056 | 49 | 99 | 146 | 231 | restructured |
<!-- /table:fan-debt -->

**Public balance, % of GDP** (here the left-hand columns are the bad cases)

<!-- table:fan-balance -->
| Package | Year | 5 % | 25 % | 50 % | 75 % | 95 % |
|---|---|---|---|---|---|---|
| No reform | 2030 | −11.9 | −7.8 | −6.3 | −5.2 | −3.8 |
| No reform | 2040 | −21.1 | −14.5 | −11.4 | −8.8 | −6.0 |
| No reform | 2056 | restructured | restructured | restructured | restructured | −11.4 |
| Classic consolidation | 2030 | −11.3 | −7.1 | −5.6 | −4.5 | −3.1 |
| Classic consolidation | 2040 | −18.8 | −12.6 | −9.6 | −7.2 | −4.4 |
| Classic consolidation | 2056 | restructured | restructured | restructured | −17.2 | −7.6 |
| Supply shock | 2030 | −10.9 | −6.8 | −5.3 | −4.2 | −2.8 |
| Supply shock | 2040 | −16.7 | −10.8 | −8.0 | −5.7 | −3.2 |
| Supply shock | 2056 | restructured | restructured | restructured | −11.9 | −5.0 |
| Lighter package | 2030 | −10.3 | −6.2 | −4.8 | −3.7 | −2.3 |
| Lighter package | 2040 | −13.0 | −7.8 | −5.2 | −3.2 | −0.9 |
| Lighter package | 2056 | restructured | −23.1 | −10.5 | −5.4 | −1.0 |
| Full package | 2030 | −8.3 | −4.3 | −2.7 | −1.6 | −0.2 |
| Full package | 2040 | −9.0 | −4.1 | −2.0 | −0.2 | 1.8 |
| Full package | 2056 | −23.7 | −7.3 | −3.3 | −0.4 | 3.1 |
| Full package, Chile variant | 2030 | −12.8 | −8.5 | −6.9 | −5.7 | −4.1 |
| Full package, Chile variant | 2040 | −13.9 | −7.5 | −4.4 | −2.2 | 0.3 |
| Full package, Chile variant | 2056 | restructured | −13.5 | −4.8 | −0.7 | 3.4 |
<!-- /table:fan-balance -->

**GDP compared with no reform, %**

<!-- table:fan-gdp -->
| Package | Year | 5 % | 25 % | 50 % | 75 % | 95 % |
|---|---|---|---|---|---|---|
| Classic consolidation | 2030 | −0.8 | −0.7 | −0.5 | −0.4 | −0.3 |
| Classic consolidation | 2040 | −0.6 | −0.5 | −0.3 | −0.2 | −0.1 |
| Classic consolidation | 2056 | −0.3 | 0.0 | 0.2 | 0.3 | 0.6 |
| Supply shock | 2030 | 0.4 | 0.6 | 0.8 | 0.9 | 1.1 |
| Supply shock | 2040 | 1.4 | 1.7 | 2.0 | 2.3 | 2.7 |
| Supply shock | 2056 | 1.9 | 2.2 | 2.5 | 2.9 | 3.3 |
| Lighter package | 2030 | 1.7 | 2.1 | 2.4 | 2.7 | 3.2 |
| Lighter package | 2040 | 3.6 | 4.4 | 5.0 | 5.7 | 6.6 |
| Lighter package | 2056 | 3.9 | 4.8 | 5.5 | 6.2 | 7.3 |
| Full package | 2030 | −0.8 | −0.2 | 0.2 | 0.6 | 1.0 |
| Full package | 2040 | 1.5 | 2.1 | 2.5 | 2.9 | 3.5 |
| Full package | 2056 | 1.9 | 2.6 | 3.0 | 3.5 | 4.2 |
| Full package, Chile variant | 2030 | −0.8 | −0.2 | 0.2 | 0.6 | 1.0 |
| Full package, Chile variant | 2040 | 1.5 | 2.1 | 2.5 | 2.9 | 3.5 |
| Full package, Chile variant | 2056 | 1.9 | 2.6 | 3.0 | 3.5 | 4.2 |
<!-- /table:fan-gdp -->

**Chance that debt has been restructured**

<!-- table:restructuring -->
| Package | By 2040 | By 2045 | By 2050 | By 2056 |
|---|---|---|---|---|
| No reform | 3 % | 28 % | 65 % | 88 % |
| Classic consolidation | 2 % | 16 % | 46 % | 74 % |
| Supply shock | under 1 % | 8 % | 30 % | 58 % |
| Lighter package | under 1 % | 3 % | 10 % | 27 % |
| Full package | under 1 % | under 1 % | 2 % | 6 % |
| Full package, Chile variant | 1 % | 5 % | 12 % | 21 % |
<!-- /table:restructuring -->

Every year from 2026 to 2056 is in `docs/uncertainty.json`, with real GDP as well.

### The first years look too certain

Between the 10th and the 90th percentile, debt without reform differs by <!-- v:width-2027 -->3<!-- /v --> points of GDP in 2027, <!-- v:width-2028 -->11<!-- /v --> in 2028 and <!-- v:width-2030 -->20<!-- /v --> in 2030. Others find, about five years ahead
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
| Interest rate on new debt | 63 % | 22 % |
| Trend productivity | 25 % | 63 % |
| Drift of other public spending | 58 % | 23 % |
| Recessions | 61 % | 26 % |
| Health and long-term care costs | 56 % | 24 % |
| Ordinary budget surprises | 31 % | 57 % |
| Receipts from thresholds that lag behind pay | 29 % | 55 % |
| Share of planned savings achieved | 32 % | 55 % |
| Growth effect of the pension age | 38 % | 48 % |
| Tax collected on extra GDP | 40 % | 46 % |
<!-- /table:low-to-high -->

- **No single input decides.** The interest rate and the costs that rise year after year (health, other spending) weigh at least as much as growth or the savings achieved.
- **A government does not control the first ones much**, except "other public spending", which is a choice made every year.

### For the spread of the results

Share of the spread of debt explained by each input (squared rank correlation, as a share of the total). It is about debt, not about the chance above. It is a ranking, not an exact split.

**Debt in 2040**

<!-- table:importance-2040 -->
| Package | First | Second | Third | Fourth |
|---|---|---|---|---|
| No reform | Recessions (46 %) | Interest rate on new debt (23 %) | Ordinary budget surprises (20 %) | Trend productivity (6 %) |
| Classic consolidation | Recessions (47 %) | Interest rate on new debt (21 %) | Ordinary budget surprises (21 %) | Trend productivity (6 %) |
| Supply shock | Recessions (47 %) | Ordinary budget surprises (21 %) | Interest rate on new debt (20 %) | Trend productivity (6 %) |
| Lighter package | Recessions (44 %) | Ordinary budget surprises (19 %) | Interest rate on new debt (18 %) | Trend productivity (5 %) |
| Full package | Recessions (47 %) | Ordinary budget surprises (21 %) | Interest rate on new debt (15 %) | Share of planned savings achieved (6 %) |
| Full package, Chile variant | Recessions (40 %) | Interest rate on new debt (24 %) | Ordinary budget surprises (19 %) | Trend productivity (6 %) |
<!-- /table:importance-2040 -->

**Debt in 2056** (a restructuring counts as worse than any debt, and an early one as worse than a late one)

<!-- table:importance-2056 -->
| Package | First | Second | Third | Fourth |
|---|---|---|---|---|
| No reform | Interest rate on new debt (33 %) | Recessions (27 %) | Risk premium slope (13 %) | Ordinary budget surprises (11 %) |
| Classic consolidation | Interest rate on new debt (33 %) | Recessions (26 %) | Ordinary budget surprises (11 %) | Risk premium slope (11 %) |
| Supply shock | Interest rate on new debt (32 %) | Recessions (26 %) | Ordinary budget surprises (11 %) | Trend productivity (11 %) |
| Lighter package | Interest rate on new debt (28 %) | Recessions (24 %) | Trend productivity (11 %) | Ordinary budget surprises (11 %) |
| Full package | Recessions (27 %) | Interest rate on new debt (20 %) | Ordinary budget surprises (13 %) | Trend productivity (12 %) |
| Full package, Chile variant | Interest rate on new debt (31 %) | Recessions (22 %) | Trend productivity (12 %) | Ordinary budget surprises (11 %) |
<!-- /table:importance-2056 -->

**GDP gained in 2040**

<!-- table:importance-gdp -->
| Package | First | Second | Third | Fourth |
|---|---|---|---|---|
| Classic consolidation | Response of hours worked to taxes (70 %) | Growth effect of the pension age (12 %) | Response of jobs to VAT (9 %) | Response of jobs to taxes on work (8 %) |
| Supply shock | Response of jobs to taxes on work (32 %) | Response of hours worked to taxes (26 %) | Growth effect of housing (16 %) | Growth effect of unemployment insurance (11 %) |
| Lighter package | Growth effect of the pension age (28 %) | Response of hours worked to taxes (25 %) | Growth effect of competition in services (20 %) | Response of jobs to taxes on work (14 %) |
| Full package | Growth effect of the pension age (53 %) | Growth effect of housing (12 %) | Growth effect of unemployment insurance (11 %) | Growth effect of skilled immigration (5 %) |
| Full package, Chile variant | Growth effect of the pension age (53 %) | Growth effect of housing (12 %) | Growth effect of unemployment insurance (11 %) | Growth effect of skilled immigration (5 %) |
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
| Lighter package | 1.25 % | 101 % |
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
| **Main result** | 43 % | 94 % | 64 % | 63 % | 107 |
| Every effect drawn on its own | 43 % | 94 % | 64 % | 63 % | 107 |
| The same luck for every reform effect | 44 % | 89 % | 59 % | 58 % | 108 |
<!-- /table:dependence -->

**GDP in 2040 compared with no reform, %**

<!-- table:gdp-dependence -->
| Package | Draws | 5 % | 50 % | 95 % | Chance of a gain |
|---|---|---|---|---|---|
| Classic consolidation | Main result | −0.6 | −0.3 | −0.1 | under 1 % |
| Classic consolidation | Every effect drawn on its own | −0.6 | −0.3 | −0.1 | under 1 % |
| Classic consolidation | The same luck for every reform effect | −0.9 | −0.3 | 0.1 | 8 % |
| Supply shock | Main result | 1.4 | 2.0 | 2.7 | over 99 % |
| Supply shock | Every effect drawn on its own | 1.4 | 2.0 | 2.7 | over 99 % |
| Supply shock | The same luck for every reform effect | 0.6 | 1.7 | 4.0 | over 99 % |
| Lighter package | Main result | 3.6 | 5.0 | 6.6 | over 99 % |
| Lighter package | Every effect drawn on its own | 3.7 | 4.9 | 6.5 | over 99 % |
| Lighter package | The same luck for every reform effect | 2.6 | 4.5 | 8.7 | over 99 % |
| Full package | Main result | 1.5 | 2.5 | 3.5 | over 99 % |
| Full package | Every effect drawn on its own | 1.3 | 2.4 | 3.7 | over 99 % |
| Full package | The same luck for every reform effect | −1.2 | 2.3 | 6.6 | 86 % |
| Full package, Chile variant | Main result | 1.5 | 2.5 | 3.5 | over 99 % |
| Full package, Chile variant | Every effect drawn on its own | 1.3 | 2.4 | 3.7 | over 99 % |
| Full package, Chile variant | The same luck for every reform effect | −1.2 | 2.3 | 6.6 | 86 % |
<!-- /table:gdp-dependence -->

The link hardly changes the public finances, because recessions and interest rates dominate them. It changes the range of growth effects a lot.

### Recessions

- **How often:** 5 in the 56 years from 1970 to 2025 (dating committee of the French economic association, AFSE, 2021), so about 9 % a year and 2.7
  by 2056. Any year from 2027 can be hit.
- **How deep:** one of the five past ones, at random. GDP fell against its trend by 3.0 % in 1992-93, 4.7 % in 2008-09 and 9.0 % in 2020 (our
  calculation on the OECD's output gap), and by 2.8 % in 1980 (against the trend of the five years before, Eurostat). For 1974-75 we found no yearly series and assume 4.7 %.
- **How long:** 70 % of the loss is still there a year later, as elsewhere in the model. In the OECD series it is 69 % on average.
- **Good years.** Since 1985 the OECD's gap has averaged −0.07 %: recessions were made up for by years above trend. The draws do the same. Without
  this, the full package's chance of stabilising debt would fall to <!-- v:if-no_good_years -->25 %<!-- /v -->.
- **Cost:** 0.83 point of deficit for each point of GDP lost. This is what happened in 2009 (4.4 points for 4.7) and in 2020 (6.5 for 9.0), emergency spending included.
- **What good years bring back:** 0.60 point for each point above trend, the model's usual value. **So the cycle is not neutral.** Emergency spending is never
  recovered, and this alone takes about <!-- v:drag -->0.4<!-- /v --> point of GDP a year from the balance. It fits France's record, but it rests on two recessions. With 0.60 both ways, the full
  package's chance is <!-- v:if-cycle_060 -->50 %<!-- /v -->; with 0.83 both ways, <!-- v:if-cycle_083 -->49 %<!-- /v -->. Hence "still one in two".
- **Limit:** the simulated gap varies a little more than the historical one (standard deviation of 2.2 points against 1.6).

### Ordinary budget surprises

The deficit also moves for reasons that have nothing to do with recessions. In 1995-2025, once the cycle is taken out, 80 % of a deviation was still there a year later, and yearly
changes had a standard deviation of 0.68 point of GDP (our calculation on Eurostat and OECD data, leaving out 2009-10 and 2020-21, already counted as recessions). The draws add surprises of that size
from 2027, zero on average. They widen the first years and hardly change the result: <!-- v:if-no_budget_shocks -->46 %<!-- /v --> without them.

### Interest rates

The catalogue's range (3.75 to 4.4 %) describes the rate paid today. The average rate over 30 years is much less certain: since 1986, the 30-year averages of
France's real 10-year rate have a standard deviation of 0.75 point (our calculation on Eurostat; only 11 overlapping windows, so a weak
basis). We use 3 to 5 %. The Commission's own stress test is also 1 point, according to [RISK_PREMIUM](RISK_PREMIUM.md) (not read again). Each draw keeps one rate for 30 years.

## If we change one assumption

**Full package** (1,500 draws for each line after the first)

<!-- table:sensitivity -->
| Full package | Debt stabilised in 2056 | Never restructured | Debt under 115.7 % in 2040 | Deficit 3 % or less in 2040 | Median debt in 2040 |
|---|---|---|---|---|---|
| **Main result** | 43 % | 94 % | 64 % | 63 % | 107 |
| Recessions cost 0.60 a point, as good years bring in | 50 % | 97 % | 72 % | 69 % | 103 |
| Good years bring in 0.83 a point, as recessions cost | 49 % | 96 % | 70 % | 68 % | 104 |
| Education spending falls with the number of pupils, as the Commission expects | 52 % | 96 % | 71 % | 71 % | 103 |
| All the planned savings happen | 64 % | 99 % | 82 % | 80 % | 95 |
| Half of the planned savings happen | 38 % | 93 % | 59 % | 58 % | 110 |
| None of the planned savings happen | 16 % | 82 % | 33 % | 32 % | 126 |
| Growth slows as the COR expects | 37 % | 92 % | 61 % | 62 % | 109 |
| Productivity 0.4, 0.7, 1.0 or 1.3 %, equally likely | 53 % | 95 % | 70 % | 67 % | 103 |
| Rate on new debt from 3.75 to 4.4 % only | 44 % | 96 % | 64 % | 63 % | 107 |
| Rate on new debt one point higher | 23 % | 83 % | 44 % | 41 % | 120 |
| Rates move one for one with trend growth | 43 % | 95 % | 65 % | 63 % | 107 |
| No recessions, no good years | 53 % | 98 % | 78 % | 73 % | 103 |
| Recessions never made up for | 25 % | 87 % | 44 % | 44 % | 120 |
| No ordinary budget surprises | 46 % | 95 % | 66 % | 66 % | 106 |
| A quarter of each recession is never made up | 25 % | 86 % | 55 % | 52 % | 113 |
<!-- /table:sensitivity -->

**Full package, Chile variant**

<!-- table:sensitivity-chile -->
| Full package, Chile variant | Debt stabilised in 2056 | Never restructured | Debt under 115.7 % in 2040 | Deficit 3 % or less in 2040 | Median debt in 2040 |
|---|---|---|---|---|---|
| **Main result** | 39 % | 79 % | 14 % | 34 % | 143 |
| Recessions cost 0.60 a point, as good years bring in | 46 % | 84 % | 16 % | 38 % | 138 |
| Good years bring in 0.83 a point, as recessions cost | 46 % | 82 % | 18 % | 40 % | 138 |
| Education spending falls with the number of pupils, as the Commission expects | 48 % | 83 % | 19 % | 44 % | 138 |
| All the planned savings happen | 59 % | 90 % | 30 % | 55 % | 130 |
| Half of the planned savings happen | 34 % | 76 % | 10 % | 30 % | 147 |
| None of the planned savings happen | 14 % | 50 % | 3 % | 10 % | 166 |
| Growth slows as the COR expects | 31 % | 72 % | 12 % | 33 % | 146 |
| Productivity 0.4, 0.7, 1.0 or 1.3 %, equally likely | 49 % | 83 % | 19 % | 40 % | 137 |
| Rate on new debt from 3.75 to 4.4 % only | 37 % | 81 % | 11 % | 31 % | 142 |
| Rate on new debt one point higher | 17 % | 50 % | 5 % | 15 % | 164 |
| Rates move one for one with trend growth | 38 % | 79 % | 14 % | 34 % | 142 |
| No recessions, no good years | 47 % | 84 % | 13 % | 36 % | 137 |
| Recessions never made up for | 22 % | 60 % | 6 % | 20 % | 159 |
| No ordinary budget surprises | 42 % | 79 % | 12 % | 34 % | 141 |
| A quarter of each recession is never made up | 23 % | 64 % | 10 % | 26 % | 150 |
<!-- /table:sensitivity-chile -->

- **All the savings do not suffice:** the chance is then <!-- v:if-savings_100 -->64 %<!-- /v -->. With none, it is <!-- v:if-savings_0 -->16 %<!-- /v -->.
- **Education: a decision for Patrick.** The Commission expects France to spend less on education as pupils become fewer: 0.5 point of GDP by 2036 (Debt Sustainability Monitor 2025, table for
  France). The path without reform leaves it out. With it, the chance is <!-- v:if-education -->52 %<!-- /v -->. The money is only saved if fewer teachers are paid, which is itself a choice.
- **Growth may be too high in the path without reform.** The model has 1.05 % a year until 2056. The COR's reference case (June 2026, table 1.2), with
  the same productivity of 0.7 %, has 0.8 % in 2034-2044 and 0.3 % in 2045-2055, because the workforce shrinks. The model takes the
  COR's pension costs but not its growth: the two do not match. With the COR's growth, the full package's chance is <!-- v:if-cor_growth -->37 %<!-- /v --> instead of <!-- v:stabilised -->43 %<!-- /v -->. The other way round,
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
| tax thresholds | 0 | 0.04 | 0.07 | point of GDP a year | budget_fr_sim_test, ref.derive.recettes (low: thresholds follow pay; high: all follow prices) |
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

Most of these would lower the chances of reaching the goals, or widen the range. Read <!-- v:stabilised -->43 %<!-- /v --> as "unlikely", not as a measurement.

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
