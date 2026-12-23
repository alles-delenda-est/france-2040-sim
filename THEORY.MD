# THEORY — France 2040 simulator

*Why the model is built this way, and what we have learned. For the method, results and decisions, read
[docs/METHODOLOGIE.md](docs/METHODOLOGIE.md).*

## Problem thesis

France 2040 is a campaign Atlas. It shows what a package of reforms (tax, labour, housing, pensions,
public spending) does to France's public finances and households from 2026 to 2056. Its value depends on
one thing: **the comparison has to be honest**. A package looks good or bad only relative to a
reference path. That reference must not contain savings nobody has voted for, and every euro a measure
"saves" has to come from somewhere identifiable. The first version broke these rules: the reference
exploded, pensions were missing from the debt path, and the funded-pension transition was 35–100 times
too small.

## Operating theory

- **The reference path decides the headline.** A package is scored against "no new policy", by default
  the Commission's no-policy-change path. The government's plan is shown for comparison only. Every
  scenario is compared with a reference computed under the **same** assumptions (`reference_key`).
- **Interest is the amplifier.** Deficit → debt → premium → higher rate on all refinanced debt. The
  premium mainly decides how badly the *status quo* explodes; a package that keeps debt near today's
  level is barely affected.
- **Three assumptions carry the flagship.** Its central result (64 % of GDP of debt in 2040) rests on
  growth effects of the reforms (about 4 % of GDP), assumed spending savings, and AI gains (about 2.3 %).
  In the central band debt stabilises even with none of the savings (about 70 % of GDP in 2056). At the
  prudent floor, with no growth effect and no AI, it stabilises only if about 56 % of the savings are
  delivered: with half of them it fails. Growth and savings are therefore substitutes: the package fails when both disappoint.
- **Pensions are the swing factor.** The Chile switch diverts all contributions from 2027 while the State
  keeps paying legacy pensions. The transition debt is never repaid within the horizon. Adding
  it to Équinoxe raises debt in every case.
- **How the switch is financed changes the macro, not just the label.** Borrowing defers the cost into
  the interest snowball. A tax pays as you go, but at rates never observed (about 51 VAT points or
  23 CSG points in 2027).
- **Who pays and how much are two different calculations.** Budget yields give *how much*;
  policyengine-fr gives *who pays*. The household table is only as good as the panel's top tail and its
  tax inputs. A revenue-neutral swap such as the land tax looks neutral only if *every* tax it abolishes
  is in the panel.
- **Reduced forms are curve fits.** The pension module replays CapiModel's own flows and must be refitted
  whenever CapiModel changes.

## Strategy

1. Fix honesty problems before adding features. One concern per PR, reviewed by Patrick.
2. Catalogue every economic parameter with a source or an "assumption" flag. Where no source gives a
   value, show a central case **and** options the reader can compare. Patrick picks the central value.
3. Show sensitivity rather than hide it: floor, stress view, premium presets, financing options, AI
   options, wage pass-through.
4. Keep the upstream models (CapiModel, policyengine-fr, budget_fr_sim_test) authoritative. Port their
   results; do not re-derive them.
5. Make documentation fail loudly. Tables and quoted parameter values are generated or tested, because
   hand-copied figures went out of date within five days.

## Key discoveries

- **A gross saving is not a saving.** Cutting a taxable pension also cuts income tax and CSG: 20 % of the
  saving on average, 38 % on high pensions. Booking it gross made the flagship pass the floor. Ask of
  every euro saved: what does the State stop collecting?
- **The first reference explosion came from interest** (rate 4.38 % on 3,620 Md€), not from policy. It
  still explodes today, but for a documented reason: r > g with an ageing drift and a debt premium.
- **The government plan contains about 3 points of GDP of unvoted effort.** Measuring a package against it
  would count that effort twice.
- **CapiModel double-counted its earmarked resources.** Once fixed, the Chile transition no longer pays
  for itself. That moved the flagship to Équinoxe. Calibrate only against GitHub `main`: a stale local copy
  had been used first.
- **The top 0.1 % "gain" was a panel artefact.** Unrealistic pensions and rents hid taxes missing from the
  panel; two errors had cancelled out. Fixing one alone made the result worse.
- **Costings that depend on hourly pay need a full-time-equivalent distribution.** The minimum-wage lever
  was announced at 2.4 bn and really cost about 32 bn as first defined. It was redefined (about 2.1 bn).
- **AI capture is an assumption, not a finding.** No source gives the share of AI gains France captures,
  or how reforms raise it. Employment protection has the best evidence, so it took over the weight of
  unemployment insurance, which has none.
- **The largest growth driver was the least documented (2026-12-23).** The reform growth coefficients date
  from the first commit, are not in the catalogue and were labelled "sourced". Tax cuts raise growth in
  the packages, but their VAT and CSG rises do not lower it (only the transition tax does). With
  budget_fr_sim_test's values the flagship's 2040 debt goes from 60 % to about 65 % of GDP, or 72 % without
  the housing, energy and immigration effects, which have no equivalent there. The central conclusion holds.

## Open questions

- **Growth coefficients:** which source for each? Labour taxes can use policyengine-fr's labour-supply
  responses with budget_fr_sim_test's conversion to GDP. For corporate tax
  (0.20 here, 0.04 there) the evidence review recommends 0.10, not yet adopted. Housing, energy and immigration have no equivalent in the linked models.
- **AI:** should readers be able to vary the starting share (0.62)? Deferred. It matters mainly for the
  gap to the status quo.
- **Household table:** it leaves out the Équinoxe pension cuts (20.5 bn a year) and the higher retirement
  age, so it understates losses among high pensions. Capital income, rents and IFI are not yet calibrated (PR `#26`). The main benefit
  expected from the minimum-wage reform, better pay progression, is not modelled.
- **Crises:** the premium is smooth. The Commission's stress tests (r − g +1 point; a one-year shock) are
  not implemented.
- **Growth path:** constant 1.1 %, above the Commission's short-term forecast.
- Smaller items: lever-id validation; HLM sales ignored outside the Chile mode; sign of the age erosion
  below 64; Équinoxe split in Chile mode; tax leakage that rises with the rate.
