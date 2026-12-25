# CLAUDE.md — `france-2040-sim`

## Architecture
- `src/france_2040/config.py`: Canonical constants (`N_HOUSEHOLDS = 31_700_000`, `N_SAMPLE = 40_000`, `2026–2056` + `2057–2075` tail).
- `src/france_2040/levers.py`: 26-lever catalogue with explicit `tier` (`1`, `2`, `3`), `financement` rule, and primary citations.
- `src/france_2040/adapters/`: `CalibrationSourceAdapter` protocol and open `PublishedTablesAdapter` (with clean interface for future CASD/Quetelet microdata).
- `src/france_2040/panel/`: Stratified 40k allocator (Bankier/Bethel), quantile-placed copula generator, Deville–Särndal raker, and 2026–2056 longitudinal transitions.
- `src/france_2040/tax_benefit/`: Canonical bridge importing `policyengine-fr` directly (no duplicated French tax-benefit statutes).
- `src/france_2040/macro/`:
  - `ai_productivity.py`: Transitory saturating AI TFP ramp (`Prudent / Central / Ambitieux / AI=0`) × capture rate `Φ` (0.72 status quo, read from `budget_fr_sim_test`, capped at 0.85; ~0.83 is the most the levers can reach).
  - `growth_effects.py`: low / central / high effect of each reform on GDP; tax rises cost growth; no gains in the very pessimistic case.
  - `lvt_housing.py`: Mode (a) equal-yield & Mode (b) incremental LVT with exact post-capitalisation base solver & `absorption_loyers` coupled to PLU/ZAN deregulation.
  - `pensions.py`: Single-pocket `CapiModel` port + CPI-indexed transfers + ESA 2010 HLM/CDC financing classification + `2057–2075` macro solvency tail.
  - `apu_e1_e12.py`: 3-bloc Maastricht APU E1–E12 loop (`M = 8.45y`, `β = 3 bp/pt`) & exact cause decomposition (`< 1e-6`).
- `src/france_2040/shared_assumptions.py`: economic values read from `budget_fr_sim_test`, their source (`data/economic-assumptions.json`, exact copy at a pinned commit). Never retype or edit them here: change them there, then `python -m france_2040.sync_shared_assumptions <commit>`.
- `src/france_2040/engine_comparison.py`: the same simple reforms in both models; every difference is listed with its cause.
- `web/`: React 19 + Vite 7 Campaign Atlas rendering the deterministic export (no Monte Carlo) and displaying T1/T2/T3 badges on every lever.
- `web/src/decisions.json`: the decision register, shown on the Atlas and in `docs/METHODOLOGIE.md`.
- `src/france_2040/doc_tables.py`: writes the result, assumption and decision tables in `docs/`.

## Setup and checks
- Install: `pip install -e ".[microsim,dev]"` (policyengine-fr is pinned in `pyproject.toml`).
- Checks: `ruff format --check src tests`, `ruff check src tests`, `pytest -q`, `cd web && npm run build`.
- Export: `python -m france_2040.cli --out web/public/data/atlas-export.json`. It must print
  `policyengine-fr: actif`; it refuses to run without policyengine-fr unless `--skip-microsim`
  is passed on purpose (the Atlas would then lose its household decile table).

## Documentation (keep it current in the same PR)
- When a modelling decision is made or changed: update `web/src/decisions.json` (public French text), then the
  text of `docs/METHODOLOGIE.md` and the technical note concerned.
- When results change: rebuild the export, then run `python -m france_2040.doc_tables`.
  `tests/test_docs_current.py` fails if a table, a quoted parameter value or a link is out of date.
- Figures quoted in running text are not all checked by the test: re-read them when results move.

## Rules
- Never merge restricted microdata (`data/restricted/`) into the repository.
- Never double-count EPL, AI public-sector productivity, or LVT tax-swap efficiency across modules.
- Always display the very pessimistic case (`sigma_zero_floor`) side by side; never call it "prudent" or "cautious".
- Enforce the `≥ 30` unweighted records reporting guard.
