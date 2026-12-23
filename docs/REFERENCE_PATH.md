# Reference path: sources, calibration and the optimism warning

Every policy package in this simulator is measured against a reference ("no reform") path for
the consolidated public accounts (APU). The code is in `src/france_2040/macro/reference_path.py`,
and the tests are in `tests/test_reference_path.py`. Read the warning below before quoting any
result.

> [!WARNING]
> **French official fiscal projections have been too optimistic for years.**
> - The 2023–27 programming law targeted a deficit of 4.4 % of GDP for 2024 and 3.7 % for 2025.
>   The outcomes were 5.8 % and 5.1 % (Insee).
> - The date for getting back below a 3 % deficit has slipped from 2013 to 2027, then to 2029.
> - The debt target at the end of each programming law was overshot: by 15 points of GDP in
>   2017, 5 points in 2019 and 20 points in 2022 (Covid and the energy shock fall in between).
>   Source: HCFP study note 2025-1.
> - The 2026 budget law forecast a 5.0 % deficit for 2026, already re-estimated at 5.4 %.
>
> **The default reference is therefore the European Commission's no-policy-change path
> ("commission"; Patrick's decision of 2026-12-17: no unvoted savings).** The government's
> PLF 2027 **plan** ("officiel") is kept for comparison only. It is not a no-policy-change
> projection: it assumes about 3 points of GDP of measures that are not yet legislated. A
> package measured against it would look more solvent than it is, because the plan's assumed
> effort would be added to the package's own.

## The two variants

| % of GDP | 2026 | 2027 | 2028 | 2029 | After that |
|---|---|---|---|---|---|
| **officiel**, deficit (PLF 2027) | 5.4 | 5.0 | 3.9 | 2.8 | 2029 primary balance held, plus ageing drift |
| **commission**, deficit (EC autumn 2026, no-policy-change) | 5.5 | 5.4 | 5.7 | — | 2028 primary balance held, plus ageing drift (DSM convention) |

How the anchors are built:
- The primary-balance anchors are the published deficit minus the interest charge this model
  computes. They are fixed numbers, so a package can never change its own reference; a test
  checks this.
- There is **no official path after 2029**. The HCFP notes that the April 2026 progress report
  (RAA) gave no trajectory beyond 2026. Every year after the anchors is a model extrapolation.

## Starting point and interest (`config.py`)

| Parameter | Value | Source |
|---|---|---|
| Debt at the start of 2026 | 3,460 Md€ | End-2025 debt of 115.7 % of GDP (Insee, 29 May 2026). 2025 GDP ≈ 2,990 Md€, from the 152.5 Md€ = 5.1 % deficit. |
| 2026 interest | 79.2 Md€ | PLF 2027 |
| Issuance rate `RATE_STAR` | 3.75 % (4.38 % at first, then 3.5 % until 2026-12-18) | AFT average on 2026 medium/long-term issuance: 3.71 %. Reproduces 79 Md€ (2026), about 91 Md€ (2027, PLF 2027) and over 100 Md€ by 2028. See RISK_PREMIUM.md, "Base rate" |
| Spread | +3 bp per point of debt above 115.7 %, no cap (default "centrale" preset) | Sourced presets 0 / 2 / 3 / 6 bp: see RISK_PREMIUM.md |
| Real growth | 1.1 %/yr, constant | Close to the EC Ageing Report's potential growth for France; see the limitations |

The old values (debt 3,620 Md€, issuance rate 4.38 %) made interest climb to 27 % of GDP by
2056. That interest is what drove the "−30 % deficit, 372 % debt" reference the external review
flagged.

## Ageing drift (both variants, from 2030)

Ageing costs are in % of GDP relative to 2025.

| | 2030 | 2040 | 2045 | 2050 | 2056 | 2070 | Source |
|---|---|---|---|---|---|---|---|
| Pensions | 0.0 | 0.4 | 0.7 | 1.0 | 1.36 | 2.2 | COR June 2026, central: pension balance −0.2 (2025) to −2.4 (2070) |
| Health + long-term care − education | interpolated | | −0.2 | | ≈ −0.07 | +0.1 | EC 2024 Ageing Report, France baseline |

The pension sources conflict:
- The COR has pension spending **rising** (14.1 % to 15.3 % of GDP by 2070), using Insee's lower
  fertility of about 1.45.
- The EC Ageing Report has it **falling** (14.4 % to 13.6 %), using fertility of about 1.8.

The COR is the national reference, the more recent of the two and the more prudent, so it is
used here. The pension module (`macro/pensions.py`) uses **the same COR table**, so pension
ageing costs have a single source.

## Calibration check (tests)

The checks use the reference **without the model's AI productivity boost** (prudent band, `ai_enabled=False`).
No official source contains that boost.

| Check | Model | Target |
|---|---|---|
| officiel deficits 2026–29 | 5.38 / 4.98 / 4.04 / 2.93 | 5.4 / 5.0 / 3.9 / 2.8 |
| commission deficits 2026–28 | 5.48 / 5.48 / 5.86 | 5.5 / 5.4 / 5.7 |
| Interest 2026 / 2027 / 2028 / 2029 (Md€), commission | 79.2 / 91.3 / 103.3 / 115.6 | 79.2 / ~91 / >100 / >100 |
| commission debt 2036 | 147.4 % | 144 % (EC Debt Sustainability Monitor 2025, autumn-2025 base) |
| Long run, 2056 | officiel: deficit 6.3 %, debt 140 %; commission: deficit 25.1 %, debt 313 % | extrapolation, no published source |

**Like-for-like comparison.** Every scenario is measured against a reference built with the
same reference path, uncertainty band and AI / floor settings (`reference_request_for()` in
`simulator.py`). A mismatched reference raises an error. The scenario's AI assumption therefore
appears in both runs and cancels out of the package's measured effect. The reference paths
shown in the Atlas warning are the AI = 0 ones.

Debt is floored at zero. Any surplus beyond that is reported in `surplus_beyond_zero_debt_md`
and is never netted as negative debt.

## Limitations and figures to spot-check

- **Growth is constant at 1.1 %.** The Commission expects 0.4 % (2026) and 0.6 % (2027), and the
  DSM uses 0.7 % to 2036. Because of this, debt runs about 1–2.5 points of GDP below the
  published paths in 2026–27, and the commission variant is still somewhat optimistic. A
  time-varying growth path is a follow-up: it touches every GDP scaling in the model.
- Figures to spot-check before public use:
  - the PLF 2027 deficits for 2028–29 (3.9 / 2.8) come from one secondary source;
  - the Commission's 2028 deficit (5.7 %) was not found in a second source;
  - the HCFP finding that government growth forecasts for 2004–2023 exceeded outcomes by about
    1 point a year (study note 2024-2, quoted in the Coquerel report) was not checked against
    the note itself, so it is left off the Atlas warning.
- After the last anchor (2029 for officiel, 2028 for commission), every value is a model
  extrapolation.
- The 2056 values are model extrapolations. The commission variant explodes after about 2036
  because r > g and the spread rises with debt. That is what "no policy change" means; it is not
  a forecast.
- For honesty: since the HCFP was created in 2013, next-year forecasts have been roughly
  unbiased, and the 2025 deficit came in 0.3 point better than forecast (HCFP opinion on the
  PLRG 2025). The optimism is concentrated in multi-year targets.

## Sources

- Insee, *Comptes nationaux des administrations publiques 2025* (Insee Première, May 2026): https://www.insee.fr/fr/statistiques/8997691
- HCFP, opinion on the PLF/PLFSS 2027, and the hearing slides (Oct 2026): https://www.hcfp.fr/
- HCFP, study note 2025-1 (programming laws versus outcomes): https://www.hcfp.fr/sites/default/files/2025-01/Note%20d'%C3%A9tude%20n%C2%B02025-1.pdf
- European Commission, autumn 2026 economic forecast, France: https://economy-finance.ec.europa.eu/economic-surveillance-eu-member-states/country-pages-including-country-reports/france/economic-forecast-france_en
- European Commission, *2024 Ageing Report* (Institutional Paper 279)
- COR, *Rapport annuel* June 2026 (via the Fipeco and Prefon summaries; the PDF could not be reached)
- Cour des comptes, *Situation et perspectives des finances publiques*, June 2026
