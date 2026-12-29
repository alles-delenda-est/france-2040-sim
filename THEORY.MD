# THEORY — France 2040 simulator

*Why the model is built this way, and what we have learned. For the method, results and decisions, read
[docs/METHODOLOGIE.md](docs/METHODOLOGIE.md).*

## Problem thesis

France 2040 is a campaign Atlas. It shows what a package of reforms (tax, labour, housing, pensions,
public spending) does to France's public finances and households from 2026 to 2056. Its value depends on
one thing: **the comparison has to be honest**. A package looks good or bad only relative to a
reference path. That reference must not contain savings nobody has voted for, and every euro a measure
"saves" has to come from somewhere identifiable. The first version broke these rules: the reference
exploded, pensions were missing from the debt path, and the funded-pension transition was 35–100 times
too small.

## Operating theory

- **The reference path decides the headline.** A package is scored against "no new policy", by default
  the Commission's no-policy-change path to 2028, then ageing, other spending and fading fuel taxes. It is the same, year by year, as in
  `budget_fr_sim_test`. The government's plan is shown for comparison only. Every scenario is compared with a reference computed
  under the **same** assumptions (`reference_key`).
- **Interest is the amplifier, and lenders are the limit.** Deficit → debt → premium → higher rate on all refinanced debt. Above 250 % of
  GDP, or 14.5 % on new debt, the model stops and calls it a forced restructuring: around 2049 without reform, 2043 if markets panic. The
  useful question is therefore not "how much debt in 2056" but "does the crisis come, and when".
- **Two assumptions carry the flagship.** Its central result (about 94 % of GDP of debt in 2040, 72 % in 2056) rests on growth effects of the reforms
  (about 2.9 % of GDP in 2056, tax rises deducted) and assumed spending savings. It needs about 70 % of those savings in the central band. In
  the prudent band all of them are not enough (deficit of 4.2 % in 2056, limit 3 %). In the central band too, all of them are not enough without the growth effects (3.8 %). So the package
  fails if either one clearly disappoints.
- **The legal age follows life expectancy in every reform** (`docs/AGE_INDEXATION.md`), not without reform. It takes 5 points off the
  flagship's debt in 2056 and almost nothing in 2040.
- **AI is not part of the case.** AI gains are an option the reader can add, to the no-reform path and to the packages alike. They
  roughly halve the savings the flagship needs, which is why they must not be there by default.
- **Pensions are the swing factor.** The Chile switch diverts all contributions from 2027 while the State
  keeps paying legacy pensions. Added to Équinoxe 2025 and borrowed for, it stabilises debt in the central band, but more than 30 points
  of GDP higher than Équinoxe 2025 alone. It does not in the prudent band. It works only because levies take back 80 to 92 % of what goes into the funds.
- **How the switch is financed changes the macro, not just the label.** Borrowing defers the cost into
  the interest snowball. A tax pays as you go, but at rates never observed (about 45 VAT points or
  19 CSG points in 2027).
- **Who pays and how much are two different calculations.** Budget yields give *how much*;
  policyengine-fr gives *who pays*. The household table is only as good as the panel's top tail and its
  tax inputs. A revenue-neutral swap such as the land tax looks neutral only if *every* tax it abolishes
  is in the panel.
- **Copied numbers drift.** Two models of the same taxes disagreed on six standard reforms out of ten (five
  taxes) without anybody noticing, and on what happens without reform. Common values, the yearly path and the crisis rule are now read from
  `budget_fr_sim_test`. A test runs the same reforms and the same path in both, and finds the same
  results within rounding. A crisis year can still differ by one, probably because reforms are phased in over four years here.
- **Reduced forms are curve fits.** The pension module replays CapiModel's own flows and must be refitted
  whenever CapiModel changes.

## Strategy

1. Fix honesty problems before adding features. One concern per PR, reviewed by Patrick.
2. Catalogue every economic parameter with a source or an "assumption" flag. Where no source gives a
   value, show a central case **and** options the reader can compare. Patrick picks the central value.
3. Show sensitivity rather than hide it: very pessimistic case, interest rates and premium presets, financing options, AI
   and corporate-tax options, wage pass-through.
4. Keep the upstream models (CapiModel, policyengine-fr, budget_fr_sim_test) authoritative. Port their
   results; do not re-derive them.
5. Make documentation fail loudly. Tables and quoted parameter values are generated or tested, because
   hand-copied figures went out of date within five days.

## Key discoveries

- **A gross saving is not a saving.** Cutting a taxable pension also cuts income tax and CSG: 21 % of the
  saving on average, 32 % on high pensions. Booking it gross made the flagship pass the severe test. Ask of
  every euro saved: what does the State stop collecting?
- **A gross tax is not a tax either (2026-12-24).** VAT raises prices, and indexed pensions and benefits take back
  20 % of it a year later. The model knew this for the Chile switch but not for its own VAT lever: the same tax was
  worth more in one place than in the other. One rule per tax, applied wherever it is used. And what the State
  pays back is someone's income: the household table had left it out. A share also holds only on its own base:
  households pay 65 % of all VAT, but 76 % of a yield that already leaves out public bodies.
- **The first reference explosion came from interest** (rate 4.38 % on 3,620 Md€), not from policy. It
  still explodes today, but for a documented reason: r > g with an ageing drift and a debt premium.
- **A unit can hide a doubled saving (2026-12-25).** The health lever said "%" but was worth 6.0 Md€ for each 1 % of a 268 Md€ budget. Running
  the same package in `budget_fr_sim_test` exposed it. Corrected to 2.75, it costs the flagship its prudent-band result.
- **A tax can fade without any decision (2026-12-25).** Fuel and gas duties shrink as cars and heating go electric. The path without reform kept them
  constant as a share of GDP, which hid half a point of GDP by 2050. Counting it costs every scenario the same amount, yet it raises the share of its
  savings the flagship needs from 63 to 80 %.
- **An impossible number is a missing rule (2026-12-24).** The site showed a debt of 264 % of GDP in 2056, and would have shown 370 % once AI gains
  were taken out. Nobody lends at that level. CapiModel already had a rule for it; the three models now share it, and the site gives a year instead.
- **A comfortable result can rest on a default (2026-12-24).** The site said the flagship needed none of its savings in the central band. That came from
  AI gains counted by default and a slightly low interest rate. With both corrected it needs more than half.
- **Two models agree only if they use the euros of the same year (2026-12-24).** Shared yields in euros of 2025 were applied to the GDP of 2026: every reform
  weighed 3 % less here. Too small to see on one reform, plain once ten were compared.
- **The government plan contains about 3 points of GDP of unvoted effort.** Measuring a package against it
  would count that effort twice.
- **A reform must be charged only for what it changes (2026-12-24).** CapiModel looks at the pension system alone, so its deficit
  includes what the State already pays (56 Md€ in 2027). Our no-reform path pays it too: the Chile switch was charged twice. "It nets to
  zero inside general government" was true of the transfer, not of the gap it fills. Corrected, the switch stabilises debt in
  the central band, and the reason given for choosing Équinoxe 2025 on 18 December no longer holds as stated. First-year test: the switch costs
  the contributions that leave, no more. Calibrate only against GitHub `main`: a stale local copy had been used first.
- **The top 0.1 % "gain" was mostly a panel artefact.** Unrealistic pensions and rents hid taxes missing from the
  panel; two errors had cancelled out. Fixing one alone made the result worse.
- **Costings that depend on hourly pay need a full-time-equivalent distribution.** The minimum-wage lever
  was announced at 2.4 bn and really cost about 32 bn as first defined. It was redefined (about 2.1 bn).
- **AI capture is mostly an assumption.** The OECD gives France 72 % of the US gains (since 2026-12-25), but no source says
  how reforms raise that share. Employment protection has the best evidence, so it took over the weight of
  unemployment insurance, which has none.
- **A tax cannot be good for growth when cut and neutral when raised (2026-12-23).** The first growth
  coefficients were undocumented and one-sided: cuts raised GDP, VAT and CSG rises cost nothing, and the
  energy effect cited a paper on AI, already counted elsewhere. Sourced, two-sided values cut the reform
  growth of the flagship from 4.0 % to 2.6 % of GDP. Its conclusion holds.
- **An "intensity" hides what is being assumed (2026-12-24).** "Full intensity" of housing reform added 0.40 % to GDP. Put in
  homes, at the value now used, that would take about 500,000 more a year, on top of 320,000. A lever needs a unit someone can check.
- **Check a borrowed figure against its source's own code (2026-12-24).** Équinoxe 2025's 20.5 Md€ came from a CapiModel note, since corrected; CapiModel's
  code and the DREES pension distribution both give about 17.7. And a fitted module hides its inputs: the Chile switch had been
  fitted with the 20.5 inside, so the two have to move together.
- **Name a scenario for what it assumes.** The "prudent floor" removed every gain; once it also counted
  every cost, calling it prudent misled readers. It is now the very pessimistic case.
- **Calibrate a tax to its payers and brackets, not just its total (2026-12-22).** The panel's capital
  income was 4x too high (266 vs ~68 bn PFU base) yet concentrated only 14 % in the top 0.1 %; its IFI
  hit 2.2 bn with 78,000 payers instead of 186,000, so the top 0.1 % by income paid 62 % instead of
  ~23 %. Ranking deciles on Insee-concept disposable income (before property/wealth taxes) also kept
  asset-rich, cash-poor households out of D1.
- **Split real-estate and financial wealth (2026-12-23).** Keying land on `0.46 * wealth_eur` gave the
  top 0.1 % ~80 % real estate. A declining real-estate share (`s_re = 0.20 + 0.55 / (1 + W / 3 M€)` for
  owners) cuts top-0.1 % land from ~7.7 to ~3.2 M€ and reveals a mild regressive tilt at the very top,
  shows that abolishing the IFI outweighs the land tax for large property owners, and what the household
  table leaves out: company land (the rate is neutral for all owners together) and some income outside the PFU base.

## Open questions

- **Growth coefficients:** housing (0.08), energy (0.10) and immigration (0.20) are mostly assumptions, chosen by
  Patrick. Energy and immigration still have no checkable unit.
  policyengine-fr's labour-supply responses could check the labour-tax values.
- **AI:** should readers be able to vary the starting share (0.72)? Deferred, and less pressing now that AI gains are off by default.
- **Household table:** it counts the pensions lost to a later legal age but not the wages earned instead, and
  the panel has too many high pensions. Capital income, rents, IFI and wealth composition are now calibrated
  to DGFiP and Insee; top wages are set to Insee's concentration. It has too few pensioners (15.0 M against
  17.2), and the CSG on income outside the PFU base is missing. The main benefit expected from the minimum-wage reform,
  better pay progression, is not modelled.
- **Crises:** the thresholds are choices, and the model says nothing about what a restructuring would do to the economy. A crisis at
  today's debt level, for political reasons, is not modelled. Nor are the Commission's stress tests.
- **Final 2027 budget:** the path dates from before it was adopted. Update it once, in the shared file, with the Commission's spring forecast.
- Smaller items: lever-id validation; HLM sales ignored outside the Chile mode; sign of the age erosion
  below 64; Équinoxe 2025 split in Chile mode; tax leakage that rises with the rate.
