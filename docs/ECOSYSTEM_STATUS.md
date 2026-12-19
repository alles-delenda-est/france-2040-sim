# France 2040 Ecosystem Status

> Current state of the 6 linked repositories, **as of 2026-12-19**. Update this page when a PR in the table below lands or a new one opens; it records where things stand, not a merge plan.
> Rule: land changes **upstream** (`LVTShift`, `CapiModel`, `policyengine-fr`) before re-exporting or refitting **downstream** (`budget_fr_sim_test`, `france-2040-sim`).
> Patrick reviews and merges every PR against `main`.

## Dependency graph

```text
LVTShift ──┬──► policyengine-fr ──┬──► budget_fr_sim_test
           │                      └──► france-2040-sim
CapiModel ─┴─────────────────────────► france-2040-sim

weekend-review (standalone audit log & process rules)
```

## Status by repository

| Repo | Open PRs | Recently landed (Dec 2026) |
|---|---|---|
| `LVTShift` | none | `#91` France 2040 integration note (17 Dec). |
| `weekend-review` | none | `#1` review process, `#2` routine-disabled note, `#3` LVTShift total corrected. |
| `CapiModel` | `#75` (`fix/deploy-workflow-secret-check`, fixes workflow secret condition evaluation) | `#69` single-pocket conservation (Chile mode), `#70` CPI indexing of nominal transfers, `#71` employer contributions + Sweden parity in the individual view, `#73` CI (all 18 Dec). |
| `policyengine-fr` | none | `#60` employer-contribution factory + positive pension/ARE knots, `#61` taxe foncière / THRS calibration, `#63` 2026 RGDU and enacted social parameters, `#58` rents-fixed simplification, `#59` LVTShift yields watcher (all 18 Dec). Snapshot `main` = `20ec262`. |
| `budget_fr_sim_test` | `#78` draft (`chore/statut-estimation`, rebased onto `main` and verified) | `#74` December 2026 parameter review, `#75`/`#76` LVT re-pin and exact tiers, `#77` branch-from-main docs, `#79` interpolation sign fix, `#80` snapshot re-sync to `policyengine-fr@20ec262` + watcher + docs (all 18 Dec). |
| `france-2040-sim` | `#15` (`feat/parameter-catalogue-and-floor-haircut`, items 1–4) + stacked multi-child `policyengine_bridge` PR (item 5) | Remediation stack `#1`–`#5`, Chile transition calibrated to CapiModel `#6`, financing choice `#7`, CI workflow + this page `#8`, graduated VAT/CSG `#9`, sovereign-premium presets `#10`, Équinoxe flagship `#11`, VAT base broadening `#12`, base issuance rate 3.5 % → 3.75 % `#13` (all 18 Dec). |

## `france-2040-sim`: still pre-alpha pending final review

The README and UI pre-alpha banners remain in place until Patrick reviews and merges `#15` + the stacked multi-child microsimulation PR (satisfying the condition set in [`REVIEW_2026-12-17.md`](REVIEW_2026-12-17.md)):

1. **Done in `#15` — Single parameter catalogue** (`src/france_2040/parameters.py`): yields reconciled with `budget_fr_sim_test` (`tva_normal` 7.5 Md€/pt, `age_legal` +4.95 / −3.90 Md€/yr, `cotis` 7.4 Md€/pt, `csg` 17.0 Md€/pt, `ir` 1.0 Md€/%, `is` 2.6 Md€/pt, `indexation_pensions` 4.35 Md€/pp, symmetric `ir_behavioural_erosion` 0.20, explicit `sourced` vs `assumption` tags).
2. **Done in `#15` — Tier-3 haircut at the floor (50 %) + 0 % stress view**, band multipliers (`0.65 / 1.0 / 1.35`) displayed in UI, and `tier2_macro_md` switched to `cause_supply_vs_ref_md` so baseline AI stabilisers are never double-counted.
3. **Done in `#15` — Honest tier labels** (`T1 · Chiffrage statutaire (barème / policyengine-fr)`) and `docs/PENSION_TRANSITION_CALIBRATION.md` synced to merged `CapiModel #69/#70`.
4. **Done in `#15` — `lvt_housing.py`**: removed the silent `0.92 * max_rent` clamp and added explicit `requested_yield_md`, `shortfall_md`, `max_rent_md`, and `ceiling_hit` reporting.
5. **Done in stacked bridge PR — Household bridge**: `policyengine_bridge.py` constructs couples (`is_couple`, 60/40 wage & pension split) and dependent children (`n_children`), wires `#26` `ir_abattement_pensions`, uses `policyengine-fr #63` factories natively, and regenerates `web/public/data/atlas-export.json`.
6. **Final gate (for Patrick)**: verify regenerated headline, floor (`AI=0, T3=50 %`), stress (`T3=0 %`), and microsimulation numbers, merge PRs, and remove the pre-alpha banners.

## Watchers and scheduled jobs

- `budget_fr_sim_test`: daily `lvt-yields-watch.yml` and `microsim-snapshot-watch.yml`.
- `policyengine-fr`: daily LVTShift `yields.json` watch (`#59`).
- `france-2040-sim`: CI on every PR and on `main` (`#8`).
- The 8-hourly France 2040 cloud PR reviewer was switched off on 18 Dec 2026; its tracker issues are closed.
