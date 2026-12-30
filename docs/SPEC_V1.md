# France 2040 Simulator (`france-2040-sim`) — Consolidated Specification v1.0

> **Original specification, kept for the record.** The model has moved on since 17 December 2026. Where the
> two differ, [METHODOLOGIE.md](METHODOLOGIE.md) and the code are right. Main differences:
>
> | Specification | Model today |
> |---|---|
> | Tier 1 computed on the household panel by `policyengine-fr` | Published yields per unit; the panel only shows who pays |
> | Four packages | Five: the Chile switch is a separate variant (`paquet_complet_variante_chili`) |
> | 25 levers | 26: `ir_abattement_pensions` removes the 10 % tax allowance on pensions |
> | Yearly raking and a longitudinal panel | Raked once; its household table, a one-year picture, is no longer published since 29 December 2026 |
> | Three-block public accounts | Fixed 78/14/8 split of one balance |
> | Growth decomposed "with primary citations" | Studies cited per lever, but the coefficients are not derived from them (open item 10) |
> | Optional fertility channel (#2) | Not implemented |
> | Targeted pension indexation (`dp6`, #15) | Not implemented: all pensions are indexed alike |
> | Flagship "must remain solvent" at the floor | Reported, never imposed |

**Status on 17 December 2026:** Locked architecture & policy specification (post Round 1, Round 2, `weekend-review/worktree-france-2040-round2-review`, and `LVTShift/docs/france-2040-integration`).  
**Date:** 2026-12-17  
**Target Public Repo:** `alles-delenda-est/france-2040-sim`

---

## 1. Locked Architectural Decisions

1. **Simulation Horizon:**
   - **2026–2056** (30-year longitudinal household panel + 3-bloc Maastricht macro model), with **2040** as the headline campaign milestone.
   - Lightweight **macro-only tail (2057–2075)** with levers frozen at 2056 settings to report funded-pension transition debt peak (`peakDebtYear`) and full debt clearance (`debtFreeYear`), avoiding any appearance of back-loaded free lunches.
2. **40,000-Household Open Synthetic Panel (`N_SAMPLE = 40,000`, `N_HOUSEHOLDS = 31,700,000` France métropolitaine):**
   - **100% open & reproducible build** (`PublishedTablesAdapter`) fitted to published DGFiP / Insee / WID / Filosofi / `LVTShift` tables, with a clean `CalibrationSourceAdapter` interface so restricted microdata (`hvp_microdata`, `filosofi_casd`, `pote_casd`) can plug in later without redesign.
   - **Stratification:** Income ladder (`I1`–`I6`: `P0–P90` @ 260/centile, `P90–P99` @ 700/centile, `P99–P99.9` @ 450/thousandth, `P99.9–P99.99` @ 200/ten-thousandth, `P99.99–P99.999` @ 60/hundred-thousandth, `P99.999–P100` open @ 210) **plus** tiered wealth booster (`W1`: `2,000`, `W2`: `1,250`, `W3`: `450` for top-1% wealth households below `P99` income), refined by a Bankier power / Bethel compromise allocator (`Kish deff ≈ 1.42`, `n_eff ≈ 28,000`).
   - **Variance control:** Quantile placement inside closed strata; open tails (`I6`, `W3`) modelled via Pareto conditional mean $\alpha / (\alpha - 1) \cdot x_a$ (Blanchet–Fournier–Piketty *gpinter* convention) and flagged as modelled tail points rather than representative people.
   - **Deville–Särndal bounded-logit raking** (`0.3×–3×` weight trimming) annually to Insee/COR/macro margins. UI enforces a **≥ 30 unweighted records** reporting rule per cell.
3. **Growth Credibility & Epistemic Framing:**
   - Neutral engine with advocacy presets on top (`statu_quo`, `consolidation_classique`, `choc_offre_etat`, `paquet_complet_2040`).
   - Full **3-band epistemic slider (`Prudent / Central / Ambitieux`)** decomposing 2040 & 2056 real GDP euro-for-euro by channel with primary citations.
   - Every headline result displays its **`Prudent / AI = 0`** floor counterpart side by side; **`paquet_complet_2040` must remain solvent under `AI = 0`**. *(Superseded Dec 2026: solvency is a reported result, never asserted; since 2026-12-18 the flagship uses Équinoxe 2025, and the Chile switch is `paquet_complet_variante_chili`.)*
4. **Canonical `policyengine-fr` Baseline (Corrected Dec 2026 State):**
   - `policyengine-fr` `main` (plus PRs #60, #61, and the Phase 0 2026 RGDU PR) already implements full 2024–2025 statutory rules (including RSA, Prime d'activité, ASPA, APL, PFU, TVA/BDF consumption, employer `cotisations_patronales`, ARE, D-P6, annualised DMTO, and LVT S1–S3_IFI), plus **2026 RGDU** (Loi 2025-199 / Décret 2026-509), **2026 enacted URSSAF/CAF parameters**, and family/RGDU reform factories.

---

## 2. Three-Tier Lever Classification (Shown on Every UI Slider)

Every slider displays a visible tier badge; Tier 1 levers that also induce a macro elasticity separate **T1 static micro** from **T2 behavioural/macro** in the decomposition.

- **Tier 1 (`T1 · Moteur statutaire`)**: Computed directly on the 40k household panel by `policyengine-fr`.
- **Tier 2 (`T2 · Canal macro — élasticité sourcée`)**: Driven by a cited macro/structural elasticity with `Prudent / Central / Ambitieux` band.
- **Tier 3 (`T3 · Trajectoire d'économies supposée`)**: Assumed multi-year public-spending savings path with a cited benchmark & sensitivity band.

| Family | # | Lever ID | Tier | Mechanism & Updated 2026 Baseline Notes |
|---|---|---|---|---|
| **A. Family & Demography** | 1 | `af_deplafonnement` | **T1** | Abolish 2015 AF means-testing (~€1 bn/yr, DSS 2025) |
| | 2 | `af_premier_enfant_ou_taux` | **T1** (+opt. T2) | Extend AF to 1st child (€2.8–3.6 bn/yr) or scale BMAF; optional fertility channel (off by default, `0` in Prudent) |
| | 3 | `ir_plafond_qf` | **T1** | Raise or uncap Quotient Familial ceiling (`1,807 €`/half-part general in 2025/2026 IR; `4,262 €` single parent) |
| **B. Tax Shift & Land / Capital** | 4 | `lvt_scenario` / `lvt_increment` | **T1** + **T2** | Mode (a) Equal-yield `S1`–`S3` ± IFI (replaces TFPB, THRS, DMTO; disables #19); Mode (b) Incremental LVT funding source with post-capitalisation solver (`art. 72-2` revenue-assignment rule) |
| | 5 | `ir_bareme_delta` | **T1** (+T2 ETI/emig) | Proportional IR rate shift or bracket freeze |
| | 6 | `pfu_delta` | **T1** (+T2) | Shift PFU IR (`12.8%`) / capital PS (`18.6%` LFSS 2026) |
| | 7 | `tva_normal` | **T1** (+T2) | Shift 20% standard VAT (static BDF incidence + supply/wedge) |
| **C. Labour Wedge & Labour Market** | 8 | `cotis_patronales_delta` | **T1** (+T2) | Shift employer cotisations (`make_cotisations_patronales_delta_reform`) + `cout_du_travail` employment band (Haut Conseil / CAE Focus) |
| | 9 | `csg_activite_delta` | **T1** (+T2) | Shift activity or all-bases CSG |
| | 10 | `travail_licenciement` | **T2** | EPL / CDI predictability reform (low-confidence channel; weight 0.325 in $\Phi$, second to #24, an assumption) |
| | 11 | `travail_assurance_chomage` | **T1** (+T2) | ARE replacement/duration/degressivity (2026 baseline: 57%, 18/22.5/27m, 30% deg. > €92.57/day, RC cap) |
| | 12 | `smic_rgdu_slope` | **T1** (+T2) | Move the **2026 RGDU** (`P = 1.75`, `Tmin = 2%`, exit `3 SMIC`, frozen SMIC ref `1,823.03 €`) towards a linear relief to `2.5 SMIC` (`P = 1`, `Tmin = 0`, SMIC rate −4.05 pts); static cost from `macro/rgdu_cost.py` (~2.1 Md€ at intensity 1) |
| **D. Pensions & Capitalisation** | 13 | `pension_mode` | **T2** | PAYG / Équinoxe 2025 / Sweden NDC+PPM / Chile funded (`CapiModel` single-pocket + CPI-indexed transfers + 2057–2075 tail) |
| | 14 | `age_legal` | **T2** | Legal retirement age (`62–67` or indexed); baseline includes **Loi 2025-1403 suspension** (1 Sept 2026 → 1 Jan 2028; 1964 cohort 62y9m/170q; 64 from 1969 cohort) |
| | 15 | `indexation_pensions` / `dp6` | **T1** (+T2 offset) | Uniform or targeted above-threshold (`24 k€`) pension indexation |
| | 16 | `hlm_cdc_transition` | **T2 (Financing)** | HLM sales + CDC equity endowment — **ESA 2010 financing / gross-debt reduction only, never deficit reduction** |
| **E. Housing Supply & Mobility** | 17 | `logement_offre_plu` | **T2** | PLU/ZAN permitting deregulation → rental elasticity & spatial mobility; **reduces $\pi_{\text{sub}}$ in rent absorption** |
| | 18 | `logement_loyers` | **T2** | Lift rent control (local scope: extended to Nov 2028 across 9 territories / 68 communes) |
| | 19 | `dmto_reduction` | **T1** (+T2) | Standalone DMTO cut when LVT is off (disabled automatically when LVT mode (a) active) |
| **F. Public Spending, State & Growth** | 20 | `dep_admin_millesfeuille` | **T3** | Territorial/operator consolidation savings path (no double counting with AI public-sector productivity) |
| | 21 | `ondam` | **T3** | Healthcare ONDAM efficiency path relative to EC ageing drift |
| | 22 | `dep_regalien_education` | **T3** (+T2 human cap.) | COFOG reallocation across education, defence, security |
| | 23 | `is_impots_prod` | **T2** | Corporate IS & remaining production tax cuts (capital deepening) |
| | 24 | `energie_deregulation` | **T2** | Post-ARENH industrial electricity cost (baseline: LFI 2025 art. 17 EDF nuclear levy above €78/€110 MWh) & datacenter/grid permitting |
| **G. Immigration** | 25 | `immigration_selection` | **T2** | Non-EU selective skill/work mix shift (volume remains demographic scenario; capped by EU free movement, asylum & ECHR Art. 8 family reunification) |

### Funding Selector (`financement`) on Every Tax Cut
Every tax-cut lever (#3, #5, #6, #8, #9, #12, #19, #23) carries an explicit `financement` rule:
`deficit` (default honest cost) | `tva` | `csg` | `lvt_incremental` | `depenses` (capped at modelled #20–#22 savings).

---

## 3. Mathematical Coupling Specifications

1. **Exact Post-Capitalisation Incremental LVT Solver (`lvt_housing.py`):**
   - Land value with 100% capitalisation (60% sensitivity):
     $$\frac{\Delta V}{V_0} = -\frac{\tau_{\text{inc}}}{r - g + \tau_0 + \tau_{\text{inc}}}, \qquad V_1(\tau_{\text{inc}}) = V_0 \left(1 + \frac{\Delta V}{V_0}\right)$$
   - Incremental yield is $\tau_{\text{inc}} \cdot V_1(\tau_{\text{inc}})$ (strictly bounded by land rent $R = (r - g + \tau_0) V_0$). When `financement = lvt_incremental` requests target revenue $Y_{\text{target}}$, the solver inverts the quadratic/rational equation exactly rather than using the linear €4 bn per `0.1 %` approximation.
   - Displays both $\tau_{\text{inc}}$ (‰) and rent-absorption share $\tau_{\text{total}} / r_{\text{land}}$.
2. **Rent Absorption × Planning Deregulation (`absorption_loyers`):**
   - For private-sector tenants only (0 for social housing and owners):
     $$\text{absorption}(t, z) = s_H(z) \cdot \eta_Y \cdot \pi_{\text{sub}}(t, z, \text{plu\_dereg})$$
   - Where `plu_dereg` (#17) lowers $\pi_{\text{sub}}$ endogenously as supply elasticity improves. Absorbed rents capitalise into spatial-stratum land values, expanding the LVT base.
3. **AI × Labour Saturating Level Shift (`ai_productivity.py`):**
   - Modeled as a **transitory S-curve ramp over 2026–2040** that saturates thereafter (level effect, not permanent growth rate):
     - **Prudent:** `+0.10 pp/yr` TFP peak (~1% cumulative level gain)
     - **Central:** `+0.30 pp/yr` TFP peak (~3% cumulative level gain, OECD/Bergeaud/IMF European midpoint)
     - **Ambitieux:** `+0.65 pp/yr` TFP peak (~6.5% cumulative level gain, OECD G7 rapid-adoption upper bound)
     - **AI = 0 toggle:** hard zero-AI floor.
   - Capture rate $\Phi$ starts at `0.72` (OECD ratio of France to the United States, since 2026-12-25; `0.62` before) and is capped at `0.85` (assumption; never `1.0`), raised by energy/compute/product-market deregulation (#24, weight 0.50) and EPL reform (#10, 0.325); unemployment insurance (#11) has no weight since 2026-12-23 (no evidence found); the RGDU redesign (#12) has no capture effect since 2026-12-22 (plausible but unquantified, and already counted in its labour-wedge effect). The RGDU weight is not reassigned, so the levers can reach at most ~`0.83`. No source identifies these weights; readers see low / central / high options (`docs/AI_CAPTURE.md`).

---

## 4. Open Calibration Items (`docs/OPEN_CALIBRATION_ITEMS.md`)

1. WID/GGP top-wealth shares (wealth Pareto $\alpha$).
2. Exact DGFiP *Analyses* n°08 income–wealth overlap xlsx cross-check.
3. Primary-source elasticities from Bozio–Wasmer (Oct 2024) & CAE *Focus* (June 2026).
4. Fertility elasticities for #2 (1st-child AF / BMAF).
5. France-specific LVT capitalisation rate empirical sensitivity beyond Palmon & Smith (1998).
6. Final reconciled 2026 ARE legal decree citations.
7. Insee national-accounts sector classification of OPH social-housing bodies.
