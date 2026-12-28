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

**Chiffres mesurés avant la correction de l'entretien du poisson (`fish.a_E` 0,20 → 0,28)** : les poids et
les marges sont maintenant plus bas.

Valeurs par défaut, 180 jours. Les marges sont calculées avec les prix par défaut du modèle, à
comparer entre elles plutôt qu'à lire en valeur absolue.

| Scénario | Poids final | Survie | FCR distribué | O₂ min (mg/L) | MES max | Marge |
|---|---|---|---|---|---|---|
| Opérateur 1 - Cycle de référence | 498 g | 96,1 % | 1,17 | 4,65 | 514 | 2102 |
| Opérateur 2 - Panne aération | 482 g | **9,5 %** | 5,96 | **0,00** | 514 | **−2281** |
| Opérateur 3 - Forte densité | 464 g | 96,1 % | 1,24 | 4,11 | 672 | **3151** |
| Opérateur 4 - Été chaud | 448 g | 96,0 % | 1,26 | 4,58 | 583 | 1456 |
| Chercheur 1 - Témoin sans pilote | 499 g | 96,1 % | 1,17 | 4,43 | 514 | 2113 |
| Chercheur 2 - Carbone une fois par jour | **648 g** | 96,3 % | 1,05 | 4,01 | 698 | 2780 |
| Chercheur 3 - Carbone sur seuil de TAN | 498 g | 96,1 % | 1,17 | 4,65 | 514 | 2102 |
| Chercheur 4 - Probiotique | 519 g | 96,1 % | 1,15 | 4,59 | 514 | 2316 |
| Chercheur 5 - Sans curage | 467 g | 96,1 % | 1,23 | 4,68 | 612 | 1687 |
| Chercheur 6 - Sans purge | 498 g | 96,1 % | 1,17 | 4,65 | 514 | 2102 |
| Admin 1 - Test rapide 30 jours | 36 g (30 j) | 98,7 % | 0,81 | 6,00 | 514 | — |
| Admin 2 - Contrôle de précision | 498 g | 96,1 % | 1,17 | 4,65 | 514 | 2102 |

## Opérateur : conduire le bassin au quotidien

L'opérateur ne change que la durée et la conduite. Ces scénarios lui montrent les situations
qu'il peut rencontrer.

**1. Cycle de référence**
- *Quoi* : le cycle normal, avec le pilote, la purge et le curage actifs.
- *Pourquoi* : c'est le point de comparaison. Chaque autre scénario se lit par rapport à lui.

**2. Panne aération**
- *Quoi* : deux coupures complètes de 6 heures, aux jours 100 et 140.
- *Pourquoi* : chiffrer ce que coûte une coupure de courant.
- *Ce qu'on voit* : l'O₂ tombe à 0, la survie passe de 96 % à 10 % et le cycle perd de l'argent. À cette
  charge, quelques heures sans air tuent presque tout. Le chiffre exact est un ordre de grandeur.
  C'est l'argument pour un groupe électrogène ou un aérateur de secours.

**3. Forte densité**
- *Quoi* : 50 % de poissons en plus dans le même bassin.
- *Pourquoi* : savoir s'il est intéressant d'empoissonner davantage.
- *Ce qu'on voit* : la marge monte de moitié, mais les poissons sont plus petits (464 g), l'O₂ descend à
  4,1 et les MES montent à 672. Le bassin a moins de réserve en cas d'incident.

**4. Été chaud**
- *Quoi* : eau à 31 °C, avec 3 °C d'écart entre le jour et la nuit.
- *Pourquoi* : l'eau chaude garde moins d'oxygène et rend l'ammoniac plus toxique.
- *Ce qu'on voit* : −50 g par poisson et −31 % de marge. L'ombrage du bassin compte.

## Chercheur : tester une hypothèse

Le chercheur change un seul réglage à la fois et compare avec la référence (page « Comparer des
scénarios »).

**1. Témoin sans pilote**
- *Pourquoi* : mesurer ce que le pilote apporte.
- *Ce qu'on voit* : même croissance et même marge qu'avec le pilote. Le pilote garde l'O₂ un peu plus
  haut (4,65 contre 4,43).

**2. Carbone une fois par jour**
- *Pourquoi* : c'est la méthode des fermes réelles (Avnimelech). Tient-elle aussi bien que
  l'apport continu idéal du modèle ?
- *Ce qu'on voit* : les poissons mangent beaucoup plus de floc : +150 g et +32 % de marge par rapport à
  la référence. L'O₂ descend un peu plus (4,0).

**3. Carbone sur seuil de TAN**
- *Pourquoi* : économiser le carbone.
- *Ce qu'on voit* : c'est maintenant le réglage par défaut, donc le même résultat que la référence. Le
  TAN ne dépasse jamais 2 mg/L : aucun carbone n'est apporté et le floc nourrit peu les poissons.

**4. Probiotique**
- *Pourquoi* : chiffrer le gain avant un essai en bassin.
- *Ce qu'on voit* : +21 g et marge +10 %. À comparer au prix du probiotique, que cette marge ne compte
  que si vous le saisissez.

**5. Sans curage**
- *Pourquoi* : voir l'effet des boues qui s'accumulent au fond.
- *Ce qu'on voit* : la charge sédimentaire monte tout le cycle. −31 g par poisson et −20 % de marge.

**6. Sans purge**
- *Pourquoi* : voir jusqu'où montent les MES sans purge.
- *Ce qu'on voit* : aucune différence avec la référence : sans carbone apporté, les MES n'atteignent pas
  le seuil de purge. Pour voir l'effet, essayez avec le carbone une fois par jour.

## Administrateur : vérifier que l'outil fonctionne

**1. Test rapide 30 jours**
- *Quoi* : un cycle court, en précision « Rapide ».
- *Pourquoi* : vérifier en quelques secondes (environ 2 s) que l'application calcule après une
  installation ou une mise à jour.

**2. Contrôle de précision**
- *Quoi* : le cycle de référence, calculé avec un solveur plus fin.
- *Pourquoi* : les résultats doivent être les mêmes que ceux d'« Opérateur 1 ». Aujourd'hui,
  l'écart est nul (498 g, marge 2102). Un écart important signalerait un problème de calcul. Le
  calcul prend environ 95 s, contre 40 s en précision standard.
