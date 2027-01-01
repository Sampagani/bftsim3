# Lignes de calcul du code, une par une

Annexe de `REFERENTIEL_FORMULES.md`. Ce fichier est **écrit par `outils/lignes_calcul.py`**, qui lit le code sans le lancer.

- 1299 instructions de calcul dans 29 fichiers du moteur.
- 1299 sont rattachées à une formule du référentiel, 0 ne le sont pas encore et portent « à documenter ».
- Est comptée comme instruction de calcul toute instruction qui fait une opération (+, −, ×, ÷, puissance) ou appelle `min`, `max`, `sum`, `abs`, `round` ou `math`. Un `math.isfinite` qui vérifie un nombre, un « + » entre deux textes et un assemblage de listes n'en sont pas.
- Une instruction écrite sur plusieurs lignes compte pour une, au numéro de sa première ligne.

Le détail est dans `referentiel/lignes/`, un fichier par fichier de code.

| Fichier | Instructions de calcul | Sans formule |
|---|---|---|
| [`advisor.py`](referentiel/lignes/advisor.md) | 65 | 0 |
| [`aliments.py`](referentiel/lignes/aliments.md) | 6 | 0 |
| [`biology.py`](referentiel/lignes/biology.md) | 94 | 0 |
| [`calage.py`](referentiel/lignes/calage.md) | 43 | 0 |
| [`calculatrices.py`](referentiel/lignes/calculatrices.md) | 18 | 0 |
| [`calib.py`](referentiel/lignes/calib.md) | 19 | 0 |
| [`catalogue.py`](referentiel/lignes/catalogue.md) | 5 | 0 |
| [`chemistry.py`](referentiel/lignes/chemistry.md) | 109 | 0 |
| [`comparaison.py`](referentiel/lignes/comparaison.md) | 12 | 0 |
| [`croissance.py`](referentiel/lignes/croissance.md) | 3 | 0 |
| [`eaux.py`](referentiel/lignes/eaux.md) | 22 | 0 |
| [`economics.py`](referentiel/lignes/economics.md) | 25 | 0 |
| [`engine.py`](referentiel/lignes/engine.md) | 245 | 0 |
| [`env.py`](referentiel/lignes/env.md) | 55 | 0 |
| [`etudes.py`](referentiel/lignes/etudes.md) | 13 | 0 |
| [`ferme.py`](referentiel/lignes/ferme.md) | 88 | 0 |
| [`fiches.py`](referentiel/lignes/fiches.md) | 4 | 0 |
| [`fish.py`](referentiel/lignes/fish.md) | 274 | 0 |
| [`limites.py`](referentiel/lignes/limites.md) | 1 | 0 |
| [`resultats.py`](referentiel/lignes/resultats.md) | 6 | 0 |
| [`scenario.py`](referentiel/lignes/scenario.md) | 12 | 0 |
| [`scenarios_exemples.py`](referentiel/lignes/scenarios_exemples.md) | 1 | 0 |
| [`simulations.py`](referentiel/lignes/simulations.md) | 23 | 0 |
| [`solver.py`](referentiel/lignes/solver.md) | 28 | 0 |
| [`sondes.py`](referentiel/lignes/sondes.md) | 11 | 0 |
| [`states.py`](referentiel/lignes/states.md) | 13 | 0 |
| [`strategie.py`](referentiel/lignes/strategie.md) | 60 | 0 |
| [`systemes.py`](referentiel/lignes/systemes.md) | 27 | 0 |
| [`terrain.py`](referentiel/lignes/terrain.md) | 17 | 0 |
