# Corrections de la page « Stratégie nationale » : document de suivi

Ce document liste les corrections demandées le 22/12/2026 et leur état. Il est mis à jour
à chaque étape, pour ne rien oublier et ne pas refaire une erreur déjà corrigée.

## Principes demandés (à respecter partout)

1. **Biofloc = le résultat du scénario choisi, tel quel.** Aucun recalcul : l'aliment, le poids
   final, la biomasse totale, la survie, l'électricité, l'eau, la mélasse et le bicarbonate sont
   déjà calculés par le simulateur. La stratégie nationale n'est qu'un passage à l'échelle :
   besoin national = résultat du scénario × N, avec N = tonnes à produire ÷ récolte du scénario.
2. **Autres systèmes (RAS, étangs)** : l'indice de conversion est celui choisi par l'utilisateur.
3. **Pas d'intérêts de fonds de roulement** : ce poste n'a pas cours en Algérie. Le coût par kg
   est la simple somme des postes.
4. **Doses de mélasse et de bicarbonate** : à vérifier dans le simulateur, avec des références
   publiées ajoutées au référentiel.

## Liste des corrections

| N° | Correction | État |
|---|---|---|
| 1 | Retirer le poste « Intérêts du fonds de roulement » et le montant de fonds de roulement (calcul, page, tests, guide) | fait |
| 2 | Biofloc : retirer le mode « valeurs publiées » (indice 1,4, survie 90 %) ; reprendre le scénario tel quel | fait |
| 3 | Biofloc : mélasse et bicarbonate toujours pris du scénario (plus de case à cocher) ; ratio publié seulement si le résultat ne les contient pas | fait |
| 4 | Afficher le facteur d'échelle : « N fois le scénario choisi » | fait (carte « Biofloc : fois le scénario ») |
| 5 | Chercher des références publiées sur la dose de mélasse (et de bicarbonate) en biofloc tilapia ; les ajouter au référentiel | fait (REFERENCES.md, sources des intrants) |
| 6 | Comparer la dose du simulateur à ces références ; corriger le simulateur si elle est exagérée | fait : mode « au besoin » par défaut (décision de l'utilisateur) |
| 7 | Tests complets, captures de la page, commit local ; pas d'envoi sur GitHub sans accord | fait : 144 tests, envoyé sur GitHub le 22/12/2026 avec accord ; captures non refaites après les dernières corrections |

## Journal

- 22/12/2026 : document créé. Coût biofloc avant ces corrections : 428 DA/kg (dont 59 DA venant
  de l'indice 1,4 et 11,5 DA d'intérêts de fonds de roulement, tous deux à retirer).
- 22/12/2026 : corrections 1 à 4 faites. Biofloc revenu à 345 DA/kg (scénario tel quel ; la
  mélasse vient maintenant du scénario : 23,6 DA/kg au lieu de 15,2 avec l'ancien ratio).
  Stratégie B (calculée par erreur sur 26 000 t ajoutées au lieu de 33 000) : 417 DA/kg.
- 22/12/2026 : dose de mélasse. Le simulateur (mode continu) met 0,57 kg de mélasse par kg
  d'aliment : c'est dans la fourchette publiée pour un contrôle tout hétérotrophe (0,5 à 1 kg de
  sucre, SRAC 4503), mais SRAC 4503 dit aussi qu'un bassin mûr peut s'en passer. En mode « au
  besoin » (TAN > 1 ou 2 mg/L) : 0 kg de mélasse, +47 % de bicarbonate, récolte −22 %. Le
  simulateur n'a pas été modifié : choisir le mode par défaut est une décision de l'utilisateur.
- 22/12/2026 : l'utilisateur choisit le mode « au besoin ». Défaut du simulateur (moteur et
  scénario) : carbone seulement si le TAN dépasse 2 mg N/L. Nouveau scénario de référence de la
  page Stratégie : 2 682 kg récoltés, 498 g, survie 96 %, aliment 3 078 kg, 0 kg de mélasse,
  473 kg de NaHCO3. Une dose de 0 reste 0 ; seule une dose inconnue prend le ratio publié.
  Coûts : biofloc 360, RAS aéré 401, RAS non aéré 420, étang aéré 471, étang non aéré 737 DA/kg.
  Stratégie B, 33 000 t ajoutées (7 000 → 40 000 t en 2030) : 424 DA/kg, 28,2 milliards de DA,
  biofloc = 3 691 fois le scénario. (Une version précédente de ce journal donnait 22,2 milliards
  et 2 908 fois : c'était un calcul sur 26 000 t, corrigé ici.)

### 22/12/2026 : probiotique

- Coût du probiotique : simulateur (`eco.probiotic_per_kg`, dose 3 g/m³ tous les 3 jours, compté
  seulement si le probiotique est utilisé), tableau de bord (prix et dose) et page Stratégie
  (0,18 kg/m³ par cycle, 1 500 DA/kg en hypothèse, soit environ 10 DA par kg de poisson).
- Références ajoutées (REFERENCES.md, 18 à 21) : Zabidi 2021, méta-analyse 2024, dose, prix.
- Présentation `presentation_gains_2030.html` (script `presentation_gains_2030.py`) : gains du
  biofloc + probiotique face à la moyenne des 4 autres systèmes pour +33 000 t en 2030.
- À noter : la page Stratégie compte le probiotique pour le biofloc même si le scénario choisi
  n'en utilise pas (coût prudent).

### 22/12/2026 : données qui ne s'enregistraient pas

- Défaut : en relisant les réglages, la page ignorait les investissements par système (montant,
  unité, durée, ouvriers) et les prix des postes calculés (aliment, électricité, eau, alevins). Ils
  revenaient à leur valeur de départ après « Enregistrer ». Corrigé dans `completer` ; une valeur
  saisie, même 0, est gardée. Test d'aller-retour enregistrer → charger sur toutes les données.
- Probiotique : une ancienne ligne enregistrée sans quantité reçoit la dose par défaut (0,18 kg/m³
  par cycle en biofloc) ; alerte si un intrant a un prix mais aucune quantité ; dans le simulateur,
  note si le prix est saisi mais le probiotique pas coché ; noms des postes de coût en français.

### 28/12/2026 : scénario de référence refait après la correction de l'entretien du poisson

- Entretien du poisson (`fish.a_E`) : 0,20 → 0,28 (Schrama et al. 2018). Le scénario par défaut a
  été recalculé avec `outils/controle_croissance.py`, et `REF_DEFAUT` mis à jour.

| | Avant | Après |
|---|---|---|
| Poids final | 498 g | 433 g |
| Récolte | 2 682 kg | 2 327 kg |
| Aliment | 3 078 kg | 2 858 kg |
| Aliment par kg produit | 1,17 | 1,26 |
| Électricité par kg produit | 5,7 kWh | 6,5 kWh |
| Coût du biofloc | 370 DA/kg | 395 DA/kg |
| Coût RAS aéré / non aéré | 401 / 420 | 403 / 422 |
| Coût étang aéré / non aéré | 471 / 737 | 473 / 739 |
| Stratégie B : coût moyen | 427 DA/kg | 436 DA/kg |
| Stratégie B : alevins | 70 millions | 80 millions |
| Stratégie B : biofloc, nombre de fois le scénario | 3 691 | 4 254 |

- Coûts avec les prix de départ de la page, pour 33 000 t ajoutées. La présentation
  `presentation_gains_2030.html` garde les anciens chiffres : elle n'a pas été refaite.

### 29/12/2026 : scénario de référence mis à jour après les corrections n° 30 et 31

- Dix valeurs du modèle et l'appétit en eau chaude (`REFERENCES.md` n° 30 et 31). Le scénario par
  défaut a été recalculé avec `outils/controle_croissance.py`, et `REF_DEFAUT` mis à jour.

| | 28/12 | 29/12 |
|---|---|---|
| Poids final | 433 g | 430 g |
| Récolte | 2 327 kg | 2 310 kg |
| Eau | 112 m³ | 120 m³ |
| Coût du biofloc | 395 DA/kg | 397 DA/kg |
| Stratégie B : coût moyen | 436 DA/kg | 437 DA/kg |
| Stratégie B : alevins | 80 millions | 81 millions |
| Stratégie B : biofloc, nombre de fois le scénario | 4 254 | 4 286 |
