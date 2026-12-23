# AI capture rate: what the evidence supports

*Review of 2026-12-23. Code: `macro/ai_productivity.py`; values: `parameters.py` (category
`ai_capture`); reader options: "Sensibilité : les réformes accélèrent-elles les gains de l'IA ?".*

## What the model assumes

The AI productivity path of the frontier is multiplied by a French capture rate Φ:

`Φ = 0.62 + 0.23 × k × (0.50 × D + 0.325 × E)`, capped at 0.85

- **D**: energy, grid connections and permits (lever #24), 0 to 1.
- **E**: employment-protection reform (#10), 0 to 1.
- **k**: reader option. 0 = reforms do not move Φ; 1 = central; 1/0.825 = both levers at full
  strength reach the cap.

**Unemployment insurance (#11) has no weight since 2026-12-23.** Its 0.175 moved to employment
protection (0.15 → 0.325; Patrick's decision, on this review's evidence). The sum of the weights is
unchanged, so 0.325 is a reallocation, not an estimate. No published result changed, because every
preset sets both levers to the same intensity (a test checks this). A scenario that set them
differently would change, in both directions (central band, all other levers at status quo):

| Lever alone, at full strength | Φ before | Φ now | Debt 2056 before, % GDP | Debt 2056 now, % GDP |
|---|---|---|---|---|
| Employment protection (#10) | 0.655 | 0.695 | 261.0 | 258.0 |
| Unemployment insurance (#11) | 0.660 | 0.620 | 230.9 | 233.6 |

The minimum-wage relief redesign (#12) is excluded (decision 2026-12-22). Its former weight (0.175)
was not given to another lever, so the central case tops out at 0.81.

**No source identifies 0.62, 0.85 or any of the weights.** They come from the first version of the
model and were not in the parameter catalogue until this review.

## Evidence by lever

| Lever | Weight | What was found | Support |
|---|---|---|---|
| Employment protection (#10) | 0.325 | Canton (European Commission, 2026): one point less on the OECD strictness index, about France versus Denmark, goes with AI adoption 9–10 points higher. "A statistical association rather than a causal effect." Cette, Lopez & Mairesse (NBER WP 22603): stricter protection lowers ICT and R&D capital. | **Best of the three**, not causal |
| Energy & permits (#24) | 0.50 | Cette, Lopez & Mairesse (NBER WP 19488): upstream market regulation lowers productivity, partly through R&D and ICT. IMF WP/25/67: regulation could cut Europe's AI gains by "well over 30 percent", assuming 50 % lower AI exposure in regulated tasks; but the rules tested are the AI Act, data privacy and occupational licensing, which this lever does not change. No study found linking energy prices or permits to firms' AI adoption. | Partial, indirect |
| Unemployment insurance (#11) | 0 (was 0.175) | No study found on technology or AI adoption. IPP report 55 (2025), 2021 reform: more days worked, no effect detected on contract type, wages or career transitions (short horizon). Canton recommends flexibility *and* security for workers ("flexicurity"), which does not argue for lower benefits. | **None direct** |
| Minimum-wage relief (#12) | excluded | Bozio-Wasmer (2024, p. 111): subsidised low-wage labour can lead firms to under-invest in technology, an effect they call very hard to identify empirically. Its productivity gain is already counted in the labour wedge (+0.10 % of GDP). | Mechanism only |

**Starting value (0.62).** OECD (Filippucci, Gal, Laengle & Schief 2025) projects AI adoption by 2034
at 15–50 % in France, Italy and Japan, against 30–60 % in the US, Canada, the UK and Germany. The
ratio of the low ends is 0.50 and of the high ends 0.83, so 0.62 is plausible but not measured.

**Cap (0.85).** The IMF paper, formerly cited for it, does not give this figure. The catalogue bounds
(0.83–0.95) are a convention, set above the range of the starting value.

## How much it matters (central band, borrowing)

*Computed on 2026-12-23, before the growth effects of the reforms were revised and benefit savings counted net of tax. The Atlas shows the current
figures; the differences between options are almost unchanged.*

| Scenario | Option | Φ | AI gain 2040, % GDP | Debt 2040, % GDP | Debt 2056, % GDP |
|---|---|---|---|---|---|
| Supply shock | no effect | 0.62 | 1.80 | 126.2 | 153.6 |
| | **central** | 0.74 | 2.16 | 124.4 | 147.3 |
| | high | 0.77 | 2.24 | 124.0 | 146.0 |
| Full package | no effect | 0.62 | 1.80 | 62.3 | 0.0 |
| | **central** | 0.79 | 2.30 | 60.4 | 0.0 |
| | high | 0.83 | 2.40 | 60.0 | 0.0 |

The range is lopsided: the central case is close to the high one. From "no effect" to "high", 2040
debt moves by about 2 points and 2056 debt by up to 7.5. The full package reaches zero debt in 2056
under all three options; its surplus beyond zero debt goes from 360 to 381 bn.

**One conclusion depends on it.** In the optimistic band, the supply shock's debt counts as *not
stabilised* in 2056 if reforms have no effect on AI gains (106 % of GDP), but as *stabilised* under
the central and high options (96 % and 94 %). It is a near miss: the test requires a 2056 deficit of
at most 3 % of GDP and debt no more than 0.5 point above 2051. Without the effect, debt is flat
but the deficit is 3.3 % (2.5 % in the central option). No such flip in the prudent or central bands. The Atlas
table follows the band the reader selects.

**The starting value matters most for comparisons with the status quo**, because it moves the status
quo too (2056 debt from 273 % to 248 % of GDP across its bounds, 0.50 to 0.83). Range of each result
in the central band, in points of GDP:

| Result | Starting value, 0.50 to 0.83 | Options, no effect to high |
|---|---|---|
| Supply shock, 2056 debt gap to status quo | 16.7 (122.4 to 105.8) | 7.5 |
| Supply shock, own 2056 debt | 7.5 | 7.5 |
| Full package, own 2040 debt | 1.0 | 2.4 |
| Chile variant, own 2056 debt | 2.8 | 6.9 |

The Atlas says this but does not offer the starting value as an option yet.

## Deferred

**Letting readers vary the starting value too** (for example 0.50 / 0.62 / 0.75). It weighs most on
comparisons with the status quo, but it changes every published figure. Patrick chose to wait
(2026-12-23).

## Limits of this review

- The Canton paper is descriptive: self-reported adoption, country-level index. The working paper
  behind it (KI-01-26-053-EN-N) was read in abstract only.
- The IPP report was read from its web summary, and the Cette-Lopez-Mairesse papers from their
  abstracts.
- Skills and management quality, which firms cite as obstacles, are not levers in the model. Insee
  (2025): 54 % of French firms not using AI cite a lack of expertise.
- The frontier path itself (0.10 / 0.30 / 0.65 points a year) is not in the catalogue either.

## Sources

- Canton (2026), *Labour Market Institutions and the Adoption of Artificial Intelligence*, European
  Commission, doi:10.2777/3472998
- Misch, Park, Pizzinelli & Sher (2025), *AI and Productivity in Europe*, IMF WP/25/67
- Filippucci, Gal, Laengle & Schief (2025), SUERF Policy Brief 1283 / OECD AI Papers 41
- Cette, Lopez & Mairesse, NBER WP 19488 and WP 22603
- Bozio & Wasmer (2024), *Les politiques d'exonérations de cotisations sociales*, p. 111 and 117
- Fontaine, Rousseaux & Tô (2025), IPP report 55
- Insee Première 2120 (2026), AI use by firms in 2025
