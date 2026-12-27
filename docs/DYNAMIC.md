# Households and public accounts, in a circle

*Code: `src/france_2040/dynamic/`. Results: `web/public/data/dynamic.json`. Tests: `tests/test_dynamic.py`.*

## What was missing

Until December 2026 the two halves of the project did not talk to each other. The accounts gave each
reform a fixed yield and turned its effect on GDP into taxes with one national rate (0.436). The
households received the reforms, but their losses, their new jobs and their ageing did not come back to
the accounts. This module closes the circle:

1. The accounts give GDP, jobs and pay for each year, for one package.
2. Those jobs and that pay go to simulated households of that year (10,500 records, aged one year at a
   time since 2026: births, deaths, couples, careers, retirement).
3. The tax and benefit law (policyengine-fr) is applied to each household, before and after.
4. The taxes and benefits found go back to the accounts, which give a new GDP and a new debt.
5. Steps 1 to 4 are repeated until GDP and debt move by less than 0.002 % of GDP (3 rounds in practice).

Nothing is drawn at random in steps 1 to 4: a household with a 3 % chance of getting a job counts for 3 %
with the job and 97 % without. The yearly ageing of the population does use random draws: the published
figures are the mean of several draws, and `change_spread` gives the largest gap between them.

## What households decide, and what they do not

| Decided by the accounts (unchanged) | Decided by households (new) |
|---|---|
| The no-reform path | How the yield of each tax and benefit changes as France ages |
| The first-year yield of each lever | Who gets the jobs and the pay, hence how much growth brings in |
| The size of each growth effect (`GROWTH_EFFECTS.md`) | Whose income falls, hence how much demand falls |
| The rate that turns evenly shared growth into taxes (0.436) | Who gains, who loses, poverty, inequality |

Households do **not** choose their hours again in reaction to a tax. The approved growth effects already hold
that response; adding it would count it twice. For comparison, estimates on French households (Bargain, Orsini
and Peichl 2011) give 0.11 to 0.16 % more hours for 1 % more net pay. For one more point of CSG the approved
effect is about 2.5 to 3.5 times larger than those estimates imply, and close to the Mésange model of Insee
and the Treasury. We show this gap; we do not hide it by adjusting either side.

## The same euro is counted once

| Risk | Rule |
|---|---|
| Growth brings taxes at 0.436, and the same pay is taxed in the households | Only the difference between the growth found and the same growth shared evenly goes to the accounts (`growth_receipts_md`) |
| New jobs save unemployment benefit, counted in both | Left out of the household receipts; it stays in the accounts |
| A VAT rise lifts pensions and benefits | In the accounts through the shared 20 % offset; households receive it, but it is not sent back |
| Later legal age: part of the saving is lost to other benefits | In the accounts through the shared 20 % offset; households receive those benefits, but they are not sent back |
| A tax slows growth, and households work less | The accounts set the total, households only say who |
| A cut in employers' contributions raises pay, and so does growth | Pay rises with the cut itself; growth from that cut raises hours and jobs only |
| Newcomers' work, later retirement | Their taxes stay in the accounts; they are not given to other households |

Tests check that growth shared evenly adds exactly nothing, and that no feedback gives the published accounts
back to the last digit.

## Values used

`src/france_2040/dynamic/parameters.py`. "Read" means that the table or passage was read, not the whole document.

| Value | Central | Range | Source |
|---|---|---|---|
| Real pay for +1 % of GDP through productivity, after 5 / 10 / 20 years | 0.35 / 0.65 / 0.90 | 0 to 0.7 / 0.4 to 0.9 / 0.5 to 1.0 | Calculated from Insee's Mésange model, Klein and Simon, [G2010/03](https://insee.fr/en/statistiques/fichier/1380858/G2010-03.pdf), pp. 75-97 (read). Range: judgement |
| Capital income for +1 % of GDP | 1.0 | 0.5 to 1.5 | Assumption: stable labour share |
| Tax on what pay has not caught up with yet | 25 % | | Corporate tax rate |
| Cut in employers' contributions that reaches pay, first 6 years | 15 % | 0 to 25 % | Bozio, Breda and Grenet, [PSE 2019-43](https://eml.berkeley.edu/~saez/course131/bozioetal19payrolltax.pdf) (read) |
| Same, after 15 years | 50 % | 15 to 100 % | Approved value of the project; between company studies and models of the whole economy |
| Pay above which it reaches pay in full | 1.6 minimum wages, nothing at the minimum | | Assumption: the minimum wage is set by law |
| New jobs that go to people on benefit or working part of the year | 75 % (contributions), 50 % (CSG, income tax, VAT), 100 % (unemployment insurance) | | Assumption guided by [CAE Focus 136](https://cae-eco.fr/static/pdf/Focus_136_Exo-charges_Workshop_260616.pdf) and the [2025 evaluation](https://www.vie-publique.fr/files/rapport/pdf/298088.pdf) of unemployment insurance |
| Output of a new job relative to the average | shared value `emploi.productivite_retour` | | Budget simulator |
| Kept from retiring by a later legal age: at work / on benefit / neither | 64 / 28 / 8 % | 45 to 80 % at work | Calculated from Dubois and Koubi (Insee 2017), second-hand |
| Last pay before retirement | first pension / 0.60 | | Assumption |
| Share of a lasting change of income spent, by fifth | 0.96, 0.92, 0.77, 0.70, 0.66 | | One minus the saving rate by lasting income, Garbinti and Lamarche, [Insee ES 472](https://www.insee.fr/fr/statistiques/fichier/1377765/ES472C.pdf), table 2 (read). A stand-in: no French table of the response to a change was found |

## Thresholds and benefits: pay or prices?

French law raises most benefits and tax thresholds with prices. Over thirty years benefits would then lose about
a fifth against pay, and taxes would take a growing share of income. The no-reform path of the accounts keeps
taxes at a constant share of GDP, so prices would contradict it. The central case therefore moves them with
**pay**, as the British OBR does for its long-run projections
([July 2026](https://assets.publishing.service.gov.uk/media/6a4cb4c74889d85e75ab40e0/E03599617_OBR_FRS_2026_Accessible.pdf)).
The other case is in the table below. **To be decided by Patrick.** Pensions follow prices in both.

## Results and how much they move

<!-- dynamic-results:start -->
<!-- dynamic-results:end -->

## Limits

- The law is that of 2025. Reforms change some of its values; behaviour such as claiming benefits stays as it is.
- The package is compared with a France without reform whose debt grows without end. That France cannot last:
  some effort would come anyway (`CRISIS_COST.md`). The losses shown are therefore losses against a path that
  is not on offer.
- Services paid by public spending (health, schools, administration) are not part of household income. A cut in
  them does not appear in the household table, although people may feel it.
- Migration, births, couples and housing do not react to reforms. New housing lowers rents in the accounts only.
- New jobs go to people who could take one, with the same chance for all inside a group. Skills, region and
  health are not used.
- The top 0.1 % are rebuilt from published totals of income and wealth. Their results depend on how the wealth
  tax and property are spread among them.
- Second homes, businesses and financial wealth do not change with reforms.
