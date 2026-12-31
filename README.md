# France 2040 Simulator (`france-2040-sim`)

> [!WARNING]
> **Official French fiscal plans have been too optimistic for years, so the default reference path is the European Commission's no-policy-change forecast, not the government's plan.**
> - The 2023–27 programming law targeted deficits of 4.4 % (2024) and 3.7 % (2025); the outcomes were 5.8 % and 5.1 %.
> - The "below 3 %" date slipped from 2013 to 2027, then to 2029.
> - Debt targets were overshot by 5–20 points of GDP.
>
> The government's PLF 2027 path (`reference_variant="officiel"`, comparison only) assumes about 3 points of GDP of measures not yet legislated; packages measured against it would look more solvent than they are. Sources and calibration: [`docs/REFERENCE_PATH.md`](docs/REFERENCE_PATH.md).

Unified Python/NumPy policy orchestrator and **Campaign Atlas** static web application projecting France's economy, public finances, pension transition, and household living standards over **2026–2056** (headline milestone **2040**) plus a **2057–2075** macro pension/debt solvency tail.

## Documentation

| Read | For |
|---|---|
| **« Méthode et principaux choix »** on the Atlas page | Short summary: method, decisions and limits, in French |
| [`docs/METHODOLOGIE.md`](docs/METHODOLOGIE.md) | Full methodology in French: current results, how the calculation works, every decision with its reason, assumptions and known limits |
| [`docs/REFERENCE_PATH.md`](docs/REFERENCE_PATH.md), [`DECISION_NO_REFORM_PATH.md`](docs/DECISION_NO_REFORM_PATH.md), [`INCOME_TAX_RESPONSE.md`](docs/INCOME_TAX_RESPONSE.md), [`RISK_PREMIUM.md`](docs/RISK_PREMIUM.md), [`PENSION_TRANSITION_CALIBRATION.md`](docs/PENSION_TRANSITION_CALIBRATION.md), [`TRANSITION_TAX_FINANCING.md`](docs/TRANSITION_TAX_FINANCING.md), [`AI_CAPTURE.md`](docs/AI_CAPTURE.md), [`GROWTH_EFFECTS.md`](docs/GROWTH_EFFECTS.md), [`HOUSEHOLD_PENSION_CUTS.md`](docs/HOUSEHOLD_PENSION_CUTS.md), [`CORPORATE_TAX_EFFECT.md`](docs/CORPORATE_TAX_EFFECT.md) | Technical notes: sources, worked examples, sensitivity |
| [`docs/DYNAMIC.md`](docs/DYNAMIC.md), [`HOUSEHOLD_POPULATION.md`](docs/HOUSEHOLD_POPULATION.md) | The simulated households, and their link with the public accounts |
| [`docs/GOALS.md`](docs/GOALS.md), [`UNCERTAINTY.md`](docs/UNCERTAINTY.md) | How close packages come to the goals for 2040, and how sure that is |
| [`docs/OPEN_CHOICES.md`](docs/OPEN_CHOICES.md) | One page: the choices still open, and what each would change |
| [`docs/OPEN_CALIBRATION_ITEMS.md`](docs/OPEN_CALIBRATION_ITEMS.md), [`ECOSYSTEM_STATUS.md`](docs/ECOSYSTEM_STATUS.md) | What still has to be verified; how the repositories fit together |
| [`THEORY.MD`](THEORY.MD) | Why the model is built this way |
| [`docs/SPEC_V1.md`](docs/SPEC_V1.md), [`docs/REVIEW_2026-12-17.md`](docs/REVIEW_2026-12-17.md) | History: original specification and external review |

## Key Design Principles

1. **Three Epistemic Lever Tiers (displayed on every UI slider):**
   - **Tier 1 (`T1 · Chiffrage statutaire`)**: A published budget yield per unit (e.g. 7.5 Md€ per VAT point) times the size of the reform. A simulated population, run through [`policyengine-fr`](https://github.com/alles-delenda-est/policyengine-fr), shows *who pays*, year by year ([DYNAMIC](docs/DYNAMIC.md)).
   - **Tier 2 (`T2 · Canal macro`)**: An estimated effect on growth or employment, with `Prudent / Central / Ambitieux` bands. Each effect has a low, central and high value with its source; housing, energy and immigration are mostly assumptions ([values](docs/GROWTH_EFFECTS.md)). Rises of VAT, CSG, income tax, employer contributions and corporate tax cost growth as cuts bring it; the land tax is assumed not to.
   - **Tier 3 (`T3 · Trajectoire d'économies supposée`)**: Assumed multi-year public-spending savings path with an explicit benchmark & sensitivity band.
2. **No Free Lunches (`financement` rule):** Every tax-cut lever explicitly pairs with a funding rule (`deficit`, `tva`, `csg`, `lvt_incremental`, or `depenses`), including post-capitalisation land-value tax shrinkage and private-tenant rent absorption (`absorption_loyers`).
3. **Side-by-Side Epistemic Credibility:** Every headline scenario runs alongside a **very pessimistic case** (no growth gain from reforms, growth cost of VAT, CSG and income-tax rises at its high value, no profits or dividends brought back by a corporate-tax or flat-tax cut, half of the assumed savings); whether the flagship package (`paquet_complet_2040`) stabilises debt there is a *reported result*, not an assumption.
4. **Open simulated population:** 10,500 households built from published census, tax and survey tables (Insee, DGFiP, DREES), with more records at the top, simulated year by year to 2056 ([HOUSEHOLD_POPULATION](docs/HOUSEHOLD_POPULATION.md), checked on 2015-2023 in [BACKTEST](docs/BACKTEST.md) and on 2006-2015 in [BLIND_TEST](docs/BLIND_TEST.md)). An older panel of 40,000 households, a picture of 2025, stays in the code as a cross-check; its results are no longer published.

## Quickstart

```bash
# Install (the `microsim` extra is the policyengine-fr household engine, pinned in pyproject.toml;
# the household results of the Atlas need it)
pip install -e ".[microsim,dev]"

# Run tests and regenerate the two files of the Atlas: accounts, then households (four draws, 3 GB of memory each)
python -m pytest tests/ -q
python -m france_2040.cli --out web/public/data/atlas-export.json
python -m france_2040.dynamic.cli --seed 1 --out draw-1.json   # and 2, 3, 4
python -m france_2040.dynamic.cli --merge draw-1.json draw-2.json draw-3.json draw-4.json --out web/public/data/dynamic.json
python -m france_2040.doc_tables   # refresh the result tables in docs/

# Build and preview the Campaign Atlas UI
cd web
npm install
npm run build
npm run dev
```
