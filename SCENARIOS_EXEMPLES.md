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

Mesurés le 01/01/2027 avec `outils/mesurer_chiffres.py` : valeurs par défaut, 180 jours, programme
d'aliments FAO (celui d'un nouveau compte). Avec l'aliment du modèle, le cycle de référence donne 448 g
et une marge de 1473. Les marges sont calculées avec les prix par défaut du modèle, à comparer entre
elles plutôt qu'à lire en valeur absolue. Le bassin démarre à 514 mg/L de MES : le maximum est donc
atteint au début du cycle.

| Scénario | Poids final | Survie | FCR distribué | O₂ min (mg/L) | MES max | Marge |
|---|---|---|---|---|---|---|
| Opérateur 1 - Cycle de référence | 399 g | 95,9 % | 1,30 | 4,76 | 538 | 998 |
| Opérateur 2 - Panne aération | 380 g | **8,6 %** | 8,28 | **0,00** | 538 | **−2334** |
| Opérateur 3 - Forte densité | 381 g | 95,8 % | 1,36 | 4,25 | 542 | **1835** |
| Opérateur 4 - Été chaud | 343 g | 95,7 % | 1,42 | 4,59 | 538 | 363 |
| Chercheur 1 - Témoin sans pilote | 399 g | 95,9 % | 1,30 | 4,57 | 538 | 1003 |
| Chercheur 2 - Carbone une fois par jour | **521 g** | 96,1 % | 1,14 | 4,28 | 514 | 1513 |
| Chercheur 3 - Carbone sur seuil de TAN | 399 g | 95,9 % | 1,30 | 4,76 | 538 | 998 |
| Chercheur 4 - Probiotique | 421 g | 95,9 % | 1,27 | 4,71 | 539 | 1218 |
| Chercheur 5 - Sans curage | 375 g | 95,8 % | 1,37 | 4,82 | 538 | 690 |
| Chercheur 6 - Sans purge | 393 g | 95,8 % | 1,31 | 4,78 | 514 | 971 |
| Admin 1 - Test rapide 30 jours | 33 g (30 j) | 98,7 % | 0,90 | 6,00 | 538 | — |
| Admin 2 - Contrôle de précision | 399 g | 95,9 % | 1,30 | 4,76 | 538 | 998 |

## Opérateur : conduire le bassin au quotidien

L'opérateur ne change que la durée et la conduite. Ces scénarios lui montrent les situations
qu'il peut rencontrer.

**1. Cycle de référence**
- *Quoi* : le cycle normal, avec le pilote, la purge et le curage actifs.
- *Pourquoi* : c'est le point de comparaison. Chaque autre scénario se lit par rapport à lui.

**2. Panne aération**
- *Quoi* : deux coupures complètes de 6 heures, aux jours 100 et 140.
- *Pourquoi* : chiffrer ce que coûte une coupure de courant.
- *Ce qu'on voit* : l'O₂ tombe à 0, la survie passe de 96 % à 9 % et le cycle perd de l'argent. À cette
  charge, quelques heures sans air tuent presque tout. Le chiffre exact est un ordre de grandeur.
  C'est l'argument pour un groupe électrogène ou un aérateur de secours.

**3. Forte densité**
- *Quoi* : 50 % de poissons en plus dans le même bassin.
- *Pourquoi* : savoir s'il est intéressant d'empoissonner davantage.
- *Ce qu'on voit* : la marge augmente de 84 %, mais les poissons sont plus petits (381 g), l'O₂ descend à
  4,3 et les MES moyennes montent de 234 à 285. Le bassin a moins de réserve en cas d'incident.

**4. Été chaud**
- *Quoi* : eau à 31 °C, avec 3 °C d'écart entre le jour et la nuit.
- *Pourquoi* : l'eau chaude garde moins d'oxygène et rend l'ammoniac plus toxique.
- *Ce qu'on voit* : −57 g par poisson, et la marge tombe de 998 à 363. L'ombrage du bassin compte.

## Chercheur : tester une hypothèse

Le chercheur change un seul réglage à la fois et compare avec la référence (page « Comparer des
scénarios »).

**1. Témoin sans pilote**
- *Pourquoi* : mesurer ce que le pilote apporte.
- *Ce qu'on voit* : même croissance et même marge qu'avec le pilote. Le pilote garde l'O₂ un peu plus
  haut (4,76 contre 4,57).

**2. Carbone une fois par jour**
- *Pourquoi* : c'est la méthode des fermes réelles (Avnimelech). Tient-elle aussi bien que
  l'apport continu idéal du modèle ?
- *Ce qu'on voit* : les poissons mangent beaucoup plus de floc : +122 g et +52 % de marge par rapport à
  la référence. L'O₂ descend un peu plus (4,28) et le nitrite monte de 0,11 à 0,33 mg/L.

**3. Carbone sur seuil de TAN**
- *Pourquoi* : économiser le carbone.
- *Ce qu'on voit* : c'est maintenant le réglage par défaut, donc le même résultat que la référence. Le
  TAN ne dépasse jamais 2 mg/L : aucun carbone n'est apporté et le floc nourrit peu les poissons.

**4. Probiotique**
- *Pourquoi* : chiffrer le gain avant un essai en bassin.
- *Ce qu'on voit* : +22 g et marge +22 %. À comparer au prix du probiotique, que cette marge ne compte
  que si vous le saisissez.

**5. Sans curage**
- *Pourquoi* : voir l'effet des boues qui s'accumulent au fond.
- *Ce qu'on voit* : la charge sédimentaire monte tout le cycle. −24 g par poisson et −31 % de marge.

**6. Sans purge**
- *Pourquoi* : voir jusqu'où montent les MES sans purge.
- *Ce qu'on voit* : presque aucune différence avec la référence (−6 g, −3 % de marge) : sans carbone
  apporté, les MES restent en moyenne vers 216 à 234, sous le seuil de purge. Pour voir l'effet, essayez avec le carbone une fois par jour.

## Administrateur : vérifier que l'outil fonctionne

**1. Test rapide 30 jours**
- *Quoi* : un cycle court, en précision « Rapide ».
- *Pourquoi* : vérifier en quelques secondes (environ 2 s) que l'application calcule après une
  installation ou une mise à jour.

**2. Contrôle de précision**
- *Quoi* : le cycle de référence, calculé avec un solveur plus fin.
- *Pourquoi* : les résultats doivent être les mêmes que ceux d'« Opérateur 1 ». Aujourd'hui,
  l'écart est nul (399 g, marge 998). Un écart important signalerait un problème de calcul. Le
  calcul prend environ 95 s, contre 40 s en précision standard.
