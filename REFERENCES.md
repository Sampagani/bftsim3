# Références

Sources utilisées pour les choix du modèle. Pour chacune : ce qu'elle apporte à BFTSim.

La liste de tous les paramètres, avec leur plage publiée et leur effet, est dans
[REFERENTIEL_PARAMETRES.md](REFERENTIEL_PARAMETRES.md).

**À vérifier.** Les pages des articles marqués « à vérifier » n'ont pas pu être ouvertes depuis
l'environnement de travail (réseau bloqué). Leur résumé vient d'une recherche web. Les auteurs
et les titres exacts restent à recopier depuis l'article avant toute citation dans un rapport.

## Apport de carbone dans le biofloc

Ces sources sont à l'origine des trois modes d'apport du carbone (CALCULS_ET_ANALYSES.md,
section C). Voici ce que chacune justifie :

- le mode **continu**, réglé par le pilote, est un réglage du modèle ;
- le mode **une fois par jour** suit la méthode classique d'Avnimelech ;
- le mode **seulement quand le TAN dépasse un seuil** (2 mg N/L) suit la pratique d'ajout à la
  demande.

### Méthode classique (un apport par jour, dosé sur l'azote de l'aliment)

1. **Avnimelech, Y. (1999).** Carbon/nitrogen ratio as a control element in aquaculture
   systems. *Aquaculture* 176, 227–235.
   - C'est le texte de départ de la technique biofloc.
   - Il montre qu'on peut piéger l'ammoniac en ajoutant des glucides pour remonter le rapport
     C/N, et qu'on calcule la dose à partir de l'azote apporté par l'aliment.
2. **Avnimelech, Y. (2009).** *Biofloc Technology – A Practical Guide Book.* World Aquaculture
   Society, Baton Rouge.
   - C'est le guide pratique de la méthode, avec un ajout quotidien de carbone dosé sur
     l'aliment.
   - Les études sur le tilapia citées plus bas s'y réfèrent pour l'ajout de mélasse après le
     repas de midi.
3. **Thèse de doctorat, Wageningen University** (crevette blanche du Pacifique), *à vérifier* :
   <https://edepot.wur.nl/579064>
   - Le meilleur rythme est **une fois par jour**. Ajouter des glucides plus souvent n'est pas
     recommandé.
   - Dans un bassin **mûr**, l'azote et le carbone de l'eau varient peu au cours de la journée,
     quelle que soit la source de glucides.
   - Mettre les glucides à part vaut mieux que les incorporer au granulé : dans le granulé, ils
     ne retiennent pas plus d'azote, et plus de 50 % du carbone est perdu.
4. **Étude sur le tilapia, article hébergé sur Redalyc**, *à vérifier* :
   <https://www.redalyc.org/journal/1953/195358136012/195358136012.pdf>
   - La mélasse est ajoutée **après le repas de midi**, selon Avnimelech (2009).
   - BFTSim garde 13 h comme heure par défaut du mode « une fois par jour ».
5. **Article Springer, DOI 10.1007/s40071-015-0117-7**, *à vérifier* :
   <https://link.springer.com/article/10.1007/s40071-015-0117-7>
   - Il calcule le carbone à ajouter à partir de l'azote de l'aliment :
     ΔGlucides = [ΔN × (C:N)] × %C⁻¹.
   - La mélasse contient environ 22 % de carbone.
   - Il vise un C/N de 15 à 20, alors qu'un aliment commercial est vers 10.

### Ajout à la demande (seuil de TAN)

6. **Étude de 2020 sur la mise en route de la nitrification** (notice AGRIS de la FAO),
   *à vérifier* :
   <https://agris.fao.org/search/en/providers/122535/records/65de48840f3e94b9e5ccf049>
   - Elle compare un ajout unique de glucose (C/N 20), un ajout de glucose **seulement quand le
     TAN dépasse 2 mg/L**, et un support de polycaprolactone seul.
   - L'ajout unique a donné la meilleure nitrification. L'ajout au-dessus de 2 mg/L a
     **allongé** la mise en route de la nitrification.
   - C'était un bassin neuf, pas un bassin mûr.
   - BFTSim reprend ce seuil de 2 mg/L comme valeur par défaut du mode « seulement quand le TAN
     dépasse le seuil ».
7. **Étude de 2025 sur la crevette d'eau douce, DOI 10.2478/aoas-2025-0089**, *à vérifier* :
   <https://reference-global.com/article/10.2478/aoas-2025-0089>
   - Elle reprend la règle d'Avnimelech (2012) : **20 g de source de carbone pour convertir
     1 g de TAN**.
   - C'est la base d'une dose calculée sur le TAN mesuré plutôt que sur un calendrier fixe.

### Dose de mélasse et de bicarbonate : repères publiés (ajout du 22/12/2026)

- **Hargreaves, J. A. (2013). Biofloc Production Systems for Aquaculture. SRAC 4503**, lu en
   entier : <https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf>
   - Contrôle de l'ammoniac **tout hétérotrophe** : « pour 1 kg d'aliment à 30-38 % de
     protéines, ajouter 0,5 à 1 kg de glucides comme le sucre ».
   - Mise en route : 15 à 20 mg/L de sucre pour 1 mg/L d'azote ammoniacal.
   - **Une fois le bassin mûr, l'apport de carbone devient facultatif** : les bactéries
     nitrifiantes tiennent l'ammoniac et le nitrite. Du carbone peut être ajouté de temps en
     temps, quand l'ammoniac monte.
   - La nitrification consomme le plus d'alcalinité : il faut alors plus de bicarbonate.
- **Ebeling, Timmons & Bisogni (2006), Aquaculture 257 : 346-358** (stœchiométrie) :
  7,05 g d'alcalinité (en CaCO3) par g d'azote nitrifié, 3,57 g en voie hétérotrophe.
- **Étude brésilienne sur le tilapia et la mélasse** (Anais da Academia Brasileira de
  Ciências), *résumé seulement, texte complet non lu* :
  <http://www.scielo.br/j/aabc/a/4M8wWjC8Y8ydvLFbPYH9cjw/?lang=en>
  - Mélasse ajoutée chaque jour les 10 premiers jours, puis chaque semaine.

**Ce que dit le simulateur, scénario par défaut (180 jours, 100 m³)** :

| Mode d'apport du carbone | Mélasse | Mélasse par kg d'aliment | Bicarbonate | Récolte | Poids final | Eau ajoutée |
|---|---|---|---|---|---|---|
| Continu, selon le TAN excrété (défaut jusqu'au 22/12/2026) | 2 053 kg | 0,57 kg | 322 kg | 3 453 kg | 640 g | 93 m³ |
| Seulement si le TAN dépasse 1 ou 2 mg/L (**défaut depuis le 22/12/2026**, seuil 2) | 0 kg | 0 kg | 473 kg | 2 682 kg | 498 g | 13 m³ |

- Le mode continu est dans la fourchette tout hétérotrophe de SRAC 4503 (0,5 à 1 kg de sucre ;
  la mélasse contient moins de sucre que le sucre pur). Il n'est donc pas exagéré **pour cette
  méthode**, mais c'est la méthode la plus gourmande en carbone.
- Sans apport, la nitrification tient le TAN sous 0,5 mg/L, mais elle consomme plus de
  bicarbonate (+47 %) et le nitrate monte à 743 mg N/L en fin de cycle.
- Dans le simulateur, la mélasse nourrit aussi le floc que le poisson broute (1 063 kg de
  matière sèche en mode continu contre 522 kg sans apport) : d'où 22 % de récolte en moins
  sans mélasse. Cet effet n'a pas été vérifié sur une ferme.
- **Décision du 22/12/2026** : le mode par défaut du simulateur devient « au besoin » (seuil
  2 mg N/L), comme le recommande SRAC 4503 pour un bassin mûr. Le mode continu reste disponible
  (`carbon_dosing: {mode: continu}`).

### Sources de carbone

8. **Soliman & Abdel-Tawwab (2022), DOI 10.2478/aoas-2022-0025** :
   <https://reference-global.com/article/10.2478/aoas-2022-0025>
   - La farine de blé donne un meilleur floc que la mélasse. Ce résultat est déjà utilisé dans
     `biology.py` pour la source « farine de blé ».
   - Le son de blé, glucide à dégradation lente, peut simplifier la conduite.

## Aliments par tranche de poids (programme par défaut)

9. **FAO, Aquaculture Feed and Fertilizer Resources Information System (AFFRIS), fiche « Nile
   tilapia : nutritional requirements »**, *à vérifier* :
   <https://fao.org/fishery/affris/species-profiles/nile-tilapia/nutritional-requirements/en>
   - Jeunes juvéniles de 0,02 à 10 g : régime plus riche en protéines, lipides, vitamines et
     minéraux (protéine 35 à 40 %, 45 à 50 % pour les larves).
   - Subadultes de 10 à 25 g : plus d'énergie venant des lipides et glucides, moins de protéine.
   - Adultes de plus de 25 g : encore moins de protéine.
   - BFTSim en tire ses tranches par défaut : 40 % jusqu'à 10 g, 35 % de 10 à 25 g, 30 % de 25 à
     100 g, 28 % au-delà. Les valeurs 35, 30 et 28 % sont choisies dans les fourchettes des revues
     (juvéniles 30 à 40 %, adultes 20 à 30 %) ; la page FAO n'a pas pu être relue en entier.
10. **FAO, table d'alimentation du tilapia en étang (AFFRIS, table 24)**, *à vérifier* :
    <https://www.fao.org/fileadmin/user_upload/affris/img/Niletilapia_table/table_24.pdf>
    - Classes : alevins de 5 à 20 g, juvéniles de 20 à 100 g, grossissement au-delà de 100 g.
    - BFTSim en garde le seuil de 100 g pour l'aliment de finition.

## Probiotique

Effets du probiotique dans BFTSim (seulement quand il est donné, proportionnels à son
efficacité) : digestion (`fish.probiotic_adc_gain`, +4 % par défaut), stress
(`fish.probiotic_stress_protection`, 30 %), mortalité due au NH₃
(`fish.probiotic_uia_protection`, 65 %), eau (`bio.k_probiotic` +12 % et
`bio.k_probiotic_nit` 0 % de croissance bactérienne par facteur 10 de dose, au plus 100 fois le fond). Les preuves sont
réelles mais variables selon la souche, la dose et le système : les valeurs par défaut sont
prudentes et réglables.

11. **Méta-analyse : les probiotiques alimentaires améliorent la croissance, la réponse
    immunitaire et la résistance aux maladies du tilapia**, *à vérifier* :
    <https://www.researchgate.net/publication/377952821_Meta-analyses_indicate_that_dietary_probiotics_significantly_improve_growth_immune_response_and_disease_resistance_in_tilapia>
    - Conclusion générale positive (croissance, immunité, résistance). Les tailles d'effet
      n'ont pas pu être relues.
12. **Oliveira et al. (2025), Aquaculture Nutrition, probiotiques chez le tilapia en biofloc à
    forte densité** (PDF lu en entier le 30 décembre 2026) :
    <https://doi.org/10.1155/anu/5868806>
    - Pas de différence de croissance dans deux essais, sauf l'indice de conversion dans un
      essai. C'est la raison des valeurs prudentes en biofloc.
    - Essai A (poissons de 180 à 500 g, 109 jours) : indice 1,38 au témoin, 1,27 et 1,44 avec
      probiotique (p = 0,586) ; survie 89, 97 et 97 % (non significatif).
    - Essai B (juvéniles, 90 jours) : indice 1,12 au témoin, 1,05 et 1,03 avec probiotique
      (p = 0,005) ; survie 76, 87 et 90 % (p = 0,167) ; aucun gain de croissance.
    - Bassins de 3 785 L, densité élevée : c'est l'essai le plus proche d'une conduite de ferme.
13. **Bacillus subtilis chez les alevins de tilapia : croissance, enzymes digestives,
    immunité** :
    <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12071117/>
    - Enzymes digestives plus actives, meilleure croissance et efficacité alimentaire, survie
      inchangée. Base de l'effet « digestion ».
14. **Bien-être et croissance du tilapia avec probiotique alimentaire** :
    <https://pmc.ncbi.nlm.nih.gov/articles/PMC11018433/>
    - Indicateurs de bien-être et de stress. Base de l'effet « stress », avec la revue
      ci-dessous (cortisol plus bas 24 h après un stress de transport).
15. **Revue : Bacillus comme probiotiques en élevage de tilapia**, *à vérifier* :
    <https://www.researchgate.net/publication/378531961_Bacillus_sp_as_potential_probiotics_for_use_in_tilapia_fish_farming_aquaculture_-_a_review>
    - Les Bacillus baissent l'ammoniac, le phosphate, le nitrate, le nitrite et la DCO.
16. **Bacillus multisouche en biofloc tilapia (MDPI, 2025)**, *à vérifier* :
    <https://www.mdpi.com/2673-9496/6/3/33>
    - Moins d'ammoniac toxique et de nitrate ; nitrite d'environ 12,8 à 6,3 mg/L par rapport au
      témoin. Base de l'ancien effet « nitrification » (0,10), mis à 0 le 30 décembre 2026.
17. **Liao et al. (2023), Animal Nutrition 15:375, doi 10.1016/j.aninu.2023.05.016** :
    - Mortalité au challenge NH₃ aigu de 25 % à 8,75 % à la dose efficace : protection NH₃ de
      65 %.

18. **Zabidi et al. (2021), Animals 11(12):3514, doi 10.3390/ani11123514**, tilapia rouge en
    biofloc avec ou sans probiotique (lu en entier jusqu'aux résultats) :
    <https://pmc.ncbi.nlm.nih.gov/articles/PMC8697905/>
    - Indice de conversion : eau claire 1,39 ; biofloc 0,92 ; biofloc + probiotique multisouche 0,76.
    - NH4-N 3,8 / 2,97 / 2,60 mg/L et NO2-N 2,0 / 1,45 / 0,84 mg/L (eau claire / biofloc /
      biofloc + probiotique).
    - Survie après une infection à *Streptococcus agalactiae* : 40 % sans protection, 83 % en
      biofloc + probiotique (5 jours). Survie hors infection non différente (84 à 91 %).
    - Petits aquariums de 6 L, 4 semaines, alevins : effet réel mais à confirmer à l'échelle d'une
      ferme.
19. **Méta-analyse de 67 études chez le tilapia (Aquaculture International 2024,
    doi 10.1007/s10499-024-01404-8)**, résumé seulement : indice de conversion nettement plus bas
    avec probiotique ; survie hors maladie pas nettement plus haute ; survie après infection plus
    haute.
20. **Dose de produit** : 3 g/m³ tous les 3 jours d'un produit à ~1e9 UFC/g, selon le fabricant,
    en bassins de biofloc de 50 m³ (Aquaculture Science and Management 2025,
    doi 10.1186/s44365-025-00008-4) ; 0,1 g/m³ conseillé pour un produit à 2,5e10 UFC/g
    (MDPI 2025, source 16). Valeurs par défaut du coût du probiotique (`eco.probiotic_g_m3`,
    `eco.probiotic_interval_j`).
21. **Prix** : produits à 1e9 UFC/g affichés 200 à 710 roupies le kg chez des fournisseurs
    indiens (annonces IndiaMART, décembre 2026), soit environ 3 à 8 dollars ; prix rendu en
    Algérie inconnu. La page Stratégie prend 1 500 DA/kg comme hypothèse, à remplacer par un
    devis.

22. **Nitrate** : Monsees et al. 2017, pas plus de 500 mg/L de NO₃-N pour le tilapia du Nil
    (résumé : https://thefishsite.com/articles/chronic-exposure-to-high-nitrate-concentration-reduces-growth-and-affects-health-of-juvenile-nile-tilapia-in-ras).
    Stress chronique dès 300 mg/L selon une revue de 2025
    (https://link.springer.com/article/10.1007/s10499-025-02379-w). Alerte à 300.
23. **NH₃ libre** : 75 jours, juvéniles de tilapia du Nil : aucun effet à 0,068 mg N/L, croissance
    réduite à 0,144 (résumé : https://agris.fao.org/search/en/records/65dfd33c4c5aef494fe5d140).
    Alerte à 0,08.
24. **Oxygène et appétit** : Tran-Duy et al. 2012 (résumé) : l'appétit des poissons de moins de
    100 g plafonne vers 3 mg/L ; au-dessus de 200 g il augmente encore jusqu'à 6 mg/L.
25. **Sans oxygène** : FAO AC168E (https://www.fao.org/4/ac168e/ac168e00.htm) : d'autres espèces
    de tilapia meurent en 1 à 2 h sans accès à l'air. Rien de chiffré trouvé pour le tilapia du
    Nil : la vitesse retenue (`fish.Z_anoxie_max`) est un ordre de grandeur.
26. **Démarrage du floc** : environ 30 jours (https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7241270/).
27. **Entretien du poisson** (`fish.a_E` = 0,28, soit 70 kJ/kg⁰·⁸/j) : Schrama et al. 2018,
    8 essais de tilapia, 56 à 89, moyenne 71 (https://doi.org/10.1017/S0007114518000259).
28. **Entretien du poisson et température** (`fish.q10_maint` = 1,8) : tilapia du Nil, entretien plus
    élevé de 63 % à 32 °C qu'à 24 °C, soit un Q10 de 1,84 calculé ici (Aquaculture, université de
    Wageningen, https://edepot.wur.nl/634101, résumé) ; oxygène consommé au repos de 18 à 38 °C,
    Q10 de 1,79 (Journal of Thermal Biology 2022, 103206, https://doi.org/10.1016/j.jtherbio.2022.103206, résumé).
    En sens contraire : Mishrigi et Kubo 1978, de 20 à 26 °C, presque aucun effet au-dessus de 100 g.
29. **Déchets lents** (`bio.k_H_XF` = 5,2 à 30 °C, valeur non changée ; plage 0,5 à 5,8) : cellulose avec
    oxygène, à 20 °C : 0,35 à 0,70 et 0,6 à 1,0 et 3,0 /j (Elbahrawi 2021, thèse,
    https://uwo.scholaris.ca/server/api/core/bitstreams/c661282f-b93c-4eb1-8fd5-23465ffca3ff/content) ;
    1,14 /j (Kim et al. 2022, https://pubmed.ncbi.nlm.nih.gov/34461471/, résumé) ; 3,74 /j (Ahmed 2020, thèse,
    https://uwo.scholaris.ca/server/api/core/bitstreams/31b5fd4e-d490-4d7e-8e5f-1e6ef2f39344/content).
    Aucune mesure trouvée sur des fèces de tilapia avec oxygène.
30. **Valeurs ramenées dans la plage publiée** (28 décembre 2026) :
    - MES (cible 400, gêne et alerte 500) : 200 à 500 mg/L conseillés, Hargreaves 2013, lu (https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production%20Systems%20for%20Aquaculture.pdf).
    - Lumière et MES (`bio.k_light_tss` = 0,174) : modèle QUAL2K, Montana DEQ 2013, résumé
      (https://deq.mt.gov/files/Water/WQPB/Standards/PDF/LowerYellowstoneModel2013/WQPBDMSTECH22FinalCombo.pdf).
      Valeur de rivière ; aucune mesure trouvée sur du biofloc.
    - Algues et CO₂ (`bio.K_CO2_ALG` = 0,03) : Chlorella 2,5 µmol/L, Ji et al. 2017, résumé.
    - Algues et azote (`bio.K_N_ALG` = 0,02) : 0,01 à 0,045 mg N/L, manuel de Cornell, chapitre 12, lu.
    - Phosphore digéré (`fish.ADC_phos` = 0,45) : 0,41 à 0,49 sans phytase, 0,64 à 0,65 avec.
    - Estomac (`fish.R_stom_max`) : 0,0196 à 10 g et 0,0127 à 200 g, Nawwab 1987 (passages lus : aliment sec, après
      48 h de jeûne, estomac rempli à 72-83 % ; https://www.storre.stir.ac.uk/handle/1893/31334). **Non retenu** : rien de mesuré sous 10 g, et 0,02 fait
      finir l'essai de nurserie (0,66 g au départ) 53 % trop bas. L'app garde 0,06.
    - Taille du floc (`fish.d_floc_um` = 74) : Ekasari et al. 2014. Écart des branchiospines (40 µm) :
      unités de l'étude à confirmer.
    - Chasse à vue (`fish.W_vis` = 25) : l'adulte ne chasse plus à vue, Northcott 1988 et Zoologia 2015,
      résumés ; 25 g = taille adulte d'un tableau de la FAO.
31. **Appétit du tilapia en eau chaude** (`fish.b_T_high` : 4 → 1, 29 décembre 2026) :
    - Likongwe et al. 1996, lu (https://ecowin.org/pdf/documents/Likongwe%201996%20effect%20of%20water%20temperature%20and%20salinity%20of%20tilapia%20growth.pdf) :
      56 jours en eau douce, départ 4,75 g. Poids final 24,4 g à 24 °C, 30,8 g à 28 °C, 31,5 g à 32 °C ;
      pas de différence significative entre 28 et 32 °C. Ration fixe de 3 % par jour.
    - Workagegn, lu (https://thefishsite.com/articles/evaluation-of-growth-performance-feed-utilization-efficiency-and-survival-rate-of-juvenile-nile-tilapia-reared-at-different-water-temperature) :
      90 jours. Classement 32 > 30 > 28 > 34 > 26 > 24 °C ; à 34 °C, 24,6 % de poids en moins qu'à 32 °C.
    - Wageningen 2023, lu (https://edepot.wur.nl/634101) : à la ration haute (90 % de la satiété mesurée avant l'essai), les
      poissons de 40 à 130 g reçoivent 1,7 à 1,9 g/j à 32 °C et 1,7 g/j à 24 °C.
    - Pandit et Nakamura 2010, résumé (https://www.nepjol.info/index.php/ON/article/view/4331) : croissance et
      survie réduites à 35 et 37 °C par rapport à 27 et 32 °C.
    - La valeur 1 est **calée** sur ces essais, elle n'est pas publiée. Poissons de moins de 140 g : rien
      trouvé sur les plus gros. À 34 °C les études ne sont pas d'accord (Azaza 2008 : moins bien qu'à 26 °C).

32. **Page Croissance** (29 décembre 2026) : plages et valeurs conseillées dans `bftsim3/croissance.py`.
    Sources ajoutées, vues en **résumé de recherche seulement** (pages non lues) :
    - Protéines : 298 g/kg de 400 à 700 g
      (https://www.globalseafood.org/advocate/grow-out-protein-requirements-of-nile-tilapia-fed-fishmeal-free-diets/) ;
      400, 340 et 300 g/kg sous 20 g, de 20 à 200 g et de 200 à 600 g ; à 96 et 264 g, différence seulement
      entre 25 % et 30 à 45 % (Al Hafedh 1999, https://agris.fao.org/search/en/records/65de30adb766d82b18fc8d6d).
    - Repas en biofloc : 4 par jour de 5 à 20 g (https://agris.fao.org/search/en/records/685144f253e52c13fc75eabb) ;
      2 par jour chez l'alevin (https://www.was.org/Meetings/ShowAbstract.aspx?Id=43240) ; un essai vers 32 g
      juge 1 repas suffisant (https://www.bdpa.cnptia.embrapa.br/consulta/marc?id=1123914). Pas d'accord entre
      elles. L'app n'accepte pas moins de 2 repas.
    - Densité : à 100, 150 et 200 poissons/m³ (départ 11,5 g, 90 jours), meilleur poids à 100, plus de kilos à
      150 et 200 (https://agris.fao.org/search/en/records/66263039d3a67e33644240c5).

33. **Avertissement en eau chaude** (au-dessus de 30 °C, 29 décembre 2026 ; aucune formule changée) :
    - Dey et al. 2023, résumé, résultats et tableaux lus (https://edepot.wur.nl/634101) : tilapias de 38 à 137 g, à 24 et 32 °C.
      Entretien 51 et 83 kJ/kg⁰·⁸/j (+63 % ; l'app calcule +60 %), rendement de croissance semblable (70 et 72 %).
      À 50 % de la satiété, l'indice de consommation moyen passe de 0,83 à 0,96 ; à 90 %, il ne change pas.
      Gras déposé 58 et 47 kJ/kg⁰·⁸/j (−19 %), protéine déposée 45 et 42 (−7 %).
    - Dans l'app, la ration ne suit pas la température et l'énergie du gain est fixe
      (`fish.ed_inc_const`) : tout le manque d'énergie devient du poids perdu. Poids mesuré : 378 g à 28 °C,
      266 g à 32 °C, ration 0,82.
    - En sens contraire de la baisse : Likongwe 1996 (n° 31), ration fixe, pas de baisse de 28 à 32 °C de 5 à 31 g.
    - Essais dans l'app (page Croissance, 5 000 poissons dans 100 m³) : 508 g à 28 °C, ration 0,82 ; 296 g à
      32 °C, ration 0,82 ; 424 g à 32 °C, ration 0,94. Plus d'aliment rattrape donc une partie de la baisse
      seulement : aucune ration n'est conseillée en chiffres. Rien trouvé à 32 °C au-dessus de 140 g.

34. **Contrôle d'une analyse d'eau** (« Mon eau », 29 décembre 2026 ; aucune formule du modèle) :
    - Balance ionique : écart = (cations − anions)/(cations + anions), en meq/L. Les laboratoires acceptent
      en général moins de 5 % environ (« A Survey of Charge Balance Errors on Published Analyses of Potable
      Ground and Surface Waters », https://literature.wolkersdorfer.info). Pour moins de 3 meq/L d'anions,
      ±0,2 meq/L (Hill Labs, note 13213v7, https://www.hill-labs.co.nz/media/hbzngknw/13213v7_technical-note-anion-cation-balances.pdf).
      Cette note est plus stricte entre 3 et 10 meq/L (±2 %) : l'app garde 5 %, car elle avertit sans bloquer.
      Extraits des pages lus par une recherche, pas les documents entiers.
    - Conductivité → sels dissous : rapport de 0,54 à 0,96 selon l'eau, le plus souvent 0,55 à 0,75
      (attribué à Hem, USGS, par https://planetcalc.com/9427/ ; l'original n'a pas été lu). L'écart est trop
      grand pour calculer une salinité : la conductivité est gardée pour information.

## Le floc comme probiotique naturel (30 décembre 2026)

Cette partie justifie le chapitre 12 du guide, qui présente le biofloc et le probiotique comme
un même travail. Elle ne change aucune valeur du modèle.

35. **Le floc fait déjà le travail d'un probiotique** :
    - Avnimelech, *Biofloc Technology – A Practical Guide Book* (texte numérisé, déjà cité
      en source 2) : le système biofloc protège le poisson par un effet probiotique, avec des
      bactéries qui apparaissent d'elles-mêmes et non des souches choisies ; l'auteur ajoute que
      des cultures sélectionnées peuvent faire mieux.
    - Revue « Biofloc : ce qui marche, ce qui échoue » 2024 (<https://doi.org/10.1155/2024/7496572>) :
      propriétés probiotiques du floc, PHB, concurrence pour la place et la nourriture.
    - Shourbela et al. 2021 (<https://doi.org/10.3390/ani11010184>) : « effet probiotique
      naturel », floc à environ 30 % de protéines brutes.
    - Raza et al. 2024 (<https://doi.org/10.3390/ani14101489>) et Yu et al. 2023
      (<https://doi.org/10.3390/antiox12020398>) : mêmes termes, plus l'immunité et les IgM.
    - Mannan-oligosaccharides et glycérol en biofloc 2020 (<https://doi.org/10.3390/ani10101724>) :
      plus de *Bacillus* dans l'intestin, moins de *Vibrio*, *Aeromonas* et *Pseudomonas*,
      meilleure croissance et meilleur indice de conversion.

36. **Les quatre systèmes comparés** (source secondaire) : un essai de Haraz et collaborateurs
    cité par la revue 2024 ci-dessus donne, pour le tilapia du Nil, un indice de conversion de
    1,89 en eau claire, 1,80 en eau claire avec *Bacillus*, 1,54 en biofloc et 1,41 en biofloc
    avec *Bacillus*. Chiffres lus dans la revue, pas dans l'article d'origine : à recopier
    depuis la source avant toute citation dans un rapport.

37. **Asha et al. (2024), Biology 13:299, doi 10.3390/biology13050299** (PDF lu en entier),
    trois produits du commerce en biofloc, 90 jours, aucun bassin témoin sans probiotique :
    - Survie 67,7 %, 86,0 % et 85,7 % selon le produit ; gain de poids 42,1, 43,5 et 51,7 g ;
      indice 0,73, 0,71 et 0,67 (différences non significatives).
    - Villosités intestinales presque de moitié plus longues avec le produit qui contient aussi
      des enzymes. C'est l'argument du guide pour dire que le choix du produit compte.

38. **Maas et al. (2021), Aquaculture 533:736226, doi 10.1016/j.aquaculture.2020.736226**
    (PDF lu en entier), eau claire, aliment végétal, 42 jours, 60 mg de produit par kg d'aliment :
    - Indice de conversion 1,33 au témoin, 1,25 avec le probiotique, 1,11 avec des enzymes ;
      croissance +5,5 % avec le probiotique. Les deux ensemble n'ajoutent rien.
    - Le résumé de l'article annonce 1,27 là où le tableau donne 1,25 : c'est le tableau qui est
      repris ici.

39. **Padeniya et al. (2023), Journal of Fish Diseases, doi 10.1111/jfd.13833** (résumé seulement) :
    mortalité après infection par *Streptococcus iniae* plus basse avec probiotique en biofloc,
    aux deux infections (p < 0,05). Les pourcentages sont dans l'article payant : la direction est
    sûre, l'ampleur ne l'est pas.

40. **Méta-analyses récentes** (extraits de recherche web, articles non ouverts) :
    - Laverde et al. 2026, *Reviews in Aquaculture* (<https://doi.org/10.1111/raq.70199>) :
      meilleur gain de poids et meilleur indice ; effets plus réguliers en système fermé qu'en
      étang ouvert. Résumé de presse spécialisée :
      <https://www.mispeces.com/en/news/Farming-system-shapes-probiotic-efficacy-in-tilapia/>
    - Méta-analyse brésilienne 2026
      (<https://www.scielo.br/j/cab/a/7SLRDSNCzFXpG56n4gxRRFM/?lang=en>) : +6,69 g de gain moyen
      sur 7 études.

41. **Sécurité des souches** : la FAO demande d'écarter les souches porteuses de gènes de
    résistance aux antibiotiques transférables
    (<https://openknowledge.fao.org/server/api/core/bitstreams/2fda2226-b000-4cee-8186-8cacab86316b/content>).
    Des gènes d'entérotoxines ont été trouvés dans des produits du commerce
    (extrait de recherche :
    <https://www.researchgate.net/publication/353282760_Prevalence_of_enterotoxin_genes>).
    C'est la base de la liste d'achat du chapitre 12. Aucune règle algérienne sur les
    probiotiques en aquaculture n'a été trouvée.

42. **Algérie** : aucun essai de probiotique sur tilapia n'a été trouvé en Algérie
    (recherche du 30 décembre 2026). Travaux voisins : *Bacillus* halotolérants isolés de la
    grande sebkha d'Oran, avec activité antimicrobienne (<https://sciforum.net/paper/13139>) ;
    bactéries lactiques isolées de poissons au large de Mostaganem
    (<https://doi.org/10.3390/life13091833>) ; production de spores de *Bacillus* sur mélasse à
    l'échelle de 100 L, 1,5 × 10⁹ spores/mL (extrait de recherche). Aucune étude trouvée sur le
    sirop de datte comme milieu de culture : c'est un sujet ouvert.

## Souches d'un produit algérien et cadre du projet (30 décembre 2026)

Cette partie justifie le chapitre 13 du guide, qui décrit un produit de l'équipe du projet.
Elle ne change aucune valeur du modèle, et aucun essai de ce produit n'a été mesuré.

47. **Les trois souches de PROBIO MIX, cherchées une par une** (extraits de recherche, sauf
    mention contraire) :
    - *Bacillus subtilis* : déjà couvert par les sources 17 (Liao 2023, protection contre
      l'ammoniac) et 38 (Maas 2021, enzymes et indice de conversion), toutes deux lues en entier.
    - *Bacillus licheniformis* : avec *B. subtilis* dans l'eau d'élevage, qualité d'eau,
      croissance et résistance à une infection améliorées chez le tilapia du Nil
      (<https://doi.org/10.1007/s10499-024-01503-6>) ; même association en aquaponie
      (<https://doi.org/10.1080/10454438.2021.1986192>). En biofloc, le mélange multisouche de
      la source 16 baisse les composés azotés sans gain de croissance.
    - *Bacillus velezensis* : dans l'aliment, souche S141, croissance et immunité améliorées à
      10⁶ et 10⁸ UFC/g sur 90 jours (<https://pubmed.ncbi.nlm.nih.gov/42309366/>) ; souche
      AAHM-BV2302, protection contre *Streptococcus agalactiae*
      (<https://doi.org/10.3390/antiox14111356>). En biofloc à forte densité, la souche AP193
      n'améliore pas la croissance : c'est la source 12, lue en entier.
    - Les trois souches ensemble n'ont été trouvées dans aucun essai publié.

48. **Cadre institutionnel** : la DGRSDT, direction générale de la recherche scientifique et du
    développement technologique, dépend du ministère de l'Enseignement supérieur et de la
    recherche scientifique. Elle lance les PNR, programmes nationaux de recherche, répartis en
    trois axes dont la sécurité alimentaire. Appels et résultats sur
    <https://pnr.dgrsdt.dz/> et <https://www.dgrsdt.dz/>. Aucune page publique confirmant le
    numéro ni la série du projet cité au chapitre 13 n'a été trouvée : ces éléments viennent de
    l'équipe et sont à recopier de la lettre de la DGRSDT.

## Mise à niveau des bassins existants (30 décembre 2026)

Cette partie justifie la section « Commencer par les bassins qui existent déjà » du chapitre 13.
Aucune de ces sources n'entre dans le moteur de calcul.

43. **Ce qui existe déjà en Algérie** : une thèse de l'université de Biskra citant les services
    des pêches compte environ 300 bassins agricoles empoissonnés et 84 bassins de plus de
    1 000 m³ en 2021, conduits à faible densité
    (<http://thesis.univ-biskra.dz/6949/1/Th%C3%A8se%20doctorat%20finale%20Mechouma%20hakim%20010.pdf>).
    Chiffre de 2021, le plus récent trouvé. Repères de wilaya en 2026 (presse) : Naâma vise 25 t
    de tilapia, Batna a formé 351 agriculteurs depuis 2019, Chlef a vendu son premier tilapia
    rouge en décembre.

44. **Le biofloc en bassin de terre, sans bâche** : essai en bassins de 200 m² à 5 poissons/m²
    associant biofloc et un mélange de *Bacillus*, qui conclut que l'association est applicable
    en bassin de terre (AACL Bioflux 2022, <https://bioflux.com.ro/docs/2022.424-435.pdf>).
    Les pourcentages d'économie annoncés dans cet article n'ont pas pu être rattachés à un poste
    de coût précis : ils ne sont pas repris dans le guide.

45. **Aération et électricité** (repères pour comparer, pas des valeurs du modèle) :
    - 100 à 150 CV par hectare en tilapia intensif, 25 à 35 en crevette, d'après des résumés de
      la fiche SRAC 4503 (déjà citée dans REFERENTIEL_PARAMETRES.md).
    - Environ 3,5 à 4 kWh d'énergie directe par kg de poisson dans un système des Îles Vierges
      (source secondaire : blog technique, chiffre à confirmer).
    - Une aération forte érode les berges en terre : les manuels conseillent une bâche, ou une
      densité plus basse.
    - Après une panne d'aérateur, le délai avant danger est souvent inférieur à une heure.

46. **Ce qui n'a pas de source** : le coût d'équipement de 3 000 DA/m³ et le prix du kWh de 5 DA
    du calculateur du chapitre 13 sont des hypothèses du projet, pas des valeurs publiées.
    L'utilisateur les remplace par un devis d'aérateur et par le tarif agricole réel.

## Vingt-six essais probiotiques sur tilapia, lus le 30 décembre 2026

Études S001 à S026, listées une à une dans `CATALOGUE_ETUDES_PROBIOTIQUES.md` avec leur DOI.
Elles ont été lues pour refonder les cinq paramètres probiotiques du moteur. Ce qu'elles donnent :

**Croissance.** Quinze essais sur vingt-six obtiennent un gain de croissance ou de conversion,
huit n'en obtiennent aucun (S010, S012, S016, S021, et en système réel S011 et S020). Le partage
n'est pas au hasard : **les gains les plus forts viennent de bacs d'aquarium** (S013 : conversion
0,7 contre 1,4 ; S003 : poids final +9,9 %, conversion −18,4 %), **et les trois essais menés en
biofloc ou en RAS n'en montrent aucun.**

**Dose.** Cinq essais comparent plusieurs doses. Quatre trouvent un optimum puis une baisse
(S001 : 0,2 g/kg mieux que 0,3 ; S006 : 10⁹ UFC/kg mieux que 10¹⁰ et 10¹¹ ; S016 : effet à 10⁸,
aucun à 10⁹ ; S003 : poids meilleur à 10⁶, conversion meilleure à 10⁵). Un seul monte encore à la
dose la plus forte (S013). Ces doses sont dans l'aliment ; le moteur, lui, compte la dose dans
l'eau. Son plafond (`bio.probiotic_log_max`) est donc une limite prudente, pas une mesure.

**Azote de l'eau.** Trois essais mesurent l'azote dans un élevage et **aucun ne trouve de
différence** : S011 (biofiltre de RAS ensemencé de *Bacillus* : ni TAN, ni NH₃, ni NO₂, ni NO₃),
S020 (biofloc, écart non confirmé au test de Tukey), S017 (ni nitrite, ni nitrate, ni ammonium).
Un travail cité par S011 obtient moins de nitrite avec *Nitrosomonas* et *Nitrobacter* à 1,5 mg/L :
l'effet, s'il existe, viendrait de souches nitrifiantes et non de *Bacillus*.

**Survie.** C'est l'effet le mieux établi, mais seulement sous attaque. Après un pathogène ou un
toxique, la mortalité baisse de 30 à 75 % (S007 : 26,7 % contre 53,3 % sous malathion ; S005 :
20 % contre 80 % ; S023 : survie 70 % contre 20 % ; S019 : 33 à 47 % contre 66,7 %). Sans
attaque, aucun essai ne montre de meilleure survie (S004, S010, S021, S024).

49. **Nombre de repas selon le poids** (`fish.meals_per_day` = 0) :
    - Retenu : FAO, table 26b, Orachunwong et al. 2001, lue (https://www.fao.org/fileadmin/user_upload/affris/img/Niletilapia_table/table_26.pdf),
      étangs et cages intensifs : 6 repas jusqu'à 1 g, 5 de 2 à 15 g, 4 de 30 à 100 g, 3 de 175 à 400 g.
      Entre deux lignes, l'app garde le nombre de la plus petite. Les heures sont un choix du projet.
    - FAO, table 26a (Chine, Miao et Liang 2007), lue : 6 repas de 1 à 5 g, 4 de 5 à 100 g, 3 de 100 à 500 g.
    - FAO, table 28, lue (https://www.fao.org/fileadmin/user_upload/affris/docs/tilapiaT28.pdf) : 8 repas
      sous 1 g, 4 de 1 à 5 g, puis 2 chez les plus gros.
    - Nawwab 1987, passages lus (https://www.storre.stir.ac.uk/handle/1893/31334) : 2 repas retenus, poissons
      de 16 g au départ nourris à satiété. À ration fixe (6 % par jour, départ 1,1 g), 2, 4 ou 6 repas donnent
      le même poids.
    - Nawwab 1987, ration conseillée (tableau 32, une ration par durée de vidange) : 4,0 % du poids par jour à 5 g,
      3,3 % à 10 g, 1,43 % à 100 g, 1,11 % à 200 g. L'app donne 4,9 %, 4,1 %, 2,5 % et 1,8 % (table FAO × 0,82) : plus.
      Maximum mesuré avec 6 repas : 9,1 % à 10 g et 2,4 % à 200 g, non conseillé en élevage par l'auteur.
    - Essais en biofloc : voir n° 32. Pas d'accord entre eux.
50. **Poisson à jeun** (`fish.py`, croissance permise par l'énergie) :
    - Retenu : énergie gardée = `k_g` × (énergie digérée − entretien), nourri ou à jeun. À jeun et à 28 °C :
      0,64 × 70 = 45 kJ/kg⁰·⁸/j, en eau claire, et 49 s'il y a du floc à filtrer (`c_pump_maint`).
      Avant : 70 ÷ 0,85 = 83. Le 0,85 n'avait pas de source.
    - Wageningen 2025, lu (https://edepot.wur.nl/705246) : 30 à 43 à 30 °C ; pente 0,65 ; entretien 57 à 66.
    - Wageningen 2023, lu (https://edepot.wur.nl/634101) : 28 à 24 °C, 54 à 32 °C ; cite 44 à 27–28 °C (Schrama et al. 2018).
    - Lupatsch, tilapia hybride, extrait (https://www.globalseafood.org/advocate/optimized-feed-management-for-intensively-reared-tilapia/) :
      34,4, divisé par 0,62 = 55,5 pour l'entretien.
    - Étude de 1989, résumé (https://www.sciencedirect.com/science/article/abs/pii/0044848689904699) : 25.
    - Nawwab 1987, tableaux 45 et 46, lus (https://www.storre.stir.ac.uk/handle/1893/31334) : 25 à 29 (calcul fait ici
      avec la composition du poisson). Perte de 0,05 g par jour à 13 g ; l'app donne environ 0,22 en eau claire (0,39 avant).
      L'app perd donc encore trop de poids : 6,3 kJ par gramme perdu, contre 14 à 18 chez Nawwab.
    - Avis contraire, extrait seulement : 33 % du poids perdu en 21 jours
      (https://www.academia.edu/82400939/). L'énergie par gramme perdu reste donc à vérifier.
51. **Appétit, énergie et protéine du poisson** (`a_F_petit`, `b_F_petit`, `ed_inc_const`, `PD_fish`) :
    - Nawwab 1987, lu (https://www.storre.stir.ac.uk/handle/1893/31334), poissons de 10,5 à 178 g, 27,5 °C, nourris
      toutes les 2 heures : ln(appétit en %) = 3,22 − 0,443 × ln(poids), soit 9,0 % à 10 g et 2,4 % à 200 g.
      Écrit en g par jour : 0,25 × W^0,557. L'app donnait 6,0 % et 2,3 %.
    - Au-delà de 178 g, rien de mesuré. L'app garde la plus grande des deux courbes, donc l'ancienne
      (0,125 × W^0,68) à partir d'environ 280 g. Ce raccord est un choix du projet.
    - Sous 10,5 g, rien de mesuré non plus. Prolongée, la courbe donnait 30 % du poids par jour à 0,66 g.
      L'app garde l'ancienne courbe sous 5 g ; de 5 à 10,5 g, raccord progressif, choix du projet (1er janvier
      2027). Mesuré : aucun effet sur les essais. La nurserie (article 5) reste à +31 %, contre +10 % sans la
      courbe de Nawwab : l'écart se fait au-dessus de 10,5 g, dans la plage mesurée (référentiel, partie 2.11).
    - Énergie du gain : 6,2 à 6,4 kJ/g chez Nawwab (calcul fait ici) ; retenu 6,3. Dans la plage 6,0 à 6,8.
      Wageningen 2025, lu (https://edepot.wur.nl/705246) : poisson entier 5,5 à 6,5.
    - Protéine : retenu 15 %, la valeur du référentiel du projet en biofloc. Wageningen 2025 : 14,9 à 15,4 % ;
      article 21 : 15,1 à 15,3 %. Nawwab donne plus, 16,6 à 18,7 % (étude ancienne, en eau claire). 16 % a été
      essayé le 1er janvier 2027, puis abandonné.
    - Lipides : 4,9 à 7,2 % dans Wageningen 2025 ; 7 % gardé. Ne sert qu'au contrôle : 15 % de protéine et 7 %
      de lipides font 6,31 kJ/g, proche de l'énergie du gain (6,3).
52. **Floc mangé au maximum** (`f_floc_diet_max`, 0,40 → 0,18, 1er janvier 2027) :
    - Référentiel du projet (`f_floc_pellet`) : 0,18 g de floc sec par g d'aliment, de 0,15 à 0,21. Il cite
      Avnimelech 2007, mais le résumé de cet article donne plutôt 0,24 à 0,56 (calcul fait ici) : source à vérifier.
    - Essais rejoués (`outils/controle_croissance.py`, 0,40 puis 0,18) : articles 1, 4 et 11 de +24, +28 et +10 %
      à +11, +10 et +6 % ; nurserie +38 à +31 % ; article 2 de −9 à −16 %. Écart moyen 20 → 15 %.
    - Le référentiel donne le floc mangé en moyenne ; l'app s'en sert comme maximum. À caler sur un bassin.

53. **Ration réduite en biofloc et plafond du floc** (2 janvier 2027, recherche web, résumés et extraits
    seulement) :
    - Bambi Langa et al. 2026 (<https://doi.org/10.1155/are/6748659>) : 100, 75 et 50 % de la ration, 9 semaines.
      Indice 1,09 à 100 %, 0,89 à 75 %, 1,13 à 50 % ; témoin 0,75.
    - Alevins en biofloc (<https://www.sciencedirect.com/science/article/abs/pii/S0044848621009832>) : 15 % de
      moins sans perte de croissance ni de survie.
    - Juvéniles en biofloc, aliment avec 1 % de méthionine
      (<https://www.scielo.br/j/cab/a/LzYnhc7QTMNqTntXs9NkCMw/?format=html&lang=en>) : 25 % de moins sans perte.
    - Oliveira et al. 2021, 3 à 30 g (<https://www.sciencedirect.com/science/article/abs/pii/S0044848621004932>) :
      4,3 % du poids par jour pour la marge, 6,1 % pour la croissance.
    - Contre : Stockhausen et al. 2024 (<https://doi.org/10.1590/1678-4162-13177>), un jour sans aliment sur sept :
      croissance plus faible.
    - Retenu : réduire de 0 à 25 %, soit une ration de 0,75 à 1. Ces essais portent sur de petits poissons.
    - Plafond du floc : Avnimelech 2007 (<https://www.sciencedirect.com/science/article/abs/pii/S0044848606008933>)
      donne 6,2 g de floc sec par kg de poisson et par jour. Calcul fait ici : 21 % de la ration si elle est de 3 %
      du poids, 31 % à 2 %, 41 % à 1,5 %. La plage de l'app, 15 à 60 %, contient ces valeurs.
    - Formule changée le 2 janvier 2027 : le plafond est une part de la ration complète de la table, plus de
      l'aliment donné. Avnimelech compte le floc par kg de poisson, pas par kg d'aliment. À ration 0,82, le plafond
      monte de 22 % : 0,18 vaut alors 0,22 g de floc par g d'aliment donné, juste au-dessus du référentiel du projet
      (0,15 à 0,21). L'effet sur le poids et l'indice reste à mesurer.

54. **Protéine du floc et plafond à 24 %** (`prot_floc_max` = 0,34 ; `f_floc_diet_max` 0,18 → 0,24 ; 2 janvier 2027) :
    - Mesuré : 29,9 à 30,3 % de protéines en grossissement et 35 % de cendres
      (<https://doi.org/10.1590/0001-3765202620250607>) ; 22 à 34 % selon le milieu
      (<https://doi.org/10.1038/s41598-025-28812-x>). Autres mesures : 24,4 à 31,7 % selon la source
      de carbone, 24,8 à 26,1 % selon la salinité (extraits d'une recherche, articles non lus en entier).
    - Plage retenue : 22 à 34 % de la matière sèche, au choix du chercheur ou de l'administrateur. Valeur par défaut
      34 %, choix du projet : c'est le haut de la plage, le grossissement mesuré est plutôt à 30 %. Le calcul
      la ramène à la matière organique avec 35 % de cendres : 0,34 / 0,65.
    - Le modèle en comptait environ 0,65 : ses bactéries sont pures. Leur azote n'est pas changé ; ce que le
      poisson ne digère pas retourne dans l'eau.
    - Plafond : 24 à 34 % d'après l'azote 15 (n° 52, calcul fait ici sur un résumé). Bas de la plage retenu comme
      valeur par défaut. Choix possible de 15 à 60 %, chercheur et administrateur : 15 vient du référentiel du projet,
      56 du plus haut calcul sur ce résumé ; **de 57 à 60 %, aucune source**.
    - Mesuré (`outils/controle_croissance.py`, essais des articles) : écart moyen 15 % avant, 16 % avec 34 et 24 %,
      15 % avec 30 et 24 %. En grossissement, l'app donne un poisson 11 à 21 % trop gros (10 à 17 % avant).
    - Scénario « Chercheur 7 » : indice 1,173 → 1,150, poids 485 → 508 g. Avec 30 % de protéines : 1,159 et 497 g.

## Ce que ces sources ne disent pas

- **Nitrite, alcalinité, pH, phosphate, MES, Imhoff, CO₂** : les seuils d'alerte sont des choix
  prudents du projet. Aucune limite publiée n'a été trouvée pour les justifier un par un.

- **« Une fois par semaine »** : aucune des sources trouvées n'en fait une règle. C'est
  peut-être une pratique de terrain liée à l'état du floc. Il faudrait une source ou des
  relevés de ferme pour la confirmer.
- **Réduction du carbone dans un floc mûr** : les sources décrivent un bassin mûr plus stable,
  mais aucune ne donne une règle chiffrée pour réduire ou arrêter le carbone.
- **Probiotique et production nationale** : aucune source ne chiffre ce qu'un probiotique
  apporterait à la production algérienne. Les pourcentages des calculateurs des chapitres 12 et
  13 sont entrés par l'utilisateur, pas mesurés.
- **Probiotique et azote de l'eau** : les trois essais qui l'ont mesuré en élevage ne trouvent
  aucun effet, alors que les sources 16 et 18 trouvent moins de nitrite en biofloc.
  `bio.k_probiotic_nit` est donc à 0 par prudence. La protection contre l'ammoniac
  (`fish.probiotic_uia_protection`, 0,65) est une autre question : elle vient du choc aigu de la
  source 17, un seul essai.
