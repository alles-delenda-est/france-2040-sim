# France 2040 : méthodologie complète

*Version résumée : section « Méthode et principaux choix » de l'Atlas. Les tableaux de résultats, d'hypothèses et de décisions de ce document sont générés à partir des chiffres publiés ; un test échoue s'ils ne sont plus à jour.*

**Sommaire** : [1. La question](#1-la-question) · [2. Résultats](#2-résultats) · [3. Le calcul](#3-comment-le-calcul-fonctionne) · [4. Décisions](#4-registre-des-décisions) · [5. Ce que le lecteur peut faire varier](#5-ce-que-le-lecteur-peut-faire-varier) · [6. Hypothèses](#6-hypothèses-non-sourcées) · [7. Limites](#7-limites-à-connaître-avant-de-citer-un-chiffre) · [8. Questions ouvertes](#8-questions-ouvertes) · [9. Notes techniques](#9-notes-techniques)

## 1. La question

Que changerait chaque paquet de réformes aux comptes publics et aux ménages d'ici 2056, **par rapport à une France sans réforme** ?

Ce n'est pas une prévision. Les écarts entre paquets sont plus fiables que les niveaux, et les niveaux de 2040 plus fiables que ceux de 2056.

## 2. Résultats

Solde public / dette publique, en % du PIB. Transition des retraites financée par l'emprunt. Les gains de l'IA ne sont pas comptés, sauf dans la colonne qui le dit.

<!-- table:resultats -->
| Paquet | Central, 2040 | Central, 2056 | Central avec gains de l'IA, 2056 | Très pessimiste, 2056 | Dette stabilisée (central / très pessimiste) |
|---|---|---|---|---|---|
| Statu quo | −10,3 % / 169,8 % | restructurée en 2050 | restructurée en 2053 | restructurée en 2050 | non / non |
| Consolidation classique | −8,0 % / 153,8 % | restructurée en 2055 | −13,3 % / 214,2 % | restructurée en 2052 | non / non |
| Choc d'offre + Réforme de l'État | −6,4 % / 141,7 % | −13,5 % / 215,6 % | −8,1 % / 164,9 % | restructurée en 2053 | non / non |
| Paquet allégé | −3,3 % / 117,9 % | −4,3 % / 123,7 % | −2,2 % / 95,1 % | −17,1 % / 249,9 % | non / non |
| Paquet complet France 2040 | +0,1 % / 89,5 % | +1,1 % / 47,7 % | +3,0 % / 19,8 % | −6,3 % / 148,3 % | oui / non |
| Paquet complet — variante bascule chilienne | −1,8 % / 123,2 % | +1,0 % / 80,2 % | +3,0 % / 50,3 % | −14,0 % / 244,2 % | oui / non |
<!-- /table:resultats -->

- **Restructurée en 20XX** : cette année-là, le modèle suppose que les prêteurs s'arrêtent (voir 3.3). Il ne donne plus ni solde ni dette ensuite.
- **Central** : hypothèses centrales.
- **Très pessimiste** : aucun gain de l'IA, aucun gain de croissance grâce aux réformes, mais le coût des hausses de TVA, de CSG et d'impôt sur le revenu compté au plus haut, aucun bénéfice ramené en France par une baisse de l'impôt sur les sociétés, aucun dividende de plus après une baisse du prélèvement forfaitaire (PFU), et la moitié seulement des économies de dépenses supposées. Tout cela à la fois est peu probable : c'est un test, pas une prévision prudente. Pour des hypothèses prudentes, voir la bande « prudent » de l'Atlas.
- **Dette stabilisée** : déficit d'au plus 3 % du PIB en 2056, et dette de 2056 au plus 0,5 point au-dessus de celle de 2051. Ce n'est pas un test de soutenabilité à long terme.

### Quand les prêteurs s'arrêteraient

Année de restructuration forcée de la dette, puis année si les marchés paniquent. « Non » : pas d'ici 2056.

<!-- table:restructuration -->
| Paquet | Prudent | Central | Ambitieux | Très pessimiste | Très pessimiste sans économies |
|---|---|---|---|---|---|
| Statu quo | 2050 / 2044 | 2050 / 2044 | 2050 / 2044 | 2050 / 2044 | 2050 / 2044 |
| Consolidation classique | 2054 / 2047 | 2055 / 2048 | 2055 / 2048 | 2052 / 2045 | 2051 / 2044 |
| Choc d'offre + Réforme de l'État | non / 2050 | non / 2052 | non | 2053 / 2046 | 2051 / 2044 |
| Paquet allégé | non | non | non | non / 2049 | 2052 / 2045 |
| Paquet complet France 2040 | non | non | non | non | non / 2051 |
| Paquet complet — variante bascule chilienne | non | non | non | non / 2043 | 2049 / 2039 |
<!-- /table:restructuration -->

*Très pessimiste sans économies : le scénario très pessimiste, avec zéro économie de dépenses supposée.*

Ce qu'il faut en retenir :
- **Dans ce modèle, avec des seuils que nous avons choisis, la dette sans réforme serait restructurée vers 2050, ou 2044 si les marchés paniquent.**
- **Si toutes les économies supposées se réalisent et sans récession, le paquet complet stabilise la dette dans les trois bandes.** En bande prudente, le déficit de 2056 est de 0,9 % du PIB et la dette de 77 %. Il a besoin d'une partie des économies de dépenses supposées : environ 30 % en bande centrale, 66 % en bande prudente, aucune en bande ambitieuse. Avec 60 %, valeur centrale de notre étude d'incertitude, la bande prudente échoue de peu (déficit de 3,3 %).
- **Dans le scénario très pessimiste, il ne la stabilise pas** (déficit de 6,2 % du PIB en 2056), sauf si au moins 86 % des économies supposées se réalisent, alors que ce scénario n'en compte que la moitié.
- **Ce résultat est plus favorable que celui publié jusqu'au 31 décembre 2026, et il faut savoir pourquoi.** La dette du paquet complet en 2056 passe de 72 à 46 % du PIB. Les trois quarts environ viennent de la règle des seuils (3.1) : l'impôt sur le revenu grossit sans que personne ne le décide, avec ou sans réforme. Le reste vient des impôts rendus par les ménages. Si un gouvernement relevait le barème avec les salaires, l'essentiel de ce gain disparaîtrait.
- **La consolidation classique et le choc d'offre ne la stabilisent dans aucune bande.** Sans les gains de l'IA et sans panique des marchés, la consolidation classique retarde la crise de quelques années (2055 en bande centrale) et le choc d'offre la repousse après 2056, mais la dette y monte toujours.
- **Le paquet allégé** (choisi le 30 décembre 2026) ne touche ni à la santé ni à l'éducation, et ne relève ni la TVA ni la CSG. Il évite la crise dans les trois bandes, mais ne stabilise la dette qu'en bande ambitieuse : environ 118 % du PIB en 2040, puis 125 % en 2056. Quand tout varie ensemble, la dette est de 132 % en 2040 au milieu des tirages, et stabilisée en 2056 dans 12 cas sur 100. Dans le scénario très pessimiste, elle est restructurée en 2056. Le calcul par ménage et les variantes : [GOALS](GOALS.md).
- **La bascule chilienne**, ajoutée à Équinoxe 2025 et financée par l'emprunt, stabilise aussi la dette, mais à un niveau plus élevé : en bande centrale, 34 points de PIB de plus en 2040, 32 en 2056. Le déficit atteint environ 15 % du PIB la première année, et, de 2031 à 2051, l'État reprend chaque année l'équivalent de 80 à 92 % des cotisations versées sur les comptes individuels.
- **Ce résultat de la bascule est fragile.** En bande prudente, la dette n'est stabilisée que si 78 % des économies supposées se réalisent. Quand tout varie ensemble, elle finit restructurée dans deux cas sur dix, contre un sur vingt sans la bascule. Le calcul suppose aussi que l'emploi monte à 75,9 % comme dans CapiModel.

- **L'âge de la retraite compte dans ces résultats.** Dans toutes les réformes, il suit maintenant l'espérance de vie après la génération 1969 (voir 3.5). Avec un âge fixe, la dette du paquet complet serait de 50 % du PIB en 2056 au lieu de 46 %, et il faudrait réaliser 38 % des économies au lieu de 30 %.

*(Seuils recalculés le 31 décembre 2026 : règle des seuils d'impôt, et impôts rendus par les ménages.)*

- **Ces conditions comptent.** Quand on fait varier ensemble la croissance, les taux, les récessions et la part des économies réalisées, la dette du paquet complet n'est stabilisée en 2056 que dans quatre cas sur dix environ. Elle l'est dans six cas sur dix en 2040 : la hausse des dépenses de santé et des autres dépenses défait ensuite une partie de l'effort. Sans réforme, elle ne l'est presque jamais. Ces chances ne sont pas des probabilités réelles : voir [UNCERTAINTY](UNCERTAINTY.md).

### Les ménages reliés aux comptes (27 décembre 2026)

L'Atlas a une section, « Les ménages jusqu'en 2056 ». Des ménages simulés vieillissent d'année en année. Les emplois et les salaires que donnent les comptes leur sont distribués, la loi leur est appliquée, et les impôts trouvés reviennent dans les comptes. Depuis le 31 décembre, tous les chiffres de dette et de déficit de ce document en tiennent compte. Méthode, résultats et corrections après relecture : [DYNAMIC](DYNAMIC.md).

Trois points à garder en tête :
- La comparaison se fait avec une France sans réforme dont la dette devrait être restructurée. Cette France ne peut pas durer. Un effort ordonné, sans aucune réforme de croissance, coûterait aussi : l'Atlas le montre à côté.
- Avec le paquet complet, 92 % des habitants perdent plus de 1 % de niveau de vie en 2040 par rapport à cette France-là. Le niveau de vie médian baisse d'environ 4 % d'ici 2030 et ne retrouve celui de 2026 qu'entre 2035 et 2040 (6 à 7 % de plus sans réforme, ou 9 % si les seuils et les aides suivaient les salaires ; d'un tirage de la population à l'autre, ces chiffres varient ensemble d'environ un point). Les 0,1 % les plus aisés gagnent environ 3 %, avec un écart d'un point selon le calage de la population.
- La baisse des services publics n'est pas dans ces revenus. L'Atlas en donne le montant.

### Effet sur les ménages (paquet complet, bande centrale, 2040)

Variation du niveau de vie en 2040 par rapport à l'absence de réforme, par dixième de la population, en % du niveau de vie sans réforme. Les colonnes suivantes s'additionnent pour donner le total.

<!-- table:menages -->
| Groupe | Niveau de vie | Impôts et TVA | Pensions et âge légal | Autres prestations | Salaires, emplois, revenus du patrimoine |
|---|---|---|---|---|---|
| 1er dixième (le plus modeste) | −3,5 % | −3,5 % | +0,2 % | −0,8 % | +0,7 % |
| 2e dixième | −3,6 % | −3,4 % | −0,2 % | −0,5 % | +0,4 % |
| 3e dixième | −4,4 % | −4,0 % | −0,5 % | −0,4 % | +0,5 % |
| 4e dixième | −4,4 % | −4,0 % | −0,6 % | −0,4 % | +0,5 % |
| 5e dixième | −4,7 % | −4,1 % | −0,7 % | −0,4 % | +0,5 % |
| 6e dixième | −5,1 % | −4,2 % | −1,1 % | −0,4 % | +0,5 % |
| 7e dixième | −5,2 % | −4,2 % | −1,3 % | −0,3 % | +0,5 % |
| 8e dixième | −4,8 % | −4,0 % | −1,3 % | −0,1 % | +0,6 % |
| 9e dixième | −4,4 % | −3,8 % | −1,1 % | −0,1 % | +0,6 % |
| 10e dixième (le plus aisé) | −2,5 % | −2,6 % | −0,7 % | 0,0 % | +0,8 % |
| 1 % les plus aisés | +0,7 % | 0,0 % | −0,4 % | 0,0 % | +1,1 % |
| 0,1 % les plus aisés | +4,1 % | +3,0 % | −0,2 % | 0,0 % | +1,4 % |
<!-- /table:menages -->

Moyenne de quatre tirages. La TVA est comptée pour les consommateurs, avec la hausse des pensions et des prestations qui suit les prix. Les salaires gagnés en travaillant plus longtemps sont comptés. Les 0,1 % les plus aisés représentent environ 65 000 personnes : leur résultat est le moins sûr.

Jusqu'au 29 décembre 2026, ce tableau venait d'un autre calcul, sur un panel de 40 000 ménages figé en 2025 : il ne comptait ni les emplois créés ni les aides au logement. Ce calcul n'est plus publié.

## 3. Comment le calcul fonctionne

### 3.1 La trajectoire sans réforme

Elle est la même, année par année, que dans notre autre simulateur, [`budget_fr_sim_test`](https://github.com/alles-delenda-est/budget_fr_sim_test) (décision du 24 décembre 2026). Déficit de 5,5 % du PIB en 2026, 5,4 % en 2027 et 5,7 % en 2028, d'après la Commission européenne à politique inchangée. Ensuite, le solde hors intérêts évolue avec le coût du vieillissement, d'après le Conseil d'orientation des retraites et la Commission, et avec les autres dépenses, qui montent de 0,03 point de PIB par an. Les recettes montent de 0,04 point par an à partir de 2029, car la loi relève le barème de l'impôt sur le revenu et la plupart des seuils avec les prix, et non avec les salaires (fourchette 0 à 0,07 ; [DYNAMIC](DYNAMIC.md)). Le solde baisse aussi parce que les taxes sur les carburants et le gaz rapportent de moins en moins, à mesure que les voitures et le chauffage passent à l'électricité : 0,3 point de PIB en 2040, 0,5 en 2050. À partir de 2028, la croissance réelle est de 1,05 % par an et l'inflation de 1,85 %. Détail : [REFERENCE_PATH](REFERENCE_PATH.md) et [DECISION_NO_REFORM_PATH](DECISION_NO_REFORM_PATH.md).

La prévision de la Commission pour 2027 compte déjà des mesures du projet de budget, pour environ 0,8 % du PIB. Elle date d'avant l'adoption du budget.

Chaque paquet est comparé à une trajectoire calculée avec **les mêmes hypothèses** : bande, IA, taux d'intérêt et prime de risque.

### 3.2 Les 28 leviers et leurs trois niveaux de preuve

| Niveau | Ce que c'est | Exemple |
|---|---|---|
| **T1**, chiffrage statutaire | Un rendement par unité, tiré de sources publiques, multiplié par la taille de la réforme | 1 point de TVA = 7,5 Md€ |
| **T2**, canal macroéconomique | Un effet sur la croissance ou l'emploi | Âge légal, logement, énergie, concurrence, emploi des jeunes |
| **T3**, économies supposées | Une trajectoire de dépenses fixée par hypothèse, sans modèle | Administration, santé |

Les réformes commencent en 2027. Elles atteignent leur plein effet en 4 ans pour les impôts, 6 ans pour les économies de dépenses, 8 ans pour la croissance (16 ans pour l'impôt sur les sociétés) et 10 ans pour Équinoxe 2025. Chaque baisse d'impôt indique son financement : dette, TVA, CSG, taxe sur le sol ou économies de dépenses.

**La TVA et la CSG sont comptées nettes, partout où elles servent.** Une hausse de TVA perd 3 % de son rendement en fraude. Elle fait aussi monter les prix : l'année suivante, les pensions et prestations indexées reprennent 20 % du rendement (l'Institut des politiques publiques trouve 21 % ; nous retenons une fourchette de 15 à 25 %). Un point de TVA rapporte donc environ 5,8 Md€, et non 7,5. Une hausse de CSG perd 0,3 % en optimisation fiscale ; le travail en moins est déjà compté dans la croissance. Quand la TVA ou la CSG finance une autre mesure, son taux est fixé pour en couvrir tout le coût après ces pertes. Détail : [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md).

**L'impôt sur les sociétés est compté net, lui aussi.** Une hausse perd 20 à 24 % de son rendement, car des entreprises déclarent leurs bénéfices à l'étranger. Une baisse en ramène l'équivalent de 8 à 10 % de son coût. Exemple : 5 points de plus rapportent 9,9 Md€ et non 13,0 ; 5 points de moins coûtent 12,0 Md€ et non 13,0. L'effet sur l'investissement s'ajoute. Détail : [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md).

**Le prélèvement forfaitaire sur le capital (PFU) aussi.** Une hausse perd 35 % de son rendement, car moins de dividendes sont versés. Une baisse coûte 17,5 % de moins que son montant brut. Exemple : 5 points de plus rapportent 1,46 Md€ et non 2,25 ; 5 points de moins coûtent 1,86 Md€ et non 2,25. Aucun paquet publié n'utilise ce levier.

### 3.3 Les comptes publics

Chaque année, de 2026 à 2056 :
1. **Demande.** Réduire le déficit de 1 € fait d'abord baisser l'activité de 0,45 €. L'effet s'estompe ensuite de 30 % par an.
2. **Offre.** Les réformes changent durablement le PIB (3.4). Les gains de l'IA s'ajoutent si le lecteur le demande.
3. **Recettes.** 1 € de PIB en plus améliore le solde de 0,44 € s'il vient de l'offre, et de 0,60 € s'il vient de la demande.
4. **Intérêts.** Les nouveaux emprunts coûtent 4,0 %, plus une prime de 0,03 point par point de dette au-dessus de 119 % du PIB. La prime n'est jamais négative, et le taux total s'arrête à 15 %. Une réforme crédible paie une prime trois fois plus faible, tant que la dette ne monte pas. La dette ancienne se renouvelle en 8,45 ans en moyenne.
5. **Crise.** Si les marchés paniquent, la prime monte de 0,25 point par point de dette au-dessus de 150 % du PIB. Dans tous les cas, le modèle suppose une restructuration forcée quand la dette dépasse 250 % du PIB, ou quand les nouveaux emprunts coûtent 14,5 %. Ces seuils sont des choix, pas des estimations. Ils sont communs avec notre autre simulateur et CapiModel. Détail : [RISK_PREMIUM](RISK_PREMIUM.md).

La dette ne descend jamais sous zéro : l'excédent restant est affiché à part.

### 3.4 La croissance

Effet sur le PIB en 2040, en %, bande centrale :

<!-- table:croissance -->
| Paquet | Réformes | TVA, CSG et impôt sur le revenu | Emplois liés aux impôts sur le travail | En option : gains de l'IA |
|---|---|---|---|---|
| Statu quo | 0,00 | 0,00 | 0,00 | +2,09 |
| Consolidation classique | +0,18 | −0,35 | −0,08 | +2,09 |
| Choc d'offre + Réforme de l'État | +1,41 | −0,01 | +0,36 | +2,29 |
| Paquet allégé | +3,53 | +0,38 | +0,60 | +2,28 |
| Paquet complet France 2040 | +3,07 | −0,91 | +0,18 | +2,37 |
| Paquet complet — variante bascule chilienne | +3,07 | −0,91 | +0,18 | +2,37 |
<!-- /table:croissance -->

- **Réformes.** Chaque levier a un effet bas, central et haut, atteint en 8 ans (16 ans pour l'impôt sur les sociétés, car l'investissement réagit lentement). Une hausse de TVA, de CSG, d'impôt sur le revenu, de cotisations ou d'impôt sur les sociétés coûte autant de croissance qu'une baisse en rapporte, y compris quand la TVA ou la CSG finance une autre mesure. La taxe sur le sol fait exception (section 7). Les impôts sur le travail (cotisations, CSG, impôt sur le revenu) ont un second effet, sur le nombre d'emplois : un point de coin fiscal en plus élève durablement le chômage de 0,28 point (OCDE, 2006). Chaque emploi créé fait aussi économiser des allocations chômage. La bande prudente retient les gains bas et les coûts hauts ; la bande ambitieuse, l'inverse. Détail et calculs : [GROWTH_EFFECTS](GROWTH_EFFECTS.md).
- **IA (en option).** Ces gains sont très incertains : par défaut, ils ne sont comptés ni sans réforme ni avec les paquets. L'Atlas peut les ajouter des deux côtés. Ils suivent une courbe en S, terminée vers 2044. La France en capte 72 % sans réforme (62 à 82 %) : c'est le rapport entre ses gains et ceux des États-Unis, calculé à partir d'un graphique de l'OCDE. Les réformes de l'énergie et des permis, et de la protection de l'emploi, relèvent cette part. Aucune source ne chiffre l'effet de ces réformes : l'Atlas montre trois options. Détail : [AI_CAPTURE](AI_CAPTURE.md).

<!-- table:effets-croissance -->
| Réforme | Unité | Bas | Central | Haut | Statut |
|---|---|---|---|---|---|
| Cotisations patronales | % du PIB par point | 0,11 | 0,18 | 0,29 | sourcé |
| CSG | % du PIB par point | 0,2 | 0,34 | 0,54 | sourcé |
| TVA, taux normal | % du PIB par point | 0,07 | 0,12 | 0,19 | sourcé |
| Barème de l'impôt sur le revenu | % du PIB par % du barème | 0,015 | 0,038 | 0,069 | sourcé |
| Impôt sur les sociétés et de production | % du PIB par point (2,6 Md€) | 0,04 | 0,1 | 0,2 | sourcé |
| Cotisations patronales (emplois) | % du PIB par point | 0,06 | 0,12 | 0,25 | sourcé |
| CSG (emplois) | % du PIB par point | 0,08 | 0,16 | 0,32 | sourcé |
| TVA, taux normal (emplois) | % du PIB par point | 0 | 0 | 0,08 | hypothèse |
| Barème de l'impôt sur le revenu (emplois) | % du PIB par % du barème | 0,006 | 0,012 | 0,024 | sourcé |
| Assurance chômage | % du PIB par % de générosité | 0,017 | 0,032 | 0,049 | sourcé |
| Âge légal | % du PIB par année | 0,3 | 0,5 | 0,7 | sourcé |
| Effet d'offre durable de la refonte RGDU (intensité 1) | % du PIB | 0,03 | 0,1 | 0,2 | hypothèse |
| 100 000 logements de plus par an (intensité 1) | % du PIB | 0,05 | 0,08 | 0,6 | hypothèse |
| Énergie et permis industriels, hors IA (intensité 1) | % du PIB | 0 | 0,1 | 0,3 | hypothèse |
| Concurrence dans les services (intensité 1) | % du PIB | 0,2 | 0,5 | 1,3 | hypothèse |
| Effet sur le PIB en 2040 : emploi des moins de 25 ans (intensité 1) | % du PIB | 0 | 0,4 | 1 | hypothèse |
| Immigration plus qualifiée (intensité 1) | % du PIB | 0 | 0,2 | 0,45 | hypothèse |
<!-- /table:effets-croissance -->

*En % du PIB, pour une baisse d'impôt, une hausse de l'âge légal ou une réforme à pleine intensité. Une hausse de ces impôts a l'effet inverse.*

### 3.5 Les retraites

- **Équinoxe 2025** (paquet complet et variante) : économies sur les pensions les plus élevées, 17,7 Md€ bruts par an à terme (taux de CapiModel, appliqués à la distribution des pensions de la DREES), soit 12,0 Md€ après les impôts perdus, et suppression de l'abattement fiscal de 10 %. Cette suppression rapporte encore 1,9 Md€ : la loi de finances pour 2027 plafonne déjà l'abattement à 1 000 € par foyer.
- **Bascule chilienne** (variante, en plus d'Équinoxe 2025) : toutes les cotisations vont sur des comptes individuels dès 2027, tandis que l'État continue de payer les pensions déjà acquises. Le calcul reproduit les flux de CapiModel. Détail : [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) et [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md).

- **L'âge légal suit l'espérance de vie, dans toutes les réformes.** L'âge du paquet (64 ans s'il n'en fixe pas) vaut pour les personnes nées en 1969. Ensuite, quand l'espérance de vie à 60 ans gagne un an, il recule de huit mois. Avec le paquet complet : 66,5 ans, puis 66,7 en 2040 et 67,7 en 2056. Sans réforme, la loi actuelle s'arrête à 64 ans. L'Atlas permet de fixer l'âge. Le recul pèse davantage sur les plus modestes, dont la retraite est plus courte d'environ cinq ans. Détail : [AGE_INDEXATION](AGE_INDEXATION.md).

### 3.6 La taxe sur le sol

Deux usages distincts :
- **Remplacement à rendement égal** de la taxe foncière, des droits de mutation, de la taxe sur les résidences secondaires, de l'IFI, et de l'impôt et des prélèvements sociaux sur les loyers et les plus-values immobilières. L'effet sur le budget est supposé nul. L'argent des impôts supprimés reste aux propriétaires, et 80 % de sa valeur revient dans les prix : surtout celui du sol, et un peu celui des bâtiments pour la taxe foncière ([LAND_PRICES](LAND_PRICES.md)).
- **Taxe supplémentaire** qui finance les baisses de cotisations. Elle fait baisser la valeur du sol, donc sa propre base : le modèle résout ce cercle exactement. Elle ne peut pas dépasser 92 % de la rente foncière.

### 3.7 Les allègements de cotisations autour du SMIC

L'allègement devient linéaire et s'arrête à 2,5 SMIC au lieu de 3, avec un taux au SMIC réduit de 4,05 points. But : qu'une hausse de salaire coûte moins cher à l'employeur. Le coût, environ 2,1 Md€ par an, est calculé sur la distribution des salaires en équivalent temps plein de l'Insee. L'effet sur le PIB (+0,10 %) vient du scénario central de Bozio et Wasmer (2024) ; son ampleur est incertaine.

### 3.8 Les ménages

Les ménages de l'Atlas forment une population simulée de 10 500 ménages, tirés du recensement et d'enquêtes de l'Insee ([HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md)). Ils naissent, travaillent, se séparent, prennent leur retraite et meurent jusqu'en 2056. `policyengine-fr` calcule leurs impôts et prestations avec la législation 2025.

**Les ménages et les comptes publics sont reliés** ([DYNAMIC](DYNAMIC.md)). Les emplois et les salaires que donnent les comptes sont distribués aux ménages, et les impôts trouvés reviennent dans les comptes. Les rendements unitaires (3.2) sont donc corrigés chaque année par ce que donnent les ménages. Ce retour est mesuré sans gains de l'IA et repris tel quel quand on les compte.

Lancées en 2015, les mêmes règles ont été comparées à la France de 2023 : ce qu'elles auraient bien ou mal prévu est dans [BACKTEST](BACKTEST.md).
Un second essai part de 2006 et va jusqu'à 2015, des années qui n'ont pas servi à corriger les règles. Les critères de réussite étaient écrits avant le calcul. L'essai est réussi de peu : le vieillissement et le nombre de retraités sont bien reproduits ; le modèle compte en revanche 9 % de personnes seules de trop, trop de familles monoparentales et trop peu de propriétaires, défauts corrigés depuis pour l'essentiel ([BLIND_TEST](BLIND_TEST.md)).

### 3.9 Hypothèses communes avec l'autre simulateur

Le simulateur budgétaire `budget_fr_sim_test` porte sur les mêmes impôts. Il est la source des hypothèses communes : trajectoire sans réforme, rendement de chaque impôt, effets sur la croissance et l'emploi, passage du PIB au budget, durée de la dette, prime de risque et règle de crise. Ce dépôt lit son fichier `economic-assumptions.json` à une version fixée, et ne recopie plus ces valeurs à la main. Les rendements y sont en euros de 2025 ; ils sont relevés de 2,9 %, comme le PIB, pour être appliqués à 2026.

**Les deux modèles donnent le même résultat pour les dix réformes types.** Résultats en 2056, une fois les réformes entièrement en place, sous la forme budget_fr_sim_test / France 2040. « Oui » signalerait un écart de plus de 0,03 (en % pour le PIB, en points de PIB pour le solde).

<!-- table:comparaison-moteurs -->
| Réforme | PIB (%) | Solde primaire (points de PIB) | Écart |
|---|---|---|---|
| TVA, taux normal : +1 point | −0,12 / −0,12 | +0,14 / +0,14 | non |
| CSG : +1 point | −0,49 / −0,50 | +0,29 / +0,31 | non |
| Impôt sur le revenu : +10 % | −0,49 / −0,50 | +0,05 / +0,05 | non |
| Impôt sur les sociétés : −5 points | +0,50 / +0,50 | −0,16 / −0,16 | non |
| Impôt sur les sociétés : +5 points | −0,50 / −0,50 | +0,09 / +0,09 | non |
| Cotisations patronales : −1 point | +0,31 / +0,30 | −0,08 / −0,09 | non |
| Assurance chômage : −10 % | +0,32 / +0,32 | +0,25 / +0,25 | non |
| Âge légal : +1 an | +0,50 / +0,50 | +0,37 / +0,37 | non |
| Âge légal : −1 an | −0,50 / −0,50 | −0,34 / −0,34 | non |
| Pensions : 1 point d'indexation en moins, une fois | 0,00 / 0,00 | +0,11 / +0,11 | non |
<!-- /table:comparaison-moteurs -->

Un test échoue si un nouvel écart apparaît.

La trajectoire sans réforme est la même (en % du PIB). En 2050, la dette est restructurée dans les deux modèles. Pour une réforme, l'année de crise peut différer d'un an : une des dix réformes types est dans ce cas, si les marchés paniquent.

<!-- table:comparaison-trajectoires -->
| Sans réforme | Dette, budget_fr_sim_test | Dette, France 2040 | Solde, budget_fr_sim_test | Solde, France 2040 |
|---|---|---|---|---|
| 2027 | 119,8 | 119,8 | −5,4 | −5,4 |
| 2031 | 130,4 | 130,4 | −6,6 | −6,6 |
| 2036 | 149,2 | 149,2 | −8,4 | −8,4 |
| 2040 | 169,8 | 169,8 | −10,3 | −10,3 |
| 2050 | 258,0 | 258,0 | −19,5 | −19,5 |
<!-- /table:comparaison-trajectoires -->

## 4. Registre des décisions

<!-- table:decisions -->
| Date | Sujet | Choix | Pourquoi | Détail |
|---|---|---|---|---|
| 2026-12-17 | **Trajectoire sans réforme** | Prévision de la Commission européenne à politique inchangée. Le plan du gouvernement n'est montré qu'en comparaison. (Complété le 24 décembre : voir plus bas.) | Aucune économie non votée n'est comptée. Les objectifs pluriannuels officiels ont été manqués à répétition. | [REFERENCE_PATH](REFERENCE_PATH.md) |
| 2026-12-17 | **Économies de dépenses supposées (T3)** | Comptées à 50 % dans le scénario très pessimiste, et à 0 % dans une variante affichée à côté. | Aucun modèle ne les justifie : ce sont des hypothèses. | ce document |
| 2026-12-17 | **Stabilisation de la dette** | C'est un résultat affiché, jamais une condition imposée au modèle. | La première version supposait que le paquet complet était viable, au lieu de le vérifier. | [REVIEW_2026-12-17](REVIEW_2026-12-17.md) |
| 2026-12-17 | **Abattement de 10 % sur les pensions** | Supprimé dans le paquet complet : 5 Md€ par an, selon le chiffrage officiel, dont 3,7 comptés ici depuis le 24 décembre. (Revu le 1er janvier 2027 : voir plus bas.) | C'est le volet fiscal de la réforme Équinoxe 2025. Les 1,3 Md€ restants sont déjà dans la trajectoire sans réforme : le projet de budget 2027 plafonnait cet abattement. | ce document |
| 2026-12-17 | **Financement de la transition vers la capitalisation** | Emprunt par défaut. Pour la variante chilienne, le lecteur peut choisir une hausse de TVA, la fin des taux réduits (ajoutée le 18 décembre) ou une hausse de CSG. | Une hausse d'impôt évite la dette de transition, mais à des taux jamais observés : environ 45 points de TVA la première année. La fin des taux réduits ne suffit pas, le reste est emprunté. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-18 | **Retraites du paquet complet** | Réforme Équinoxe 2025 seule. La bascule « à la chilienne », qui s'y ajoute, devient une variante de comparaison. | Une fois corrigé un double compte dans CapiModel, la dette de transition chilienne n'est pas remboursée d'ici 2075. Elle ajoute environ 40 points de PIB de dette en 2040. (Ce calcul a été corrigé le 24 décembre : voir plus bas.) | [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) |
| 2026-12-18 | **Prime de risque sur la dette** | 0,03 point d'intérêt par point de dette, active par défaut. Options affichées : 0, 0,02 et 0,06. (Seuil de départ et taux maximal fixés le 24 décembre : voir plus bas.) | Valeur centrale de l'étude de la Commission. Aucune source ne justifie l'ancien plafond de 4 points. | [RISK_PREMIUM](RISK_PREMIUM.md) |
| 2026-12-18 | **Taux d'intérêt de base** | 3,75 % sur les nouveaux emprunts (3,5 % auparavant). (Relevé à 4,0 % le 24 décembre : voir plus bas.) | Taux moyen des émissions 2026 de l'Agence France Trésor : 3,71 %. Reproduit la charge d'intérêts 2027 du budget (environ 91 Md€). | [RISK_PREMIUM](RISK_PREMIUM.md) |
| 2026-12-18 | **TVA ou CSG pour financer la transition** | Rendement, effet de long terme et répartition différents ; même effet à court terme. | Les études se contredisent sur l'écart à court terme : le modèle n'en invente pas. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-19 | **Rendements budgétaires** | Alignés sur budget_fr_sim_test : 7,5 Md€ par point de TVA (au lieu de 5,6), 17 Md€ par point de CSG (au lieu de 11,2), 4,95 Md€ par année d'âge légal (au lieu de 9,5). | Les anciennes valeurs étaient fausses ou mal définies : 11,2 ne couvrait que les revenus d'activité, 9,5 comptait deux années. | ce document |
| 2026-12-19 | **Paramètres et niveaux de preuve** | Un catalogue public indique, pour chaque paramètre qu'il contient, s'il est sourcé ou supposé. Le niveau T1 s'appelle « chiffrage statutaire ». | Les effets budgétaires viennent de rendements unitaires, pas d'une microsimulation ; l'ancien libellé laissait croire l'inverse. | ce document |
| 2026-12-19 | **Plafond de la taxe sur le sol** | Elle ne peut pas prélever plus de 92 % de la rente foncière. Tout manque à gagner est affiché. | Sans plafond, la formule donne des taux absurdes : environ 700 % de la valeur du sol par an à 99,5 % de la rente. | ce document |
| 2026-12-21 | **Tableau des ménages** | Il inclut désormais la TVA, la taxe sur le sol qui finance les baisses de cotisations et l'assurance chômage. Classement par niveau de vie, comme l'Insee. | L'ancien tableau omettait une grande partie des impôts que les ménages paient réellement. | ce document |
| 2026-12-21 | **Baisses de cotisations et salaires** | 50 % de la baisse finit par arriver dans les salaires. Options affichées : 25 % et 75 %. | Les études vont de presque 0 à 100 % : la valeur centrale est une hypothèse. | ce document |
| 2026-12-21 | **Ménages les plus aisés** | Pensions plafonnées à 200 000 € par ménage, loyers calés sur 30 Md€ ; IFI, droits de mutation et taxe sur les résidences secondaires ajoutés. (IFI recalé par tranche le 25 décembre : voir plus bas.) | Le gain affiché pour les 0,1 % les plus aisés venait en grande partie d'un défaut du panel. (Un petit gain subsiste dans « Choc d'offre » : voir plus bas.) | ce document |
| 2026-12-22 | **Allègements de cotisations au voisinage du SMIC** | Allègement linéaire jusqu'à 2,5 SMIC, avec un taux au SMIC réduit de 4,05 points : environ 2,1 Md€ par an et +0,10 % de PIB. | Atténue la « smicardisation ». La première définition coûtait en réalité environ 32 Md€, et non 2,4. | ce document |
| 2026-12-22 | **Allègements de cotisations et IA** | Aucun effet sur les gains de l'IA. Le poids de ce levier n'est donné à aucun autre. | Le mécanisme est plausible mais non chiffré, et son gain de productivité est déjà compté. | [AI_CAPTURE](AI_CAPTURE.md) |
| 2026-12-23 | **Réformes et gains de l'IA** | Trois options affichées : sans effet, central, relevé. Le poids de l'assurance chômage passe à la protection de l'emploi. | Aucune source ne chiffre ce lien. La protection de l'emploi est la mieux étayée ; rien ne relie l'indemnisation du chômage à l'adoption de l'IA. | [AI_CAPTURE](AI_CAPTURE.md) |
| 2026-12-23 | **Économies sur les pensions et le chômage** | Comptées après les impôts perdus, au lieu du montant brut. Les taux ont été revus le 24 décembre (voir plus bas). | Une pension plus basse paie moins d'impôt sur le revenu et de CSG. Le modèle comptait l'économie brute, ce qui avantageait le paquet complet d'environ 11 Md€ par an, aux taux d'alors (20 % et 38 %). | ce document |
| 2026-12-23 | **Effets des réformes sur la croissance** | Un effet bas, central et haut par réforme, avec sa source. Les hausses de TVA, de CSG et d'impôt sur le revenu freinent la croissance. | Les anciennes valeurs n'étaient pas documentées, et seules les baisses d'impôt comptaient. Logement, énergie et immigration restent des hypothèses. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-23 | **Impôt sur les sociétés et croissance** | +0,10 % de PIB par point de baisse, au lieu de 0,20. L'Atlas montre aussi 0,04 et 0,20. | 0,20 est le haut de la fourchette retenue : la baisse se paierait entièrement elle-même. | [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md) |
| 2026-12-23 | **Pensions dans le tableau des ménages** | Le tableau compte maintenant les baisses de pensions d'Équinoxe 2025 et le recul de l'âge légal, après la baisse d'impôt qui les accompagne. | Sans elles, il sous-estimait les pertes des retraités aux pensions élevées. Les salaires gagnés en travaillant plus longtemps ne sont pas comptés. | [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md) |
| 2026-12-23 | **Scénario très pessimiste** | L'ancien « plancher prudent » compte maintenant le coût des hausses de TVA, de CSG et d'impôt sur le revenu pour la croissance, et change de nom. | Il ne retient aucun gain, compte ces coûts au plus haut et la moitié des économies : c'est un cas très défavorable, pas une hypothèse prudente. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-23 | **Part des gains de l'IA captée sans réforme** | Reste à 62 %. Laisser le lecteur la faire varier est reporté. (Relevée à 72 % le 25 décembre : voir plus bas.) | Elle pèse surtout sur l'écart avec le statu quo, mais la changer modifie tous les chiffres publiés. | [AI_CAPTURE](AI_CAPTURE.md) |
| 2026-12-24 | **Rendement net de la TVA et de la CSG** | Une hausse de TVA perd 3 % en fraude, puis 20 % l'année suivante, car pensions et prestations suivent les prix. Une hausse de CSG perd 1,2 % en optimisation fiscale, au lieu de 3 %. (0,3 % depuis le 25 décembre : voir plus bas.) | Le modèle déduisait déjà ces pertes pour la bascule chilienne, mais pas pour les autres hausses. L'Institut des politiques publiques trouve 21 % pour l'indexation. Pour la CSG, l'ancienne valeur comptait deux fois le travail en moins. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-24 | **Impôts perdus quand les pensions baissent** | 21 % de l'économie en général, et 32 % pour Équinoxe 2025, au lieu de 20 % et 38 %. | L'Institut des politiques publiques le calcule à partir des pensions réelles (données administratives) : 21 % pour l'ensemble, 32 % au-dessus de 3 000 € par mois. Les 38 % venaient du barème de l'impôt : c'était une estimation haute. | [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md) |
| 2026-12-24 | **Croissance : énergie et immigration** | Valeurs confirmées : +0,10 % de PIB pour l'énergie et les permis industriels, +0,20 % pour une immigration plus qualifiée, à pleine intensité. | Aucune étude ne tranche : ce sont des hypothèses, placées dans la partie basse ou au milieu des repères disponibles. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-24 | **TVA dans le tableau des ménages** | Les ménages paient 75,8 % du rendement budgétaire, au lieu de 65,1 %. La hausse des pensions et prestations qui suit les prix leur est rendue (20 % du rendement), au même taux pour toutes. | La part de 65,1 % porte sur toute la TVA, alors que le rendement budgétaire exclut celle que paient les administrations. Et le budget comptait déjà la revalorisation, pas le tableau des ménages. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-24 | **Croissance : logement** | La pleine intensité représente 100 000 logements commencés de plus par an, et ajoute 0,08 % au PIB (de 0,05 à 0,60 %), au lieu de 0,40 %. | L'ancienne valeur venait d'une réforme anglaise, sans équivalent en logements pour la France : avec le nouveau calcul, il en faudrait environ 500 000 de plus par an. La nouvelle est celle retenue pour notre autre simulateur : elle compte les actifs qui se rapprochent de meilleurs emplois. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-24 | **Équinoxe 2025 : montant et répartition** | 17,7 Md€ d'économies brutes par an, au lieu de 20,5. Le tableau des ménages répartit la baisse entre tranches de pension selon la DREES : 56 % au-dessus de 4 000 € par mois, au lieu de 73 %. | L'ancien montant venait d'une note de CapiModel, corrigée depuis : son code et les données de la DREES donnent environ 17,7 Md€. Et notre panel de ménages compte trop de pensions élevées. | [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md) |
| 2026-12-24 | **Emplois liés aux impôts sur le travail** | Un point de cotisations patronales en moins ajoute 0,12 % au PIB par les emplois créés ; un point de CSG en plus en retire 0,16 %. Les allocations chômage économisées ou versées sont comptées. | Le modèle ne comptait que les heures travaillées. Ces valeurs, tirées d'une étude de l'OCDE, ont été retenues pour notre autre simulateur le 23 décembre. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-24 | **Bascule chilienne : coût compté une seule fois** | Seul ce que la bascule change est compté. Deux doublons disparaissent : la part des retraites que l'État paie déjà, et la fin de l'abattement de 10 %. La variante stabilise maintenant la dette en bande centrale. | La trajectoire sans réforme contient déjà les 56 Md€ que l'État ajoute aux cotisations en 2027. La variante garde une dette plus élevée que le paquet complet. Patrick a confirmé le 24 décembre qu'Équinoxe 2025, sans bascule, reste dans le paquet principal. | [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) |
| 2026-12-24 | **Impôt sur les sociétés et bénéfices déplacés** | Une hausse perd 20 à 24 % de son rendement, car des multinationales déplacent leurs bénéfices. Une baisse en ramène l'équivalent de 8 à 10 %. Rien ne revient dans le scénario très pessimiste. | Même règle que notre autre simulateur (décision du 7 décembre). Sans elle, une hausse de 5 points rapportait ici deux fois plus qu'il n'est estimé là-bas. | [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md) |
| 2026-12-24 | **Impôt sur les sociétés : un effet plus lent** | L'effet sur la croissance met 16 ans à être complet, au lieu de 8. Il commence un an après la réforme. | Les entreprises adaptent leurs investissements lentement. Dans Mésange, le modèle du Trésor et de l'Insee, 62 % de l'effet est là après 10 ans ; ici, 60 %. Même règle dans notre autre simulateur. | [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md) |
| 2026-12-24 | **Une seule trajectoire sans réforme** | La même que dans notre autre simulateur, année par année. Déficits de la Commission jusqu'en 2028 (5,5, 5,4 et 5,7 % du PIB), puis coût du vieillissement, et autres dépenses en hausse de 0,03 point de PIB par an. Croissance de 1,05 % et inflation de 1,85 % à partir de 2028. | Les deux sites montraient deux avenirs différents pour le même pays. Sans réforme, la dette atteint maintenant 150 % du PIB en 2036 et 171 % en 2040, au lieu de 142 et 155 %. (151 et 173 % depuis le 25 décembre : voir plus bas.) | [DECISION_NO_REFORM_PATH](DECISION_NO_REFORM_PATH.md) |
| 2026-12-24 | **Taux des nouveaux emprunts** | 4,0 % avant la prime de risque, au lieu de 3,75 %. L'Atlas montre aussi 3,75 et 4,4 %. | Entre le taux moyen des émissions de 2026 hors bons du Trésor (3,71 %) et celui des marchés à la mi-décembre (environ 4,2 % selon notre calcul). CapiModel retient aussi 4 %. | [RISK_PREMIUM](RISK_PREMIUM.md) |
| 2026-12-24 | **Crise de la dette** | Même règle dans nos trois modèles. La prime commence à 119 % du PIB et ne devient jamais négative. Elle est trois fois plus faible pour une réforme crédible, tant que la dette ne monte pas. Restructuration forcée quand la dette dépasse 250 % du PIB ou quand emprunter coûte 14,5 %. Le site donne cette date, et une date plus proche si les marchés paniquent, au lieu de chiffres de dette. | Personne ne prêterait à un État endetté à 370 % de son PIB. Les seuils sont des choix, pas des estimations. | [RISK_PREMIUM](RISK_PREMIUM.md) |
| 2026-12-24 | **Gains de l'IA : une option** | Ils ne sont plus comptés par défaut, ni sans réforme ni avec les paquets. Le lecteur peut les ajouter. | Nous ne connaissons aucune projection officielle française qui les inclue. Comptés d'office, ils cachaient une partie du problème. | [DECISION_NO_REFORM_PATH](DECISION_NO_REFORM_PATH.md) |
| 2026-12-24 | **Évitement de l'impôt sur le revenu** | 10 % d'une hausse échappe à l'impôt (de 3 à 20 %), dans nos deux simulateurs. Même part pour une baisse. Valable quand tous les taux varient ensemble. | Une revue des études situe la valeur entre 3 et 20 %. Pour la seule tranche à 45 %, ce serait environ 35 %. Aucun paquet publié n'utilise ce levier. | [INCOME_TAX_RESPONSE](INCOME_TAX_RESPONSE.md) |
| 2026-12-24 | **Montants en euros de 2026** | Les rendements partagés avec notre autre simulateur, exprimés en euros de 2025, sont relevés de 2,9 % pour être appliqués à 2026. | Les mêmes réformes pesaient un peu moins ici que là-bas. Les dix réformes types donnent maintenant le même résultat dans les deux modèles. | ce document |
| 2026-12-25 | **Économies sur la santé** | 1 % de dépenses de santé en moins vaut 2,75 Md€ par an, comme dans notre autre simulateur, au lieu de 6. | Les dépenses publiques de santé sont d'environ 268 Md€ : 1 % ne peut pas en valoir 6. En bande prudente, le paquet complet et la variante chilienne ne stabilisent plus la dette. | ce document |
| 2026-12-25 | **Taxes sur les carburants et le gaz** | Sans réforme, leurs recettes baissent peu à peu : 0,3 point de PIB de moins en 2040 et 0,5 en 2050, comme dans notre autre simulateur. | Les voitures et le chauffage passent à l'électricité. Garder ces recettes constantes cachait une partie du problème. Le paquet complet stabilise toujours la dette en bande centrale, mais il a besoin d'environ 80 % des économies supposées, au lieu de 63 (82 % avec le nouvel effet de la CSG : voir plus bas). | [REFERENCE_PATH](REFERENCE_PATH.md) |
| 2026-12-25 | **Part des gains de l'IA : 72 %** | Sans réforme, la France obtient 72 % des gains de productivité que l'IA apporte au pays le plus avancé (62 à 82 %), au lieu de 62 %. Même valeur dans notre autre simulateur. | C'est le rapport entre les gains attendus en France et aux États-Unis, calculé à partir d'un graphique de l'OCDE. L'ancienne valeur n'avait pas de source. Cela ne change que les résultats avec l'option IA. | [AI_CAPTURE](AI_CAPTURE.md) |
| 2026-12-25 | **Prélèvement forfaitaire sur le capital (PFU) : effet d'une baisse** | Une hausse perd 35 % de son rendement, car moins de dividendes sont versés. Une baisse coûte 17,5 % de moins que son montant brut. Rien ne revient dans le scénario très pessimiste. | Les dividendes ont réagi deux fois moins à la baisse de 2018 qu'à la hausse de 2013. Même règle que notre autre simulateur. Avant, rien ne revenait après une baisse. Aucun paquet publié n'utilise ce levier. | [INCOME_TAX_RESPONSE](INCOME_TAX_RESPONSE.md) |
| 2026-12-25 | **CSG : effet sur le travail** | Un point de CSG en plus abaisse le PIB de 0,50 % à long terme, au lieu de 0,40 : 0,34 par les heures travaillées et 0,16 par les emplois. L'optimisation fiscale passe de 1,2 à 0,3 % du rendement (valeur confirmée par Patrick). | Un salarié perd tout le point sur son salaire, même si 30 % de la recette vient des retraités et du capital. Le travail en moins étant davantage compté dans le PIB, il en reste moins à compter en optimisation. Même calcul que notre autre simulateur, sans sa simulation des ménages. Avec la trajectoire par défaut, aucune conclusion ne change : la dette du paquet complet en 2056 passe de 75 à 77 % du PIB, et certaines dates de crise avancent d'un ou deux ans. En revanche, dans le scénario très pessimiste mesuré contre le plan du gouvernement, le paquet complet ne stabilise plus la dette, de peu. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-25 | **Panel de ménages : loyers, IFI et patrimoine** | Loyers passés au régime réel (30 Md€ nets), IFI calé par tranche (186 094 foyers, 2 159 M€) et patrimoine séparé entre immobilier et financier (asymptote immobilière 20 %). | Le panel portait ~78 000 redevables IFI trop riches ; le foncier suivait à tort le patrimoine total. Les plus grandes fortunes étant surtout financières, la taxe sur le sol leur prend moins qu'affiché avant : les 0,1 % les plus aisés perdent 0,9 % de leur revenu avec le paquet complet, au lieu de 3,9 %, et gagnent 0,1 % avec « Choc d'offre », surtout parce que l'IFI y est supprimé. | ce document |
| 2026-12-25 | **Panel de ménages : plus hauts salaires** | Les 0,1 % de ménages aux plus hauts salaires reçoivent 1,9 % des salaires, au lieu de 3,3 %. La masse salariale ne change pas. | C'est la part mesurée par l'Insee entre salariés. Les 0,1 % de ménages aux plus hauts revenus gagnaient 1,2 M€ de salaires par an dans le panel, environ le double des données fiscales. Avec le paquet complet, les 1 % les plus aisés perdent maintenant 3,5 % de leur revenu, au lieu de 2,7 %, et les 0,1 % en perdent 0,4 %, au lieu de 0,9 %. (2,2 % pour les 1 % depuis le 26 décembre : voir « salaires bruts ».) Le premier chiffre est sans doute surestimé : le panel compte trop de pensions élevées. | ce document |
| 2026-12-26 | **Panel de ménages : salaires bruts** | Le panel verse 1 270 Md€ de salaires bruts, au lieu de 1 045. Ce dernier chiffre est le total déclaré aux impôts, après cotisations et CSG déductible. | Les ménages étaient donc trop peu payés, d'environ 18 %. Deux totaux officiels de 2025 confirment la correction : 1 017 Md€ de revenus d'activité déclarés et 110,7 Md€ de CSG sur ces revenus (91 dans le panel avant, 111 maintenant). Un point de CSG y rapporte enfin autant qu'au budget. La croissance, le déficit et la dette ne changent pas : seul le tableau des ménages bouge. Avec le paquet complet, les 1 % les plus aisés perdent 2,2 % de leur revenu, au lieu de 3,5 %, le neuvième dixième 7,7 % au lieu de 8,6, et le premier dixième 6,1 % au lieu de 5,6. | ce document |
| 2026-12-27 | **Panel de ménages : revenus du capital** | 68 Md€ de revenus du capital soumis au prélèvement forfaitaire (fourchette 61 à 81), dont la moitié pour les 0,1 % de ménages aux plus hauts revenus. | Les déclarations donnent 61 Md€ en 2023 et 81 en 2024, année où des dividendes ont été versés en avance ; l'impôt payé en 2025 correspond à environ 66. Nous visons une année ordinaire. La valeur précédente, 80, était le niveau de 2024. Le panel portait 266 Md€ avant la revue de décembre. Les 0,1 % ont payé 55 % de cet impôt en 2024 et 44 % en 2025. Seul le tableau des ménages change : avec le paquet complet, les 0,1 % les plus aisés perdent 0,5 % de leur revenu, au lieu de 0,7 %. Dans la vue « long terme », ils gagnent 0,1 %. | ce document |
| 2026-12-27 | **Ménages reliés aux comptes publics** | Une nouvelle section montre ce que les réformes changent pour des ménages simulés jusqu'en 2056. Leurs impôts reviennent dans les comptes. Ces résultats s'ajoutaient aux chiffres publiés ; depuis le 31 décembre, ils les remplacent. | L'ancien tableau était la photographie d'une année et n'alimentait pas les comptes. La taille des effets sur la croissance ne change pas : les ménages décident seulement de qui gagne, de qui perd et de ce que cela rapporte. | [DYNAMIC](DYNAMIC.md) |
| 2026-12-27 | **Baisse des cotisations : impôts qui reviennent** | La part de la baisse qui va aux salaires paie des impôts, et le reste paie l'impôt sur les sociétés. Choix provisoire. | Des relecteurs ont montré que ce retour manquait. Il avantage les paquets. | [DYNAMIC](DYNAMIC.md) |
| 2026-12-27 | **Seuils des impôts et aides après 2026** | Ils suivaient les salaires, avec et sans réforme. Choix provisoire, remplacé le 31 décembre. | La loi les fait plutôt suivre les prix, mais la trajectoire sans réforme garde des impôts stables en part du PIB. L'autre choix est chiffré dans la note. | [DYNAMIC](DYNAMIC.md) |
| 2026-12-27 | **Chances de succès** | L'Atlas montre dans quelle part de 5 000 tirages chaque objectif est atteint. Le calcul est fait à l'avance et reste le même à chaque visite. | Le chiffre central suppose toutes les économies réalisées et aucune récession. Il fallait montrer ce qui se passe sinon. Ce ne sont pas des probabilités réelles. | [UNCERTAINTY](UNCERTAINTY.md) |
| 2026-12-27 | **Coût d'une crise de la dette** | L'Atlas le montre dans un volet fermé, avec trois cas ensemble, et à côté de l'effort ordonné qui évite la crise. Il n'entre dans aucun résultat. | Montrer un seul cas, ou la crise sans l'alternative, ferait paraître les réformes plus utiles qu'elles ne le sont. | [CRISIS_COST](CRISIS_COST.md) |
| 2026-12-27 | **Départ à la retraite** | Chaque personne simulée a une carrière, qui décide de l'âge auquel elle part. Avec un âge légal plus élevé, les départs anticipés pour carrière longue reculent aussi, comme en 2023. | L'ancienne règle donnait à tous la même chance de partir à chaque âge. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2026-12-28 | **Propriétaires, revenus du capital et travail après 60 ans** | Dans la population simulée, chaque âge et chaque type de ménage garde sa part de propriétaires, et les 1 % aux plus hauts revenus gardent leur part des revenus du capital. Ceux qui attendent plus longtemps leur retraite travaillent un peu moins que les autres. | Lancées en 2015 et comparées à 2023, les anciennes règles perdaient des propriétaires, faisaient baisser la part des plus riches et donnaient trop de travail après 60 ans. | [BACKTEST](BACKTEST.md) |
| 2026-12-28 | **Loyers** | Le niveau de vie est aussi montré une fois le loyer payé. Quand on construit plus, les loyers du privé baissent : 1,5 % pour 1 % de logements en plus (1 à 2 %). Les propriétaires qui louent reçoivent moins. | Le niveau de vie de l'Insee n'enlève pas le loyer. Sans cette mesure, construire ne montrait que ce que perdent les bailleurs, pas ce que gagnent les locataires, souvent plus jeunes. | [RENTS](RENTS.md) |
| 2026-12-28 | **Emploi des jeunes et logement social dans la population simulée** | 34,5 % des 15-24 ans travaillent, comme le publie l'Insee. Les locataires du parc social partent et sont remplacés par des ménages modestes. | Il manquait environ 750 000 emplois de jeunes, et le parc social se vidait peu à peu de ses locataires. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2026-12-28 | **Concurrence dans les services et emploi des moins de 25 ans** | Deux leviers de plus : +0,5 % de PIB (0,2 à 1,3) pour la concurrence, +0,4 % en 2040 (0 à 1,0) pour l'emploi des jeunes, avec un coût de 7 Md€ par an. Aucun paquet publié ne les utilise. | L'OCDE chiffre ces réformes pour la France et le modèle ne les avait pas. Pour les jeunes, aucune mesure connue n'a comblé l'écart avec les voisins : la valeur est un jugement. | [GROWTH_REFORMS_REVIEW](GROWTH_REFORMS_REVIEW.md) |
| 2026-12-29 | **Âge de la retraite et espérance de vie** | Dans toutes les réformes, l'âge légal suit l'espérance de vie après la génération 1969 : quand elle gagne un an à 60 ans, il recule de huit mois. Il ne baisse jamais. Un bouton permet de l'arrêter. Sans réforme, l'âge reste à 64 ans. | Avec un âge fixe, la retraite dure de plus en plus longtemps quand l'espérance de vie augmente. Quatre pays européens ajoutent deux tiers du gain, cinq en ajoutent la totalité. | [AGE_INDEXATION](AGE_INDEXATION.md) |
| 2026-12-29 | **Propriétaires et locataires selon le revenu** | Dans la population simulée, 33 % des ménages du quart le plus modeste sont propriétaires, et 82 % du quart le plus aisé, comme dans l'enquête de l'Insee (36 et 82 %). | Depuis le 27 décembre, le lien entre revenu et patrimoine était trop fort : il y avait un million de locataires modestes de trop, et 3 Md€ d'aides au logement de trop. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2026-12-29 | **Ancien tableau des ménages retiré** | Un seul calcul montre ce que les réformes changent pour les ménages : la population simulée jusqu'en 2056. L'ancien tableau, sur 40 000 ménages figés en 2025, n'est plus publié. | Les deux tableaux donnaient des chiffres différents pour la même réforme. L'ancien ne comptait ni les emplois créés, ni les aides au logement, ni les salaires gagnés en travaillant plus longtemps. | ce document |
| 2026-12-29 | **Prêts immobiliers et prix d'achat** | Le niveau de vie est aussi montré une fois la mensualité du prêt payée. Quand on construit plus, les prix baissent comme les loyers (1,5 % pour 1 % de logements en plus) : ceux qui achètent ensuite remboursent moins, et les logements déjà possédés valent moins. | Seul le gain des locataires était compté. Les remboursements prennent 17,6 % du revenu de ceux qui ont un prêt (Insee, 2024). L'acheteur déduit aussi du prix 80 % de la taxe sur le sol qu'il paiera (60 à 100 %), sinon il paierait la taxe sans payer le sol moins cher. En option, désactivée : les taux des prêts suivent ceux de l'État. | [HOME_LOANS](HOME_LOANS.md) |
| 2026-12-30 | **Impôts remplacés par la taxe sur le sol** | L'argent des impôts supprimés reste aux propriétaires, et 80 % de sa valeur revient dans les prix : dans celui du sol, sauf une partie de la taxe foncière, qui relève celui des bâtiments. Les comptes publics retiennent aussi 80 %, au lieu de 100 %. | On ne comptait que la baisse des prix due à la nouvelle taxe. Avec les deux effets, les logements perdent environ 5 % au lieu de 7 à 9 %. La dette ne change pas : le taux de la taxe est fixé pour rapporter la même somme. | [LAND_PRICES](LAND_PRICES.md) |
| 2026-12-30 | **Paquet allégé** | Un sixième paquet, moins extrême : ni hausse de TVA ou de CSG, ni économies sur la santé ou l'éducation. Retraite à 67 ans, administration −15 %, Équinoxe 2025, cotisations patronales −4 points, impôt sur le revenu −10 %, pensions revalorisées de 1,5 point de moins, une fois. | Le paquet complet fait perdre la plupart des ménages. Celui-ci en fait gagner beaucoup avant 40 ans, mais ne ramène pas la dette sous 100 % du PIB. Avec une retraite à 65 ans, une administration à −8 % et sans Équinoxe 2025, la dette monterait à 144 % en 2040. | [GOALS](GOALS.md) |
| 2026-12-30 | **Formation des couples dans la population simulée** | Les couples continuent de se faire plus rares, mais deux fois moins vite qu'entre 2006 et 2023 : la chance d'en former un baisse de 0,8 % par an, au lieu de 1,6 %. Après 70 ans, on en forme rarement, les femmes moins encore que les hommes. | Le ralentissement est un choix de Patrick, la moitié aussi. (Rythmes corrigés le 31 décembre : 0,5 et 1 % venaient d'une erreur de lecture des recensements.) Un essai lancé en 2006 a montré que la simulation formait un couple sur six de moins que ne le disent les recensements, et en gardait trop après 80 ans. C'est corrigé. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2026-12-30 | **Décès et couples, hommes et femmes séparés** | À âge égal, une personne sans conjoint meurt plus souvent qu'une personne en couple : trois fois plus pour un homme de 60 ans. L'écart disparaît presque après 85 ans. Hommes et femmes ont chacun leur chance de former un couple. Les mères seules en forment un moins souvent que les autres femmes. | La simulation laissait trop d'hommes âgés vivre seuls. Lancée en 2015, elle en ajoutait 190 000 de trop en huit ans ; il en reste environ 60 000. Les écarts viennent des décès, de la population et des recensements publiés par l'Insee. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2026-12-31 | **Parents seuls et âge des enfants** | L'âge des enfants suit les naissances de l'Insee selon l'âge de la mère, année par année depuis 1975. Les parents seuls sont comptés à leur propre âge. Après une séparation, 75 % des enfants vivent avec leur mère. | La simulation donnait aux enfants des mères trop âgées, et rangeait des retraités vivant avec un enfant qui travaille à l'âge de cet enfant. Il manquait des mères seules de 40 à 54 ans. Paris, Lyon et Marseille étaient aussi comptés deux fois dans les fichiers de 2010 et 2015. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2026-12-31 | **Personnes hébergées, vieux parents, séparations après 60 ans** | Les adultes hébergés par une famille ou logés en résidence, en foyer ou en prison (1,2 million) sont suivis à côté des ménages : ils en sortent et y entrent chaque année. Après 60 ans, un couple sur deux cents se sépare chaque année, puis un sur trois cents après 75 ans. Des adultes de plus de 45 ans retournent vivre avec un parent seul. | La simulation oubliait ces adultes : il manquait des trentenaires neuf ans plus tard. Elle séparait aussi trois fois trop de couples âgés, au vu des divorces publiés par l'Insee, et laissait trop de personnes âgées seules. Sur deux périodes passées, la somme des erreurs baisse d'environ un tiers. La part des séparations de couples non mariés après 60 ans est notre hypothèse. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2026-12-31 | **Seuils des impôts et aides : la règle de la loi** | Chaque montant suit sa règle : les prix pour le barème de l'impôt sur le revenu et les aides ; les prix et la moitié du gain de pouvoir d'achat des salaires pour le SMIC ; les salaires pour le plafond de la sécurité sociale. Sans réforme, les recettes montent donc de 0,04 point de PIB par an à partir de 2029. Le résultat avec des montants qui suivent les salaires est donné à côté. | C'est ce que prévoient la loi et l'usage des budgets. L'ancienne règle rendait la France sans réforme trop belle pour les ménages et trop sombre pour la dette. Le chiffre de 0,04 vient des ménages simulés ; le passé, de 1990 à 2019, donne 0,05. Le retard des aides sur les salaires n'est pas ajouté aux économies : il est déjà dans la tendance des dépenses. | [DYNAMIC](DYNAMIC.md) |
| 2026-12-31 | **Une seule dette sur tout le site** | La dette et le déficit affichés partout tiennent compte des impôts et des aides des ménages simulés. Avant, une partie du site gardait un calcul sans eux. | Deux chiffres de dette pour le même paquet prêtaient à confusion. Le retour des ménages est mesuré pour chaque fourchette et pour le scénario très pessimiste, sans gains de l'IA ; il est repris tel quel avec l'IA, avec un autre taux d'intérêt et dans les calculs avec imprévus. | [DYNAMIC](DYNAMIC.md) |
| 2026-12-31 | **Salaires proches du SMIC** | Les salaires suivent le SMIC jusqu'à 1,1 fois son niveau, à moitié à 1,45 fois, plus du tout à partir de 2 fois. Les autres montent un peu plus vite, pour que le salaire moyen ne change pas. | La loi fait monter le SMIC deux fois moins vite que les salaires. Avec une même hausse pour tous, les salariés au SMIC l'auraient quitté peu à peu. Les seuils viennent d'une étude de l'Insee et de la Dares ; une autre étude de l'Insee trouve un effet plus faible. La perte des bas salaires est donc plutôt surestimée. Depuis les années 2000, le SMIC a pourtant monté plus vite que les autres salaires, grâce à des hausses décidées en plus, que nous ne supposons pas. | [DYNAMIC](DYNAMIC.md) |
| 2026-12-31 | **Services publics et niveau de vie** | À côté du niveau de vie médian, l'Atlas indique combien le paquet retire aux services publics, en milliards et par ménage. Les deux montants ne sont pas additionnés. | Le niveau de vie ne compte que l'argent reçu. Une économie sur l'administration, la santé ou l'école n'y apparaît donc pas, alors que les ménages y perdent quelque chose. Personne ne sait dire combien pour chacun : un service peut valoir plus ou moins que son coût. | [GOALS](GOALS.md) |
| 2026-12-31 | **Bas salaires et pauvreté selon la famille** | Le salaire selon l'âge et les pensions de réversion suivent maintenant les chiffres publiés de l'Insee et de la Drees. Plus de personnes travaillent une partie de l'année seulement, sans aller jusqu'au chiffre publié pour les salariés du privé. Le modèle n'est pas calé sur la pauvreté : elle sert à vérifier. | Le modèle comptait trop de pauvres parmi les personnes seules et les couples sans enfant, pas assez parmi les familles. Les premiers se rapprochent nettement de l'Insee ; pour les familles, presque rien ne change. Le taux d'ensemble reste plus bas que celui de l'Insee (14,4 % contre 15,4). L'écart reste de 4 à 7 points pour les personnes seules, les couples sans enfant et les parents seuls. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2027-01-01 | **Parents sans emploi** | La part des enfants dont aucun parent n'a d'emploi est calée sur l'Insee : 11,5 % au lieu de 9,4 %. L'Insee en comptait 12,2 % en 2019 ; l'emploi a augmenté depuis, d'où un objectif de 11,3 %. | Dans le modèle, les deux parents d'un couple étaient trop rarement sans emploi en même temps, et trop de parents seuls travaillaient. Le taux de pauvreté, qui n'est pas calé, passe de 14,4 à 14,8 % (15,4 % selon l'Insee). | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2027-01-01 | **Poids des ménages** | Les poids des ménages ne déplacent plus les familles vers des revenus plus élevés. Chaque type de ménage, les enfants, les personnes en emploi, les propriétaires et les ménages sans revenu gardent leur nombre dans chacun des neuf premiers dixièmes de niveau de vie. | Le modèle donne un peu trop d'impôt sur le revenu. Les poids corrigeaient cet écart en remplaçant des familles pauvres par des personnes seules pauvres : 18 % d'enfants pauvres au lieu de 23 % dans la population de départ (22,4 % selon l'Insee). Elle est maintenant de 22 %. Le taux de pauvreté de l'ensemble passe de 14,6 à 15,2 % (15,4 % selon l'Insee). La pauvreté des 65 ans et plus et les inégalités s'éloignent un peu des chiffres publiés. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
| 2027-01-01 | **Abattement de 10 % sur les pensions après le budget 2027** | Le supprimer ne compte plus que pour 1,9 Md€ par an, au lieu de 3,7. Sans réforme, les ménages sont imposés avec le nouveau plafond de 1 000 € par foyer. | La loi de finances pour 2027, promulguée le 31 décembre 2026, a déjà pris l'essentiel : 4,0 Md€ sur 5,9, selon notre calcul. La trajectoire de la dette sans réforme attend la prochaine prévision de la Commission européenne, car le budget final a changé d'autres mesures. | [OPEN_CALIBRATION_ITEMS](OPEN_CALIBRATION_ITEMS.md) |
| 2027-01-01 | **Petites pensions et minimum vieillesse** | Les pensions déjà versées suivent la répartition publiée par la Drees : beaucoup plus de très petites pensions, surtout chez les femmes. Le minimum vieillesse (Aspa) est demandé plus souvent quand le montant attendu est élevé. | Le modèle n'avait presque aucune pension de moins de 500 € par mois. Le minimum vieillesse coûtait 0,7 Md€, contre 4,9 versés ; il en coûte maintenant 1,5. La pauvreté n'est pas calée. Chez les 65 ans et plus, elle passe de trop basse à trop haute : 19,9 % pour ceux qui vivent sans conjoint et 8,2 % pour les couples, contre 17,0 et 6,7 % selon l'Insee. | [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) |
<!-- /table:decisions -->

## 5. Ce que le lecteur peut faire varier

| Choix | Options | Par défaut |
|---|---|---|
| Paquet de réformes | Les six paquets de la section 2 | Paquet complet |
| Bande d'incertitude | Prudent, central, ambitieux | Central |
| Âge légal après la génération 1969 | Suit l'espérance de vie, fixe | Suit l'espérance de vie |
| Gains de l'IA | Non comptés, comptés | Non comptés |
| Financement de la transition des retraites (variante chilienne) | Emprunt, TVA, fin des taux réduits, CSG | Emprunt |
| Baisses de cotisations transmises aux salaires (paquets qui les baissent) | 25 %, 50 %, 75 % | 50 % |

Le réglage des leviers eux-mêmes n'est pas modifiable. L'Atlas affiche aussi, sans qu'il faille choisir : le scénario très pessimiste, avec et sans économies, trois taux d'intérêt et cinq primes de risque, trois effets des réformes sur les gains de l'IA (quand ils sont comptés), trois effets de l'impôt sur les sociétés sur le PIB et la trajectoire officielle du gouvernement.

## 6. Hypothèses non sourcées

Aucune étude ne donne directement ces valeurs. Les autres paramètres du catalogue ont une source, indiquée dans l'Atlas.

<!-- table:hypotheses -->
| Hypothèse | Valeur | Bornes plausibles |
|---|---|---|
| Coût statique refonte pente RGDU | 2,14 Md€ | 1 à 3,2 |
| Part des gains d'espérance de vie ajoutée à l'âge légal | 0,667 part du gain à 60 ans | 0 à 1 |
| Économies progressives Équinoxe 2025 | 17,7 Md€ | 16,6 à 20,5 |
| Facteur de coût de transition Suède NDC+PPM | 0,45 part cotis. détournées | 0,25 à 0,7 |
| Bénéfices ramenés en France par une baisse de l'IS | 0,5 part de ce qu'une hausse ferait partir | 0 à 1 |
| Économie administrative T3 par unité (#20) | 4,2 Md€/unité | 2 à 5 |
| Dépenses de santé : 1 % de moins que la trajectoire (#21) | 2,753 Md€ par % | 2,726 à 2,753 |
| Réallocation régalien / éducation T3 (#22) | 3,5 Md€/unité | 1,5 à 4,5 |
| Part des économies supposées réalisée dans le scénario très pessimiste | 0,5 part réalisée | 0 à 1 |
| Effet sur le PIB par l'emploi : TVA, taux normal | 0 % du PIB par point | 0 à 0,08 |
| Effet d'offre durable de la refonte RGDU (intensité 1) | 0,1 % du PIB | 0,03 à 0,2 |
| Effet sur le PIB : 100 000 logements de plus par an (intensité 1) | 0,08 % du PIB | 0,05 à 0,6 |
| Effet sur le PIB : énergie et permis industriels, hors IA (intensité 1) | 0,1 % du PIB | 0 à 0,3 |
| Effet sur le PIB : concurrence dans les services (intensité 1) | 0,5 % du PIB | 0,2 à 1,3 |
| Effet sur le PIB en 2040 : emploi des moins de 25 ans (intensité 1) | 0,4 % du PIB | 0 à 1 |
| Coût public des mesures pour l'emploi des jeunes (intensité 1) | 7 Md€ 2026 par an | 5 à 11 |
| Effet sur le PIB : immigration plus qualifiée (intensité 1) | 0,2 % du PIB | 0 à 0,45 |
| Dette à partir de laquelle la prime commence | 119 % PIB | — |
| Pente de la prime pour une réforme crédible | 1 pb / pt dette | — |
| Baisse de dette qui rend une réforme crédible | 10 pts de PIB | — |
| Panique des marchés : dette à partir de laquelle la prime accélère | 150 % PIB | — |
| Panique des marchés : pente de la prime | 25 pb / pt dette | — |
| Restructuration forcée : niveau de dette | 250 % PIB | — |
| Restructuration forcée : taux des nouveaux emprunts | 14,5 % | — |
| Plafond de captation des gains de l'IA (Φ) | 0,85 part du gain frontière | 0,83 à 0,95 |
| Poids de l'énergie & des permis (#24) dans la captation de l'IA | 0,5 part de la hausse de Φ | 0 à 0,65 |
| Poids de l'assurance chômage (#11) dans la captation de l'IA | 0 part de la hausse de Φ | 0 à 0,25 |
| Poids de la protection de l'emploi (#10) dans la captation de l'IA | 0,325 part de la hausse de Φ | 0 à 0,5 |
| Garde numérique d'absorption maximale de rente foncière | 0,92 part de r_land × V0 | 0,8 à 0,95 |
| Revenus de capitaux mobiliers et plus-values mobilières déclarés (base PFU) | 68 Md€ | 61 à 81 |
| Part des revenus du capital reçue par les 0,1 % de ménages aux plus hauts revenus | 0,5 part | 0,45 à 0,55 |
| Part des salaires reçue par les 0,1 % de ménages aux plus hauts salaires | 0,019 part | 0,015 à 0,023 |
| Salaire brut par euro déclaré | 1,215 ratio | 1,2 à 1,23 |
| Part asymptotique de l'immobilier dans le très haut patrimoine net | 0,2 part | 0,15 à 0,3 |
| Transmission aux salaires d'une baisse de cotisations employeurs (long terme) | 0,5 part de l'économie employeur | 0 à 1 |
<!-- /table:hypotheses -->

## 7. Limites à connaître avant de citer un chiffre

**1. Les effets des réformes sur la croissance restent incertains.** Sans eux, la dette du paquet complet en 2040 serait d'environ 102 % du PIB au lieu de 89 %. Elle serait encore stabilisée, à 80 % du PIB environ en 2056 au lieu de 46 %, si toutes les économies supposées se réalisent.
- **Trois valeurs sont surtout des hypothèses** : logement (un calcul où la part de ceux qui déménagent pour un emploi est supposée), énergie et permis industriels (aucune étude trouvée), immigration plus qualifiée (deux études se contredisent). Sans elles, la dette de 2040 serait d'environ 91 %.
- **Logement** : la pleine intensité représente 100 000 logements commencés de plus par an, contre environ 320 000 aujourd'hui. Les loyers des nouveaux logements ne sont pas comptés : ils augmenteraient le PIB, mais presque pas les recettes.
- Pour l'impôt sur les sociétés, la fourchette retenue va de 0,04 à 0,20 % de PIB par point ; quelques études sortent de cet intervalle. L'Atlas montre trois valeurs : la dette de 2040 va de 88,2 à 89,1 %.
- **Certaines hausses d'impôt sont supposées ne pas freiner la croissance** : la taxe sur le sol (la quantité de sol est fixe) et la suppression de l'abattement de 10 % des retraités. Dans le paquet complet, elles rapportent environ 28 Md€ par an.
- Rien n'est compté non plus pour la fiscalité du capital (PFU) et les baisses de dépenses publiques, y compris d'éducation.

**2. Après 2028, la trajectoire sans réforme est une extrapolation.** La croissance y est constante à partir de 2028. En 2036, la dette y dépasse de 5 points celle que projette la Commission (144 % du PIB, d'après sa prévision de l'automne 2025).

**3. Les dates de crise sont des ordres de grandeur.** Elles dépendent de seuils choisis. Avec un taux de 3,75 ou 4,4 % au lieu de 4,0 %, la restructuration sans réforme passe de 2050 à 2051 ou 2048. Le modèle ne simule pas ce que la crise ferait à l'économie, ni une crise politique sans lien avec la dette.

**4. Le tableau des ménages omet la baisse des services publics.** L'Atlas en donne le montant à côté. Il omet aussi la hausse du SMIC qui suit les prix.

**5. Les ménages sont synthétiques.** Ce qui est calé sur des statistiques publiées, ce qui sert de test et les écarts qui restent sont dans [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md). La pauvreté totale y est proche de celle de l'Insee (environ 15 % contre 15,4 %) ; elle est trop élevée chez les couples sans enfant, trop basse chez les parents seuls. La taxe sur le sol remplace les anciens impôts à recettes égales pour l'ensemble des propriétaires, entreprises comprises : les ménages seuls paient moins, et ce que paient les entreprises n'est pas réparti entre eux.

**6. Les retraites reproduisent une seule configuration de CapiModel.** D'autres rendements ou une autre démographie demanderaient un nouveau calage.

**7. La part des économies sur les pensions perdue en impôts est une moyenne** : 21 % en général, 32 % pour Équinoxe 2025. Ces valeurs viennent de calculs de l'Institut des politiques publiques sur les pensions réelles (données administratives) : 21 % pour l'ensemble, environ 26 % au-dessus de 2 000 € par mois et 32 % au-dessus de 3 000 €. Pour Équinoxe 2025, le calcul par ménage de `policyengine-fr` donne 37 %, mais c'est une estimation haute : dans le panel, les retraités aux pensions élevées ont souvent d'autres revenus. Pour l'assurance chômage, `policyengine-fr` mesure plutôt 35 %. L'économie due au recul de l'âge légal n'est pas réduite : son effet total, croissance comprise, a été calé sur les simulations du Conseil d'orientation des retraites.

**8. Le principal avantage attendu de la réforme des allègements n'est pas modélisé** : une meilleure progression des salaires.

**9. La répartition entre État, Sécurité sociale et collectivités est fixe** (78 %, 14 % et 8 % du solde). Elle ne dit rien de l'effet réel d'une réforme sur chacun.

## 8. Questions ouvertes

- Pour les impôts sur le travail, comparer avec les réactions de l'offre de travail de `policyengine-fr`.
- Laisser le lecteur faire varier la part des gains de l'IA captée sans réforme (reporté).
- Croissance sans réforme : 1,05 % par an ici, contre 0,8 puis 0,3 % après 2045 dans les travaux de juin 2026 du Conseil d'orientation des retraites.
- Dépenses d'éducation : la Commission européenne prévoit une baisse, que notre trajectoire sans réforme ne compte pas.
- Ajouter les tests de résistance de la Commission sur les taux d'intérêt.
- Vérifications de sources restantes : [OPEN_CALIBRATION_ITEMS](OPEN_CALIBRATION_ITEMS.md).

## 9. Notes techniques

En anglais, avec sources et exemples chiffrés :

| Note | Contenu |
|---|---|
| [DYNAMIC](DYNAMIC.md) | Ménages et comptes publics reliés : méthode, résultats, relecture |
| [HOUSEHOLD_POPULATION](HOUSEHOLD_POPULATION.md) | Les ménages simulés, de 2026 à 2056 |
| [BACKTEST](BACKTEST.md) | Les mêmes règles lancées en 2015, comparées à 2023 |
| [BLIND_TEST](BLIND_TEST.md) | Les mêmes règles lancées en 2006, comparées à 2015, critères écrits avant le calcul |
| [RENTS](RENTS.md) | Loyers payés et reçus, effet de la construction, niveau de vie après loyer |
| [LAND_PRICES](LAND_PRICES.md) | Impôts remplacés par la taxe sur le sol : argent rendu aux propriétaires, prix des terrains et des bâtiments |
| [HOME_LOANS](HOME_LOANS.md) | Prêts immobiliers, prix d'achat, niveau de vie après la mensualité |
| [GOALS](GOALS.md) | Objectifs pour 2040 : ce que les leviers actuels permettent, et à quel prix |
| [GROWTH_REFORMS_REVIEW](GROWTH_REFORMS_REVIEW.md) | Concurrence dans les services, emploi des jeunes, école : ce que disent les études, et les valeurs retenues |
| [UNCERTAINTY](UNCERTAINTY.md) | Et si la croissance, les taux ou les économies déçoivent : 5 000 tirages |
| [CRISIS_COST](CRISIS_COST.md) | Ce qu'une crise de la dette a coûté ailleurs, et l'effort ordonné qui l'évite |
| [REFERENCE_PATH](REFERENCE_PATH.md) | Trajectoire sans réforme, optimisme des prévisions officielles |
| [DECISION_NO_REFORM_PATH](DECISION_NO_REFORM_PATH.md) | Une seule trajectoire sans réforme pour les deux simulateurs : les six choix et leurs raisons |
| [RISK_PREMIUM](RISK_PREMIUM.md) | Taux d'intérêt, prime de risque et règle de crise |
| [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) | Bascule chilienne, calage sur CapiModel |
| [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) | Financer la transition par la TVA ou la CSG |
| [AGE_INDEXATION](AGE_INDEXATION.md) | L'âge légal qui suit l'espérance de vie : règle, pays, effet, qui le supporte |
| [GROWTH_EFFECTS](GROWTH_EFFECTS.md) | Effets des réformes sur la croissance : valeurs, sources, exemple chiffré |
| [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md) | Baisses de pensions dans le tableau des ménages : méthode, exemple chiffré |
| [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md) | Effet de l'impôt sur les sociétés et des impôts de production sur le PIB : revue des études |
| [INCOME_TAX_RESPONSE](INCOME_TAX_RESPONSE.md) | Part d'une hausse de l'impôt sur le revenu perdue en optimisation : revue des études, et valeur retenue (10 %) |
| [AI_CAPTURE](AI_CAPTURE.md) | Part des gains de l'IA captée par la France |
| [OPEN_CHOICES](OPEN_CHOICES.md) | Choix encore ouverts, sur une page : ce que chacun changerait et notre avis |
| [OPEN_CALIBRATION_ITEMS](OPEN_CALIBRATION_ITEMS.md) | Sources à vérifier avant publication |
| [SPEC_V1](SPEC_V1.md) | Spécification d'origine (17 décembre 2026) |
| [REVIEW_2026-12-17](REVIEW_2026-12-17.md) | Revue externe et corrections |
| [ECOSYSTEM_STATUS](ECOSYSTEM_STATUS.md) | État des dépôts liés |
