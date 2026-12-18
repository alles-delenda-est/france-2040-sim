# France 2040 Cross-Repo Status & Merge Map

> Single-source coordination tracker across all 6 linked repositories (**as of 2026-12-18**).
> Always land **upstream** (`CapiModel`, `policyengine-fr`) before re-exporting or refitting **downstream** (`budget_fr_sim_test`, `france-2040-sim`).
> Human-in-the-loop rule: Patrick reviews and merges every PR against `main`.

## Dependency Graph

```text
LVTShift (clean) ──┬──► policyengine-fr ──┬──► budget_fr_sim_test
                   │                      └──► france-2040-sim
CapiModel ─────────┴─────────────────────────► france-2040-sim

weekend-review (standalone audit log & process rules)
```

---

## Merge & Action Queue Across All 6 Repos

| Order | Repo | PRs | Action / Gate |
|---|---|---|---|
| **0** | `alles-delenda-est/LVTShift` | *(none)* | Clean; `#91` (`docs/france-2040-integration`) already merged. |
| **1** | `alles-delenda-est/weekend-review` | `#1`, `#2` | Pure docs/process PRs; ready to merge anytime. |
| **2** | `alles-delenda-est/CapiModel` | `#69`, `#70`, `#71`, `#73` | **Merge `#69` + `#70` together** (single-pocket conservation + CPI indexing; `#70` will need a quick doc/test conflict resolution on `CapiModel_overview.md`, `tests/introPage-data.test.js`, `tests/kpi-fixes.test.js` once `#69` lands). Merge `#71` (`swedenMode` divisor `W_t` fixed, 405/405 passed) and `#73` (CI workflow). |
| **3** | `alles-delenda-est/policyengine-fr` | `#60`, `#61`, `#63`, `#58`, `#59` | Merge `#60` -> rebase & re-export snapshot on `#61` -> merge `#61`. Merge `#63` (RGDU 2026 + AF/QF/RGDU factories; `complement_degressif`, BMAF Q1, 2026 refs & docs fixed; 257 YAML + 160 pytest). Merge `#58` and `#59` (rebased onto `main`). |
| **4** | `alles-delenda-est/budget_fr_sim_test` | `#74`–`#80` | Merge `#77`, `#74`, `#79`. Merge `#75`, then retarget & merge `#76`. After `policyengine-fr #60` & `#61` land, re-run `npm run sync:microsim -- main` on `#80` and merge `#80`. Finish/close draft `#78`. |
| **5** | `alles-delenda-est/france-2040-sim` | `#1`–`#7`, CI/status PR | Merge CI/status PR (`ci.yml` + this doc) and remediation `#1` → `#2` → `#3` → `#4` → `#5` (bodies on `#4`/`#5` aligned with code). **Hold `#6` & `#7`:** refit `#6` against **post-`CapiModel #69/#70`**, then merge `#6` → `#7`. |

---

## Remaining `france-2040-sim` Remediation & Feature Milestones

After `#1`–`#7` land, three planned workstreams remain before removing the pre-alpha banner:

1. **Single parameter catalogue (reconciled with `budget_fr_sim_test` & `policyengine-fr`):**
   - Reconcile `tva_normal` (`5.6` vs DG Trésor `7.5 Md€/pt`), `age_legal` (`9.5` vs `4.95 Md€/yr`), asymmetric behavioural erosion slopes, and source/bound the sovereign risk premium (`+3 bp/pt`, `+400 bp` cap).
   - Remove the silent `0.92 * max_rent` clamp in `lvt_housing.py` (report any funding shortfall explicitly).
2. **Tier-3 haircut & floor stress views:**
   - Apply the decided **50 %** Tier-3 count at the `Prudent / AI = 0` floor plus a **0 %** Tier-3 stress view.
   - Ensure `tier_breakdown_2040_md` labels units accurately and does not double-count AI supply stabilisers already present in the reference.
3. **Real multi-child `policyengine-fr` household bridge:**
   - Build couples and dependent children in `policyengine_bridge.py` (`enfants: []` currently gives 0 € family-reform incidence), wire `ir_abattement_pensions` (`#26`), align `salaire_brut` / `pension_retraite`, and consume merged `policyengine-fr #63` natively.
