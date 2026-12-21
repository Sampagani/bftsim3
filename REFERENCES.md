# Références

Sources utilisées pour les choix du modèle. Pour chacune : ce qu'elle apporte à BFTSim.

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
`bio.k_probiotic_nit` +10 % de croissance bactérienne par facteur 10 de dose). Les preuves sont
réelles mais variables selon la souche, la dose et le système : les valeurs par défaut sont
prudentes et réglables.

11. **Méta-analyse : les probiotiques alimentaires améliorent la croissance, la réponse
    immunitaire et la résistance aux maladies du tilapia**, *à vérifier* :
    <https://www.researchgate.net/publication/377952821_Meta-analyses_indicate_that_dietary_probiotics_significantly_improve_growth_immune_response_and_disease_resistance_in_tilapia>
    - Conclusion générale positive (croissance, immunité, résistance). Les tailles d'effet
      n'ont pas pu être relues.
12. **Oliveira et al. (2025), Aquaculture Nutrition, probiotiques chez le tilapia en biofloc à
    forte densité**, *à vérifier* :
    <https://onlinelibrary.wiley.com/doi/full/10.1155/anu/5868806>
    - Pas de différence de croissance dans deux essais, sauf le FCR dans un essai. C'est la
      raison des valeurs prudentes en biofloc.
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
      témoin. Base de l'effet « nitrification ».
17. **Liao et al. (2023), Animal Nutrition 15:375, doi 10.1016/j.aninu.2023.05.016** :
    - Mortalité au challenge NH₃ aigu de 25 % à 8,75 % à la dose efficace : protection NH₃ de
      65 %.

## Ce que ces sources ne disent pas

- **« Une fois par semaine »** : aucune des sources trouvées n'en fait une règle. C'est
  peut-être une pratique de terrain liée à l'état du floc. Il faudrait une source ou des
  relevés de ferme pour la confirmer.
- **Réduction du carbone dans un floc mûr** : les sources décrivent un bassin mûr plus stable,
  mais aucune ne donne une règle chiffrée pour réduire ou arrêter le carbone.
