# One no-reform path for both simulators

**Status: decided by Patrick on 24 December 2026, all six choices as proposed. In place in both simulators and in CapiModel's crisis rule.**
Current figures are in [METHODOLOGIE](METHODOLOGIE.md), section 2. The rest of this page is the note he decided on; "today" means before the change.

**Since 25 December, the path also counts the slow loss of fuel and gas taxes** (decided for the budget simulator, `#103`): debt without reform is 150.7 % of GDP in 2036 and
173.4 % in 2040, and the restructuring comes in 2049, or 2043 if markets panic ([REFERENCE_PATH](REFERENCE_PATH.md)). The figures below date from the day before.

**Since 31 December, receipts also rise by 0.04 point of GDP a year from 2029,** because the law raises the income-tax scale and most thresholds with prices, not pay
(Patrick, 31 December; [DYNAMIC](DYNAMIC.md)): debt without reform is 149.2 % of GDP in 2036 and 169.8 % in 2040, and the restructuring comes in 2050, or 2044 if markets panic.

**What differed from the test runs below, once it was built:**

| | Test runs | **Built** | Why |
|---|---|---|---|
| Debt without reform, 2036 / 2040 | 150–151 / 171–172 % | **149.6 / 170.9 %, the same in both simulators** | Same GDP and primary balance, year by year |
| Forced restructuring without reform, normal / panic | 2050 / 2045 here, 2049 / 2044 there | **2049 / 2044 in both** | Same path |
| Full package, central band, debt 2040 / 2056 | 88 / 50 % | **87 / 52 %** | With the crisis rule, a falling debt no longer lowers the rate below 4.0 % |
| Share of the assumed savings it needs, central / prudent | 48 / 88 % | **55 / 94 %** | Same reason, and part of the pension allowance was already in the path |
| Supply shock, ambitious band | not stabilised | not stabilised | |
| Chile variant, prudent band | not stabilised | **stabilised, only just** (deficit 2.98 %, limit 3 %) | Yields now counted in euros of 2026, and a lower premium for a credible reform. Without either one, it fails |

**One correction to the note.** The Commission's 2027 deficit (5.4 %) already counts draft-budget measures worth about 0.8 % of GDP. "No unvoted savings" is
right for 2028, not fully for 2027.

## Why it matters

Every reform is measured against "France without reform". The two simulators do not use the same one. Debt, % of GDP:

| | 2027 | 2031 | 2036 | 2040 | 2056 |
|---|---|---|---|---|---|
| France 2040, as published (with AI gains) | 120 | 129 | 142 | 155 | 264 |
| Budget simulator (`budget_fr_sim_test`) | 121 | 136 | 163 | 193 | 482 |
| European Commission, *Debt Sustainability Monitor 2025* (February 2026) | 120 | 129 | 144 | — | — |

A visitor who opens both sites sees two different futures for the same country.

## The first five choices

| | France 2040 today | Budget simulator today | **Proposal** | Why |
|---|---|---|---|---|
| **1. Deficits until 2028** | Commission: 5.5, 5.4, 5.7 % | Own calculation: 5.4, 6.2, 6.7 % | **Commission** | Public, recent (17 November), and with no unvoted savings in 2028 |
| **2. Interest rate on new debt** | 3.75 % | 4.39 % (October, close to the peak) | **4.0 %**, shown with 3.75 and 4.4 % | 2026 issues, bills excluded: 3.71 %. Mid-December markets, bills included: about 4.2 % by our calculation. The Commission takes 4 % for long-term rates, but only after 30 years |
| **3. Growth and inflation** | 1.1 % and 2.0 % every year | Forecasts for 2026–27, then 1.05 % and 1.85 % | **Budget simulator's** | Median of four institutions, already sourced there |
| **4. AI gains** | Included | Not included | **Out of the no-reform path**, kept as an option to switch on | We know of no official French projection that includes them. Included, they hide part of the problem the reforms must solve |
| **5. Other public spending** (not pensions, health or care) | Constant share of GDP | Rises by 0.03 point of GDP a year | **Budget simulator's** | Recorded there with Patrick's decisions of 25 November. Our own estimate from Eurostat data; the Commission has no such rise |

Both simulators already hold the primary balance after 2028 and add the cost of ageing, which is almost the same in both.

## What it changes

**The two simulators would agree** within 2 points of debt at every horizon. Deficit / debt without reform, % of GDP:

| | 2027 | 2031 | 2036 | 2040 | 2056 |
|---|---|---|---|---|---|
| France 2040 with the proposal | 5.4 / 120 | 6.7 / 131 | 8.6 / 151 | 10.5 / 172 | 33 / 370 |
| Budget simulator with the proposal | 5.4 / 120 | 6.6 / 130 | 8.6 / 150 | 10.6 / 171 | 31 / 372 |
| European Commission (from its autumn 2025 forecast) | 120 | 129 | 144 | — | — |

By 2056 both figures say "this cannot last"; neither is a forecast. In 2036 the proposal is 7 points above the Commission. France 2040
is closer to it today (142), partly thanks to AI gains the Commission does not count.

**The packages** (France 2040, central band). Debt in 2040 / debt in 2056 / stabilised:

| | Today | **Proposal** | Rate 3.75 % | Rate 4.4 % | Proposal with AI |
|---|---|---|---|---|---|
| Classic consolidation | 139 / 196 / no | 155 / 281 / no | 152 / 260 / no | 161 / 318 / no | 145 / 233 / no |
| Supply shock and State reform | 128 / 159 / no | 145 / 238 / no | 142 / 221 / no | 151 / 269 / no | 134 / 189 / no |
| **Full package** | 74 / 10 / yes | **88 / 50 / yes** | 85 / 45 / yes | 91 / 58 / yes | 78 / 23 / yes |
| Chile variant | 106 / 38 / yes | 124 / 89 / yes | 120 / 80 / yes | 130 / 108 / yes | 112 / 57 / yes |

**In the central band, no verdict changes. Elsewhere, four published results do:**

| | Today | Proposal | Proposal with AI |
|---|---|---|---|
| Share of the assumed savings the full package needs, central band | almost none | **47 %** | 16 % |
| Same, prudent band | 56 % | **88 %** | 78 % |
| Supply shock, ambitious band | stabilised | not stabilised | not stabilised |
| Chile variant, prudent band | stabilised | not stabilised | not stabilised |

**The point to weigh:** today the site can say that the full package stabilises debt even if none of the assumed savings happen. With the
proposal it needs about half of them. That is a less comfortable message, and I think a more honest one.

*These runs predate the slower corporate-tax effect (16 years instead of 8). Run again with it at each rate and with AI, the packages end 2056 with
0 to 3 more points of debt, the 47 % becomes 48 %, and no verdict or crisis year changes.*

If choice 5 is left out of both simulators instead: no-reform debt in 2056 is 345 and 349, the full package 37, and it needs 30 % of the savings
(71 % in the prudent band). The Chile variant is then stabilised in the prudent band at 4.0 %, but not at 4.4 %.

## Is the 4 % a rate or a margin?

**A rate.** It is what France pays on new debt before any extra charge for risk. The margin comes on top: 0.03 point for each point of
debt above its starting level. Without reform, new debt then costs 5.4 % in 2040.

CapiModel uses the same 4 % and the same margin, so choice 2 already agrees with it. Another "4 %" existed there until 24 December:
a flat extra 4 % a year once debt passed 150 % of GDP. CapiModel `#79` removed it, because it counted the risk twice.

| | France 2040 | Budget simulator | CapiModel (after `#79`) |
|---|---|---|---|
| Rate before the margin | 3.75 %, proposed 4.0 % | 4.39 %, proposed 4.0 % | 4.0 % |
| Margin, per point of debt | 0.03 point | 0.03 point | 0.03 point; 0.01 for a credible reform |
| Debt level where the margin starts | 116 % | 118 % | 119 % |
| When debt falls below that level | Down to 0.5 point under the 4.0 % | Below the 4.0 %, without a set limit | Stays at 4.0 % |
| Highest margin | No limit | 4 points | 11 points (15 % in total) |
| If markets panic | Not modelled | Not modelled | Above 150 %: 0.25 point per point of debt; 0.05 for a credible reform |
| Forced restructuring | Not modelled | Not modelled | Debt at 250 % of GDP, or new debt at 14.5 % |

## Does it match CapiModel's crisis analysis?

**The rate and the margin do. The date does not.** Year of forced restructuring without reform, by CapiModel's rules:

| | Normal markets | If markets panic |
|---|---|---|
| CapiModel, neutral case | 2077 | 2067 |
| France 2040, with the proposal | **2050** | **2045** |
| Budget simulator, with the proposal | **2049** | **2044** |

In normal markets the 250 % limit comes first. In a panic it is the 14.5 % rate, with debt at about 220 % of GDP.

The models answer different questions. CapiModel adds only the pension deficit, and assumes the rest of public debt stays at 119 % of
GDP for ever. In 2040 its debt grows by 0.9 % of GDP; here the whole deficit is 10.5 %. To hold the rest at 119 %, the State would
have to find close to 4 points of GDP in 2040 (about 110 Md€ at today's size of the economy) that nobody has announced. So 2077
means "if only pensions are left alone", and 2050 means "if nothing changes".

The packages in France 2040, with the proposal and CapiModel's rules (central band, until 2056):

| | Highest debt | Restructuring | If markets panic |
|---|---|---|---|
| Classic consolidation | still rising in 2056 | 2055 | 2049 |
| Supply shock and State reform | still rising in 2056 | not by 2056 | 2052 |
| **Full package** | 120 % in 2028 | not by 2056 | not by 2056 |
| Chile variant | 144 % in 2030 | not by 2056 | not by 2056 |

The last two stay below 150 %, so a panic never starts. The Chile variant is only 6 points away from it.

**A sixth choice, which I recommend:** use CapiModel's crisis rule in all three models. The sites would then say "forced restructuring around
2050, or 2045 if markets panic" instead of showing a debt of 370 % of GDP in 2056, which no lender would allow. CapiModel should
also say next to its 2077 that it leaves the other deficits out. One effect to know: with CapiModel's rule a falling debt no longer
brings the rate under 4.0 %, so the full package ends at 56 % of GDP in 2056 instead of 50 %.

## What I am less sure of

- **The Commission's figures predate the final budget.** They include the draft budget's measures (partial freeze of pensions, allowance
  capped at 3,000 €). The budget adopted on 18 December raises pensions by 1.8 % and caps the allowance at 1,000 €. The government still
  aims for 5.0 % in 2027. The next Commission forecast, in spring, will settle it: the path should then be updated in one place.
- **Ending the pension allowance (5 Md€ here) overlaps the draft budget** by 1.2 to 1.4 Md€ a year, according to the press. To correct at the same time. The final cap takes more: since 1 January 2027 this lever counts 1.9 Md€ (item 14 of [OPEN_CALIBRATION_ITEMS](OPEN_CALIBRATION_ITEMS.md)).
- **The 4.2 % is my calculation:** 3-month bills 2.8 % (October), 5 years 4.06 %, 10 years about 4.5 %, weighted as in the budget simulator. The
  December rates come from secondary sources.
- **Rate columns:** the primary balance is the one that gives the Commission's deficits at 4.0 %. Only the rate moves.
- These are test runs of France 2040 with the new values, not a finished change: growth is 1.05 % from the first year, without the 2026–27
  forecasts. For the budget simulator only the no-reform path was tested, not its packages.
- **Crisis dates for the budget simulator** come from a copy of its debt equations, which gives back the engine's own figures, not from the engine itself.

## How it was done

`budget_fr_sim_test` `#90` puts the path in the shared file, and `#91` the crisis rule. This repository reads both and moves AI to an option. The
comparison test covers the no-reform path too, so the two cannot drift apart again. The same change corrects the base year of the
shared tax yields (2.9 % too small here before) and the overlap of the pension allowance (3.7 Md€ counted instead of 5.0).

## Sources

- [European Commission, forecast for France, 17 November 2026](https://economy-finance.ec.europa.eu/economic-surveillance-eu-member-states/country-pages-including-country-reports/france/economic-forecast-france_en):
  deficits, and "under a no-policy-change assumption" for 2028.
- [European Commission, *Debt Sustainability Monitor 2025*](https://economy-finance.ec.europa.eu/publications/debt-sustainability-monitor-2025_en),
  p. 44 (long-term rates converge to 4 % in nominal terms in 30 years) and the table for France.
- Interest rates: [RISK_PREMIUM](RISK_PREMIUM.md) (3.71 %, AFT); [oblig.fr](https://www.oblig.fr/def/oat/) and
  [ideal-investisseur.fr](https://www.ideal-investisseur.fr/en/markets/oat-bund-spread.html) (10 years, December).
- Budget adopted, 5 % target: [CNews, 18 December 2026](https://www.cnews.fr/france/2026-12-18/assemblee-le-budget-de-letat-2027-definitivement-adopte-apres-celui-de-la).
  Allowance: [LégiFiscal, draft at 3,000 €](https://www.legifiscal.fr/actualites-fiscales/4663-plf-2027-abattement-10-retraites-plafonne-3000.html),
  [Senate at 1,000 €](https://www.legifiscal.fr/actualites-fiscales/4745-plf-2027-senat-plafonne-abattement-10-retraites-1000.html).
