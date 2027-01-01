# Pension transition (Chile mode) calibrated to CapiModel

Code is in `src/france_2040/macro/pensions.py` (`CHILE_*` constants). The calibration test is
`tests/test_pensions_in_debt_path.py::test_chile_transition_reproduces_capimodel`.

## The problem

The simulator's Chile mode (`pension_mode = 3`) had a transition debt that peaked at about
**35 Md€ (2045)** and was repaid by 2050. The source model, CapiModel, gives a debt more than
100 times larger. Four unsourced shortcuts caused the gap:

| Shortcut in the old port | CapiModel | Effect on the 2040 cost |
|---|---|---|
| Diverted share ramped from 8 % to 100 % over 35 years | 100 % of payroll contributions from 2027 | ≈ 2.2× too small |
| Only 28 % of the diverted base counted | All of it | ≈ 3.6× too small |
| Only 45 % booked as cost, then "repaid" linearly to 2070 | Cost is the legacy pension bill plus recognition-bond redemptions | ≈ 2.2× too small; net cost wrongly zero by 2070 |
| Levies on funded capital of 5–22 Md€/yr | 280–570 Md€/yr from 2030 to 2058 (60–92 % of diverted contributions) | the levies are what repay the debt |

## Target: what the switch changes, against CapiModel's own no-reform run

The target is CapiModel GitHub `main` at commit `b4ca178` (PR `#78`, 24 December 2026): the `chili_finance` reform on the
simplified-view base. Two things are left out, because this model counts them elsewhere.

**1. What the State already pays towards pensions.** Contributions do not cover pensions today. In CapiModel the gap is 56 Md€ in
2027, 90 in 2040 and 157 in 2056, without any reform. The State pays it, so it is already in the no-reform deficit of this model.
Until 24 December the fit charged the switch for the whole pension bill, and so counted that gap twice.

**Check by hand, 2027.** That year nobody has left the old system yet: the State only loses the contributions. They are 367 Md€.
The existing funds given to the new system return 15. The switch must cost 367 − 15 = **352 Md€**. The former fit charged 408.

**2. The end of the 10 % pension allowance** (`S0_irDeduction: 0`). It is a lever of its own here. CapiModel counted it twice until `#78`,
as a 5 Md€ pension cut and as 7 Md€ of revenue, and the Chile package added its own 5 Md€: three times in all.

| CapiModel, Md€ | 2027 | 2040 | 2050 | 2056 | 2065 |
|---|---|---|---|---|---|
| Whole bill, before the levies | 408 | 550 | 642 | 560 | 308 |
| less what the State pays today | 56 | 90 | 132 | 157 | 201 |
| **= cost of the switch (target)** | **352** | **460** | **510** | **403** | **106** |
| Levies on the funds (target) | 9 | 469 | 571 | 549 | 266 |
| Transition debt | 314 | 1,114 | 1,202 | 914 | 350 |

**The levies come from a run where the State keeps paying its share** (`fiscalTransferMode: 'full'`, with the amounts of the second row
instead of CapiModel's own 50 Md€ that fade out). It matters: made to pay the State's share too, the funds reach what they owe
to pensioners in 2052, and two of the three levies stop. Otherwise they last until 2058, and the debt is repaid around 2070.

*Computed on 24 December 2026 with the former no-reform path and AI gains on. Current results are in the table further down.*

| Effect of each correction on the Chile package, central band | Debt 2040 | Balance / debt 2056 |
|---|---|---|
| Before (allowance counted three times, State's share twice) | 111.8 % | −3.1 % / 73.7 % |
| Allowance counted once | 111.7 % | −3.5 % / 81.2 % |
| **State's share counted once too** | **106.1 %** | **+3.4 % / 38.8 %** |
| Later the same day: profits moved abroad counted (corporate tax, all packages) | 105.9 % | +3.4 % / 38.3 % |
| Corporate-tax effect on GDP spread over 16 years instead of 8 (all packages) | 106.5 % | +3.4 % / 38.9 % |

The calibration matches CapiModel's **flows**, not its interest: France 2040 applies its own interest rule to the public accounts.

**To refit:** `node tools/fit_chile_transition.mjs <CapiModel folder> 17.7` prints the two ratios for every year. It stops if CapiModel
computes the State transfer or the allowance in another way.

## The reduced form (year t, mode 3)

- **Diverted contributions:** D_t = 440 Md€ × GDP without reform relative to 2026 × 0.9961^t × **0.81**. The 0.9961 is CapiModel's gap between
  wages and GDP (1.027 / 1.031 a year). 0.81 is the scope factor (
  CapiModel diverts 367 Md€ in 2027, against this module's 452 Md€ base), from 2027.
- **Transition cost** (booked in the balance and in debt, not in demand): −c(year) × D_t.
  c(year) is the cost of the switch in the table above, with **HLM sale proceeds taken out**, divided by
  **this module's** D_t. Under ESA 2010, asset sales reduce debt but not the deficit, so they enter only through lever
  #16 (`hlm_cdc_transition`). This module's Équinoxe 2025 savings are added back: they are booked separately (see Limits).
- **Levies on funded capital** (APU revenue, no demand effect): min(debt outstanding,
  l(year) × D_t). l(year) is CapiModel's lambda levy + tauK + surplus levy, divided by D_t.
  From 2059 the levies fall to about 30 % of diverted contributions. By then the cost has fallen to 40 %.
- **Memo interest:** a flat 4.0 % (`RATE_STAR`). The public accounts add a risk premium as debt
  rises; see below.

| Year | c (cost ratio) | l (levy ratio) |
|---|---|---|
| 2027 | 0.966 | 0.025 |
| 2030 | ≈ 0.97 | 0.716 |
| 2040 | ≈ 0.94 | ≈ 0.91 |
| 2047 | 0.884 | ≈ 0.90 |
| 2053 | 0.701 | ≈ 0.77 |
| 2056 | 0.565 | 0.693 |
| 2065 | 0.163 | 0.300 |
| 2075 | 0.045 | 0.300 |

## Worked example: Patrick can check these by hand

Values are nominal Md€, with the preset's HLM proceeds of 20 Md€/yr from 2027 to 2045.

| Year | GDP, 2026 = 1 | Diverted D_t | Cost = c × D_t | Levy = l × D_t (capped at debt) | Memo debt, end of year |
|---|---|---|---|---|---|
| 2027 | 1.0314 | 440 × 1.0314 × 0.9961 × 0.81 = **366** | 0.966 × 366 = **−354** | 0.025 × 366 = **9** | 322 |
| 2030 | 1.1238 | 440 × 1.1238 × 0.9961⁴ × 0.81 = **394** | 0.968 × 394 = −382 | 0.716 × 394 = 282 | 853 |
| 2040 | 1.4957 | 440 × 1.4957 × 0.9961¹⁴ × 0.81 = **505** | 0.942 × 505 = **−476** | 0.903 × 505 = **456** | 1,097 |
| 2050 | 1.9910 | 646 | 0.810 × 646 = −524 | 0.842 × 646 = 544 | 1,033 |
| 2056 | 2.3630 | 750 | 0.565 × 750 = **−424** | 0.693 × 750 = **519** | **669** |

By hand for 2040: the switch costs 460 Md€ in CapiModel, where GDP grows a little faster (3.1 % a year): here GDP is 2.4 % smaller, so
460 × 0.976 = 449. Équinoxe 2025 saves 17.7 × 1.4957 = 26.5 Md€ here; 449 + 26.5 = 475.

**Replay against the engine.** With CapiModel's GDP put back, the flows match within 0.5 %. The debt stays within 6 % of CapiModel's in these
years (test), at a rate of 4.3 %: CapiModel charges about 4.5 %, for a GDP that grows 0.2 point faster.

| Year | 2030 | 2040 | 2050 | 2056 | 2060 |
|---|---|---|---|---|---|
| Module (HLM 20, rate 4.3 %, CapiModel's GDP) | 862 | 1,170 | 1,192 | 873 | 703 |
| CapiModel (target) | 833 | 1,114 | 1,202 | 914 | 744 |

At the default memo rate of 4.0 %, the memo debt peaks at about 1,110 Md€ in 2042 and is repaid in 2066. Without HLM
proceeds it peaks at about 1,920 Md€ in 2052 and is repaid in 2072.

## The memo debt is not the cost to the public accounts

The public accounts (APU) run the same flows through the simulator's debt dynamics. There, the
issuance rate rises by 3 bp per point of debt/GDP above 119 % (the default preset; see RISK_PREMIUM.md), and that
higher rate applies to **all** new public debt, not only the transition's. Chile mode alone, against
Équinoxe 2025 alone (very pessimistic case, HLM 20 Md€/yr, no other levers):

| Reference | Extra public debt, 2040 | Forced restructuring, Chile / Équinoxe 2025 |
|---|---|---|
| commission | +2.1 tn€ (+45 pts of GDP) | 2044 / 2050 |
| officiel | +1.9 tn€ (+41 pts) | 2055 / not by 2056 |

**The interest rate and the premium are among the most important parameters of the model.** Their
sourced presets and sensitivity are in RISK_PREMIUM.md.

## Effect on the headline (very pessimistic case, full package)

*Generated from the published export (`python -m france_2040.doc_tables`); a test fails if it is out of date.*

Balance / debt, % of GDP. Both rows include the Équinoxe 2025 savings; the Chile row adds the switch and 20 Md€
a year of HLM sales. Transition financed by borrowing.

<!-- table:pension-headline -->
| Reference | Pension reform | 2040 | 2056 |
|---|---|---|---|
| commission | Équinoxe 2025 (flagship) | −4.0 % / 126.8 % | −5.7 % / 143.5 % |
| commission | Chile switch (variant) | −7.6 % / 169.4 % | −13.2 % / 238.1 % |
| officiel | Équinoxe 2025 (flagship) | +0.5 % / 86.3 % | +1.7 % / 39.3 % |
| officiel | Chile switch (variant) | −1.5 % / 121.2 % | +1.7 % / 72.6 % |
<!-- /table:pension-headline -->

**In this case the Chile switch adds 35 to 43 points of GDP of debt by 2040.** In the central band it adds 34 points in 2040 and
32 in 2056, and the package still stabilises debt. So it does in the prudent band, since tax thresholds follow prices: the 2056 deficit is 1.2 % of GDP, for a limit of 3 %, and 2.1 % without the lower premium we assume for a credible reform ([RISK_PREMIUM](RISK_PREMIUM.md)).
The flagship uses Équinoxe 2025 alone since 2026-12-18, and **Patrick confirmed that choice on 2026-12-24**. The first reason given, a debt
never repaid, came from counting the State's share twice and no longer holds. This one does: the switch means a deficit of about 15 % of GDP
in 2027, and more debt than Équinoxe 2025 alone until 2056 in every band.

## Tax-financed option

With `pension_transition_financement = "tva" | "csg"`, no transition debt is issued. The levies
on funded capital are then treated as a standing rule: at the fitted share l(year), capped at
the year's cost. This departs from CapiModel, where levies apply "only while debt is
outstanding". The levies cover the cost first, and the tax covers only the **net** remainder.
HLM proceeds do not reduce this tax, because they are financing (debt only), not revenue.

The tax needed, net, as a share of GDP (central band):

| 2027 | 2028 | 2029 | 2030 | 2035 | 2040 | 2044 | from 2045 |
|---|---|---|---|---|---|---|---|
| 11.6 % | 8.9 % | 5.2 % | 2.9 % | 0.7 % | 0.4 % | 0.1 % | 0 |

The hump at the start is there because 100 % of contributions are diverted at once while the levies build up.

## Limits and open points

- **This is a curve fit to one CapiModel configuration.** A different return, demography or
  employment target needs a refit. The simulator's `real_return` bands do not move the Chile
  debt path.
- **The target reflects CapiModel up to `#78`** (24 Dec 2026). Refit if CapiModel changes further.
- **Three CapiModel settings carry the result, and are not proven.** Debt of the Chile package in 2056, central band.
  *Computed on 2026-12-24, before the health-saving correction, the fading fuel taxes and the stronger CSG effect: "as fitted" is now 105.3 %, with a balance of −1.4 / −7.1 % (110.5 % and −1.9 / −7.9 % with a legal age that does not follow life expectancy) and stabilised yes / **no**. Read the gaps between rows, not the levels:*

  | CapiModel setting | Debt 2056 | Balance 2056, central / prudent | Stabilised, central / prudent |
  |---|---|---|---|
  | As fitted | 84.7 % | 0.0 / −3.0 % | yes / yes, only just |
  | Employment stays at 69 % (CapiModel: 75.9 % in eight years; the package counts its own job gains) | 95.0 % | −4.4 / −7.6 % | **no / no** |
  | No income from the 340 Md€ of existing funds (part of it is already in the public accounts) | 87.6 % | −0.7 / −3.8 % | yes / **no** |
  | Both | 107.0 % | −5.2 / −8.8 % | **no / no** |

- **"Stabilised" is judged in 2056, three years before two of the levies stop.** That takes about 2 points of GDP off the balance. The central
  band goes from a deficit of about 2 % to about 4 %, above the limit used here, before the cost of the switch falls further.
- **The legal age and indexation levers save on today's pension bill**, but after the switch the State's bill shrinks: by a third in 2056.
  Their savings are too high by perhaps 19 Md€ that year, and almost right before 2045. Not corrected.
- **The switch still contains a CSG rise on pensions** (5 Md€ a year, about 7 in 2040), because CapiModel's Équinoxe 2025 has one. The
  flagship's Équinoxe 2025 does not. Without it, central debt in 2056 would be 0.8 point higher. To decide.
- **Équinoxe 2025 in Chile mode:** CapiModel applies the cuts to legacy pensions, which run off.
  Here they keep growing with GDP. The cost ratio c(year) was fitted with this module's Équinoxe 2025
  included (17.7 Md€ a year), so the switch's *total* is right. The split between
  demand-relevant cuts and the non-demand transition cost is not.
- **If the Équinoxe 2025 amount changes,** the difference is moved to the cost of the switch (`CHILE_FIT_EQUINOXE_MD`), so the total still matches
  CapiModel, whose run contains its own Équinoxe 2025 cuts.
- **The levies are the whole story.** The debt is repaid only because the State takes back 80 to 90 % of the diverted
  contributions through levies until 2050, and 70 % in 2056. The "funded accounts" are therefore much smaller than "100 % diversion"
  suggests. This needs saying plainly in any write-up.
- **HLM proceeds differ from CapiModel's:** 20 Md€/yr indexed here, against about 29 Md€/yr
  tapering to 10 by 2045 there. This is a lever, not a calibration error.
- Sweden mode's public-accounts flows are unchanged. It still uses an unsourced 0.45 factor
  (parameter-catalogue PR).
- The levy is gated on the **memo** debt, not on public debt.
