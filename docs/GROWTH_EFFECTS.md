# Growth effects of the reforms

*Set on 2026-12-23 at Patrick's request: corporate tax at 0.10 with 0.04 and 0.20 as options, the missing cost
of tax rises, sources for housing, energy and immigration. Code: `macro/growth_effects.py`; values:
`GROWTH_EFFECT_RANGES` in `parameters.py`, all in the catalogue shown on the Atlas.*

## What changed

| | Before | Now |
|---|---|---|
| Values | Fixed in the code, not catalogued, no derivation | Low, central and high value for each lever, catalogued |
| VAT, CSG and income-tax rises | No growth cost | Lower GDP, also when VAT or CSG pays for a tax cut |
| Rise of employer contributions or corporate tax | No growth cost | Costs as much as a cut brings |
| Bands | One multiplier for all effects: 0.65, 1, 1.35 | Prudent: low gains, high costs. Ambitious: the opposite |
| Former "prudent floor" | No growth effect at all | Renamed **very pessimistic case**: no gains, and the cost of tax rises at its high value |

The very pessimistic case also has no AI gain and half of the assumed savings. All of this going wrong together is
unlikely: it is a stress test, not a cautious forecast.

## Values

% of GDP, once the reform is fully in place (8 years). The generated table is in
[METHODOLOGIE](METHODOLOGIE.md#34-la-croissance).

| Lever | Low / central / high | Before | Where it comes from |
|---|---|---|---|
| Employer contributions, per point | 0.11 / 0.18 / 0.29 | 0.22 | `budget_fr_sim_test`, `docs/sigma-fiscal.md`: labour-supply elasticity 0.25 (0.15–0.40), Elminejad et al. (2023) |
| CSG, per point | 0.14 / 0.24 / 0.38 | 0 | Same method |
| Standard VAT rate, per point | 0.07 / 0.12 / 0.19 | 0 | Same method |
| Income tax, per % of the schedule | 0.015 / 0.038 / 0.069 | 0 | Same engine, response by tax bracket. No published package uses this lever |
| Corporate and production taxes, per point | 0.04 / **0.10** / 0.20 | 0.20 | [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md). Production taxes alone: 0.02–0.19 |
| Unemployment insurance, per % | 0.017 / 0.032 / 0.049 | 0.03 | Banque de France, Bulletin 264/1 (2026), converted by the same engine |
| Legal age, per year | 0.30 / 0.50 / 0.70 | 0.38 | DG Trésor simulations for the COR (March 2026), 64 to 65: +0.5 % after 5 years, +0.7 % after 18 |
| Minimum-wage relief redesign | 0.03 / 0.10 / 0.20 | 0.10 | Bozio-Wasmer (2024), decision of 2026-12-22, unchanged |
| **Housing permits** | 0.15 / 0.40 / 0.70 | 0.65 | Assumption, see below |
| **Energy and industrial permits, AI excluded** | 0 / 0.10 / 0.30 | 0.45 | Assumption, see below |
| **Skilled immigration** | 0 / 0.20 / 0.45 | 0.30 | Assumption, see below |

### The three weakest values

Patrick confirmed energy (0.10) and immigration (0.20) on 2026-12-24. Housing is still to be decided, with the number of extra
homes a year that full intensity stands for.

**Housing permits (0.40).** The UK Office for Budget Responsibility (March 2025) puts the English planning reform at
+0.2 % of GDP by 2029-30 and "over 0.4 %" in 2034-35. It is a comparable reform in another country. The source formerly
cited, Hsieh and Moretti (2019), is about US cities and has been strongly contested (Greaney 2026). High value: 0.7 %, the
most the IMF (WP/25/104) credits to **all** business-regulation reforms together, land planning included, in advanced EU
economies. Low value: the earlier Gemini review in `budget_fr_sim_test`.

**Energy and industrial permits (0.10).** We found no study that measures such a reform. The former 0.45 cited an IMF
paper (WP/25/67, "AI and Productivity in Europe") about AI, whose gains the model counts separately: it was
probably counted twice. Two landmarks:
- La Fabrique de l'industrie (2023): *doubling* the electricity price cuts French industrial turnover by 9.7 Md€. In
  proportion, a 10 % price cut adds 0.03 % of GDP in turnover, so about 0.01 % in value added if that is a third of it.
- The IMF ceiling above. With housing, the central total is 0.5 %, below 0.7 %. The former total was 1.1 %. In the
  ambitious band the two add up to 1.0 %, above that ceiling: read that band as optimistic.

**Skilled immigration (0.20).** The lever keeps the number of arrivals fixed and shifts them towards skilled jobs. Two
studies disagree:
- Basso, Mathur and Peri (2026), EU-14-plus countries: skilled arrivals equal to 1 % of adults go with 1.5 % more GDP
  per worker (significant at 10 % only). If 20,000 arrivals a year become skilled for 8 years, that is 0.3 % of adults,
  so +0.45 % of GDP: our high value. **The 20,000 is our assumption**; 51,190 first permits were issued for work in 2025.
- Jaumotte et al. (IMF 2016): migrants raise GDP per person, but skilled and low-skilled migrants do so equally. A shift
  at a fixed total then brings nothing: our low value.

## Worked example: full package, 2040

Central band. % of GDP.

| Effect | Calculation | Result |
|---|---|---|
| Employer contributions | 3.5 points × 0.18 | +0.63 |
| Relief redesign | full intensity × 0.10 | +0.10 |
| Unemployment insurance | 15 % × 0.032 | +0.48 |
| Legal age | 2.5 years × 0.50 | +1.25 |
| Housing, corporate, energy, immigration | 0.40 + 2 × 0.10 + 0.10 + 0.75 × 0.20 | +0.85 |
| VAT | (3 points + 0.37 to finance the relief) × −0.12 | −0.40 |
| CSG | 1.5 points × −0.24 | −0.36 |
| **Total** | | **+2.55** (before: +4.00) |

Prudent band: +1.65 of gains and −1.21 of costs, so +0.44. Ambitious band: +5.44 and −0.45, so +4.99. Very pessimistic
case: −1.21.

## Effect on the results

Commission reference, borrowing, central band unless stated. This is the effect of this change alone, on 2026-12-23: before = after
the correction of benefit savings the same day. VAT and CSG have been counted net since 2026-12-24, which adds about 2 points to the 2040 debt
([TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md)).

| | Before | After |
|---|---|---|
| Full package, 2040 debt | 63.7 % | 71.1 % |
| Full package, 2056 | stabilised, debt repaid | stabilised, 4.2 % |
| Full package without any assumed savings, 2056 | 70.2 %, stabilised | 88.9 %, stabilised |
| Full package, very pessimistic case, 2056 | 109.7 %, not stabilised | 131.8 %, not stabilised |
| Share of the savings needed there to stabilise debt | about 56 % | about 74 % |
| Chile variant, 2056 | 49.5 %, stabilised | 68.8 %, **not stabilised** (debt rises again, by 1.4 point in five years) |

Corporate tax alone, full package, 2040 debt (current model): 73.4 % with 0.04, 72.8 % with 0.10, 71.7 % with 0.20. This does not
change the package's conclusion. One other result flips: in the ambitious band, the supply shock stabilises debt with 0.20
(2056: −2.97 %, 102 %) but not with 0.10 (−3.21 %, 105 %) or 0.04. It is a near miss either way.

## Choices and limits

- **Income tax: avoidance is now 11 % of the yield, not 20 %. Patrick to confirm.** The catalogue cited the wrong parameter: the 20 % in
  `budget_fr_sim_test` is the share of avoided tax that other taxes recover. Total response 0.35, minus 0.22 of real
  activity (now a growth cost), leaves 0.13, of which 20 % is recovered. Range: 0 to 0.22, from the low and high cases of the same engine. No
  published package uses this lever.
- **The tax that finances the Chile transition** has the same coefficients, but its cost follows its rate year by year
  (`macro/tax_financing.py`) and has its own line in the Atlas. It also takes the high value in the prudent band and the very pessimistic case.
- **Tax rises assumed to cost no growth:** the land tax (25.9 Md€ in the full package: the supply of land is fixed) and the
  end of the 10 % pension allowance (about 5 Md€: it falls on people who mostly no longer work). So even the very
  pessimistic case leaves out about 31 Md€ of rises.
- **Not counted:** any growth effect of the flat tax on capital income, spending cuts (education and health included) or
  employment protection. Employment protection only acts through AI capture.
- Effects add up; interactions between reforms are ignored. All reach full strength after 8 years.

## Sources

- OBR, March 2025 forecast, planning reforms: read through two gov.uk press releases; the OBR page itself refused access.
- [IMF WP/25/104](https://www.imf.org/en/publications/wp/issues/2025/05/28/europes-national-level-structural-reform-priorities-567269), Budina et al. (2025): read in the IMF's own summary of the paper.
- [IMF WP/25/67](https://www.imf.org/en/publications/wp/issues/2025/04/04/ai-and-productivity-in-europe-565924), Misch et al. (2025).
- Basso, Mathur and Peri (2026), NBER WP 35523 and Banca d'Italia; Jaumotte, Koloskova and Saxena (2016), IMF: relevant sections read.
- La Fabrique de l'industrie (2023), jobs threatened by the energy crisis: relevant sections read.
- First permits in 2025: Interior Ministry, January 2026.
