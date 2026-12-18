# France 2040 Ecosystem Status

> Current state of the 6 linked repositories, **as of 2026-12-18**. Update this page when a PR in the table below lands or a new one opens; it records where things stand, not a merge plan.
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
| `CapiModel` | none | `#69` single-pocket conservation (Chile mode), `#70` CPI indexing of nominal transfers, `#71` employer contributions + Sweden parity in the individual view, `#73` CI (all 18 Dec). |
| `policyengine-fr` | none | `#60` employer-contribution factory + positive pension/ARE knots, `#61` taxe foncière / THRS calibration, `#63` 2026 RGDU and enacted social parameters, `#58` rents-fixed simplification, `#59` LVTShift yields watcher (all 18 Dec). Snapshot `main` = `20ec262`. |
| `budget_fr_sim_test` | `#80` snapshot re-sync to `policyengine-fr@20ec262` + watcher + docs (High risk, awaiting review); `#78` draft, status merge into « estimé », to be rebuilt last | `#74` December 2026 parameter review, `#75`/`#76` LVT re-pin and exact tiers, `#77` branch-from-main docs, `#79` interpolation sign fix (all 18 Dec). |
| `france-2040-sim` | `#8` this CI workflow + page; `#13` base issuance rate 3.5 % → 3.75 % (High risk, awaiting Patrick's decision) | Remediation stack `#1`–`#5`, Chile transition calibrated to CapiModel `#6`, financing choice `#7`, graduated VAT/CSG `#9`, sovereign-premium presets `#10`, Équinoxe flagship `#11`, VAT base broadening `#12` (all 18 Dec). |

## `france-2040-sim`: still pre-alpha

The README banner stays until the headline results are re-run and checked against the merged fixes (condition set in [`REVIEW_2026-12-17.md`](REVIEW_2026-12-17.md)). Work remaining from that review's PR stack and later findings:

1. **Single parameter catalogue** (review item 5): take yields from `budget_fr_sim_test`; reconcile `tva_normal` (5.6 vs DG Trésor 7.5 Md€/pt) and `age_legal` (9.5 vs 4.95 Md€/yr); source and bound the sovereign premium slope.
2. **Tier-3 haircut at the floor + 0 % stress view** (review item 6), with band multipliers labelled and no double-counting of supply stabilisers already in the reference.
3. **Honest tier labels** (review item 7): tier 1 → "static costing"; spec clean-up.
4. **`lvt_housing.py`**: remove the silent `0.92 * max_rent` clamp and report any funding shortfall.
5. **Household bridge**: `policyengine_bridge.py` builds single-adult households only (`"enfants": []`), so family reforms show 0 € incidence. Build couples and children, align `salaire_brut` / `pension_retraite`, and use `policyengine-fr #63` natively.
6. **Re-run and check headline results**, then remove the pre-alpha banner.

## Watchers and scheduled jobs

- `budget_fr_sim_test`: daily `lvt-yields-watch.yml`; `microsim-snapshot-watch.yml` once `#80` lands.
- `policyengine-fr`: daily LVTShift `yields.json` watch (`#59`).
- The 8-hourly France 2040 cloud PR reviewer is to be switched off once `#8` and `#13` are resolved.
