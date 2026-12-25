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

## Target: CapiModel `chili_finance`, consolidated basis, double count fixed

The engine was run on CapiModel GitHub `main` (commit `2b51e7d`) **plus the repayment-fund
double-count fix** (CapiModel PR #69; #74 was closed in its favour and gives identical figures). It used the `chili_finance` reform on the simplified-view
base, with the **State transfer switched off** (`fiscalTransferMode: 'none'`). That transfer
moves money from the State to the pension system. Both sit inside general government (APU), so
in consolidated Maastricht accounts it nets to zero. The simulator already treats it as a memo
item.

The fix matters. Before it, CapiModel spent its earmarked resources twice:
- the resources were CDC fund returns, HLM proceeds and Équinoxe savings;
- they first cut borrowing in the year they arrived;
- they were then drawn again to pay recognition-bond redemptions.

| CapiModel, consolidated | Debt peak | Peak year | Repaid |
|---|---|---|---|
| Before the fix (earlier calibration target, from a stale local copy) | 1,976 Md€ | 2065 | 2073 |
| GitHub `main`, before the fix | 4,148 Md€ | 2072 | 2085 |
| **GitHub `main` + fix (target)** | **15,818 Md€ (120 % of GDP)** | **2087** | **never (by 2096)** |

From about 2068, CapiModel's own risk premium lifts its borrowing rate from 4.3 % to about 7 %.
France 2040 applies its own interest rule to the public accounts, so the calibration matches
CapiModel's **flows**, not its interest.

## The reduced form (year t, mode 3)

- **Diverted contributions:** D_t = 440 Md€ × (1 + π + 0.7 %)^t × **0.81** (scope factor:
  CapiModel diverts 367 Md€ in 2027, against this module's 452 Md€ base), from 2027.
- **Transition cost** (booked in the balance and in debt, not in demand): −c(year) × D_t.
  c(year) is CapiModel's own financing need before levies and interest, with **HLM sale
  proceeds taken out**, divided by **this module's** D_t. CapiModel's base grows about 0.85 pt
  a year faster, so the ratios are expressed against this module's base, not the engine's.
  Under ESA 2010, asset sales reduce debt but not the deficit, so they enter only through lever
  #16 (`hlm_cdc_transition`).
- **Levies on funded capital** (APU revenue, no demand effect): min(debt outstanding,
  l(year) × D_t). l(year) is CapiModel's lambda levy + tauK + surplus levy, divided by D_t.
  From 2053 the levies fall to about 30 % of diverted contributions, while the cost is still
  about 75 %: that is when the debt takes off.
- **Memo interest:** a flat 3.75 % (`RATE_STAR`). The public accounts add a risk premium as debt
  rises; see below.

| Year | c (cost ratio) | l (levy ratio) |
|---|---|---|
| 2027 | 1.120 | 0.035 |
| 2030 | ≈ 1.11 | 0.849 |
| 2040 | 1.093 | 1.032 |
| 2047 | 1.058 | ≈ 1.03 |
| 2053 | 0.880 | 0.313 |
| 2056 | 0.748 | 0.309 |
| 2065 | 0.356 | 0.298 |
| 2075 | 0.214 | 0.291 |

## Worked example: Patrick can check these by hand

Inflation is 2.0 %, wage growth 0.7 % real and the scope factor 0.81. Costs are shown as fitted, before the small Équinoxe
correction (see Limits). Values are nominal Md€,
with the preset's HLM proceeds of 20 Md€/yr from 2027 to 2045.

| Year | Diverted D_t | Cost = c × D_t | Levy = l × D_t (capped at debt) | Memo debt, end of year |
|---|---|---|---|---|
| 2027 | 440 × 1.027 × 0.81 = **366** | 1.120 × 366 = **−410** | 0.035 × 366 = **13** | 374 |
| 2030 | 440 × 1.027⁴ × 0.81 = **397** | ≈ −441 | ≈ 337 | 922 |
| 2040 | 440 × 1.027¹⁴ × 0.81 = **518** | 1.093 × 518 = **−566** | 1.032 × 518 = **534** | 1,294 |
| 2050 | ≈ 676 | ≈ −666 | ≈ 661 | 1,504 |
| 2056 | ≈ 793 | 0.748 × 793 = **−593** | 0.309 × 793 = **245** | **3,180** |

**Replay against the engine.** At CapiModel's own 2030–2066 rate (4.3 %), the module tracks the
engine within 12 % in every checked year (test). Neither repays the debt by 2075.

| Year | 2030 | 2040 | 2050 | 2056 | 2060 | 2066 |
|---|---|---|---|---|---|---|
| Module (HLM 20, rate 4.3 %) | 933 | 1,385 | 1,735 | 3,549 | 5,133 | 6,937 |
| CapiModel (fixed) | 905 | 1,250 | 1,591 | 3,375 | 4,973 | 6,882 |

At the default memo rate of 3.75 %, the memo debt is 3,180 Md€ in 2056 and 7,201 Md€ in 2075,
still rising. Without HLM proceeds it is 4,258 Md€ in 2056.

## The memo debt is not the cost to the public accounts

The public accounts (APU) run the same flows through the simulator's debt dynamics. There, the
issuance rate rises by 3 bp per point of debt/GDP above 115.7 % (the default preset, with no cap; see
RISK_PREMIUM.md), and that
higher rate applies to **all** public debt, not only the transition's. Chile mode alone, against
Équinoxe alone (very pessimistic case, AI = 0, HLM 20 Md€/yr, no other levers):

| Reference | Extra public debt, 2040 | Extra public debt, 2056 | Average rate on all debt, 2056 (Chile vs Équinoxe) |
|---|---|---|---|
| commission | +2.2 tn€ (+47 pts of GDP) | **+14.9 tn€ (+194 pts)** | 10.9 % vs 7.2 % |
| officiel | +2.0 tn€ (+43 pts) | +8.3 tn€ (+108 pts) | 6.0 % vs 3.8 % |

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
| commission | Chile switch (variant) | −8.5 % / 175.5 % | −23.7 % / 290.1 % |
| officiel | Équinoxe (flagship) | +0.4 % / 85.5 % | +0.8 % / 43.4 % |
| officiel | Chile switch (variant) | −2.4 % / 126.7 % | −6.3 % / 117.0 % |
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

The tax needed, as a share of GDP:

| 2027 | 2028 | 2029 | 2030 | 2035 | 2040 | 2050 | 2056 |
|---|---|---|---|---|---|---|---|
| 13.5 % | 9.3 % | 5.1 % | 3.1 % | 0.9 % | 0.6 % | 0 | **4.5 %** |

There are two humps:
- the start, because 100 % of contributions are diverted at once while the levies build up;
- the mid-2050s, because the levies fall to 30 %.

## Limits and open points

- **This is a curve fit to one CapiModel configuration.** A different return, demography or
  employment target needs a refit. The simulator's `real_return` bands do not move the Chile
  debt path.
- **The target reflects the merged CapiModel fixes (`#69` and `#70`, 18 Dec 2026).** On this
  configuration, PR `#69` gives the same debt path as the closed PR `#74`. Its companion PR `#70`
  (CPI-indexed transfers) moves debt by at most 2 % to 2066: 3,343 instead of 3,375 Md€ in 2056,
  and peak debt falls to 13.9 tn€ in 2083 — well inside the test tolerance (12 %). Refit if
  CapiModel changes further.
- **Équinoxe in Chile mode:** CapiModel applies the cuts to legacy pensions, which run off.
  Here they keep growing with GDP. The cost ratio c(year) was fitted with this module's Équinoxe
  included (20.5 Md€ a year at the time), so the switch's *total* is right. The split between
  demand-relevant cuts and the non-demand transition cost is not.
- **Équinoxe is 17.7 Md€ since 2026-12-24.** CapiModel's run contains its own Équinoxe cuts, so the total must not move.
  The 2.8 Md€ that Équinoxe no longer saves (2026 euros, reached in ten years) are taken off the cost of the switch
  (`CHILE_FIT_EQUINOXE_MD`). In 2040: 566 − 2.8 × 1.031¹⁴ = **561 Md€** instead of 566. The memo debt does not change.
  The Chile variant therefore improves slightly when Équinoxe saves less (2040 debt 113.1 % instead of 113.5 when this was changed): the total is the
  same, but less of it is a pension cut, so less tax is lost and demand falls less.
- **The levies are the whole story.** CapiModel's debt stays moderate until the 2050s only
  because the State takes back 90–100 % of the diverted contributions through levies. The
  "funded accounts" are therefore much smaller than "100 % diversion" suggests. This needs
  saying plainly in any write-up.
- **HLM proceeds differ from CapiModel's:** 20 Md€/yr indexed here, against about 29 Md€/yr
  tapering to 10 by 2045 there. This is a lever, not a calibration error.
- Sweden mode's public-accounts flows are unchanged. It still uses an unsourced 0.45 factor
  (parameter-catalogue PR).
- The levy is gated on the **memo** debt, not on public debt.
