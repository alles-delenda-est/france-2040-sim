# Accuracy & Quality Roadmap — Toward a Best-in-Class French Policy Simulator (2026-12-31)

> **Status:** Revised v2 incorporating Claude Code's technical review ([ROADMAP_ACCURACY_2026-12-31_CLAUDE_REVIEW.md](ROADMAP_ACCURACY_2026-12-31_CLAUDE_REVIEW.md)) and Patrick's guidance on France-specific tax wedges (31 December 2026). Ready for final sign-off and sequenced implementation PRs.
> **Scope:** Cross-ecosystem accuracy, empirical quality, and coherence across `france-2040-sim`, `policyengine-fr`, `budget_fr_sim_test`, `LVTShift`, `CapiModel`, `Destinie-test-engine`, `depense-publique-fonctions`, and `sim-ops`.
> **Decision already taken:** Prioritize **scientific accuracy, statutory completeness, and cross-repo coherence** first (Phase 1); defer web portal unification and interactive *"Simuler mon foyer"* UX to Phase 2.

---

## 1. Context & Strategic Pivot

Benchmarked against institutional and public gold standards — **IPP (`TAXIPP` / `LexImpact`)**, **INSEE (`INES` / `Destinie 2`)**, **OFCE (`e-mod.fr`)**, **DG Trésor (`Mésange` / `Saphir`)**, **PolicyEngine UK/US**, and the **Yale Budget Lab / CBO** — this ecosystem already possesses rare strengths that must be protected:

1. **Epistemological transparency:** Public `decisions.json`, explicit evidence tiers (`T1`/`T2`/`T3`, `sourcé` vs `estimé (analyse interne)`), documented unsourced assumptions ([METHODOLOGIE.md](METHODOLOGIE.md)), and 5,000-draw Monte Carlo uncertainty bands ([UNCERTAINTY.md](UNCERTAINTY.md)).
2. **Independent multi-oracle verification:** `policyengine-fr` validated against DGFiP & `openfisca-france`; long-run pension spending cross-checked against INSEE's `Destinie 2` in GPL-3.0-isolated `Destinie-test-engine`; parcel-level LVT cross-checked against `LVTShift` with disclosure guards.
3. **Out-of-sample historical testing:** A pre-registered `2006–2015` blind test ([BLIND_TEST.md](BLIND_TEST.md) — passed narrowly on the frozen first run; subsequent rules `#80`–`#83` were refined on the same period, so current scores are historical backtests rather than strictly blind) and the `2015–2023` backtest ([BACKTEST.md](BACKTEST.md)).
4. **Integrated micro + macro + housing/LVT + pension-transition architecture** under deterministic CI and `CLAUDE.md §7` security/math sign-off gates.

### Why Pivot Now
PRs `#79`–`#83` substantially improved demographic accuracy (sex×age×place L1 errors down from `3.26M → 2.26M` in `2015–2023` and `3.56M → 2.41M` in `2006–2015`, single-draw median noise halved). Yet the headline policy conclusions barely moved: full-package 2040 median living standard shifted `+3.4% → +3.7%` and linked debt `91.2% → 92.1%` (while widened test tolerances in `#82`–`#83` mostly reflected limits tighter than single-draw noise).

Meanwhile, **first-order fiscal, macro-feedback, and distributional drivers worth 15–50 Md€/yr and ±15 pts of 2040 debt** remain unlinked, unverified, or out of scope. This roadmap focuses engineering effort on the highest-leverage accuracy and coherence gains.

---

## 2. Verified Ecosystem Baseline & Live Drift (`2026-12-31`)

| Repository | Remote `main` HEAD | Downstream Pin / File Status | What Actually Matters |
|---|---|---|---|
| `france-2040-sim` | `03c6ad4` (`#83`) | Pins `policyengine-fr @ 0924ab4`, `budget_fr_sim_test @ f9c3a71` | Internal split: headline Atlas debt/deficit uses unlinked macro (`94.5%`) vs linked households (`92.1%`); `config.py:N_HOUSEHOLDS = 31_700_000` disagrees with `31.98M` households built in `population/households.py` (feeds two published euro-per-household figures and the retired 40k panel). |
| `policyengine-fr` | `0580d9f` (`#80`) | Pinned at `0924ab4` downstream | Commits `0924ab4..0580d9f` are docs/comments only. **What matters:** its `census-households.csv.gz` predates `france-2040-sim #82–#83` (still scaled to `31.7M`). VAT household consumption already exists (`consumption.py`); statutory gaps remaining: excises, `DMTG`, self-employed (`BIC`/`BNC`/`BA`), civil-service/special regimes, `DOM`. |
| `budget_fr_sim_test` | `f9c3a71` (`#110`); `#111` open (D17, Neon §7 approved) | Synced into `france-2040-sim` at `f9c3a71` | `#111` implements Decision D17 (`ref.derive.recettes = +0.04` pt GDP/yr from 2029, `355` params, `99` `estimé (analyse interne)`). Needs normal merge commit, then `sync_shared_assumptions` in `france-2040-sim`. |
| `LVTShift` | `aa85236` (`#107`) | Pinned at `de85827` in `budget_fr_sim_test` | `lvtshift-fr/site/public/data/yields.json` (the only consumed file) is **byte-identical** at `de85827` and `aa85236` — no repin needed until `yields.json` itself changes. |
| `CapiModel` | `5c26b74` (`#82`) | Single-preset calibration in `france-2040-sim` | `france-2040-sim` reproduces one `CapiModel` configuration ([METHODOLOGIE.md](METHODOLOGIE.md)). |
| `Destinie-test-engine` *(private, GPL-3.0)* | `fc5b2d8` (`#1`) | Data-only oracle | Cleanly isolated; keep GPL boundary strictly data-only. |

---

## 3. Tier 1 — Immediate Accuracy & Coherence Priorities (Sequenced)

### Step 1 (`W2`) — Household Count Harmonization, Base-Year Refresh & File-Hash Drift Guard
- **Scope (small, clean foundation before regenerating headline exports):**
  1. `france-2040-sim`: derive household count from `T.households_2026()["all"].sum()` (`~31.98M`) instead of hardcoded `config.py:N_HOUSEHOLDS = 31_700_000` (fixing the two per-household euro figures in `web_tables.py` and `uncertainty_report.py`); add defensive `np.maximum(total, 1e-9)` in `population/dynamics.py:_come_back`.
  2. `policyengine-fr`: refresh `census-households.csv.gz` from post-`#83` `france-2040-sim` `main` and re-verify aggregate/oracle tests.
  3. `budget_fr_sim_test`: refresh `microsim-snapshot.json` once `policyengine-fr` updates.
  4. `sim-ops`: add a lightweight drift-check script comparing **SHA-256 of files actually consumed downstream** (`yields.json`, `economic-assumptions.json`, `microsim-snapshot.json`, `census-households.csv.gz`) rather than raw repo commit SHAs, so doc/typo commits never trigger churn.
- **Patrick decision needed?** No (housekeeping / bugfix).

### Step 2 (Priority A — In Progress) — No-Reform Threshold Indexation (Decision D17)
- **Why this outranked W1–W4:** Previously the no-reform path kept receipts at a constant share of GDP (as if all thresholds followed pay), whereas French law/practice indexes IR brackets and most thresholds to prices, SMIC to prices + half real wage gains, and PASS to wages. Keeping both conventions visible materially changes *both* how bad "doing nothing" looks for debt and how good it looks for households.
- **Current status:**
  - Decision D17 approved by Patrick (31 Dec 2026).
  - Implemented in `budget_fr_sim_test #111` (`ref.derive.recettes = +0.04` pt GDP/yr from 2029, `[0, 0.07]`, `70% / 40% / -10%` APU split; 2040 no-reform debt `173.4% → 169.8%`, crisis `2049 → 2050`; Neon §7 approved, 1-line PASS citation nit `CSS art. L242-3 → L241-3 / D242-17`).
- **Next step:** After `#111` merges with a normal merge commit, sync `economic-assumptions.json` into `france-2040-sim` and expose both no-reform conventions (`prices` law/practice vs `pay` baseline) transparently on the page.

### Step 3 (Priority B) — Lever-by-Lever Tax-Cut Self-Financing Audit (France-Specific Benchmark)
- **Why this matters now:** In the current central band, an unfunded `-30%` IR cut recovers **~80%** of its annual primary cost by 2040 (`46 Md€ → 9 Md€`) and almost all of its 2040 debt-to-GDP impact (`+13.0 → +0.7` pts); `-8` pts employer contributions recover **~59%** (`91 Md€ → 37 Md€`, debt `+29.1 → +8.3` pts). Because « Paquet allégé » and the searched mixes in [GOALS.md](GOALS.md) lean heavily on unfunded tax cuts, the self-financing arithmetic must be airtight and transparent. Also fix the stale line in [GROWTH_EFFECTS.md](GROWTH_EFFECTS.md) saying *"no published package uses this lever"* for IR.
- **Decomposing the current `~80%` annual recovery on `-1%` IR (`~0.0336%` GDP static cost):**
  1. Avoidance (`θ = 10%`): **`+10.0%`** of static cost.
  2. Hours worked (`σ = 0.038%` GDP × `ε_offre = 0.436`): **`+49.3%`** of static cost.
  3. Jobs (`+0.012%` GDP × `ε_offre = 0.436`, Bassanini–Duval 2006): **`+15.6%`** of static cost.
  4. Unemployment benefits saved (`+0.012%` × `0.13`): **`+4.6%`** of static cost.
  - **Sum:** **`~79.5%`** annual primary recovery — *plus* a separate **debt-ratio denominator effect** (`+1.50%` GDP at `~170%` debt/GDP mechanically shaves `~2.55` pts off `D/Y` with zero extra revenue, pushing the debt-ratio offset to `~95%`).
- **Crucial France-specific economic evidence (Patrick's point — do NOT benchmark France naively against the EU-14 average):**
  - On a concave Laffer curve, marginal self-financing rises steeply with $\tau_L / (1 - \tau_L)$. France sits near the very top of the OECD/EU-14 labor-tax wedge, well above the EU-14 average (`54%` in Trabandt & Uhlig 2011, which averages in Spain, UK, Ireland, Portugal, Greece).
  - In **Trabandt & Uhlig (2011, JME / ECB WP 1174)** country-by-country tables, **France's headroom to the labor Laffer peak is only `5%`** (vs `8%` EU-14, `10%` Germany, `13%` Spain, `30%` US) and **`0%` on capital**, and adding human capital (**Trabandt & Uhlig 2012, NBER WP 17862**) pushes France even closer to the peak. Moreover, progressive French IR concentrates on brackets (`30%`, `41%`, `45%`) facing all-in marginal wedges of `60%–75%`, so a marginal IR cut in France *should* self-finance meaningfully more than the `54%` EU-14 average for a flat labor tax!
- **What the audit PR must check (without prejudging whether central coefficients should drop or stay high):**
  1. **Publish the full decomposition table** (lever × 3 bands): separate **primary-balance self-financing %** from the **debt-to-GDP denominator effect**, so readers never mistake high-debt denominator arithmetic for free revenue.
  2. **Check hours + jobs overlap:** [GROWTH_EFFECTS.md](GROWTH_EFFECTS.md) uses `e_L = 0.25` (Elminejad et al. 2023 total labour elasticity) for hours *and* adds Bassanini & Duval's extensive-margin jobs channel on top, while reducing IR `σ` by `part_actifs = 68.9%` (and noting the counter-argument that hours-only elasticity `0.15–0.18` without the `68.9%` factor gives a similar result). Audit whether `hours + jobs + θ` double-counts any margin across IR, CSG, and employer contributions.
  3. **Test Laffer concavity for large cuts (`-30%` IR, `-8` pts payroll):** Even if marginal self-financing is `65%–80%` at France's current top wedges, cutting IR by `30%` lowers $\tau / (1 - \tau)$ along the curve; recompute marginal wedges at `-10%`, `-20%`, `-30%` in `ir-tranches.js` to quantify non-linearity rather than extrapolating linearly.
  4. **Benchmark against France-specific studies:** Trabandt & Uhlig (2011/2012) France calibration, DG Trésor *Mésange*, Bozio–Wasmer (2024), and French ETI literature.
- **Patrick decision needed?** No for the diagnostic table & literature audit; **yes** for any change to approved coefficients or adding a concavity curve.

### Step 4 (`W1`) — Unify `france-2040-sim` onto One Linked Micro-Macro Engine
- **Scope:** After `W2` and D17 land (so headline numbers change once, not twice):
  1. Promote the linked dynamic calculation (`solve()` / `dynamic.json`) to be the single canonical headline path across all Atlas tabs and docs (eliminating the `94.5%` vs `92.1%` split).
  2. Add the missing linked views (very pessimistic case, AI capture, interest-rate sensitivity).
  3. **Fast Monte Carlo reconciliation (Claude's design):** Keep 5,000 draws on the fast macro accounts, run **40 linked draws** (~15 min) on the same seeds, compare linked vs unlinked draw-by-draw, and publish the exact gap and its spread (avoiding a central-only offset that would hide whether the gap widens in bad draws).
- **Patrick decision needed?** **Yes** — changes published Atlas headline debt figures (`94.5% → ~92%` before D17).

### Step 5 (`W5`, Promoted to Tier 1) — Public Services in Kind (*Revenu élargi*) for `T3` Spending Cuts
- **Why promoted from Tier 2 to Tier 1:** Largest remaining structural bias in favor of reform packages — in [GOALS.md](GOALS.md) searched mixes, `T3` spending cuts deliver `~38` pts of 2040 debt reduction at zero modelled cost to any household ([METHODOLOGIE.md](METHODOLOGIE.md) §7.4).
- **Scope:** Add an opt-in *revenu élargi* view using INSEE *France, portrait social* (*redistribution élargie*) and `depense-publique-fonctions` COFOG shares (health by age/sex, education by children's ages, plus an explicit flat-per-person / proportional sensitivity for general administration), clearly stating that the allocation rule is a convention.
- **Patrick decision needed?** **Yes** — on the default allocation rule across households.

### Step 6 — Targeted Household Microsim Accuracy Fixes (Surfaced by Claude's Audit)
1. **Opposing poverty errors (`14.7%` vs `15.4%` INSEE hides larger group errors):** Singles under 65 are too poor (`26.7%` vs `20.2%`) while single-parent families under 65 are not poor enough (`27.2%` vs `34.0%`). *Note:* `recours_rsa` and `recours_prime_activite` are already calibrated; fix the underlying **pay and employment calibration of singles under 65 and single mothers** in `households.py` while keeping poverty strictly as an out-of-sample test (never a raking target).
2. **Backtest employment & top-10% drift:** Investigate why the `2015–2023` backtest ends `-0.9` to `-1.3M` jobs low (`-5` pts at ages `15–24`) and why the top-10% income share drifts down by 1–2 pts.
3. **Excise duties & SMIC inflation pass-through:** VAT household incidence is already implemented (`policyengine_fr/population/consumption.py` + `dynamic/effects.py`, scaled to DG Trésor's `75.8%` household share). Add the remaining two household pieces: **excise duties (`TICPE`/energy/tobacco)** beside VAT in `policyengine-fr`, and **SMIC price indexation** (`Code du travail` art. L3231-5) in `france-2040-sim`.

### Step 7 (`W4`, Sorted) — Close Live Empirical Debt & Split Internal Estimates
- **Live items in [OPEN_CALIBRATION_ITEMS.md](OPEN_CALIBRATION_ITEMS.md):**
  - **Item #1 (live):** Replace placeholder wealth Pareto `alpha = 1.60` with verified WID / Garbinti–Goupille-Lebret–Piketty French top 1% / 0.1% wealth shares.
  - **Item #2 (retire, don't calibrate):** Describes the old 40k panel, which no longer publishes any household table — retire the legacy panel rather than investing in calibrating it.
  - **Items #3, #6, #7:** Close Bozio–Wasmer skill-specific RGDU elasticities, ARE 2026 decree citations, and ESA 2010 OPH perimeter check (defer #4 fertility unless prioritized).
- **Split the `99` `estimé (analyse interne)` parameters in `budget_fr_sim_test`** (and unsourced assumptions in [METHODOLOGIE.md](METHODOLOGIE.md) §6) into **Core Statutory/Fiscal** vs. **Policy Judgment / Speculative Macro**, and review the open COR June 2026 post-2034 baseline growth question (`1.05%` vs `0.8% → 0.3%` after 2045) + growth cost of education/public-investment cuts.

---

## 4. Tier 2 — Institutional Depth (1–3 Months)

- **`W7` — Real APU subsector routing (`APUC` / `ASSO` / `APUL`) + EU Net-Expenditure Rule (`2024/1263`):** Replace the fixed `78/14/8%` split in `france-2040-sim` with per-lever statutory APU routing, and port `budget_fr_sim_test`'s cheap, high-value EU net-expenditure indicator (`helpers.js:evaluateFiscalTargets`).
- **`W8` — Corporate-tax (`IS`) & business-LVT household incidence toggle:** Add a 3-way incidence sensitivity switch (capital owners / wages / consumers) so `+5` pts corporate tax or business LVT shifts do not appear costless to households.
- **`W6` — Statutory workforce breadth in `policyengine-fr`:** Civil servants first (employer contributions and pension rules differ most from private sector), then self-employed (`SSI` / *micro-entrepreneur* / `BIC`/`BNC`), validated against `openfisca-france` and URSSAF/DGAFP tables.
- **`DMTG` (Inheritance & gift tax, `20.8 Md€` in 2024, AN Q11677):** Demoted to Tier 2 — no current package moves it, aggregate national wealth is re-anchored each year, and the latest detailed DGFiP estate survey dates from 2010. When added, place statutory schedules in `policyengine-fr` and estate triggers in `france-2040-sim`.
- **`W9` — Real-microdata (`ERFS` / `FPR` / CASD) eligibility check:** Verify legal/institutional access conditions with INSEE/Progedo *before* writing any adapter code; never commit restricted files.

---

## 5. Explicitly Parked / Stop Doing

1. **Pause further demographic micro-tuning in `france-2040-sim/population/`** (aside from the targeted single/lone-parent pay & youth-jobs diagnostics in Step 6). Remaining 1–2% census residuals move 2040 headlines by `< 0.5` pt.
2. **Do not add new speculative `T2` supply-side levers** without primary French elasticities.
3. **Defer Phase 2 UX unification** (portal merge, *"Simuler mon foyer"*, 1-click *Note de chiffrage* export) until Tier 1 lands.

---

## 6. Agreed PR Execution Sequence

| Order | PR / Workstream | Repo(s) | Patrick Decision First? |
|---|---|---|---|
| 1 | `W2`: `N_HOUSEHOLDS` (`31.98M`), `_come_back` guard, file-hash drift guard | `france-2040-sim`, `sim-ops` | No |
| 2 | `W2` follow-up: refresh `census-households.csv.gz` & `microsim-snapshot.json` | `policyengine-fr`, `budget_fr_sim_test` | Normal merge |
| 3 | **Priority A (D17):** merge `budget_fr_sim_test #111` (normal merge) & sync into `france-2040-sim`, showing both indexation conventions | `budget_fr_sim_test`, `france-2040-sim` | Already decided (D17) |
| 4 | **Priority B:** lever-by-lever self-financing decomposition, France-specific Laffer benchmark, hours+jobs overlap & `-30%` concavity check | `france-2040-sim`, `budget_fr_sim_test` | No for audit table; **yes** for any coefficient/concavity change |
| 5 | `W1`: unified linked Atlas headline + 40 linked Monte Carlo draws reconciliation | `france-2040-sim` | **Yes** (headline debt changes) |
| 6 | `W5`: opt-in *revenu élargi* (public services in kind) for `T3` cuts | `france-2040-sim` | **Yes** (allocation rule) |
| 7 | Step 6: pay/jobs of singles <65 & single mothers; backtest jobs; excises + SMIC inflation | `france-2040-sim`, `policyengine-fr` | No |
| 8 | Step 7 & Tier 2: `W4` (WID `alpha`, retire 40k panel, tag split), `W7`, `W8`, `W6`, `DMTG`, `W9` check | Ecosystem-wide | Per item |
