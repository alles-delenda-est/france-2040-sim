# Interest rate, risk premium and crisis rule

Code is in `src/france_2040/macro/risk_premium.py` and tests are in `tests/test_risk_premium.py`. Since 24 December 2026 the rule is
**the same in the three models** (this one, `budget_fr_sim_test` and CapiModel; Patrick's decision, [DECISION_NO_REFORM_PATH](DECISION_NO_REFORM_PATH.md)).
The numbers are read from the shared file of `budget_fr_sim_test`, not typed here.

## The rule

1. **Base rate: 4.0 %.** It is what France pays on **new** debt before any charge for risk (`RATE_STAR`). The Atlas also shows 3.75 and 4.4 %.
2. **Premium.** 0.03 point (3 bp) for each point of debt above **119 % of GDP**, on debt at the end of the previous year. It is **never
   negative**: when debt falls below 119 %, new debt still costs 4.0 %.
3. **A credible reform pays 0.01 point instead of 0.03.** A reform counts as credible if, without any premium, it lowers average debt in
   2027–2056 by at least 10 points of GDP. The lower premium applies only in years after debt has stopped rising, and up to 200 % of GDP.
   **It matters most for the Chile variant in the prudent band.** Its debt stays at 115 % of GDP or more until 2056. With the lower
   premium its 2056 deficit is 1.2 % of GDP; with the ordinary one it would be 2.1 % (limit 3 %). When the reduced VAT rates pay for the
   switch: 0.8 against 1.2 %. Debt is stabilised in all four cases since 31 December, when tax thresholds began to follow prices and households were linked to the
   accounts; before, in none. The full package does not need it in any band: its debt falls below 119 %, where there is no premium at all.
4. **The total rate stops at 15 %.** This is a limit of the calculation, not a forecast.
5. **If markets panic** (preset `panique`), the premium above 150 % of GDP is 0.25 point for each point of debt above 150 % (0.05 for a credible
   reform). Below 150 % nothing changes.
6. **Forced restructuring.** The first year when debt passes **250 % of GDP**, or when new debt costs **14.5 %**. Nobody is assumed to lend beyond that,
   so the Atlas shows the year and no figure after it.

The average rate on all debt follows slowly, as debt is refinanced (average life 8.45 years).

## Presets

| Preset | Slope | Source | Confidence |
|---|---|---|---|
| `aucune` | 0 bp per point | The Commission's Debt Sustainability Monitor has **no** debt-dependent premium in its baseline (market forward rates converging to 4 % nominal) | High: read in the DSM |
| `faible` | 2 bp | CBO (via Neveu & Schafer 2024); Poghosyan (2012); IMF WP/25/142: 2–3 bp | Medium |
| **`centrale` (default)** | **3 bp** | Pamies, Carnot & Patarau (2021), the Commission's own source: "close to 3 bps". Engen-Hubbard 2.8–3.3 bp; Dallas Fed WP 2513 ~3 bp | Medium–high |
| `elevee` | 6 bp | The Commission's one-year financial-stress test (0.06 × debt above 90 %). Pamies et al.: above ~95 % of GDP the effect is "in the high part" of the 2–7 bp range | Medium |
| `panique` | 3 bp, then 25 bp above 150 % of GDP | CapiModel's assumption for a market panic | **Low: chosen, not estimated** |

**The thresholds (119, 150, 200 and 250 % of GDP, 14.5 %) are choices, not estimates.** Read a crisis date as "around then".

## What changed

| | Until 18 December | 18 to 24 December | Now | Why |
|---|---|---|---|---|
| Base rate | 3.5 % | 3.75 % | **4.0 %** | Between 2026 issues (3.71 %) and mid-December markets (about 4.2 %) |
| Premium starts at | 115.7 % of GDP | 115.7 % | **119 %** | Common to the three models |
| Below that level | Down to −1.5 point | Down to −0.5 point | **No discount** | A large discount below today's rate is implausible |
| Cap on the premium | +4 points | none | Total rate of 15 % | No source for the former cap. The ECB's TPI is conditional on the EU fiscal framework, and France is under an excessive deficit procedure (press reports, medium confidence): it cannot be assumed to cap French spreads |
| Crisis | — | — | **Restructuring year** | A debt of 370 % of GDP, which no lender would allow, was shown as a result |

Two rules did not change. A scenario is always measured against a no-reform path computed **with the same rate and premium**
(`reference_key`); otherwise the premium would be counted as an effect of the reforms. And years with debt above 200 % of GDP are flagged
(`debt_beyond_empirical_range`), because the slopes were estimated on far lower debt.

## Worked example

Rate on new debt, by debt at the end of the previous year:

| Debt, % of GDP | `aucune` | `faible` | **`centrale`** | `elevee` | `panique` |
|---|---|---|---|---|---|
| 110 | 4.0 | 4.0 | **4.0** | 4.0 | 4.0 |
| 139 (20 above 119) | 4.0 | 4.40 | **4.60** | 5.20 | 4.60 |
| 170 (51 above 119, 20 above 150) | 4.0 | 5.02 | **5.53** | 7.06 | 9.0 |
| 192 (73 above 119, 42 above 150) | 4.0 | 5.46 | **6.19** | 8.38 | **14.5: restructuring** |

Without reform, debt is 189 % of GDP at the end of 2043. In a panic it is 202 %: new debt then costs the 15 % limit in 2044, the restructuring
year. In normal markets the 250 % limit comes first, in 2050.

## Results (central band, no AI gains, borrowing)

*Generated from the published export (`python -m france_2040.doc_tables`); a test fails if it is out of date.*

<!-- table:risk-premium -->
| Rate before the premium, and premium | No reform: debt 2040 · crisis | Flagship (Équinoxe 2025): debt 2040 · 2056 · crisis | Chile variant: debt 2040 · 2056 · crisis |
|---|---|---|---|
| 4 % and `centrale` (default) | 170 % · 2050 / 2044 | 89 % · 47 % · none | 122 % · 79 % · none |
| 3.75 % and `centrale` | 166 % · 2051 / 2045 | 86 % · 41 % · none | 119 % · 70 % · none |
| 4.4 % and `centrale` | 177 % · 2048 / 2042 | 93 % · 57 % · none | 129 % · 94 % · none |
| 4 % and `aucune` | 164 % · 2056 / 2044 | 89 % · 47 % · none | 118 % · 72 % · none |
| 4 % and `faible` | 168 % · 2051 / 2044 | 89 % · 47 % · none | 121 % · 77 % · none |
| 4 % and `elevee` | 177 % · 2047 / 2044 | 89 % · 47 % · none | 128 % · 87 % · none |
| 4 % and `panique` | 171 % · 2044 / 2044 | 89 % · 47 % · none | 122 % · 79 % · none |
<!-- /table:risk-premium -->

Debt in % of GDP. "Crisis" is the restructuring year, then the year if markets panic. The Chile variant is the preset `paquet_complet_variante_chili`.

Reading:
- **The premium changes the date of the crisis, not whether it comes.** Without reform, debt is restructured in every case: between 2047 and
  2056 in normal markets, between 2042 and 2045 in a panic.
- **The full package does not depend on the premium.** Its debt peaks at 120 % of GDP and then falls, so it almost never pays one. The base rate
  matters more: from 3.75 to 4.4 %, its debt in 2056 goes from 42 to 58 % of GDP.
- **The Chile variant depends on both.** Its debt peaks at 144 % of GDP in 2030, 6 points below the level where a panic could start.
- The Atlas shows this table for every scenario and band.

## Market check (mid-December 2026)

The rule is applied to **changes** in French debt from today's level. The base rate stands for
today's rate. Market levels are still a useful sanity check of the slope. All the figures below are secondary
sources (spread trackers, ANSA, Bundesbank and Eurostat press releases), not checked against primary
market data.

| | Debt, % of GDP (2025) | Debt above Germany (63.5 %) | 10-year spread vs Bund | Implied by 3 bp/pt | Implied by 2 bp/pt |
|---|---|---|---|---|---|
| France | 115.6 % | 52 pts | **~130 bp** (15 Dec; peak ~174 bp on 22 Oct) | 156 bp | 104 bp |
| Italy | ~139 % | ~75 pts | **~102 bp** (15–17 Dec) | 226 bp | 151 bp |

Reading:
- **For France alone, 3 bp per point is in the right range.** It implies 156 bp against ~130 bp observed
  (and ~174 bp at the October peak). The 2–3 bp range brackets today's spread.
- **Debt is not what sets spreads today.** Italy has 24 more points of debt than France but pays
  ~30 bp less. Italy runs a primary surplus and is seen as politically stable; France has a primary
  deficit and an election ahead. A debt-only slope cannot explain both countries at once.
- **France's own 2026 path says the same.** The spread roughly doubled, from ~70 bp at end-2025 to
  130–174 bp, while debt rose only ~3–4 points. Read as a debt slope, that would be 15–30 bp per
  point; in fact it is a political and credibility premium.
- **Consequence for the model.** The 3 bp slope is a reasonable central estimate of how much *more*
  France would pay per point of *additional* debt. It does not capture credibility shocks, which can
  be larger and faster. The `panique` preset stands for one that starts above 150 % of GDP. A crisis at today's debt level is not modelled.
- **Rate level.** The 10-year OAT was ~4.40 % on 15 December, against 4.0 % for new debt in the model.
  The model's rate is an average of short bills (BTF) and bonds (OAT), so a 10-year yield is expected to sit above it.
  Checked against AFT data on 2026-12-18: see "Base rate" below.

Sources:
- [OAT/Bund spread 129.6 bp, 15 Dec 2026 (ideal-investisseur)](https://www.ideal-investisseur.fr/en/markets/oat-bund-spread.html)
- [OAT–Bund spread series (605 Markets)](https://www.605-markets.com/predictions/29/chart/)
- [OAT–Bund at 128 bp, 3 Dec (FinScans)](https://finscans.com/news/2026/12/03/eurusd-holds-1080-support-as-french-oat-bund-spread-hits)
- [BTP–Bund 101.8 bp, 15 Dec (ANSA)](https://www.ansa.it/sito/notizie/topnews/2026/12/15/lo-spread-btp-bund-a-1018-punti_169c119a-455b-4359-9ede-141b9ef5efdf.html)
- [BTP–Bund 103 bp, 17 Dec (QuiFinanza)](https://quifinanza.it/economia/finanza/spread-btp-bund-17-dicembre-2026/1028372/)
- [German debt ratio 63.5 % in 2025 (Bundesbank)](https://www.bundesbank.de/en/press/press-releases/deutsche-staatsschulden-992720)
- [Euro-area government debt (Eurostat)](https://ec.europa.eu/eurostat/web/products-euro-indicators/w/2-22042026-bp)

## Limits and open points

- **Base rate: 4.0 % since 24 December 2026 (Patrick's decision)**, after 3.5 % and then 3.75 % (18 December).
  - The AFT's average rate on 2026 medium and long-term issues is 3.71 % (to 30 November), and 3.21 % on all issues including bills (to
    end-September). Bills are a small share of the stock.
  - Mid-December markets, bills included, give about 4.2 % by our calculation. The draft 2027 budget assumes a 10-year rate of 4.2 % at end-2026 and
    4.3 % at end-2027; the TEC10 was 4.49 % on 17 December (AFT).
  - Interest without reform: 77.6 Md€ in 2026, 91.9 in 2027 and 105.5 in 2028. The draft budget has 79.2, about 91, and more than 100.
  - Sources: [AFT](https://www.aft.gouv.fr/fr);
    [AFT monthly bulletin, Oct 2026](https://www.aft.gouv.fr/files/medias-aft/7_Publications/7.2_BM/437_Bulletin%20mensuel%20octobre%202026.pdf);
    [Sénat, PLF 2027 note](https://www.senat.fr/fileadmin/cru-1796113076/Commissions/Finances/2026-2027/PLF_2027/NP/NP_EFE_PLF_2027.pdf).
- **The premium is smooth.** Real crises are jumps: in 2010–11 spreads moved apart from debt ratios
  (De Grauwe & Ji). The French spread roughly doubled in 2026 with little change in debt
  (political risk; secondary sources, medium confidence).
- **What the crisis itself would do is not modelled:** no recession, no bank losses, no forced spending cuts.
- **Not yet implemented:**
  - the Commission's two stress tests (r − g +1 point permanently; a one-year financial-stress
    shock);
  - a per-year decomposition of the "interest snowball". These are candidates for a follow-up.
- The reference paths in the warning box are shown under the default premium only.
- The pension module's memo debt uses the flat base rate (4.0 %); only the public accounts carry the premium.
