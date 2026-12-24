# To decide: one no-reform path for both simulators

**Status: proposal, 24 December 2026. Nothing here is in the model yet. The choice is Patrick's.**

## Why it matters

Every reform is measured against "France without reform". The two simulators do not use the same one. Debt, % of GDP:

| | 2027 | 2031 | 2036 | 2040 | 2056 |
|---|---|---|---|---|---|
| France 2040, as published (with AI gains) | 120 | 129 | 142 | 155 | 264 |
| Budget simulator (`budget_fr_sim_test`) | 121 | 136 | 163 | 193 | 482 |
| European Commission, *Debt Sustainability Monitor 2025* (February 2026) | 120 | 129 | 144 | — | — |

A visitor who opens both sites sees two different futures for the same country.

## The five choices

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

If choice 5 is left out of both simulators instead: no-reform debt in 2056 is 345 and 349, the full package 37, and it needs 30 % of the savings
(71 % in the prudent band). The Chile variant is then stabilised in the prudent band at 4.0 %, but not at 4.4 %.

## What I am less sure of

- **The Commission's figures predate the final budget.** They include the draft budget's measures (partial freeze of pensions, allowance
  capped at 3,000 €). The budget adopted on 18 December raises pensions by 1.8 % and caps the allowance at 1,000 €. The government still
  aims for 5.0 % in 2027. The next Commission forecast, in spring, will settle it: the path should then be updated in one place.
- **Ending the pension allowance (5 Md€ here) overlaps the draft budget** by 1.2 to 1.4 Md€ a year, according to the press. To correct at the same time.
- **The 4.2 % is my calculation:** 3-month bills 2.8 % (October), 5 years 4.06 %, 10 years about 4.5 %, weighted as in the budget simulator. The
  December rates come from secondary sources.
- **Rate columns:** the primary balance is the one that gives the Commission's deficits at 4.0 %. Only the rate moves.
- These are test runs of France 2040 with the new values, not a finished change: growth is 1.05 % from the first year, without the 2026–27
  forecasts. For the budget simulator only the no-reform path was tested, not its packages.

## If the answer is yes

One pull request in `budget_fr_sim_test` puts the path in the shared file. One here reads it from there and moves AI to an option. The
comparison test then covers the no-reform path too, so the two cannot drift apart again. The same change will also correct
the base year of the five tax yields both simulators share, 2.8 % smaller here today.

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
