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
d'aliments FAO (celui d'un nouveau compte). Avec l'aliment du modèle, le cycle de référence donne 383 g
et une marge de 856. Les marges sont calculées avec les prix par défaut du modèle, à comparer entre
elles plutôt qu'à lire en valeur absolue. Le bassin démarre à 514 mg/L de MES : le maximum est donc
atteint au début du cycle.

| Scénario | Poids final | Survie | FCR distribué | O₂ min (mg/L) | MES max | Marge |
|---|---|---|---|---|---|---|
| Opérateur 1 - Cycle de référence | 336 g | 95,6 % | 1,39 | 4,87 | 514 | 429 |
| Opérateur 2 - Panne aération | 323 g | **9,0 %** | 8,66 | **0,00** | 514 | **−2226** |
| Opérateur 3 - Forte densité | 330 g | 95,6 % | 1,42 | 4,34 | 514 | **1217** |
| Opérateur 4 - Été chaud | 291 g | 95,4 % | 1,50 | 4,68 | 514 | −66 |
| Chercheur 1 - Témoin sans pilote | 337 g | 95,6 % | 1,39 | 4,70 | 514 | 431 |
| Chercheur 2 - Carbone une fois par jour | **374 g** | 95,7 % | 1,32 | 4,54 | 514 | 298 |
| Chercheur 3 - Carbone sur seuil de TAN | 336 g | 95,6 % | 1,39 | 4,87 | 514 | 429 |
| Chercheur 4 - Probiotique | 362 g | 95,7 % | 1,34 | 4,80 | 514 | 684 |
| Chercheur 5 - Sans curage | 319 g | 95,5 % | 1,44 | 4,94 | 514 | 215 |
| Chercheur 6 - Sans purge | 337 g | 95,6 % | 1,39 | 4,85 | 514 | 431 |
| Admin 1 - Test rapide 30 jours | 28 g (30 j) | 98,6 % | 1,06 | 6,00 | 514 | — |
| Admin 2 - Contrôle de précision | 336 g | 95,6 % | 1,39 | 4,87 | 514 | 429 |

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
- *Ce qu'on voit* : la marge passe de 429 à 1217, mais les poissons sont un peu plus petits (330 g), l'O₂ descend à
  4,3 et les MES moyennes montent de 265 à 310. Le bassin a moins de réserve en cas d'incident.

**4. Été chaud**
- *Quoi* : eau à 31 °C, avec 3 °C d'écart entre le jour et la nuit.
- *Pourquoi* : l'eau chaude garde moins d'oxygène et rend l'ammoniac plus toxique.
- *Ce qu'on voit* : −46 g par poisson, et la marge passe sous zéro (429 → −66). L'ombrage du bassin compte.

## Chercheur : tester une hypothèse

Le chercheur change un seul réglage à la fois et compare avec la référence (page « Comparer des
scénarios »).

**1. Témoin sans pilote**
- *Pourquoi* : mesurer ce que le pilote apporte.
- *Ce qu'on voit* : même croissance et même marge qu'avec le pilote. Le pilote garde l'O₂ un peu plus
  haut (4,87 contre 4,70).

**2. Carbone une fois par jour**
- *Pourquoi* : c'est la méthode des fermes réelles (Avnimelech). Tient-elle aussi bien que
  l'apport continu idéal du modèle ?
- *Ce qu'on voit* : les poissons grossissent plus (+38 g), mais la marge baisse de 429 à 298 : le carbone
  (1,4 t) coûte plus qu'il ne rapporte. L'O₂ descend un peu plus (4,54) et le nitrite monte de 0,12 à 0,29 mg/L.

**3. Carbone sur seuil de TAN**
- *Pourquoi* : économiser le carbone.
- *Ce qu'on voit* : c'est maintenant le réglage par défaut, donc le même résultat que la référence. Le
  TAN ne dépasse jamais 2 mg/L : aucun carbone n'est apporté et le floc nourrit peu les poissons.

**4. Probiotique**
- *Pourquoi* : chiffrer le gain avant un essai en bassin.
- *Ce qu'on voit* : +25 g et marge +59 %. À comparer au prix du probiotique, que cette marge ne compte
  que si vous le saisissez.

**5. Sans curage**
- *Pourquoi* : voir l'effet des boues qui s'accumulent au fond.
- *Ce qu'on voit* : la charge sédimentaire monte tout le cycle. −17 g par poisson et −50 % de marge.

**6. Sans purge**
- *Pourquoi* : voir jusqu'où montent les MES sans purge.
- *Ce qu'on voit* : presque aucune différence avec la référence (moins de 1 g, même marge) : sans carbone
  apporté, les MES restent en moyenne vers 265 à 277, sous le seuil de purge. Pour voir l'effet, essayez avec le carbone une fois par jour.

## Administrateur : vérifier que l'outil fonctionne

**1. Test rapide 30 jours**
- *Quoi* : un cycle court, en précision « Rapide ».
- *Pourquoi* : vérifier en quelques secondes (environ 2 s) que l'application calcule après une
  installation ou une mise à jour.

**2. Contrôle de précision**
- *Quoi* : le cycle de référence, calculé avec un solveur plus fin.
- *Pourquoi* : les résultats doivent être les mêmes que ceux d'« Opérateur 1 ». Aujourd'hui,
  l'écart est nul (336 g, marge 429). Un écart important signalerait un problème de calcul. Le
  calcul prend environ 95 s, contre 40 s en précision standard.
