# The repositories and how they fit together

State on 31 December 2026. Pull requests are not listed here: each repository shows its own.

```text
LVTShift ──┬──► policyengine-fr ──┬──► budget_fr_sim_test ──► france-2040-sim (economic values)
           │        ▲             └──► france-2040-sim (tax and benefit law)
CapiModel ─┴────────│───────────────► france-2040-sim (Chile variant)
                    └── household file built by france-2040-sim
Destinie-test-engine (private) ··· compares the population with Insee's Destinie 2
```

| Repository | What it does | What it gives to others |
|---|---|---|
| `france-2040-sim` | Simulated households followed year by year, linked with the public accounts; the Atlas | The household file of 2026 (`python -m france_2040.population.export`), copied by `policyengine-fr` |
| `policyengine-fr` | Tax and benefit law, applied to households | The law. This repository uses the commit pinned in `pyproject.toml` |
| `budget_fr_sim_test` | Public budget simulator for the public, without households followed over time | Growth effects, yields, no-reform path: `economic-assumptions.json`, copied here at a pinned commit |
| `LVTShift` | Land value tax by municipality | `yields.json`, read by `policyengine-fr` and `budget_fr_sim_test` |
| `CapiModel` | Move from pay-as-you-go to funded pensions | Figures to which the Chile variant is fitted |
| `Destinie-test-engine` | Tests against Insee's model. Its sample is never published; only totals of 100 people or more leave it | Checks only |

**Changes start upstream.** An economic value is changed in `budget_fr_sim_test`, then copied here. A rule of tax law is changed in `policyengine-fr`, then the pin is moved. Never the other way round.

**Watchers.** `budget_fr_sim_test` checks every day whether `LVTShift` and `policyengine-fr` have moved; `policyengine-fr` does so for `LVTShift`; here, `shared-assumptions-watch.yml` does so for `budget_fr_sim_test`.

**Still separate.**

- `policyengine-fr` holds a copy of the household file, and `budget_fr_sim_test` a snapshot of what `policyengine-fr` finds with it. They follow with a delay: a correction of the population reaches them only when the copies are made again.
- The Atlas also keeps the older panel of 40,000 households (31.7 million, against 31.98 here), used for the export's tests and a few tables of the Chile variant. No published result of a package depends on it any more.

Current results: [METHODOLOGIE](METHODOLOGIE.md), section 2. Choices left open: [OPEN_CHOICES](OPEN_CHOICES.md). Sources to check: [OPEN_CALIBRATION_ITEMS](OPEN_CALIBRATION_ITEMS.md).
