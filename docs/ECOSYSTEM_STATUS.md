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

## `france-2040-sim`: pre-alpha banners removed (2026-12-19)

All the fixes required by [`REVIEW_2026-12-17.md`](REVIEW_2026-12-17.md) are merged (`#1`–`#16`), so
the README and UI pre-alpha banners have been removed. The warning about over-optimistic official
projections stays.

- `#15`: single parameter catalogue reconciled with `budget_fr_sim_test`, Tier-3 haircut at the floor
  (50 %) with a 0 % stress view, honest tier labels, LVT ceiling reported. Review fixes:
  - the LVT ceiling is back at 92 % of land rent, now reported as a shortfall (at 99.5 % the rate
    could reach ~700 % of land value a year);
  - the risk-premium slope is read from the catalogue;
  - « Dette stabilisée » replaces « Solvable », with the criterion shown.
- `#16`: couples and children in the `policyengine-fr` bridge, and the `#26` pension allowance. Review
  fix: the composite reform kept only the last parameter change. The flagship microsimulation went
  from −43.6 bn (taxe foncière abolished without the LVT that replaces it) to +35.2 bn.

Headline, flagship (`paquet_complet_2040`), Commission reference, 2056:
- central: +4.75 % / 0 %;
- floor (AI = 0, σ = 0, T3 = 50 %): −2.58 % / 97.8 % (debt stabilised);
- stress (T3 = 0 %): −7.65 % / 157.8 %.

Open:
- CI does not install `policyengine-fr`, so the bridge tests run only locally.
- The top decile's small loss (−0.28 % of income, against −2.7 to −3.8 % for D1–D9) comes from the
  LVT S3_IFI scenario's IFI abolition. To be checked before quoting decile results.

## Watchers and scheduled jobs

- `budget_fr_sim_test`: daily `lvt-yields-watch.yml` and `microsim-snapshot-watch.yml`.
- `policyengine-fr`: daily LVTShift `yields.json` watch (`#59`).
- `france-2040-sim`: CI on every PR and on `main` (`#8`).
- The 8-hourly France 2040 cloud PR reviewer was switched off on 18 Dec 2026; its tracker issues are closed.
