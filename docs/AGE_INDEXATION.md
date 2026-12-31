# A legal age that follows life expectancy

**Status (29 December 2026).** In every reform package by default, and it can be switched off. Asked for by Patrick: "Can we make indexation a
standard part of all reforms (albeit desactivable)?". Code: `src/france_2040/macro/age_indexation.py`. Tests: `tests/test_age_indexation.py`.

## The rule

- **Without reform: no link.** Current law sets 64 for people born from 1969 on, and stops there.
- **With a reform**, the package's own age (64 if it sets none) is reached by people born in 1969. Later generations add **two thirds of the gain
  in life expectancy at 60**: one year of life gained means eight more months of work.
- The age never falls.
- Early exits for long careers move with the legal age, as for any other rise. Unfitness for work stays at 62. The age of the full rate stays at 67.

| Package's own age | 2034 | 2040 | 2050 | 2056 |
|---|---|---|---|---|
| 64 | 64.0 | 64.4 | 65.0 | 65.4 |
| 65 | 65.0 | 65.3 | 65.9 | 66.3 |
| 66.5 (full package) | 66.5 | 66.7 | 67.3 | 67.7 |

Life expectancy at 60, mean of women and men: 27.0 years in 2034, 27.5 in 2040, 29.0 in 2056. Our calculation from the death rates of Insee's central
projection (2026), those the simulated population uses.

## Why two thirds

It is a policy choice, not an estimate. OECD, *Pensions at a Glance 2025* (country notes for Italy and Norway, read as search extracts):

| Share of the gain | Countries |
|---|---|
| Two thirds | Finland, Netherlands, Portugal, Sweden; Norway is legislating it |
| All of it | Denmark, Estonia, Greece, Italy, Slovak Republic |

- The Netherlands moved from the whole gain to two thirds in 2019, before the link was first used. In 2026 its governing parties proposed to go back
  to the whole gain from 2033 (NOS, search extract). Denmark is discussing the opposite move after 2040. The rule is not settled anywhere.
- The Dutch age is announced five years ahead, from a forecast, and never comes down once set. Here the forecast is Insee's.

## What it changes

<!-- table:indexation -->
| Package | Band | 2040, fixed age | 2040, linked | 2056, fixed age | 2056, linked |
|---|---|---|---|---|---|
| Consolidation classique | prudent | −8.5 % / 157.6 % | −8.4 % / 157.1 % | restructured in 2053 | restructured in 2054 |
| Consolidation classique | central | −8.1 % / 154.4 % | −8.0 % / 153.8 % | restructured in 2054 | restructured in 2055 |
| Consolidation classique | high | −8.0 % / 153.1 % | −7.8 % / 152.3 % | restructured in 2055 | restructured in 2055 |
| Choc d'offre + Réforme de l'État | prudent | −7.2 % / 147.6 % | −7.1 % / 147.1 % | −17.5 % / 248.5 % | −16.2 % / 239.9 % |
| Choc d'offre + Réforme de l'État | central | −6.6 % / 142.8 % | −6.5 % / 142.2 % | −15.1 % / 227.6 % | −13.8 % / 218.5 % |
| Choc d'offre + Réforme de l'État | high | −5.5 % / 133.5 % | −5.4 % / 132.9 % | −10.9 % / 189.5 % | −9.7 % / 180.6 % |
| Paquet allégé | prudent | −4.6 % / 129.0 % | −4.6 % / 128.8 % | −8.1 % / 163.9 % | −7.4 % / 159.1 % |
| Paquet allégé | central | −3.4 % / 118.6 % | −3.4 % / 118.3 % | −5.1 % / 130.5 % | −4.5 % / 125.9 % |
| Paquet allégé | high | −1.7 % / 102.1 % | −1.7 % / 101.8 % | −2.1 % / 88.9 % | −1.6 % / 84.9 % |
| Paquet complet France 2040 | prudent | −1.2 % / 102.3 % | −1.2 % / 102.1 % | −1.5 % / 81.9 % | −1.0 % / 77.7 % |
| Paquet complet France 2040 | central | +0.1 % / 89.5 % | +0.1 % / 89.2 % | +0.5 % / 51.9 % | +1.0 % / 47.7 % |
| Paquet complet France 2040 | high | +1.4 % / 76.1 % | +1.5 % / 75.8 % | +2.8 % / 19.0 % | +3.3 % / 15.0 % |
| Paquet complet — variante bascule chilienne | prudent | −3.5 % / 138.4 % | −3.4 % / 138.2 % | −1.8 % / 119.9 % | −1.2 % / 115.4 % |
| Paquet complet — variante bascule chilienne | central | −1.9 % / 123.2 % | −1.8 % / 122.9 % | +0.5 % / 84.4 % | +1.0 % / 80.1 % |
| Paquet complet — variante bascule chilienne | high | −0.3 % / 107.9 % | −0.2 % / 107.5 % | +2.8 % / 48.7 % | +3.3 % / 44.5 % |
<!-- /table:indexation -->

- **Almost nothing by 2040**: the link has had six years, a quarter of a year for the full package.
- **More by 2056.** Each year of age reached counts exactly as in the `age_legal` lever: pensions saved at the same price, the same share lost to other
  benefits (20 %), and the same effect on GDP (0.5 % in the central band). No new estimate was needed.
- In the very pessimistic case it brings savings but no growth.
- **With households linked to the accounts** (`docs/DYNAMIC.md`), the full package's debt in 2056 goes from 52 to 48 % of GDP (table above). Incomes in 2040 hardly change.
- **Chance of stabilised debt in 2056**, full package (`docs/UNCERTAINTY.md`): 24 % instead of 19 % when it was measured, on 29 December; 43 % now, not measured again without the link.

## Who bears it

People with low incomes die earlier, so a year of work takes a larger part of their retirement. Years of retirement with an age of 65
(`tools/retirement_years_by_income.py`; Insee's death rates by living standard):

| Fifth of living standards | 2034, at 65 | 2056, at 65 | 2056, at 66.3 |
|---|---|---|---|
| Poorest | 18.9 | 21.3 | 20.0 |
| Middle | 22.4 | 24.3 | 23.0 |
| Richest | 24.4 | 26.0 | 24.7 |

- Everyone still gains years of retirement between 2034 and 2056, but **the poorest fifth keeps about five years fewer than the richest**, with or without
  the link.
- **This rests on an assumption**: the ratio of each group's death rates to the average stays as it is today. If all the gain went to the richest, the
  poorest would lose more than a year of retirement. No projection of life expectancy by income for France was looked for yet.

## Limits

- **Life expectancy is not drawn at random** in `docs/UNCERTAINTY.md`. If people live less long, the age rises less, and so do pensions: the link itself
  limits that risk, which the model does not show.
- Households find a larger saving per year of age than the accounts book in 2056. The accounts are kept, and each later retirement counts for less than one
  (`later_retirement_share`): the gain for the public accounts is on the low side.
- The full package reaches 67.7 in 2056, above the full-rate age of 67. The model leaves that age alone; a real law would have to move it.
- For an age set below 64 (no published package does it), the years added count as a gain, at the low value in the prudent band, while the lowering counts as
  a cost at the high value: the link then undoes less than the lowering cost.
- The effect on GDP was measured for a rise from 64 to 65. Applying it at 66 or 67 is an extrapolation, already present in the lever.

## Switching it off

- Atlas: « Âge fixe ». The household section and the sensitivity tables keep the link.
- Code: `SimulationRequest(..., age_indexation=0.0)`; another share between 0 and 1 also works; `None` is the standard rule.
- The comparison with `budget_fr_sim_test` runs without it: that model has no such link.
