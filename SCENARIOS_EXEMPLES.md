# Scénarios d'exemple par rôle

Treize scénarios prêts à lancer : 4 pour l'opérateur, 7 pour le chercheur et 2 pour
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
propres prix et son propre programme d'aliments. Seule exception : « Chercheur 7 » garde son programme
d'aliments, car c'est lui qui est testé.

## Résultats attendus

**À remesurer :** chiffres obtenus avant la correction de la protéine du floc (2 janvier 2027, `REFERENCES.md` n° 54).

Mesurés le 02/01/2027, plafond du floc sur la ration complète, avec les calculs de `outils/mesurer_chiffres.py` : valeurs par défaut, 180 jours, programme
d'aliments FAO (celui d'un nouveau compte). Avec l'aliment du modèle, le cycle de référence donne 397 g
et une marge de 1003. Les marges sont calculées avec les prix par défaut du modèle, à comparer entre
elles plutôt qu'à lire en valeur absolue. Le bassin démarre à 514 mg/L de MES : le maximum est donc
atteint au début du cycle.

| Scénario | Poids final | Survie | FCR distribué | O₂ min (mg/L) | MES max | Marge |
|---|---|---|---|---|---|---|
| Opérateur 1 - Cycle de référence | 350 g | 95,6 % | 1,37 | 4,84 | 514 | 561 |
| Opérateur 2 - Panne aération | 335 g | **9,1 %** | 8,29 | **0,00** | 514 | **−2236** |
| Opérateur 3 - Forte densité | 341 g | 95,6 % | 1,40 | 4,31 | 514 | **1365** |
| Opérateur 4 - Été chaud | 302 g | 95,5 % | 1,48 | 4,65 | 514 | 34 |
| Chercheur 1 - Témoin sans pilote | 350 g | 95,6 % | 1,36 | 4,67 | 514 | 564 |
| Chercheur 2 - Carbone une fois par jour | 402 g | 95,8 % | 1,27 | 4,47 | 514 | 535 |
| Chercheur 3 - Carbone sur seuil de TAN | 350 g | 95,6 % | 1,37 | 4,84 | 514 | 561 |
| Chercheur 4 - Probiotique | 375 g | 95,7 % | 1,32 | 4,77 | 514 | 810 |
| Chercheur 5 - Sans curage | 331 g | 95,6 % | 1,43 | 4,91 | 514 | 315 |
| Chercheur 6 - Sans purge | 350 g | 95,6 % | 1,36 | 4,83 | 514 | 562 |
| Chercheur 7 - Biofloc et probiotique pour un FCR bas | **485 g** | 96,0 % | **1,17** | 4,52 | 514 | 1449 |
| Admin 1 - Test rapide 30 jours | 28 g (30 j) | 98,7 % | 1,03 | 6,00 | 514 | — |
| Admin 2 - Contrôle de précision | 350 g | 95,6 % | 1,37 | 4,84 | 514 | 561 |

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
- *Ce qu'on voit* : la marge passe de 561 à 1365, mais les poissons sont un peu plus petits (341 g), l'O₂ descend à
  4,3 et les MES moyennes montent de 254 à 301. Le bassin a moins de réserve en cas d'incident.

**4. Été chaud**
- *Quoi* : eau à 31 °C, avec 3 °C d'écart entre le jour et la nuit.
- *Pourquoi* : l'eau chaude garde moins d'oxygène et rend l'ammoniac plus toxique.
- *Ce qu'on voit* : −48 g par poisson, et la marge tombe presque à zéro (561 → 34). L'ombrage du bassin compte.

## Chercheur : tester une hypothèse

Le chercheur change un seul réglage à la fois et compare avec la référence (page « Comparer des
scénarios »).

**1. Témoin sans pilote**
- *Pourquoi* : mesurer ce que le pilote apporte.
- *Ce qu'on voit* : même croissance et même marge qu'avec le pilote. Le pilote garde l'O₂ un peu plus
  haut (4,84 contre 4,67).

**2. Carbone une fois par jour**
- *Pourquoi* : c'est la méthode des fermes réelles (Avnimelech). Tient-elle aussi bien que
  l'apport continu idéal du modèle ?
- *Ce qu'on voit* : les poissons grossissent plus (+52 g), mais la marge baisse un peu, de 561 à 535 : le carbone
  (1,5 t) coûte un peu plus qu'il ne rapporte. L'O₂ descend un peu plus (4,47) et le nitrite monte de 0,11 à 0,29 mg/L.

**3. Carbone sur seuil de TAN**
- *Pourquoi* : économiser le carbone.
- *Ce qu'on voit* : c'est maintenant le réglage par défaut, donc le même résultat que la référence. Le
  TAN ne dépasse jamais 2 mg/L : aucun carbone n'est apporté et le floc nourrit peu les poissons.

**4. Probiotique**
- *Pourquoi* : chiffrer le gain avant un essai en bassin.
- *Ce qu'on voit* : +24 g et marge +44 %. À comparer au prix du probiotique, que cette marge ne compte
  que si vous le saisissez.

**5. Sans curage**
- *Pourquoi* : voir l'effet des boues qui s'accumulent au fond.
- *Ce qu'on voit* : la charge sédimentaire monte tout le cycle. −20 g par poisson et −44 % de marge.

**6. Sans purge**
- *Pourquoi* : voir jusqu'où montent les MES sans purge.
- *Ce qu'on voit* : presque aucune différence avec la référence (moins de 1 g, même marge) : sans carbone
  apporté, les MES restent en moyenne vers 254 à 262, sous le seuil de purge. Pour voir l'effet, essayez avec le carbone une fois par jour.

**7. Biofloc et probiotique, objectif FCR 1,2**
- *Quoi* : aliments du commerce à 40 % de protéines jusqu'à 10 g, 35 % jusqu'à 100 g, puis 30 %. Ration
  0,82, probiotique tout le cycle, mélasse une fois par jour (C:N 10).
- *Pourquoi* : chercher un FCR entre 1,1 et 1,2. Contrairement aux autres, ce scénario change plusieurs réglages.
- *Ce qu'on voit* : FCR calculé de 1,04 à 200 g, 1,09 à 300 g, 1,14 à 400 g et 1,17 à 485 g (180 jours).
- *Attention* : ce n'est pas prouvé en bassin. Dans 3 essais publiés en biofloc, menés jusqu'à 250-315 g,
  l'app donne un poids final trop haut de 10 à 17 %. Attendre plutôt environ 1,25 à 300 g et 1,35 en fin de cycle
  (estimation à la main). L'app compte le même prix pour les aliments d'exemple : aux prix par défaut, le plan
  reste plus rentable que « Chercheur 4 » si l'aliment coûte en moyenne moins de 18 % de plus.

## Administrateur : vérifier que l'outil fonctionne

**1. Test rapide 30 jours**
- *Quoi* : un cycle court, en précision « Rapide ».
- *Pourquoi* : vérifier en quelques secondes (environ 2 s) que l'application calcule après une
  installation ou une mise à jour.

**2. Contrôle de précision**
- *Quoi* : le cycle de référence, calculé avec un solveur plus fin.
- *Pourquoi* : les résultats doivent être les mêmes que ceux d'« Opérateur 1 ». Aujourd'hui,
  l'écart est nul (350 g, marge 561). Un écart important signalerait un problème de calcul. Le
  calcul prend environ 95 s, contre 40 s en précision standard.
