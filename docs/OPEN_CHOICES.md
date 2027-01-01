# Choices left open

One page. These are choices, not errors: evidence does not settle them, and they move the results. Each line says what the model does today, what the other choice would change, and our advice.
Patrick decides; decisions taken are in [METHODOLOGIE](METHODOLOGIE.md) (table « Principaux choix »). State on 31 December 2026; figures for 2040, central case.

| | Today | What another choice would change | Advice |
|---|---|---|---|
| **1. The goal on the median** | +15 % against 2026 | The best mix gives +11.5 %. No mix within the range of the levers gives 15 | Keep 15 as an aim and say it is missed, or aim for 11. Do not stretch the levers further |
| **2. Do planned savings happen?** | All of them, in the central figures | Full package: debt stabilised in 64 % of draws if all happen, 38 % if half do, 16 % if none do (44 % when drawn at random) | Show the two side by side wherever a debt figure is quoted |
| **3. What cuts in public services cost people** | Nothing, in any figure of income. #87 shows the amount next to the median | In the best mix, 91 Md€ a year: about 2,900 € per household | Show it next to the median, without adding the two up: nobody knows what these services are worth to each household |
| **4. Schools with fewer pupils** | Spending on education keeps its share of GDP without reform | The Commission expects 0.5 point of GDP less by 2036. Full package: debt stabilised in 53 % of draws instead of 44 | Keep: the money is saved only if fewer teachers are paid, which is a decision |
| **5. Tax that comes back from lower employers' contributions** | Part of the cut comes back through jobs, pay and profits | None at all: debt 10 points higher in the best mix, 6 in the less extreme one | Set aside by Patrick on 31 December: leave as it is |
| **6. Growth without reform after 2034** | 1.05 % a year until 2056 | The workforce shrinks: the COR expects 0.8 then 0.3 %, our simulated households give 0.7 then 0.4. We take the COR's pension costs but not its growth. With it, the full package stabilises debt in 37 % of draws instead of 44 | Take the slower growth, in `budget_fr_sim_test` first: only then do growth and pension costs match |
| **7. The income tax cut** | Costs a fixed share of GDP | The tax grows faster than GDP when brackets follow prices: a cut of 10 % would cost about 13 % more in 2040 | Change it, in `budget_fr_sim_test` first |
| **8. Extra receipts from brackets that follow prices** | +0.04 point of GDP a year, whatever growth is | With reforms that raise pay, receipts would rise faster; with less growth, slower | Change it with number 7 |
| **9. Rises of the minimum wage above the law** | None | Governments have often decided some. Each would raise low pay, and the cost of the relief on employers' contributions | Keep: the path says what happens if nobody decides anything |
| **10. The older panel of 40,000 households** | Still in the code, used by no published result | Without it: a simpler code and faster tests | Remove it |
