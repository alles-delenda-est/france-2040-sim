# Households and public accounts, linked both ways

*Code: `src/france_2040/dynamic/`. Results: `web/public/data/dynamic.json`. Tests: `tests/test_dynamic.py`,
`tests/test_household_feedback.py`.*

## What was missing

Until December 2026 the two halves of the project did not talk to each other. The accounts gave each
reform a fixed yield and turned its effect on GDP into taxes with one national rate (0.436). The
households received the reforms, but their new jobs, their pay and their ageing did not come back to
the accounts. This module links them:

1. The accounts give GDP, jobs and pay for each year, for one package.
2. Those jobs and that pay go to simulated households of that year (10,500 records, aged one year at a
   time since 2026: births, deaths, couples, careers, retirement).
3. The tax and benefit law (policyengine-fr) is applied to each household, before and after.
4. The taxes and benefits found go back to the accounts: balance, interest and debt change.

There is no fifth step. GDP does not react a second time to what households send back: the approved growth
effects already hold their response, and counting it again would count it twice. One pass is enough, and
nothing has to "converge".

Nothing is drawn at random in steps 1 to 4: a household with a 3 % chance of getting a job counts for 3 %
with the job and 97 % without. The yearly ageing of the population does use random draws: the published
figures are the mean of several draws, and `change_spread` gives the largest gap between them.

## Results

Central band, no gains from AI. Debt in % of GDP; in brackets, the accounts without households.
Since 31 December the Atlas shows the linked figure everywhere (see "One debt figure" below). Changes of income in 2040 in %, against the France without reform, after taxes, benefits and VAT.

<!-- table:dynamic-results -->
| Package | Debt 2040 | Debt 2056 | D1 | D5 | D10 | Top 0.1 % | 65 and over | 30 to 49 | Median | Below a fixed line, % | Lose / gain, % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Consolidation classique | 153.8 (153.8) | restructured | −0.8 | −1.4 | −1.3 | −1.2 | −1.2 | −1.4 | −1.4 | 16.5 → 17.0 | 86 / 0 |
| Choc d'offre + Réforme de l'État | 141.7 (144.3) | 215.6 (227.1) | −0.9 | −0.7 | 0.0 | +3.2 | −1.2 | −0.5 | −0.7 | 16.5 → 16.8 | 37 / 15 |
| Paquet allégé | 117.9 (118.6) | 123.7 (129.1) | +2.0 | +1.4 | +3.8 | +5.9 | −1.2 | +3.2 | +1.1 | 16.5 → 15.9 | 18 / 59 |
| Paquet complet France 2040 | 89.5 (92.0) | 47.8 (56.5) | −3.5 | −4.7 | −2.5 | +4.1 | −6.6 | −3.5 | −5.2 | 16.5 → 18.5 | 92 / 3 |
| Paquet complet — variante bascule chilienne | 123.2 (125.9) | 80.2 (89.3) | −3.5 | −4.7 | −2.5 | +4.1 | −6.6 | −3.5 | −5.2 | 16.5 → 18.5 | 92 / 3 |
<!-- /table:dynamic-results -->

"Below a fixed line": share of people under 60 % of the median living standard of the France without reform, the
same line before and after, property taxes taken off. The official measure (a line that follows the median, before
property taxes) moves the other way: with the full package it falls, only because the median falls. Both are in the file.

**How to read the losses.** They are losses against a France whose debt grows without end and is restructured in
2050 in this model. That France is not on offer: some effort will come anyway (`CRISIS_COST.md`). And they leave out what
cuts in public services take away, which is not income. The table shows how large each part is, once the measures
are in place in 2040, before growth and pay react (billions of euros at the GDP of 2026):

<!-- table:dynamic-effort -->
| Package | Effort | Households | Public services | Companies | Other | Change of income per household, € |
|---|---|---|---|---|---|---|
| Consolidation classique | 46.4 | 18.6 | 20.9 | 0.0 | 6.8 | −657 |
| Choc d'offre + Réforme de l'État | 33.1 | 26.2 | 33.5 | −28.8 | 2.1 | −273 |
| Paquet allégé | 57.3 | 20.1 | 63.0 | −30.4 | 4.6 | 977 |
| Paquet complet France 2040 | 167.2 | 92.4 | 84.5 | −34.1 | 24.4 | −2,114 |
| Paquet complet — variante bascule chilienne | 167.2 | 92.4 | 84.5 | −34.1 | 24.4 | −2,114 |
<!-- /table:dynamic-effort -->

"Companies" is negative because they receive the cuts in contributions and corporate tax. "Other" is VAT paid by
public bodies, companies and associations, land tax moved from households to companies, and the gap between the yields
used by the accounts and what the law gives on these households. The largest gap is the removal of the 10 %
pension allowance: the accounts count 1.9 billion of income tax, what is left after the cap of the 2027 budget law; the law applied here also
moves some pensioners to a higher CSG rate and lowers some benefits. The losses of households are therefore, if
anything, overstated for pensioners.

**Against today**, not against the no-reform France: with the full package the median living standard, prices taken out, falls by about 4 % by 2030,
and is back at its 2026 level only between 2035 and 2040 (6 to 7 % higher without reform: 6.5 in these four draws, 6.9 in the ten of [GOALS](GOALS.md)).

## What households decide, and what they do not

| Decided by the accounts (unchanged) | Decided by households (new) |
|---|---|
| The no-reform path | How the yield of each tax and benefit changes as France ages |
| The first-year yield of each lever | Who gets the jobs and the pay, hence how much growth brings in |
| The size of each growth effect (`GROWTH_EFFECTS.md`) | Taxes on the pay that lower contributions or later retirement create |
| The rate that turns evenly shared growth into taxes (0.436) | Who gains, who loses, poverty, inequality |

Households do **not** choose their hours again in reaction to a tax. For comparison, estimates on French households
(Bargain, Orsini and Peichl 2011) give 0.11 to 0.16 % more hours for 1 % more net pay. For one more point of CSG the
approved effect is about 2.5 to 3.5 times larger than those estimates imply, and close to the Mésange model of Insee and the
Treasury. We show this gap; we do not hide it by adjusting either side.

## What goes back to the accounts, and the same euro counted once

Billions of euros at the GDP of 2025, in 2040:

<!-- table:dynamic-receipts -->
| Package | Growth | Later retirement | Cut in contributions | Unemployment benefit | Already in the accounts | Sent to the accounts |
|---|---|---|---|---|---|---|
| Consolidation classique | −5.2 | +1.8 | 0.0 | 0.0 | +3.3 | −0.2 |
| Choc d'offre + Réforme de l'État | +14.0 | +1.8 | +10.7 | +1.1 | −20.9 | +6.7 |
| Paquet allégé | +25.7 | +15.7 | +14.1 | +1.1 | −51.3 | +5.3 |
| Paquet complet France 2040 | +5.0 | +13.8 | +12.5 | +1.6 | −25.4 | +7.5 |
| Paquet complet — variante bascule chilienne | +5.0 | +13.8 | +12.5 | +1.6 | −25.4 | +7.5 |
<!-- /table:dynamic-receipts -->

| Risk | Rule |
|---|---|
| Growth brings taxes at 0.436, and the same pay is taxed in the households | One % of GDP shared evenly between all pay and capital income brings about 0.4 % of GDP here. That is subtracted for all the growth of the package, except the part brought by newcomers |
| New jobs save unemployment benefit | Already in the accounts for jobs from lower taxes on labour. Added here only for jobs from unemployment insurance, which the accounts leave out |
| A VAT rise lifts pensions and benefits | In the accounts through the shared 20 % offset; households receive it, but it is not sent back |
| Later legal age | The accounts hold the pensions saved, less 21 % of tax lost on them and 20 % for other benefits. Households add the taxes on the work done, and the even share of that growth is subtracted, as for any other growth |
| A cut in employers' contributions raises pay, and so does growth | Pay rises with the cut itself, for the part that reaches it. The tax on that pay, and corporate tax on what companies keep, are sent back: the accounts count the full cost of the cut and no return. Growth from the cut raises hours and jobs only |
| Lower rents mean less tax from landlords | Sent back as "rents": the accounts do not have it |
| Pay catches up with productivity over 20 years | What pay has not received yet is taxed as profits |

**The return on the cut in contributions is the largest item, and it favours the packages.** It follows from the arithmetic (pay
is taxed, profits are taxed), but the budget simulator uses a smaller
return for the same measure. Without any return, debt with the full package is about 4 points higher in 2040 and 12 in 2056 (table of sensitivities).

## Values used

`src/france_2040/dynamic/parameters.py`. "Read" means that the table or passage was read, not the whole document.

| Value | Central | Range | Source |
|---|---|---|---|
| Real pay for +1 % of GDP through productivity, after 5 / 10 / 20 years | 0.35 / 0.65 / 0.90 | 0 to 0.7 / 0.4 to 0.9 / 0.5 to 1.0 | Calculated from Insee's Mésange model, Klein and Simon, [G2010/03](https://insee.fr/en/statistiques/fichier/1380858/G2010-03.pdf), pp. 75-97 (read). Range: judgement |
| Capital income for +1 % of GDP | 1.0 | 0.5 to 1.5 | Assumption: stable labour share |
| Tax on capital income / on profits | 30 % / 25 % | | Flat tax; corporate tax rate |
| Cut in employers' contributions that reaches pay, first 6 years | 15 % | 0 to 25 % | Bozio, Breda and Grenet, [PSE 2019-43](https://eml.berkeley.edu/~saez/course131/bozioetal19payrolltax.pdf) (read) |
| Same, after 15 years | 50 % | 15 to 100 % | Approved value of the project; between company studies and models of the whole economy |
| Pay above which it reaches pay in full | 1.6 minimum wages, nothing at the minimum | | Assumption: the minimum wage is set by law |
| New jobs that go to people on benefit or working part of the year | 75 % (contributions), 50 % (CSG, income tax, VAT), 100 % (unemployment insurance) | | Assumption guided by [CAE Focus 136](https://cae-eco.fr/static/pdf/Focus_136_Exo-charges_Workshop_260616.pdf) and the [2025 evaluation](https://www.vie-publique.fr/files/rapport/pdf/298088.pdf) of unemployment insurance |
| Pay in the months gained by these people | 1.3 minimum wages on average, spread as the square root of their own pay (one in ten above 2.2) | | Calculated from the mean benefit right, 1,337 € gross a month in September 2025 (France Travail, quoted by [Unédic](https://www.unedic.org/publications/comprendre-le-montant-dindemnisation-chomage)), and the benefit rule. Spread: judgement, checked on Unédic: 7 % of benefits paid above 2,000 € net |
| Pay of the others who find a job | 1.2 minimum wages | | Assumption |
| Output of a new job relative to the average | shared value `emploi.productivite_retour` | | Budget simulator |
| Later legal age: who waits, who works meanwhile, pay, pension | `population/retirement.py` | low and high cases | `HOUSEHOLD_POPULATION.md`. About 66 % of people held back work |
| Later legal age: pensions saved | the 4.95 billion a year of age of the shared accounts | | The households alone would save half as much again for 66.5; each later retirement counts for about two thirds, so that totals agree |
| Later legal age after the generation of 1969 | two thirds of the gain in life expectancy at 60 | 0 to 1 | A policy rule, in every reform, that can be switched off: [AGE_INDEXATION](AGE_INDEXATION.md) |
| Share of the VAT yield paid by households | 75.8 % | | DG Trésor (September 2025), as in the other household table. Recorded spending alone gives 62 %, so one factor (about 1.2) is applied to all |

## Thresholds and benefits: each follows its own rule

Decided by Patrick on 31 December 2026. Until then all of them followed pay, so that taxes kept their share of GDP.

| Amount | Follows | Basis |
|---|---|---|
| Levy on high incomes, wealth tax, a few others | prices here; **frozen in euros by law** | Simplification: receipts too low by about 1 billion a year in 2040 [rough calculation] |
| Income-tax scale and its ceilings | prices | Practice of nearly every yearly budget; no standing law ([IPP](https://www.ipp.eu/baremes-ipp/)) |
| Benefits, basic pensions, CSG thresholds | prices | Social security code (L161-25 for benefits) |
| Minimum wage, and the relief thresholds set in minimum wages | prices and half of the real gain in workers' hourly pay | Labour code ([Insee](https://www.insee.fr/fr/metadonnees/definition/c1006)); discretionary rises left out |
| Social security ceiling | pay | Social security code; not read again here |

The no-reform path follows: receipts rise by 0.04 point of GDP a year from 2029 (`ref.derive.recettes` in the shared file, 0 to 0.07). How that
figure was found, and its check against 1990–2019, is in `docs/seuils-et-prix.md` of `budget_fr_sim_test`. Benefits that fall behind pay are **not**
added to the savings: the trend of other spending comes from past data that contain it already.

**Pay near the minimum wage follows it** (since 31 December, at Patrick's request; `dynamic/pay.py`). The minimum wage gains half as much as average pay. If all pay grew at the same pace, people paid at it
would leave it one by one. So pay follows the minimum wage in full up to 1.1 times its level, by half at 1.45 and not at all from 2: the pattern found a year after a rise by
[Koubi and Lhommeau (Insee-Dares, 2007)](https://www.insee.fr/fr/statistiques/1373191): 1.2, 0.8, 0.5, 0.4 and 0.5 % for a rise of 1 %, from 1–1.1 to 1.4–1.5 times it, comparing people in the same firm. All other pay grows a little
faster, so that average pay is unchanged. Limits:

- **this is the upper end of the evidence.** Without that comparison, the same study finds 0.3 to 0.5 at every level. [Goarant and Muller (Insee, 2011)](https://www.insee.fr/fr/statistiques/fichier/1373824/empsal11f.pdf) find only 0.16 after a year between 1 and 1.1 times it, and nothing above;
- the studies measure rises of the minimum wage over a year; we apply them to a lag that lasts thirty years;
- since the 2000s the minimum wage has gained more than other pay, not less. The gap in pay widens here because no discretionary rise is assumed;
- hours are not known. People who earn less than a full-year minimum wage follow it by three quarters: the average that comes from the hourly pay of the lowest-paid fifth
  (19 % under 1.05 times the minimum wage, 48 % up to 1.3, 22 % up to 1.6, 11 % above; Insee-Dares, 2024). Until the evening of 31 December, all of them followed it in full. The loss of the low-paid is still more likely overstated than understated, because of the first point.

What the choice changes without reform (`python -m france_2040.dynamic.thresholds`, four draws):

<!-- table:thresholds -->
| Without reform | Receipts, points of GDP a year | Debt 2040 | Restructuring | Median 2030 vs 2026, % | Median 2040 vs 2026, % | Median 2056 vs 2026, % | Under the poverty line of 2026, 2030, % | Under the poverty line of 2026, 2040, % | Under the poverty line of 2026, 2056, % |
|---|---|---|---|---|---|---|---|---|---|
| All follow pay (rule until 31 December 2026) | 0.00 | 173.4 | 2049 | +2.8 | +10.4 | +19.9 | 13.5 | 10.1 | 7.3 |
| **The law's own rules (central)** | +0.04 | 169.8 | 2050 | +2.1 | +7.8 | +14.1 | 14.4 | 12.4 | 11.1 |
| All follow prices | +0.07 | 167.1 | 2051 | +2.0 | +7.5 | +13.4 | 14.4 | 12.8 | 11.6 |
<!-- /table:thresholds -->

A government can decide otherwise, and often has: tax cuts in 2015–2017 and 2020, rises in benefits and the minimum wage. The British OBR lets
thresholds follow earnings in its long-run projections for that reason
([July 2026](https://assets.publishing.service.gov.uk/media/6a4cb4c74889d85e75ab40e0/E03599617_OBR_FRS_2026_Accessible.pdf)). The path says what happens if nobody decides anything.

## How much results move with these values

The path without reform is the same in every row, the first three included. Full package, one draw of the population, three years calculated: the central line differs a little from the table above.

<!-- table:dynamic-sensitivity -->
| Case | Debt 2040 | Debt 2056 | D1 | D5 | D10 | Official poverty rate, points |
|---|---|---|---|---|---|---|
| Central | 90.3 | 48.8 | −3.8 | −4.8 | −2.4 | −0.3 |
| Thresholds and benefits follow pay | 90.1 | 48.5 | −3.5 | −4.5 | −2.6 | −0.5 |
| All of them follow prices, the minimum wage and the ceiling too | 90.2 | 48.4 | −3.8 | −4.7 | −2.4 | −0.4 |
| Productivity reaches pay fast and in full | 90.1 | 48.3 | −3.8 | −4.7 | −2.4 | −0.3 |
| Productivity reaches pay slowly, half of it | 90.5 | 49.6 | −3.8 | −4.8 | −2.5 | −0.3 |
| Employers' contributions never reach pay | 92.1 | 54.8 | −3.8 | −5.1 | −3.0 | −0.4 |
| No tax comes back from the cut in contributions | 94.2 | 61.2 | −3.8 | −5.1 | −3.0 | −0.4 |
| Employers' contributions reach pay in full | 88.1 | 42.2 | −3.8 | −4.3 | −1.8 | −0.2 |
| Fewer of those kept from retiring work | 91.2 | 52.5 | −3.9 | −5.0 | −2.5 | −0.2 |
| More of those kept from retiring work | 90.0 | 47.8 | −3.7 | −4.6 | −2.4 | −0.4 |
| No more capital income with growth | 90.7 | 50.1 | −3.9 | −4.8 | −2.9 | −0.3 |
<!-- /table:dynamic-sensitivity -->

## One debt figure

Until 31 December the Atlas had two debts for one package: the accounts alone (charts, very pessimistic case, chances) and the accounts with households.
Now `python -m france_2040.dynamic.cli --merge` also writes what households send back, year by year, to `src/france_2040/data/household-feedback.json`:
for each package, the three bands and the very pessimistic case, with a legal age that follows life expectancy or not. Every published run reads it.

Three things to know:

- it is measured **without AI gains**, at the central interest rate and with the size of effects of the band. The runs with AI, another rate, another size of the corporate-tax effect, another way
  of paying for the pension transition, no savings at all, or the government's own path reuse it as it is;
- the 5,000 draws of [UNCERTAINTY](UNCERTAINTY.md) use the central one in every draw. Checked on 40 of them with households simulated in
  each (`tools/linked_draws.py`): debt with the full package in 2040 is 91, 113 and 146 % at the 10th, 50th and 90th percentiles, against 91, 112 and 149. In 2056: 60, 107 and 205 against 62, 112
  and 209. For the lighter package the gaps are as small. One draw can differ by up to 5 points in 2040 and much more in 2056;
- the comparison with the other simulator stays on the accounts alone, since that simulator has no households.

## Typical households

Eleven households, the same every year: they keep their job, home and family, claim all they are entitled to, and are left out
of the random draws. Pay follows average pay; pensions follow the mean pension. Amounts are disposable income after property
taxes and a yearly share of transfer duties, in 2026 euros. Pensioners' losses from the Équinoxe brackets use the published
rate of their bracket. Christmas bonus and local help are left out.

## Challenged by independent reviewers (27 and 28 December 2026)

Four reviewers who had not written the code tried to break it. What changed:

- The tax return on the cut in contributions was missing, and too much of the cut reached pay (67 % instead of the stated share). Fixed.
- People who retire later were paid 63,000 € a year on average. Their pay now comes from their pension and the published replacement rate: about 40,000 €.
- Property was tied too closely to income: the top 0.1 % by income paid 45 % of the wealth tax, against 15 % published. Now 22 %. Their gain from the full package falls from about 7 to 2 %.
- Children left home too early, nobody entered a care home, jobs by age were frozen, capital income stayed with the rich of 2026. Corrected with published
  rates (`HOUSEHOLD_POPULATION.md`), then tested on 2015-2023 (`BACKTEST.md`) and on
  2006-2015, a period that did not serve to correct them (`BLIND_TEST.md`).
- In-work benefit: two rules were wrong in policyengine-fr. A single person at the minimum wage has about 900 € more a year than first shown.
- In the prudent band, a division by a number of jobs that can be zero sent debt to nothing. Fixed; a test now runs the other bands.
- Later retirement escaped the rule applied to all other growth. Fixed: it lowers what comes back.
- People who work longer because of the legal age did not receive the pay rise from lower employers' contributions (found by Gemini). Fixed: debt in 2056 is 0.2 point lower.
- Households paid 62 % of the VAT yield instead of the project's 75.8 %. Fixed.
- The median was shown before property taxes, although the packages raise them by 32 billion. It is now after all taxes.
- The base law now holds the cap on the pension allowance: 3,000 €, as in the draft budget, then since 1 January 2027 the 1,000 € of the law.
- The yield of the unemployment insurance reform was measured against plain tax law, not the law without reform: in the full package it fell to 0.46 of its first value in 2056, and to zero in the supply package (found on 1 January 2027, when another cap on the pension allowance moved it to 2.9). Fixed: 0.91 in 2040 and 0.93 in 2056, close to the benefits paid without reform (0.94 and 0.98).
- Euros of 2056 were inflated by employment growth. They now follow average pay.
- Jobs between two calculated years were drawn as straight lines. They are now calculated every year.
- The "rounds until convergence" proved nothing, since GDP does not depend on what households send back. Removed, with a demand
  mechanism that changed debt by 0.01 point.
- Tests missed ten breakages out of twelve. New tests bear on the full calculation.

## Limits

- The law is that of 2025, with the cap above. Behaviour such as claiming benefits stays as it is.
- Migration, births and couples do not react to reforms. More homes lower private rents ([RENTS](RENTS.md)), and what later buyers repay ([HOME_LOANS](HOME_LOANS.md)); interest rates of home loans do not move, except in an option.
- The Chile variant gives households the same results as the full package: what is saved on individual accounts is not counted as income.
- New jobs go to people who could take one, with the same chance for all inside a group. Skills, region and health are not used.
- People kept at work by a later legal age gain income. The free time they lose is not counted.
- The top 0.1 % are rebuilt from published totals of income and wealth (`HOUSEHOLD_POPULATION.md`).
- How well the ageing of the population would have forecast 2015-2023 is measured in `BACKTEST.md`.
