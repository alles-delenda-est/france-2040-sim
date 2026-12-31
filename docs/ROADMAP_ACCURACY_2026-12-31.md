# Accuracy & Quality Roadmap — Toward a Best-in-Class French Policy Simulator (2026-12-31)

> **Status:** Proposal for technical review by Claude Code and sign-off by Patrick before opening implementation PRs.
> **Scope:** Cross-ecosystem accuracy, empirical quality, and coherence across `france-2040-sim`, `policyengine-fr`, `budget_fr_sim_test`, `LVTShift`, `CapiModel`, `Destinie-test-engine`, `depense-publique-fonctions`, and `sim-ops`.
> **Decision already taken:** Prioritize **scientific accuracy, statutory completeness, and cross-repo coherence** first (Phase 1); defer web portal unification and interactive *"Simuler mon foyer"* UX to Phase 2.

---

## 1. Context & Strategic Pivot

Benchmarked against institutional and public gold standards — **IPP (`TAXIPP` / `LexImpact`)**, **INSEE (`INES` / `Destinie 2`)**, **OFCE (`e-mod.fr`)**, **DG Trésor (`Mésange` / `Saphir`)**, **PolicyEngine UK/US**, and the **Yale Budget Lab / CBO** — this ecosystem already possesses rare strengths that must be protected:

1. **Epistemological transparency:** Public `decisions.json`, explicit evidence tiers (`T1`/`T2`/`T3`, `sourcé` vs `estimé (analyse interne)`), documented unsourced assumptions ([METHODOLOGIE.md](METHODOLOGIE.md)), and 5,000-draw Monte Carlo uncertainty bands ([UNCERTAINTY.md](UNCERTAINTY.md)).
2. **Independent multi-oracle verification:** `policyengine-fr` validated `40/40` against DGFiP & `openfisca-france`; long-run pension spending cross-checked against INSEE's `Destinie 2` in GPL-3.0-isolated `Destinie-test-engine`; parcel-level LVT cross-checked against `LVTShift` with disclosure guards.
3. **Pre-registered out-of-sample validation:** Frozen `2006–2015` blind test ([BLIND_TEST.md](BLIND_TEST.md)) and `2015–2023` backtest ([BACKTEST.md](BACKTEST.md)).
4. **Integrated micro + macro + housing/LVT + pension-transition architecture** under deterministic CI and `CLAUDE.md §7` security/math sign-off gates.

### Why Pivot Now
PRs `#79`–`#83` substantially improved demographic accuracy (sex×age×place L1 errors down from `3.56M → 2.26M` in 2015–2023 and `3.56M → 2.41M` in 2006–2015, single-draw median noise halved). Yet the policy conclusions barely moved: full-package 2040 median living standard shifted `+3.4% → +3.7%` and linked debt `91.2% → 92.1%`, while **12 test tolerances** had to be widened across `#82`–`#83` as synthetic raking tightened.

Meanwhile, **first-order fiscal and distributional drivers worth 15–50 Md€/yr and ±15 pts of 2040 debt** remain simplified, unlinked, or out of scope. This roadmap focuses engineering effort on the highest-leverage accuracy and coherence gains.

---

## 2. Verified Ecosystem Baseline & Live Drift (`2026-12-31`)

| Repository | Remote `main` HEAD | Current Downstream Pin / Status | Concrete Drift Identified |
|---|---|---|---|
| `france-2040-sim` | `03c6ad4` (`#83`) | Pins `policyengine-fr @ 0924ab4`, `budget_fr_sim_test @ f9c3a71` | Internal split: headline Atlas debt/deficit still uses unlinked macro (`94.5%`) vs linked households (`92.1%`); `config.py:N_HOUSEHOLDS = 31_700_000` disagrees with `31.98M` households built in `population/households.py` (`~0.9%` drift on per-household euro outputs). |
| `policyengine-fr` | `0580d9f` (`#80`) | Pinned at `0924ab4` in `france-2040-sim` & `budget_fr_sim_test` | `census-households.csv.gz` still scaled to `31.7M`; docs/coverage updates `#80`–`#81` not yet repinned downstream. Statutory gaps: no VAT/excise, no `DMTG`, no self-employed (`BIC`/`BNC`/`BA`), no civil-service/special regimes, no `DOM`. |
| `budget_fr_sim_test` | `f9c3a71` (`#110`) | Synced into `france-2040-sim` (`2d3b1a95...`) | Pins `LVTShift @ de85827` (2026-11-25), 1 month behind `LVTShift` `main`; carries `96` parameters tagged `estimé (analyse interne)`. |
| `LVTShift` | `aa85236` (`#107`) | Pinned at `de85827` in `budget_fr_sim_test` | Disclosure fixes `#104`–`#107` (25 Dec) not yet refreshed into `budget_fr_sim_test`. |
| `CapiModel` | `5c26b74` (`#82`) | Single-preset calibration in `france-2040-sim` | `france-2040-sim` reproduces only one `CapiModel` configuration ([METHODOLOGIE.md](METHODOLOGIE.md)). |
| `Destinie-test-engine` *(private, GPL-3.0)* | `fc5b2d8` (`#1`) | Data-only oracle | Cleanly isolated; keep GPL boundary strictly data-only. |

---

## 3. Tier 1 — Immediate Accuracy & Coherence Priorities (Next 2–4 Weeks)

### W1. Unify `france-2040-sim` onto One Linked Micro-Macro Engine
- **Problem:** As noted in [METHODOLOGIE.md](METHODOLOGIE.md), the Atlas headline debt/deficit charts still render the **unlinked** macro engine while the household section renders the **linked** dynamic micro-macro run (`dynamic.json`), producing two slightly different debt trajectories for the same reform package (`94.5%` vs `92.1%` in 2040).
- **Target repos/files:** `france-2040-sim` (`src/france_2040/dynamic/`, `src/france_2040/cli.py`, `src/france_2040/doc_tables.py`, `web/src/components/ScenarioCharts.jsx`, `docs/DYNAMIC.md`, `docs/METHODOLOGIE.md`).
- **Scope:**
  1. Promote the linked micro-macro path to be the single canonical headline calculation for every published Atlas preset (debt, deficit, GDP, employment, and households all reconciled from one run).
  2. Keep the unlinked macro engine strictly as a documented decomposition/diagnostic cross-check (`engine_comparison.py`) and for the 5,000-draw Monte Carlo fan (with explicit reconciliation against the linked central path).
  3. Reconcile exact cause decomposition (`< 1e-6`) and update all generated tables and `web/src/decisions.json`.
- **Acceptance criteria:** Every preset shown on the Atlas has one consistent 2040 debt/deficit/GDP/household figure across all tabs and docs; `pytest -q` (incl. `test_docs_current.py`) and `web` build green.

### W2. Cross-Repo Pin & `N_HOUSEHOLDS` Harmonization + Automated Drift Guard
- **Problem:** Live drift between `31.7M` (`config.py:N_HOUSEHOLDS`, `policyengine-fr/census-households.csv.gz`) and `31.98M` (`T.households_2026()["all"].sum()` after `#83`), plus stale pins to `policyengine-fr` (`0924ab4` vs `0580d9f`) and `LVTShift` (`de85827` vs `aa85236`).
- **Target repos/files:**
  - `france-2040-sim`: reconcile `config.py:N_HOUSEHOLDS` (or derive it from `T.households_2026()["all"].sum()` and align `web_tables.py`, `uncertainty_report.py`, `adapters/published_tables.py`, `panel/allocation.py`); add defensive `np.maximum(total, 1e-9)` in `population/dynamics.py:_come_back`; document or refine second-order `- dies * enters` in `_homes_that_end`.
  - `policyengine-fr`: refresh `census-households.csv.gz` from updated `france-2040-sim` `main` (if desired) and re-run `openfisca-france` / DGFiP macro aggregate tests.
  - `budget_fr_sim_test`: bump `lvt-yields.json` pin from `de85827` to `aa85236` (`LVTShift` `main`) and refresh `microsim-snapshot.json` once `policyengine-fr` lands; re-export `economic-assumptions.json`.
  - `france-2040-sim`: re-pin `policyengine-fr` in `pyproject.toml` and run `sync_shared_assumptions` against the updated `budget_fr_sim_test` merge commit.
  - `sim-ops`: add a lightweight `scripts/check-ecosystem-pins.py` audit script (run manually or via scheduled check) reporting any stale commit pins, `N_HOUSEHOLDS` mismatches, or SHA-256 drift.
- **Acceptance criteria:** Zero stale pins across the 5 core repos; single consistent household count everywhere; `check-ecosystem-pins.py` exits `0`.

### W3. First-Order Fiscal & Distributional Accuracy Gaps (`policyengine-fr` + `france-2040-sim`)
Three high-impact omissions that directly change bottom-decile and 15-to-30-year distributional conclusions:
1. **VAT & excise (`TVA` / `TICPE`) household incidence:**
   - Model household consumption propensity by living-standard decile / age (INSEE *Budget de famille* 2017/2023 + national-accounts savings rate calibration) so VAT rate changes (`#5`) and excise reforms propagate directly into household disposable purchasing power and poverty rates.
   - Cross-check aggregate VAT revenue & decile effort rates against INSEE / IPP published *Budget de famille* incidence tables.
2. **Inheritance & gift tax (`DMTG`, CGI art. 777) connected to `dynamics.py` estates:**
   - `france-2040-sim/population/dynamics.py` already passes household, care-home, and `beside` estates on at death. Add statutory `DMTG` schedules (direct-line allowance `100 000 €`, progressive brackets `5%–45%`, life-insurance art. 990 I/757 B approximation clearly flagged) in `policyengine-fr` and wire into dynamic estate transfers.
   - Cross-check against DGFiP *DMTG* aggregate receipts (`~16–18 Md€/yr`) and IPP/CAE effective-rate tables.
3. **Fiscal drag (threshold indexation) & SMIC inflation pass-through:**
   - Resolve [METHODOLOGIE.md](METHODOLOGIE.md) §8 open item 6: make the indexation of IR brackets, PASS, social minima, and family benefits an explicit, testable switch (`CPI` vs `wage growth`) rather than an implicit convention, and propagate CPI/VAT shocks to the statutory SMIC floor (`Code du travail` art. L3231-5).
   - Quantify the 2040 fiscal-drag sensitivity explicitly in `docs/DYNAMIC.md`.

### W4. Close Empirical Debt in `OPEN_CALIBRATION_ITEMS.md` & Separate Core vs. Speculative Assumptions
- **Problem:** [OPEN_CALIBRATION_ITEMS.md](OPEN_CALIBRATION_ITEMS.md) still carries 7 primary-source verification items (`WID` top-wealth Pareto `alpha = 1.60`, DGFiP *Analyses n°08* joint income×property copula, Bozio–Wasmer skill-specific RGDU elasticities, ARE 2026 decree citations, ESA 2010 OPH perimeter, LVT capitalisation evidence beyond Palmon & Smith 1998, fertility elasticities). Meanwhile, `budget_fr_sim_test` carries `96` `estimé (analyse interne)` parameters and `france-2040-sim` lists `~35` unsourced assumptions in [METHODOLOGIE.md](METHODOLOGIE.md).
- **Scope:**
  1. Close items #1, #2, #3, #6, and #7 in [OPEN_CALIBRATION_ITEMS.md](OPEN_CALIBRATION_ITEMS.md) with primary-source tables and reproducible import scripts (defer #4 fertility until/unless post-2048 fertility channel is prioritized).
  2. Audit the `96` `estimé (analyse interne)` parameters in `budget_fr_sim_test` and the `~35` unsourced hypotheses in `france-2040-sim`: upgrade every parameter that has a primary French source, and cleanly tag the remaining ones into **Core Fiscal/Statutory** vs. **Policy Judgment / Speculative Macro** so reviewers can inspect statutory/fiscal accuracy independently of AI-capture or housing-supply assumptions.
  3. Tighten poverty calibration gap (`~14%` synthetic vs `15.4%` INSEE ERFS) by auditing bottom-decile take-up (*non-recours* RSA/PPA/APL — DREES published rates) rather than distorting demographic raking.

---

## 4. Tier 2 — Step-Change to Institutional Best-in-Class (1–3 Months)

### W5. Public Services in Kind (*Revenu élargi* / *Transferts sociaux en nature*) for `T3` Spending Cuts
- **Problem:** `T3` spending cuts (administration `#20`, health `#21`, reallocation `#22`) currently have **zero distributional impact** in household tables ([METHODOLOGIE.md](METHODOLOGIE.md) §7.4), creating an optical bias favoring spending cuts over tax rises.
- **Approach:** Use INSEE *France, portrait social* (*redistribution élargie*) and `depense-publique-fonctions` COFOG breakdowns to add an **opt-in *revenu élargi* view** imputing health (by age/sex) and education (by children's ages) public services to households, and showing the exact distributional trade-off of `T3` cuts alongside standard *niveau de vie*.

### W6. Statutory Workforce Breadth in `policyengine-fr`
- **Problem:** ~30% of the French active workforce is currently proxied as private-sector salaried employees (`docs/coverage.md` explicitly excludes self-employed `BIC`/`BNC`/`BA`/micro-entrepreneurs ~3.5M and public-sector/civil-service regimes ~5.7M).
- **Approach:**
  1. Add **self-employed (`SSI` / *micro-entrepreneur* / *régime réel* `BIC`/`BNC`)** contribution & IR rules in `policyengine-fr`, validated against `openfisca-france` & URSSAF tables.
  2. Add **civil-service (`fonctionnaires`)** employee/employer contribution & pension-base rules (`traitement indiciaire` + primes / `RAFP`), validated against `openfisca-france` & DGAFP/COR tables.
  3. Keep `DOM` explicitly documented as out-of-scope (France métropolitaine scope) unless needed for national-accounts reconciliation.

### W7. Real APU Subsector Routing (APUC / ASSO / APUL) & EU Net-Expenditure Rule (`2024/1263`)
- **Problem:** The 3-bloc split (`78% APUC / 14% ASSO / 8% APUL`) is currently fixed ([METHODOLOGIE.md](METHODOLOGIE.md) §7.9) regardless of which lever moves, hiding PLF vs PLFSS vs local-government incidence and EU fiscal-rule compliance.
- **Approach:**
  1. Tag every lever with its statutory APU subsector destination (`APUC`, `ASSO`, `APUL`, or split) per SEC 2010 / INSEE *Comptes nationaux* so the 3-bloc output reflects actual French institutional governance.
  2. Add an explicit **EU Regulation `2024/1263` net-expenditure growth indicator** (net of interest, cyclical unemployment, EU-funded programs, and discretionary revenue measures) alongside the Maastricht 3% deficit and 60% debt metrics.

### W8. Micro-Behavioural & Business-Tax Incidence Closure
- **Problem:** Micro-level labour-supply responses in `policyengine-fr` are not yet benchmarked against the macro supply elasticities in `budget_fr_sim_test/src/engine/supply.js` ([METHODOLOGIE.md](METHODOLOGIE.md) §8 item 1), and business LVT / corporate tax (`IS`) / production-tax incidence is not allocated to households ([METHODOLOGIE.md](METHODOLOGIE.md) §7.5).
- **Approach:**
  1. Build a reconciliation diagnostic comparing implied micro vs macro effective marginal tax rates (EMTR / participation tax rates) by wage decile across `policyengine-fr` and `budget_fr_sim_test`.
  2. Add an explicit **sensitivity toggle** allocating corporate-tax (`IS`) and business-LVT changes to households (standard CBO / Oxford CBT / IPP incidence splits: capital owners vs wages vs consumers) so tax-shift distributional tables are closed-system.

### W9. Real-Microdata Adapter Validation (`ERFS` / `FPR` / CASD)
- **Problem:** Synthetic raking has hit a natural ceiling; external institutional credibility increases sharply if the exact same codebase runs cleanly on real INSEE microdata.
- **Approach:** Exercise the existing `CalibrationSourceAdapter` interface in `france-2040-sim/src/france_2040/adapters/` with a documented schema/loader for INSEE *Fichier de production et de recherche* (`FPR` / `ERFS` via Quetelet-Progedo or CASD), keeping `data/restricted/` strictly gitignored and retaining the open synthetic population as the reproducible default.

---

## 5. Explicitly Parked / Stop Doing (Low Marginal ROI)

1. **Pause further demographic micro-tuning in `france-2040-sim/population/`.** After `#79`–`#83`, the population engine passes its pre-registered blind test and backtests cleanly; remaining `1–2%` census discrepancies move 2040 headlines by `< 0.5` pt while tightening raking constraints and widening test tolerances. Only revisit if a real bug or material bias (`> 1` pt on 2040 debt/median) emerges.
2. **Do not add new speculative `T2` supply-side levers** without primary French empirical elasticities; tighten documentation and bounds on existing levers first.
3. **Defer Phase 2 UX unification** (merging `budget_fr_sim_test` and `france-2040-sim` portals, *"Simuler mon foyer"* personal calculator, 1-click *Note de chiffrage* PDF export) until Tier 1 accuracy & coherence workstreams (`W1`–`W4`) are landed.

---

## 6. Questions for Claude Code's Review

Before opening implementation PRs, please review this roadmap and comment on:

1. **Sequencing & dependencies (`W1`–`W4`):** Should `W2` (`N_HOUSEHOLDS` + pin sync) land *before* `W1` (unifying the Atlas onto the linked micro-macro engine) so `W1` regenerates all exports on the harmonized `31.98M` population and latest `policyengine-fr` / `LVTShift` pins?
2. **`W1` architecture trade-off:** What is the cleanest way to unify the Atlas on the linked dynamic run while keeping `uncertainty.json` (5,000 draws) fast and reconciled — calibrating an exact offset/surrogate to the linked central path, or running a lighter linked ensemble?
3. **`W3` VAT & `DMTG` placement:** Should VAT/excise consumption incidence live in `policyengine-fr` (as an optional consumption module calibrated on *Budget de famille*) or in `france-2040-sim/population/`? Similarly, should `DMTG` be a statutory module in `policyengine-fr` validated against DGFiP/OpenFisca?
4. **Bottom-decile poverty (`14%` vs `15.4%` INSEE):** Is modelling DREES *non-recours* rates for RSA / prime d'activité / APL the right primary lever to close the ~1.4 pt poverty gap, or is part of the gap driven by student/low-wage income calibration in `households.py`?
5. **Effort & risk slicing:** Which `W1`–`W4` items should be split into small, independently reviewable PRs (and which require Patrick's explicit economic parameter sign-off before coding)?
6. **Anything missed:** Are there higher-leverage accuracy bugs or hidden assumptions inside `france-2040-sim`, `policyengine-fr`, `budget_fr_sim_test`, `CapiModel`, or `LVTShift` that should jump ahead of `W1`–`W4`?
