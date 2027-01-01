# Growth effects of the reforms

*Set on 2026-12-23 at Patrick's request: corporate tax at 0.10 with 0.04 and 0.20 as options, the missing cost
of tax rises, sources for housing, energy and immigration. Code: `macro/growth_effects.py`; values:
`GROWTH_EFFECT_RANGES` in `parameters.py`, all in the catalogue shown on the Atlas.*

## What changed

| | Before | Now |
|---|---|---|
| Values | Fixed in the code, not catalogued, no derivation | Low, central and high value for each lever, catalogued |
| VAT, CSG and income-tax rises | No growth cost | Lower GDP, also when VAT or CSG pays for a tax cut |
| Rise of employer contributions or corporate tax | No growth cost | Costs as much as a cut brings |
| Bands | One multiplier for all effects: 0.65, 1, 1.35 | Prudent: low gains, high costs. Ambitious: the opposite |
| Former "prudent floor" | No growth effect at all | Renamed **very pessimistic case**: no gains, and the cost of tax rises at its high value |

The very pessimistic case also has no AI gain and half of the assumed savings. All of this going wrong together is
unlikely: it is a stress test, not a cautious forecast.

## Values

% of GDP, once the reform is fully in place (8 years; 16 for the corporate tax). The generated table is in
[METHODOLOGIE](METHODOLOGIE.md#34-la-croissance).

| Lever | Low / central / high | Before | Where it comes from |
|---|---|---|---|
| Employer contributions, per point | 0.11 / 0.18 / 0.29 | 0.22 | `budget_fr_sim_test`, `docs/sigma-fiscal.md`: labour-supply elasticity 0.25 (0.15–0.40), Elminejad et al. (2023) |
| CSG, per point | 0.20 / 0.34 / 0.54 | 0, then 0.24 | Same method. Since 2026-12-25 it counts the full point a worker loses (see below) |
| Standard VAT rate, per point | 0.07 / 0.12 / 0.19 | 0 | Same method |
| Income tax, per % of the schedule | 0.015 / 0.038 / 0.069 | 0 | Same engine, response by tax bracket. The lighter package (« Paquet allégé ») uses it: −10 % |
| Corporate and production taxes, per point | 0.04 / **0.10** / 0.20 | 0.20 | [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md). Production taxes alone: 0.02–0.19 |
| Unemployment insurance, per % | 0.017 / 0.032 / 0.049 | 0.03 | Banque de France, Bulletin 264/1 (2026), converted by the same engine |
| Legal age, per year | 0.30 / 0.50 / 0.70 | 0.38 | DG Trésor simulations for the COR (March 2026), 64 to 65: +0.5 % after 5 years, +0.7 % after 18 |
| Minimum-wage relief redesign | 0.03 / 0.10 / 0.20 | 0.10 | Bozio-Wasmer (2024), decision of 2026-12-22, unchanged |
| **Housing: 100,000 more starts a year** | 0.05 / 0.08 / 0.60 | 0.65, then 0.40 | Assumption, see below |
| **Energy and industrial permits, AI excluded** | 0 / 0.10 / 0.30 | 0.45 | Assumption, see below |
| **Skilled immigration** | 0 / 0.20 / 0.45 | 0.30 | Assumption, see below |
| **Competition in services** (28 December 2026) | 0.2 / 0.5 / 1.3 | none | OECD survey of France, 2026; [GROWTH_REFORMS_REVIEW](GROWTH_REFORMS_REVIEW.md) |
| **Work of the under-25s**, reached in 2040 (28 December 2026) | 0 / 0.4 / 1.0 | none | A judgement, same review. Costs 7 Md€ a year, jobs or not |

### CSG: the full point a worker loses

About 30 % of the CSG comes from pensioners and capital. Until 2026-12-25 the effect on hours worked was reduced by that share. But someone who
works loses the whole point on their own pay, whoever else pays the tax, so the reduction does not belong there. It stays in the effect on
jobs, which starts from total receipts. Checked by hand:

| Step | Calculation | Result |
|---|---|---|
| Net pay lost for one more point | 98.25 % × (6.8 / 9.2 × 0.70 + 2.4 / 9.2) / 0.57 | 1.34 % |
| Hours worked | 1.34 % × elasticity 0.25 | −0.34 % of GDP (was −0.24) |
| Jobs (next section, unchanged) | | −0.16 % |
| **Total** | | **−0.50 %** (was −0.40) |

DG Trésor's Mésange model gives −0.45 % after 10 years and −0.50 % in the long run. Source: `budget_fr_sim_test`, `docs/sigma-fiscal.md`,
section 11.

**The main counter-argument.** Income tax keeps a similar reduction (68.9 %). It is no more justified in itself, but elasticities for hours alone
(0.15 to 0.18 instead of 0.25), used without the reduction, would give about the same income-tax value. The same argument applied to the CSG would give
0.20 to 0.24, close to the old value. It is set aside for now because employer contributions and VAT also use 0.25 in full: a lower
elasticity should be decided for all taxes on labour together.

**What it changes in the results.** The full package's 2056 debt goes from 75 to 77 % of GDP, and some crisis dates come one or two years earlier. One
verdict changes: in the very pessimistic case against the government's own path, the package no longer stabilises debt (deficit of 3.0 % in 2056, but debt
still rises by 0.9 point in five years, for a limit of 0.5).

### Jobs that depend on taxes on labour

*Added on 2026-12-24. Same values as `budget_fr_sim_test`, where Patrick chose them on 2026-12-23. The values above are about
hours worked; these are about how many people have a job. The two add up.*

| Lever | Low / central / high, % of GDP | Unit |
|---|---|---|
| Employer contributions | 0.06 / 0.12 / 0.25 | per point |
| CSG | 0.08 / 0.16 / 0.32 | per point |
| Standard VAT rate | 0 / 0 / 0.08 | per point |
| Income tax | 0.006 / 0.012 / 0.024 | per % of the schedule |

- **Source.** Bassanini and Duval (OECD, 2006): one more point of tax wedge raises lasting unemployment by 0.28 point.
- **Not sourced:** the range (half and double), and the output of the people concerned (85 % of the average). Both are choices of
  `budget_fr_sim_test`.
- **Benefits.** Each job created also saves unemployment benefits, net of the tax they pay: 0.13 % of GDP for each 1 % of GDP
  gained through jobs. The model books the saving in the budget.
- **VAT has no central effect**, because the OECD's wedge leaves out taxes on consumption. The high value assumes, without a source, that 30 %
  of a rise falls on wages. It matters in the very pessimistic case: without it, the full package's 2056 debt would be about 10 points lower.
- **Unemployment insurance and the legal age are not in this table:** their values above are already jobs effects.
- **Timing.** The levers reach full effect in 8 years, like the others. The CSG that finances the Chile transition is
  slower: two thirds of the effect after 10 years.

### The three weakest values

Patrick decided all three on 2026-12-24: housing with a new unit and value, energy and immigration unchanged.

**Housing (0.08 for 100,000 more homes started each year).** Full intensity now stands for a number of homes: 100,000
more starts a year, in areas where housing is scarce. France starts about 320,000 a year (410,300 in 2019, 279,700 in 2025). The
supply shock sets the lever at 0.75, so 75,000 homes and +0.06 %.

The value is the one chosen for `budget_fr_sim_test` (item 13 of the December 2026 decisions, not yet in its engine; internal
research note R3). It counts one channel: people who move closer to better-paid jobs. For 100,000 more starts a year, over 13 years:

| Step | Low | Middle | High |
|---|---|---|---|
| Extra homes | 1.3 M | 1.3 M | 1.3 M |
| Workers per home (assumption) | 0.6 | 0.8 | 1.0 |
| Share who come from another area (assumption, no source) | 25 % | 50 % | 75 % |
| Workers who move, as a share of 29.5 M jobs | 0.66 % | 1.76 % | 3.31 % |
| Productivity gain per unit of log city size (Combes et al. 2012 find 0.02 to 0.10; lower part used) | 0.02 | 0.03 | 0.05 |
| × size gap between the two areas, ln(13 M / 0.35 M) = 3.61 (assumption) | 7.2 % | 10.8 % | 18.1 % |
| Effect on GDP | **0.05 %** | 0.19 % | **0.60 %** |

The central value is **0.08 %**, not 0.19 %, for two reasons. The calculation leaves out congestion costs, which are about as
large as the gains (Combes, Duranton and Gobillon 2019). And 0.19 % is about five times the corrected US estimate (Greaney 2026). It
is a judgement, near the bottom of the range.

It replaces 0.40 %, taken from the UK Office for Budget Responsibility's view of the English planning reform. That figure had no
equivalent in homes for France: at 0.08 % per 100,000, it would take 500,000 more a year. The OBR also says that about two thirds of its
first estimate (+0.2 % by 2029-30) comes from higher productivity in construction, not from the homes themselves (article below).

Limits:
- **Rents of the new homes are not counted.** They could raise GDP by roughly 0.3 % for a million homes: 310 Md€ of rents a year for
  about 31 million main homes is 10,000 € each, so 10 Md€. This is our estimate; no study found, and lower rents would offset part
  of it. They would bring in little tax, because most are rents that owners "pay" themselves.
- **Timing: this model is early.** Reforms here reach full effect in 2034, after 8 years. The note spreads this one over 15 years, with
  two years of waiting: 38 % in 2034 and 85 % in 2040. The error is small: the whole housing effect is worth 0.4 point of
  2040 debt.

**Energy and industrial permits (0.10).** We found no study that measures such a reform. The former 0.45 cited an IMF
paper (WP/25/67, "AI and Productivity in Europe") about AI, whose gains the model counts separately: it was
probably counted twice. Two landmarks:
- La Fabrique de l'industrie (2023): *doubling* the electricity price cuts French industrial turnover by 9.7 Md€. In
  proportion, a 10 % price cut adds 0.03 % of GDP in turnover, so about 0.01 % in value added if that is a third of it.
- The IMF (WP/25/104) credits **all** business-regulation reforms together, land planning included, with at most 0.7 % of GDP in
  advanced EU economies. With housing, our central total is 0.18 %. In the ambitious band the two add up to 0.9 %, above
  that ceiling: read that band as optimistic.

**Skilled immigration (0.20).** The lever keeps the number of arrivals fixed and shifts them towards skilled jobs. Two
studies disagree:
- Basso, Mathur and Peri (2026), EU-14-plus countries: skilled arrivals equal to 1 % of adults go with 1.5 % more GDP
  per worker (significant at 10 % only). If 20,000 arrivals a year become skilled for 8 years, that is 0.3 % of adults,
  so +0.45 % of GDP: our high value. **The 20,000 is our assumption**; 51,190 first permits were issued for work in 2025.
- Jaumotte et al. (IMF 2016): migrants raise GDP per person, but skilled and low-skilled migrants do so equally. A shift
  at a fixed total then brings nothing: our low value.

## Worked example: full package

Central band. % of GDP, once every effect is complete. In 2040 only the corporate tax is not: 80 % of its +0.20 is there, so the total
is +2.22 that year.

| Effect | Calculation | Result |
|---|---|---|
| Employer contributions | 3.5 points × 0.18 | +0.63 |
| Relief redesign | full intensity × 0.10 | +0.10 |
| Unemployment insurance | 15 % × 0.032 | +0.48 |
| Legal age | 2.5 years × 0.50 | +1.25 |
| Housing, corporate, energy, immigration | 0.08 + 2 × 0.10 + 0.10 + 0.75 × 0.20 | +0.53 |
| VAT | (3 points + 0.36 to finance the relief) × −0.12 | −0.40 |
| CSG | 1.5 points × −0.34 | −0.51 |
| **Hours worked and investment** | | **+2.08** (+4.00 before 2026-12-23) |
| Jobs, employer contributions | 3.5 points × 0.12 | +0.42 |
| Jobs, CSG | 1.5 points × −0.16 | −0.24 |
| **Total** | | **+2.26** |

The 0.18 % of GDP gained through jobs also saves 0.18 × 0.13 = 0.02 % of GDP in unemployment benefits.

| Band | Gains | Costs | Jobs | Total |
|---|---|---|---|---|
| Prudent | +1.55 | −1.45 | −0.54 | −0.44 |
| Central | +2.99 | −0.91 | +0.18 | +2.26 |
| Ambitious | +5.34 | −0.54 | +0.76 | +5.56 |
| Very pessimistic case | 0 | −1.45 | −0.75 | −2.20 |

**In the prudent band the package no longer raises GDP.** Jobs count for less when contributions are cut (low value) than when
CSG and VAT rise (high value).

## Effect on the results

Commission reference, borrowing, central band unless stated. This is the effect of this change alone, on 2026-12-23: before = after
the correction of benefit savings the same day. VAT and CSG have been counted net since 2026-12-24, which adds about 2 points to the 2040 debt
([TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md)), and the housing value was still 0.40 (see the next table).

| | Before | After |
|---|---|---|
| Full package, 2040 debt | 63.7 % | 71.1 % |
| Full package, 2056 | stabilised, debt repaid | stabilised, 4.2 % |
| Full package without any assumed savings, 2056 | 70.2 %, stabilised | 88.9 %, stabilised |
| Full package, very pessimistic case, 2056 | 109.7 %, not stabilised | 131.8 %, not stabilised |
| Share of the savings needed there to stabilise debt | about 56 % | about 74 % |
| Chile variant, 2056 | 49.5 %, stabilised | 68.8 %, **not stabilised** (debt rises again, by 1.4 point in five years) |

**Housing alone, on 2026-12-24** (0.40 to 0.08, balance / debt, % of GDP; before the Équinoxe 2025 savings went from 20.5 to 17.7 Md€ the
same day, which adds about 0.5 point to the 2040 debt):

| | Before | After |
|---|---|---|
| Full package, 2040 debt | 72.8 % | 74.5 % |
| Full package, 2056 | +3.2 / 8.2, stabilised | +3.0 / 11.9, stabilised |
| Full package, prudent band, 2056 | +0.5 / 50.5, stabilised | +0.4 / 51.8, stabilised |
| Chile variant, 2056 | −3.1 / 73.3, not stabilised | −3.3 / 77.8, not stabilised |
| Supply shock, ambitious band, 2056 | −2.97 / 102.3, stabilised | **−3.06 / 103.5, not stabilised** |

Only the last line changes conclusion, and by little: debt still falls (104.3 % in 2051), but the deficit misses the 3 % limit by
0.06 point. The top of the range causes it (0.60 instead of 0.70), not the central value. The very pessimistic case does not
move: it counts no growth gain.

**Jobs effect alone, on 2026-12-24** (balance / debt, % of GDP):

| | Before | After |
|---|---|---|
| Full package, 2040 debt | 75.0 % | 73.8 % |
| Full package, 2056 | +2.9 / 13.4, stabilised | +3.1 / 10.7, stabilised |
| Full package, prudent band, 2056 debt | 53.3 %, stabilised | 62.3 %, stabilised |
| Full package, very pessimistic case, 2056 debt | 140.2 %, not stabilised | 159.8 %, not stabilised |
| Share of the savings needed there to stabilise debt | about 80 % | about 95 % |
| Chile variant, 2056 | −3.3 / 76.9, not stabilised | −3.1 / 73.7, not stabilised |
| Supply shock, ambitious band, 2056 | −3.06 / 103.5, not stabilised | **−2.17 / 89.8, stabilised** |

The last line changes conclusion again, this time clearly.

Corporate tax alone, full package, 2040 debt (model of 31 December; about half a point more since): 89.1 % with 0.04, 88.8 % with 0.10, 88.2 % with 0.20 (80 % of the effect is there in 2040). No option
changes a conclusion.

## Choices and limits

- **Income tax: avoidance is 10 % of the yield (range 3 to 20 %), the same in `budget_fr_sim_test`.** Confirmed by Patrick on 24 December 2026, after a
  review of the studies: [INCOME_TAX_RESPONSE](INCOME_TAX_RESPONSE.md). It was 20 % until 23 December, by confusion with the share of avoided tax that
  other taxes recover, then 11 %. The lighter package uses this lever.
- **The tax that finances the Chile transition** has the same coefficients, but its cost follows its rate year by year
  (`macro/tax_financing.py`) and has its own line in the Atlas. It also takes the high value in the prudent band and the very pessimistic case.
- **Tax rises assumed to cost no growth:** the land tax (26.6 Md€ in the full package: the supply of land is fixed) and the
  end of the 10 % pension allowance (1.9 Md€ on top of the cap in the 2027 budget law: it falls on people who mostly no longer work). So even the very
  pessimistic case leaves out about 28 Md€ of rises.
- **Not counted:** any growth effect of the flat tax on capital income, spending cuts (education and health included) or
  employment protection. Employment protection only acts through AI capture.
- **Jobs and hours may overlap a little.** Both start from what a worker keeps after tax. `budget_fr_sim_test` adds them too.
- Effects add up; interactions between reforms are ignored. All reach full strength after 8 years, except the corporate tax (16 years since 2026-12-24).

## Sources

- Housing: `budget_fr_sim_test`, research note R3 (December 2026), which cites Combes et al. (2012, IZA DP 6502), Combes, Duranton and
  Gobillon (2019) and Greaney (2026, AEJ: Macroeconomics); not read again here. Housing starts: SDES.
- Rents: [Insee](https://www.insee.fr/fr/statistiques/8612568), housing accounts, 2024.
- OBR, March 2025, planning reforms (former value): press releases, and the OBR's own [article](https://articles.obr.uk/the-supply-side-impact-of-planning-reforms-land-value-uplift-and-construction-sector-productivity/index.html).
- [IMF WP/25/104](https://www.imf.org/en/publications/wp/issues/2025/05/28/europes-national-level-structural-reform-priorities-567269), Budina et al. (2025): read in the IMF's own summary of the paper.
- [IMF WP/25/67](https://www.imf.org/en/publications/wp/issues/2025/04/04/ai-and-productivity-in-europe-565924), Misch et al. (2025).
- Basso, Mathur and Peri (2026), NBER WP 35523 and Banca d'Italia; Jaumotte, Koloskova and Saxena (2016), IMF: relevant sections read.
- La Fabrique de l'industrie (2023), jobs threatened by the energy crisis: relevant sections read.
- First permits in 2025: Interior Ministry, January 2026.
