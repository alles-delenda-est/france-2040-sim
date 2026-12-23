# THEORY — France 2040 simulator

## Problem thesis

France 2040 is a campaign Atlas. It shows what a package of reforms (tax, labour, housing, pensions,
public spending) does to France's public finances and households from 2026 to 2056. Its value depends on
one thing: **the comparison has to be honest**. A package looks good or bad only relative to a
reference path. That reference must not contain savings nobody has voted for. Every euro a measure
"saves" has to come from somewhere identifiable. The December 2026 external review showed that the
early version broke all three rules: the reference exploded, pensions were missing from the debt path,
and the funded-pension transition was 35–100 times too small.

## Operating theory

- **The reference path decides the headline.** A package is scored against "no new policy". The
  default reference is the Commission's no-policy-change path (no unvoted consolidation). The
  government's plan is shown only for comparison, with a warning on its forecasting track record. Every
  scenario is compared with a reference computed under the **same** assumptions: variant, band, AI,
  floor and risk premium (`reference_key`).
- **Interest is the amplifier.** Debt dynamics are dominated by the snowball: deficit → debt → premium
  → higher rate on all refinanced debt. The premium is therefore a first-class, sourced assumption
  (presets 0/2/3/6 bp, default 3, no cap). It mainly decides how badly the *status quo* explodes; a
  package that keeps debt near today's level is barely affected.
- **Pensions are the swing factor.** Under CapiModel's design, the funded (Chile) switch diverts 100 %
  of contributions from 2027, while the State keeps paying legacy pensions and redeeming
  recognition bonds. Levies on the funded accounts claw back 90–100 % of diverted contributions until
  the 2050s, then drop to 30 %. With the CapiModel double count fixed, the transition debt is never
  repaid within the horizon. The same package with Équinoxe instead of Chile ends in surplus (+1.4 % /
  39 % debt in 2056). With the Chile switch it ends at −5.9 % / 117 %.
- **How the switch is financed changes the macro, not just the label.** Borrowing defers the cost into
  the interest snowball. A tax pays as you go, but the rates needed (~51 VAT points or ~23 CSG points
  in 2027, and again from 2053) are far beyond any observed range. VAT and CSG now differ in yield,
  leakage, CPI clawback, supply cost and incidence by decile.
- **The household table is only as good as the panel's top tail and its tax inputs.**
  policyengine-fr computes each household's direct taxes and benefits; VAT, the incremental land
  tax and the employer-cut wage view are added outside it and reconciled to the budget's totals
  (policyengine-fr gives who pays, the budget gives how much). A revenue-neutral swap such as the land
  tax (S3_IFI) only looks neutral if *every* tax it abolishes is in the panel. A missing tax (here
  DMTO, THRS and IFI, ~19 bn) or an inflated base (rents 79.5 vs ~30 bn) turns the swap into a large
  phantom gain or loss, concentrated at the top.
- **Reduced forms are curve fits.** The pension module replays CapiModel's own flows (cost and levy
  ratios by year). It is only as good as the CapiModel configuration it was fitted to, and must be
  refitted whenever CapiModel changes.

## Strategy

1. Fix honesty problems before adding features. The fix stack was: docs → demand sign → pensions in the
   debt path → reference path → allowance lever → Chile calibration → financing choice → VAT/CSG →
   risk premium. Each is a separate draft PR, stacked, so Patrick can review one concern at a time.
2. Source every economic parameter and label its confidence. Where the literature disagrees (VAT vs CSG
   demand multiplier), do not invent a difference.
3. Show sensitivity rather than hide it: reference variants, premium presets, financing options and
   out-of-range warnings are all in the Atlas.
4. Keep the upstream models (CapiModel, policyengine-fr, budget_fr_sim_test) authoritative. Port their
   results; do not re-derive them.

## Key discoveries

- 2026-12-17: the reference explosion came from interest (rate 4.38 % on 3,620 Md€). Recalibrated to
  3.5 % and 3,460 Md€, the model reproduces the PLF/EC deficits.
- 2026-12-17: the government plan double-counts about 3 points of GDP of unvoted consolidation.
  Patrick chose the Commission path as default ("no unvoted savings").
- 2026-12-17: the Chile transition in the port was 35–57× too small.
- 2026-12-18: **CapiModel double-counted** its earmarked resources (fund returns, HLM, Équinoxe). They
  cut borrowing and were drawn again for bond redemptions (CapiModel PR #74). Fixed, the financed
  Chile rung no longer passes CapiModel's own crisis overlay. In France 2040 the full package moves
  from −1.6 % / 97 % to −5.9 % / 117 % in 2056.
- 2026-12-18: the local CapiModel copy was 112 commits stale. The first calibration was fitted to it.
  Always calibrate against GitHub `main`.
- 2026-12-18: the +400 bp premium cap had no source. The premium matters far more for the status quo
  than for a package.

- 2026-12-21: the Atlas table's "top 0.1 % gains" from the flagship was a panel artefact. The panel
  gave retired households their whole income as pension (598 k€ a year on average for the top 0.1 %)
  and every household rents as a share of income (79.5 bn). With a 200 k€ pension ceiling and rents
  calibrated to DGFiP (30 bn), the package costs every group a broadly similar 6–8 % of income.
- 2026-12-21: the two errors had cancelled out. With realistic rents, the land-tax swap alone moved
  from +0.9 to +18.7 bn on households, exactly the DMTO, THRS and IFI the panel lacked. With those
  taxes added (calibrated to their published totals; IFI to the 2.2 bn DGFiP yield), it nets −0.7 bn.
- 2026-12-22: the minimum-wage relief (RGDU) lever as first defined (exponent 1.0 to 3 SMIC) cost
  ~32 bn, not the 2.4 bn assumed; the engine's 20.8 bn was also wrong, because without hours
  worked it gives part-timers the full rate (151 bn of relief on the panel vs ~75 bn official).
  Lesson: costings that depend on hourly pay must use a full-time-equivalent distribution.
  Patrick chose a linear relief to 2.5 SMIC (SMIC rate −4.05 pts, no floor): the trap falls
  from 0.54 to 0.24 per euro for ~2.1 bn, costed on Insee's EQTP distribution.

- **AI capture is an assumption, not a finding (2026-12-23).** No source gives the share of AI gains
  France captures or how reforms raise it. Employment protection has the best evidence, so it took
  over the weight of unemployment insurance, which has none. Readers now see low / central / high. In the central
  band this moves 2040 debt by about 2 points; in the optimistic band it decides whether the supply
  shock passes the debt-stabilisation test. The starting share (0.62) matters most for the gap to
  the status quo (`docs/AI_CAPTURE.md`).

## Open questions

- Household table:
  - top pensions are clamped, not calibrated (DREES EIR 2020 distribution to use);
  - the panel's IFI matches the yield with too few, too rich payers (wealth tail too heavy);
  - the 30 bn of rents is probably net, passed as gross;
  - capital income (~266 bn) has no target;
  - the RGDU lever's supply effect is now 0.10 % of GDP (Bozio-Wasmer: ~10k FTE plus uncertain
    wage gains); its main benefit, better pay progression, is not modelled.
- Should the flagship package keep the Chile switch, given it now decides the result? Or should
  Équinoxe, Sweden or a slower switch be the default? This is Patrick's call. The same question
  applies to CapiModel's intro ladder.
- `RATE_STAR` 3.5 % vs a 10-year OAT near 4.5 %: is the base rate too low? (AFT data check.)
- Missing pieces:
  - the Commission's DSM stress tests (r − g +1 pt; a one-year financial shock);
  - a per-year interest-snowball decomposition;
  - VAT incidence by worker, retiree and capital owner;
  - leakage that rises with the rate for very large tax rises.
- Lever yields (VAT 5.6, CSG 11.2 Md€/pt) still differ from the sourced 7.5 / 17. To align them in
  the parameter-catalogue PR.
- Backlog:
  - lever-id validation;
  - HLM is ignored unless mode 3;
  - the age-erosion sign below 64;
  - the Équinoxe split in mode 3;
  - a time-varying growth path.
