# Pisciculture d'eau douce en Algérie : aide à la décision et feuille de route 2027-2030

**Statut : document de travail (22/12/2026). Les chiffres nationaux viennent d'annonces publiques,
souvent contradictoires. Les calculs se relancent avec `python3 etudes/algerie/calcul.py`.**

## 1. Ce qu'il faut pour prendre une décision stratégique

Un ministre qui veut augmenter la production doit pouvoir répondre à cinq questions, chiffres à l'appui :

1. **Où en est-on vraiment ?** Production réelle, nombre de fermes actives, prix payé au producteur.
   Aujourd'hui, les chiffres publics vont de 250 t à 7 000 t de tilapia pour 2023 : sans une statistique
   fiable, on ne peut ni fixer un objectif ni mesurer un progrès.
2. **Combien veut-on produire, et pour qui ?** Consommation de poisson estimée entre 2,4 et 7 kg par
   habitant et par an (moyenne mondiale environ 20 kg) ; prix visé de 600 à 700 DA/kg.
3. **Avec quel système, où ?** Chaque système consomme autre chose : l'étang consomme de la surface
   et de l'eau ; le biofloc et le RAS consomment de l'électricité et du capital. C'est le travail du
   simulateur et de la page « Comparer les systèmes d'élevage ».
4. **Qu'est-ce qui manque pour y arriver ?** Aliment (usines), alevins (écloseries), électricité, eau,
   techniciens, crédit, débouchés.
5. **Combien ça coûte à l'État, et qu'est-ce que ça rapporte ?** Prime de 50 DA/kg, subventions
   d'investissement, emplois, importations évitées.

Les outils dont on dispose déjà :

- **Le simulateur biofloc** : un bassin, jour par jour (croissance, aliment, qualité de l'eau, énergie).
- **La comparaison biofloc, RAS et étang** : rendement, aliment, électricité et eau par kg, avec des
  indices de conversion publiés au choix et des formules SRAC et FAO.
- **Ce document** : il passe du bassin au pays (tonnes, usines, alevins, GWh, millions de m³, milliards de DA).

Ce qui manque encore, et qu'aucun outil ne remplace : des **mesures de terrain** dans des fermes
algériennes (indice de conversion réel, survie, kWh, mortalité en hiver) pour caler les calculs.

## 2. Ce que dit la recherche sur l'Algérie

| Sujet | Ce qui est publié | Source |
|---|---|---|
| Production de tilapia | environ 7 000 t en 2023 selon un responsable du ministère ; d'autres articles disent 250 t ou 500 t | [Algerie360](https://www.algerie360.com/le-prix-du-tilapia-ne-depassera-pas-700-da-kg-voici-les-ambitions-du-ministere-de-la-peche-2024/), [Team France Export](https://www.teamfrance-export.fr/infos-sectorielles/34097/34097-aquaculture-la-production-de-tilapia-en-algerie-en-pleine-expansion) |
| Objectifs officiels | 12 000 t de tilapia fin 2024 ; 4 000 t de tilapia en 3 ans sur 13 wilayas (nov. 2025) ; plus de 20 000 t de poisson d'élevage par an en 2027 ; 40 000 t en eau douce en 2030 (sur 200 000 t de produits halieutiques) | [Africa24](https://africa24tv.com/algerie-production-de-12-000-tonnes-de-tilapias-dici-fin-2024/), [Algérie Eco 2025](https://algerie-eco.com/2025/11/05/aquaculture-un-plan-pour-produire-4-000-tonnes-de-tilapia-et-45-millions-dalevins/), [APS 2026](https://www.aps.dz/en/economy/agriculture-fisheries/mp5hxt5z-aquaculture-algeria-targets-20-000-ton-fish-output-by-2027), [Algérie Eco 2024](https://www.algerie-eco.com/2024/10/27/lalgerie-vise-a-doubler-sa-production-halieutique-dici-2030/) |
| Aides | prime de 50 DA par kg de tilapia produit depuis janvier 2024 ; aide de 80 % aux projets géothermiques citée en 2015 | [Algérie Brèves News](https://algeriebrevesnews.dz/peche-de-tilapia-aide-de-letat-de-50-da-au-kilo-a-partir-de-janvier/), [WGC 2015](https://pangea.stanford.edu/ERE/db/WGC/papers/WGC/2015/01068.pdf) |
| Prix de vente | 600 à 700 DA/kg visés ; 500 à 550 DA/kg relevés plus tôt (Biskra, Alger) | [Algerie360](https://www.algerie360.com/le-prix-du-tilapia-ne-depassera-pas-700-da-kg-voici-les-ambitions-du-ministere-de-la-peche-2024/), [L'Expression](https://www.lexpressiondz.com/nationale/le-tilapia-s-invite-dans-nos-assiettes-363949) |
| Aliment | aliment local à 170 DA/kg (article ancien) ; usines à Aïn Oussara (6 000 t/an annoncées), Boumerdès, Chelghoum Laïd ; unité d'Ouargla (Hassi Ben Abdallah) attendue fin 2026 | [L'Expression](https://www.lexpressiondz.com/nationale/le-tilapia-s-invite-dans-nos-assiettes-363949), [Algérie Eco 2026](https://algerie-eco.com/2026/11/06/ouargla-lunite-de-production-daliments-de-poissons-operationnelle-avant-fin-2026/) |
| Eau chaude du Sud | nappe albienne à 30-70 °C ; environ 1 500 t/an de tilapia à Ghardaïa et Ouargla (chiffre ancien, repris d'une même source) | [World Energy Council 2013](https://www.worldenergy.org/assets/images/imported/2013/10/WER_2013_9_Geothermal.pdf), [academia.edu](https://www.academia.edu/58464325/Possibility_of_geothermal_exploitation_in_south_Algeria_for_agriculture) |
| Pisciculture intégrée à l'agriculture | tilapia dans les bassins d'irrigation des palmeraies d'Ouargla (projet FAO) | [FAO, agri-aquaculture en zones arides](https://openknowledge.fao.org/server/api/core/bitstreams/67ca9d4a-83cc-4e9b-aa09-fefbccf904f7/content) |
| Électricité | environ 4,7 DA/kWh pour les entreprises (source non officielle) ; barème CREG basse tension de 2021 : 1,78 à 5,48 DA/kWh selon la tranche | [GlobalPetrolPrices](https://www.globalpetrolprices.com/Algeria/electricity_prices/), [CREG](https://creg.gov.dz/wp-content/uploads/2021/11/Tarif-BT-BP-FR.pdf) |
| Consommation | 2,4 à 7 kg de poisson par habitant et par an selon les estimations | [Wikipédia](https://fr.wikipedia.org/wiki/P%C3%AAche_en_Alg%C3%A9rie), [ResearchGate](https://www.researchgate.net/publication/382017454_La_consommation_des_poissons_d'eau_douce_et_de_l'aquaculture_en_Algerie_specialement_le_tilapia_etat_des_lieux_et_perspectives) |

**Ce que cela veut dire pour le choix des systèmes :**

- **Sud (Ouargla, Ghardaïa, El Oued, Biskra)** : eau chaude toute l'année et bassins d'irrigation déjà
  creusés. L'étang ou le bassin agricole aéré y est le moins cher en électricité, et l'eau sert ensuite
  à irriguer (elle n'est donc pas perdue pour l'agriculture). Mais l'évaporation y est forte (calcul ici :
  5 mm/j au centre, 7 mm/j en haut ; le Sahara peut dépasser ces valeurs, à mesurer).
- **Nord et Hauts Plateaux** : hivers trop froids pour le tilapia en plein air. Il faut des bassins
  couverts (biofloc sous serre ou RAS), donc plus d'électricité et de capital, mais près des grands marchés.
- **Barrages et retenues collinaires** : cages flottantes, citées dans les plans nationaux. Elles ne sont
  pas calculées ici (pas d'aliment publié pour ce cas dans le simulateur).

## 3. Calculs

Méthode : on prend les entrées par kg de chaque système (simulateur biofloc, et indices et formules
publiés pour le RAS et l'étang), puis on les multiplie par les tonnes à ajouter. Hypothèses :
2 cycles de 180 jours par an en bassin fermé, 1 cycle en étang ; tilapia récolté à 651 g.
**Ne sont pas comptés** : alevins, main-d'œuvre, investissement, transport, chauffage en hiver.

### Entrées par kg de poisson produit (bas / central / haut)

| Système | Indice de conversion | Aliment kg/kg | kWh/kg | Eau m³/kg | Coût aliment + électricité DA/kg |
|---|---|---|---|---|---|
| Biofloc sous serre | 1,05 | 1,03 (1,03 à 1,03) | 4,38 (4,38 à 4,38) | 0,07 (0,07 à 0,07) | 196 (196 à 196) |
| RAS aéré | 1,39 | 1,37 (1,37 à 1,37) | 2,13 (1,19 à 8,27) | 0,27 (0,14 à 0,41) | 242 (238 à 271) |
| Étang ou bassin agricole aéré | 1,51 | 1,49 (1,44 à 1,54) | 0,26 (0,13 à 0,71) | 3,12 (2,05 à 5,37) | 254 (245 à 264) |

### Production à ajouter d'ici 2027 : 13 000 t/an (valeurs centrales)

| Besoin par an | A. Étangs et bassins agricoles d'abord | B. Équilibré | C. Intensif (bassins fermés) |
|---|---|---|---|
| Aliment (t) | 17 972 | 17 225 | 16 323 |
| Usines d'aliment de 6 000 t | 3,0 | 2,9 | 2,7 |
| Électricité (GWh) | 16,6 | 24,3 | 34,5 |
| Eau (millions de m³) | 28,9 | 21,2 | 9,9 |
| Surface d'étangs (ha) | 603 | 430 | 172 |
| Volume de bassins fermés (m³) | 54 562 | 90 627 | 144 259 |
| Alevins (millions) | 21,0 | 21,1 | 21,2 |
| Coût de l'aliment (milliards DA) | 3,06 | 2,93 | 2,77 |
| Coût de l'électricité (milliards DA) | 0,08 | 0,11 | 0,16 |
| Ventes à 650 DA/kg (milliards DA) | 8,45 | 8,45 | 8,45 |
| Prime de 50 DA/kg (milliards DA) | 0,65 | 0,65 | 0,65 |
| Reste par kg après aliment et électricité (DA) | 409 | 416 | 424 |

### Production à ajouter d'ici 2030 : 33 000 t/an (valeurs centrales)

| Besoin par an | A. Étangs et bassins agricoles d'abord | B. Équilibré | C. Intensif (bassins fermés) |
|---|---|---|---|
| Aliment (t) | 45 622 | 43 725 | 41 435 |
| Usines d'aliment de 6 000 t | 7,6 | 7,3 | 6,9 |
| Électricité (GWh) | 42,0 | 61,8 | 87,7 |
| Eau (millions de m³) | 73,4 | 53,9 | 25,0 |
| Surface d'étangs (ha) | 1 530 | 1 093 | 437 |
| Volume de bassins fermés (m³) | 138 504 | 230 053 | 366 197 |
| Alevins (millions) | 53,4 | 53,5 | 53,7 |
| Coût de l'aliment (milliards DA) | 7,76 | 7,43 | 7,04 |
| Coût de l'électricité (milliards DA) | 0,20 | 0,29 | 0,41 |
| Ventes à 650 DA/kg (milliards DA) | 21,45 | 21,45 | 21,45 |
| Prime de 50 DA/kg (milliards DA) | 1,65 | 1,65 | 1,65 |
| Reste par kg après aliment et électricité (DA) | 409 | 416 | 424 |

### Sensibilité, mix B en 2030 : bas / central / haut

| Besoin | Bas | Central | Haut |
|---|---|---|---|
| Aliment (t) | 42 891 | 43 725 | 44 551 |
| Électricité (GWh) | 53,4 | 61,8 | 109,7 |
| Eau (millions de m³) | 35,4 | 53,9 | 92,0 |
| Reste par kg (DA) | 421 | 416 | 405 |

### Aliment selon l'étude publiée retenue, mix B en 2030

- Indices publiés les plus bas : 36 756 t d'aliment par an, soit 6,1 usines de 6 000 t (Biofloc sous serre 1,05, RAS aéré 1,25, Étang ou bassin agricole aéré 1,10)
- Indices publiés les plus hauts : 54 906 t d'aliment par an, soit 9,2 usines de 6 000 t (Biofloc sous serre 1,05, RAS aéré 2,35, Étang ou bassin agricole aéré 1,76)

**Lecture :**

- **L'aliment est le vrai goulet.** Il faut environ 44 000 t d'aliment par an en 2030, soit **7 usines
  de 6 000 t** (6 à 9 selon l'indice de conversion réel). C'est la décision qui conditionne toutes les autres.
- **Les alevins** : environ 54 millions par an, quel que soit le système. Le plan de novembre 2025 parle
  de 45 millions d'alevins : c'est le bon ordre de grandeur, à faire croître.
- **L'électricité n'est pas un problème national** (42 à 88 GWh/an, soit 0,2 à 0,4 milliard de DA),
  mais c'est un problème de ferme : il faut le réseau ou le solaire sur le site.
- **L'eau** : 25 à 73 millions de m³ par an. La stratégie A en demande le plus, mais si cette eau
  sert ensuite à irriguer, elle est réutilisée.
- **La rentabilité** : après aliment et électricité, il reste environ 410 à 420 DA par kg vendu à 650 DA.
  Ce reste doit payer les alevins, la main-d'œuvre, l'investissement et le crédit : à vérifier ferme par ferme.
- **La prime de 50 DA/kg** coûterait environ 1,65 milliard de DA par an en 2030 pour la production ajoutée.

## 4. Feuille de route

| Phase | Quand | Actions | Indicateur à suivre | Calcul de référence |
|---|---|---|---|---|
| 0. Base fiable | 1er semestre 2027 | Recenser les fermes actives et leur production réelle ; relever prix au producteur et prix de l'aliment | Production 2026 mesurée (et non annoncée) | Remplace les 7 000 t de départ du calcul |
| 1. Fermes pilotes | 2027 | 3 fermes pilotes suivies chaque semaine : un bassin agricole aéré dans le Sud, un biofloc sous serre au Nord, un RAS. Saisie dans l'app mobile | Indice de conversion, survie, kWh/kg, m³/kg réels | Remplace les indices publiés par des valeurs algériennes |
| 2. Aliment et alevins | 2027-2028 | Mettre en service les usines d'aliment annoncées, en viser 3 à fin 2027 et 7 à 2030 ; écloseries régionales pour 20 puis 54 millions d'alevins | t d'aliment local produites ; alevins livrés | 17 000 t d'aliment et 21 M d'alevins pour 2027 ; 44 000 t et 54 M pour 2030 |
| 3. Choix de la stratégie | fin 2027 | Choisir A, B ou C selon les résultats des pilotes et les coûts d'investissement (à chiffrer) | Coût complet par kg dans chaque système | Tableaux de la section 3 |
| 4. Montée en charge | 2028-2030 | Étangs et bassins agricoles : environ 1 100 ha aérés (stratégie B) ; bassins fermés : environ 230 000 m³ ; formation des techniciens ; crédit et prime liés à la production mesurée | Tonnes produites par an : 20 000 t en 2027, puis +6 700 t par an | 33 000 t ajoutées en 2030 |
| 5. Marché | dès 2027 | Circuits de vente (plateforme numérique de tilapia rouge déjà lancée), transformation (filets), suivi du prix au consommateur | Prix moyen et invendus | 650 DA/kg dans le calcul |

## 5. Limites honnêtes

- Les chiffres nationaux sont des **annonces**, souvent contradictoires ; aucune statistique officielle
  2024 ou 2025 n'a été trouvée.
- Le prix de l'aliment (170 DA/kg) est ancien, et le prix du kWh vient d'une source non officielle :
  deux **hypothèses** à remplacer en priorité.
- Les coûts d'investissement (serres, RAS, aérateurs, creusement) ne sont **pas** chiffrés : sans eux,
  on ne peut pas classer les stratégies sur la rentabilité, seulement sur les besoins.
- Le biofloc vient d'un seul scénario du simulateur (100 m³, 180 jours) : il faut d'autres scénarios
  (hiver, autre densité) avant de généraliser.
- Les cages en barrage et le poisson-chat africain ne sont pas calculés.
