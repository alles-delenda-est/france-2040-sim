# Sovereign risk premium

Code is in `src/france_2040/macro/risk_premium.py` and tests are in `tests/test_risk_premium.py`.
Patrick decided on 2026-12-18 to keep the premium **on by default**.

## What it does

When public debt rises, investors ask a higher rate on **new** borrowing. The model adds a premium
to the issuance rate (3.75 %, `RATE_STAR`), proportional to the points of debt/GDP above today's
115.7 % (end-2025). The average rate on the whole stock follows gradually, as debt is refinanced
(average maturity 8.45 years). The model starts 2026 at 112.5 % (3,460 / 3,075 Md€), so the premium
in the first years is slightly negative: −9.5 bp under `centrale`, −6.4 under `faible`, −19.1 under
`elevee`. With the base rate at 3.75 % (since 2026-12-18), 2027 interest is 91.3 Md€ under
`centrale`, and interest passes 100 Md€ in 2028, as in the PLF 2027. All are close to the PLF 2027 figure of ~91 Md€.

`rate on new debt = 3.75 % + slope × (debt/GDP − 115.7 %)`, with a floor of −50 bp and no cap.

## Presets

| Preset | Slope | Source | Confidence |
|---|---|---|---|
| `aucune` | 0 bp per point | The Commission's Debt Sustainability Monitor has **no** debt-dependent premium in its baseline (market forward rates converging to 4 % nominal) | High: read in the DSM |
| `faible` | 2 bp | CBO (via Neveu & Schafer 2024); Poghosyan (2012); IMF WP/25/142: 2–3 bp | Medium |
| **`centrale` (default)** | **3 bp** | Pamies, Carnot & Patarau (2021), the Commission's own source: "close to 3 bps". Engen-Hubbard 2.8–3.3 bp; Dallas Fed WP 2513 ~3 bp | Medium–high |
| `elevee` | 6 bp | The Commission's one-year financial-stress test (0.06 × debt above 90 %). Pamies et al.: above ~95 % of GDP the effect is "in the high part" of the 2–7 bp range | Medium |

## What changed from the previous rule

| | Before | Now | Why |
|---|---|---|---|
| Slope | 3 bp, unsourced | 0 / 2 / **3** / 6 bp, sourced | Literature |
| Cap | +400 bp | **none** | We found no source for a cap. The ECB's TPI is conditional: its criteria include compliance with the EU fiscal framework, including the Council's recommendations under an excessive deficit procedure, which France is under (press reports, medium confidence). It cannot be assumed to cap French spreads |
| Floor | −150 bp | −50 bp | A large discount below today's rate is implausible while the euro-area long rate is ~4 %. The floor binds below ~99 % of GDP (`centrale`) or ~107 % (`elevee`); with the default preset it binds in the flagship (every band), in the Chile variant (every band) and in the supply-shock package (ambitious band), once debt has fallen that far |
| Like-for-like | — | A scenario is always measured against a reference computed **with the same premium** (`reference_key`) | Otherwise the premium would be counted as a policy effect |
| Range warning | — | Years with debt > 200 % of GDP are flagged (`debt_beyond_empirical_range`) | The slopes were estimated on far lower debt |

## Worked example

Debt reaches 135.7 % of GDP, which is 20 points above today:
- `aucune`: 3.75 %;
- `faible`: 3.75 + 0.40 = 4.15 %;
- **`centrale`: 3.75 + 0.60 = 4.35 %**;
- `elevee`: 3.75 + 1.20 = 4.95 %.

Debt of 315.7 % (200 points above today) under `centrale` gives 3.75 + 6.00 = 9.75 %. The old cap
would have stopped at 7.75 %.

## Results (very pessimistic case, Commission reference, borrowing), 2056

*Generated from the published export (`python -m france_2040.doc_tables`); a test fails if it is out of date.*

<!-- table:risk-premium -->
| Preset | Status quo | Flagship (Équinoxe) | Chile variant | Status quo passes 200 % of GDP |
|---|---|---|---|---|
| `aucune` | −12.4 % / 236.2 % (max 0 bp) | −6.3 % / 148.8 % (max 0 bp) | −13.3 % / 215.9 % (max 0 bp) | 2049 |
| `faible` | −19.2 % / 280.9 % (max 292 bp) | −7.2 % / 155.6 % (max 66 bp) | −19.1 % / 262.1 % (max 255 bp) | 2047 |
| **`centrale` (default)** | −25.1 % / 313.2 % (max 517 bp) | −7.8 % / 159.8 % (max 109 bp) | −24.9 % / 299.9 % (max 478 bp) | 2046 |
| `elevee` | −70.8 % / 500.6 % (max 1,885 bp) | −10.4 % / 176.5 % (max 303 bp) | −98.3 % / 605.8 % (max 2,125 bp) | 2044 |
<!-- /table:risk-premium -->

Each cell: balance / debt in 2056, % of GDP, and the highest premium reached. The flagship uses
Équinoxe; the Chile switch is the preset `paquet_complet_variante_chili`.

Reading:
- **The premium mostly decides how badly the no-reform path explodes.** Even in this very pessimistic case the
  flagship keeps debt within about 30 points of today's level under every preset, so it is little affected: 135–147 % of GDP.
- **The Chile variant is exposed.** Its debt passes 200 % of GDP under the default preset, and the
  premium adds about 66 points of debt by 2056 (193.8 % without it, 259.9 % with it).
- The old +400 bp cap would now bind on the status quo, and on the Chile variant under `elevee`.
- The Atlas shows this table for every scenario.

## Market check (mid-December 2026)

The rule is applied to **changes** in French debt from today's level. Today's rate is the calibrated
base. Market levels are still a useful sanity check of the slope. All the figures below are secondary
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
  be larger and faster. The `elevee` preset (6 bp) is the nearest stress view. A separate shock test,
  on the model of the Commission's +1 point r − g test, would represent them better.
- **Rate level.** The 10-year OAT was ~4.40 % on 15 December, against the model's 3.75 % issuance rate.
  The model's rate is a weighted average of short bills (BTF) and bonds (OAT), calibrated to reproduce
  the official interest bill (~91 Md€ in 2027). A 10-year yield is therefore expected to sit above it.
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

- **Base rate: raised from 3.5 % to 3.75 % on 2026-12-18 (Patrick's decision).**
  - The AFT's weighted average rate on 2026 medium/long-term OAT issuance is 3.71 % (to 30 Nov),
    and 3.21 % on all issuance including BTF (to end-September). BTF are a small share of the
    stock.
  - At 3.75 % the model gives 91.3 Md€ of APU interest in 2027 (PLF 2027: ~91), and passes 100 Md€
    in 2028 as the PLF says. At 3.5 % it gave 89.8, and 99.6 in 2028.
  - Effect on the headline when it was adopted (2056, former "prudent floor", Commission reference; current results
    are in the table above):

    | | 3.5 % | 3.75 % |
    |---|---|---|
    | Status quo | −21.9 % / 290 % | −25.1 % / 313 % |
    | Flagship | +0.96 % / 43 % | +0.70 % / 48 % |
    | Chile variant | −5.9 % / 117 % | −6.9 % / 128 % |

  - Cost: the Commission reference now ends 0.16 pt above the Commission's 2028 deficit (5.86 %
    against 5.7 %). Its forecast embeds its own, older rate assumptions.
  - The PLF itself assumes a 10-year OAT of 4.2 % at end-2026 and 4.3 % at end-2027; the TEC10 was
    4.49 % on 17 December 2026 (AFT).
  - Sources: [AFT](https://www.aft.gouv.fr/fr);
    [AFT monthly bulletin, Oct 2026](https://www.aft.gouv.fr/files/medias-aft/7_Publications/7.2_BM/437_Bulletin%20mensuel%20octobre%202026.pdf);
    [Sénat, PLF 2027 note](https://www.senat.fr/fileadmin/cru-1796113076/Commissions/Finances/2026-2027/PLF_2027/NP/NP_EFE_PLF_2027.pdf).
- **The premium is smooth.** Real crises are jumps: in 2010–11 spreads moved apart from debt ratios
  (De Grauwe & Ji). The French spread roughly doubled in 2026 with little change in debt
  (political risk; secondary sources, medium confidence). The `elevee` preset is the stress view; it is not a crisis model.
- **Not yet implemented:**
  - the Commission's two stress tests (r − g +1 point permanently; a one-year financial-stress
    shock);
  - a per-year decomposition of the "interest snowball". These are candidates for a follow-up.
- The reference paths in the warning box are shown under the default premium only.
- The pension module's memo debt uses the flat base rate (3.75 %); only the public accounts carry the premium.
