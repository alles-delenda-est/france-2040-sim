# France 2040 : méthodologie complète

*Version résumée : section « Méthode et principaux choix » de l'Atlas. Les tableaux de résultats, d'hypothèses et de décisions de ce document sont générés à partir des chiffres publiés ; un test échoue s'ils ne sont plus à jour.*

**Sommaire** : [1. La question](#1-la-question) · [2. Résultats](#2-résultats) · [3. Le calcul](#3-comment-le-calcul-fonctionne) · [4. Décisions](#4-registre-des-décisions) · [5. Ce que le lecteur peut faire varier](#5-ce-que-le-lecteur-peut-faire-varier) · [6. Hypothèses](#6-hypothèses-non-sourcées) · [7. Limites](#7-limites-à-connaître-avant-de-citer-un-chiffre) · [8. Questions ouvertes](#8-questions-ouvertes) · [9. Notes techniques](#9-notes-techniques)

## 1. La question

Que changerait chaque paquet de réformes aux comptes publics et aux ménages d'ici 2056, **par rapport à une France sans réforme** ?

Ce n'est pas une prévision. Les écarts entre paquets sont plus fiables que les niveaux, et les niveaux de 2040 plus fiables que ceux de 2056.

## 2. Résultats

Solde public / dette publique, en % du PIB. Transition des retraites financée par l'emprunt.

<!-- table:resultats -->
| Paquet | Central, 2040 | Central, 2056 | Plancher prudent, 2056 | Test sans économies, 2056 | Dette stabilisée (central / plancher) |
|---|---|---|---|---|---|
| Statu quo | −8,2 % / 155,1 % | −18,8 % / 263,5 % | −25,1 % / 313,2 % | −25,1 % / 313,2 % | non / non |
| Consolidation classique | −5,6 % / 135,3 % | −10,1 % / 183,2 % | −16,5 % / 243,1 % | −19,2 % / 265,8 % | non / non |
| Choc d'offre + Réforme de l'État | −4,4 % / 124,7 % | −6,8 % / 148,3 % | −20,9 % / 280,1 % | −25,7 % / 317,8 % | non / non |
| Paquet complet France 2040 | +3,1 % / 63,7 % | +4,3 % / 0,0 % | −3,5 % / 109,7 % | −9,0 % / 172,2 % | oui / non |
| Paquet complet — variante bascule chilienne | +0,7 % / 101,0 % | −1,6 % / 49,5 % | −15,5 % / 218,7 % | −26,2 % / 309,0 % | oui / non |
<!-- /table:resultats -->

- **Central** : hypothèses centrales, avec les gains de l'IA.
- **Plancher prudent** : aucun gain de l'IA, aucun effet des réformes sur la croissance, et la moitié seulement des économies de dépenses supposées.
- **Test sans économies** : le même plancher, avec zéro économie de dépenses supposée.
- **Dette stabilisée** : déficit d'au plus 3 % du PIB en 2056, et dette de 2056 au plus 0,5 point au-dessus de celle de 2051. Ce n'est pas un test de soutenabilité à long terme.

Ce qu'il faut en retenir :
- En bande centrale, le paquet complet stabilise la dette, même sans aucune économie de dépenses (70 % du PIB en 2056). Ce résultat repose alors sur les effets de croissance : sans eux non plus, la dette n'est plus stabilisée (environ 131 %).
- Dans le plancher prudent, qui compte la moitié des économies supposées, **il ne la stabilise pas**. Il faudrait qu'environ 56 % de ces économies se réalisent.
- La bascule chilienne, ajoutée à Équinoxe, alourdit la dette dans tous les cas.
- Sans réforme, la dette dépasse 200 % du PIB. À ce niveau, les taux d'intérêt du modèle sont extrapolés hors des données observées.

*(Seuils calculés le 23 décembre 2026.)*

### Effet sur les ménages (paquet complet, bande centrale)

Variation du revenu disponible, par décile de niveau de vie, réformes pleinement en place.

> **Ce tableau est incomplet.** Il ne compte ni les réductions de pensions d'Équinoxe (20,5 Md€ par an à terme), ni le recul de l'âge légal. Il sous-estime donc les pertes des retraités aux pensions élevées.

<!-- table:menages -->
| Groupe | Effet direct | Long terme, salaires compris |
|---|---|---|
| D1 | −5,2 % | −5,0 % |
| D2 | −5,1 % | −4,6 % |
| D3 | −5,2 % | −4,5 % |
| D4 | −4,7 % | −4,0 % |
| D5 | −5,0 % | −4,1 % |
| D6 | −5,6 % | −4,7 % |
| D7 | −6,1 % | −5,4 % |
| D8 | −6,3 % | −5,5 % |
| D9 | −6,7 % | −6,0 % |
| D10 | −5,4 % | −4,7 % |
| 1 % les plus aisés | −4,4 % | −3,6 % |
| 0,1 % les plus aisés | −3,5 % | −2,7 % |
<!-- /table:menages -->

L'effet direct attribue chaque impôt à celui qui le doit, et la TVA aux consommateurs. Le long terme ajoute 50 % des baisses de cotisations employeurs, supposées passer dans les salaires (25 % ou 75 % au choix dans l'Atlas). Les économies sur les services publics ne sont pas réparties entre les ménages.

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

Les réformes commencent en 2027. Elles atteignent leur plein effet en 4 ans pour les impôts, 6 ans pour les économies de dépenses, 8 ans pour la croissance et 10 ans pour Équinoxe. Chaque baisse d'impôt indique son financement : dette, TVA, CSG, taxe sur le sol ou économies de dépenses.

### 3.3 Les comptes publics

Chaque année, de 2026 à 2056 :
1. **Demande.** Réduire le déficit de 1 € fait d'abord baisser l'activité de 0,45 €. L'effet s'estompe ensuite de 30 % par an.
2. **Offre.** Les réformes et l'IA relèvent durablement le PIB (3.4).
3. **Recettes.** 1 € de PIB en plus améliore le solde de 0,44 € s'il vient de l'offre, et de 0,60 € s'il vient de la demande.
4. **Intérêts.** Les nouveaux emprunts coûtent 3,75 %, plus 3 points de base par point de dette au-dessus de 115,7 % du PIB, sans plafond. Sous ce niveau, le taux baisse, jusqu'à 3,25 % au minimum. La dette ancienne se renouvelle en 8,45 ans en moyenne. Détail : [RISK_PREMIUM](RISK_PREMIUM.md).

La dette ne descend jamais sous zéro : l'excédent restant est affiché à part.

### 3.4 La croissance

Gain de PIB en 2040, bande centrale :

<!-- table:croissance -->
| Paquet | Réformes, % du PIB | Gains de l'IA, % du PIB |
|---|---|---|
| Statu quo | 0,00 | 1,80 |
| Consolidation classique | 0,00 | 1,80 |
| Choc d'offre + Réforme de l'État | 2,26 | 2,16 |
| Paquet complet France 2040 | 4,00 | 2,30 |
| Paquet complet — variante bascule chilienne | 4,00 | 2,30 |
<!-- /table:croissance -->

- **Réformes.** Chaque levier a un coefficient fixe, multiplié par 0,65, 1 ou 1,35 selon la bande. Leurs limites sont importantes : voir la section 7.
- **IA.** Les gains de productivité suivent une courbe en S, terminée vers 2044. La France en capte 62 % sans réforme. Les réformes de l'énergie et des permis, et de la protection de l'emploi, relèvent cette part. Aucune source ne chiffre ce lien : l'Atlas montre trois options. Détail : [AI_CAPTURE](AI_CAPTURE.md).

### 3.5 Les retraites

- **Équinoxe** (paquet complet et variante) : économies sur les pensions les plus élevées, 20,5 Md€ bruts par an à terme (hypothèse reprise de CapiModel), soit 12,7 Md€ après les impôts perdus, et suppression de l'abattement fiscal de 10 %.
- **Bascule chilienne** (variante, en plus d'Équinoxe) : toutes les cotisations vont sur des comptes individuels dès 2027, tandis que l'État continue de payer les pensions déjà acquises. Le calcul reproduit les flux de CapiModel. Détail : [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) et [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md).

### 3.6 La taxe sur le sol

Deux usages distincts :
- **Remplacement à rendement égal** de la taxe foncière, des droits de mutation, de la taxe sur les résidences secondaires, de l'IFI, et de l'impôt et des prélèvements sociaux sur les loyers et les plus-values immobilières. L'effet sur le budget est supposé nul.
- **Taxe supplémentaire** qui finance les baisses de cotisations. Elle fait baisser la valeur du sol, donc sa propre base : le modèle résout ce cercle exactement. Elle ne peut pas dépasser 92 % de la rente foncière.

### 3.7 Les allègements de cotisations autour du SMIC

L'allègement devient linéaire et s'arrête à 2,5 SMIC au lieu de 3, avec un taux au SMIC réduit de 4,05 points. But : qu'une hausse de salaire coûte moins cher à l'employeur. Le coût, environ 2,1 Md€ par an, est calculé sur la distribution des salaires en équivalent temps plein de l'Insee. L'effet sur le PIB (+0,10 %) vient du scénario central de Bozio et Wasmer (2024) ; son ampleur est incertaine.

### 3.8 Les ménages

Un panel de 40 000 ménages fictifs est calé sur les statistiques publiées. Un ménage sur quatre passe dans `policyengine-fr`, qui calcule ses impôts et prestations avec la législation 2025. La TVA, la taxe supplémentaire sur le sol et l'effet sur les salaires sont ajoutés à part, et leurs totaux calés sur le budget.

**Ce tableau montre qui paie. Il n'alimente pas les comptes publics**, qui viennent des rendements unitaires (3.2). C'est une photographie d'une année, sans changement de comportement.

## 4. Registre des décisions

<!-- table:decisions -->
| Date | Sujet | Choix | Pourquoi | Détail |
|---|---|---|---|---|
| 2026-12-17 | **Trajectoire sans réforme** | Prévision de la Commission européenne à politique inchangée. Le plan du gouvernement n'est montré qu'en comparaison. | Aucune économie non votée n'est comptée. Les objectifs pluriannuels officiels ont été manqués à répétition. | [REFERENCE_PATH](REFERENCE_PATH.md) |
| 2026-12-17 | **Économies de dépenses supposées (T3)** | Comptées à 50 % dans le plancher prudent, et à 0 % dans un test de résistance affiché à côté. | Aucun modèle ne les justifie : ce sont des hypothèses. | ce document |
| 2026-12-17 | **Stabilisation de la dette** | C'est un résultat affiché, jamais une condition imposée au modèle. | La première version supposait que le paquet complet était viable, au lieu de le vérifier. | [REVIEW_2026-12-17](REVIEW_2026-12-17.md) |
| 2026-12-17 | **Abattement de 10 % sur les pensions** | Supprimé dans le paquet complet : environ 5 Md€ par an, selon le chiffrage officiel. | C'est le volet fiscal de la réforme Équinoxe. CapiModel retenait 7 Md€, ce qui n'était pas un choix délibéré. | ce document |
| 2026-12-17 | **Financement de la transition vers la capitalisation** | Emprunt par défaut. Pour la variante chilienne, le lecteur peut choisir une hausse de TVA, la fin des taux réduits (ajoutée le 18 décembre) ou une hausse de CSG. | Une hausse d'impôt évite la dette de transition, mais à des taux jamais observés : environ 51 points de TVA la première année. La fin des taux réduits ne suffit pas, le reste est emprunté. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-18 | **Retraites du paquet complet** | Réforme Équinoxe seule. La bascule « à la chilienne », qui s'y ajoute, devient une variante de comparaison. | Une fois corrigé un double compte dans CapiModel, la dette de transition chilienne n'est pas remboursée d'ici 2075. Elle ajoute environ 40 points de PIB de dette en 2040. | [PENSION_TRANSITION_CALIBRATION](PENSION_TRANSITION_CALIBRATION.md) |
| 2026-12-18 | **Prime de risque sur la dette** | 3 points de base par point de dette au-dessus du niveau de fin 2025, active par défaut et sans plafond. Options affichées : 0, 2 et 6. | Valeur centrale de l'étude de la Commission. Aucune source ne justifie l'ancien plafond de 400 points de base. | [RISK_PREMIUM](RISK_PREMIUM.md) |
| 2026-12-18 | **Taux d'intérêt de base** | 3,75 % sur les nouveaux emprunts (3,5 % auparavant). | Taux moyen des émissions 2026 de l'Agence France Trésor : 3,71 %. Reproduit la charge d'intérêts 2027 du budget (environ 91 Md€). | [RISK_PREMIUM](RISK_PREMIUM.md) |
| 2026-12-18 | **TVA ou CSG pour financer la transition** | Rendement, effet de long terme et répartition différents ; même effet à court terme. | Les études se contredisent sur l'écart à court terme : le modèle n'en invente pas. | [TRANSITION_TAX_FINANCING](TRANSITION_TAX_FINANCING.md) |
| 2026-12-19 | **Rendements budgétaires** | Alignés sur budget_fr_sim_test : 7,5 Md€ par point de TVA (au lieu de 5,6), 17 Md€ par point de CSG (au lieu de 11,2), 4,95 Md€ par année d'âge légal (au lieu de 9,5). | Les anciennes valeurs étaient fausses ou mal définies : 11,2 ne couvrait que les revenus d'activité, 9,5 comptait deux années. | ce document |
| 2026-12-19 | **Paramètres et niveaux de preuve** | Un catalogue public indique, pour chaque paramètre qu'il contient, s'il est sourcé ou supposé. Le niveau T1 s'appelle « chiffrage statutaire ». | Les effets budgétaires viennent de rendements unitaires, pas d'une microsimulation ; l'ancien libellé laissait croire l'inverse. | ce document |
| 2026-12-19 | **Plafond de la taxe sur le sol** | Elle ne peut pas prélever plus de 92 % de la rente foncière. Tout manque à gagner est affiché. | Sans plafond, la formule donne des taux absurdes : environ 700 % de la valeur du sol par an à 99,5 % de la rente. | ce document |
| 2026-12-21 | **Tableau des ménages** | Il inclut désormais la TVA, la taxe sur le sol qui finance les baisses de cotisations et l'assurance chômage. Classement par niveau de vie, comme l'Insee. Les baisses de pensions d'Équinoxe n'y sont pas. | L'ancien tableau omettait une grande partie des impôts que les ménages paient réellement. | ce document |
| 2026-12-21 | **Baisses de cotisations et salaires** | 50 % de la baisse finit par arriver dans les salaires. Options affichées : 25 % et 75 %. | Les études vont de presque 0 à 100 % : la valeur centrale est une hypothèse. | ce document |
| 2026-12-21 | **Ménages les plus aisés** | Pensions plafonnées à 200 000 € par ménage, loyers calés sur 30 Md€ ; IFI, droits de mutation et taxe sur les résidences secondaires ajoutés. | Le gain affiché pour les 0,1 % les plus aisés venait d'un défaut du panel, pas de la réforme. | ce document |
| 2026-12-22 | **Allègements de cotisations au voisinage du SMIC** | Allègement linéaire jusqu'à 2,5 SMIC, avec un taux au SMIC réduit de 4,05 points : environ 2,1 Md€ par an et +0,10 % de PIB. | Atténue la « smicardisation ». La première définition coûtait en réalité environ 32 Md€, et non 2,4. | ce document |
| 2026-12-22 | **Allègements de cotisations et IA** | Aucun effet sur les gains de l'IA. Le poids de ce levier n'est donné à aucun autre. | Le mécanisme est plausible mais non chiffré, et son gain de productivité est déjà compté. | [AI_CAPTURE](AI_CAPTURE.md) |
| 2026-12-23 | **Réformes et gains de l'IA** | Trois options affichées : sans effet, central, relevé. Le poids de l'assurance chômage passe à la protection de l'emploi. | Aucune source ne chiffre ce lien. La protection de l'emploi est la mieux étayée ; rien ne relie l'indemnisation du chômage à l'adoption de l'IA. | [AI_CAPTURE](AI_CAPTURE.md) |
| 2026-12-23 | **Économies sur les pensions et le chômage** | Comptées après les impôts perdus : 20 % en moins en général, 38 % en moins sur les pensions élevées que vise Équinoxe. | Une pension plus basse paie moins d'impôt sur le revenu et de CSG. Le modèle comptait l'économie brute, ce qui avantageait le paquet complet d'environ 11 Md€ par an. | ce document |
| 2026-12-23 | **Part des gains de l'IA captée sans réforme** | Reste à 62 %. Laisser le lecteur la faire varier est reporté. | Elle pèse surtout sur l'écart avec le statu quo, mais la changer modifie tous les chiffres publiés. | [AI_CAPTURE](AI_CAPTURE.md) |
<!-- /table:decisions -->

## 5. Ce que le lecteur peut faire varier

| Choix | Options | Par défaut |
|---|---|---|
| Paquet de réformes | Les cinq paquets de la section 2 | Paquet complet |
| Bande d'incertitude | Prudent, central, ambitieux | Central |
| Financement de la transition des retraites (variante chilienne) | Emprunt, TVA, fin des taux réduits, CSG | Emprunt |
| Baisses de cotisations transmises aux salaires (paquets qui les baissent) | 25 %, 50 %, 75 % | 50 % |

Le réglage des leviers eux-mêmes n'est pas modifiable. L'Atlas affiche aussi, sans qu'il faille choisir : le plancher prudent, le test sans économies, quatre primes de risque, trois effets des réformes sur les gains de l'IA et la trajectoire officielle du gouvernement.

## 6. Hypothèses non sourcées

Aucune étude ne donne directement ces valeurs. Les autres paramètres du catalogue ont une source, indiquée dans l'Atlas. Le catalogue est lui-même incomplet : il ne contient pas les effets sur la croissance décrits en section 7.

<!-- table:hypotheses -->
| Hypothèse | Valeur | Bornes plausibles |
|---|---|---|
| Coût statique refonte pente RGDU | 2,14 Md€ | 1 à 3,2 |
| Effet d'offre durable de la refonte RGDU (intensité 1) | 0,1 % du PIB | 0,03 à 0,2 |
| Économies progressives Équinoxe | 20,5 Md€ | 14 à 24 |
| Facteur de coût de transition Suède NDC+PPM | 0,45 part cotis. détournées | 0,25 à 0,7 |
| Économie administrative T3 par unité (#20) | 4,2 Md€/unité | 2 à 5 |
| Sensibilité ONDAM T3 (#21) | 6 Md€/pp | 4,5 à 7 |
| Réallocation régalien / éducation T3 (#22) | 3,5 Md€/unité | 1,5 à 4,5 |
| Taux de réalisation T3 au plancher prudent | 0,5 part réalisée | 0 à 1 |
| Multiplicateur d'élasticités — bande Prudente | 0,65 × élasticité centrale | 0,5 à 0,75 |
| Multiplicateur d'élasticités — bande Centrale | 1 × élasticité centrale | 1 à 1 |
| Multiplicateur d'élasticités — bande Ambitieuse | 1,35 × élasticité centrale | 1,25 à 1,5 |
| Captation des gains de l'IA sans réforme (Φ) | 0,62 part du gain frontière | 0,5 à 0,83 |
| Plafond de captation des gains de l'IA (Φ) | 0,85 part du gain frontière | 0,83 à 0,95 |
| Poids de l'énergie & des permis (#24) dans la captation de l'IA | 0,5 part de la hausse de Φ | 0 à 0,65 |
| Poids de l'assurance chômage (#11) dans la captation de l'IA | 0 part de la hausse de Φ | 0 à 0,25 |
| Poids de la protection de l'emploi (#10) dans la captation de l'IA | 0,325 part de la hausse de Φ | 0 à 0,5 |
| Garde numérique d'absorption maximale de rente foncière | 0,92 part de r_land × V0 | 0,8 à 0,95 |
| Valeur déclarée à l'IFI en part de la valeur de marché du patrimoine immobilier | 0,345 part | 0,3 à 0,62 |
| Transmission aux salaires d'une baisse de cotisations employeurs (long terme) | 0,5 part de l'économie employeur | 0 à 1 |
<!-- /table:hypotheses -->

## 7. Limites à connaître avant de citer un chiffre

**1. Les effets des réformes sur la croissance sont mal documentés.** C'est la limite la plus importante. Ces coefficients sont fixés dans le code et absents du catalogue des paramètres (sauf celui des allègements autour du SMIC). Des études sont citées pour chaque levier, mais pas la façon d'en tirer la valeur. Sans eux, la dette du paquet complet en 2040 serait d'environ 85 % du PIB au lieu de 64 %. Le plancher prudent n'en compte aucun.

| Effet sur le PIB, en % | France 2040 | `budget_fr_sim_test` : bas / central / haut |
|---|---|---|
| Cotisations patronales, −1 point | +0,22 | +0,11 / +0,18 / +0,29 |
| Assurance chômage, −1 % | +0,03 | +0,02 / +0,03 / +0,05 |
| Âge légal, +1 an | +0,38 | +0,30 / +0,50 / +0,70 |
| Impôt sur les sociétés et de production, −1 point (2,6 Md€) | +0,20 | +0,02 / +0,04 / +0,09 |
| TVA, +1 point | non compté | −0,07 / −0,12 / −0,19 |
| CSG, +1 point | non compté | −0,14 / −0,24 / −0,38 |
| Permis de construire, pleine intensité | +0,65 | pas d'équivalent |
| Énergie, pleine intensité | +0,45 | pas d'équivalent |
| Immigration, pleine intensité | +0,30 | pas d'équivalent |

Dans les paquets, les hausses de TVA et de CSG ne freinent donc pas la croissance à long terme, alors que les baisses d'impôt la stimulent. (Ce coût est en revanche compté quand la TVA ou la CSG finance la transition chilienne.)

Avec les valeurs centrales de `budget_fr_sim_test`, coût des hausses compris, la dette du paquet complet en 2040 augmenterait de 4 à 5 points de PIB, et de 11 à 12 points en retirant aussi les trois effets sans équivalent. Dans les deux cas, elle resterait stabilisée en bande centrale (calculs du 23 décembre 2026).

Pour l'impôt sur les sociétés, une [revue des études](CORPORATE_TAX_EFFECT.md) ne retient aucune des deux valeurs : elle propose +0,10 par point, dans une fourchette de 0,04 à 0,20. Cette valeur n'est pas encore adoptée. Elle ajouterait environ 1 point de dette au paquet complet en 2040, sans changer de conclusion.

**2. Après 2028, la trajectoire sans réforme est une extrapolation.** La croissance y est constante. La Commission prévoit moins à court terme.

**3. La prime de risque est progressive.** Une crise de confiance serait plus brutale. Le modèle n'en simule pas.

**4. Le tableau des ménages omet des mesures importantes** : réductions de pensions d'Équinoxe, recul de l'âge légal, services publics.

**5. Le panel de ménages est synthétique.** Il compte trop peu de redevables de l'IFI, et trop riches : l'effet de sa suppression est surestimé en haut de la distribution. Une correction est en préparation.

**6. Les retraites reproduisent une seule configuration de CapiModel.** D'autres rendements ou une autre démographie demanderaient un nouveau calage.

**7. La part des économies sur les pensions perdue en impôts est une moyenne** : 20 % en général, 38 % pour les pensions élevées que vise Équinoxe. Elle ne tient pas compte des autres mesures d'un même paquet, comme la suppression de l'abattement de 10 %. Pour l'assurance chômage, `policyengine-fr` mesure plutôt 35 %. L'économie due au recul de l'âge légal n'est pas réduite : son effet total, croissance comprise, a été calé sur les simulations du Conseil d'orientation des retraites.

**8. Le principal avantage attendu de la réforme des allègements n'est pas modélisé** : une meilleure progression des salaires.

**9. La répartition entre État, Sécurité sociale et collectivités est fixe** (78 %, 14 % et 8 % du solde). Elle ne dit rien de l'effet réel d'une réforme sur chacun.

## 8. Questions ouvertes

- Remplacer les coefficients de croissance par des valeurs sourcées, et compter le coût des hausses d'impôt (limite 1). Piste pour les impôts sur le travail : les réactions de l'offre de travail de `policyengine-fr`, converties en PIB avec la méthode de `budget_fr_sim_test`.
- Laisser le lecteur faire varier la part des gains de l'IA captée sans réforme (reporté).
- Ajouter les réductions de pensions d'Équinoxe au tableau des ménages.
- Calibrer les revenus du capital, les loyers et l'IFI du panel sur les données fiscales (en cours).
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
| [CORPORATE_TAX_EFFECT](CORPORATE_TAX_EFFECT.md) | Effet de l'impôt sur les sociétés et des impôts de production sur le PIB : revue des études |
| [AI_CAPTURE](AI_CAPTURE.md) | Part des gains de l'IA captée par la France |
| [OPEN_CALIBRATION_ITEMS](OPEN_CALIBRATION_ITEMS.md) | Sources à vérifier avant publication |
| [SPEC_V1](SPEC_V1.md) | Spécification d'origine (17 décembre 2026) |
| [REVIEW_2026-12-17](REVIEW_2026-12-17.md) | Revue externe et corrections |
| [ECOSYSTEM_STATUS](ECOSYSTEM_STATUS.md) | État des dépôts liés |
