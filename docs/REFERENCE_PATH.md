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

| Deficit, % of GDP | 2026 | 2027 | 2028 | 2029 | After that |
|---|---|---|---|---|---|
| **commission** (default; EC autumn 2026, no-policy-change) | 5.5 | 5.4 | 5.7 | — | The primary balance (before interest) changes with ageing costs and other spending |
| **officiel** (PLF 2027), comparison only | 5.4 | 5.0 | 3.9 | 2.8 | The primary balance changes by the same amount each year as in the default path |

**The default path is shared with `budget_fr_sim_test`, year by year** (decision of 24 December 2026,
[DECISION_NO_REFORM_PATH](DECISION_NO_REFORM_PATH.md)). GDP in euros and the primary balance are read from its file, at a fixed
version. This model then computes interest and debt with the same equations, so both give the same path. A test compares them.

- A package can never change its own reference: the primary balances are fixed numbers, and a test checks this.
- **The Commission's 2027 deficit already counts draft-budget measures** worth about 0.8 % of GDP. It is not a path without any effort in 2027.
- There is **no official path after 2029**. The HCFP notes that the April 2026 progress report (RAA) gave no trajectory beyond 2026.
  Every later year is a model extrapolation.

## Starting point, growth and interest

| Parameter | Value | Source |
|---|---|---|
| Debt at the end of 2025 | 3,460.1 Md€ | 115.7 % of GDP (Insee, 29 May 2026) |
| GDP 2026 | 3,077 Md€ | 2,991 Md€ in 2025, raised by the forecasts for 2026 |
| Real growth, inflation | Forecasts for 2026–27, then 1.05 % and 1.85 % a year | Median of four institutions, sourced in `budget_fr_sim_test` |
| Rate on new debt | 4.0 %, plus a premium above 119 % of GDP | [RISK_PREMIUM](RISK_PREMIUM.md) |
| Average rate on all debt in 2025, average life | 1.9 %, 8.45 years | `budget_fr_sim_test` |

**Interest by hand, 2027.** Debt rose from 3,460.1 to about 3,629 Md€ in 2026. The share of debt at the new rate is 1/8.45 plus the rise as a share of
debt (4.7 %): 16.5 %. Average rate: 83.5 % × 2.242 % + 16.5 % × 4.0 % = 2.53 %. Interest: 2.53 % × 3,629 = 91.9 Md€.

## After 2028

| Points of GDP | What it adds to the deficit | Source |
|---|---|---|
| Pensions | COR June 2026, central scenario: balance from −0.2 % of GDP (2025) to −2.4 % (2070) | Read in `budget_fr_sim_test` |
| Health and long-term care | EC 2024 Ageing Report, France: +0.030 point a year | Same |
| Other public spending | +0.03 point a year | Our estimate from Eurostat data; range 0 to 0.09. The Commission has no such rise |
| Receipts | +0.04 point a year from 2029 | Most tax thresholds follow prices, not pay ([DYNAMIC](DYNAMIC.md)); range 0 to 0.07 |
| Fuel and gas taxes that fade | +0.10 in 2031, 0.22 in 2036, 0.31 in 2040, 0.50 in 2050 | `budget_fr_sim_test`, since 25 December 2026: 34.0 Md€ of excise duties in 2025 (1.14 % of GDP), on a tax base that shrinks with electric cars and heating. Range 32.3 to 34.0 |

**Education is not in it.** Until 27 December 2026 this table said "less education". That was wrong: the path never counted it. The Commission expects France to
spend 0.5 point of GDP less on education by 2036, as pupils become fewer (Debt Sustainability Monitor 2025, table for France). Counting it would delay the crisis without reform by about a year and
help every package. The path was approved without it, so it is unchanged; the effect is shown as a variant in [UNCERTAINTY](UNCERTAINTY.md). To be decided by Patrick.

**Fuel and gas taxes, by hand.** Volumes sold fall by 38 % between 2025 and 2050 under current policies, while real GDP grows by 29 %: the base goes from 0.92 of its
2025 share of GDP in 2028 to 0.48 in 2050. 1.14 % × (0.92 − 0.48) = 0.50 point, or about 19 Md€ in euros of 2025. Four limits:
- Rates are assumed to follow prices. Frozen in euros, as they mostly have been, the loss would be 0.68 point in 2050.
- If France met its climate targets, the loss would be 0.95 point in 2050. The budget simulator offers that path; this one does not.
- A report of June 2026, read only through the press, quotes a loss of 15 to 30 Md€ in 2050. We could not check what it compares with. Here, receipts themselves fall by
  about 13 Md€ between 2025 and 2050 in euros of 2025 (34.0 × 38 %); compared with receipts that would have followed GDP since 2028, the model removes about 19.
- The loss is the same in every package. A reform that speeds up electric cars does not lose more.

The pension sources conflict:
- The COR has pension spending **rising** (14.1 % to 15.3 % of GDP by 2070), using Insee's lower
  fertility of about 1.45.
- The EC Ageing Report has it **falling** (14.4 % to 13.6 %), using fertility of about 1.8.

The COR is the national reference, the more recent of the two and the more prudent, so it is used here. The pension module
(`macro/pensions.py`) keeps its own copy of the COR table, for its memo of the pension system only.

## Calibration check (tests)

| Check | Model | Target |
|---|---|---|
| commission deficits 2026–28 | 5.50 / 5.40 / 5.70 | 5.5 / 5.4 / 5.7 |
| officiel deficits 2026–29 | 5.32 / 4.99 / 4.10 / 3.05 | 5.4 / 5.0 / 3.9 / 2.8 (published with lower interest rates) |
| commission interest 2026 / 2027 / 2028 / 2029 (Md€) | 77.6 / 91.9 / 105.5 / 119.3 | 79.2 / ~91 / >100 / >100 |
| commission debt 2036 | 149.2 % | 144 % (EC Debt Sustainability Monitor 2025, autumn-2025 base) |
| commission, forced restructuring | 2050, or 2044 if markets panic | Same years in `budget_fr_sim_test` |
| officiel, 2056 | deficit 9.0 %, debt 169 % | extrapolation, no published source |

**Like-for-like comparison.** Every scenario is measured against a reference built with the
same reference path, uncertainty band and AI / floor settings (`reference_request_for()` in
`simulator.py`). A mismatched reference raises an error. The scenario's AI assumption therefore
appears in both runs. AI gains are an option, off by default since 24 December 2026: we know of no official French
projection that counts them.

Debt is floored at zero. Any surplus beyond that is reported in `surplus_beyond_zero_debt_md`
and is never netted as negative debt.

## Limitations and figures to spot-check

- **Growth is constant from 2028.** The Debt Sustainability Monitor uses 0.7 % a year to 2036, against 1.05 % here.
- **Debt in 2036 is about 7 points above the Commission's projection** (144 %), which dates from its autumn 2025 forecast.
- **The Commission's forecast predates the final budget**, adopted on 18 December. Its next forecast, in spring, should replace it, in one place:
  the shared file.
- **Checked on 1 January 2027:**
  - the plan's deficits for 2028–29 (3.9 / 2.8 %) are in the
    [RESF 2027](https://www.economie.gouv.fr/files/files/directions_services/dgtresor/Publications/Rapports/PLF_2027_RESF.pdf) (table 21, page 134), with
    2.4 % in 2030 and a debt of 122.4, 121.9 and 120.9 % of GDP in 2028–30. The HCFP quotes the same path;
  - the government's growth forecasts for the next year were too high by **0.4 point on average** over 2004–2024, and by 0.3 since 2014, without the
    crisis years 2009, 2020 and 2021 (HCFP, quoted by the
    [Cour des comptes, April 2025](https://www.ccomptes.fr/sites/default/files/2025-04/20250416-conf-presse-RBDE-Certification-comptes-Etat-discours-PP.pdf)).
    The "1 point" written here before is the average with the crisis years.
- **Other forecasts of December 2026:** Banque de France, deficit of 5.5 % in 2026 and 5.4 % in 2027, as in the default path, growth of 0.2 and 0.5 %
  ([18 December](https://www.banque-france.fr/en/publications-and-statistics/publications/macroeconomic-projections-december-2026); 2027 deficit read in the press).
- After the last anchor (2029 for officiel, 2028 for commission), every value is a model
  extrapolation.
- The path explodes because r > g and the premium rises with debt. That is what "no policy change" means; it is not
  a forecast. The Atlas stops the lines at the restructuring year.
- For honesty: the 2025 deficit came in 0.3 point better than forecast (HCFP opinion on the PLRG 2025). The optimism is smaller for the next year
  (above) than in multi-year targets.

## Sources

- Insee, *Comptes nationaux des administrations publiques 2025* (Insee Première, May 2026): https://www.insee.fr/fr/statistiques/8997691
- HCFP, opinion on the PLF/PLFSS 2027, and the hearing slides (Oct 2026): https://www.hcfp.fr/
- HCFP, study note 2025-1 (programming laws versus outcomes): https://www.hcfp.fr/sites/default/files/2025-01/Note%20d'%C3%A9tude%20n%C2%B02025-1.pdf
- European Commission, autumn 2026 economic forecast, France: https://economy-finance.ec.europa.eu/economic-surveillance-eu-member-states/country-pages-including-country-reports/france/economic-forecast-france_en
- European Commission, *2024 Ageing Report* (Institutional Paper 279)
- COR, *Rapport annuel* June 2026 (via the Fipeco and Prefon summaries; the PDF could not be reached)
- Cour des comptes, *Situation et perspectives des finances publiques*, June 2026
