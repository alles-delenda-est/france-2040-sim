# Accuracy & Quality Roadmap — Toward a Best-in-Class French Policy Simulator (2026-12-31)

> **Status:** Updated end-of-day **31 December 2026** (v3) incorporating Claude Code's technical review ([ROADMAP_ACCURACY_2026-12-31_CLAUDE_REVIEW.md](ROADMAP_ACCURACY_2026-12-31_CLAUDE_REVIEW.md)), Patrick's guidance on France-specific tax wedges, and **all PRs merged on 31 December 2026** (`budget_fr_sim_test #111–#112`, `france-2040-sim #85–#89`, `policyengine-fr #82–#84`).
> **Scope:** Cross-ecosystem accuracy, empirical quality, and coherence across `france-2040-sim`, `policyengine-fr`, `budget_fr_sim_test`, `LVTShift`, `CapiModel`, `Destinie-test-engine`, `depense-publique-fonctions`, and `sim-ops`.
> **Decision already taken:** Prioritize **scientific accuracy, statutory completeness, and cross-repo coherence** first (Phase 1); defer web portal unification and interactive *"Simuler mon foyer"* UX to Phase 2.
> **Companion pages on `main`:** [ECOSYSTEM_STATUS.md](ECOSYSTEM_STATUS.md) (repo map & pin flow) and [OPEN_CHOICES.md](OPEN_CHOICES.md) (1-page open policy choices for Patrick).

---

## 1. Context & Strategic Pivot

Benchmarked against institutional and public gold standards — **IPP (`TAXIPP` / `LexImpact`)**, **INSEE (`INES` / `Destinie 2`)**, **OFCE (`e-mod.fr`)**, **DG Trésor (`Mésange` / `Saphir`)**, **PolicyEngine UK/US**, and the **Yale Budget Lab / CBO** — this ecosystem already possesses rare strengths that must be protected:

1. **Epistemological transparency:** Public `decisions.json`, explicit evidence tiers (`T1`/`T2`/`T3`, `sourcé` vs `estimé (analyse interne)`), documented unsourced assumptions ([METHODOLOGIE.md](METHODOLOGIE.md)), 1-page open choices ([OPEN_CHOICES.md](OPEN_CHOICES.md)), and 5,000-draw Monte Carlo uncertainty bands ([UNCERTAINTY.md](UNCERTAINTY.md)).
2. **Independent multi-oracle verification:** `policyengine-fr` validated against DGFiP & `openfisca-france`; long-run pension spending cross-checked against INSEE's `Destinie 2` in GPL-3.0-isolated `Destinie-test-engine`; parcel-level LVT cross-checked against `LVTShift` with disclosure guards.
3. **Out-of-sample historical testing:** A pre-registered `2006–2015` blind test ([BLIND_TEST.md](BLIND_TEST.md) — passed narrowly on the frozen first run; subsequent rules `#80`–`#83` were refined on the same period, so current scores are historical backtests rather than strictly blind) and the `2015–2023` backtest ([BACKTEST.md](BACKTEST.md)).
4. **Integrated micro + macro + housing/LVT + pension-transition architecture** under deterministic CI (`pytest-xdist` parallelized in `#89`) and `CLAUDE.md §7` security/math sign-off gates.

### Why Pivot Now
PRs `#79`–`#83` substantially improved demographic accuracy (sex×age×place L1 errors down from `3.26M → 2.26M` in `2015–2023` and `3.56M → 2.41M` in `2006–2015`, single-draw median noise halved). Yet the headline policy conclusions barely moved: full-package 2040 median living standard shifted `+3.4% → +3.7%` and linked debt `91.2% → 92.1%`.

On 31 December 2026, the first wave of first-order accuracy fixes landed (D17 threshold indexation, unified one-debt linked Atlas, public-service savings shown beside monetary living standards, SMIC-proximity wage spillover, MVA + MVA-in-RSA, and part-year PASS/RGDU prorating). The remaining items below capture what is still open.

---

## 2. Verified Ecosystem Baseline & Remaining Drift (`2026-12-31`, End of Day)

| Repository | Remote `main` HEAD | Downstream Pin / File Status | What Still Matters |
|---|---|---|---|
| `france-2040-sim` | `6896b25` (`#89`) | Pins `budget_fr_sim_test @ fa2ef45` (current for `economic-assumptions.json`); pins `policyengine-fr @ 0924ab4` (**stale**) | Unified one-debt Atlas (`#85`), `HOUSEHOLDS_2026 = 31.98M` (`#87`), SMIC spillover (`#86`), public-service savings display (`#87`), `OPEN_CHOICES.md` (`#88`), and faster CI (`#89`) all shipped. **Still open:** bump `policyengine-fr` pin to `025b9ee` (`#84`, fixing part-year RGDU & adding MVA), retire legacy 40k panel, and close remaining Tier 1/2 items below. |
| `policyengine-fr` | `025b9ee` (`#84`) | Pinned at `0924ab4` downstream | Shipped MVA (`#82`), MVA in RSA (`#83`), and part-year PASS/RGDU prorating (`#84`, `reduction_generale` `54,988 → 52,647 M€`). **Still open:** refresh `census-households.csv.gz` from post-`#83` `france-2040-sim` (`31.98M` vs `31.7M`); statutory gaps remaining: excises, `DMTG`, self-employed (`BIC`/`BNC`/`BA`), civil-service/special regimes, `DOM`. |
| `budget_fr_sim_test` | `6487e3c` (`#112`) | Synced into `france-2040-sim` at `fa2ef45` (`#111`; `#112` was docs/rules-only) | Shipped Decision D17 (`#111`) and `CLAUDE.md` / `ARCHITECTURE.md` split + doc-count test (`#112`). **Still open:** refresh `microsim-snapshot.json` to `policyengine-fr` `025b9ee` (and again after `census-households.csv.gz` refresh); resolve open policy choices #6–#8 in [OPEN_CHOICES.md](OPEN_CHOICES.md). |
| `LVTShift` | `aa85236` (`#107`) | Pinned at `de85827` in `budget_fr_sim_test` | `lvtshift-fr/site/public/data/yields.json` (the only consumed file) is **byte-identical** at `de85827` and `aa85236` — no repin needed until `yields.json` itself changes. |
| `CapiModel` | `5c26b74` (`#82`) | Single-preset calibration in `france-2040-sim` | `france-2040-sim` reproduces one `CapiModel` configuration ([METHODOLOGIE.md](METHODOLOGIE.md)). |
| `Destinie-test-engine` *(private, GPL-3.0)* | `fc5b2d8` (`#1`) | Data-only oracle | Cleanly isolated; keep GPL boundary strictly data-only. |

---

## 3. Tier 1 — Status & Remaining Accuracy Priorities

### Step 1 (`W2`) — Household Count Harmonization, Pin/Snapshot Refresh & File-Hash Drift Guard — 🟡 Partially Shipped
- [x] `france-2040-sim` (`#85` `319b2f4`): defensive `np.maximum(total, 1e-9)` guard in `population/dynamics.py:_come_back`.
- [x] `france-2040-sim` (`#87` `df525f6`): harmonized per-household denominators to `HOUSEHOLDS_2026 = 31_980_000` (eliminating `N_HOUSEHOLDS = 31_700_000` drift).
- [ ] **Remaining — `policyengine-fr`:** refresh `census-households.csv.gz` from post-`#83` `france-2040-sim` `main` (`31.98M` households) and re-verify aggregate/oracle tests.
- [ ] **Remaining — `france-2040-sim` & `budget_fr_sim_test`:** bump `policyengine-fr` pin in `france-2040-sim/pyproject.toml` from `0924ab4` to `025b9ee` (or post-census-refresh `main`) to pick up `#82–#84` (MVA + part-year PASS/RGDU prorating), and refresh `microsim-snapshot.json` in `budget_fr_sim_test`.
- [ ] **Remaining — `sim-ops`:** add a lightweight drift-check script comparing **SHA-256 of files actually consumed downstream** (`yields.json`, `economic-assumptions.json`, `microsim-snapshot.json`, `census-households.csv.gz`) rather than raw repo commit SHAs.
- **Patrick decision needed?** No (housekeeping / upstream sync).

### Step 2 (Priority A) — No-Reform Threshold Indexation (Decision D17) — ✅ Shipped
- [x] Decision D17 approved by Patrick (31 Dec 2026).
- [x] `budget_fr_sim_test #111` (`fa2ef45`) & `#112` (`6487e3c`): implemented `ref.derive.recettes = +0.04` pt GDP/yr from 2029 (`[0, 0.07]`, `70% / 40% / -10%` APU split; `docs/seuils-et-prix.md`, PASS articles `CSS art. L241-3 et D242-17`, FIPECO primary verification).
- [x] `france-2040-sim #85` (`319b2f4`) & `#86` (`920ee5e`): synced `economic-assumptions.json` pinned to `fa2ef45`, exposed both indexation conventions (`thresholds.json`), and scaled fiscal drag by productivity in Monte Carlo (`uncertainty.py`).
- **Follow-up choices still open ([OPEN_CHOICES.md](OPEN_CHOICES.md) #7 & #8):** change `budget_fr_sim_test` first so an IR cut scales with the rising IR share of GDP (instead of a fixed GDP share) and link the `+0.04` pt/yr drift to growth.

### Step 3 (Priority B) — Lever-by-Lever Tax-Cut Self-Financing Audit (France-Specific Benchmark) — ⬜ Open
- **Scope note ([OPEN_CHOICES.md](OPEN_CHOICES.md) #5):** Patrick set aside revisiting the employer-contribution tax-return assumption on 31 December 2026 (*"leave as it is"*). The audit therefore focuses on **transparent decomposition and France-specific IR/CSG benchmarking** (note: the stale `GROWTH_EFFECTS.md` IR note was already fixed on `main`).
- **Decomposing the current `~80%` annual recovery on `-1%` IR (`~0.0336%` GDP static cost):**
  1. Avoidance (`θ = 10%`): **`+10.0%`** of static cost.
  2. Hours worked (`σ = 0.038%` GDP × `ε_offre = 0.436`): **`+49.3%`** of static cost.
  3. Jobs (`+0.012%` GDP × `ε_offre = 0.436`, Bassanini–Duval 2006): **`+15.6%`** of static cost.
  4. Unemployment benefits saved (`+0.012%` × `0.13`): **`+4.6%`** of static cost.
  - **Sum:** **`~79.5%`** annual primary recovery — *plus* a separate **debt-ratio denominator effect** (`+1.50%` GDP at `~170%` debt/GDP mechanically shaves `~2.55` pts off `D/Y` with zero extra revenue, pushing the debt-ratio offset to `~95%`).
- **Crucial France-specific economic evidence (do NOT benchmark France naively against the EU-14 average):**
  - On a concave Laffer curve, marginal self-financing rises steeply with $\tau_L / (1 - \tau_L)$. France sits near the very top of the OECD/EU-14 labor-tax wedge, well above the EU-14 average (`54%` in Trabandt & Uhlig 2011).
  - In **Trabandt & Uhlig (2011, JME / ECB WP 1174)** country-by-country tables, **France's headroom to the labor Laffer peak is only `5%`** (vs `8%` EU-14, `10%` Germany, `13%` Spain, `30%` US) and **`0%` on capital**, and adding human capital (**Trabandt & Uhlig 2012, NBER WP 17862**) pushes France even closer to the peak. Progressive French IR concentrates on brackets (`30%`, `41%`, `45%`) facing all-in marginal wedges of `60%–75%`.
- **What the audit PR should deliver (without prejudging whether central coefficients should change):**
  - [ ] Publish the full decomposition table (lever × 3 bands), separating **primary-balance self-financing %** from the **debt-to-GDP denominator effect**.
  - [ ] Audit whether `hours (e_L = 0.25) + jobs (Bassanini–Duval) + θ` double-counts any margin across IR and CSG (accounting for the `part_actifs = 68.9%` factor noted in [GROWTH_EFFECTS.md](GROWTH_EFFECTS.md)).
  - [ ] Test Laffer concavity for large IR cuts (`-10%`, `-20%`, `-30%` in `ir-tranches.js`) rather than extrapolating marginal wedges linearly.
  - [ ] Benchmark against France-specific studies (Trabandt & Uhlig 2011/2012 France calibration, DG Trésor *Mésange*, Bozio–Wasmer 2024, French ETI literature).
- **Patrick decision needed?** No for the diagnostic table & literature audit; **yes** for any change to approved coefficients or adding a concavity curve.

### Step 4 (`W1`) — Unify `france-2040-sim` onto One Linked Micro-Macro Engine — ✅ Shipped
- [x] `france-2040-sim #85` (`319b2f4`): unified Atlas onto one linked debt path (`household-feedback.json`, max `atlas-export` vs `dynamic` gap `< 0.04` pt across all presets), covering all views.
- [x] `france-2040-sim #85` (`319b2f4`): added 40-draw linked Monte Carlo reconciliation (`tools/linked_draws.py`) on the same seeds. *(Note: central no-AI household feedback is reused across AI/rate/Monte Carlo runs.)*

### Step 5 (`W5`, Promoted to Tier 1) — Public Services in Kind for `T3` Spending Cuts — 🟡 Headline Shipped; Opt-In Allocation Optional
- [x] `france-2040-sim #87` (`df525f6`): displays public-service savings per household (`~2,860 €` / `~2,900 €` in the best mix, `91.5 Md€ / 31.98M`) directly beside monetary median living standards on the Atlas (`KeyPoints.jsx`), in [GOALS.md](GOALS.md), and `decisions.json` — without arbitrarily adding them to cash income (matching [OPEN_CHOICES.md](OPEN_CHOICES.md) #3 advice).
- [ ] **Optional follow-up (if Patrick wants distributional allocation):** add an opt-in *revenu élargi* breakdown by decile/age using INSEE *France, portrait social* (*redistribution élargie*) and `depense-publique-fonctions` COFOG shares (health by age/sex, education by children's ages, plus an explicit flat/proportional sensitivity for general administration).
- **Patrick decision needed?** **Yes** — confirm whether the side-by-side display in `#87` is sufficient or whether an opt-in *revenu élargi* allocation view should still be built.

### Step 6 — Targeted Household Microsim & Statutory Fixes — 🟡 Partially Shipped
- [x] **SMIC inflation & spillover (`france-2040-sim #86`, `920ee5e`):** shipped mean-preserving SMIC-proximity wage spillover (`dynamic/pay.py`) and `effects.py` `year.smic` fix.
- [x] **Statutory `policyengine-fr` fixes (`#82` `501fc60`, `#83` `0f672b6`, `#84` `025b9ee`):** added MVA (`104.77 €/mois`, **CSS art. D821-3**), counted MVA in `rsa_base_ressources` (**CASF art. R262-11**), and prorated PASS ceilings (**CSS art. R242-2**) & RGDU SMIC (**CSS art. D241-7**) by `mois_travailles` (fixing the `~4,000 €/job` part-year RGDU distortion once pinned downstream).
- [x] **Docs, source verification & CI (`france-2040-sim #88` `f30adef`, `#89` `6896b25`):** added [OPEN_CHOICES.md](OPEN_CHOICES.md), rewrote [ECOSYSTEM_STATUS.md](ECOSYSTEM_STATUS.md), verified `[read]` sources in `rents.py`/`loans.py`, and parallelized CI (`pytest-xdist -n 3`, Node 24).
- [ ] **Remaining — Opposing poverty errors (`14.7%` vs `15.4%` INSEE hides group errors):** singles under 65 are too poor (`26.7%` vs `20.2%`) while single-parent families under 65 are not poor enough (`27.2%` vs `34.0%`). Fix underlying pay and employment calibration of singles under 65 and single mothers in `households.py` while keeping poverty strictly out-of-sample.
- [ ] **Remaining — Backtest employment & top-10% drift:** investigate why the `2015–2023` backtest ends `-0.9` to `-1.3M` jobs low (`-5` pts at ages `15–24`) and why the top-10% income share drifts down by 1–2 pts.
- [ ] **Remaining — Household excise duties & landlord-share fix:** add **excise duties (`TICPE`/energy/tobacco)** beside VAT in `policyengine-fr`, and correct the UNPI `76%` vs SDES `95%` private-landlord share error flagged in [RENTS.md](RENTS.md) (`#88`).

### Step 7 (`W4`, Sorted) — Close Live Empirical Debt, Open Choices & Split Internal Estimates — ⬜ Open
- [ ] **Live items in [OPEN_CALIBRATION_ITEMS.md](OPEN_CALIBRATION_ITEMS.md):**
  - **Item #1 (live):** replace placeholder wealth Pareto `alpha = 1.60` with verified WID / Garbinti–Goupille-Lebret–Piketty French top 1% / 0.1% wealth shares.
  - **Item #2 / [OPEN_CHOICES.md](OPEN_CHOICES.md) #10:** remove the legacy 40k household panel (unused by any published result) for simpler code and faster tests.
  - **Items #3, #6, #7:** close Bozio–Wasmer skill-specific RGDU elasticities, ARE 2026 decree citations, and ESA 2010 OPH perimeter check (defer #4 fertility unless prioritized).
- [ ] **Open baseline growth choice ([OPEN_CHOICES.md](OPEN_CHOICES.md) #6):** decide whether to align `budget_fr_sim_test` first with COR June 2026 slower post-2034 baseline growth (`0.8% → 0.3%` vs `1.05%`) so growth and COR pension costs match.
- [ ] **Split `estimé (analyse interne)` parameters in `budget_fr_sim_test`** (and unsourced assumptions in [METHODOLOGIE.md](METHODOLOGIE.md) §6) into **Core Statutory/Fiscal** vs. **Policy Judgment / Speculative Macro**, and review growth cost of education/public-investment cuts.

---

## 4. Tier 2 — Institutional Depth (1–3 Months) — ⬜ Open

- [ ] **`W7` — Real APU subsector routing (`APUC` / `ASSO` / `APUL`) + EU Net-Expenditure Rule (`2024/1263`):** replace the fixed `78/14/8%` split in `france-2040-sim` with per-lever statutory APU routing, and port `budget_fr_sim_test`'s EU net-expenditure indicator (`helpers.js:evaluateFiscalTargets`).
- [ ] **`W8` — Corporate-tax (`IS`) & business-LVT household incidence toggle:** add a 3-way incidence sensitivity switch (capital owners / wages / consumers) so `+5` pts corporate tax or business LVT shifts do not appear costless to households.
- [ ] **`W6` — Statutory workforce breadth in `policyengine-fr`:** civil servants first (employer contributions and pension rules differ most from private sector), then self-employed (`SSI` / *micro-entrepreneur* / `BIC`/`BNC`), validated against `openfisca-france` and URSSAF/DGAFP tables.
- [ ] **`DMTG` (Inheritance & gift tax, `20.8 Md€` in 2024, AN Q11677):** demoted to Tier 2 — no current package moves it, aggregate national wealth is re-anchored each year, and the latest detailed DGFiP estate survey dates from 2010.
- [ ] **`W9` — Real-microdata (`ERFS` / `FPR` / CASD) eligibility check:** verify legal/institutional access conditions with INSEE/Progedo *before* writing any adapter code; never commit restricted files.

---

## 5. Explicitly Parked / Stop Doing

1. **Pause further demographic micro-tuning in `france-2040-sim/population/`** (aside from the targeted single/lone-parent pay & youth-jobs diagnostics in Step 6). Remaining 1–2% census residuals move 2040 headlines by `< 0.5` pt.
2. **Do not add new speculative `T2` supply-side levers** without primary French elasticities.
3. **Defer Phase 2 UX unification** (portal merge, *"Simuler mon foyer"*, 1-click *Note de chiffrage* export) until Tier 1 lands.

---

## 6. Remaining Execution Sequence (After 31 Dec 2026 Merges)

| Order | Status | PR / Workstream | Repo(s) | Patrick Decision First? |
|---|---|---|---|---|
| — | ✅ Done | `W2` (`france-2040-sim`), Priority A (D17), `W1` (linked one-debt Atlas + 40 draws), `W5` headline display, SMIC spillover, MVA + part-year PASS/RGDU, `OPEN_CHOICES.md`, faster CI | `budget_fr_sim_test #111–#112`, `france-2040-sim #85–#89`, `policyengine-fr #82–#84` | Completed 31 Dec 2026 |
| 1 | ⬜ Next | `W2` completion: refresh `census-households.csv.gz` (`31.98M`), bump `policyengine-fr` pin in `france-2040-sim` (picking up `#82–#84`), refresh `microsim-snapshot.json` in `budget_fr_sim_test`, add SHA-256 drift check in `sim-ops` | `policyengine-fr`, `france-2040-sim`, `budget_fr_sim_test`, `sim-ops` | Normal merges |
| 2 | ⬜ Open | [OPEN_CHOICES.md](OPEN_CHOICES.md) #6, #7, #8 & #10: COR post-2034 baseline growth, dynamic IR-cut & drift scaling in `budget_fr_sim_test`, retire legacy 40k panel in `france-2040-sim` | `budget_fr_sim_test`, `france-2040-sim` | **Yes** (sign-off on [OPEN_CHOICES.md](OPEN_CHOICES.md)) |
| 3 | ⬜ Open | **Priority B:** lever-by-lever self-financing decomposition (primary vs denominator), France-specific Laffer benchmark, hours+jobs overlap & `-30%` IR concavity check | `france-2040-sim`, `budget_fr_sim_test` | No for audit table; **yes** for any coefficient/concavity change |
| 4 | ⬜ Open | Step 6 remaining: singles `<65` & single-mother pay/jobs calibration; backtest jobs & top-10% drift; household excises (`TICPE`/tobacco) + SDES `95%` landlord share fix in `RENTS.md` | `france-2040-sim`, `policyengine-fr` | No |
| 5 | ⬜ Open | Step 7 (`W4`) & optional `W5` allocation: WID wealth Pareto `alpha`, close calibration items #3/#6/#7, split `estimé (analyse interne)` tags, optional *revenu élargi* decile view | Ecosystem-wide | Per item |
| 6 | ⬜ Open | Tier 2: `W7` (APU routing + EU rule), `W8` (`IS`/business-LVT incidence), `W6` (civil servants & self-employed), `DMTG`, `W9` check | Ecosystem-wide | Per item |
