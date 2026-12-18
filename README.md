# France 2040 Simulator (`france-2040-sim`)

> [!CAUTION]
> **Pre-alpha: results are not valid.** A review of the first version (2026-12-17) found defects that decide the headline results, including a wrong-signed demand effect and a pension transition missing from the debt path. Do not quote, publish or present any figure from this simulator until the fixes listed in [`docs/REVIEW_2026-12-17.md`](docs/REVIEW_2026-12-17.md) are merged.

> [!WARNING]
> **Official French fiscal plans have been too optimistic for years, so the default reference path is the European Commission's no-policy-change forecast, not the government's plan.**
> - The 2023–27 programming law targeted deficits of 4.4 % (2024) and 3.7 % (2025); the outcomes were 5.8 % and 5.1 %.
> - The "below 3 %" date slipped from 2013 to 2027, then to 2029.
> - Debt targets were overshot by 5–20 points of GDP.
>
> The government's PLF 2027 path (`reference_variant="officiel"`, comparison only) assumes about 3 points of GDP of measures not yet legislated; packages measured against it would look more solvent than they are. Sources and calibration: [`docs/REFERENCE_PATH.md`](docs/REFERENCE_PATH.md).

Unified Python/NumPy policy orchestrator and **Campaign Atlas** static web application projecting France's economy, public finances, pension transition, and household living standards over **2026–2056** (headline milestone **2040**) plus a **2057–2075** macro pension/debt solvency tail.

## Key Design Principles

1. **Three Epistemic Lever Tiers (displayed on every UI slider):**
   - **Tier 1 (`T1 · Moteur statutaire`)**: Computed directly on the 40,000-household panel via [`policyengine-fr`](https://github.com/alles-delenda-est/policyengine-fr).
   - **Tier 2 (`T2 · Canal macro — élasticité sourcée`)**: Driven by a cited macro/structural elasticity with `Prudent / Central / Ambitieux` uncertainty bands.
   - **Tier 3 (`T3 · Trajectoire d'économies supposée`)**: Assumed multi-year public-spending savings path with an explicit benchmark & sensitivity band.
2. **No Free Lunches (`financement` rule):** Every tax-cut lever explicitly pairs with a funding rule (`deficit`, `tva`, `csg`, `lvt_incremental`, or `depenses`), including post-capitalisation land-value tax shrinkage and private-tenant rent absorption (`absorption_loyers`).
3. **Side-by-Side Epistemic Credibility:** Every headline scenario runs alongside its **`Prudent / AI = 0`** counterpart; whether the flagship package (`paquet_complet_2040`) remains solvent under the `AI = 0` floor is a *reported result*, not an assumption.
4. **Open 40,000-Household Panel + Pluggable Adapters:** Default `PublishedTablesAdapter` calibrates 40,000 households (`I1–I6` income ladder + `W1–W3` tiered wealth booster, Kish `deff ≈ 1.42`, `n_eff ≈ 28,000`) from open DGFiP / Insee / WID / `LVTShift` tables via quantile placement, *gpinter*-style Pareto tails, and Deville–Särndal bounded-logit raking.

## Quickstart

```bash
# Run tests and regenerate the Campaign Atlas JSON export
python -m pytest tests/ -q
python -m france_2040.cli --out web/public/data/atlas-export.json

# Build and preview the Campaign Atlas UI
cd web
npm install
npm run build
npm run dev
```
