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

Mesurés le 02/01/2027, floc mangé 24 % au maximum et 34 % de protéines (`REFERENCES.md` n° 54), avec les calculs de `outils/mesurer_chiffres.py` : valeurs par défaut, 180 jours, programme
d'aliments FAO (celui d'un nouveau compte). Avec l'aliment du modèle, le cycle de référence donne 403 g
et une marge de 1052. Les marges sont calculées avec les prix par défaut du modèle, à comparer entre
elles plutôt qu'à lire en valeur absolue. Le bassin démarre à 514 mg/L de MES : le maximum est donc
atteint au début du cycle, sauf en forte densité.

| Scénario | Poids final | Survie | FCR distribué | O₂ min (mg/L) | MES max | Marge |
|---|---|---|---|---|---|---|
| Opérateur 1 - Cycle de référence | 356 g | 95,7 % | 1,36 | 4,82 | 514 | 615 |
| Opérateur 2 - Panne aération | 340 g | **8,9 %** | 8,39 | **0,00** | 514 | **−2250** |
| Opérateur 3 - Forte densité | 349 g | 95,7 % | 1,39 | 4,28 | 543 | **1445** |
| Opérateur 4 - Été chaud | 310 g | 95,5 % | 1,47 | 4,63 | 514 | 104 |
| Chercheur 1 - Témoin sans pilote | 356 g | 95,7 % | 1,36 | 4,65 | 514 | 618 |
| Chercheur 2 - Carbone une fois par jour | 428 g | 95,8 % | 1,24 | 4,40 | 514 | 714 |
| Chercheur 3 - Carbone sur seuil de TAN | 356 g | 95,7 % | 1,36 | 4,82 | 514 | 615 |
| Chercheur 4 - Probiotique | 379 g | 95,7 % | 1,32 | 4,77 | 514 | 847 |
| Chercheur 5 - Sans curage | 336 g | 95,6 % | 1,42 | 4,89 | 514 | 362 |
| Chercheur 6 - Sans purge | 356 g | 95,7 % | 1,36 | 4,82 | 514 | 615 |
| Chercheur 7 - Biofloc et probiotique pour un FCR bas | **508 g** | 96,0 % | **1,15** | 4,48 | 514 | 1617 |
| Admin 1 - Test rapide 30 jours | 29 g (30 j) | 98,7 % | 1,01 | 6,00 | 514 | — |
| Admin 2 - Contrôle de précision | 356 g | 95,7 % | 1,36 | 4,82 | 514 | 615 |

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
- *Ce qu'on voit* : la marge passe de 615 à 1445, mais les poissons sont un peu plus petits (349 g), l'O₂ descend à
  4,3 et les MES moyennes montent de 229 à 300. Le bassin a moins de réserve en cas d'incident.

**4. Été chaud**
- *Quoi* : eau à 31 °C, avec 3 °C d'écart entre le jour et la nuit.
- *Pourquoi* : l'eau chaude garde moins d'oxygène et rend l'ammoniac plus toxique.
- *Ce qu'on voit* : −46 g par poisson, et la marge tombe de 615 à 104. L'ombrage du bassin compte.

## Chercheur : tester une hypothèse

Le chercheur change un seul réglage à la fois et compare avec la référence (page « Comparer des
scénarios »).

**1. Témoin sans pilote**
- *Pourquoi* : mesurer ce que le pilote apporte.
- *Ce qu'on voit* : même croissance et même marge qu'avec le pilote. Le pilote garde l'O₂ un peu plus
  haut (4,82 contre 4,65).

**2. Carbone une fois par jour**
- *Pourquoi* : c'est la méthode des fermes réelles (Avnimelech). Tient-elle aussi bien que
  l'apport continu idéal du modèle ?
- *Ce qu'on voit* : les poissons grossissent plus (+72 g) et la marge monte un peu, de 615 à 714 : le carbone
  (1,7 t) rapporte un peu plus qu'il ne coûte. À prendre avec prudence : avec 18 % de floc mangé au lieu de 24 %, c'était
  l'inverse. L'O₂ descend un peu plus (4,40) et le nitrite monte de 0,11 à 0,30 mg/L.

**3. Carbone sur seuil de TAN**
- *Pourquoi* : économiser le carbone.
- *Ce qu'on voit* : c'est maintenant le réglage par défaut, donc le même résultat que la référence. Le
  TAN ne dépasse jamais 2 mg/L : aucun carbone n'est apporté et le floc nourrit peu les poissons.

**4. Probiotique**
- *Pourquoi* : chiffrer le gain avant un essai en bassin.
- *Ce qu'on voit* : +23 g et marge +38 %. À comparer au prix du probiotique, que cette marge ne compte
  que si vous le saisissez.

**5. Sans curage**
- *Pourquoi* : voir l'effet des boues qui s'accumulent au fond.
- *Ce qu'on voit* : la charge sédimentaire monte tout le cycle. −20 g par poisson et −41 % de marge.

**6. Sans purge**
- *Pourquoi* : voir jusqu'où montent les MES sans purge.
- *Ce qu'on voit* : presque aucune différence avec la référence (moins de 1 g, même marge) : sans carbone
  apporté, les MES restent en moyenne vers 229 à 237, sous le seuil de purge. Pour voir l'effet, essayez avec le carbone une fois par jour.

**7. Biofloc et probiotique, objectif FCR 1,2**
- *Quoi* : aliments du commerce à 40 % de protéines jusqu'à 10 g, 35 % jusqu'à 100 g, puis 30 %. Ration
  0,82, probiotique tout le cycle, mélasse une fois par jour (C:N 10).
- *Pourquoi* : chercher un FCR entre 1,1 et 1,2. Contrairement aux autres, ce scénario change plusieurs réglages.
- *Ce qu'on voit* : FCR calculé de 1,01 à 200 g, 1,07 à 300 g, 1,10 à 400 g et 1,15 à 508 g (180 jours).
- *Attention* : ce n'est pas prouvé en bassin. Dans 3 essais publiés en biofloc, menés jusqu'à 250-315 g,
  l'app donne un poids final trop haut de 11 à 21 %. Attendre plutôt environ 1,25 à 300 g et 1,35 en fin de cycle
  (estimation à la main). L'app compte le même prix pour les aliments d'exemple : aux prix par défaut, le plan
  reste plus rentable que « Chercheur 4 » si l'aliment coûte en moyenne moins de 21 % de plus.

## Administrateur : vérifier que l'outil fonctionne

**1. Test rapide 30 jours**
- *Quoi* : un cycle court, en précision « Rapide ».
- *Pourquoi* : vérifier en quelques secondes (environ 2 s) que l'application calcule après une
  installation ou une mise à jour.

**2. Contrôle de précision**
- *Quoi* : le cycle de référence, calculé avec un solveur plus fin.
- *Pourquoi* : les résultats doivent être les mêmes que ceux d'« Opérateur 1 ». Aujourd'hui,
  l'écart est nul (356 g, marge 615). Un écart important signalerait un problème de calcul. Le
  calcul prend environ 95 s, contre 40 s en précision standard.
