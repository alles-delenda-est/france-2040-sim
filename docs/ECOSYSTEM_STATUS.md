# France 2040 Ecosystem Status

> Current state of the 7 linked repositories, **as of 2026-12-28**. Update this page when a PR in the table below lands or a new one opens; it records where things stand, not a merge plan.
> Rule: land changes **upstream** (`LVTShift`, `CapiModel`, `policyengine-fr`) before re-exporting or refitting **downstream** (`budget_fr_sim_test`, `france-2040-sim`).
> Patrick reviews and merges every PR against `main`.

## Dependency graph

```text
LVTShift ──┬──► policyengine-fr ──┬──► budget_fr_sim_test ──► france-2040-sim (economic assumptions)
           │                      └──► france-2040-sim
CapiModel ─┴─────────────────────────► france-2040-sim

weekend-review (standalone audit log & process rules)
```

## Status by repository

| Repo | Open PRs | Recently landed (Dec 2026) |
|---|---|---|
| `LVTShift` | none | `#91` France 2040 integration note (17 Dec); `#92` site claims for the ten new territories. |
| `weekend-review` | none | `#1` review process, `#2` routine-disabled note, `#3` LVTShift total corrected. |
| `CapiModel` | none | `#69`–`#71`, `#73`, `#75`, `#76` (18–20 Dec); `#77`–`#79` Équinoxe 2025 total, pension allowance counted once, risk margin on refinanced debt only (24 Dec; the Chile variant here is fitted on `#78`); `#80` « Équinoxe 2025 » everywhere, `#81` the crisis year counts pensions only, `#82` (25 Dec). |
| `policyengine-fr` | none | `#74`–`#78` (28 Dec): families with the household file of `5a0bb75` and child support by number of children; students living alone; wealth tax by bracket; same law for a later year; housing deduction and isolation increase of the RSA and in-work benefit; `#72`, `#73` (27 Dec): RSA and prime d'activité set on families paid, tests (not pinned here: no effect on the panel used by the Atlas); `#68`–`#71` (27 Dec): flat-tax base, Insee 2024 targets, household population built here, disability and family benefits, tax-return deductions, care homes; `#58`–`#61`, `#63` (18 Dec); `#64`–`#66` (21 Dec); `#67` income-tax response: two errors. This repo pins `ec7c703` (28 Dec, `#78`); the older household table moves by 0.1 point at most. |
| `budget_fr_sim_test` | none | `#107`, `#108` (27 Dec): effect of measures on poverty hidden, household results from the new population; `#74`–`#80`, `#82`, `#84`, `#85` (18–23 Dec); `#86`–`#97` shared assumptions, common no-reform path and crisis rule, most France 2040 measures; `#100`, `#104`–`#106` (25 Dec), the last with the CSG effect on hours. |
| `france-2040-sim` | none | See below. |
| `Destinie-test-engine` (private) | `#1` jobs and pay by family against Destinie 2 | First comparison of the population (26 Dec). |

## `france-2040-sim`: what landed

| PRs | Date | Content |
|---|---|---|
| `#1`–`#5` | 18 Dec | Fixes from the external review: demand sign, pensions in the debt path, reference path, pension tax allowance |
| `#6`, `#7`, `#9`, `#11`, `#12` | 18 Dec | Chile transition calibrated to CapiModel; borrowing, VAT or CSG financing; Équinoxe 2025 flagship; reduced-rate removal |
| `#10`, `#13` | 18 Dec | Risk premium without cap; base rate 3.75 % |
| `#8`, `#14`, `#17`–`#20` | 18–20 Dec | CI (including the policyengine-fr tests), pre-alpha banners removed, export refuses to drop the household table, mobile layout |
| `#15`, `#16` | 19 Dec | Parameter catalogue, 50 % haircut on assumed savings in the severe case, land-tax ceiling reported; couples and children in the household engine |
| `#21`–`#24` | 23 Dec | Complete household table, realistic top tail, IFI / transfer duties / second-home tax, wage pass-through options |
| `#25`, `#27` | 23 Dec | Linear minimum-wage relief (about 2.1 bn); AI-capture options |
| `#30`–`#53` | 25 Dec | Pension cuts and VAT indexation in the household table; net tax yields; common no-reform path, borrowing rate and crisis rule; health savings at their real size; values read from the budget simulator's shared file; phone layout |
| `#54` | 25 Dec | CSG: full effect on hours, 0.3 % avoidance |
| `#26`, `#56`, `#59` | 27 Dec | Household panel: capital income 68 Md€, wealth tax by bracket, top wages, gross pay; parameters confirmed by Patrick |
| `#58`, `#60`–`#62` | 27 Dec | New household population, from Insee's tables; used by `policyengine-fr`, not yet by the Atlas |
| `#65`–`#67` | 28 Dec | Families: work, pay, diploma and housing by number of children (`policyengine-fr` names commit `5a0bb75`: never rewrite it); population corrections (retirement by career, property, living arrangements, care homes, jobs, savings); households linked with the accounts, Atlas section, backtest, uncertainty study, cost of a crisis |
| `#68`–`#72` | 28–29 Dec | Backtest corrections, goals for 2040, growth reforms, rents, legal age that follows life expectancy |
| branch `fix/low-income-tenants` | 29 Dec | Homes by income, records for large properties. `policyengine-fr` will name commit `b0aca6d`: merge with a merge commit, never rewrite it |

Current results are in [`METHODOLOGIE.md`](METHODOLOGIE.md), section 2. They are generated from the export and
are not repeated here.

Next:
- Rebuild `policyengine-fr`'s household file from the corrected population (it still holds the one of `5a0bb75`), then set again the shares of entitled families paid each benefit.
- No-reform growth after 2034: 1.05 % a year in the accounts, 0.7 then 0.4 % from the simulated population, 0.8 then 0.3 % at the COR (June 2026). Same path in `budget_fr_sim_test`.
- Goals for 2040: no mix of today's levers reaches all four ([`GOALS.md`](GOALS.md)). Competition in services and work of the under-25s are levers ([`GROWTH_REFORMS_REVIEW.md`](GROWTH_REFORMS_REVIEW.md)); rents are in the household results ([`RENTS.md`](RENTS.md)).
- Backtest: too few jobs, a top 1 % share that does not rise ([`BACKTEST.md`](BACKTEST.md)); a blind test on 2006-2015.
- One household population: move this repository's panel to `policyengine-fr`'s population, built here, which has the right number of pensioners (15.0 M in the panel, 17.2 M in DREES).
- One budget engine: the budget simulator now covers most levers of the France 2040 packages (`#93`, `#95`–`#97`). Still missing there: housing, dismissal rules, education
  reallocation, immigration, social-housing sales, the Swedish variant and the land-tax tiers. Once these are in, the packages can link to it.
- Open calibration questions: [`OPEN_CALIBRATION_ITEMS.md`](OPEN_CALIBRATION_ITEMS.md).

## Watchers and scheduled jobs

- `budget_fr_sim_test`: daily `lvt-yields-watch.yml` and `microsim-snapshot-watch.yml`.
- `policyengine-fr`: daily LVTShift `yields.json` watch (`#59`).
- `france-2040-sim`: CI on every PR and on `main` (`#8`); daily `shared-assumptions-watch.yml` (values of `budget_fr_sim_test`).
- The 8-hourly France 2040 cloud PR reviewer was switched off on 18 Dec 2026; its tracker issues are closed.
