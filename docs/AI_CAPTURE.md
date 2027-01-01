# AI capture rate: what the evidence supports

*Review of 2026-12-23. Code: `macro/ai_productivity.py`; values: `parameters.py` (category
`ai_capture`); reader options: "Sensibilité : les réformes accélèrent-elles les gains de l'IA ?".*

> **Since 24 December 2026 AI gains are an option, off by default** (Patrick's decision). They are left out of the no-reform path and of the
> packages alike, because we know of no official French projection that counts them. The reader can add them to both. Everything below
> applies only when they are on.

## What the model assumes

The AI productivity path of the frontier is multiplied by a French capture rate Φ:

`Φ = 0.72 + 0.13 × k × (0.50 × D + 0.325 × E)`, capped at 0.85

- **D**: energy, grid connections and permits (lever #24), 0 to 1.
- **E**: employment-protection reform (#10), 0 to 1.
- **k**: reader option. 0 = reforms do not move Φ; 1 = central; 1/0.825 = both levers at full
  strength reach the cap.

**Unemployment insurance (#11) has no weight since 2026-12-23.** Its 0.175 moved to employment
protection (0.15 → 0.325; Patrick's decision, on this review's evidence). The sum of the weights is
unchanged, so 0.325 is a reallocation, not an estimate. No published result changed, because every
preset sets both levers to the same intensity (a test checks this). A scenario that set them
differently would change, in both directions (central band, all other levers at status quo; computed on 23 December, with the former no-reform path and a starting value of 0.62):

| Lever alone, at full strength | Φ before | Φ now | Debt 2056 before, % GDP | Debt 2056 now, % GDP |
|---|---|---|---|---|
| Employment protection (#10) | 0.655 | 0.695 | 261.0 | 258.0 |
| Unemployment insurance (#11) | 0.660 | 0.620 | 230.9 | 233.6 |

The minimum-wage relief redesign (#12) is excluded (decision 2026-12-22). Its former weight (0.175)
was not given to another lever, so the central case tops out at 0.83.

**No source identifies 0.85 or any of the weights.** They come from the first version of the
model and were not in the parameter catalogue until this review.

## Evidence by lever

| Lever | Weight | What was found | Support |
|---|---|---|---|
| Employment protection (#10) | 0.325 | Canton (European Commission, 2026): one point less on the OECD strictness index, about France versus Denmark, goes with AI adoption 9–10 points higher. "A statistical association rather than a causal effect." Cette, Lopez & Mairesse (NBER WP 22603): stricter protection lowers ICT and R&D capital. | **Best of the three**, not causal |
| Energy & permits (#24) | 0.50 | Cette, Lopez & Mairesse (NBER WP 19488): upstream market regulation lowers productivity, partly through R&D and ICT. IMF WP/25/67: regulation could cut Europe's AI gains by "well over 30 percent", assuming 50 % lower AI exposure in regulated tasks; but the rules tested are the AI Act, data privacy and occupational licensing, which this lever does not change. No study found linking energy prices or permits to firms' AI adoption. | Partial, indirect |
| Unemployment insurance (#11) | 0 (was 0.175) | No study found on technology or AI adoption. IPP report 55 (2025), 2021 reform: more days worked, no effect detected on contract type, wages or career transitions (short horizon). Canton recommends flexibility *and* security for workers ("flexicurity"), which does not argue for lower benefits. | **None direct** |
| Minimum-wage relief (#12) | excluded | Bozio-Wasmer (2024, p. 111): subsidised low-wage labour can lead firms to under-invest in technology, an effect they call very hard to identify empirically. Its productivity gain is already counted in the labour wedge (+0.10 % of GDP). | Mechanism only |

**Starting value (0.72, range 0.62–0.82; Patrick, 2026-12-25).** It was 0.62, without a source. It is now read from `budget_fr_sim_test` (`ia.captation`).
OECD (Filippucci, Gal, Laengle & Schief 2025) gives the yearly productivity gain from AI for each country. The values were measured on figure 2 of
their SUERF brief, since the text does not give them:

| Adoption | France, points a year | United States | Ratio |
|---|---|---|---|
| Slow | 0.253 | 0.410 | 0.62 |
| **Medium** | **0.717** | **0.993** | **0.72** |
| Fast | 1.051 | 1.282 | 0.82 |

**One doubt: Europe's lag may be counted twice.** The ratio should multiply the gains of the leading country. But the central path here (0.30 point a year) partly
comes from an IMF estimate for Europe, which already includes some of that lag. The central gains may then be too low.

**Cap (0.85).** The IMF paper, formerly cited for it, does not give this figure. The catalogue bounds
(0.83–0.95) are a convention, set above the range of the starting value.

## How much it matters (central band, borrowing)

*Computed on 2026-12-25, with the starting value of 0.72, AI gains on and the common no-reform path. The Atlas shows the current figures.*

| Scenario | Option | Φ | AI gain 2040, % GDP | Debt 2040, % GDP | Debt 2056, % GDP |
|---|---|---|---|---|---|
| Supply shock | no effect | 0.72 | 2.09 | 137.1 | 212.8 |
| | **central** | 0.79 | 2.29 | 136.0 | 208.1 |
| | high | 0.80 | 2.34 | 135.8 | 207.1 |
| Full package | no effect | 0.72 | 2.09 | 85.6 | 51.4 |
| | **central** | 0.82 | 2.37 | 84.4 | 48.1 |
| | high | 0.84 | 2.43 | 84.1 | 47.4 |

The range is lopsided: the central case is close to the high one. From "no effect" to "high", 2040 debt moves by about 1 point and 2056 debt
by up to 6. **No conclusion depends on it** (1 January 2027): counting AI gains, the supply shock in the high band stabilises debt in all three cases. Before a correction to the yield of the unemployment insurance reform, it missed by a hair with "no effect".

**Counting AI gains at all matters more than their size.** They lower the full package's 2040 debt by about 10 points, and its need for the assumed savings from 30 % to nothing in the
central band, from 66 to 54 % in the prudent band. They delay the restructuring without reform from 2050 to 2053. (This paragraph: 31 December. The table above: 25 December, before two changes that lower every debt.)

**The starting value moves the no-reform path too.** Debt in 2040, central band, % of GDP
(computed on 2026-12-25):

| Result | Starting value 0.62 | 0.72 | 0.82 | Range | Range of the options, no effect to high |
|---|---|---|---|---|---|
| No reform | 162.7 | 161.0 | 159.3 | 3.4 | — |
| Supply shock | 136.7 | 136.0 | 135.3 | 1.4 | 1.3 |
| Supply shock, gap to no reform | 25.9 | 25.0 | 24.0 | 1.9 | 1.3 |
| Full package | 84.7 | 84.4 | 84.0 | 0.6 | 1.5 |
| Chile variant | 117.5 | 117.1 | 116.8 | 0.7 | 1.6 |

The Atlas says this but does not offer the starting value as an option yet.

## Deferred

**Letting readers vary the starting value too** (for example 0.62 / 0.72 / 0.82). It weighs most on
comparisons with the status quo. Patrick chose to wait (2026-12-23). It matters less now that AI gains are off by default.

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
