# What a debt crisis would cost households

Code: `src/france_2040/macro/crisis_cost.py` and `orderly_adjustment.py`. Tests: `tests/test_crisis_cost.py`. **Off by default: no published result uses it.**

**In short**
- Without reform, the model's debt has to be restructured around 2049 (2043 if markets panic). Nothing is shown afterwards, so today households are
  compared with a France that never pays for the crisis. That works against the reform packages.
- In the middle case, GDP is about 3 to 10 % lower three years later, depending on the country (8 % in the middle), jobs 6 to 8 % and real pay 11 %. In a mild case, 3 %.
- **The severe case (GDP 18 % lower) rests on little:** it is half-way between the middle case and one country, Greece (28 % lower). The half-way rule is our choice, not a finding.
- **A crisis is not the only alternative to the packages.** An orderly effort of about <!-- v:effort -->6.0<!-- /v --> points of GDP from 2028 also stabilises debt, at a much smaller cost to GDP.
  Comparing a package only with the severe case would be misleading.
- **On average pensions, the evidence outside Greece shows no fall against France.** That is probably too kind (see "Pensions").

## 1. What do we assume in each case?

| Case | What happens | Where the figures come from |
|---|---|---|
| Mild | Quick agreement with lenders, help from partners and the ECB | GDP: average of 50 defaults, 1870–2010 (Esteves, Kenny & Lennard, Table 4). The rest: the middle case scaled down by GDP (×0.37), **an assumption** |
| Middle | Harsh consolidation under pressure, with outside loans | Median of Spain (from 2010), Portugal (2011), Italy (2012) and Cyprus (2013), each against France in the same years. **Our calculation**, Eurostat data |
| Severe | Late, disorderly, with a banking crisis | Half-way between the middle case and Greece from 2010. **The half-way rule is an assumption** |

Each case has a low and a high value (`size="low"` or `"high"`):

| Case | Low loss | High loss |
|---|---|---|
| Mild | Restructuring without any missed payment (ESM Working Paper 37, Table C2): over after two years | Defaults of 1970–2010 only (Esteves et al.): GDP still 3.5 % lower after five years |
| Middle | The least affected of the four countries, each year | The most affected of the four, each year |
| Severe | The middle case | Greece itself |

"Against France" removes the shocks shared by the euro area. **It is not proof of cause.** Spain, Portugal, Cyprus and Greece also came out of credit booms with
large foreign debts, which France does not have in the same form. This probably overstates the loss for France. In the other direction, Spain, Portugal and Italy did not restructure
their bonds, and all had partners large enough to help them.

## 2. What are the paths?

Year 0 is the year of the restructuring. After year 10 the last value is kept (assumption). Observed gains are set to zero.

**Mild**

<!-- table:path-mild -->
| % against no crisis | Year 0 | 1 | 2 | 3 | 5 | 7 | 10 and after |
|---|---|---|---|---|---|---|---|
| GDP | −1.6 | −3.1 | −3.2 | −2.6 | −1.9 | −0.6 | 0.0 |
| Jobs | −0.9 | −2.2 | −3.1 | −2.3 | −1.7 | −0.4 | 0.0 |
| Real gross pay per employee | −1.8 | −3.0 | −3.2 | −4.1 | −3.8 | −1.0 | 0.0 |
| Real pension per pensioner | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Real family benefits per child | −2.2 | −4.4 | −5.9 | −5.3 | −3.1 | −0.2 | 0.0 |
<!-- /table -->

**Middle**

<!-- table:path-middle -->
| % against no crisis | Year 0 | 1 | 2 | 3 | 5 | 7 | 10 and after |
|---|---|---|---|---|---|---|---|
| GDP | −3.6 | −6.8 | −7.7 | −8.1 | −6.4 | −5.0 | −6.2 |
| Jobs | −2.3 | −6.0 | −8.2 | −6.1 | −4.4 | −3.0 | −6.6 |
| Real gross pay per employee | −4.9 | −8.1 | −8.6 | −10.9 | −10.1 | −7.6 | 0.0 |
| Real pension per pensioner | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Real family benefits per child | −5.8 | −11.7 | −15.9 | −14.1 | −8.2 | −1.5 | 0.0 |
<!-- /table -->

**Severe**

<!-- table:path-severe -->
| % against no crisis | Year 0 | 1 | 2 | 3 | 5 | 7 | 10 and after |
|---|---|---|---|---|---|---|---|
| GDP | −5.6 | −12.7 | −16.7 | −18.0 | −17.7 | −17.5 | −18.5 |
| Jobs | −2.5 | −6.8 | −9.9 | −9.2 | −8.5 | −7.4 | −8.3 |
| Real gross pay per employee | −5.9 | −10.5 | −12.9 | −17.5 | −18.8 | −19.4 | −15.0 |
| Real pension per pensioner | −2.6 | −4.9 | −6.2 | −10.4 | −8.8 | −9.8 | −6.3 |
| Real family benefits per child | −5.8 | −11.7 | −18.7 | −14.1 | −12.6 | −1.5 | 0.0 |
<!-- /table -->

Years 8 to 10 fall partly in the Covid years and carry each country's own story (Italy's slow growth, Cyprus's boom). Read them as "not fully recovered", no finer.

## 3. What did the crises do in each country?

Gap with France, %, three years after the start (worst of years 0 to 8 in brackets). Our calculation on Eurostat data.

| | GDP | Jobs | Real gross pay | Real pension per pensioner | Real family benefits per child |
|---|---|---|---|---|---|
| Spain, from 2010 | −10 (−10) | −12 (−12) | −11 (−13) | −0 (−1) | −18 (−19) |
| Portugal, from 2011 | −10 (−10) | −9 (−10) | −11 (−13) | −3 (−11) | −14 (−16) |
| Italy, from 2012 | −6 (−9) | −3 (−5) | −7 (−8) | +3 (−1) | −2 (−2) |
| Cyprus, from 2013 | −3 (−10) | −3 (−8) | −12 (−12) | +6 (+2) | −14 (−19) |
| Greece, from 2010 | −28 (−30) | −12 (−13) | −24 (−34) | −21 (−21) | −13 (−22) |

**Ireland is left out of the median**, for two reasons: its GDP is distorted by multinationals, and most of its fall came before its programme. Counted from 2009,
Irish jobs were 15 points behind France at worst; counted from the programme (2011), only 4, and ahead after three years. The choice of date decides the result.

**Pensions.** Spending per pensioner rises when new retirees have larger pensions than those who die, so it hides cuts to people already retired. The median real income of people
aged 65 or over did fall against France: by 10 % at worst in Spain, 4 % in Portugal, 6 % in Italy, 11 % in Cyprus and 35 % in Greece. It also counts taxes, pay and savings.
In Greece, cuts from 2010 to 2015 took 8 % from the smallest farmers' pensions, 24 % from a private-sector pension of 1,000 € a month and 43 % from one of 2,000 € (P. Tinios, shown by Eurobank, 2017).

**Poverty.** With a poverty line that moves with incomes, almost nothing shows. With the line fixed in 2008 (Eurostat, incomes of the year):

| % of people | Before | At worst |
|---|---|---|
| Greece | 18 (2009) | 48 (2013) |
| Cyprus | 15 (2010) | 35 (2014) |
| Spain | 21 (2009) | 31 (2013) |
| Italy | 22 (2010) | 26 (2014) |
| Portugal | 18 (2010) | 24 (2013) |
| France, same years | 12 (2009) | 14 (2011) |

## 4. Who loses most?

Real income by tenth against France, %, average of years 1 to 3 (Eurostat, our calculation). Tenth 1 is the poorest.

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Spain | −24 | −14 | −13 | −15 | −12 | −12 | −13 | −9 | −10 | −14 |
| Portugal | −26 | −14 | −9 | −9 | −9 | −9 | −9 | −7 | −7 | −9 |
| Italy | −18 | −8 | −6 | −6 | −5 | −5 | −2 | −2 | −2 | −2 |
| Cyprus | −13 | −13 | −15 | −13 | −12 | −11 | −11 | −10 | −11 | −10 |
| Greece | −52 | −40 | −36 | −38 | −34 | −34 | −36 | −33 | −33 | −37 |
| **Middle** (median of four) | −21 | −13 | −11 | −11 | −10 | −10 | −10 | −8 | −8 | −9 |
| **Severe** (half-way to Greece) | −37 | −27 | −24 | −25 | −22 | −22 | −23 | −20 | −21 | −23 |
| Greece 2009–12, same people (Matsaganis & Leventi) | −24 | −25 | −26 | −26 | −27 | −28 | −29 | −31 | −29 | −29 |
| Greece 2009–12, new ranking (same study) | −56 | −32 | −28 | −28 | −27 | −27 | −28 | −29 | −27 | −27 |

- **The poorest tenth is not the same people each year.** Following the same people, the Greek loss was close to equal, a little larger at the top. The poorest tenth
  "loses 56 %" because people who lost their jobs fell into it. The same authors find the same pattern in Spain and Italy.
- The income of the poorest tenth is badly measured in surveys. Do not quote its figure alone.
- We found nothing usable for a mild crisis.
- **Use this table to check a simulation, never as an input:** the household loop makes its own changes of rank when jobs are lost.

## 5. What do studies of many countries say about GDP?

| Study | Loss of GDP | Read? |
|---|---|---|
| Esteves, Kenny & Lennard (2026), 50 countries, 1870–2010 | 1.6 % at once, 3.2 % after two years, gone after about five. With a banking crisis: up to 13 % (22 countries) | Yes, Table 4 |
| Asonuma, Chamon, Erce & Sasahara (2019), 1978–2010 | After five years: −5.2 % if payments were missed first, −4.1 % if missed briefly by agreement, +3.1 % if none was missed (11 cases only) | Yes, Table C2 |
| Trebesch & Zabel (2016), since 1980 | Hard defaults: up to 10 % worse than soft ones, still more than 5 % down after five years | Yes, abstract and text |
| Farah-Yacoub, Graf von Luckner & Reinhart, 131 defaults since 1900 | 8 % per person within three years, nearly 17 % after ten. Extreme poverty up by about 30 %, mostly in poorer countries | Yes, introduction |
| Gourinchas, Philippon & Vayanos (2016) | Usual sudden stop: about 10 %, recovered two years later. Greece: 25 %, worst of 35 years with one exception. About half of it came from the consolidation | Yes, in part |
| Reinhart & Rogoff (2009); Furceri & Zdzienicka (2012); Kuvshinov & Zimmermann (2019); Tomz & Wright (2007) | 3–4 % rising to 5 %; 6 % rising to 10 %; 3 % rising to 4.4 %; about 1.5 % | **No**: as quoted by Esteves et al. |
| Borensztein & Panizza (2009) | — | **Not obtained** |

**The way it is done matters as much as the fact.** Restructuring before missing a payment costs little; after, it costs more and longer. But governments that act early may differ
in other ways, so not all of the gap is the effect of acting early. Our severe case (18 %) is above all these averages: it is a bad case, not an expected one.

## 6. How far does each case apply to France?

| | Debt before, % of GDP | Primary balance before, % of GDP | Like France | Unlike France |
|---|---|---|---|---|
| Greece | 128 | −10.3 | Euro, no devaluation, deficit before interest | GDP eight times smaller; huge foreign debt; lost access to markets for years |
| Portugal | 100 | −8.5 | Euro, slow growth | GDP eleven times smaller; private foreign debt |
| Spain | 53 | −9.5 | Large country, euro | Housing and bank crisis; low public debt |
| Cyprus | 84 | −11.9 | Euro | Tiny; bank crisis, with losses for large depositors |
| Italy | 119 | +1.1 | **Closest in size and debt** | Already in primary surplus; kept access to markets |
| **France in the model, 2049** | **250** | **−4.3** | | Far more debt than any of them; a smaller primary deficit than most |

- **Too large to rescue the same way.** The euro area's rescue fund (ESM) can lend about 500 billion euros; France's debt is already near 3,500. At 250 % of GDP, repaying the debt that falls due each
  year would need about 30 % of GDP of new loans (our calculation: 250 ÷ 8.45 years). This points to a worse crisis than the middle case.
- **Too large to let fail.** For the same reason the ECB and partners would have strong motives to act. This points to a milder one.
- **Nobody has seen a rich euro country restructure at 250 % of GDP.** Any figure here is an extrapolation.

## 7. Could an orderly effort avoid it?

**Yes, in the model.** The table gives the lasting improvement of the balance before interest, spread over seven years, for debt to be stabilised in 2056 **by the same test as the packages**: deficit of 3 % of
GDP or less, debt at most 0.5 point above its 2051 level, no restructuring. Our calculation. Until 27 December 2026 the test was looser (debt no higher in 2056 than when the effort is complete), which gave 5.1 points but left debt rising
again and a deficit of 4.8 % in 2056.

<!-- table:orderly -->
| Effort starts in | Lasting effort, points of GDP | Highest debt, % of GDP | Debt in 2040 | Debt in 2056 | Worst passing effect on GDP, % (model's multiplier, 0.45) | Same, multiplier of 1.5 |
|---|---|---|---|---|---|---|
| 2028 | 6.0 | 125 | 111 | 100 | −1.2 | −4.2 |
| 2033 | 7.3 | 145 | 141 | 124 | −1.4 | −5.4 |
| 2038 | 9.8 | 173 | 169 | 151 | −1.9 | −7.5 |
<!-- /table -->

- From 2028, that is about <!-- v:effort-billion -->184<!-- /v --> billion euros a year in 2026 money, or <!-- v:effort-household -->5,800 €<!-- /v --> per household on average if households bore it all. **The passing effect on GDP is not the main cost: the lasting loss of
  benefits, services or after-tax income is.** Lasting effects of higher taxes on growth are not counted, which flatters the orderly route.
- The Conseil d'analyse économique (2024) proposed about 4 points (112 billion) over 7 to 12 years, from the 2023 accounts. Ours is higher because the deficit is larger and ageing is counted.
- **A crisis does not save the effort.** Even if the restructuring cut debt to 120 % of GDP, stable debt at a 4 % rate and 2.9 % growth needs a surplus of 1.3 % of GDP, against a deficit of 4.3 %: a swing of
  5.6 points, at once instead of over seven years.
- **If markets panic, waiting costs far more:** starting in 2038, the effort goes from <!-- v:late-effort -->9.8<!-- /v --> to <!-- v:late-effort-panic -->13.6<!-- /v --> points.

- **If education spending falls with the number of pupils**, as the Commission expects, the effort from 2028 is <!-- v:effort-education -->5.5<!-- /v --> points ([REFERENCE_PATH](REFERENCE_PATH.md)).

**The fairest comparison with a package: the same effort, without its effects on growth**

Each package's own effort (taxes, savings, leakage, before anything its growth brings in), in the same years, but with no lasting effect on GDP, good or bad. The gap between the two columns is what the model's
growth effects are worth, interest saved included.

<!-- table:same-effort -->
| Package | Its own effort in 2040, points of GDP | Debt in 2040 | Same effort, no effect on growth | Debt in 2056 | Same effort, no effect on growth |
|---|---|---|---|---|---|
| Classic consolidation | 1.4 | 157 | 155 | restructured | restructured |
| Supply shock | 1.1 | 148 | 160 | 256 | restructured |
| Lighter package | 1.9 | 122 | 152 | 150 | restructured |
| Full package | 5.3 | 94 | 108 | 72 | 107 |
| Full package, Chile variant | 4.9 | 128 | 159 | 105 | 203 |
<!-- /table -->

- **Full package:** an effort of <!-- v:own-effort -->5.3<!-- /v --> points. Debt is <!-- v:package-2040 -->94<!-- /v --> % of GDP in 2040 and <!-- v:package-2056 -->72<!-- /v --> % in 2056. The same effort without growth effects gives <!-- v:same-2040 -->108<!-- /v --> % and <!-- v:same-2056 -->107<!-- /v --> %.
- **The gap is only as solid as the growth effects.** If the reforms bring no growth, the two are equal. Here they work as in the central case, all planned savings happen and there is no recession.
- The classic consolidation does worse than the same effort without growth effects: its tax rises cost growth.
- An orderly effort made of taxes would also cost growth. That is not counted, which flatters it.

## 8. Could the ECB or inflation solve it?

| Way out | For | Against | Who pays |
|---|---|---|---|
| ECB buys French debt (TPI, 2022) | No limit set in advance on purchases; being under an excessive deficit procedure is not an automatic bar if the country acts as asked | Debt must be judged sustainable; purchases stop if tensions come from the country's own fundamentals. 250 % of GDP and rising is hard to fit | Nobody at once; the deficit remains |
| Unexpected inflation | Three more points a year for five years would erase about 12 % of the debt, 30 points of GDP at 250 % (our calculation, 8.45-year average life, lenders react at once on new debt) | The ECB decides, not France. For the United States, Hilscher, Raviv & Reis find inflation alone does little; with forced low rates for ten years, about 19 points of GDP | Savers, and anyone whose pay or pension lags prices |
| Forced low rates (financial repression) | Worked after 1945 in several countries (general knowledge) | Hard with free movement of capital in the EU | Savers, life insurance |

These could replace part of a crisis. They move the cost; they do not remove it. None is in the three cases.

## 9. How sure is the date?

**Not very.** Read 2049 as "around then, if nothing changes for 23 years", which itself is unlikely.

| What decides the date | Effect |
|---|---|
| Base rate (3.75 to 4.4 %) and premium | 2046 to 2054 in normal markets, 2042 to 2044 in a panic ([RISK_PREMIUM](RISK_PREMIUM.md)) |
| Limits of 250 % of GDP and 14.5 % | **Chosen, not estimated** |
| No safe or fatal level is known | Spain came under pressure at 53 % of GDP, Portugal at 100 %, Greece at 128 %. Japan has carried more than 200 % without a crisis (IMF: 229 % in 2020, 205 % in 2025), largely in its own currency and from its own savers |
| Politics | Spreads move on confidence, not only on debt. A crisis could come much earlier |
| No reform at all until then | Every government until then would have to do nothing. The model does not say this is likely |

## 10. Rules for using it

1. **Same rule for all:** apply it to any run that reaches a restructuring, reform packages included, or to none.
2. **Always show the result without it as well.** Show the three cases together, never the severe one alone.
3. **Show the orderly effort beside it.** The real choice is package, other effort, or crisis.
4. **Do not count twice.** Pay is `jobs × real_wage`; do not multiply by `gdp` again. The cuts to pay, pensions and benefits and the VAT rises are already in the figures. Income tax is not.
5. The factors are against the same run without a crisis. They say nothing about debt after the restructuring.

**Not counted:** losses on savings (life insurance holds much public debt), bank deposits, house prices, unemployment benefits per person, emigration, health, and what the lower debt then allows. Losses on savings would
fall mostly on better-off households.

## Sources

Read by us (in whole or for the parts quoted):
- [Esteves, Kenny & Lennard, "The aftermath of sovereign debt crises: a narrative approach", *Journal of Economic History* 86(1), 2026](https://researchonline.lse.ac.uk/id/eprint/126096/)
- [Asonuma, Chamon, Erce & Sasahara, "Costs of sovereign defaults", ESM Working Paper 37, 2019](https://www.esm.europa.eu/sites/default/files/wp37.pdf). It uses the classification of Asonuma & Trebesch (2016), not read itself.
- [Trebesch & Zabel, "The output costs of hard and soft sovereign default", CESifo Working Paper 6143, 2016](https://www.cesifo.org/DocDL/cesifo1_wp6143.pdf)
- [Farah-Yacoub, Graf von Luckner & Reinhart, "The social costs of sovereign default" (conference version)](https://debtcon6.princeton.edu/sites/g/files/toruqf3611/files/documents/graf_von_luckner.pdf)
- [Gourinchas, Philippon & Vayanos, "The analytics of the Greek crisis", GreeSE Paper 100, 2016](https://www.lse.ac.uk/Hellenic-Observatory/Assets/Documents/Publications/GreeSE-Papers/GreeSE-No100.pdf)
- [Matsaganis & Leventi, "Poverty and inequality during the Great Recession in Greece", Table 6](https://re.public.polimi.it/bitstream/11311/1065032/4/Poverty%20and%20Inequality%20during%20the%20Great%20Recession%20in%20Greece_11311-1065032_Matsaganis.pdf)
  and ["The distributional impact of austerity and the recession in Southern Europe", 2014](https://re.public.polimi.it/bitstream/11311/1065031/4/The%20Distributional%20Impact%20of%20Austerity_11311-1065031_Matsaganis.pdf)
- [Monokroussos (Eurobank), "Greece: expenditure on social protection and pensions", March 2017](https://www.lse.ac.uk/Hellenic-Observatory/Assets/Documents/Publications/Books/2015-17/greece-expenditure-on-social-protection-and-pensions.pdf): a bank's slides; figures read from a chart
- [Conseil d'analyse économique, Note 82, 2024](https://cae-eco.fr/static/pdf/cae082-finances-publiques-en-240904.pdf)
- [ECB, press release on the Transmission Protection Instrument, 21 July 2022](https://www.bde.es/f/webbde/GAP/Secciones/SalaPrensa/ComunicadosBCE/DecisionesPoliticaMonetaria/22/pm210722-TPI-en.pdf)
- [Hilscher, Raviv & Reis, "Inflating away the public debt?", *Review of Financial Studies*, 2021, Table 7](https://personal.lse.ac.uk/reisr/papers/22-HilscherRavivReisdebt.pdf)
- [ESM, lending toolkit (500 billion euros)](https://www.esm.europa.eu/financial-assistance/lending-toolkit); [IMF DataMapper, gross debt](https://www.imf.org/external/datamapper/GGXWDG_NGDP)

Data: Eurostat, downloaded 27 December 2026, table codes in `src/france_2040/data/crisis-indicators.json`. To refresh: `python tools/import_crisis_data.py src/france_2040/data/crisis-indicators.json`.

From general knowledge, not checked: the start dates of the programmes, and the descriptions in the "Like / Unlike France" columns other than debt, balance and size.
