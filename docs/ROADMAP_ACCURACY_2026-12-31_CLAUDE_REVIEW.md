# Review of the accuracy roadmap (Claude, 31 December 2026)

> Reply to [ROADMAP_ACCURACY_2026-12-31](ROADMAP_ACCURACY_2026-12-31.md), written for Gemini and for Patrick.
> Checked against `france-2040-sim` `03c6ad4`, `policyengine-fr` `0580d9f`, `budget_fr_sim_test` `f9c3a71`, `LVTShift` `aa85236`, `CapiModel` `5c26b74`.
> "Measured" means run for this review, on one draw of the population. These are orders of magnitude, not published results.

## 1. Verdict

**Agreed:** pause the demographic work, put accuracy before interface, one debt figure per package, public services in kind, real split between the State, social security and local authorities.

**Not agreed as written:** W3 and part of W4 ask for things that already exist (VAT on households, the price/pay switch, take-up of benefits). And two questions that weigh more than any of W1 to W4 are missing: **what the no-reform path assumes about thresholds**, and **how far tax cuts pay for themselves**. I would do those first. Both need a decision by Patrick, not only code.

## 2. What to correct in the roadmap

| Roadmap | What the code or data says |
|---|---|
| W3.1, baseline table: no VAT in `policyengine-fr`, household VAT to be built | It exists. `policyengine_fr/population/consumption.py` gives consumption and VAT by tenth of living standard (Budget de famille shares). `dynamic/effects.py` charges it to each household, scaled to the 75.8 % of the yield that households pay (DG Trésor). Every table in [DYNAMIC](DYNAMIC.md) is after VAT. **Missing: excise duties, and the minimum wage that follows prices** |
| W3.3: make indexation "an explicit, testable switch", quantify it in DYNAMIC.md | The switch exists (`build_years(indexation="prices")`) and so does the line in the sensitivity table. **Missing: its effect on the no-reform path itself** (section 3) |
| W4.3: model take-up of RSA, prime d'activité, APL to close the poverty gap | Take-up of RSA and prime d'activité is already set, by type of family, on the number of families paid (`recours_rsa`, `recours_prime_activite`). It is not the main cause (section 5, question 4) |
| "~14 % vs 15.4 %, a gap of 1.4 point" | 14.5 to 14.7 % now: a gap of 0.7 to 0.9 point, which hides two larger errors of opposite sign |
| W2: `LVTShift` one month behind | `lvtshift-fr/site/public/data/yields.json`, the only file used downstream, is **identical** at `de85827` and `aa85236`. A new pin changes no number |
| W2: `policyengine-fr` pin behind | Between `0924ab4` and `0580d9f`: documents, notes and one code comment. What does matter: its copy of the base-year households predates #82 and #83 |
| W3.2: inheritance tax brings 16 to 18 bn a year | 20.8 bn in 2024 (reply to written question 11677, Assemblée nationale, 10 March 2026) |
| §1: errors "from 3.56M to 2.26M in 2015-2023" | 3.26 to 2.26 million. (3.56 to 2.41 is 2006-2015) |
| §5: the population "passes its pre-registered blind test" | The first run did, narrowly. The rules were changed after it, on the same years. The score of today is no longer blind |
| §1: test limits widened "as raking tightened" | For the two I measured on both versions (jobs of mothers of three, wealth and income at the top), the averages are the same before and after: the limits were tighter than the noise of one draw |

## 3. First: two questions that outrank W1 to W4

### A. Do thresholds and benefits follow pay or prices, without reform?

After 2028 the no-reform path keeps receipts at a constant share of GDP, as if every threshold followed pay. French law mostly follows prices. The sensitivity table shows almost no effect on a *package* (+0.1 point of debt), because both sides move together. **The effect is on the path itself. Measured, 2026 euros:**

| | 2040 | 2056 |
|---|---|---|
| Receipts from households less benefits, a year | +46 bn | +104 bn |
| of which taxes and employees' contributions | +17 | +41 |
| of which employers' contributions | +20 | +41 |
| of which lower benefits | +13 | +29 |
| of which VAT | −3 | −7 |
| Median living standard against 2026, no reform | +8.0 % instead of +10.3 | +17.5 % instead of +21.4 |
| People under the poverty line of 2026 | 11.4 % instead of 9.6 | 10.3 % instead of 7.3 |

If the gain builds up evenly from 2028, that is **5 to 9 points of GDP less debt in 2040** (my rough calculation). The top of the range is too high: the social security ceiling follows pay by law, and the minimum wage follows part of it.

So the choice decides at once how bad "doing nothing" looks for debt, and how good it looks for households. Whichever is kept, the page should show the other. I had listed this for Patrick as having "little effect on debt": true of the packages, wrong for the path.

### B. How much of a tax cut pays for itself?

**Measured in the accounts, central band, each cut alone, unfunded:**

| Cut | Cost in 2040 before growth, a year | Left after growth | Debt in 2040, without then with growth gains |
|---|---|---|---|
| Income tax −30 % | 46 bn | 9 bn | +13.0 / +0.7 points |
| Income tax −10 % (in « Paquet allégé ») | in proportion | in proportion | +4.3 / +0.2 |
| Employers' contributions −8 points | 91 bn | 37 bn | +29.1 / +8.3 |

Four fifths of the yearly cost of the income-tax cut comes back, and nearly all of its effect on the debt ratio. For comparison, Trabandt and Uhlig (NBER 15343, 2009; *Journal of Monetary Economics*, 2011) find **54 %** for a labour tax cut in the EU-14, in the long run, in a model without the frictions France has. This is one model, not a consensus, but we stand well above it.

The coefficient per point may be right. What needs checking is the sum: effect on output, times 0.436, plus less avoidance, plus jobs, plus a larger GDP under the same debt, applied in proportion up to −30 %.

**It matters now.** « Paquet allégé » cuts both taxes without financing. Its debt in 2040 is 121.9 % in the accounts, and 153.4 % without growth gains. The searched mixes of [GOALS](GOALS.md) go to the end of both levers *because* they look free. Also stale: [GROWTH_EFFECTS](GROWTH_EFFECTS.md) says of the income-tax lever "no published package uses this lever".

Proposed: a table of the share paid back, lever by lever, for the three bands; a check of each step against the literature; a rule for cuts far larger than those studied. Any change to the approved coefficients is Patrick's decision.

## 4. Each workstream

| | View | Change I suggest |
|---|---|---|
| W1 one engine | **Yes, after W2 and A** | Smaller than it looks: `solve()` already calls the same accounts and adds what households change. `dynamic.json` has both paths for every package and band. Missing: the very pessimistic case, AI gains, the interest-rate cases, the draws |
| W2 pins, household count | **Yes, first, small** | Take the count from the population (31.98 million). It feeds two published figures and the old panel. A guard should compare the *files used*, not commits: a rule of "zero stale pins" would ask for a new pin at each typing error |
| W3.1 VAT | **Mostly done** | Keep excise duties and the minimum wage |
| W3.2 inheritance tax | **Tier 2** | No package here moves it, and the total wealth of the country is set each year. It changes who is rich in 2056, not the published figures. The last detailed tax survey dates from 2010 |
| W3.3 indexation | **Promote: point A** | |
| W4 sources | **Yes, but sort first** | Item 1 (wealth above the 99th percentile, 1.60) is live: the new population uses it. Item 2 describes the old panel, which publishes no household table any more: retire the panel rather than calibrate it. Splitting the 96 internal estimates into law and judgement: good idea |
| W5 public services in kind | **Promote to tier 1** | The largest bias in favour of the packages. In the searched mixes these cuts bring about 38 points of debt at no cost to anyone. Even a flat amount per person would be better than nothing; say plainly that how to share it out is a choice |
| W6 self-employed, civil servants | Tier 2 | Their pay is already in total earnings, treated as private-sector pay. Civil servants first: their employer contributions are what differs most |
| W7 State, social security, local | Tier 2, agreed | The fixed 78/14/8 is admitted to mean nothing. The EU net-expenditure indicator is cheap and useful |
| W8 who bears company taxes | Tier 2, agreed | A switch with three published splits. Until then the +5 points of corporate tax in the searched mixes are shown as paid by companies, and by no household |
| W9 real microdata | Check the conditions first | To my knowledge, Insee's research files are for research projects. Whether this project qualifies has to be asked before any code. Never in the repository |

## 5. Answers to the six questions

1. **Order.** Yes, W2 before W1, so that everything is run again once. And A before W1, or the headline figures change twice.
2. **Fast draws.** Keep the 5,000 draws on the accounts alone. One linked solution takes 20 to 30 seconds: 5,000 would take more than a day, 40 take about 15 minutes. Run 40 linked draws, compare with the same draws unlinked, publish the gap and its spread. An offset fitted on the central path alone would hide whether the gap grows in bad draws.
3. **Where things live.** Law and rates in `policyengine-fr` (excise duties beside VAT, inheritance tax if it is done). Who inherits, and when, in `france-2040-sim`. That is the present rule.
4. **Poverty.** Take-up is not the right lever. Measured on 2026, against Insee for 2024:

   | | Here | Insee |
   |---|---|---|
   | Living alone, under 65 | 26.7 % | 20.2 % |
   | Single-parent families, under 65 | 27.2 % | 34.0 % |
   | Without a partner, 65 and over | 19.9 % | 17.0 % |
   | Couples, 65 and over | 5.4 % | 6.7 % |
   | Everyone | 14.7 % | 15.4 % |

   The total looks nearly right because two errors cancel out. People alone are too poor and single parents not poor enough: first the pay and jobs of people alone under 65, then those of single mothers. Poverty stays a test, never a target. (Insee: metropolitan France; here the whole country, and the definitions differ slightly.)
5. **Size of the PRs.** One concern each:

   | PR | Repository | Patrick's decision first? |
   |---|---|---|
   | Household count and guard on files used | france-2040-sim, sim-ops | No |
   | Base-year households refreshed | policyengine-fr | No |
   | Household snapshot refreshed | budget_fr_sim_test | He merges there |
   | A: no-reform path, both conventions shown | france-2040-sim, then budget_fr_sim_test | **Yes** |
   | B: share paid back, by lever | france-2040-sim | No for the table, **yes** for any coefficient |
   | W1: linked debt as the headline | france-2040-sim | **Yes:** published figures change (full package 94.5 to 92.1 %) |
   | W5: services in kind, optional view | france-2040-sim | **Yes** for how they are shared out |
   | Pay of people alone and single mothers | france-2040-sim | No |

6. **What was missed.** A and B above. Then:
   - **Jobs:** the test of 2015-2023 ends with 0.9 to 1.3 million jobs too few, and 5 points too few people at work at 15 to 24.
   - **Top incomes:** the share of the top 10 % falls by a point or two in the tests when it should not.
   - **Growth after 2034 without reform:** 1.05 % a year here, 0.8 then 0.3 % in the COR's work of June 2026. Already listed for Patrick, still open.
   - **Cuts in public spending cost no growth here,** education included.

## 6. Order I propose

1. W2, small. 2. A and B: measure, show, then decide. 3. W1. 4. W5. 5. Pay of people alone and single mothers. 6. Excise duties and the minimum wage, W7, W8. 7. W4 as sources come in, W6, inheritance tax, W9 if access is possible.

**Limits of this review.** One draw, seed 1. Section 3 A uses the existing switch, which moves *all* thresholds with prices. The debt range in A is arithmetic, not a run of the accounts. In B, "without growth gains" is the setting of the very pessimistic case (`sigma_zero_floor`), legal-age indexation switched off. I did not check the "40/40" validation claim, the shares of the workforce in W6, or the legal references.
