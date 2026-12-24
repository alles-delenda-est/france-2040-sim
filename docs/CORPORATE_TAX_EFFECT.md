# Corporate and production taxes: long-run effect on GDP

> **Evidence review of 23 December 2026. Its central value, 0.10, was adopted the same day**, with 0.04 and 0.20 as
> reader options and a symmetric cost for rises ([GROWTH_EFFECTS](GROWTH_EFFECTS.md)). "Today" and "current" below mean before
> that change, and the simulation figures predate it. It covers lever #23
> `is_impots_prod` in this model (then +0.20 % of GDP per point) and the corporate-tax effect in
> `budget_fr_sim_test` (+0.04). It was written by an AI research agent; "I" and "my" refer to it. The
> central calculation and the main quotations were then checked against the saved sources. Several papers were
> read only as abstracts: see the marks and section 8.

**Read-status marks.** [F] = I read the relevant sections of the full text. [A] = abstract only. [S] = seen only through another document or a search result. [T] = page text extracted by an automated reader, not read directly by me. [N] = could not open.

---

## 0. Verdict

| | Current value | Verdict | My central | Low – high |
|---|---|---|---|---|
| IS, per rate point (2.6 Md€) | 0.20 (sim) / 0.04 (bfs) | Neither is a good central value: 0.20 is the top of the defensible range, 0.04 the bottom | **0.10** | 0.04 – 0.20 |
| Production taxes, per 2.6 Md€ | 0.20 (sim, same number) | Same conclusion, with weaker evidence | **0.10** | 0.02 – 0.19 |

Per 1 % of GDP of static cut: IS **1.2** (0.5 – 2.4); production taxes **1.2** (0.25 – 2.2).

- **0.20 is not absurd.** It is close to what the government's own Mésange model gives (0.22 – 0.24). But it makes the tax cut pay for itself completely (103 %) inside the simulator, which no evidence I read supports as a central case.
- **0.04 is too low as a central value.** Its formula leaves out two standard mechanisms. Its result does match the most sceptical good empirical study, so it is a fair *lower bound*.
- **Profit shifting, added on 2026-12-24.** A rise of 5 points raises 13.0 Md€ before any reaction; 24 % (0.8 × the new 30 % rate)
  leaves the country, 3.1 Md€. A cut of 5 points costs 13.0 Md€ and brings back half of 16 %, 1.0 Md€. The 2-point cut of the packages
  costs 0.5 Md€ a year less: 0.2 point less debt in 2040 for `paquet_complet_2040`. The lever also stands for production taxes,
  which do not move profits abroad: for that part the effect is overstated.
- **The headline results barely move.** Going from 0.20 to 0.10 adds 1.0 point of GDP to 2040 debt in `paquet_complet_2040`; no conclusion flips.
- **The consensus against corporate tax is real, but it is mostly about harm per euro raised, not about a large GDP effect per rate point** (section 5).

Confidence: moderate that the value lies between 0.04 and 0.20; low on where exactly. My judgement (not a statistic) is about two chances in three that the truth is between 0.05 and 0.17.

---

## 1. Units

**One point of lever #23 is an amount of money: 2.6 Md€ a year**, the yield of one point of IS (`parameters.py`: 2.6, bounds 2.3 – 2.9; same figure as `rend.is` in the other model). The label says "Baisse d'IS & impôts de production (CVAE/C3S)" and the unit "points d'IS équivalent". So it is a mix in name, one IS point in size, with one GDP effect for both taxes.

2.6 / 3,075 = **0.0846 % of GDP**. To convert: value per 1 % of GDP = value per point / 0.0846.

| Value per point | GDP gain per 1 % of GDP of cut | GDP gain, Md€ | Extra receipts at the model's 0.436 | Share of the 2.6 Md€ cost recovered |
|---|---|---|---|---|
| 0.20 (sim, central band) | 2.37 | 6.15 | 2.68 | **103 %** |
| 0.04 (bfs) | 0.47 | 1.23 | 0.54 | 21 % |
| 0.10 (mine) | 1.18 | 3.08 | 1.34 | 52 % |

**Units explain almost none of the gap.** Both models use the same point and the same yield. The gap is economic (section 2).

**Double counting: none found.** In both models, the IS behavioural term (0.20 at today's rate, halved for cuts) covers profit shifting only. `france-2040-sim` has counted it since 2026-12-24 (`macro/profit_shifting.py`).

**Four things to know about the lever:**
1. *One-way.* `max(0, -lever)` means a tax **rise** costs no GDP at all. A user testing an IS increase sees receipts and no damage.
2. *Internal ranking.* The employer-contribution lever is worth 0.22 per point costing 7.4 Md€, i.e. 0.91 per 1 % of GDP. The IS lever at 0.20 is therefore 2.6 times as powerful per euro. In Mésange the ratio is 2.83 / 1.73 = 1.6. At 0.10 it is 1.3.
3. *Speed.* The full effect arrives after 8 years. In Mésange only 62 % has arrived after 10 years (1.75 of 2.83). **Changed on 2026-12-24** (Patrick): the effect starts one year after the reform and is complete after 16 years, as in `budget_fr_sim_test`. After 10 years 60 % is there.
4. *Current law.* CVAE is already scheduled to reach zero in 2030 [F, Senate 2026, p. 32: "jusqu'à la suppression de la CVAE en 2030"]. If the baseline already contains that, the lever cannot count it again. Still to be checked.

The citation attached to the lever ("budget_fr_sim_test offre.sigma.is ; Devereux & Griffith") points to a parameter that no longer exists. The 0.20 dates from the first commit, with no derivation.

---

## 2. Checking the 0.04 derivation

Formula: 0.18 (capital share) x 0.5 (capital elasticity) x 0.43 % (change in the cost of capital per point) = 0.039.

**The 0.43 % is right for equity finance.** 0.01 x [1/(1-0.258) - 0.742/(1-0.258x0.742)] = 0.43 %. With 35 % debt at 4 % interest it falls to about 0.35 %, because interest is deductible (my calculation; the 35 % and 4 % are illustrative).

**The formula is incomplete for a small open economy.** The French elasticities it cites hold the firm's sales constant. But when capital gets cheaper, output rises, which calls for more capital again. With the world return on capital given:

> GDP effect = [a/(1-a)] x sigma x change in cost of capital, not a x sigma x change

With a = 0.314 (company capital share), the missing multiplier is 1/(1-0.314) = **1.46**. Chodorow-Reich, Zidar and Zwick use the same logic: "the general equilibrium long-run elasticity of capital to the user cost is −1/(1 − αK)" [F].

**It also omits labour supply.** Cheaper capital raises wages; `budget_fr_sim_test` has its own labour elasticity (0.25) but does not apply it to IS.

| Step (sigma = 0.5) | Equity | 35 % debt |
|---|---|---|
| Current formula | 0.039 | 0.032 |
| + output feedback (57 % of GDP in companies) | 0.056 | 0.046 |
| + labour supply (0.25) | 0.084 | 0.068 |
| + foreign investment (x1.25, HMRC ratio 0.81/0.64) | **0.105** | **0.086** |
| Same, sigma = 0.3 | 0.077 | 0.063 |
| Same, sigma = 1.0 | 0.175 | 0.143 |

**The capital elasticity (sigma).**
- Meta-analysis of 3,186 estimates, Gechert, Havranek, Irsova and Kolcunova [F, https://www.cnb.cz/export/sites/cnb/en/economic-research/.galleries/research_publications/cnb_wp/cnbwp_2019_08.pdf]: "After correcting for the bias, the mean reported elasticity shrinks to 0.5"; their preferred value is 0.3.
- Mésange uses 0.44 – 0.48 [F].
- Recent quasi-experiments find more. Lerche, AER 2025 [A/S]: a 7.6 % lower investment cost raises capital 17.7 %. That compares subsidised with other firms, so part is activity moving between firms.
- 0.5 is a fair central value.

**What moves real GDP, and what only moves declared profits**

| Channel | Real GDP? | In the 0.04? |
|---|---|---|
| Investment by existing firms | Yes | Yes, understated |
| Hours and jobs through wages | Yes | No |
| Location of plants (average effective rate) | Yes, but partly taken from neighbours | No |
| Innovation, productivity | Yes, very uncertain in size | No |
| Entrepreneurship | Yes, small; the 15 % SME rate already shields it | No |
| Profit shifting | No: receipts and measured GDP, not activity | Handled separately, correctly |
| Debt bias | Mainly financial stability, little GDP | No |

**The 0.15 cap is not justified by its source.** The repository attributes it to "Gemini review n° 4; Gechert & Heimberger (2022)". The figure is Gemini's own arithmetic. Gechert and Heimberger give no cap on the level of GDP. The cap never binds today (0.09 < 0.15), but it would cut off my high value, so it should be raised or removed.

---

## 3. What the literature estimates

Common units: % of GDP, long run. "Per French point" = per 1 % of GDP x 0.0846.

| Source | Finding | Per 1 % GDP of cut | Per French point | Read |
|---|---|---|---|---|
| Kennedy et al. 2024 (US tax records) | Net income gain 0.18 % of GDP for a 0.48 % of GDP cut; interval includes zero | 0.4 | **0.03** | F |
| OECD WP 1765 (2023), via the French Senate | +5 pts marginal effective rate -> investment -1.6 % | 0.4 | **0.03** | S |
| Chodorow-Reich, Zidar, Zwick 2024 (US) | +0.9 % GDP, whole business package; about 0.5 % for the rate cut alone | 1.0 | **0.08** | F |
| My corrected formula (section 2) | sigma 0.3 – 1.0, central 0.5 | 0.7 – 2.1 | **0.06 – 0.18** | – |
| HM Revenue & Customs 2013 (UK, 28 -> 20 %) | +0.64 %, or +0.81 % with foreign investment | 1.2 – 1.6 | **0.10 – 0.13** | F |
| German Council of Economic Experts 2025 (-5 pts) | +1.3 % GDP | 2.2 – 3.2 | **0.19 – 0.27** | F |
| Mésange, IS variant (France) | +2.83 % GDP for a 1 % GDP cut | 2.8 | **0.22 – 0.24** | F |

The median of these seven rows (using mid-points) is about 0.10.

**How the less obvious conversions were made**
- *Kennedy et al.*: 38 bn$ net gain = 0.18 % of GDP; mechanical cost 0.48 %; 0.18/0.48 = 0.4. The abstract's "$0.44 in additional output" per dollar is the same figure measured against the actual revenue loss.
- *OECD*: 1.6 %/5 = 0.32 % of capital per point of marginal effective rate; one statutory point moves that rate by about 0.39 point; x 0.18 x 1.46 = 0.03.
- *Chodorow-Reich et al.*: the rate cut gives 3.4 of the 5.9 % ten-year capital gain, so 0.58 x 0.9 = 0.52 % of GDP, for a cost of about one third of corporate tax, about 0.53 % of GDP. This split is mine, not theirs.
- *Germany*: 1.3 / 5 = 0.26 per German point. The cost is 0.59 % of GDP on the DIW table, or about 0.4 % from the Council's own 17.6 bn€.

**Key quotes**
- Chodorow-Reich et al. (https://par.nsf.gov/servlets/purl/10617571): "a long-run increase in GDP of roughly 0.9 percent"; "Cutting the tax rate is the most expensive provision in terms of cost per unit" of capital accumulated.
- Kennedy et al. (https://conference.nber.org/conf_papers/f193670/f193670.pdf): "a net increase in total welfare of $38 billion, or 0.18% of 2016 GDP"; "the confidence interval for welfare includes zero".
- HMRC (https://assets.publishing.service.gov.uk/media/5a7c1391ed915d210ade16dd/4069_CT_Dynamic_effects_paper_20130312_IW_v2.pdf): GDP "0.64 per cent higher than the baseline position after 20 years"; 46 % of the cost recovered, 58 % with foreign investment.
- German Council (https://www.sachverstaendigenrat-wirtschaft.de/fileadmin/dateiablage/gutachten/jg202526/JG202526_Chapter_4.pdf): "long-term increase in GDP amounts to 1.3 %". With an immediate cut the revenue shortfall is still "just under €6.5 billion after ten years".

### Studies pointing to larger effects
- **OECD tax ranking** (Johansson et al. 2008; Arnold et al. 2011). I read Arnold's 2008 paper and the authors' Kent version [F, https://www.kent.ac.uk/economics/repec/0925.pdf]. Moving 1 % of tax *revenue* from income taxes to consumption and property taxes raises GDP per head "by between a quarter of a percentage point and one percentage point". With French levies at about 43 % of GDP (my round figure), that is 0.6 – 2.3 per 1 % of GDP, or 0.05 – 0.20 per point. The corporate-only coefficient (-2.01) would give about 0.4 per point. But Baiardi et al. [A, https://econpapers.repec.org/RePEc:ces:ceswps:_6343] reproduce the result "but not when adopting more cautious estimates of the standard errors", and Xing 2012 [A/S] also finds it fragile. The *ranking* is widely accepted; the *numbers* are not robust.
- **Lee and Gordon 2005** [A/S]: a 10-point cut adds 1 to 2 points to *annual* growth. Over 20 years that is 2 – 4 % of GDP per point, 10 to 20 times the simulator's 0.20. France cut its rate by 8.3 points in 2017 – 2022; a growth boost of 0.8 – 1.7 points a year is not a plausible reading of what followed. Cross-country correlation, not causal.
- **Djankov et al. 2010** [A/S]: 10 points more effective tax lowers investment by about 2 points of GDP. One cross-section of 85 countries.
- **Mertens and Ravn 2013** [S]: 1 point off the average US corporate rate raises GDP per head by 0.4 %, then 0.6 % after a year. Short-run, large relative to cost, and contested on inference by Jentsch and Lunsford 2019 [A/S], with a published reply.
- **Cloyne, Martinez, Mumtaz, Surico 2024** [F, parts, https://qmul.ac.uk/sef/media/econ/research/workingpapers/2024/wp979.pdf]: the 0.5 % effect "persists throughout the ten year period", through innovation. Their model's permanent elasticity (1.84 to the share of profit kept) would imply about +2.5 % of GDP per French point, and about +36 % for the 2017 US cut. That cannot be used as a level estimate, but the innovation channel is a genuine reason why 0.10 could be low.
- **Akcigit et al. 2022** [A/S]: corporate tax lowers patenting; moves between states matter "but do not account for all of the effect".
- **Duarte and Moura, ECB WP 3309, 2026** [A]: Portuguese municipal surtax rises lead to "persistent declines in total factor productivity", with "no gains in neighboring output". New European evidence of real damage; no GDP figure in the abstract.

### Studies pointing to smaller effects
- **Gechert and Heimberger 2022** [F, working paper, https://www.boeckler.de/pdf/v_2021_10_30_heimberger.pdf]: 441 estimates, 42 studies. "we cannot reject the hypothesis of a zero effect" on growth. **This does not discriminate between 0.04 and 0.20**: spread over 20 years those are 0.002 and 0.01 points of growth a year, inside the study's own noise. It rules out Lee-and-Gordon-sized effects, not modest level effects. It also finds larger gains when public spending is held constant. I found no published rebuttal.
- **IMF World Economic Outlook, October 2026, ch. 3 annex** [T]: when one large economy cuts 3 points and others respond by 1.2, "Effects of CIT cuts are positive but small for major AEs (0.01 percent)". The extract does not say precisely what the 0.01 % measures, so I give it little weight.
- **Giroud and Rauh 2019** [A]: US activity responds to state tax with an elasticity of about -0.4, and about half is relocation between states.

### Incidence and investment studies (no GDP figure)
- Fuest, Peichl, Siegloch 2018 [A]: "workers bear about one-half of the total tax burden".
- Suárez Serrato and Zidar 2016 [A]: owners 40 %, workers 30 – 35 %, landowners 25 – 30 %. A 2023 comment by Malgouyres et al. puts owners nearer 25 % [A/S]; the authors' reply gives about 37 – 38 %.
- Link et al. 2024 [A]: after a German local tax rise, about 3 points more firms invest less than planned.
- Zwick and Mahon 2017 [A/S]: accelerated depreciation raised eligible investment 10 – 17 %. This is an investment allowance, which is stronger per euro than a rate cut.

### How far do these travel to France?
- *Towards a larger French effect*: France is smaller and more open than the US, so capital flows in more easily.
- *Towards a smaller one*: a lower starting rate (25 %, against 35 % before the US reform), the 15 % SME rate, the R&D credit, the 15 % global minimum tax, and neighbours who may respond (Devereux et al. 2008 [S]: 1 point abroad -> 0.67 point at home).
- *Publication bias* favours large effects in academic work. Official models have the opposite problem: they assume the mechanism instead of testing it.

---

## 4. French evidence

### IS
**Mésange** [F, CPO 2017, special report 6, table 20, https://www.ccomptes.fr/sites/default/files/EzPublish/20170112-rapport-particulier-6-ou-va-l-impot-societes.pdf]. A permanent cut of 1 point of GDP, "équivalente de 13 points du taux d'imposition":

| Years | 1 | 2 | 3 | 5 | 10 | Long run |
|---|---|---|---|---|---|---|
| GDP, % | 0.12 | 0.21 | 0.36 | 0.88 | 1.75 | **2.83** |

2.83/13 = 0.22 per point; at today's yield 2.83 x 0.0846 = 0.24.

This is the best support for 0.20, but it carries an official warning. CPO 2020 [F, https://www.vie-publique.fr/files/rapports/fichiers_joints/276755_rapports-particuliers%20n%C2%B01%20%C3%A0%20n%C2%B04.pdf]: "les résultats fournis par le modèle sur l'IS sont **sujets à caution** et ne sont par conséquent pa[s] publiés par la DGTrésor."

**Why Mésange is about five times the 0.04.** The change in the cost of capital per point is the same (about 0.43 %). The difference is how GDP responds: about 0.47 % per 1 % of capital cost in Mésange, 0.09 % in `budget_fr_sim_test`. Roughly half of Mésange's response comes from permanently lower unemployment, which depends on the wage equation chosen: "Ces résultats sont liés à la spécification des salaires choisie" [F, Insee G2010/03]. It also treats the tax as if it all fell on new investment, ignoring profits above the normal return.

**No causal evaluation of the 2017 – 2022 IS cut was found.** That is the biggest gap in the French evidence.

### Production taxes
- **DG Trésor (Mésange), in Dubief and Le Pape 2018** [F, https://www.ifrap.org/sites/default/files/documents/import/mission_fiscalite_de_production_rapport_final_1.pdf]: for 0.1 point of GDP, unfunded, long run: "+ 0,16 % du PIB pour l'assiette foncière", "+ 0,17 %" payroll, "+ 0,22 %" turnover and value added. That is 1.6 – 2.2 per 1 % of GDP, or **0.14 – 0.19 per 2.6 Md€**. After 10 years, 0.14 of the 0.22.
- **CAE note 53, Martin and Trannoy 2019** [F, https://www.cae-eco.fr/staticfiles/pdf/cae-note053.pdf]: for C3S, "une perte sèche ... de 10 à 20 % des recettes fiscales pour le seul aspect productivité". That is only 0.1 – 0.2 per 1 % of GDP: C3S is badly designed, yet its measured productivity cost is small.
- **Banque de France, Jousselin and Malgouyres 2021** [F, https://www.banque-france.fr/system/files/2023-01/bulletin-banque-de-france_238-4_taxe_professionnelle.pdf]: after the 2010 abolition of the taxe professionnelle, more exposed firms' sales rose about 1.1 % relative to less exposed ones, for a tax cut of roughly 0.5 point of value added. That ratio (about 2) compares firms with each other, so it includes market share taken from rivals. Capital and hours rose together: "une très faible élasticité de substitution entre capital et travail".
- **IPP, October 2025** [F, synthesis, https://www.ipp.eu/wp-content/uploads/2025/10/FS_ImpotsProductions-9.pdf]: on the 2021 cut, "peu de résultats empiriques clairs concernant les effets de la réforme sur l'activité et l'investissement". Covid makes this a weak test: absence of evidence, not evidence of zero.
- **OFCE, France Relance report 2024** [F, https://www.vie-publique.fr/files/rapport/pdf/292677.pdf]: multiplier of 0.76 over 2020 – 2025. Short-run, and the model cannot produce long-run supply gains by construction.

**IS and production taxes need separate parameters, even with the same central value.** Economists in the CAE tradition consider production taxes *worse* in design (they hit loss-making firms and cascade). Mésange gives them a slightly *smaller* long-run effect than IS (2.2 against 2.83). These roughly cancel. The evidence is weaker for production taxes, so the low bound is lower. Two further differences: about 20 % of a production-tax cut comes back as IS (CPO 2020, via the Senate [S]: 10 € less yields 2 € more IS), and land-based CFE should sit below C3S and CVAE.

---

## 5. What is the consensus against corporate tax about?

| Claim | Strength of consensus | What it implies for the parameter |
|---|---|---|
| Corporate tax is among the costliest taxes **per euro raised** | Strong | Compare across taxes per euro; says little about size per point |
| It **reduces investment** | Strong on direction, moderate on size | Rules out zero |
| **Workers bear part** (about a third to a half) | Moderate to strong | Supports a real effect; not a GDP number |
| It lowers the **level of GDP** | Moderate on direction, weak on size | 0.03 – 0.24 per point |
| It lowers the **growth rate** permanently | Weak, contested | Should not be used |
| Cuts **pay for themselves** | Consensus is *against*, at rates near 25 % | Argues against 0.20 as central |
| It causes **avoidance and debt bias** | Strong | Affects receipts, not this parameter |

**Can a tax be inefficient per euro and still have a small effect per point? Yes, here.** One IS point is only 0.085 % of GDP. At my central value each euro of cut raises GDP by about 1.2 €, a high cost for a tax. It still amounts to only 0.10 % of GDP per point, because the point is small. A large 5-point cut would be worth about 0.5 % of GDP.

So 0.04 is too low as a central value, and mainstream criticism of corporate tax does not rescue 0.20.

The self-financing estimates I read: 6 % by year ten (Chodorow-Reich et al.), 15 % (Kennedy et al.), 46 – 58 % (HMRC). My 52 % is already at the generous end; 103 % is beyond all of them.

---

## 6. Recommendation

| | Low | Central | High |
|---|---|---|---|
| **IS**, per point | 0.04 | **0.10** | 0.20 |
| IS, per 1 % of GDP | 0.5 | 1.2 | 2.4 |
| **Production taxes**, per 2.6 Md€ | 0.02 | **0.10** | 0.19 |
| Production taxes, per 1 % of GDP | 0.25 | 1.2 | 2.2 |

- **Low** rests on Kennedy et al. and the OECD for IS; on the IPP null result and the CAE productivity-only cost for production taxes.
- **High** rests on Mésange and the German Council.
- **Central** is supported by the corrected formula (0.09 – 0.105), HMRC (0.10 – 0.13) and Chodorow-Reich et al. (0.08). Anything from 0.08 to 0.13 would be equally defensible.
- **Consistency check**: the employer-contribution lever stands at 53 % of its Mésange value. The same discount on IS gives 0.13.

### Worked example, checkable by hand: a 2-point cut (5.2 Md€, 0.169 % of GDP)

| | sim today | bfs today | IS proposed | Production taxes: low / central / high |
|---|---|---|---|---|
| Value per point | 0.20 | 0.04 | 0.10 | 0.02 / 0.10 / 0.19 |
| x 2 points = GDP gain, % | 0.40 | 0.08 | 0.20 | 0.04 / 0.20 / 0.38 |
| x 3,075 Md€ = Md€ | 12.3 | 2.5 | 6.2 | 1.2 / 6.2 / 11.7 |
| x 0.436 = receipts, Md€ | 5.4 | 1.1 | 2.7 | 0.5 / 2.7 / 5.1 |
| / 5.2 Md€ = share recovered | 103 % | 21 % | 52 % | 10 % / 52 % / 98 % |
| Net annual cost, Md€ | -0.2 | 4.1 | 2.5 | 4.7 / 2.5 / 0.1 |

### Suggested changes, to be decided
1. Show the value as a visible, selectable assumption with this range.
2. Give the lever its own low/central/high. The generic 0.65 / 1 / 1.35 would give 0.065 – 0.135, too narrow for this uncertainty.
3. Split the lever, or let the user choose IS or production taxes.
4. Make tax rises cost GDP too.
5. Consider a slower ramp (15 – 20 years rather than 8). *Done on 2026-12-24: 16 years, range 7 to 20.*
6. In `budget_fr_sim_test`, add the 1.46 multiplier and the labour response, and raise or drop the 0.15 cap.

### What would change my mind
- *Up, towards 0.20*: a causal study of the 2017 – 2022 French cut showing a clear rise in investment; DG Trésor publishing and standing behind its IS result.
- *Down, towards 0.04*: such a study finding nothing; evidence that neighbours match French cuts; evidence that most French IS falls on above-normal profits.

### The strongest case against 0.10
**That it is too low.** The two official models built for economies like France, Mésange and the German Council's, independently give 0.19 – 0.27 per French-sized point. The evidence pulling me down is mostly American: a large economy with a different tax system, where a cut also pushes up interest rates. Innovation effects, which several good studies find, are missing from nearly every number in my table.

*Why I am not persuaded*: both models assume the full mechanism instead of estimating it; Mésange's result leans on its wage equation and the Treasury does not publish it, and it is unfunded and ignores neighbours' responses. But a reader who trusts structural models over US quasi-experiments could reasonably choose 0.15 – 0.20.

**That it is too high.** The best-identified study gives 0.03 with an interval including zero, and French evaluations find nothing clear.

---

## 7. Effect on the package

`paquet_complet_2040`, central band; the lever is a 2-point cut financed by spending. Balance and debt in % of GDP.

| Value per point | GDP gain 2040, % | Balance 2040 | Debt 2040 | Debt 2050 | Balance 2056 | Debt 2056 | Surplus after debt reaches zero, Md€ |
|---|---|---|---|---|---|---|---|
| 0.20 (today, = my high) | 6.21 | +3.48 | 60.4 | 7.8 | +4.61 | 0 | 377 |
| **0.10 (central)** | 6.01 | +3.38 | 61.4 | 9.6 | +4.54 | 0 | 370 |
| 0.04 (low) | 5.89 | +3.32 | 62.0 | 10.7 | +4.50 | 0 | 366 |
| 0 (no effect at all) | 5.81 | +3.28 | 62.4 | 11.4 | +4.47 | 0 | 364 |

The package stays solvent in every case. Even at zero, the corporate channel is worth 0.4 of 6.2 points of GDP.

Other presets, 0.20 -> 0.10 -> 0.04:
- `choc_offre_etat`: 2056 debt 147 -> 151 -> 154 %; insolvent in all cases.
- `paquet_complet_variante_chili`: 2056 debt 40.0 -> 42.5 -> 44.1 %; solvent in all cases.

Only the central band was run.

---

## 8. Not verified

- **Not opened**: OECD WP 1765 (figure taken from the French Senate report, https://www.senat.fr/fileadmin/cru-1787580710/Presse/Dossiers_de_presse/Rapport_MI_PO.pdf); Johansson et al. 2008; Lee and Gordon; Djankov et al.; Mertens and Ravn; Lerche; DG Trésor's own pages (blocked).
- **Abstract only**: Fuest et al., Suárez Serrato and Zidar, Giroud and Rauh, Akcigit et al., Zwick and Mahon, Link et al., Duarte and Moura, Baiardi et al.
- **IMF October 2026 chapter**: seen only through an automated text extract.
- **NiGEM (NIESR)**: its slides rank corporation tax as the most damaging for growth, but the values are in charts I could not read. I also saw a claim of -0.3 % of GDP per IS point for France in a search result, never found its source, and did not use it.
- **Searches that found nothing**: a causal study of the 2017 – 2022 French IS cut; a published rebuttal of Gechert and Heimberger. That is not proof that none exists.
- **Mésange 10-year GDP (1.75)**: the PDF table is misaligned when converted to text; the value is confirmed by the CPO 2020 report. The CPO 2017 text says GDP "+4,2", which appears to be the investment figure.
- **My own assumptions**: 57 % of GDP in companies, 35 % debt, 4 % interest, the split of the US package between rate cut and other measures, and 43 % for total French levies.
