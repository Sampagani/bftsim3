# Document de travail : refaire le référentiel et sa mise en page

Écrit le 30 décembre 2026, depuis la version `3f3cfe9` du moteur.
Deux questions sont traitées ici, séparément : **ce que le référentiel doit contenir**
(partie 1, mesurée dans le code) et **sous quelle forme il doit se lire** (partie 2, cinq
propositions). La partie 3 est le plan de travail. Rien n'est décidé : les choix vous reviennent.

---

## Partie 1 — Ce que le code contient vraiment

Tout le Python du moteur a été relu, fichier par fichier, par lecture du texte des sources
(module `ast`), sans lancer aucune simulation. Pour refaire ce relevé :

```bash
python outils/inventaire.py
```

```bash
python outils/inventaire.py --json
```

### 1.1 Le relevé

| | Dans le code | Dans le référentiel | Écart |
|---|---|---|---|
| Fichiers de calcul | 33 | — | les 16 autres servent l'écran, les comptes ou le réseau |
| Champs de réglage (dataclasses) | 455 | 392 fiches | **63 jamais décrits** |
| Variables d'état | 40 (+ `N_STATES`, qui n'est qu'un compteur) | 40 | aucun |
| Fonctions qui calculent | 328 | 278 lignes de formules | **50 fonctions sans ligne** |
| Nombres écrits en dur dans les calculs | 302 | — | à trier (voir 1.3) |
| Constantes de module | 77 | 14 fiches « constante » | à trier |

### 1.2 Les 455 champs, par classe

| Fichier | Classe | Champs | Ce que c'est |
|---|---|---|---|
| `fish.py` | `FishParams` | 130 | le poisson : ingestion, énergie, excrétion, mortalité |
| `biology.py` | `BioParams` | 90 | bactéries, floc, algues, nitrification |
| `env.py` | `EnvParams` | 48 | bassin, fond, décanteur, aération |
| `scenario.py` | `ScenarioConfig` | 44 | ce que l'utilisateur choisit |
| `advisor.py` | `PilotConfig` | 36 | le pilote automatique |
| `advisor.py` | `FarmCheckInput` | 23 | les contrôles de ferme |
| `systemes.py` | `Hypotheses` | 21 | RAS et étang : densités, rendements, pompes |
| `fish.py` | `FeedSpec` | 15 | la composition d'un aliment |
| `scenario.py` | `EcoParams` | 15 | les prix |
| autres | | 33 | mesures, champs d'écran, résultats |

### 1.3 Ce qui manque vraiment

Sur les 63 champs absents du référentiel, la plupart ne sont pas des paramètres : ce sont des
boîtes de résultat (`RunResult`, 11), des descriptions de champs d'écran (`Champ`, 9) ou des
sous-objets (`ScenarioConfig.bio`, qui pointe vers `BioParams`). **Il en reste 21 qui comptent,
tous dans `systemes.py`**, et chacun porte trois valeurs (basse, moyenne, haute) :

| Paramètre | Valeurs (bas / moyen / haut) | Ce qu'il décide |
|---|---|---|
| `dens_ras_aere` | 32 / 37 / 46 kg/m³ | la densité d'un RAS aéré |
| `dens_ras_non_aere` | 10 / 15 / 20 kg/m³ | la densité d'un RAS sans aération |
| `rdt_etang_aere` | 9,6 / 15,1 / 20 t/ha | le rendement d'un étang aéré |
| `rdt_etang_non_aere` | 5,8 / 6,5 / 10,2 t/ha | le rendement d'un étang sans aération |
| `surv_ras_aere` | 0,89 / 0,92 / 0,96 | la survie en RAS aéré |
| `surv_etang_aere` | 0,91 / 0,95 / 0,97 | la survie en étang aéré |
| `debit_l_min_par_kg_j` | 42 / 63 / 84 L/min | le débit de recirculation |
| `aerateur_kw_ha` | 1,84 / 3,7 / 5,5 kW/ha | la puissance d'aération d'un étang |
| `kg_o2_par_kwh` | 1,8 / 1,2 / 0,6 | le rendement d'un aérateur |
| `evaporation_mm_j` | 3 / 5 / 7 mm/j | l'évaporation d'un étang |
| … et 11 autres | | profondeur, pompes, eau neuve, infiltration |

Ces 21 paramètres, soit **63 nombres**, décident de toute la comparaison « biofloc contre RAS
contre étang » et de la stratégie nationale. Le guide cite des sources pour les trois systèmes,
mais aucun de ces 63 nombres n'a sa fiche, sa plage publiée ni son statut de preuve.

### 1.4 Les nombres écrits en dur

302 nombres apparaissent directement dans les calculs, sans passer par un paramètre.
Ils ne sont pas tous suspects :

| Fichier | Nombres | Verdict de premier coup d'œil |
|---|---|---|
| `chemistry.py` | 126 | coefficients des équations publiées (EOS-80, Dickson) : normal, mais à citer une fois |
| `engine.py` | 33 | à examiner : pas de temps, bornes, seuils de sécurité |
| `fish.py` | 27 | conversions (6,25 protéine/azote ; 1,42 DCO/MS) et quelques seuils |
| `ferme.py` | 16 | seuils d'alerte de la fiche de ferme |
| `eaux.py` | 14 | seuils d'analyse d'eau |
| `strategie.py` | 10 | hypothèses nationales |
| `biology.py` | 9 | à examiner |

**C'est le gisement le plus intéressant** : un nombre en dur est une décision que personne n'a
écrite. Les 126 de la chimie se règlent en une ligne de référence ; les ~60 des autres fichiers
méritent chacun une question : conversion connue, seuil de sécurité, ou valeur arbitraire ?

---

## Partie 2 — Cinq propositions de mise en page

Contrainte commune, tirée de votre remarque et du principe de la compétence `frontend-slides`
d'ECC (« chaque vue tient dans un écran, aucun défilement interne ») : **aucune page qui défile
sans fin**. Chaque proposition résout cela autrement. Le format des jetons suit celui des
fiches `DESIGN.md` du dépôt `claude-design`.

### P1 — Fiches : liste à gauche, fiche à droite

```
+--------------+--------------------------------------+
| recherche    |  bio.k_probiotic                     |
| ------------ |  Ce que ça fait .....................|
| bio.k_H      |  Valeur 0,12   Plage 0,05-0,20       |
| bio.k_probio |  Source : Liao 2023                  |
| fish.a_F   > |  À savoir ...........................|
| fish.b_F     |                                      |
| (392)        |  [formule liée]  [essai lié]         |
+--------------+--------------------------------------+
   seule la liste défile          la fiche tient en un écran
```

- **Couleurs** : `canvas #fcfcfa`, `encre #1a1a17`, `trait #e4e2db`, `accent #3e5c76` (ardoise),
  `code #6b7c93`.
- **Polices** : une seule, humaniste (Hanken Grotesk) ; monospace pour les clés.
- **Densité** : forte. 40 lignes visibles d'un coup.
- **Gagne quand** : on cherche une valeur précise et on veut la voir sans perdre le contexte.
- **Perd quand** : on veut lire une histoire, ou présenter à quelqu'un.

### P2 — Diapositives : une idée par écran

```
+------------------------------------------------------+
|                                                      |
|   130 paramètres pour le poisson                     |
|   ------------------------------                     |
|   dont 41 sans plage publiée                         |
|                                                      |
|                                  < 7 / 24 >          |
+------------------------------------------------------+
```

- **Couleurs** : `fond #121310`, `texte #f2efe6`, `accent #6fbf9b` (eau de floc),
  `sourd #8a8880`, `alerte #e0a458`.
- **Polices** : titre en serif large, chiffres très grands ; corps court, 40 mots maximum.
- **Densité** : très faible. Flèches et clavier pour avancer.
- **Gagne quand** : présenter à un directeur de centre, en 10 minutes, sans qu'il lise.
- **Perd quand** : on cherche une valeur. Impossible de parcourir 392 fiches ainsi.

### P3 — Classeur : onglets, chaque onglet en un écran

```
+------------------------------------------------------+
| Moteur | Résultats | Formules | Paramètres | Limites  |
+------------------------------------------------------+
|  [ Poisson ] [ Bactéries ] [ Eau ] [ Bassin ]         |
|  tableau filtrable, 25 lignes, pagination en bas      |
|                                   < 1 2 3 ... 16 >    |
+------------------------------------------------------+
```

- **Couleurs** : celles d'aujourd'hui — `canvas #faf9f5`, `carte #efe9de`, `accent #cc785c`.
- **Polices** : serif pour les titres, sans pour le corps (ce qui existe déjà).
- **Densité** : moyenne. Pagination plutôt que défilement.
- **Gagne quand** : un document unique doit servir à la fois de rapport et de référence.
- **Perd quand** : les onglets cachent la profondeur ; on oublie ce qu'on n'a pas ouvert.

### P4 — Tableau de bord : tuiles et tiroirs

```
+------------------------------------------------------+
| [392 paramètres ]  [239 formules ]  [40 variables ]   |
| [103 dans plage]  [105 proches  ]  [ 23 sans réf ]    |
+------------------------------------------------------+
            clic sur une tuile -> tiroir latéral
                                 +------------------+
                                 | les 23 sans réf  |
                                 | liste + fiches   |
                                 +------------------+
```

- **Couleurs** : `fond #f4f5f3`, `carte #ffffff`, statuts `#4f8a5b` / `#c08a1e` / `#b03d3d`,
  accent neutre `#3f4a45`.
- **Polices** : une sans unique, chiffres tabulaires.
- **Densité** : la vue d'ensemble ne bouge jamais ; tout le détail arrive en tiroir.
- **Gagne quand** : on veut savoir où en est la preuve, pas lire le détail.
- **Perd quand** : il faut tout lire d'affilée, ou imprimer.

### P5 — Livre paginé : des pages A4, pas un rouleau

```
+----------------+  +----------------+
|  Chapitre 4    |  |  4.2 Le floc   |
|  Les bactéries |  |  ............. |
|  ............. |  |  ............. |
|           p.12 |  |           p.13 |
+----------------+  +----------------+
     touches < >, ou molette page à page ; impression identique à l'écran
```

- **Couleurs** : `papier #f7f3e9`, `encre #20201d`, `accent #2f4a6d` (encre bleue),
  `filet #ddd6c4`.
- **Polices** : serif pour tout (Source Serif), petites capitales pour les intertitres.
- **Densité** : celle d'un livre. Chaque page tient en un écran et s'imprime telle quelle.
- **Gagne quand** : le document doit être déposé en version papier dans un centre.
- **Perd quand** : on cherche par mot-clé ; la pagination fige la lecture.

### Comparaison

| | Chercher une valeur | Présenter | Imprimer | Tout lire | Effort |
|---|---|---|---|---|---|
| P1 Fiches | excellent | faible | moyen | faible | moyen |
| P2 Diapositives | nul | excellent | faible | nul | faible |
| P3 Classeur | bon | moyen | bon | bon | faible (existe déjà) |
| P4 Tableau de bord | bon | bon | faible | faible | moyen |
| P5 Livre | faible | moyen | excellent | excellent | fort |

**Mon avis, et il n'engage que moi** : aucun de ces cinq ne couvre les deux usages réels, qui
sont « convaincre un centre » et « vérifier une valeur ». La combinaison qui tient, c'est
**P4 en page d'entrée, P1 pour le détail, P2 pour les dix écrans de présentation**, le tout dans
un seul fichier. P3 est ce que vous avez déjà ; P5 coûte cher pour un usage que l'impression du
rapport couvre à moitié.

---

## Partie 3 — Le plan de travail

| # | Étape | Ce qu'elle produit | Durée |
|---|---|---|---|
| 1 | Décider la forme | une des cinq, ou la combinaison | votre choix |
| 2 | Fiches des 21 paramètres de `systemes.py` | 63 nombres avec plage, source et statut | 1 séance |
| 3 | Trier les 302 nombres en dur | une liste en trois tas : conversion, seuil, arbitraire | 1 séance |
| 4 | Fiches des nombres arbitraires du tas 3 | autant de fiches que de nombres restants | selon le tri |
| 5 | Relier les 50 fonctions sans ligne de formule | 50 lignes de plus au référentiel des formules | 1 séance |
| 6 | Découper les deux gros fichiers | un fichier par domaine + un index | 1 séance |
| 7 | Reconstruire le document | `python rapport/construire.py` | automatique |

L'étape 6 reprend le principe d'ECC : des unités courtes chargées à la demande, derrière un
index, plutôt qu'un seul fichier de 5 000 lignes. `REFERENTIEL_PARAMETRES.md` deviendrait
`referentiel/poisson.md`, `referentiel/bacteries.md`, `referentiel/eau.md`, `referentiel/bassin.md`,
`referentiel/systemes.md`, `referentiel/argent.md`, plus `referentiel/index.md`.
Le constructeur du document lit l'index : rien ne change pour le lecteur.

## Ce qu'il faut décider

1. **La forme** : une des cinq, la combinaison proposée, ou autre chose.
2. **Le tri des 302 nombres** : je le propose, vous tranchez ; ou vous donnez la règle et je trie.
3. **Les 21 paramètres de `systemes.py`** : chercher leurs sources sur internet, ou les marquer
   « hypothèse de travail » en attendant vos propres mesures.
