# France 2040 : méthodologie complète

*Version résumée : section « Méthode et principaux choix » de l'Atlas. Les tableaux de résultats, d'hypothèses et de décisions de ce document sont générés à partir des chiffres publiés ; un test échoue s'ils ne sont plus à jour.*

**Sommaire** : [1. La question](#1-la-question) · [2. Résultats](#2-résultats) · [3. Le calcul](#3-comment-le-calcul-fonctionne) · [4. Décisions](#4-registre-des-décisions) · [5. Ce que le lecteur peut faire varier](#5-ce-que-le-lecteur-peut-faire-varier) · [6. Hypothèses](#6-hypothèses-non-sourcées) · [7. Limites](#7-limites-à-connaître-avant-de-citer-un-chiffre) · [8. Questions ouvertes](#8-questions-ouvertes) · [9. Notes techniques](#9-notes-techniques)

## 1. La question

Que changerait chaque paquet de réformes aux comptes publics et aux ménages d'ici 2056, **par rapport à une France sans réforme** ?

Ce n'est pas une prévision. Les écarts entre paquets sont plus fiables que les niveaux, et les niveaux de 2040 plus fiables que ceux de 2056.

## 2. Résultats

Solde public / dette publique, en % du PIB. Transition des retraites financée par l'emprunt.

<!-- table:resultats -->
| Paquet | Central, 2040 | Central, 2056 | Très pessimiste, 2056 | Très pessimiste sans économies, 2056 | Dette stabilisée (central / très pessimiste) |
|---|---|---|---|---|---|
| Statu quo | −8,2 % / 155,1 % | −18,8 % / 263,5 % | −25,1 % / 313,2 % | −25,1 % / 313,2 % | non / non |
| Consolidation classique | −6,1 % / 139,0 % | −11,4 % / 196,5 % | −19,9 % / 272,0 % | −22,9 % / 296,6 % | non / non |
| Choc d'offre + Réforme de l'État | −4,8 % / 128,6 % | −7,8 % / 159,7 % | −21,0 % / 281,1 % | −25,8 % / 318,9 % | non / non |
| Paquet complet France 2040 | +2,0 % / 74,1 % | +3,1 % / 10,8 % | −7,8 % / 159,8 % | −15,5 % / 235,3 % | oui / non |
| Paquet complet — variante bascule chilienne | 0,0 % / 106,5 % | +3,4 % / 38,9 % | −13,4 % / 237,0 % | −26,4 % / 340,4 % | oui / non |
<!-- /table:resultats -->

- **Central** : hypothèses centrales, avec les gains de l'IA.
- **Très pessimiste** : aucun gain de l'IA, aucun gain de croissance grâce aux réformes, mais le coût des hausses de TVA, de CSG et d'impôt sur le revenu compté au plus haut, aucun bénéfice ramené en France par une baisse de l'impôt sur les sociétés, et la moitié seulement des économies de dépenses supposées. Tout cela à la fois est peu probable : c'est un test, pas une prévision prudente. Pour des hypothèses prudentes, voir la bande « prudent » de l'Atlas.
- **Très pessimiste sans économies** : le même scénario, avec zéro économie de dépenses supposée.
- **Dette stabilisée** : déficit d'au plus 3 % du PIB en 2056, et dette de 2056 au plus 0,5 point au-dessus de celle de 2051. Ce n'est pas un test de soutenabilité à long terme.

Ce qu'il faut en retenir :
- En bande centrale, le paquet complet stabilise la dette, même sans aucune économie de dépenses (96 % du PIB en 2056). Ce résultat repose alors sur la croissance : sans l'effet des réformes, ou sans l'IA, la dette n'est plus stabilisée (environ 138 % ou 130 %).
- En bande prudente, il la stabilise aussi, à condition qu'environ 56 % des économies supposées se réalisent.
- Dans le scénario très pessimiste, qui compte la moitié des économies supposées, **il ne la stabilise pas**. Il faudrait qu'environ 95 % de ces économies se réalisent.
- La bascule chilienne, ajoutée à Équinoxe 2025 et financée par l'emprunt, **stabilise la dette en bande centrale, mais à un niveau plus élevé** que le paquet complet : 32 points de PIB de plus en 2040, 28 en 2056. Le déficit atteint environ 15 % du PIB la première année, et, de 2033 à 2050, l'État reprend chaque année l'équivalent de 80 à 90 % des cotisations versées sur les comptes individuels.
- Le choc d'offre ne la stabilise qu'en bande ambitieuse (89 % du PIB en 2056).
- Sans réforme, la dette dépasse 200 % du PIB. À ce niveau, les taux d'intérêt du modèle sont extrapolés hors des données observées.

*(Seuils calculés le 24 décembre 2026.)*

### Effet sur les ménages (paquet complet, bande centrale)

Variation du revenu disponible, par décile de niveau de vie, réformes pleinement en place.

> **La perte due à l'âge légal est un maximum.** Le tableau compte les pensions non versées entre 64 ans et le nouvel âge, mais pas les salaires gagnés en travaillant plus longtemps.

<!-- table:menages -->
| Groupe | Effet direct | Dont pensions en moins | Long terme, salaires compris |
|---|---|---|---|
| D1 | −5,7 % | −0,1 % | −5,5 % |
| D2 | −6,6 % | −0,2 % | −6,1 % |
| D3 | −6,2 % | −0,2 % | −5,5 % |
| D4 | −5,8 % | −0,2 % | −5,0 % |
| D5 | −5,9 % | −0,3 % | −5,1 % |
| D6 | −6,2 % | −0,5 % | −5,1 % |
| D7 | −7,1 % | −0,6 % | −6,3 % |
| D8 | −8,0 % | −1,1 % | −7,3 % |
| D9 | −8,7 % | −2,2 % | −7,9 % |
| D10 | −6,9 % | −2,9 % | −6,0 % |
| 1 % les plus aisés | −2,7 % | −0,8 % | −1,6 % |
| 0,1 % les plus aisés | −1,1 % | −0,1 % | −0,2 % |
<!-- /table:menages -->

L'effet direct attribue chaque impôt à celui qui le doit, et la TVA aux consommateurs. Les pensions en moins sont comptées après la baisse d'impôt qui les accompagne. Détail : [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md). Le long terme ajoute 50 % des baisses de cotisations employeurs, supposées passer dans les salaires (25 % ou 75 % au choix dans l'Atlas). Les économies sur les services publics ne sont pas réparties entre les ménages.

## 3. Comment le calcul fonctionne

### 3.1 La trajectoire sans réforme

Point de départ : la prévision de la Commission européenne à politique inchangée (déficit de 5,5 % du PIB en 2026, 5,4 % en 2027, 5,7 % en 2028). Ensuite, le solde hors intérêts est maintenu et le coût du vieillissement ajouté, d'après le Conseil d'orientation des retraites et la Commission. La croissance réelle est de 1,1 % par an et l'inflation de 2 %. Détail : [REFERENCE_PATH](REFERENCE_PATH.md).

Chaque paquet est comparé à une trajectoire calculée avec **les mêmes hypothèses** : bande, IA, prime de risque.

### 3.2 Les 26 leviers et leurs trois niveaux de preuve

| Niveau | Ce que c'est | Exemple |
|---|---|---|
| **T1**, chiffrage statutaire | Un rendement par unité, tiré de sources publiques, multiplié par la taille de la réforme | 1 point de TVA = 7,5 Md€ |
| **T2**, canal macroéconomique | Un effet sur la croissance ou l'emploi | Âge légal, logement, énergie |
| **T3**, économies supposées | Une trajectoire de dépenses fixée par hypothèse, sans modèle | Administration, santé |

Les réformes commencent en 2027. Elles atteignent leur plein effet en 4 ans pour les impôts, 6 ans pour les économies de dépenses, 8 ans pour la croissance (16 ans pour l'impôt sur les sociétés) et 10 ans pour Équinoxe 2025. Chaque baisse d'impôt indique son financement : dette, TVA, CSG, taxe sur le sol ou économies de dépenses.

**La TVA et la CSG sont comptées nettes, partout où elles servent.** Une hausse de TVA perd 3 % de son rendement en fraude. Elle fait aussi monter les prix : l'année suivante, les pensions et prestations indexées reprennent 20 % du rendement (l'Institut des politiques publiques trouve 21 % ; nous retenons une fourchette de 15 à 25 %). Un point de TVA rapporte donc environ 5,8 Md€, et non 7,5. Une hausse de CSG perd 1,2 % en optimisation fiscale ; le travail en moins est déjà compté dans la croissance. Quand la TVA ou la CSG finance une autre mesure, son taux est fixé pour en couvrir tout le coût après ces pertes. Détail : [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md).

**L'impôt sur les sociétés est compté net, lui aussi.** Une hausse perd 20 à 24 % de son rendement, car des entreprises déclarent leurs bénéfices à l'étranger. Une baisse en ramène l'équivalent de 8 à 10 % de son coût. Exemple : 5 points de plus rapportent 9,9 Md€ et non 13,0 ; 5 points de moins coûtent 12,0 Md€ et non 13,0. L'effet sur l'investissement s'ajoute. Détail : [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md).

### 3.3 Les comptes publics

Chaque année, de 2026 à 2056 :
1. **Demande.** Réduire le déficit de 1 € fait d'abord baisser l'activité de 0,45 €. L'effet s'estompe ensuite de 30 % par an.
2. **Offre.** Les réformes et l'IA relèvent durablement le PIB (3.4).
3. **Recettes.** 1 € de PIB en plus améliore le solde de 0,44 € s'il vient de l'offre, et de 0,60 € s'il vient de la demande.
4. **Intérêts.** Les nouveaux emprunts coûtent 3,75 %, plus 3 points de base par point de dette au-dessus de 115,7 % du PIB, sans plafond. Sous ce niveau, le taux baisse, jusqu'à 3,25 % au minimum. La dette ancienne se renouvelle en 8,45 ans en moyenne. Détail : [RISK_PREMIUM](RISK_PREMIUM.md).

La dette ne descend jamais sous zéro : l'excédent restant est affiché à part.

### 3.4 La croissance

Effet sur le PIB en 2040, en %, bande centrale :

<!-- table:croissance -->
| Paquet | Réformes | TVA, CSG et impôt sur le revenu | Emplois liés aux impôts sur le travail | Gains de l'IA |
|---|---|---|---|---|
| Statu quo | 0,00 | 0,00 | 0,00 | +1,80 |
| Consolidation classique | 0,00 | −0,30 | −0,08 | +1,80 |
| Choc d'offre + Réforme de l'État | +1,23 | −0,01 | +0,36 | +2,16 |
| Paquet complet France 2040 | +2,95 | −0,76 | +0,18 | +2,30 |
| Paquet complet — variante bascule chilienne | +2,95 | −0,76 | +0,18 | +2,30 |
<!-- /table:croissance -->

- **Réformes.** Chaque levier a un effet bas, central et haut, atteint en 8 ans (16 ans pour l'impôt sur les sociétés, car l'investissement réagit lentement). Une hausse de TVA, de CSG, d'impôt sur le revenu, de cotisations ou d'impôt sur les sociétés coûte autant de croissance qu'une baisse en rapporte, y compris quand la TVA ou la CSG finance une autre mesure. La taxe sur le sol fait exception (section 7). Les impôts sur le travail (cotisations, CSG, impôt sur le revenu) ont un second effet, sur le nombre d'emplois : un point de coin fiscal en plus élève durablement le chômage de 0,28 point (OCDE, 2006). Chaque emploi créé fait aussi économiser des allocations chômage. La bande prudente retient les gains bas et les coûts hauts ; la bande ambitieuse, l'inverse. Détail et calculs : [GROWTH_EFFECTS](GROWTH_EFFECTS.md).
- **IA.** Les gains de productivité suivent une courbe en S, terminée vers 2044. La France en capte 62 % sans réforme. Les réformes de l'énergie et des permis, et de la protection de l'emploi, relèvent cette part. Aucune source ne chiffre ce lien : l'Atlas montre trois options. Détail : [AI_CAPTURE](AI_CAPTURE.md).

<!-- table:effets-croissance -->
| Réforme | Unité | Bas | Central | Haut | Statut |
|---|---|---|---|---|---|
| Cotisations patronales | % du PIB par point | 0,11 | 0,18 | 0,29 | sourcé |
| CSG | % du PIB par point | 0,14 | 0,24 | 0,38 | sourcé |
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
| Immigration plus qualifiée (intensité 1) | % du PIB | 0 | 0,2 | 0,45 | hypothèse |
<!-- /table:effets-croissance -->

*En % du PIB, pour une baisse d'impôt, une hausse de l'âge légal ou une réforme à pleine intensité. Une hausse de ces impôts a l'effet inverse.*

### 3.5 Les retraites

- **Équinoxe 2025** (paquet complet et variante) : économies sur les pensions les plus élevées, 17,7 Md€ bruts par an à terme (taux de CapiModel, appliqués à la distribution des pensions de la DREES), soit 12,0 Md€ après les impôts perdus, et suppression de l'abattement fiscal de 10 %.
- **Bascule chilienne** (variante, en plus d'Équinoxe 2025) : toutes les cotisations vont sur des comptes individuels dès 2027, tandis que l'État continue de payer les pensions déjà acquises. Le calcul reproduit les flux de CapiModel. Détail : [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) et [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md).

### 3.6 La taxe sur le sol

Deux usages distincts :
- **Remplacement à rendement égal** de la taxe foncière, des droits de mutation, de la taxe sur les résidences secondaires, de l'IFI, et de l'impôt et des prélèvements sociaux sur les loyers et les plus-values immobilières. L'effet sur le budget est supposé nul.
- **Taxe supplémentaire** qui finance les baisses de cotisations. Elle fait baisser la valeur du sol, donc sa propre base : le modèle résout ce cercle exactement. Elle ne peut pas dépasser 92 % de la rente foncière.

### 3.7 Les allègements de cotisations autour du SMIC

L'allègement devient linéaire et s'arrête à 2,5 SMIC au lieu de 3, avec un taux au SMIC réduit de 4,05 points. But : qu'une hausse de salaire coûte moins cher à l'employeur. Le coût, environ 2,1 Md€ par an, est calculé sur la distribution des salaires en équivalent temps plein de l'Insee. L'effet sur le PIB (+0,10 %) vient du scénario central de Bozio et Wasmer (2024) ; son ampleur est incertaine.

### 3.8 Les ménages

Un panel de 40 000 ménages fictifs est calé sur les statistiques publiées. Un ménage sur quatre passe dans `policyengine-fr`, qui calcule ses impôts et prestations avec la législation 2025. La TVA, la taxe supplémentaire sur le sol et l'effet sur les salaires sont ajoutés à part, et leurs totaux calés sur le budget.

**Ce tableau montre qui paie. Il n'alimente pas les comptes publics**, qui viennent des rendements unitaires (3.2). C'est une photographie d'une année, sans changement de comportement.

### 3.9 Hypothèses communes avec l'autre simulateur

Le simulateur budgétaire [`budget_fr_sim_test`](https://github.com/alles-delenda-est/budget_fr_sim_test) porte sur les mêmes impôts. Il est la source des hypothèses communes : rendement de chaque impôt, effets sur la croissance et l'emploi, passage du PIB au budget, durée de la dette, prime de risque. Ce dépôt lit son fichier `economic-assumptions.json` à une version fixée, et ne recopie plus ces valeurs à la main.

Les deux modèles calculent les mêmes réformes simples. Résultats en 2056, une fois les réformes entièrement en place, sous la forme budget_fr_sim_test / France 2040. « Oui » signale un écart de plus de 0,03 (en % pour le PIB, en points de PIB pour le solde), et sa cause.

Deux remarques :
- **Impôt sur le revenu : les deux modèles ne disent pas la même chose.** Une hausse de 10 % n'améliore pas le budget à long terme là-bas, et rapporte 0,04 point de PIB ici, car l'évitement de l'impôt y est supposé plus faible. Aucun paquet n'utilise ce levier.
- **Avant toute réaction, les montants des impôts sont ici 4 à 5 % plus petits.** Les rendements sont exprimés pour le PIB de 2025, mais appliqués ici à celui de 2026 ; et l'IA augmente le PIB auquel ils sont rapportés.

<!-- table:comparaison-moteurs -->
| Réforme | PIB (%) | Solde primaire (points de PIB) | Écart |
|---|---|---|---|
| TVA, taux normal : +1 point | −0,12 / −0,12 | +0,13 / +0,13 | non |
| CSG : +1 point | −0,39 / −0,39 | +0,32 / +0,33 | non |
| Impôt sur le revenu : +10 % | −0,49 / −0,49 | −0,01 / +0,04 | oui : l'évitement de l'impôt y vient de la microsimulation : 24 % du rendement, 11 % ici |
| Impôt sur les sociétés : −5 points | +0,50 / +0,49 | −0,15 / −0,15 | non |
| Impôt sur les sociétés : +5 points | −0,50 / −0,49 | +0,09 / +0,09 | non |
| Cotisations patronales : −1 point | +0,31 / +0,29 | −0,07 / −0,08 | non |
| Assurance chômage : −10 % | +0,32 / +0,31 | +0,26 / +0,24 | non |
| Âge légal : +1 an | +0,50 / +0,49 | +0,38 / +0,35 | non |
| Âge légal : −1 an | −0,50 / −0,49 | −0,35 / −0,33 | non |
| Pensions : 1 point d'indexation en moins, une fois | 0,00 / 0,00 | +0,11 / +0,11 | non |
<!-- /table:comparaison-moteurs -->

Un test échoue si un nouvel écart apparaît.

La trajectoire sans réforme diffère elle aussi (en % du PIB). Le choix d'une trajectoire commune est une décision en attente.

<!-- table:comparaison-trajectoires -->
| Sans réforme | Dette, budget_fr_sim_test | Dette, France 2040 | Solde, budget_fr_sim_test | Solde, France 2040 |
|---|---|---|---|---|
| 2027 | 120,5 | 119,8 | −6,2 | −5,4 |
| 2031 | 135,6 | 128,7 | −8,0 | −6,4 |
| 2036 | 162,6 | 141,7 | −10,7 | −7,2 |
| 2040 | 192,9 | 155,1 | −13,6 | −8,2 |
| 2056 | 481,9 | 263,5 | −41,7 | −18,8 |
<!-- /table:comparaison-trajectoires -->

## 4. Registre des décisions

<!-- table:decisions -->
| Date | Sujet | Choix | Pourquoi | Détail |
|---|---|---|---|---|
| 2026-12-17 | **Trajectoire sans réforme** | Prévision de la Commission européenne à politique inchangée. Le plan du gouvernement n'est montré qu'en comparaison. | Aucune économie non votée n'est comptée. Les objectifs pluriannuels officiels ont été manqués à répétition. | [REFERENCE_PATH](REFERENCE_PATH.md) |
| 2026-12-17 | **Économies de dépenses supposées (T3)** | Comptées à 50 % dans le scénario très pessimiste, et à 0 % dans une variante affichée à côté. | Aucun modèle ne les justifie : ce sont des hypothèses. | ce document |
| 2026-12-17 | **Stabilisation de la dette** | C'est un résultat affiché, jamais une condition imposée au modèle. | La première version supposait que le paquet complet était viable, au lieu de le vérifier. | [REVIEW_2026-12-17](REVIEW_2026-12-17.md) |
| 2026-12-17 | **Abattement de 10 % sur les pensions** | Supprimé dans le paquet complet : environ 5 Md€ par an, selon le chiffrage officiel. | C'est le volet fiscal de la réforme Équinoxe 2025. CapiModel retenait 7 Md€, ce qui n'était pas un choix délibéré. | ce document |
| 2026-12-17 | **Financement de la transition vers la capitalisation** | Emprunt par défaut. Pour la variante chilienne, le lecteur peut choisir une hausse de TVA, la fin des taux réduits (ajoutée le 18 décembre) ou une hausse de CSG. | Une hausse d'impôt évite la dette de transition, mais à des taux jamais observés : environ 45 points de TVA la première année. La fin des taux réduits ne suffit pas, le reste est emprunté. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-18 | **Retraites du paquet complet** | Réforme Équinoxe 2025 seule. La bascule « à la chilienne », qui s'y ajoute, devient une variante de comparaison. | Une fois corrigé un double compte dans CapiModel, la dette de transition chilienne n'est pas remboursée d'ici 2075. Elle ajoute environ 40 points de PIB de dette en 2040. (Ce calcul a été corrigé le 24 décembre : voir plus bas.) | [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) |
| 2026-12-18 | **Prime de risque sur la dette** | 3 points de base par point de dette au-dessus du niveau de fin 2025, active par défaut et sans plafond. Options affichées : 0, 2 et 6. | Valeur centrale de l'étude de la Commission. Aucune source ne justifie l'ancien plafond de 400 points de base. | [RISK_PREMIUM](RISK_PREMIUM.md) |
| 2026-12-18 | **Taux d'intérêt de base** | 3,75 % sur les nouveaux emprunts (3,5 % auparavant). | Taux moyen des émissions 2026 de l'Agence France Trésor : 3,71 %. Reproduit la charge d'intérêts 2027 du budget (environ 91 Md€). | [RISK_PREMIUM](RISK_PREMIUM.md) |
| 2026-12-18 | **TVA ou CSG pour financer la transition** | Rendement, effet de long terme et répartition différents ; même effet à court terme. | Les études se contredisent sur l'écart à court terme : le modèle n'en invente pas. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-19 | **Rendements budgétaires** | Alignés sur budget_fr_sim_test : 7,5 Md€ par point de TVA (au lieu de 5,6), 17 Md€ par point de CSG (au lieu de 11,2), 4,95 Md€ par année d'âge légal (au lieu de 9,5). | Les anciennes valeurs étaient fausses ou mal définies : 11,2 ne couvrait que les revenus d'activité, 9,5 comptait deux années. | ce document |
| 2026-12-19 | **Paramètres et niveaux de preuve** | Un catalogue public indique, pour chaque paramètre qu'il contient, s'il est sourcé ou supposé. Le niveau T1 s'appelle « chiffrage statutaire ». | Les effets budgétaires viennent de rendements unitaires, pas d'une microsimulation ; l'ancien libellé laissait croire l'inverse. | ce document |
| 2026-12-19 | **Plafond de la taxe sur le sol** | Elle ne peut pas prélever plus de 92 % de la rente foncière. Tout manque à gagner est affiché. | Sans plafond, la formule donne des taux absurdes : environ 700 % de la valeur du sol par an à 99,5 % de la rente. | ce document |
| 2026-12-21 | **Tableau des ménages** | Il inclut désormais la TVA, la taxe sur le sol qui finance les baisses de cotisations et l'assurance chômage. Classement par niveau de vie, comme l'Insee. | L'ancien tableau omettait une grande partie des impôts que les ménages paient réellement. | ce document |
| 2026-12-21 | **Baisses de cotisations et salaires** | 50 % de la baisse finit par arriver dans les salaires. Options affichées : 25 % et 75 %. | Les études vont de presque 0 à 100 % : la valeur centrale est une hypothèse. | ce document |
| 2026-12-21 | **Ménages les plus aisés** | Pensions plafonnées à 200 000 € par ménage, loyers calés sur 30 Md€ ; IFI, droits de mutation et taxe sur les résidences secondaires ajoutés (IFI recalé par tranche le 24 décembre). | Le gain affiché pour les 0,1 % les plus aisés venait d'un défaut du panel, pas de la réforme. | ce document |
| 2026-12-22 | **Allègements de cotisations au voisinage du SMIC** | Allègement linéaire jusqu'à 2,5 SMIC, avec un taux au SMIC réduit de 4,05 points : environ 2,1 Md€ par an et +0,10 % de PIB. | Atténue la « smicardisation ». La première définition coûtait en réalité environ 32 Md€, et non 2,4. | ce document |
| 2026-12-22 | **Allègements de cotisations et IA** | Aucun effet sur les gains de l'IA. Le poids de ce levier n'est donné à aucun autre. | Le mécanisme est plausible mais non chiffré, et son gain de productivité est déjà compté. | [AI_CAPTURE](AI_CAPTURE.md) |
| 2026-12-23 | **Réformes et gains de l'IA** | Trois options affichées : sans effet, central, relevé. Le poids de l'assurance chômage passe à la protection de l'emploi. | Aucune source ne chiffre ce lien. La protection de l'emploi est la mieux étayée ; rien ne relie l'indemnisation du chômage à l'adoption de l'IA. | [AI_CAPTURE](AI_CAPTURE.md) |
| 2026-12-23 | **Économies sur les pensions et le chômage** | Comptées après les impôts perdus, au lieu du montant brut. Les taux ont été revus le 24 décembre (voir plus bas). | Une pension plus basse paie moins d'impôt sur le revenu et de CSG. Le modèle comptait l'économie brute, ce qui avantageait le paquet complet d'environ 11 Md€ par an, aux taux d'alors (20 % et 38 %). | ce document |
| 2026-12-23 | **Effets des réformes sur la croissance** | Un effet bas, central et haut par réforme, avec sa source. Les hausses de TVA, de CSG et d'impôt sur le revenu freinent la croissance. | Les anciennes valeurs n'étaient pas documentées, et seules les baisses d'impôt comptaient. Logement, énergie et immigration restent des hypothèses. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-23 | **Impôt sur les sociétés et croissance** | +0,10 % de PIB par point de baisse, au lieu de 0,20. L'Atlas montre aussi 0,04 et 0,20. | 0,20 est le haut de la fourchette retenue : la baisse se paierait entièrement elle-même. | [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md) |
| 2026-12-23 | **Optimisation de l'impôt sur le revenu (à confirmer)** | 11 % d'une hausse est perdue en optimisation fiscale, au lieu de 20 %. | L'ancienne valeur citait par erreur un autre paramètre. L'effet sur l'activité est maintenant compté dans la croissance. Aucun paquet publié n'utilise ce levier. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-23 | **Pensions dans le tableau des ménages** | Le tableau compte maintenant les baisses de pensions d'Équinoxe 2025 et le recul de l'âge légal, après la baisse d'impôt qui les accompagne. | Sans elles, il sous-estimait les pertes des retraités aux pensions élevées. Les salaires gagnés en travaillant plus longtemps ne sont pas comptés. | [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md) |
| 2026-12-23 | **Scénario très pessimiste** | L'ancien « plancher prudent » compte maintenant le coût des hausses de TVA, de CSG et d'impôt sur le revenu pour la croissance, et change de nom. | Il ne retient aucun gain, compte ces coûts au plus haut et la moitié des économies : c'est un cas très défavorable, pas une hypothèse prudente. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-23 | **Part des gains de l'IA captée sans réforme** | Reste à 62 %. Laisser le lecteur la faire varier est reporté. | Elle pèse surtout sur l'écart avec le statu quo, mais la changer modifie tous les chiffres publiés. | [AI_CAPTURE](AI_CAPTURE.md) |
| 2026-12-24 | **Rendement net de la TVA et de la CSG** | Une hausse de TVA perd 3 % en fraude, puis 20 % l'année suivante, car pensions et prestations suivent les prix. Une hausse de CSG perd 1,2 % en optimisation fiscale, au lieu de 3 %. | Le modèle déduisait déjà ces pertes pour la bascule chilienne, mais pas pour les autres hausses. L'Institut des politiques publiques trouve 21 % pour l'indexation. Pour la CSG, l'ancienne valeur comptait deux fois le travail en moins. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-24 | **Impôts perdus quand les pensions baissent** | 21 % de l'économie en général, et 32 % pour Équinoxe 2025, au lieu de 20 % et 38 %. | L'Institut des politiques publiques le calcule à partir des pensions réelles (données administratives) : 21 % pour l'ensemble, 32 % au-dessus de 3 000 € par mois. Les 38 % venaient du barème de l'impôt : c'était une estimation haute. | [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md) |
| 2026-12-24 | **Croissance : énergie et immigration** | Valeurs confirmées : +0,10 % de PIB pour l'énergie et les permis industriels, +0,20 % pour une immigration plus qualifiée, à pleine intensité. | Aucune étude ne tranche : ce sont des hypothèses, placées dans la partie basse ou au milieu des repères disponibles. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-24 | **TVA dans le tableau des ménages** | Les ménages paient 75,8 % du rendement budgétaire, au lieu de 65,1 %. La hausse des pensions et prestations qui suit les prix leur est rendue (20 % du rendement), au même taux pour toutes. | La part de 65,1 % porte sur toute la TVA, alors que le rendement budgétaire exclut celle que paient les administrations. Et le budget comptait déjà la revalorisation, pas le tableau des ménages. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-24 | **Croissance : logement** | La pleine intensité représente 100 000 logements commencés de plus par an, et ajoute 0,08 % au PIB (de 0,05 à 0,60 %), au lieu de 0,40 %. | L'ancienne valeur venait d'une réforme anglaise, sans équivalent en logements pour la France : avec le nouveau calcul, il en faudrait environ 500 000 de plus par an. La nouvelle est celle retenue pour notre autre simulateur : elle compte les actifs qui se rapprochent de meilleurs emplois. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-24 | **Équinoxe 2025 : montant et répartition** | 17,7 Md€ d'économies brutes par an, au lieu de 20,5. Le tableau des ménages répartit la baisse entre tranches de pension selon la DREES : 56 % au-dessus de 4 000 € par mois, au lieu de 73 %. | L'ancien montant venait d'une note de CapiModel, corrigée depuis : son code et les données de la DREES donnent environ 17,7 Md€. Et notre panel de ménages compte trop de pensions élevées. | [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md) |
| 2026-12-24 | **Emplois liés aux impôts sur le travail** | Un point de cotisations patronales en moins ajoute 0,12 % au PIB par les emplois créés ; un point de CSG en plus en retire 0,16 %. Les allocations chômage économisées ou versées sont comptées. | Le modèle ne comptait que les heures travaillées. Ces valeurs, tirées d'une étude de l'OCDE, ont été retenues pour notre autre simulateur le 23 décembre. | [GROWTH_EFFECTS](GROWTH_EFFECTS.md) |
| 2026-12-24 | **Bascule chilienne : coût compté une seule fois** | Seul ce que la bascule change est compté. Deux doublons disparaissent : la part des retraites que l'État paie déjà, et la fin de l'abattement de 10 %. La variante stabilise maintenant la dette en bande centrale. | La trajectoire sans réforme contient déjà les 56 Md€ que l'État ajoute aux cotisations en 2027. La variante garde une dette plus élevée que le paquet complet. Patrick a confirmé le 24 décembre qu'Équinoxe 2025, sans bascule, reste dans le paquet principal. | [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) |
| 2026-12-24 | **Impôt sur les sociétés et bénéfices déplacés** | Une hausse perd 20 à 24 % de son rendement, car des multinationales déplacent leurs bénéfices. Une baisse en ramène l'équivalent de 8 à 10 %. Rien ne revient dans le scénario très pessimiste. | Même règle que notre autre simulateur (décision du 7 décembre). Sans elle, une hausse de 5 points rapportait ici deux fois plus qu'il n'est estimé là-bas. | [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md) |
| 2026-12-24 | **Impôt sur les sociétés : un effet plus lent** | L'effet sur la croissance met 16 ans à être complet, au lieu de 8. Il commence un an après la réforme. | Les entreprises adaptent leurs investissements lentement. Dans Mésange, le modèle du Trésor et de l'Insee, 62 % de l'effet est là après 10 ans ; ici, 60 %. Même règle dans notre autre simulateur. | [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md) |
| 2026-12-24 | **Panel de ménages : capital, loyers, IFI et patrimoine (à confirmer)** | Revenus du capital calés sur 80 Md€ (base PFU, 50 % aux 0,1 %), loyers passés au régime réel (30 Md€ nets), IFI calé par tranche (186 094 foyers, 2 159 M€) et patrimoine séparé entre immobilier et financier (asymptote immobilière 20 %). | Le panel portait 266 Md€ de revenus du capital et ~78 000 redevables IFI trop riches ; le foncier suivait à tort le patrimoine total. | ce document |
<!-- /table:decisions -->

## 5. Ce que le lecteur peut faire varier

| Choix | Options | Par défaut |
|---|---|---|
| Paquet de réformes | Les cinq paquets de la section 2 | Paquet complet |
| Bande d'incertitude | Prudent, central, ambitieux | Central |
| Financement de la transition des retraites (variante chilienne) | Emprunt, TVA, fin des taux réduits, CSG | Emprunt |
| Baisses de cotisations transmises aux salaires (paquets qui les baissent) | 25 %, 50 %, 75 % | 50 % |

Le réglage des leviers eux-mêmes n'est pas modifiable. L'Atlas affiche aussi, sans qu'il faille choisir : le scénario très pessimiste, avec et sans économies, quatre primes de risque, trois effets des réformes sur les gains de l'IA, trois effets de l'impôt sur les sociétés sur le PIB et la trajectoire officielle du gouvernement.

## 6. Hypothèses non sourcées

Aucune étude ne donne directement ces valeurs. Les autres paramètres du catalogue ont une source, indiquée dans l'Atlas.

<!-- table:hypotheses -->
| Hypothèse | Valeur | Bornes plausibles |
|---|---|---|
| Coût statique refonte pente RGDU | 2,14 Md€ | 1 à 3,2 |
| Économies progressives Équinoxe 2025 | 17,7 Md€ | 16,6 à 20,5 |
| Facteur de coût de transition Suède NDC+PPM | 0,45 part cotis. détournées | 0,25 à 0,7 |
| Bénéfices ramenés en France par une baisse de l'IS | 0,5 part de ce qu'une hausse ferait partir | 0 à 1 |
| Économie administrative T3 par unité (#20) | 4,2 Md€/unité | 2 à 5 |
| Sensibilité ONDAM T3 (#21) | 6 Md€/pp | 4,5 à 7 |
| Réallocation régalien / éducation T3 (#22) | 3,5 Md€/unité | 1,5 à 4,5 |
| Part des économies supposées réalisée dans le scénario très pessimiste | 0,5 part réalisée | 0 à 1 |
| Effet sur le PIB par l'emploi : TVA, taux normal | 0 % du PIB par point | 0 à 0,08 |
| Effet d'offre durable de la refonte RGDU (intensité 1) | 0,1 % du PIB | 0,03 à 0,2 |
| Effet sur le PIB : 100 000 logements de plus par an (intensité 1) | 0,08 % du PIB | 0,05 à 0,6 |
| Effet sur le PIB : énergie et permis industriels, hors IA (intensité 1) | 0,1 % du PIB | 0 à 0,3 |
| Effet sur le PIB : immigration plus qualifiée (intensité 1) | 0,2 % du PIB | 0 à 0,45 |
| Captation des gains de l'IA sans réforme (Φ) | 0,62 part du gain frontière | 0,5 à 0,83 |
| Plafond de captation des gains de l'IA (Φ) | 0,85 part du gain frontière | 0,83 à 0,95 |
| Poids de l'énergie & des permis (#24) dans la captation de l'IA | 0,5 part de la hausse de Φ | 0 à 0,65 |
| Poids de l'assurance chômage (#11) dans la captation de l'IA | 0 part de la hausse de Φ | 0 à 0,25 |
| Poids de la protection de l'emploi (#10) dans la captation de l'IA | 0,325 part de la hausse de Φ | 0 à 0,5 |
| Garde numérique d'absorption maximale de rente foncière | 0,92 part de r_land × V0 | 0,8 à 0,95 |
| Revenus de capitaux mobiliers et plus-values mobilières déclarés (base PFU) | 80 Md€ | 68 à 89 |
| Part des revenus du capital reçue par les 0,1 % de ménages aux plus hauts revenus | 0,5 part | 0,45 à 0,55 |
| Part asymptotique de l'immobilier dans le très haut patrimoine net | 0,2 part | 0,15 à 0,3 |
| Transmission aux salaires d'une baisse de cotisations employeurs (long terme) | 0,5 part de l'économie employeur | 0 à 1 |
<!-- /table:hypotheses -->

## 7. Limites à connaître avant de citer un chiffre

**1. Les effets des réformes sur la croissance restent incertains.** Sans eux, la dette du paquet complet en 2040 serait d'environ 87 % du PIB au lieu de 74 %.
- **Trois valeurs sont surtout des hypothèses** : logement (un calcul où la part de ceux qui déménagent pour un emploi est supposée), énergie et permis industriels (aucune étude trouvée), immigration plus qualifiée (deux études se contredisent). Sans elles, la dette de 2040 serait d'environ 76 %.
- **Logement** : la pleine intensité représente 100 000 logements commencés de plus par an, contre environ 320 000 aujourd'hui. Les loyers des nouveaux logements ne sont pas comptés : ils augmenteraient le PIB, mais presque pas les recettes.
- Pour l'impôt sur les sociétés, la fourchette retenue va de 0,04 à 0,20 % de PIB par point ; quelques études sortent de cet intervalle. L'Atlas montre trois valeurs : la dette de 2040 va de 73,5 à 74,4 %.
- **Certaines hausses d'impôt sont supposées ne pas freiner la croissance** : la taxe sur le sol (la quantité de sol est fixe) et la suppression de l'abattement de 10 % des retraités. Dans le paquet complet, elles rapportent environ 31 Md€ par an.
- Rien n'est compté non plus pour la fiscalité du capital (PFU) et les baisses de dépenses publiques, y compris d'éducation.

**2. Après 2028, la trajectoire sans réforme est une extrapolation.** La croissance y est constante. La Commission prévoit moins à court terme.

**3. La prime de risque est progressive.** Une crise de confiance serait plus brutale. Le modèle n'en simule pas.

**4. Le tableau des ménages omet la baisse des services publics et les salaires gagnés en travaillant plus longtemps.** Pour la TVA, il compte ce que les ménages paient (75,8 % du rendement budgétaire), puis la hausse des pensions et prestations qui suit celle des prix (20 % du rendement). Cette hausse arrive avec un an de retard : la première année, la perte est plus forte que dans le tableau. Elle est comptée avant impôt, et la hausse du SMIC, qui suit aussi les prix, est omise. Le panel n'a ni aides au logement ni allocation aux adultes handicapés : les plus modestes récupèrent donc un peu plus que dans le tableau. Il compte aussi trop de pensions élevées, donc le dernier dixième y récupère trop. Pour Équinoxe 2025, la baisse est répartie entre tranches de pension selon les données de la DREES. En proportion du revenu, le neuvième dixième perd plus que le dernier (−8,7 % contre −6,9 %) ; en euros, le dernier perd bien plus (environ 2 530 € contre 690 € pour Équinoxe 2025). Cet ordre dépend de la part des pensions supérieures à 4 000 € par mois (détail avant recalage du haut de distribution : [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md)).

**5. Le panel de ménages est synthétique.** Les revenus du capital (base PFU, ~80 Md€), les loyers nets (30 Md€ au régime réel), l'IFI (186 094 redevables, 2,2 Md€, calé par tranche) et le partage immobilier/financier du patrimoine sont calés sur la DGFiP et l'Insee. Limites restantes : les plus hauts salaires du panel semblent surestimés (~0,96 M€ contre ~0,37 M€ pour le top 0,1 % selon la DGFiP), les revenus financiers hors PFU (assurance-vie, PEA, livrets) ne sont pas inclus dans la base de CSG du tableau ménages (13,0 contre 17,0 Md€/pt au budget), et le taux fixe `S3_IFI` (1,34 %) dans `policyengine-fr` laisse un déficit d'environ 3,4 Md€ sur le panel une fois les loyers nets exonérés au régime réel.

**6. Les retraites reproduisent une seule configuration de CapiModel.** D'autres rendements ou une autre démographie demanderaient un nouveau calage.

**7. La part des économies sur les pensions perdue en impôts est une moyenne** : 21 % en général, 32 % pour Équinoxe 2025. Ces valeurs viennent de calculs de l'Institut des politiques publiques sur les pensions réelles (données administratives) : 21 % pour l'ensemble, environ 26 % au-dessus de 2 000 € par mois et 32 % au-dessus de 3 000 €. Pour Équinoxe 2025, le calcul par ménage de `policyengine-fr` donne 37 %, mais c'est une estimation haute : dans le panel, les retraités aux pensions élevées ont souvent d'autres revenus. Pour l'assurance chômage, `policyengine-fr` mesure plutôt 35 %. L'économie due au recul de l'âge légal n'est pas réduite : son effet total, croissance comprise, a été calé sur les simulations du Conseil d'orientation des retraites.

**8. Le principal avantage attendu de la réforme des allègements n'est pas modélisé** : une meilleure progression des salaires.

**9. La répartition entre État, Sécurité sociale et collectivités est fixe** (78 %, 14 % et 8 % du solde). Elle ne dit rien de l'effet réel d'une réforme sur chacun.

## 8. Questions ouvertes

- Pour les impôts sur le travail, comparer avec les réactions de l'offre de travail de `policyengine-fr`.
- Laisser le lecteur faire varier la part des gains de l'IA captée sans réforme (reporté).
- Calibrer les plus hauts salaires du panel sur les données fiscales (les revenus du capital, les loyers, l'IFI et le partage immobilier/financier du patrimoine sont calés).
- Ajouter les tests de résistance de la Commission sur les taux d'intérêt.
- Vérifications de sources restantes : [OPEN_CALIBRATION_ITEMS](OPEN_CALIBRATION_ITEMS.md).

## 9. Notes techniques

En anglais, avec sources et exemples chiffrés :

| Note | Contenu |
|---|---|
| [REFERENCE_PATH](REFERENCE_PATH.md) | Trajectoire sans réforme, optimisme des prévisions officielles |
| [RISK_PREMIUM](RISK_PREMIUM.md) | Prime de risque et taux d'intérêt de base |
| [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) | Bascule chilienne, calage sur CapiModel |
| [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) | Financer la transition par la TVA ou la CSG |
| [GROWTH_EFFECTS](GROWTH_EFFECTS.md) | Effets des réformes sur la croissance : valeurs, sources, exemple chiffré |
| [HOUSEHOLD_PENSION_CUTS](HOUSEHOLD_PENSION_CUTS.md) | Baisses de pensions dans le tableau des ménages : méthode, exemple chiffré |
| [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md) | Effet de l'impôt sur les sociétés et des impôts de production sur le PIB : revue des études |
| [INCOME_TAX_RESPONSE](INCOME_TAX_RESPONSE.md) | Part d'une hausse de l'impôt sur le revenu perdue en optimisation : revue des études et proposition (10 %), à trancher |
| [AI_CAPTURE](AI_CAPTURE.md) | Part des gains de l'IA captée par la France |
| [OPEN_CALIBRATION_ITEMS](OPEN_CALIBRATION_ITEMS.md) | Sources à vérifier avant publication |
| [SPEC_V1](SPEC_V1.md) | Spécification d'origine (17 décembre 2026) |
| [REVIEW_2026-12-17](REVIEW_2026-12-17.md) | Revue externe et corrections |
| [ECOSYSTEM_STATUS](ECOSYSTEM_STATUS.md) | État des dépôts liés |
