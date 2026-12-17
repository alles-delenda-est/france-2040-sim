# Pension transition (Chile mode) calibrated to CapiModel

Code is in `src/france_2040/macro/pensions.py` (`CHILE_*` constants). The calibration test is
`tests/test_pensions_in_debt_path.py::test_chile_transition_reproduces_capimodel`.

## The problem

The simulator's Chile mode (`pension_mode = 3`) had a transition debt that peaked at about
**35 Md€ (2045)** and was repaid by 2050. The source model, CapiModel, gives a debt more than
50 times larger. Three unsourced shortcuts caused the gap:

| Shortcut in the old port | CapiModel | Effect on the 2040 cost |
|---|---|---|
| Diverted share ramped from 8 % to 100 % over 35 years | 100 % of payroll contributions from 2027 | ≈ 2.2× too small |
| Only 28 % of the diverted base counted | All of it | ≈ 3.6× too small |
| Only 45 % booked as cost, then "repaid" linearly to 2070 | Cost is the legacy pension bill, which runs off with the cohorts | ≈ 2.2× too small; net cost wrongly zero by 2070 |
| Levies on funded capital of 5–22 Md€/yr | 285–590 Md€/yr (70–90 % of diverted contributions) | the levies are what keep CapiModel's debt finite |

## Target: CapiModel `chili_finance`, consolidated basis

The engine was run at CapiModel commit `ebc9fc9`, preset `chili_finance`, with central return
(4.5 % real), COR "realistic" demography, and the **State transfer switched off**
(`fiscalTransferMode: 'none'`). That transfer moves money from the State to the pension
system. Both sit inside general government (APU), so in consolidated Maastricht accounts it
nets to zero. The simulator already treats it as a memo item.

| CapiModel variant | Debt peak | Peak year | Repaid |
|---|---|---|---|
| **Consolidated (target)** | **1,976 Md€ (27 % of GDP)** | **2065** | **2073** |
| As shipped (State transfer counted as revenue) | 1,227 Md€ | 2047 | 2059 |
| Unfinanced Chile (no levies) | 12,318 Md€ | 2069 | never |

## The reduced form (year t, mode 3)

- **Diverted contributions:** D_t = 440 Md€ × (1 + π + 0.7 %)^t × **0.81** (scope factor:
  CapiModel diverts 367 Md€ in 2027, against this module's 452 Md€ base), from 2027.
- **Transition cost** (booked in the balance and in debt, not in demand): −c(year) × D_t.
  c(year) is CapiModel's own financing need divided by D_t, with **HLM sale proceeds taken out**.
  Under ESA 2010, asset sales reduce debt but not the deficit, so they enter only through lever
  #16 (`hlm_cdc_transition`).
- **Levies on funded capital** (APU revenue, no demand effect): min(debt outstanding,
  l(year) × D_t). l(year) is CapiModel's lambda levy + tauK + surplus levy, divided by D_t.
- **Memo interest:** 3.5 %, the same as the simulator's issuance rate (`RATE_STAR`) and
  CapiModel's `r_d`.

| Year | c (cost ratio) | l (levy ratio) |
|---|---|---|
| 2027 | 1.078 | 0.03 |
| 2030 | ≈ 1.04 | 0.78 |
| 2040 | 0.967 | 0.89 |
| 2047 | 0.93 | 0.91 |
| 2055 | 0.55 | ≈ 0.55 |
| 2059 | 0.32 | 0.30 |
| 2067 | 0.25 | 0.30 |
| 2073 | ≈ 0.22 | 1.0 |

## Worked example: Patrick can check these by hand

Inflation is 2.0 %, wage growth 0.7 % real and the scope factor 0.81. Values are nominal Md€.

| Year | Diverted D_t | Cost = c × D_t | Levy capacity = l × D_t | Net yearly gap before interest |
|---|---|---|---|---|
| 2027 | 440 × 1.027 × 0.81 = **366** | 1.078 × 366 = **−395** | 0.03 × 366 = **11** | −384 |
| 2030 | 440 × 1.027⁴ × 0.81 = **397** | ≈ −412 | ≈ 309 | ≈ −103 |
| 2040 | 440 × 1.027¹⁴ × 0.81 = **517** | 0.967 × 517 = **−500** | ≈ 461 | ≈ −39 |

These figures are a model replay, not CapiModel output. With the preset's HLM proceeds
(20 Md€/yr from 2027 to 2045), the module gives:

| | Module | CapiModel target | Gap |
|---|---|---|---|
| Debt peak | 1,733 Md€ | 1,976 Md€ | −12 % |
| Peak year | 2064 | 2065 | −1 yr |
| Repaid | 2073 | 2073 | 0 |
| Without HLM proceeds | 3,139 Md€ peak in 2066, repaid 2075 | — | HLM is worth ≈ 1.4 tn€ once interest compounds |

## Effect on the headline (prudent floor, AI = 0, full package)

| Reference | Balance 2056 | Debt 2040 | Debt 2056 |
|---|---|---|---|
| commission, before | +0.38 % | — | 49 % |
| **commission, after** | **−2.07 %** | 134 % | **103 %** |
| commission, without the pension switch | +0.02 % | 97 % | 61 % |
| officiel, after | +4.54 % | 89 % | 0 % |

## Tax-financed option

With `pension_transition_financement = "tva" | "csg"`, no transition debt is issued. The levies
on funded capital still apply and cover the cost first. The tax covers only the **net**
remainder. Because CapiModel diverts 100 % of contributions at once, while the levies only
build up from about 2030, the tax needed is **12.8 % of GDP in 2027**, then 9.2 % (2028),
6.0 % (2029), 2.9 % (2030) and below 1 % from 2040. That is a feature of CapiModel's design, not
an artefact of the port.

## Limits and open points

- **This is a curve fit to one CapiModel configuration.** A different return (a 3 % fund gives
  CapiModel 1,649 / 2064 / 2081), demography or employment target needs a refit. The
  simulator's `real_return` bands no longer move the Chile debt path.
- **Équinoxe in Chile mode:** CapiModel applies the cuts to legacy pensions, which run off, so
  they fall to about 30 Md€. Here they keep growing with GDP, to about 86 Md€ by 2073. The cost
  ratio c(year) was fitted with this module's Équinoxe included, so the switch's *total* is
  right. The split between demand-relevant cuts and the non-demand transition cost is not.
- **The levies are the whole story.** CapiModel's debt stays near 27 % of GDP only because the
  State takes back 70–90 % of the diverted contributions through levies. The "funded accounts"
  are therefore much smaller than "100 % diversion" suggests. This needs saying plainly in any
  write-up.
- **Possible CapiModel double count (to check in CapiModel):** the repayment fund and the PAYG
  balance may both use the same fund-return, HLM and Équinoxe flows. If confirmed, CapiModel's
  debt is understated.
- Sweden mode is unchanged, but it still uses an unsourced 0.45 factor (parameter-catalogue PR).
