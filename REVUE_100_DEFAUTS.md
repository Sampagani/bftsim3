# Revue des 100 défauts : bftsim3 et app mobile

27/12/2026. Version vérifiée : bftsim3 `2c95b9f` (l'app mobile est dans le même dépôt).
Ce document dit ce qui n'allait pas, puis, pour chaque point : problème, origine, correction, test, résultat (partie 7).

## 1. Résultat

**Où on en est**

| État | Nombre | Points |
|---|---|---|
| 🟢 Corrigé ou rien à changer | 50 | |
| 🟡 En partie, ou en attente | 8 | 87 (à essayer sur Windows) ; 8, 14, 15, 55 (écrits dans les limites) ; 68 (seuils sans source publiée) ; 1, 11 (vos mesures) |
| 🔴 Ouvert | 1 | 77 : aucun vrai cycle mesuré |

**Les plans déjà calculés ne changent pas tout seuls : recalculez-les.**

**Verdict de départ, avant les corrections**

| Verdict | Nombre | Sens |
|---|---|---|
| ✅ Absent | 41 | le défaut n'existe pas |
| 🟡 Partiel | 31 | en partie traité, ou dans un seul des deux programmes |
| 🔴 Présent | 26 | le défaut existe |
| ⚪ À mesurer | 2 | impossible à savoir sans mesures de votre ferme |

17 points sont de gravité **grave** : 2, 11, 13, 24, 30, 37, 38, 60, 64, 67, 77, 83, 87, 92, 95, 96, 97.

## 2. Le plus urgent (corrigé, voir le point 97) : la quantité d'aliment du plan

Le plan écrit « Aliment à distribuer », mais donne la quantité **mangée** par les poissons. Il oublie la part perdue.
J'ai redonné au modèle exactement les kilos du plan :

| Bassin (180 jours) | Aliment du plan | Aliment vraiment simulé et payé | Poids annoncé | Poids obtenu en suivant le plan |
|---|---|---|---|---|
| Fiche par défaut, 28 °C | 2 945 kg | 3 077 kg | 498 g | 478 g (−4 %) |
| 26 °C | 2 883 kg | 3 091 kg | 499 g | 470 g (−6 %) |
| Deux fois plus de poissons | 4 588 kg | 5 914 kg | 417 g | 352 g (−16 %) |
| 23 °C | 1 697 kg | 2 600 kg | 361 g | 269 g (−25 %) |

L'éleveur qui suit bien son plan n'atteint donc pas le poids annoncé.
À froid ou à forte densité, le modèle jette aussi beaucoup d'aliment (jusqu'à un tiers) : la ration devrait baisser (n° 3). Il faut corriger les deux ensemble.

## 3. Ordre de correction proposé

Cochez ce que vous voulez que je fasse.

**Étape 1 : consignes fausses ou dangereuses**
- [x] 97, 96, 2 : donner l'aliment distribué dans le plan, avec le vrai FCR
- [x] 3 : baisser la ration quand l'eau est froide ou trop chaude (change les résultats)
- [x] 95 : séparer les conseils « pH bas » et « pH haut »
- [x] 92 : alertes pour les morts et la température, rappels programmés sur plusieurs jours
- [x] 64 : refuser un plan dont le calcul s'est arrêté avant la fin
- [x] 83 : ne plus écraser une saisie récente par une ancienne ; règle pour les deux bilans du soir

**Étape 2 : risques cachés à l'éleveur**
- [x] 38, 13 : coupures de courant et mortalité sans oxygène
- [x] 37 : ne plus tripler la capacité d'aération saisie
- [x] 30 : alerte nitrate et renouvellement d'eau
- [x] 24 : demander « eau neuve ou floc déjà mûr ? »
- [x] 67 : dire quand le carbone n'est pas utilisé, choisir la règle
- [ ] 87 : sauvegarde automatique sur Windows (fait, à essayer sur votre PC)

**Étape 3 : argent et clarté**
- [x] 60, 51, 52, 54 : trois cas de marge, charges oubliées, prix manquants
- [x] 93, 94, 89, 90, 99 : alertes MES, unité du curage, listes, messages
- [x] 18, 100 : page « Ce que le modèle ne sait pas »

**Étape 4 : sur le terrain, avec vous**
- [ ] 77, 1, 11 : un cycle réel mesuré, puis calage, puis vérification sur un **autre** cycle

Les corrections 3, 13, 24, 30 et 37 changent les résultats des simulations : vos anciens résultats seront marqués « ancien ».

## 4. Ce que j'ai besoin que vous mesuriez

1. Aliment **donné**, chaque jour.
2. Morts, chaque jour.
3. Pesée d'au moins 30 poissons, toutes les deux semaines.
4. Oxygène avant l'aube et température, chaque jour.
5. TAN, nitrite et pH, trois fois par semaine ; nitrate, alcalinité et MES, une fois par semaine.
6. À la récolte : nombre de poissons et poids total.

## 5. Les 100 points

Gravité : ce que l'éleveur peut perdre si on ne corrige pas. Les chemins `lib/`, `ui/` et `app/` sont dans `app-mobile/src/`, les fichiers `.py` dans `bftsim3/`. « Essai » veut dire : simulé ou testé pour cette revue.

### A. Croissance et alimentation

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 1 | Croissance surestimée | ⚪ À mesurer → **🟡 Attend vos mesures** | moyenne | 498 g en 180 j avec la fiche par défaut. Crédible sur le papier, jamais comparé à un vrai bassin. | Affiche ce poids et dit que le modèle n'est pas validé. | essai ; `CALCULS_ET_ANALYSES.md:86` (annonce encore 651 g) | Peser vos poissons, caler. Mettre à jour le document. |
| 2 | FCR trop beau, aliment gaspillé oublié | 🔴 Présent → **🟢 Corrigé** | **grave** | Le gaspillage est simulé et payé, mais le premier FCR affiché est l'« ingéré » (1,12 au lieu de 1,17 ; à 23 °C : 0,90 au lieu de 1,38). | Affiche ce FCR trop beau sans dire « ingéré ». | `dashboard_advanced.py:1850` ; `ferme.py:906` ; `lib/resumePlan.ts` | Montrer partout le FCR distribué. |
| 3 | Effet de la température faux loin de l'optimum | 🟡 Partiel → **🟢 Corrigé (choix à confirmer)** | moyenne | L'appétit baisse au froid et au chaud (361 g à 23 °C, 411 g à 32 °C). Mais la ration de la table ne baisse pas, et l'entretien ne dépend pas de la température. | Affiche le plan du serveur : même défaut. | `fish.py:355`, `ration_ft_on=False`, `q10_maint=1.0` | Activer la ration selon la température dans les plans de ferme. |
| 4 | Trop de poissons ne ralentit pas la croissance | ✅ Absent | — | 5 600 → 498 g ; 11 200 → 417 g ; 16 800 → 327 g. | Pas concernée. | essai ; `fish.py:141` | Rien. |
| 5 | Plus d'aliment = toujours plus de poids | ✅ Absent | — | Limité par l'appétit et l'estomac ; le reste est gaspillé. | Pas concernée. | `fish.py:481` | Rien. |
| 6 | La protéine ne change rien | ✅ Absent | — | −15 % → 388 g ; +15 % → 595 g. | Pas concernée. | essai | Rien. |
| 7 | Floc mangé compté deux fois | ✅ Absent | — | Le floc mangé est retiré de l'eau ; le bilan ferme. | Pas concernée. | `fish.py`, bloc « Broutage » | Rien. |
| 8 | Tous les poissons au même poids | 🔴 Présent → **🟡 Écrit dans les limites** | faible | Un seul poids moyen, pas de petits ni de gros. | Demande de peser 30 poissons, sans noter la dispersion. | `engine.py:36` | L'écrire dans les limites. Plus tard : noter plus petit et plus gros. |
| 9 | La ration ne baisse pas quand l'eau est mauvaise | ✅ Absent | — | L'appétit baisse avec O₂, NH₃, NO₂, H₂S et MES. | Le plan est figé, mais l'alerte O₂ dit de sauter le repas. | `fish.py:396-420` | Rien. |
| 10 | Poids final impossible pour l'espèce | ⚪ À mesurer → **🟢 Corrigé** | faible | 1 132 g en 365 j : plausible. Mais 919 g en 180 j possible avec ration 100 % et floc sans plafond. | Pas concernée. | essai | Avertir quand la croissance dépasse les valeurs publiées. |

### B. Mortalité et santé

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 11 | Mortalité trop faible, sans lien avec l'eau | 🟡 Partiel → **🟡 Attend vos mesures** | **grave** | Liée à O₂, NH₃, NO₂ et H₂S, mais les seuils sont extrêmes : survie toujours 95–96 % dans tous les essais sans panne. | Affiche « Survie 96 % » en gros. | `fish.py:606-630` | Caler avec vos morts réelles. En attendant, montrer une survie prudente à côté. |
| 12 | Pertes des premiers jours oubliées | 🔴 Présent → **🟢 Corrigé** | moyenne | Pas de perte de transport ni d'adaptation. | Affiche le plan du serveur : même défaut. | `fish.py:606` | Ajouter « pertes à la mise en charge (%) » dans la fiche. |
| 13 | Un manque d'O₂ de quelques heures ne tue pas | 🔴 Présent → **🟢 Corrigé** | **grave** | O₂ à 0 dès la première heure. Panne totale de 4 h : 7 % de morts ; 8 h : 15 % ; 24 h : 39 %. À 27 kg/m³, la réalité peut être bien pire. | Aucune information sur ce risque. | `fish.py:610` (au plus 50 % par jour) ; essai | Mortalité par heure quand l'O₂ est proche de zéro (valeur à choisir avec des références). |
| 14 | Plusieurs stress pas pires qu'un seul | 🟡 Partiel → **🟡 Écrit dans les limites** | faible | Les effets s'additionnent, sans aggravation entre eux. | Pas concernée. | `fish.py:606-630` | À écrire dans les limites. |
| 15 | Aucune séquelle après un stress | 🔴 Présent → **🟡 Écrit dans les limites** | moyenne | L'eau redevient bonne : le poisson repart comme avant. | Pas concernée. | `fish.py` (pas de mémoire) | À écrire dans les limites. |
| 16 | Les morts continuent de manger | ✅ Absent | — | Retirés du nombre et de la biomasse. | Les morts notées ne changent pas le plan (voir 95). | `fish.py:631` | Rien. |
| 17 | Morts laissés dans l'eau : pas d'ammoniac | 🔴 Présent → **🟢 Corrigé** | faible | Suppose que les morts sont retirés tout de suite. | Demande de noter les morts, pas de les retirer. | `fish.py:767` | Ajouter « retirez les morts » au bilan du soir. |
| 18 | Maladies absentes, sans avertissement | 🔴 Présent → **🟢 Corrigé** | moyenne | Aucune maladie dans le modèle, et ce n'est écrit nulle part clairement. | « À propos » ne parle pas de maladie. | `app/a-propos.tsx:66-70` | Une phrase claire dans les deux applications. |
| 19 | Nombre de poissons à virgule | ✅ Absent | — | Virgule dans le calcul, entier à l'affichage. | Pas concernée. | essai | Rien. |
| 20 | Survie affichée ≠ poissons vendus | ✅ Absent | — | La vente utilise la biomasse vivante finale. | Pas concernée. | `economics.py:75-76` | Rien. |

### C. Azote et floc

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 21 | Bilan d'azote qui ne ferme pas | ✅ Absent | — | Écart de 0,00000000000001 dans les 40 essais environ. | Pas concernée. | essai ; page Audit | Rien. |
| 22 | Confusion TAN / NH₃ | ✅ Absent | — | Séparés et bien nommés. | Idem. | `terrain.py:188` ; `lib/seuils.ts:10` | Rien. |
| 23 | Confusion NO₂ / N-NO₂ | ✅ Absent | — | Unité « mg N/L » et aide de conversion du kit. | Unité affichée à côté du champ. | `terrain.py`, `MESURES` | Rien. |
| 24 | Floc mûr dès le premier jour | 🔴 Présent → **🟢 Corrigé** | **grave** | L'eau de départ contient déjà le floc et les bactéries : nitrite maximum 0,12 mg/L. Le même bassin en eau neuve : TAN 5,1 et nitrite 8,7 mg/L. | Le plan ne prévient pas du pic des premières semaines. | `engine.py:409` ; essai | Demander dans la fiche : « eau neuve ou floc déjà mûr ? ». |
| 25 | Bactéries sans limite d'O₂, carbone, alcalinité | ✅ Absent | — | Limites présentes (celle d'alcalinité : premières nitrifiantes seulement). | Pas concernée. | `biology.py:377` | Rien. |
| 26 | Carbone de l'aliment oublié dans le C:N | 🟡 Partiel → **🟢 Corrigé** | faible | Le rapport porte sur l'ammoniac, en g DCO : ce n'est pas le C:N des livres. | « Rapport C:N visé » sans explication. | `ferme.py:401` | Expliquer la différence sous le champ. |
| 27 | Mélasse comptée comme carbone pur | ✅ Absent | — | Chaque produit a sa teneur. | Mêmes valeurs dans l'outil. | `lib/calculatrices.ts` ; `biology.py` | Rien. |
| 28 | Tout le carbone agit d'un coup | ✅ Absent | — | Fractions rapide et lente. | Pas concernée. | `biology.py` | Rien. |
| 29 | Probiotique surestimé | 🟡 Partiel → **🟢 Corrigé** | faible | Effets prudents, tirés d'études, éteints dans les plans de ferme. | Rappelle de le donner, sans dire que le plan ne compte aucun effet. | `fish.py:215-231` ; essai 7 j / 15 j identiques | Le dire sous le champ. |
| 30 | Nitrates sans conséquence | 🔴 Présent → **🟢 Corrigé** | **grave** | Avec la fiche par défaut, le plan finit à 743 mg N/L de nitrate, sans effet sur les poissons. Le renouvellement est éteint par défaut (allumé : 186). | Nitrate 800 mg N/L noté : aucune alerte. | essai ; `terrain.py:112` ; `ferme.py:429` | Alerte nitrate, et renouvellement proposé d'office. |

### D. Oxygène et aération

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 31 | Respiration du floc oubliée | ✅ Absent | — | Comptée. | Pas concernée. | `biology.py` | Rien. |
| 32 | Le creux d'O₂ de la nuit est caché | 🟡 Partiel → **🟢 Corrigé** | faible | Minimum et courbe affichés. | Affiche le minimum prévu et prévient le soir s'il est sous 4. Mais la mesure demandée est le matin. | `lib/maJournee.ts:64` | Conseiller une mesure avant l'aube de temps en temps. |
| 33 | O₂ de saturation : température, sel, altitude | 🟡 Partiel → **🟢 Corrigé** | moyenne | Température et sel comptés. Altitude : seulement dans un fichier YAML. | La fiche n'a pas l'altitude : niveau de la mer pour tous. | `biology.py:55,155` | Ajouter l'altitude à la fiche. |
| 34 | Effet du floc sur l'aération oublié | ✅ Absent | — | Compté. | Pas concernée. | `biology.py:410` | Rien. |
| 35 | Rendement de la fiche, pas celui du terrain | 🟡 Partiel → **🟢 Corrigé** | moyenne | Effet de l'eau compté. Rendement 1,6 par défaut, réglable. | Absent de la fiche : 1,6 imposé à toutes les fermes. | `scenario.py:82` ; `ferme.py:376-432` | Ajouter le rendement de l'aérateur à la fiche. |
| 36 | Pic d'O₂ après repas oublié | ✅ Absent | — | Repas distincts et digestion simulés. | Pas concernée. | `fish.py` | Rien. |
| 37 | L'O₂ tient même si l'aérateur est trop petit | 🔴 Présent → **🟢 Corrigé** | **grave** | Quand l'O₂ baisse, le modèle multiplie la capacité que vous avez saisie, jusqu'à ×3. Avec k_La 3 : O₂ min 3,31 avec ce renfort, 1,01 sans. | « Laisser 6 si vous ne la connaissez pas », sans parler du renfort. | `engine.py:525` ; `biology.py:58` ; `ferme.py:410` | Pour les fermes : traiter la valeur saisie comme un maximum. |
| 38 | Coupures de courant sans avertissement | 🔴 Présent → **🟢 Corrigé** | **grave** | Simulables dans le tableau de bord, mais jamais dans les plans de ferme. | Rien, sauf « vérifiez le courant » si un creux est déjà prévu. | `dashboard_advanced.py:1554` ; aucun mot dans `ferme.py` | Dans chaque plan : « sans courant, l'O₂ tombe à zéro en environ N heure ». |
| 39 | Électricité ≠ heures réelles des machines | 🟡 Partiel → **🟢 Corrigé** | moyenne | Calcul théorique, sans les pompes (dit sur la page). | Le plan ne le dit pas. | `engine.py:530-541` | Demander puissance et heures de marche. |
| 40 | Marge et aérateur de secours oubliés | 🟡 Partiel → **🟢 Corrigé** | moyenne | Conseillés sur la page Oxygène seulement. | Rien. | `dashboard_advanced.py:2137` | Même phrase dans le plan et l'app. |

### E. pH, alcalinité, sel, boues, eau

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 41 | Alcalinité mal comptée | ✅ Absent | — | Comptée, avec apport de bicarbonate. | Apport affiché. | `biology.py` ; bilan de charge | Rien. |
| 42 | CO₂ sans effet sur le pH | ✅ Absent | — | Chimie complète. | Pas concernée. | `chemistry.py` | Rien. |
| 43 | pH constant malgré la baisse d'alcalinité | ✅ Absent | — | Le pH est recalculé. | Pas concernée. | `chemistry.py` | Rien. |
| 44 | Bicarbonate, chaux et soude confondus | 🟡 Partiel → **🟢 Corrigé** | faible | Modèle distinct. | Ne parle que de bicarbonate. | `economics.py:58` | Préciser « ne remplacez pas par la même quantité de chaux ». |
| 45 | Effet du sel sur le nitrite | 🟡 Partiel → **🟢 Corrigé** | faible | Compté, mais apport de sel éteint par défaut. | Prix du sel demandé, sel jamais proposé. | `dashboard_advanced.py:706` | Ajouter l'option dans la fiche, ou retirer le prix. |
| 46 | Sel non dilué au renouvellement | ✅ Absent | — | Dilué. | Pas concernée. | `engine.py:136-150` | Rien. |
| 47 | Évaporation, pluie, fuites oubliées | 🔴 Présent → **🟢 Corrigé** | moyenne | Évaporation à 0 par défaut ; pluie et fuites absentes. | Affiche le plan du serveur : même défaut. | `env.py:50` | Ajouter l'évaporation (mm/jour) à la fiche. |
| 48 | La purge n'enlève ni eau ni sel | ✅ Absent | — | Volume, sel et eau neuve comptés. | Pas concernée. | `engine.py:86-111` | Rien. |
| 49 | Boues sans consommation d'O₂ | ✅ Absent | — | Comptée. | Pas concernée. | `biology.py` | Rien. |
| 50 | Eau neuve supposée parfaite | 🟡 Partiel → **🟢 Corrigé** | faible | Composition fixe, sans ammoniac ni fer. | Rien dans la fiche. | `engine.py:618` | Demander au moins alcalinité, sel et nitrate de l'eau neuve. |

### F. Argent

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 51 | Une charge manque | 🟡 Partiel → **🟢 Corrigé** | moyenne | Main-d'œuvre dans « charges fixes », 0 par défaut. Transport et analyses absents. Libellé honnête : « Marge sur coûts variables ». | Même libellé. | `economics.py:130` | Rappeler ce qui n'est pas compté sous la marge. |
| 52 | Usure du matériel absente | 🟡 Partiel → **🟢 Corrigé** | moyenne | Absente du cycle ; présente dans la page Stratégie. | Absente. | `strategie.py:497` | L'écrire sous la marge. |
| 53 | Dépense comptée deux fois | ✅ Absent | — | Chaque poste est ajouté une fois. | Pas concernée. | `economics.py:98-104` | Rien. |
| 54 | Quantité utilisée mais jamais payée | 🔴 Présent → **🟢 Corrigé** | moyenne | Floc de démarrage (jusqu'à 120 kg) calculé, ni affiché ni payé. Phosphore et probiotique à prix 0. | Rappelle le probiotique tous les 7 ou 15 jours : jamais payé, pas de prix dans la fiche. | `engine.py:496,1080` ; `scenario.py:85,90` | Ajouter les prix à la fiche et montrer le floc de démarrage. |
| 55 | Tout vendu au prix fort | 🔴 Présent → **🟡 Écrit dans les limites** | faible | Un seul prix, quel que soit le poids. | Affiche le plan du serveur : même défaut. | `economics.py:76` | Prix par taille (plus tard). |
| 56 | Monnaie changée, anciens prix gardés | ✅ Absent | — | Votre décision : pas de conversion, on ressaisit les prix. | Écrit sous le champ. | `ferme.py:393` | Rien. |
| 57 | Prix du sac pris pour un prix au kilo | 🟡 Partiel → **🟢 Corrigé** | faible | « par kg » affiché, pas de contrôle. | Idem. | `ferme.py:397` | Avertir si le prix est 10 fois trop haut. |
| 58 | Poissons invendables dans les ventes | 🟡 Partiel → **🟢 Corrigé** | faible | Morts exclus. Déformés et trop petits vendus. | Affiche le plan du serveur : même défaut. | `economics.py:75` | Ajouter « part invendable (%) ». |
| 59 | Un cycle comparé à une année | ✅ Absent | — | Unités séparées. | Pas concernée. | `strategie.py` | Rien. |
| 60 | Un seul bénéfice, sans fourchette | 🔴 Présent → **🟢 Corrigé** | **grave** | Une marge unique. La limite est écrite dans un document seulement. | Un seul chiffre aussi. | `CALCULS_ET_ANALYSES.md`, section 5 | Montrer trois cas : prudent, moyen, bon. |

### G. Calcul et programmation

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 61 | Erreurs d'unités | ✅ Absent | — | Contrôlées ; une exception au n° 94. | Idem. | `terrain.MESURES` | Rien. |
| 62 | Résultat qui dépend du pas de calcul | ✅ Absent | — | 499,7 g (5 min), 498,4 (réglage normal), 495,8 (30 min). | Pas concernée. | essai | Rien. |
| 63 | Valeurs négatives remises à zéro en silence | 🟡 Partiel → **🟢 Corrigé** | faible | Très petit, seulement en panne d'O₂. Visible dans l'export, pas à l'écran. | Pas concernée. | `dashboard_advanced.py:2703` | L'afficher dans Audit. |
| 64 | Calcul en erreur sans message | 🔴 Présent → **🟢 Corrigé** | **grave** | Bien géré partout, sauf dans le plan de ferme : un calcul coupé au jour 60 serait accepté, avec 0 kg d'aliment ensuite. Jamais vu en vrai : essai avec un calcul coupé exprès. | Afficherait ce plan comme « prêt ». | `ferme.py:952` (aucun contrôle) ; `dashboard_advanced.py:1862` | Refuser le plan si le calcul s'est arrêté avant la fin. |
| 65 | Erreur d'un jour | ✅ Absent | — | Jour 0 = mise en charge partout. | Même règle, testée contre le serveur. | `lib/planLocal.ts:32` | Rien. |
| 66 | Arrondi au milieu du calcul | ✅ Absent | — | Seulement à la fin. | Repas arrondi à 10 g. | `ferme.py:893` | Rien. |
| 67 | Réglage visible sans effet | 🔴 Présent → **🟢 Corrigé** | **grave** | Avec la fiche par défaut, « Source de carbone » et « C:N » (8 ou 25) ne changent **rien** : l'ammoniac reste sous 2 mg/L et le plan ne demande jamais de carbone. « O₂ visé » 3 au lieu de 5 n'économise que 1 % d'électricité. | Pose ces questions sans le dire. | essai ; `scenario.py:137-139` ; `engine.py:831` | Dire « aucun apport prévu », et décider avec vous de la règle de carbone des fermes. |
| 68 | Valeur écrite en dur, sans source | 🟡 Partiel → **🟡 En partie** | faible | La plupart sont sourcées dans le code et REFERENCES. Reste : seuils O₂ et MES dits « du pilote ». | Seuils lus sur le serveur. | `terrain.py:124` | Ajouter une référence à chaque seuil. |
| 69 | Même formule écrite deux fois | 🟡 Partiel → **🟢 Rien à changer, contrôlé** | faible | NH₃ et calculatrices existent aussi en TypeScript. | Copies testées contre le Python. | `lib/seuils.ts` ; `calculatricesCas.json` | Rien d'urgent. |
| 70 | Deux calculs identiques différents | ✅ Absent | — | Aucun hasard dans le modèle. | Pas concernée. | essai | Rien. |

### H. Comparaison, optimisation, calage

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 71 | Optimum collé aux limites | 🟡 Partiel → **🟢 Corrigé** | moyenne | Averti si la ration, l'O₂ ou la MES touche sa borne. Pas averti si l'O₂ minimum ou la densité touche la limite sanitaire. | Pas concernée. | `dashboard_advanced.py:3904` | Même avertissement, et marge de sécurité. |
| 72 | Optimum local présenté comme le meilleur | 🟡 Partiel → **🟢 Déjà en place** | faible | Plusieurs départs possibles, et la page le dit. | Pas concernée. | `etudes.py:177` ; `dashboard_advanced.py:3931` | Mettre 3 départs par défaut. |
| 73 | Petite différence présentée comme un vrai gain | 🔴 Présent → **🟢 Corrigé** | moyenne | La plus petite différence affichable suffit à colorer un gagnant. | Pas concernée. | `comparaison.py:155-171` | Pas de gagnant sous un seuil (par exemple 2 %). |
| 74 | Scénarios de durée ou de prix différents | 🟡 Partiel → **🟢 Corrigé** | faible | « Même durée » existe mais il est éteint. Monnaies différentes : gérées. | Pas concernée. | `dashboard_advanced.py:3460` | Avertir quand les durées ou les prix diffèrent. |
| 75 | Calé et vérifié sur les mêmes mesures | ✅ Absent | — | Une fiche n'est « validée » qu'après un autre jeu de données. | Montre si le plan est calé ou non. | `fiches.py:204,301` | Rien. |
| 76 | Trop de paramètres, trop peu de mesures | ✅ Absent | — | Calage par blocs, minimum de mesures. | Propose le recalage seulement avec assez de mesures. | `calage.py:178` | Rien. |
| 77 | Jamais comparé à un vrai cycle | 🔴 Présent → **🔴 Attend vos mesures** | **grave** | Aucun cycle réel dans le dépôt, seulement des données fabriquées par le modèle. | Le dit clairement. | `README.md:165` | Votre premier cycle mesuré. **C'est le point le plus important.** |
| 78 | Mesure absurde non signalée | 🟡 Partiel → **🟢 Corrigé** | moyenne | Bornes larges seulement. Un poids qui baisse ou un TAN ×10 passe. | Idem. | `terrain.py:193` | Demander « êtes-vous sûr ? » après un grand saut. |
| 79 | Ancien résultat mélangé au nouveau modèle | ✅ Absent | — | Marqué « ancien ». | Pas concernée. | `dashboard_advanced.py:3289` | Rien. |
| 80 | Utilisation hors du domaine | 🟡 Partiel → **🟢 Corrigé** | faible | Température 23–32 °C bornée. Densité non bornée : 53 kg/m³ accepté. | Accepte 20 000 poissons dans 1 m³. | `ferme.py:382-389` | Avertir au-delà de la densité étudiée. |

### I. Données, serveur, application

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 81 | Saisie hors ligne perdue | ✅ Absent | — | — | Notée d'abord sur le téléphone, jamais effacée. | `lib/journal.ts` | Rien. |
| 82 | Saisie envoyée deux fois | ✅ Absent | — | Numéro unique : doublon ignoré. | Numéro créé sur le téléphone. | `journal_mobile.py:154` | Rien. |
| 83 | Deux personnes s'écrasent | 🔴 Présent → **🟢 Corrigé** | **grave** | La dernière **arrivée** gagne, même si elle a été notée avant (téléphone resté hors ligne). Deux bilans, 3 puis 2 morts : le relevé garde 2. | L'écran dit « s'ajoute sans l'effacer » : faux pour le nombre de morts. | `terrain.py:250` ; `bilan.tsx:116` ; essai | Envoyer l'heure de saisie, garder la plus récente. Décider : additionner ou remplacer les morts. |
| 84 | Heure du téléphone ou fuseau | 🟡 Partiel → **🟢 Corrigé** | faible | Fuseau réglable, sinon heure du serveur. | Utilise l'heure du téléphone. | `store.py:110` | Régler `BFTSIM_FUSEAU` à l'installation. |
| 85 | Une ferme voit les données d'une autre | ✅ Absent | — | Chaque accès vérifie la ferme. | Idem côté Supabase. Un point ouvert et connu : un membre peut effacer toutes les photos de **sa** ferme. | `api.py:120` ; `supabase/REVUE_RLS.md` | Rien d'urgent. |
| 86 | Mot de passe dans le code | ✅ Absent | — | Recherche faite sur les fichiers actuels : rien (faux jetons de test seulement). | Bloque une clé secrète. | `lib/config.ts:16` | Rien. |
| 87 | Aucune sauvegarde | 🟡 Partiel → **🟡 Corrigé, à essayer sur Windows** | **grave** | Automatique et testée avec Docker. **Sur votre PC Windows : rien d'automatique.** | Export CSV à la main. | `MISE_EN_SERVICE.md:104-110` | Tâche planifiée Windows, copie sur un autre disque. |
| 88 | Mise à jour qui casse les anciens bassins | ✅ Absent | — | Colonnes ajoutées sans effacer ; plans figés. | Mises à jour numérotées. | `ferme.py:141` ; `lib/journal.ts` | Rien. |
| 89 | Supprimé ou renommé, encore visible ailleurs | 🔴 Présent → **🟢 Corrigé** | moyenne | « Comparer » liste les scénarios, pas les résultats : supprimer un résultat n'enlève pas le scénario. | Pas concernée. | `dashboard_advanced.py:3413` | Le dire au moment de supprimer, ou proposer les deux. |
| 90 | Calcul bloqué « en cours » | 🟡 Partiel → **🟢 Corrigé** | moyenne | Arrêt détecté. Mais sans programme de calcul lancé, il attend sans fin ; pas de durée maximale. | Reste sur « en cours ». | `jobs.py:184-232` ; `api.py:46` | Message après 10 minutes d'attente. |

### J. Écrans et décisions

| N° | Défaut | Verdict | Gravité | bftsim3 | App mobile | Preuve | Correction proposée |
|---|---|---|---|---|---|---|---|
| 91 | Prévision affichée comme une mesure | ✅ Absent | — | Séparées. | « Ce que le modèle prévoit » et « mesuré » bien distincts. | `ui/bassin/OngletJour.tsx` | Rien. |
| 92 | Alerte grave en retard ou oubliée | 🔴 Présent → **🟢 Corrigé** | **grave** | 400 morts en un jour, eau à 15 ou 38 °C : **aucune alerte**. | Pareil. En plus, seuls les rappels **du jour** sont programmés : si l'app n'est pas ouverte, rien ne sonne le lendemain. « À propos » annonce un seuil de température qui n'existe pas. | essai ; `terrain.py:112` ; `lib/rappels.ts:128` ; `a-propos.tsx:71` | Alertes morts et température ; programmer plusieurs jours de rappels. |
| 93 | Trop d'alertes | 🟡 Partiel → **🟢 Corrigé** | moyenne | La purge vise 550 mg/L et l'alerte MES commence à 550 : un bassin bien conduit la déclenche. Pire si l'éleveur vise 650. | Même alerte. | `terrain.py:115` ; `ferme.py:407` | Alerte au-dessus de la cible choisie. |
| 94 | Unité absente ou différente | 🔴 Présent → **🟢 Corrigé** | moyenne | Le curage du fond est demandé en kg de matière sèche. | Demande des kg, fait noter des m³. | `lib/maJournee.ts:88` ; `terrain.py:92` | Demander des m³. |
| 95 | Conseil dangereux | 🔴 Présent → **🟢 Corrigé** | **grave** | pH trop **haut** (8,9) → « ajoutez du bicarbonate ». C'est inutile et mauvais. De plus, le plan ne suit ni les pesées ni les morts. | Même phrase, même hors ligne. | `ferme.py:1271` ; `lib/planLocal.ts:44` ; essai | Deux conseils séparés, pH bas et pH haut. |
| 96 | Même nombre différent dans deux pages | 🔴 Présent → **🟢 Corrigé** | **grave** | « Aliment distribué » désigne l'ingéré sur un graphique et le vrai distribué dans le tableau. | Aliment total du plan ≠ aliment payé dans la marge. | `dashboard_advanced.py:1902,1921` | Un seul mot, un seul nombre. |
| 97 | Le calcul et la consigne ne concordent pas | 🔴 Présent → **🟢 Corrigé** | **grave** | **Le plan demande de donner l'aliment mangé, pas l'aliment distribué.** À 28 °C : 2 945 kg au lieu de 3 077. À 23 °C : 1 697 au lieu de 2 600. | Affiche « Aliment à distribuer » avec cette quantité trop basse. | `engine.py:53,59` ; `ferme.py:832,843` ; essai | Utiliser l'aliment distribué dans le plan. |
| 98 | Saisie impossible acceptée | ✅ Absent | — | Bornes par mesure (pH 75 refusé). | Contrôle avant l'envoi. | `terrain.py:193` ; `lib/validation.ts` | Voir n° 78 pour les sauts. |
| 99 | Message d'erreur technique | 🟡 Partiel → **🟢 Corrigé** | faible | « Le processus de calcul s'est arrêté (code 4294967295) ». | Messages traduits en français simple. | `jobs.py:229` ; `lib/erreurs.ts` | « Le calcul a été interrompu. Relancez-le. » |
| 100 | Limites du modèle écrites nulle part | 🟡 Partiel → **🟢 Corrigé** | moyenne | Dans les documents et quelques pages. | « À propos » : général, sans maladies, pannes ni nitrates. | `CALCULS_ET_ANALYSES.md`, section 5 | Une page « Ce que le modèle ne sait pas ». |

## 6. Comment j'ai vérifié

- Lecture du code du moteur, du serveur, du tableau de bord et de l'app mobile. Les écrans secondaires (recherche, connexion, profil) ont été vus moins en détail.
- Une cinquantaine de simulations de la fiche de ferme (100 m³, 5 600 poissons de 10 g, 180 jours sauf indication), en précision « Rapide ». Contrôle en « Standard » sur la fiche par défaut : mêmes chiffres.
- Les alertes et les bilans ont été essayés sur une base temporaire, pas sur vos données.
- Après les corrections : toute la suite du serveur, l'autotest du tableau de bord et les 380 tests de l'application réussissent. Écrans regardés dans un navigateur, au format d'un téléphone.
- **Pas fait** : essai sur un vrai téléphone, et essai de la sauvegarde sur Windows.

## 7. Journal des corrections

Une fiche par point : problème, origine, correction, test, résultat. Les lignes de code citées dans
la partie 5 sont celles **d'avant** les corrections.

### Point 97 : Le plan demandait trop peu d'aliment (🟢 Corrigé)

- **Problème** : Le plan demandait de donner l'aliment **mangé**, pas l'aliment **distribué**. En le suivant, on n'arrivait pas au poids annoncé.
- **Origine** : `ferme.construire_plan` lisait la colonne de l'aliment ingéré.
- **Correction** : Le plan utilise maintenant l'aliment distribué, et son FCR est calculé avec lui.
- **Test** : `test_plan_donne_l_aliment_distribue` : on refait la simulation en donnant exactement les kilos du plan ; le poids doit être celui annoncé, à 2 % près. Quatre fiches mesurées, réglage du n° 3 éteint.
- **Résultat** : Réussi. Poids obtenu en suivant le plan, avant → après (annoncé) : 28 °C 478 → 498 g (498) ; 26 °C 470 → 499 g (499) ; 23 °C 269 → 361 g (361) ; 11 200 poissons 352 → 417 g (417). **Les plans déjà calculés gardent l'ancienne quantité : il faut les recalculer.**

### Points 96, 2 : Un seul mot, un seul nombre pour l'aliment et le FCR (🟢 Corrigé)

- **Problème** : « Aliment distribué » montrait l'ingéré sur un graphique et le vrai distribué dans un tableau. Le FCR affiché ne comptait pas l'aliment perdu.
- **Origine** : `_simulate` ne gardait que la série de l'aliment ingéré.
- **Correction** : Deux séries nommées partout : « distribué » et « ingéré ». Le FCR principal est celui de l'aliment distribué (celui qu'on paie) ; l'autre s'appelle « FCR ingéré ». Tableau de bord, comparaison, exports et application.
- **Test** : Autotest du tableau de bord, tests de comparaison, tests de l'application.
- **Résultat** : Réussi. Un ancien résultat enregistré, sans la nouvelle série, s'affiche toujours.

### Point 3 : La ration ne baissait pas quand les poissons ne mangent plus (🟢 Corrigé (choix à confirmer))

- **Problème** : À froid, à forte densité ou trop chaud, le plan faisait jeter jusqu'à un tiers de l'aliment.
- **Origine** : La ration suivait seulement le poids. L'appétit réduisait ce qui était mangé, pas ce qui était donné.
- **Correction** : Nouveau réglage « Arrêter de nourrir quand ils ne mangent plus ». **Allumé** dans les plans de ferme, **éteint** par défaut dans le tableau de bord. La première idée (corriger la ration par la température) a été essayée et rejetée : à 23 °C le poids tombait de 361 à 137 g.
- **Test** : `test_plan_ne_demande_pas_plus_que_l_appetit` et quatre fiches mesurées avec et sans le réglage.
- **Résultat** : Réussi. À 28 °C presque rien ne change (498 → 496 g). À 23 °C : aliment 2 600 → 1 547 kg, FCR 1,38 → 1,18, O₂ minimum 5,3 → 6,0, **mais poids 361 → 255 g et marge 617 → 355**. Dans le modèle, l'aliment perdu nourrit le floc, que les poissons mangent ensuite. C'est donc un choix prudent, pas un gain partout.

### Point 95 : Conseil dangereux quand le pH est trop haut (🟢 Corrigé)

- **Problème** : Avec un pH de 8,9, le conseil était « ajoutez du bicarbonate ».
- **Origine** : Une seule phrase servait pour tout pH hors de la plage.
- **Correction** : Deux conseils : pH bas ou alcalinité basse → bicarbonate ; pH haut → surtout pas de bicarbonate. Mêmes phrases sur le serveur et sur le téléphone hors ligne.
- **Test** : `test_alertes_et_conseils_du_jour` (pH 8,9 ; pH 6,1 ; alcalinité 40), et comparaison jour par jour serveur / téléphone.
- **Résultat** : Réussi.

### Point 92 : Alertes oubliées et rappels du lendemain (🟢 Corrigé)

- **Problème** : 400 morts en un jour, eau à 15 ou 38 °C : aucune alerte. Si l'application n'était pas ouverte, rien ne sonnait le lendemain. Deux urgences du même bassin le même jour : une seule sonnait.
- **Origine** : Aucun seuil pour les morts ni pour la température. Seuls les rappels du jour étaient programmés. Les urgences partageaient le même identifiant.
- **Correction** : Alerte et conseil pour les morts (à partir de plus de 0,5 % du stock en un jour, 5 poissons au moins) et pour la température (hors de 23–32 °C, la plage de la fiche). Les rappels des 3 jours suivants sont programmés d'avance, 60 au plus (limite des iPhone). Chaque urgence différente sonne. Le texte de « À propos » est corrigé.
- **Test** : `test_alertes_et_conseils_du_jour`, `test_seuils_propres_au_bassin`, `rappelsAVenir.test.ts` (4 tests).
- **Résultat** : Réussi. Le seuil des morts est un **repère de ferme** : je n'ai pas trouvé de seuil publié, chaque élevage fixe le sien. **Reste** : l'application doit être ouverte au moins une fois tous les 3 jours. Pas essayé sur un vrai téléphone.

### Point 64 : Plan accepté alors que le calcul s'est arrêté (🟢 Corrigé)

- **Problème** : Un calcul arrêté avant la fin pouvait devenir un plan « prêt ».
- **Origine** : `construire_plan` ne vérifiait ni la durée calculée ni les valeurs impossibles.
- **Correction** : Le plan est refusé avec le message « le calcul s'est arrêté au jour N sur M ».
- **Test** : `test_plan_incomplet_refuse` : calcul arrêté au jour 12 sur 30, et calcul avec des valeurs impossibles.
- **Résultat** : Réussi : le plan passe en « échec », avec le message.

### Point 83 : Une vieille saisie effaçait la récente (🟢 Corrigé)

- **Problème** : Un téléphone resté sans réseau remplaçait, en se reconnectant, une valeur notée après lui.
- **Origine** : Le serveur gardait la dernière saisie **arrivée**, sans connaître l'heure où elle avait été notée.
- **Correction** : Le téléphone envoie l'âge de la saisie. Le serveur garde la plus récemment **notée**, même si l'horloge du téléphone est fausse. Règle des morts : on écrit le **total du jour**, le dernier bilan remplace. Les observations s'ajoutent toujours. Le texte de l'écran le dit.
- **Test** : `test_une_vieille_saisie_hors_ligne_n_ecrase_pas_la_recente` : bilans et mesures arrivés dans le désordre.
- **Résultat** : Réussi. Une ancienne version de l'application, qui n'envoie pas l'âge, marche comme avant.

### Point 93 : Alerte MES sur un bassin bien conduit (🟢 Corrigé)

- **Problème** : La purge vise 550 mg/L et l'alerte commençait à 550.
- **Origine** : Un seuil unique, sans lien avec la cible de la fiche.
- **Correction** : Le seuil est propre au bassin : 1,2 fois la cible choisie, jamais moins de 550.
- **Test** : `test_seuils_propres_au_bassin`, plus la journée à 640 mg/L comparée serveur / téléphone.
- **Résultat** : Réussi. Cible 550 : alerte à 660. Cible 650 : alerte à 780.

### Point 94 : Curage demandé en kg, noté en m³ (🟢 Corrigé)

- **Problème** : Le plan demandait des kilos de matière sèche, l'écran faisait noter des m³.
- **Origine** : La consigne ne gardait que la masse sèche.
- **Correction** : La consigne est en m³ de boue partout. Un ancien plan est converti (20 kg de matière sèche par m³, la valeur du moteur).
- **Test** : `test_curage_demande_en_m3_comme_il_est_note`.
- **Résultat** : Réussi.

### Points 38, 13 : Coupure de courant et manque d'oxygène (🟢 Corrigé)

- **Problème** : Aucun plan ne parlait de panne. Et 4 h sans air ne tuaient que 7 % des poissons.
- **Origine** : `fish.py` limitait la mortalité à 50 % par jour, même sans oxygène.
- **Correction** : Sous 0,5 mg/L d'O₂, la mortalité monte jusqu'à 11 par jour : la moitié du bassin en 1 à 2 h. Chaque plan annonce en combien de minutes l'oxygène tombe sous 1 mg/L sans courant.
- **Test** : `tests/test_plan_avertissements.py` : panne simulée dans le moteur, comparée à la durée annoncée ; panne de 4 h.
- **Résultat** : Réussi. Panne au jour 170, survie : 0,5 h sans effet ; 1 h 78 % ; 2 h 41 % (93 % avant) ; 4 h 17 %. Autonomie annoncée par défaut : environ 40 minutes au début, 10 minutes à la fin. **Ordre de grandeur** : la source (FAO AC168E) porte sur d'autres espèces de tilapia.

### Point 37 : Capacité d'aération multipliée en cachette (🟢 Corrigé)

- **Problème** : Un aérateur trop petit semblait suffire.
- **Origine** : Le modèle multipliait la capacité saisie jusqu'à ×3 (`kla_boost_max`).
- **Correction** : Pour les fermes, la valeur saisie est un maximum. Si l'O₂ descend sous 3, le plan dit « Aérateur trop juste ».
- **Test** : `tests/test_plan_avertissements.py` : k_La 1,5 et 6, 9 000 poissons.
- **Résultat** : Réussi. Fiche par défaut : k_La 6 → O₂ minimum 3,97 (4,75 avant) ; k_La 3 → 1,56 (3,50 avant).

### Point 30 : Nitrate accumulé sans alerte (🟢 Corrigé)

- **Problème** : Le plan finissait à 743 mg N/L sans rien dire.
- **Origine** : Renouvellement d'eau éteint par défaut, aucun seuil de nitrate.
- **Correction** : Alerte à 300 mg/L (maximum conseillé 500). Renouvellement allumé d'office pour une nouvelle fiche ; avertissement si on l'éteint.
- **Test** : `tests/test_plan_avertissements.py` et tests des alertes.
- **Résultat** : Réussi. Nitrate final 742 → 185 mg/L. Coût : poids 496 → 491 g, marge 2098 → 1963. L'effet du nitrate sur la croissance reste absent du modèle (écrit dans les limites).

### Point 24 : Eau neuve ou floc déjà mûr (🟢 Corrigé)

- **Problème** : Le modèle partait toujours d'un floc mûr : le pic d'ammoniac et de nitrite n'existait pas.
- **Origine** : Bactéries et floc mis dans l'eau dès le jour 0.
- **Correction** : Nouvelle question dans la fiche, « Eau du bassin au jour 0 ». « Eau neuve » démarre presque sans bactéries. Le plan prévient dans les deux cas.
- **Test** : `tests/test_plan_avertissements.py` : le pic doit exister, arriver entre les jours 7 et 25, puis retomber.
- **Résultat** : Réussi. Fiche par défaut en eau neuve : TAN 2 (jour 4), nitrite 5 mg/L (jour 17), survie 82 %, poids 411 g. Cohérent avec un démarrage d'environ 30 jours publié. La réponse par défaut reste « floc déjà mûr ».

### Point 67 : Réglages de carbone sans effet (🟢 Corrigé)

- **Problème** : « Source de carbone » et « C:N » ne changeaient rien, sans le dire.
- **Origine** : Le carbone n'est donné que si le TAN dépasse 2 mg/L, ce qui n'arrive pas dans un floc mûr.
- **Correction** : Le plan écrit « Aucun apport de carbone prévu ». Nouveau choix : au besoin, ou chaque jour.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi. Avec du carbone chaque jour : 651 g au lieu de 491 g, marge 3036, mais 2 901 kg de carbone et un O₂ minimum plus bas (3,46). Ce gain vient du floc mangé : il n'est pas vérifié sur un vrai bassin.

### Point 87 : Pas de sauvegarde automatique sur Windows (🟡 Corrigé, à essayer sur Windows)

- **Problème** : Sauvegarde automatique seulement avec Docker.
- **Origine** : Aucune tâche planifiée pour Windows.
- **Correction** : `deploy\windows-sauvegarde.bat installer` : sauvegarde tout de suite, puis chaque jour à 20 h, 14 archives gardées. Expliqué dans `MISE_EN_SERVICE.md`.
- **Test** : Commande de sauvegarde lancée ici : archive créée. Le fichier `.bat` lui-même ne peut pas tourner sous Linux.
- **Résultat** : Sauvegarde réussie ; **tâche Windows à essayer sur votre PC**.

### Point 60 : Un seul bénéfice, sans fourchette (🟢 Corrigé)

- **Problème** : Une marge unique, lue comme une promesse.
- **Origine** : Un seul calcul, un seul chiffre.
- **Correction** : Trois marges : prudente (récolte −15 %, aliment +10 %, prix −10 %), prévue, bonne (récolte +5 %, aliment −5 %, prix +5 %).
- **Test** : `tests/test_plan_avertissements.py`, écran du téléphone regardé.
- **Résultat** : Réussi. Fiche par défaut : −114 / 1 976 / 2 910. Ces écarts sont des exemples, pas des probabilités : c'est écrit sous les chiffres.

### Points 51, 52 : Charges oubliées (🟢 Corrigé)

- **Problème** : Main-d'œuvre, transport et usure du matériel n'étaient pas rappelés.
- **Origine** : Libellé « marge sur coûts variables » sans liste.
- **Correction** : Le plan liste ce qui n'est pas compté.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi. « Main-d'œuvre » disparaît de la liste si les charges fixes sont saisies.

### Point 54 : Produits utilisés mais jamais payés (🟢 Corrigé)

- **Problème** : Probiotique rappelé mais gratuit ; floc de départ invisible.
- **Origine** : Pas de prix dans la fiche, quantité jamais affichée.
- **Correction** : Prix du probiotique dans la fiche, payé à chaque rappel (3 g/m³). Le tableau de bord montre les kilos de floc versés au départ et dit qu'ils ne sont pas payés.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi. Le floc de départ est montré, pas ajouté à la marge.

### Point 12 : Pertes des premiers jours (🟢 Corrigé)

- **Problème** : Aucune perte de transport ni d'adaptation.
- **Origine** : Le cycle commençait avec tous les poissons vivants.
- **Correction** : Champ « Pertes à la mise en charge (%) » : survie réduite, alevins morts quand même payés.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi : 10 % de pertes → survie × 0,9, achat des alevins inchangé. Vaut 0 par défaut.

### Point 58 : Poissons invendables (🟢 Corrigé)

- **Problème** : Tous les poissons vivants étaient vendus.
- **Origine** : Pas de champ.
- **Correction** : Champ « Part invendable (%) ».
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi : les ventes baissent d'autant.

### Points 33, 35, 47, 50 : Altitude, rendement de l'aérateur, évaporation, eau du puits (🟢 Corrigé)

- **Problème** : Ces valeurs étaient imposées à toutes les fermes.
- **Origine** : Absentes de la fiche.
- **Correction** : Champs ajoutés : altitude, rendement de l'aérateur, évaporation (mm/jour), alcalinité et nitrate de l'eau neuve.
- **Test** : `tests/test_plan_avertissements.py` : chaque champ doit changer le bon chiffre.
- **Résultat** : Réussi. Altitude 1 000 m : O₂ minimum 3,20 au lieu de 3,97. Rendement deux fois plus faible : électricité × 2. Pluie et fuites restent absentes (écrit dans les limites).

### Points 39, 40 : Électricité des pompes, aérateur de secours (🟢 Corrigé)

- **Problème** : Le plan n'en parlait pas.
- **Origine** : Conseils sur la page Oxygène seulement.
- **Correction** : Le plan dit que l'électricité des pompes n'est pas comptée, et conseille groupe, oxygène de secours, alarme et aérateur de réserve.
- **Test** : `tests/test_plan_avertissements.py`, écran regardé.
- **Résultat** : Réussi. La puissance et les heures réelles des machines ne sont pas demandées.

### Point 45 : Sel contre le nitrite (🟢 Corrigé)

- **Problème** : Le prix du sel était demandé, mais le sel jamais proposé.
- **Origine** : Option absente de la fiche.
- **Correction** : Option « Sel contre le nitrite » : le plan en demande quand le nitrite dépasse 1 mg/L.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi. En eau neuve (essai de 30 jours) : 20 kg de sel, survie 88,3 → 89,8 %.

### Points 26, 29, 44 : Explications sous les champs (🟢 Corrigé)

- **Problème** : C:N, probiotique et bicarbonate pouvaient être mal compris.
- **Origine** : Textes d'aide trop courts.
- **Correction** : Sous les champs : le C:N porte sur l'ammoniac, pas celui des livres ; le plan ne compte aucun effet du probiotique ; ne pas remplacer le bicarbonate par la même quantité de chaux ou de soude.
- **Test** : Textes relus, tests de la fiche.
- **Résultat** : Réussi.

### Points 57, 80 : Prix du sac, bassin trop chargé (🟢 Corrigé)

- **Problème** : Un prix de sac ou 20 000 poissons passaient sans un mot.
- **Origine** : Aucun contrôle.
- **Correction** : Avertissement si l'aliment est aussi cher que le poisson, et au-delà de 40 kg/m³ à la récolte.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi. On avertit, on ne bloque pas.

### Point 10 : Croissance trop belle (🟢 Corrigé)

- **Problème** : 919 g en 180 jours était possible sans avertissement.
- **Origine** : Aucun contrôle du résultat.
- **Correction** : Avertissement quand le poids final dépasse celui obtenu au rythme du meilleur essai publié trouvé (79 → 814 g en 24 semaines, SRAC 454), dans les plans, la vue d'ensemble, Production et Comparer.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi. Remplace l'ancien repère de 4,5 g par jour, choisi par le projet, qui laissait passer un plan à 794 g parti de 14 g.

### Points 18, 100 : Page « Ce que le modèle ne sait pas » (🟢 Corrigé)

- **Problème** : Maladies, pannes et autres limites n'étaient écrites nulle part clairement.
- **Origine** : Limites dispersées dans les documents.
- **Correction** : Une page, même texte dans le tableau de bord (Documentation) et dans l'application (À propos, Résultat). 14 limites.
- **Test** : `tests/test_cas_alertes.py` vérifie que les deux textes sont identiques ; écrans regardés.
- **Résultat** : Réussi.

### Points 8, 14, 15, 55 : Taille unique, stress cumulés, séquelles, prix unique (🟡 Écrit dans les limites)

- **Problème** : Le modèle ignore ces effets.
- **Origine** : Simplifications du modèle.
- **Correction** : Écrites dans la page des limites. Le modèle n'a pas changé.
- **Test** : Même test que les points 18 et 100.
- **Résultat** : Dit clairement, pas simulé.

### Point 17 : Morts laissés dans l'eau (🟢 Corrigé)

- **Problème** : L'application demandait de noter les morts, pas de les retirer.
- **Origine** : Texte du bilan du soir.
- **Correction** : Le bilan dit maintenant « Retirez-les ». Dans le modèle, l'ammoniac des morts reste absent : écrit dans les limites.
- **Test** : Tests de l'application.
- **Résultat** : Réussi.

### Point 32 : Creux d'oxygène de la nuit (🟢 Corrigé)

- **Problème** : La mesure n'était demandée que le matin.
- **Origine** : Texte d'aide.
- **Correction** : Conseil ajouté : une fois par semaine, mesurer avant l'aube.
- **Test** : Tests des plans.
- **Résultat** : Réussi. Conseil donné, pas de rappel qui sonne.

### Point 63 : Valeurs négatives remises à zéro (🟢 Corrigé)

- **Problème** : Visible dans l'export seulement.
- **Origine** : Pas d'affichage.
- **Correction** : Avertissement dans l'onglet Audit, avec les quantités.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi.

### Point 68 : Seuils sans source (🟡 En partie)

- **Problème** : Certains seuils disaient seulement « pilote ».
- **Origine** : Texte interne.
- **Correction** : Source publiée pour O₂, NH₃ et nitrate. Les autres disent « choix prudent du projet, pas une limite publiée ». Détails dans `REFERENCES.md`.
- **Test** : `tests/test_api_journal.py`.
- **Résultat** : Réussi. Nitrite, alcalinité, pH, phosphate, MES, Imhoff et CO₂ restent sans limite publiée.

### Point 69 : Même formule écrite deux fois (🟢 Rien à changer, contrôlé)

- **Problème** : NH₃ et calculatrices existent en Python et sur le téléphone.
- **Origine** : Voulu : le téléphone doit marcher hors ligne.
- **Correction** : Rien à changer.
- **Test** : Les tests rejouent les mêmes cas des deux côtés.
- **Résultat** : Réussi.

### Point 71 : Optimum collé à une limite sanitaire (🟢 Corrigé)

- **Problème** : Pas d'avertissement si l'O₂ minimum trouvé touche la limite.
- **Origine** : Seules les bornes des réglages étaient contrôlées.
- **Correction** : Avertissement si O₂, NH₃ ou nitrite est à moins de 5 % de sa limite.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi.

### Point 72 : Nombre de départs de l'optimisation (🟢 Déjà en place)

- **Problème** : La revue proposait 3 départs par défaut.
- **Origine** : **Erreur de ma revue** : le réglage par défaut était déjà 3.
- **Correction** : Rien à changer.
- **Test** : Lecture de la page.
- **Résultat** : Déjà en place.

### Point 73 : Gagnant désigné pour un écart minuscule (🟢 Corrigé)

- **Problème** : Le moindre écart colorait un « meilleur ».
- **Origine** : `comparaison.meilleur` sans seuil.
- **Correction** : Pas de gagnant sous 2 % d'écart ; c'est écrit sur la page.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi : 1,5 % → aucun gagnant, 3 % → un gagnant.

### Point 74 : Durées ou prix différents (🟢 Corrigé)

- **Problème** : Comparaison trompeuse sans avertissement.
- **Origine** : Option « Même durée » éteinte.
- **Correction** : Deux avertissements : durées différentes, prix différents.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi. Aucun avertissement quand tout est pareil.

### Point 78 : Mesure étonnante (🟢 Corrigé)

- **Problème** : Un TAN dix fois plus haut passait sans question.
- **Origine** : Seulement des bornes très larges.
- **Correction** : « Êtes-vous sûr ? » quand la valeur est très loin de la précédente (`terrain.SAUTS`). Dans l'application : avant d'enregistrer. Dans le tableau de bord : juste après.
- **Test** : 13 cas rejoués en Python et sur le téléphone ; écran regardé.
- **Résultat** : Réussi : « Température : 38 contre 28,2 au jour 26 ». Hors ligne, la question n'apparaît que si les anciennes mesures sont déjà sur le téléphone.

### Point 84 : Heure et fuseau (🟢 Corrigé)

- **Problème** : L'heure peut être fausse si le serveur est en UTC.
- **Origine** : Réglage peu expliqué.
- **Correction** : Précisé dans `MISE_EN_SERVICE.md` : rien à régler sur un PC à l'heure du pays, `BFTSIM_FUSEAU` pour Docker.
- **Test** : Relecture.
- **Résultat** : Documenté.

### Point 89 : Résultat supprimé, scénario encore visible (🟢 Corrigé)

- **Problème** : On supprimait le résultat et on retrouvait le scénario dans « Comparer ».
- **Origine** : Ce sont deux listes différentes, sans explication.
- **Correction** : Les fenêtres « Supprimer » et « Renommer » disent que le scénario ne change pas, et où l'enlever.
- **Test** : `tests/test_resultats.py`.
- **Résultat** : Réussi. Rien n'est supprimé en double sans vous le demander.

### Point 90 : Calcul bloqué « en cours » (🟢 Corrigé)

- **Problème** : Il attendait sans fin si le programme de calcul ne tournait pas.
- **Origine** : Ni message, ni durée maximale.
- **Correction** : Après 10 minutes sans rien en cours : message clair. Un calcul de plus de 12 heures est arrêté.
- **Test** : `tests/test_plan_avertissements.py` : attente simulée, calcul sans fin simulé.
- **Résultat** : Réussi.

### Point 99 : Message d'erreur technique (🟢 Corrigé)

- **Problème** : « Le processus de calcul s'est arrêté (code 4294967295) ».
- **Origine** : Code du système affiché tel quel.
- **Correction** : « Le calcul a été interrompu (ordinateur en veille, redémarré, ou mémoire pleine). Relancez-le. » Le code reste dans le détail.
- **Test** : `tests/test_plan_avertissements.py` et `tests/test_etudes.py`.
- **Résultat** : Réussi.

### Point 1 : Croissance jamais comparée à un vrai bassin (🟡 Attend vos mesures)

- **Problème** : 498 g annoncés, jamais vérifiés. Des documents disaient encore 651 g.
- **Origine** : Pas de mesure réelle ; documents anciens.
- **Correction** : Documents mis à jour : les 12 scénarios d'exemple ont été recalculés.
- **Test** : 12 simulations relancées.
- **Résultat** : Documents justes. La croissance, elle, attend vos pesées.

### Point 11 : Survie toujours vers 96 % (🟡 Attend vos mesures)

- **Problème** : Trop belle, sans lien avec les erreurs de conduite.
- **Origine** : Seuils extrêmes, aucune donnée réelle.
- **Correction** : Le plan dit « Survie optimiste ». Pertes de départ (12), panne (13) et eau neuve (24) la font maintenant baisser.
- **Test** : `tests/test_plan_avertissements.py`
- **Résultat** : Réussi pour l'avertissement. La mortalité de tous les jours attend vos morts réelles.

### Point 77 : Jamais comparé à un vrai cycle (🔴 Attend vos mesures)

- **Problème** : C'est le point le plus important, et il reste ouvert.
- **Origine** : Aucun cycle réel mesuré.
- **Correction** : Aucune : je ne peux pas inventer ces mesures. La partie 4 dit quoi noter.
- **Test** : Aucun possible.
- **Résultat** : À faire avec votre premier cycle.

### Relecture du 29/12/2026 : huit défauts de plus (🟡 Corrigés, tests à lancer)

- **Heures du plan** : le calcul commence à 6 h, le plan comptait depuis minuit. L'eau « à 7 h » était celle de 13 h, et l'alerte d'oxygène de nuit regardait la matinée. `ferme.construire_plan`, relevés de sonde. L'oxygène heure par heure des anciens plans est remis à l'heure à la lecture ; leur eau prévue reste celle de 13 h.
- **Morts notés** : rejoués par le calage à la place de la mortalité du modèle ; les pertes à la mise en charge sont retirées du départ, comme dans le plan.
- **Empreinte du modèle** : comprend `economics.py` et `aliments.py`.
- **Réseau** : `bftsim3.lancer` n'ouvre le tableau de bord que sur le poste (`BFTSIM_ADRESSE_TDB` pour l'ouvrir).
- **Calculs en attente** : une erreur passagère de la base n'arrête plus le travailleur.
- **Température du chercheur** : 23 à 32 °C, comme partout.
- **Compte Google** : la liaison réussit même si la copie vers Supabase échoue ; l'échec est noté au journal.
- **Page Stratégie** : la référence de 430 g s'appelle « Référence du modèle, un seul aliment ».
- **Test** : `tests/test_verdict_final.py`. Aucune équation de croissance n'a changé.
