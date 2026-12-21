# Scénarios d'exemple par rôle

Douze scénarios prêts à lancer : 4 pour l'opérateur, 6 pour le chercheur et 2 pour
l'administrateur. Chacun part des valeurs par défaut et ne change que ce qui sert à sa question.
Dans la barre latérale, choisissez-le dans la liste « Scénario ». Le volet replié « À quoi sert
ce scénario ? » rappelle le quoi, le pourquoi et l'endroit où lire la réponse.

## Les installer

Ils s'écrivent dans le dossier des scénarios (`BFTSIM_SCENARIOS`, sinon `scenarios/`). Un
scénario qui existe déjà n'est pas écrasé.

```bash
python -m bftsim3.scenarios_exemples
```

Sur le serveur, avec le même dossier que l'application :

```bash
BFTSIM_SCENARIOS=/data/scenarios python -m bftsim3.scenarios_exemples
```

`--remplacer` réécrit les scénarios d'exemple, par exemple après une mise à jour.

Les prix et les aliments ne sont pas figés dans ces scénarios : chaque compte calcule avec ses
propres prix et son propre programme d'aliments.

## Résultats attendus

Valeurs par défaut, 180 jours. Les marges sont calculées avec les prix par défaut du modèle, à
comparer entre elles plutôt qu'à lire en valeur absolue.

| Scénario | Poids final | Survie | FCR | O₂ min (mg/L) | MES max | Marge |
|---|---|---|---|---|---|---|
| Opérateur 1 - Cycle de référence | 651 g | 96,3 % | 0,94 | 4,23 | 679 | 2767 |
| Opérateur 2 - Panne aération | 684 g | **76,4 %** | 1,05 | **0,00** | 634 | **1691** |
| Opérateur 3 - Forte densité | 547 g | 96,3 % | 0,95 | 3,93 | 758 | **3173** |
| Opérateur 4 - Été chaud | 558 g | 96,3 % | 0,95 | 4,28 | 677 | 1729 |
| Chercheur 1 - Témoin sans pilote | 658 g | 96,3 % | 0,92 | 3,98 | 710 | 2649 |
| Chercheur 2 - Carbone une fois par jour | 650 g | 96,3 % | 0,93 | 4,44 | 655 | 2718 |
| Chercheur 3 - Carbone sur seuil de TAN | **498 g** | 96,1 % | 1,12 | 4,65 | 514 | 2102 |
| Chercheur 4 - Probiotique | 684 g | 96,4 % | 0,91 | 4,17 | 692 | 3055 |
| Chercheur 5 - Sans curage | 595 g | 96,3 % | 1,02 | 4,37 | 678 | 2259 |
| Chercheur 6 - Sans purge | 609 g | 96,3 % | 1,00 | 4,54 | 767 | 2730 |
| Admin 1 - Test rapide 30 jours | 36 g (30 j) | 98,7 % | 0,79 | 6,00 | 514 | — |
| Admin 2 - Contrôle de précision | 651 g | 96,3 % | 0,94 | 4,23 | 679 | 2767 |

## Opérateur : conduire le bassin au quotidien

L'opérateur ne change que la durée et la conduite. Ces scénarios lui montrent les situations
qu'il peut rencontrer.

**1. Cycle de référence**
- *Quoi* : le cycle normal, avec le pilote, la purge et le curage actifs.
- *Pourquoi* : c'est le point de comparaison. Chaque autre scénario se lit par rapport à lui.

**2. Panne aération**
- *Quoi* : deux coupures complètes de 6 heures, aux jours 100 et 140.
- *Pourquoi* : chiffrer ce que coûte une coupure de courant.
- *Ce qu'on voit* : l'O₂ tombe à 0, la survie passe de 96 % à 76 % et la marge baisse de 39 %.
  Le poids moyen monte (684 g), mais seulement parce qu'il reste moins de poissons. C'est
  l'argument pour un groupe électrogène ou un aérateur de secours.

**3. Forte densité**
- *Quoi* : 50 % de poissons en plus dans le même bassin.
- *Pourquoi* : savoir s'il est intéressant d'empoissonner davantage.
- *Ce qu'on voit* : la marge monte de 15 %, mais les poissons sont plus petits (547 g), l'O₂
  descend à 3,9 et les MES montent à 758. La marge reste bonne, mais le bassin a moins de
  réserve en cas d'incident.

**4. Été chaud**
- *Quoi* : eau à 31 °C, avec 3 °C d'écart entre le jour et la nuit.
- *Pourquoi* : l'eau chaude garde moins d'oxygène et rend l'ammoniac plus toxique.
- *Ce qu'on voit* : −93 g par poisson et −38 % de marge. L'ombrage du bassin compte.

## Chercheur : tester une hypothèse

Le chercheur change un seul réglage à la fois et compare avec la référence (page « Comparer des
scénarios »).

**1. Témoin sans pilote**
- *Pourquoi* : mesurer ce que le pilote apporte.
- *Ce qu'on voit* : même croissance qu'avec le pilote. Le pilote garde l'O₂ plus haut (4,2
  contre 4,0) et donne une meilleure marge (2767 contre 2649).

**2. Carbone une fois par jour**
- *Pourquoi* : c'est la méthode des fermes réelles (Avnimelech). Tient-elle aussi bien que
  l'apport continu idéal du modèle ?
- *Ce qu'on voit* : oui, presque. Le pic de TAN double après l'apport (0,98 mg/L), mais il reste
  bas.

**3. Carbone sur seuil de TAN**
- *Pourquoi* : économiser le carbone.
- *Ce qu'on voit* : le TAN ne dépasse jamais 2 mg/L, donc le carbone n'est presque jamais
  apporté. Le floc reste pauvre et les poissons perdent 153 g. Leçon : sans carbone, le floc ne
  nourrit plus les poissons.

**4. Probiotique**
- *Pourquoi* : chiffrer le gain avant un essai en bassin.
- *Ce qu'on voit* : +33 g, FCR 0,91 et marge +10 %. À comparer au prix du probiotique, que la
  marge ne compte pas encore.

**5. Sans curage**
- *Pourquoi* : voir l'effet des boues qui s'accumulent au fond.
- *Ce qu'on voit* : la charge sédimentaire monte tout le cycle. −56 g par poisson et −18 % de
  marge.

**6. Sans purge**
- *Pourquoi* : voir jusqu'où montent les MES sans purge.
- *Ce qu'on voit* : MES à 767, −42 g par poisson. La marge reste proche de la référence, car on
  ne paie pas l'eau purgée.

## Administrateur : vérifier que l'outil fonctionne

**1. Test rapide 30 jours**
- *Quoi* : un cycle court, en précision « Rapide ».
- *Pourquoi* : vérifier en quelques secondes (environ 2 s) que l'application calcule après une
  installation ou une mise à jour.

**2. Contrôle de précision**
- *Quoi* : le cycle de référence, calculé avec un solveur plus fin.
- *Pourquoi* : les résultats doivent être les mêmes que ceux d'« Opérateur 1 ». Aujourd'hui,
  l'écart est nul (651 g, marge 2767). Un écart important signalerait un problème de calcul. Le
  calcul prend environ 95 s, contre 40 s en précision standard.
