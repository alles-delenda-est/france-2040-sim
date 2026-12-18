# Sovereign risk premium

Code is in `src/france_2040/macro/risk_premium.py` and tests are in `tests/test_risk_premium.py`.
Patrick decided on 2026-12-18 to keep the premium **on by default**.

## What it does

When public debt rises, investors ask a higher rate on **new** borrowing. The model adds a premium
to the issuance rate (3.5 %, `RATE_STAR`), proportional to the points of debt/GDP above today's
115.7 %. The average rate on the whole stock follows gradually, as debt is refinanced (average
maturity 8.45 years). At today's debt ratio the premium is zero under every preset, so today's
interest path, which is calibrated on the PLF 2027 and the Cour des comptes, is unchanged.

`rate on new debt = 3.5 % + slope × (debt/GDP − 115.7 %)`, with a floor of −50 bp and no cap.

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
| Cap | +400 bp | **none** | No source supports a cap. The ECB's TPI requires, among other things, not being under an excessive deficit procedure; France is under one (press reports, medium confidence) |
| Floor | −150 bp | −50 bp | A large discount below today's rate is implausible while the euro-area long rate is ~4 % |
| Like-for-like | — | A scenario is always measured against a reference computed **with the same premium** (`reference_key`) | Otherwise the premium would be counted as a policy effect |
| Range warning | — | Years with debt > 200 % of GDP are flagged (`debt_beyond_empirical_range`) | The slopes were estimated on far lower debt |

## Worked example

Debt reaches 135.7 % of GDP, which is 20 points above today:
- `aucune`: 3.50 %;
- `faible`: 3.50 + 0.40 = 3.90 %;
- **`centrale`: 3.50 + 0.60 = 4.10 %**;
- `elevee`: 3.50 + 1.20 = 4.70 %.

Debt of 315.7 % (200 points above today) under `centrale` gives 3.50 + 6.00 = 9.50 %. The old cap
would have stopped at 7.50 %.

## Results (prudent floor, AI = 0, Commission reference, borrowing), 2056

| Preset | Status quo: balance / debt | Full package: balance / debt | Status quo passes 200 % of GDP |
|---|---|---|---|
| `aucune` | −11.5 % / 225 % | −5.7 % / 106 % | 2051 |
| `faible` | −17.2 % / 263 % | −5.8 % / 112 % | 2048 |
| **`centrale`** | **−21.9 % / 290 %** | **−5.9 % / 117 %** | 2047 |
| `elevee` | −55.8 % / 438 % (premium up to +16 points) | −7.7 % / 140 % | 2045 |

Reading:
- **The premium mostly decides how badly the no-reform path explodes.** A package that keeps
  debt near today's level is barely affected: 106 % to 140 % across the presets.
- Removing the old cap did not change the default package result. The cap only bound on the
  status quo.
- The Atlas shows this table for every scenario, with the debt the premium explains under the
  default preset ("dont effet de la prime").

## Limits and open points

- **Base rate.** `RATE_STAR` = 3.5 % is calibrated so the model reproduces the official interest
  path at today's debt ratio. The 10-year OAT was about 4.5 % in December 2026 (secondary source,
  not verified against AFT data), and the Commission's long-run rate is 4 % nominal. Checking the
  base against AFT issuance data may matter as much as the slope. This is not changed here.
- **The premium is smooth.** Real crises are jumps: in 2010–11 spreads moved apart from debt ratios
  (De Grauwe & Ji). The French spread roughly doubled in 2026 with little change in debt
  (political risk; secondary sources, medium confidence). The `elevee` preset is the stress view; it is not a crisis model.
- **Not yet implemented:**
  - the Commission's two stress tests (r − g +1 point permanently; a one-year financial-stress
    shock);
  - a per-year decomposition of the "interest snowball". These are candidates for a follow-up.
- The reference paths in the warning box are shown under the default premium only.
- The pension module's memo debt uses a flat 3.5 %; only the public accounts carry the premium.
