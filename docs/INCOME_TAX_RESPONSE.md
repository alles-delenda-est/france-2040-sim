# How much of a French income-tax change is lost to behaviour?

**Status: decided by Patrick on 24 December 2026. Both simulators now use 10 %** (`budget_fr_sim_test` `#92`; read here from the shared file). The two
errors of `policyengine-fr` (section 6, points 1 and 2) are corrected in its `#67`. "Today" below means before the change.

## The decision in short

- **10 % of a change in income tax is lost to avoidance, in both simulators** (range 3 to 20 %). Before: 11 % here; in the budget
  simulator, 24 to 25 % with the microsimulation and 7 to 14 % without it.
- **France's high starting rate matters mostly at the top.** At the 45 % rate, about 56 % of an extra euro already goes in taxes paid by the
  employee, and about 65 % with employer contributions. That is close to the point where a higher rate brings in nothing more.
- **So the 10 % is only for a change of all rates together.** For the 45 % bracket alone, count about 35 % for avoidance (10 to 60 %). With the
  lost activity, one more point there brings in almost nothing.
- **Avoidance is not the main uncertainty.** Of 10 Md€ of extra tax, it takes about 1 Md€; lost growth and jobs take about 7. Net gain: about
  2 Md€, between −5 and +7.

This is the report of an independent review asked for by Patrick. Its two main findings on the microsimulation (section 6, points 1 and 2) were
checked a second time in the code, and its main sums redone by hand. The studies were not read a second time.

Review of 24 December 2026. The lever studied raises or cuts every rate of the income-tax (IR) schedule by the same percentage. "Static" means before any reaction. Amounts are per year, long run, at 2025 GDP (2,991 bn €).

Each source is marked **[read]** (I read the relevant parts of the document), **[abstract]** (abstract, summary or search result only) or **[memory]**.

## 1. Answer

**Use 10 % as the avoidance share in both simulators, with a range of 3 % to 20 %.** This share is net of what other taxes recover, and it comes on top of the growth and jobs effects.

- **France 2040's 11 % is fine as a number.** Nothing is gained by changing it to 10 %, because the evidence cannot tell the two apart. Its derivation should be rewritten (section 6).
- **The budget simulator's 24–25 % with the microsimulation on is too high.** Two corrections bring it to about 14 % (section 6).
- **The growth effect should stay at 0.038 % of GDP per +1 %, and jobs at 0.012 %.** One factor behind 0.038 is wrong, but another choice offsets it.
- **The share must not be reused for a rise on the 45 % bracket alone.** There, avoidance alone takes about 35 % (range 10–60 %), and the total loss is close to 100 %.

Confidence:

| Statement | Confidence |
|---|---|
| 24 % is too high for a proportional change | Fairly high |
| The share lies between 3 % and 20 % | Medium to high |
| The centre is 10 % rather than 6 % or 14 % | Low: it rests on my reading of elasticities by bracket |
| A rise on the 45 % bracket alone raises little | Medium to high |
| The sign of that yield | Unknown |

The avoidance share is not the main uncertainty. The growth and jobs effects take about 7.0 bn out of 10 bn, and avoidance takes about 1 bn.

## 2. Where France starts

Share of one extra euro taken, 2026 rates, single person, no low-wage relief. "Paid by the employee" counts IR, CSG/CRDS, the high-income surcharge (CEHR) and employee contributions. "Full" adds employer contributions and divides by labour cost.

| Bracket (example gross pay) | IR | CSG/CRDS | CEHR | Employee contrib. | Employer contrib. | Paid by the employee | Full wedge | Full, if contributions that give rights are worth their cost |
|---|---|---|---|---|---|---|---|---|
| 11 % (25,000 €) | 8.1 | 9.5 | 0 | 11.3 | 44.2 | 29 % | 51 % | 33 % |
| 30 % (45,000 €) | 22.1 | 9.5 | 0 | 11.3 | 44.2 | 43 % | 61 % | 43 % |
| 41 % (120,000 €) | 30.6 | 9.5 | 0 | 10.3 | 44.4 | 50 % | 66 % | 51 % |
| 45 % (240,000 €) | 37.3 | 9.7 | 0 | 10.3 | 40.2 | 57 % | 70 % | 57 % |
| 45 % (500,000 €) | 41.8 | 9.7 | 3 | 0.4 | 25.4 | 55 % | 64 % | 64 % |
| 45 % (900,000 €) | 41.8 | 9.7 | 4 | 0.4 | 25.4 | 56 % | 65 % | 65 % |

How to read it:

- Above eight social-security ceilings (384,480 €), employer contributions of about 25 % give no rights, so they are a pure tax.
- Below that level, part of the contributions buys pension and unemployment rights. The last column values those rights at full cost, which is the most favourable case.
- VAT adds 3 to 5 points to the full wedge (at an 11 % average rate, my assumption).
- Low-wage relief is left out. Its withdrawal raises the employer wedge at the bottom of the scale.

Other incomes:

- **Pensions:** about 18 / 35 / 48 / 54 % at the 11 / 30 / 41 / 45 % rates (CSG and similar at 9.1 %, of which 5.9 % deductible **[memory]**; CEHR in the last figure).
- **Dividends:** flat tax of 31.4 % in 2026 (12.8 % IR and 18.6 % social levies, [Service Public](https://entreprendre.service-public.gouv.fr/actualites/A18796), checked on 1 January 2027). With 25 % corporate tax first, 49 %; with the CEHR, 51.5 %. This lever does not touch the flat tax.
- **Self-employed:** I did not compute a wedge, because I did not check the reformed contribution base.
- **CDHR (20 % minimum tax on high incomes):** for those who pay it, a higher IR is partly offset by a lower CDHR. It covers about 14,000 households and 0.62 bn €, so the effect on a proportional change is small.

**Concentration** (DGFiP, 2025 incomes **[read]**):

- The top 10 % pay 73 % of net IR.
- The top 1 % pay 24.5 bn of the 101.7 bn schedule tax, that is 24 %. They also pay 6.0 of the 8.4 bn taxed outside the schedule.
- So about three quarters of a proportional rise falls outside the top 1 %. This is the main reason the avoidance share is moderate.

## 3. What the high starting rate does

The share of static yield lost is: elasticity × Pareto parameter × τ/(1 − τ). The last term is the amplifier. It counts how many euros of tax disappear when one euro of take-home pay's worth of income disappears.

Budget simulator's own weights for a proportional change, with the elasticities I recommend for avoidance only:

| Bracket | τ/(1 − τ) | Weight per unit of elasticity | Avoidance elasticity: low / central / high | Contribution, central |
|---|---|---|---|---|
| 11 % | 0.25 | 0.140 | 0 / 0.01 / 0.05 | 0.001 |
| 30 % | 0.60 | 0.925 | 0 / 0.04 / 0.10 | 0.037 |
| 41 % | 0.92 | 0.299 | 0.05 / 0.12 / 0.25 | 0.036 |
| 45 % | 1.21 | 0.131 | 0.10 / 0.20 / 0.35 | 0.026 |
| **Total before recovery** | | | **0.03 / 0.10 / 0.22** | **0.101** |
| **After 20 % recovered** | | | **0.02 / 0.08 / 0.18** | **0.080** |

- Running the same elasticities through the household microsimulation gives 0.13 for +10 % and 0.11 for −10 % before recovery, so 0.10 and 0.08 after. My central 0.10 is the rounded top of these results.
- **The 41 and 45 % brackets produce 62 % of avoidance, with about 30 % of the tax.**
- The avoidance elasticities are my judgement. At 41 %, I take the French 0.31 for the top decile minus about 0.2 of real activity. At 45 %, I take 0.31 to 0.50 minus 0.15 to 0.20. At 11 and 30 %, I take values near the 0.02 found for the whole population.

**Revenue-maximising top wedge**, 1/(1 + a·e), for a total elasticity e:

| Pareto a | e = 0.20 | 0.31 | 0.35 | 0.50 |
|---|---|---|---|---|
| 2.0 | 71 % | 62 % | 59 % | 50 % |
| 2.25 | 69 % | 59 % | 56 % | 47 % |

The current top wedge is 55–56 % on the employee's side and 64–65 % with employer contributions. **France is therefore close to the revenue peak at the top, on one side or the other depending on the elasticity.** Cabannes, Houdré and Landais compute 61 % for e = 0.31, 76 % for 0.15 and 51 % for 0.45, on the 2004 base **[read]**.

**Is the elasticity itself higher at a high starting rate?** I found no clean estimate for this. Three things matter more than the rate:

- **Ways to avoid.** "ETI is considerably larger in tax systems with more deduction possibilities" (Neisser **[read]**).
- **Size of the reform.** Elasticities are "larger when estimated from large tax reform episodes than from small" ones (Kleven and Schultz, Denmark **[read in part]**).
- **Type of income.** Capital responds two to three times more than labour in the same study.

So I let the starting rate act through τ/(1 − τ), and I do not raise the elasticity a second time.

## 4. Evidence

### Size of the total response

| Source | Result | Status |
|---|---|---|
| Cabannes, Houdré, Landais 2014 (France, 1997–2004) | About 0.02 overall; "elle vaut 0,31 pour les 10 % de foyers disposant des revenus imposables les plus élevés" | read |
| Lehmann, Marical, Rioux 2013 (France, 2003–2006) | About 0.2 below twice the minimum wage, "driven by labor supply participation decisions" | read |
| Sicsic 2022 (France) | "around 0.2-0.3 in response to income tax reforms" | abstract |
| Lefebvre, Lehmann, Sicsic 2025 (France) | Capital income 0.76–0.77; labour cross-elasticities positive (0.036–0.083) | read |
| Saez, Slemrod, Giertz 2012 (US) | "best available estimates range from 0.12 to 0.40" | read |
| Neisser 2021 (meta-analysis) | Mean about 0.39 after deductions and 0.30 before (as quoted in the simulator's documentation); selective reporting is common | read in part |
| Kleven, Schultz 2014 (Denmark) | "around 0.05 for wage earners and 0.10 for self-employed" | read in part |
| Browne, Phillips 2017 (UK 50 % rate) | Their own estimates: 0.31 to 0.95. They also quote HMRC's: 0.48, against 0.35 assumed beforehand | read in part |
| Scottish Fiscal Commission 2018 | Official costing elasticities rise with income, from 0.015 up to 0.75 above £500,000 | read |

### Avoidance or real activity?

- Piketty, Saez and Stantcheva split 0.5 for the top 1 %: "e1 = 0.2 (at most), e2 = 0 and e3 = 0.3 (at least)" **[read]**. These are real activity, avoidance and pay bargaining. The bargaining part is mostly a transfer between people, not income that vanishes.
- Saez, Slemrod and Giertz: "no compelling evidence to date of real responses of upper income taxpayers" **[read]**. They stress timing and shifting.
- These two readings conflict on avoidance at the top, which is why my range at 45 % is wide (0.10–0.35).

### French natural experiments

- **Dividends taxed like wages in 2013, then the flat tax in 2018.** Total dividends fell 25 %, then rose 33 %. The elasticity was "4.2 for the hike versus 2.1 for the tax cut", and "the 2013 reform has actually decreased tax revenues" (Bach and co-authors, 2023 version **[read]**). This is the strongest French evidence of avoidance, but it concerns dividends, which this lever no longer taxes for most people.
- **75 % tax, 2013–14.** Employers paid most of it (80 % in one version, 55 % in another). Elasticity of 0.3, described as "pure optimization" and timing, without income shifting or migration (Guillot **[abstract]**).
- **CDHR, 2025.** Investment income fell 13 % after rising 32 % in 2024. DGFiP says the 2024 rise "pourrait correspondre à une anticipation" **[read]**. Yield of about 0.4 bn against 1.9 bn expected **[abstract]**. Part of the gap was a costing error rather than behaviour **[abstract]**.
- **Creation of the 45 % bracket, 2013.** 344 M€ for 4 points, about 58,000 households (Senate report **[read in part]**; it presents the figure as an estimated yield). I found no evaluation of the behavioural loss.
- **Emigration.** The 2013 rise raised net departures of the wealthy by 0.04–0.09 point; value added falls by at most 0.053 % for +4 bn on the top 1 % (CAE **[read]**). This is negligible for a proportional change.
- **CEHR 2011–12 and exit tax.** I found no usable estimate for either.

### The flat tax itself: a separate lever

The income-tax lever leaves the flat tax alone; the flat-tax lever (`pfu_delta`) has its own response, read from `budget_fr_sim_test`:
- **A rise loses 35 % of its yield** (range 20 to 50 %), because fewer dividends are paid out. +5 points: 2.25 bn gross, 1.46 net.
- **A cut recovers half as much, 17.5 % of its cost** (Patrick, 25 December 2026). Half is the ratio of the two elasticities above, 2.1 for the cut and 4.2 for the rise. -5 points: 2.25 bn gross, 1.86 net.
- In the very pessimistic case a cut recovers nothing. No published package uses this lever.

### What is recovered on other taxes

- US example: shifting brings the loss at the top from 27.7 % down to 17.9 %, a recovery of about a third (Saez, Slemrod, Giertz **[read]**).
- In France, a wage turned into a dividend still pays about 49 %, so little would be lost. But two French studies find no substitution between wages and dividends **[read]**.
- Income kept in the company or taken as a deduction is lost for longer.
- I keep the simulator's 20 %, with its range of 10–35 %. There is no direct French estimate.

## 5. Is anything counted twice?

**Total loss in each model, share of static yield, proportional change:**

| | France 2040 | Budget sim., microsim off | Budget sim., microsim on | Recommended |
|---|---|---|---|---|
| Avoidance, +10 % | 11 % | 14 % | 25 % | 10 % |
| Avoidance, −10 % | 11 % | 7 % | 21 % | 10 % |
| Growth, jobs, unemployment benefits | 70 % | 70 % | 70 % | 70 % |
| **Total, +10 %** | **81 %** | **84 %** | **95 %** | **80 %** |

- **The 70 % is not comparable with an income-tax elasticity.** Published elasticities measure the loss on the taxed income itself, about 35 % here, of which 22 % is real activity. The growth channel counts the loss on all taxes: contributions, VAT, corporate tax. IR is a small tax on a very large base, so a small loss of work costs a lot relative to its yield.
- **Avoidance and real activity do not overlap** in France 2040 or with the microsimulation off: the real part is removed before the avoidance share is taken.
- **Hours and jobs could overlap in principle.** The 0.20 elasticity for lower wages is mostly about taking a job, which the jobs effect also covers. In size, growth plus jobs (0.050 %) equals a total labour elasticity of about 0.19, in line with the French 0.2. So the sum is reasonable.
- **An independent check of growth:** the household microsimulation gives a fall in paid hours of 0.52 % for a rise worth 12.45 bn, or 0.042 % per 1 bn. This is close to 0.038.
- **The total is still on the high side.** The simulator's own note quotes a long-run recovery of 57 % for a cut in the Mésange model (not checked by me), against about 80 % here. The low growth case matters as much as the central one.

**Symmetry.** For the schedule, I recommend the same share for rises and cuts. The French evidence of asymmetry is for dividends. The formula alone gives a slightly larger share for a rise (about 11 % against 9 % at ±10 %), which is within the margin of error.

## 6. Problems found in the code

Budget simulator lines refer to `origin/feat/tva-indexation`, France 2040 lines to commit 062c511, and policyengine-fr lines to commit 20ec262. Ordered by effect.

1. **Microsimulation: two different denominators.** `policyengine_fr/behavioral/labor_supply.py:201-217` divides the loss by the tax paid by working households (9.5 bn). `behavioral/aggregator.py:205-207` then applies that share to the tax of all households (12.45 bn), pensioners included. Corrected, avoidance goes from 25 % to 19 % after recovery.
2. **Microsimulation: bargaining treated as avoidance.** `behavioral/parameters.yaml:45-48` gives the top 1 % a total elasticity of 0.50 and a real one of 0.15, citing Piketty, Saez and Stantcheva. The remaining 0.35 is counted as avoidance, while the source puts avoidance at 0 and bargaining at 0.3. With 0.20 instead of 0.35, the share falls from 19 % to about 14 %.
3. **Budget simulator, microsimulation off: all the curvature goes to avoidance.** `src/engine/levers.js:277` subtracts a fixed real part (0.217) from a total that moves with the rate (0.40 at +10 %, 0.31 at −10 %). Avoidance therefore doubles from 7 % to 14 % between a cut and a rise. If both parts moved together, it would be about 9 % and 12 %.
4. **Growth effect: pensioners should not dilute it.** `src/engine/ir-tranches.js:112` multiplies by the share of working income (0.689, `params.js:347`). GDP follows labour, so the average should be over labour income only. Without the factor, 0.038 becomes 0.055. But with hours-only elasticities (0.15 / 0.15 / 0.18 / 0.15), which is right if jobs are counted separately, it is 0.041. The two choices cancel: keep 0.038 and correct the explanation. **The same factor is applied to the CSG** (`src/engine/supply.js:92`, 0.704), where I did not check for an offsetting choice.
5. **The 13 % residual behind France 2040's 11 % is partly an artefact.** `src/france_2040/parameters.py:93`. About half of it comes from the 11 and 30 % brackets, where pensioners and capital holders receive the 0.20 elasticity but no real response, so all of it is labelled avoidance. The source for that 0.20 describes people taking jobs.
6. **45 % bracket: base too small.** `src/engine/params.js:443-445` (1.8 parts per household, 5 bn removed) leaves about 2.5 bn of income above the threshold, or 25 M€ per point. The 2013 creation implies about 86 M€ per point, and the microsimulation gives 96 M€. This matters little for a proportional change, but the data must not be used for a top-bracket lever.
7. **Microsimulation: flat-tax revenue looks too high.** The synthetic population has 20.2 bn of flat-tax IR, against 8.4 bn taxed outside the schedule according to DGFiP. The schedule tax is then too low (78.5 bn net). Only the top 0.1 % is calibrated (`population/archetypes.py:440`).
8. **Static yield.** Both simulators use 1.0 bn per 1 %. The schedule brought in 101.7 bn before credits, so 1.02 is a floor. The microsimulation says 1.25, probably too high given item 7.

## 7. Worked table (bn € a year, long run)

How to check the "real activity" column for +10 %:

- growth: 0.038 % × 10 × 2,991 × 0.436 = 5.0
- jobs: 0.012 % × 10 × 2,991 × 0.436 = 1.6
- unemployment benefits: 0.5 (read from the models' output)
- total: 7.0

| Case | Static yield | Avoidance | Recovered on other taxes | Real activity | **Net** |
|---|---|---|---|---|---|
| **+10 %** | | | | | |
| France 2040 today | +10.0 | −1.4 | +0.3 | −7.0 | **+1.9** |
| Budget sim. today, microsim off | +10.0 | −1.8 | +0.4 | −7.0 | **+1.6** |
| Budget sim. today, microsim on | +10.0 | −3.15 | +0.6 | −7.0 | **+0.5** |
| **Recommended** | +10.0 | −1.25 | +0.25 | −7.0 | **+2.0** |
| **−10 %** | | | | | |
| France 2040 today | −10.0 | +1.4 | −0.3 | +7.0 | **−1.9** |
| Budget sim. today, microsim off | −10.0 | +0.9 | −0.2 | +7.0 | **−2.3** |
| Budget sim. today, microsim on | −10.0 | +2.7 | −0.5 | +7.0 | **−0.9** |
| **Recommended** | −10.0 | +1.25 | −0.25 | +7.0 | **−2.0** |
| **+1 point on the 45 % bracket only** | | | | | |
| Today's models (no such lever; equal-yield proportional rise) | +0.12 | −0.02 to −0.04 | about +0.01 | −0.08 | **about +0.01 to +0.02** |
| **Recommended** | +0.12 | −0.05 | +0.01 | −0.06 | **about +0.01, sign unknown** |

- I ran the models as a check. The primary balance changes by +1.7 bn in France 2040 (2056), and by +1.64 / −2.35 (microsim off) and +0.56 / −0.95 (microsim on) in the budget simulator (2040), all at 2025 GDP.
- As a share of GDP the published gain is smaller (+0.04 point), because GDP falls while the existing deficit does not.
- Static yield of 0.12 bn for one point at 45 %: my estimate, between 86 M€ in 2013, 96 M€ in the microsimulation, and growth in top incomes since 2013.
- Top-bracket avoidance: 2 (Pareto) × 0.20 × 1.205 × 0.93 = 45 %, or 36 % after recovery. Top-bracket real activity: 2 × 0.15 × 1.78 (full wedge of 64 %) = 53 %.

**With my low and high cases, for +10 %:**

| Case | Avoidance | Growth, jobs, benefits | Net |
|---|---|---|---|
| Low responses (3 %; growth 0.015; jobs 0.006) | −0.3 | −3.0 | **+6.7** |
| Central | −1.0 | −7.0 | **+2.0** |
| High responses (20 %; growth 0.069; jobs 0.024) | −2.0 | −13.1 | **−5.1** |

The avoidance range moves the result by 1.7 bn. The growth and jobs range moves it by 10 bn.

## 8. What would change my mind

- **Towards 5 %:** an evaluation of the 2013 bracket or the CEHR on wages showing little retiming, or proof that people in the 30 % bracket do not respond.
- **Towards 15–20 %:** a French estimate above 0.1 for avoidance in the 30 % bracket. This bracket carries about 60 % of the weight, so each 0.05 of elasticity there adds almost 4 points.
- **On growth:** a French estimate of hours and jobs together outside 0.1–0.3.

## 9. Not verified

- Guillot's full paper on the 75 % tax, and Sicsic's full paper.
- The latest version of the dividend study (I read the October 2023 one).
- Current official pages for the pension CSG rates. The complementary-pension rates come from search results.
- UK evidence on the Scottish 48 % rate. A search summary says about 85 % of the top-rate yield is lost, but the IFS page refused access.
- A US study reporting that tax rises weigh more than cuts help: abstract only.
- The Mésange figure of 57 %.
- Whether the 101.7 bn schedule tax is before or after the low-income rebate (décote).

## 10. Sources

**Read (relevant parts)**
- DGFiP Statistiques n° 53, Nov. 2026: https://www.impots.gouv.fr/sites/default/files/media/9_statistiques/0_etudes_et_stats/0_publications/dgfip_statistiques/2026/num53_11/dgfip_stat_53_ir_2025.pdf
- Cabannes, Houdré, Landais 2014: https://www.insee.fr/fr/statistiques/fichier/2122577/ES467F.pdf
- Lehmann, Marical, Rioux: https://docs.iza.org/dp6108.pdf
- Lefebvre, Lehmann, Sicsic: https://docs.iza.org/dp16112.pdf
- Bach and co-authors, 2023: https://conference.nber.org/conf_papers/f191398/f191398.pdf
- CAE Focus 118, July 2025: https://cae-eco.fr/static/pdf/Focus_118_emigration_fiscale_250725_v2.pdf
- Piketty, Saez, Stantcheva 2014: https://eml.berkeley.edu/~saez/piketty-saez-stantchevaAEJ14.pdf
- Saez, Slemrod, Giertz 2012: https://eml.berkeley.edu/~saez/saez-slemrod-giertzJEL12.pdf
- Neisser: https://docs.iza.org/dp11958.pdf
- Kleven, Schultz 2014: https://eml.berkeley.edu/~saez/course/kleven-schultz_may2012.pdf
- Browne, Phillips 2017: https://www.ifs.org.uk/sites/default/files/output_url_files/WP201712.pdf
- Scottish Fiscal Commission, March 2018: https://www.fiscalcommission.scot/wp-content/uploads/2019/11/How-we-forecast-behavioural-responses-to-income-tax-policy-March-2018.pdf
- Senate, 2025 budget report (first part of the page, through a page-reading tool): https://www.senat.fr/rap/l24-144-21/l24-144-212.html
- Aghion and co-authors 2019, preliminary (not used for any figure): https://www.college-de-france.fr/media/philippe-aghion/UPL8158439681301526632_Tax_Reforms.pdf

**Abstract, summary or search result only**
- Guillot, 75 % tax: https://lagv2019.sciencesconf.org/249825
- Sicsic 2022: https://ideas.repec.org/p/hal/journl/hal-04103614.html
- CDHR yield: https://www.legifiscal.fr/actualites-fiscales/4455-contribution-differentielle-hauts-revenus-04-md-recettes-lieu-19-prevu.html
- 2026 schedule: https://www.service-public.gouv.fr/particuliers/vosdroits/F1419
- 2026 contributions: https://www.legisocial.fr/reperes-sociaux/taux-cotisations-sociales-urssaf-2026.html and https://www.legisocial.fr/reperes-sociaux/cotisations-agirc-arrco-2026.html
- Flat tax 2026: https://www.actu-juridique.fr/fiscalite/fiscal-finances/la-csg-en-hausse-sur-les-revenus-du-capital/
- Scotland: https://ifs.org.uk/articles/increases-scotlands-top-rate-income-tax-may-have-reduced-revenues-although-significant
- Asymmetry in US data: https://www.sciencedirect.com/science/article/abs/pii/S0165188926000436
