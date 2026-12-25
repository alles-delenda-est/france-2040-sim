# AI capture rate: what the evidence supports

*Review of 2026-12-23. Code: `macro/ai_productivity.py`; values: `parameters.py` (category
`ai_capture`); reader options: "Sensibilité : les réformes accélèrent-elles les gains de l'IA ?".*

> **Since 24 December 2026 AI gains are an option, off by default** (Patrick's decision). They are left out of the no-reform path and of the
> packages alike, because we know of no official French projection that counts them. The reader can add them to both. Everything below
> applies only when they are on.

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
differently would change, in both directions (central band, all other levers at status quo; computed on 23 December, with the former no-reform path):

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

*Computed on 2026-12-25 with AI gains on and the common no-reform path. The Atlas shows the current figures.*

| Scenario | Option | Φ | AI gain 2040, % GDP | Debt 2040, % GDP | Debt 2056, % GDP |
|---|---|---|---|---|---|
| Supply shock | no effect | 0.62 | 1.80 | 136.3 | 203.9 |
| | **central** | 0.74 | 2.16 | 134.4 | 195.8 |
| | high | 0.77 | 2.24 | 134.0 | 194.2 |
| Full package | no effect | 0.62 | 1.80 | 84.0 | 43.2 |
| | **central** | 0.79 | 2.30 | 81.8 | 37.3 |
| | high | 0.83 | 2.40 | 81.4 | 36.1 |

The range is lopsided: the central case is close to the high one. From "no effect" to "high", 2040 debt moves by about 2 points and 2056 debt
by up to 10. **No conclusion depends on it**, in any band.

**Counting AI gains at all matters more than their size.** They lower the full package's 2040 debt by about 10 points, and the share of the assumed
savings it needs from 63 to 27 %. In the prudent band they decide the verdict: it stabilises debt with them, not without. They delay the restructuring without reform from 2049 to 2052.

**The starting value moves the no-reform path too.** Debt in 2040, central band, % of GDP
(computed on 2026-12-24; the health-saving correction of the next day adds 2 points to the supply shock and 4 to 5 to the packages, and leaves the ranges as they are):

| Result | Starting value 0.50 | 0.62 | 0.83 | Range | Range of the options, no effect to high |
|---|---|---|---|---|---|
| No reform | 162.3 | 160.2 | 156.7 | 5.6 | — |
| Supply shock | 133.4 | 132.5 | 131.0 | 2.4 | 2.3 |
| Supply shock, gap to no reform | 28.9 | 27.7 | 25.7 | 3.2 | 2.3 |
| Full package | 77.7 | 77.3 | 76.7 | 1.0 | 2.5 |
| Chile variant | 110.2 | 109.8 | 109.0 | 1.2 | 2.8 |

The Atlas says this but does not offer the starting value as an option yet.

## Deferred

**Letting readers vary the starting value too** (for example 0.50 / 0.62 / 0.75). It weighs most on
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
