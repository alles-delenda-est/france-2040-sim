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
| Levies on funded capital of 5–22 Md€/yr | 285–660 Md€/yr (70–100 % of diverted contributions until ~2052) | the levies are what keep CapiModel's debt in check until the 2050s |

## Target: CapiModel `chili_finance`, consolidated basis, pension allowance left out

The target is CapiModel GitHub `main` at commit `b4ca178` (PR `#78`, 24 December 2026): the `chili_finance` reform on the
simplified-view base, with two settings changed.

- **State transfer off** (`fiscalTransferMode: 'none'`). It moves money from the State to the pension system. Both sit inside
  general government (APU), so in consolidated Maastricht accounts it nets to zero.
- **End of the 10 % pension allowance off** (`S0_irDeduction: 0`). It is a lever of its own in this model.

**Why the second setting matters.** Until 24 December, CapiModel counted this measure twice, as a 5 Md€ pension cut and as 7 Md€ of
revenue. The cost fitted here contained both, and the Chile package added 5 Md€ through its own lever: three times in all. It
is now counted once, by the lever. In 2040 CapiModel needs 550 Md€ without the measure, 543 with it, and 534 before the correction.

| CapiModel, consolidated | Debt 2040 | Debt 2056 |
|---|---|---|
| Before `#78` (previous target) | 1,250 Md€ | 3,375 Md€ |
| After `#78`, with the allowance measure | 1,267 Md€ | 3,812 Md€ |
| **After `#78`, without it (target)** | **1,281 Md€** | **4,104 Md€** |

**One threshold explains most of the 2056 gap.** Two of the three levies stop when the pension funds would fall below what they
owe. A higher cost means higher levies early on, so the funds reach that limit one year sooner: 2052 instead of 2053. That
year alone is worth about 450 Md€.

CapiModel's own risk premium lifts its borrowing rate from 4.3 % to 6.5 % and more after 2061. France 2040 applies its own interest
rule to the public accounts, so the calibration matches CapiModel's **flows**, not its interest.

**To refit:** `node tools/fit_chile_transition.mjs <CapiModel folder> 17.7` prints the two ratios for every year. The same
calculation on the former target gives back the 17 former cost ratios to three decimals.

## The reduced form (year t, mode 3)

- **Diverted contributions:** D_t = 440 Md€ × (1 + π + 0.7 %)^t × **0.81** (scope factor:
  CapiModel diverts 367 Md€ in 2027, against this module's 452 Md€ base), from 2027.
- **Transition cost** (booked in the balance and in debt, not in demand): −c(year) × D_t.
  c(year) is CapiModel's own financing need before levies and interest, with **HLM sale
  proceeds taken out**, divided by **this module's** D_t. CapiModel's base grows about 0.85 pt
  a year faster, so the ratios are expressed against this module's base, not the engine's.
  Under ESA 2010, asset sales reduce debt but not the deficit, so they enter only through lever
  #16 (`hlm_cdc_transition`). This module's Équinoxe savings are added back: they are booked separately (see Limits).
- **Levies on funded capital** (APU revenue, no demand effect): min(debt outstanding,
  l(year) × D_t). l(year) is CapiModel's lambda levy + tauK + surplus levy, divided by D_t.
  From 2052 the levies fall to about 31 % of diverted contributions, while the cost is still
  above 90 %: that is when the debt takes off.
- **Memo interest:** a flat 3.75 % (`RATE_STAR`). The public accounts add a risk premium as debt
  rises; see below.

| Year | c (cost ratio) | l (levy ratio) |
|---|---|---|
| 2027 | 1.119 | 0.035 |
| 2030 | ≈ 1.12 | 0.853 |
| 2040 | 1.116 | ≈ 1.06 |
| 2047 | 1.079 | ≈ 1.06 |
| 2052 | ≈ 0.93 | 0.314 |
| 2056 | 0.762 | 0.309 |
| 2065 | 0.363 | 0.298 |
| 2075 | 0.215 | 0.291 |

## Worked example: Patrick can check these by hand

Inflation is 2.0 %, wage growth 0.7 % real and the scope factor 0.81. Values are nominal Md€,
with the preset's HLM proceeds of 20 Md€/yr from 2027 to 2045.

| Year | Diverted D_t | Cost = c × D_t | Levy = l × D_t (capped at debt) | Memo debt, end of year |
|---|---|---|---|---|
| 2027 | 440 × 1.027 × 0.81 = **366** | 1.119 × 366 = **−410** | 0.035 × 366 = **13** | 374 |
| 2030 | 440 × 1.027⁴ × 0.81 = **396** | ≈ −443 | 0.853 × 396 = 338 | 925 |
| 2040 | 440 × 1.027¹⁴ × 0.81 = **518** | 1.116 × 518 = **−578** | ≈ **549** | 1,291 |
| 2050 | ≈ 676 | ≈ −679 | ≈ 677 | 1,512 |
| 2056 | ≈ 793 | 0.762 × 793 = **−604** | 0.309 × 793 = **245** | **3,791** |

By hand for 2040: CapiModel needs 550 Md€; Équinoxe saves 17.7 × 1.031¹⁴ = 27 Md€ here; 550 + 27 = 577.

**Replay against the engine.** At CapiModel's own average rate from 2030 to 2062 (4.4 %), the module tracks the
engine within 12 % in every checked year (test). Neither repays the debt by 2075.

| Year | 2030 | 2040 | 2050 | 2056 | 2060 | 2062 |
|---|---|---|---|---|---|---|
| Module (HLM 20, rate 4.4 %) | 937 | 1,399 | 1,788 | 4,247 | 6,057 | 6,867 |
| CapiModel (target) | 907 | 1,281 | 1,669 | 4,104 | 5,944 | 6,900 |

At the default memo rate of 3.75 %, the memo debt is 3,791 Md€ in 2056 and 8,860 Md€ in 2075,
still rising. Without HLM proceeds it is 4,869 Md€ in 2056.

## The memo debt is not the cost to the public accounts

The public accounts (APU) run the same flows through the simulator's debt dynamics. There, the
issuance rate rises by 3 bp per point of debt/GDP above 115.7 % (the default preset, with no cap; see
RISK_PREMIUM.md), and that
higher rate applies to **all** public debt, not only the transition's. Chile mode alone, against
Équinoxe alone (very pessimistic case, AI = 0, HLM 20 Md€/yr, no other levers):

| Reference | Extra public debt, 2040 | Extra public debt, 2056 |
|---|---|---|
| commission | +2.2 tn€ (+47 pts of GDP) | **+15.8 tn€ (+205 pts)** |
| officiel | +2.0 tn€ (+43 pts) | +9.0 tn€ (+117 pts) |

**The risk-premium assumption is one of the most important parameters in the model.** Its
sourced presets and sensitivity are in RISK_PREMIUM.md.

## Effect on the headline (very pessimistic case, full package)

*Generated from the published export (`python -m france_2040.doc_tables`); a test fails if it is out of date.*

Balance / debt, % of GDP. Both rows include the Équinoxe savings; the Chile row adds the switch and 20 Md€
a year of HLM sales. Transition financed by borrowing.

<!-- table:pension-headline -->
| Reference | Pension reform | 2040 | 2056 |
|---|---|---|---|
| commission | Équinoxe (flagship) | −4.7 % / 130.2 % | −7.8 % / 159.8 % |
| commission | Chile switch (variant) | −8.6 % / 175.5 % | −24.9 % / 299.9 % |
| officiel | Équinoxe (flagship) | +0.4 % / 85.5 % | +0.8 % / 43.4 % |
| officiel | Chile switch (variant) | −2.5 % / 126.7 % | −6.9 % / 125.3 % |
<!-- /table:pension-headline -->

**The Chile switch adds 40 to 45 points of GDP of debt by 2040.** The flagship uses Équinoxe alone since
2026-12-18 for this reason. At that date the package stabilised debt in this case with Équinoxe alone. Since
2026-12-23, pension savings are net of the tax they lose and tax rises cost growth: it no longer does. The
switch, financed by borrowing, now fails in the central band too.

## Tax-financed option

With `pension_transition_financement = "tva" | "csg"`, no transition debt is issued. The levies
on funded capital are then treated as a standing rule: at the fitted share l(year), capped at
the year's cost. This departs from CapiModel, where levies apply "only while debt is
outstanding". The levies cover the cost first, and the tax covers only the **net** remainder.
HLM proceeds do not reduce this tax, because they are financing (debt only), not revenue.

The tax needed, net, as a share of GDP (central band):

| 2027 | 2028 | 2029 | 2030 | 2035 | 2040 | 2050 | 2056 |
|---|---|---|---|---|---|---|---|
| 13.4 % | 9.3 % | 5.1 % | 3.0 % | 0.8 % | 0.6 % | 0 | **4.6 %** |

There are two humps:
- the start, because 100 % of contributions are diverted at once while the levies build up;
- the 2050s, because the levies fall to 31 % in 2052.

## Limits and open points

- **This is a curve fit to one CapiModel configuration.** A different return, demography or
  employment target needs a refit. The simulator's `real_return` bands do not move the Chile
  debt path.
- **The target reflects CapiModel up to `#78`** (24 Dec 2026). Refit if CapiModel changes further.
- **The switch still contains a CSG rise on pensions** (5 Md€ a year, about 7 in 2040), because CapiModel's Équinoxe has one. The
  flagship's Équinoxe does not. Without it, central debt in 2056 would be about 1 point higher. To decide.
- **Équinoxe in Chile mode:** CapiModel applies the cuts to legacy pensions, which run off.
  Here they keep growing with GDP. The cost ratio c(year) was fitted with this module's Équinoxe
  included (17.7 Md€ a year), so the switch's *total* is right. The split between
  demand-relevant cuts and the non-demand transition cost is not.
- **If the Équinoxe amount changes,** the difference is moved to the cost of the switch (`CHILE_FIT_EQUINOXE_MD`), so the total still matches
  CapiModel, whose run contains its own Équinoxe cuts.
- **The levies are the whole story.** CapiModel's debt stays moderate until the 2050s only
  because the State takes back 90–100 % of the diverted contributions through levies. The
  "funded accounts" are therefore much smaller than "100 % diversion" suggests. This needs
  saying plainly in any write-up.
- **HLM proceeds differ from CapiModel's:** 20 Md€/yr indexed here, against about 29 Md€/yr
  tapering to 10 by 2045 there. This is a lever, not a calibration error.
- Sweden mode's public-accounts flows are unchanged. It still uses an unsourced 0.45 factor
  (parameter-catalogue PR).
- The levy is gated on the **memo** debt, not on public debt.
