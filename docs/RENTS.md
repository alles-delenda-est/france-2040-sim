# Rents: who pays, who receives, and what building changes

**Status (28 December 2026).** In the household results. Code: `src/france_2040/dynamic/rents.py`. Tests: `tests/test_rents.py`. Asked for by
Patrick: "we need to add rents to have a realistic picture".

## Why

Living standard, as Insee defines it, does not take off rent. If more homes bring rents down, that measure shows one thing only: landlords
earn less. Tenants, who are younger and poorer, gain, and the measure does not see it. The results now show both, before and after rent.

## What tenants pay

| | Private | Social | Source |
|---|---|---|---|
| Rent, share of income before housing benefit, charges left out | 21.6 % | 19.2 % | Insee Première n° 2128, housing survey 2023-2024, figure 1: read |
| 1 % more income means more rent by | 0.3 % | 0.4 % | Our calculation from housing costs by quarter of income (Insee, 2022) |
| Result here, 2026, students living alone left out | 569 € a month | 430 € a month | |
| The poorest quarter of tenants / the richest | 34 / 16 % | 27 / 15 % | Before housing benefit is taken off |

- **After 2026** rents keep their share of income: they follow pay. For private tenants Insee's share fell from 24.2 %
  in 2014 to 21.6 % in 2024, so this may be too high.
- **The total is low.** Tenants pay about 79 Md€ here, against 96.3 Md€ in the housing accounts of 2025 (press report). Private tenants
  are probably a little too poor in the simulation. The effect of lower rents is understated in the same proportion.
- policyengine-fr uses its own simpler rents to compute housing benefit. Both should become one.

## What building changes

100,000 more homes started a year from 2027 at full strength (reached over four years), lived in two years later: 1.05 million more in 2040, 2.5 % of
all homes, and 2.65 million in 2056.

| | Low | Central | High |
|---|---|---|---|
| Fall in private rents for 1 % more homes | 1.0 % | **1.5 %** | 2.0 % |
| Private rents in 2040, full strength | −2.4 % | **−3.7 %** | −4.9 % |

- Friggit (CGEDD, 2021), from several studies: 1 % more homes in France goes with prices 1 to 2 % lower.
- Mense (2025, Germany) gives two values for how demand reacts to rents, 0.44 and 0.79: 1 % more homes then lowers rents by 1.3 to 2.3 %.
- Auckland saw a larger fall (21 to 23 %) after allowing denser building on three quarters of its land. One city, disputed: not used.
- Social rents are set by rule and do not move. No fall is counted in the very pessimistic case.

**Who loses.** 76 % of private homes let belong to people (UNPI, 2025). They lose 76 % of what tenants save, in proportion to the rents they
declare, before tax. The law then lowers their taxes: they bear a little over half of the loss, and the public accounts the rest (about 1 Md€ a year in 2040).

**Housing benefit hardly moves** (8 million € for rents 10 % lower), because most rents are above its ceiling. So tenants keep the gain.

## What it shows

Four draws, 2040, against no reform, central band:

| Package | Median before rent | after rent or loan payment | Tenants' median after rent | Under 40 better off by more than 1 %, after rent or loan |
|---|---|---|---|---|
| Supply shock and State reform | −0.7 % | −0.2 % | +1.0 % | 57 % |
| Full package | −5.5 % | −5.2 % | −3.2 % | 8 % |

Lower rents soften the losses of tenants. They do not make the full package a gain for most of them.

## Social housing: a fault found on the way

Nobody entered social housing after leaving their parents' home. Its tenants went from 5.3 million households in 2026 to 3.6 in 2040 and 2.2 in 2056, and
those who stayed grew rich. Now 7.1 % leave each year (published turnover, 2024), above all the better off, and tenants with low incomes take their place
until each age and type of household has its share again.

| Households, millions (one draw) | 2026 | 2040 | 2056 |
|---|---|---|---|
| Social tenants, before | 5.3 | 3.6 | 2.2 |
| Social tenants, now | 5.3 | 5.7 | 5.7 |
| Median income of private tenants, against all pay, first / second correction | | +18 % / +10 % | |

Buyers were chosen by their savings, whatever their income; now those with high incomes buy. That halved the second drift. It fell again on 29 December, once the
first year had as many low-income owners as it should ([HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md), "Homes by income").

## Not counted

- Purchase prices and loans: added since, in [HOME_LOANS](HOME_LOANS.md).
- The rents of the new homes, and the return their owners would have had elsewhere.
- That rents of people who do not move follow an index: the fall reaches them later than those who move.
- Where homes are built: one fall for the whole country, when scarce areas would see most of it.
- The land value tax's own effect on rents, which stays in the accounts (`macro/lvt_housing.py`).

## Sources read only in part

- **Mense (JPE Macroeconomics, 2025):** abstract and introduction. It measures 0.19 % off rents for 1 % more homes *built in a year*. The values used here, for 1 % more homes in all, come from its model.
- **Turnover (Insee and SDES, 2026), housing accounts of 2025:** search extracts.
- Read since, on 31 December 2026: Friggit (CGEDD, 2021), number of homes (Insee Focus n° 359), housing costs by income (Insee, 8242367).
- **To correct:** the 76 % of private homes let that belong to people. UNPI's report counts companies apart, and most of these are family companies (SCI). The housing ministry's statistics office finds
  [95 % of these homes in the hands of private individuals](https://www.statistiques.developpement-durable.gouv.fr/residences-principales-en-france-quelles-sont-les-caracteristiques-des-logements-et-de-leurs).
