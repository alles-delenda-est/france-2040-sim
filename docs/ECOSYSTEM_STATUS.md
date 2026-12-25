# France 2040 Ecosystem Status

> Current state of the 6 linked repositories, **as of 2026-12-25**. Update this page when a PR in the table below lands or a new one opens; it records where things stand, not a merge plan.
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
| `CapiModel` | `#80` (« Équinoxe 2025 »), then `#81` (the crisis year counts pensions only) | `#69` single-pocket conservation (Chile mode), `#70` CPI indexing of nominal transfers, `#71` employer contributions + Sweden parity, `#73` CI (18 Dec); `#75` deploy workflow, `#76` mobile layout (20 Dec); `#77` Équinoxe 2025 total, `#78` 10 % pension allowance counted once (24 Dec; the Chile variant here is fitted on it), `#79` risk margin charged on refinanced debt instead of a flat 4 % a year (24 Dec; crisis dates compared in [DECISION_NO_REFORM_PATH](DECISION_NO_REFORM_PATH.md)). |
| `policyengine-fr` | `#67` (income-tax response: two errors) | `#58`–`#61`, `#63` (18 Dec); `#64` favicon, `#65`/`#66` policyengine-core 3.49.31 and new fixtures (21 Dec). This repo still pins `20ec262` (18 Dec): bump on purpose, then rebuild the export. `#67` changes no figure here. |
| `budget_fr_sim_test` | A series to merge in order, without squashing: `#86` shared assumptions, `#87` corporate tax, `#88` VAT indexation, `#90` no-reform path, `#91` crisis rule, `#92` income-tax avoidance, `#93` nine France 2040 measures, `#94` 1, 5, 10 and 30-year table, `#95` energy, inheritance and wealth taxes and tax breaks, `#96` AI gains and energy reform, `#97` funded pensions. This repository reads a commit of `#92`: merge them first. `#89` (year 10, links) is independent | `#74`–`#80` (18–19 Dec); `#82` two kinds of estimate, `#84` unemployment by channel, `#85` lower income-tax growth effect (23 Dec). |
| `france-2040-sim` | A series to merge in order: `#30`–`#33`, `#35`–`#47`, `#48` common no-reform path and crisis rule, `#49` health savings at their real size. `#34` (phone layout) is independent. `#26` draft (panel top tail calibrated to DGFiP) also starts from `#47` | See below. |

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

Current results are in [`METHODOLOGIE.md`](METHODOLOGIE.md), section 2. They are generated from the export and
are not repeated here.

Next:
- `#26` and the common no-reform path both start from `#47` and both rebuild the export: whichever comes second must be rebuilt on the first.
- One household population: move this repository's panel to `policyengine-fr` once `#26` is settled, since both change it.
- One budget engine: the budget simulator now covers most levers of the France 2040 packages (`#93`, `#95`–`#97`). Still missing there: housing, dismissal rules, education
  reallocation, immigration, social-housing sales, the Swedish variant and the land-tax tiers. Once these are in, the packages can link to it.
- Open calibration questions: [`OPEN_CALIBRATION_ITEMS.md`](OPEN_CALIBRATION_ITEMS.md).

## Watchers and scheduled jobs

- `budget_fr_sim_test`: daily `lvt-yields-watch.yml` and `microsim-snapshot-watch.yml`.
- `policyengine-fr`: daily LVTShift `yields.json` watch (`#59`).
- `france-2040-sim`: CI on every PR and on `main` (`#8`); daily `shared-assumptions-watch.yml` (values of `budget_fr_sim_test`).
- The 8-hourly France 2040 cloud PR reviewer was switched off on 18 Dec 2026; its tracker issues are closed.
