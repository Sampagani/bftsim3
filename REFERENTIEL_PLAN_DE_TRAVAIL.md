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
| Champs de réglage (dataclasses) | 455 | 391 fiches | 29 décrits hors fiche, 35 qui ne sont pas des paramètres |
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

**Correction du 30 décembre, après relecture de tous les documents du dépôt.** Une première
version de ce document disait que les 21 paramètres de `systemes.py` n'avaient « ni plage publiée
ni source ». C'est faux : ils sont décrits, avec leurs valeurs et leurs sources, dans
`REFERENTIEL_RAS_ETANG.md` et dans un tableau de `REFERENTIEL_PARAMETRES.md`. Le premier relevé
ne cherchait que les fiches `#### \`nom\``, et les a donc manqués.

Les 455 champs se répartissent ainsi :

| | Combien | Ce que c'est |
|---|---|---|
| Avec une fiche complète | 391 | plage publiée, source, statut de preuve |
| Cités en tableau, sans fiche | 29 | valeur et souvent source, **mais aucun statut de preuve** |
| Nulle part | 35 | boîtes de résultat, champs d'écran, sous-objets : **pas des paramètres** |

Les 29 sans fiche, ce sont surtout **les 21 hypothèses de `systemes.py`** — RAS et étang, soit
63 nombres. Elles portent déjà un mot sur leur solidité, mais dans un vocabulaire à part :
« sourcé », « à vérifier », « vendeur », « hypothèse ». Le reste du référentiel en utilise six
autres. Deux échelles pour la même question, et une seule apparaît dans le document final.

| Paramètre | Valeurs (bas / moyen / haut) | Ce que dit déjà `REFERENTIEL_RAS_ETANG.md` |
|---|---|---|
| `dens_ras_aere` | 32 / 37 / 46 kg/m³ | Gullian-Klanian 2013, 37,1 à 46,4 kg/m³ : sourcé |
| `dens_ras_non_aere` | 10 / 15 / 20 kg/m³ | aucun RAS sans aération trouvé : hypothèse |
| `rdt_etang_aere` | 9,6 / 15,1 / 20 t/ha | Sultana 2017, Roy 2026 : sourcé |
| `rendement_pompe` | 0,70 / 0,65 / 0,55 | rendement courant d'une pompe : hypothèse |
| `kg_o2_par_kwh` | 1,8 / 1,2 / 0,6 | SRAC 3700 (Tucker 2005) : sourcé |
| `aerateur_kw_ha` | 1,84 / 3,7 / 5,5 | SRAC 3700, 1 à 3 ch par acre : sourcé |
| … et 15 autres | | profondeur, survies, débits, eau neuve, évaporation |

**Le travail n'est donc pas de chercher des sources, c'est de les faire entrer dans le même
moule** : une fiche par paramètre, un statut pris dans la même échelle que les 391 autres.
Sur les 21, une partie est marquée « hypothèse » par ses propres auteurs : celles-là deviendront
« aucune référence trouvée », ce qui est la vérité et ne se voit nulle part aujourd'hui.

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
| 2 | Convertir les 21 hypothèses de `systemes.py` en fiches | 63 nombres rangés dans la même échelle de preuve que les 391 autres | 1 séance |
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
3. **Les 21 hypothèses de `systemes.py`** : garder les deux vocabulaires de statut, ou tout
   ramener à l'échelle des six statuts, quitte à ce que plusieurs valeurs passent en
   « aucune référence trouvée ».
4. **Les 26 études probiotiques reçues le 30 décembre** : les lire en entier pour refonder les
   onze paramètres probiotiques, qui ne tiennent aujourd'hui que sur un ou deux essais chacun.
   Le tri est dans `CATALOGUE_ETUDES_PROBIOTIQUES.md`.

## Étape 3, faite le 30 décembre 2026

`outils/lignes_calcul.py` relit le code sans le lancer, relève chaque instruction qui calcule
quelque chose, et la rattache à une formule du référentiel — par le texte du code d'abord, par les
plages de lignes ensuite. Il réécrit `REFERENTIEL_FORMULES_LIGNES.md` avec `--ecrire`.

| | Au départ | À l'arrivée |
|---|---|---|
| Instructions de calcul relevées | — | 1296 dans 29 fichiers du moteur |
| Sans formule | 79 | **0** |
| Lignes de formule au référentiel | 278 | 300 |
| Nombres en dur à l'intérieur d'un calcul | 309 | 309, tous dans une formule |

Ce qui a été ajouté : le groupe **W**, onze formules pour `eaux.py`, un fichier qui n'était dans
aucun groupe ; et douze formules dans les groupes existants (matière sèche, morts imposées,
tolérances du solveur, Imhoff, écart de calage, alcalinité et bicarbonate du remplissage, heures
civiles, densité d'empoissonnement, marge de ration en eau chaude).

Ce qui ne compte **pas** comme un calcul, et pourquoi : `math.isfinite` et ses voisins vérifient un
nombre sans en produire ; un « + » entre deux textes, deux listes ou deux tableaux assemble sans
calculer ; une instruction écrite sur plusieurs lignes compte pour une.

## Étape 4, faite le 30 décembre 2026

`outils/verifier_fiches.py` relit les 413 fiches et les confronte au code, sans le lancer :
la valeur de la fiche contre la valeur par défaut du code, la ligne de définition annoncée contre
la vraie, le statut contre la présence d'une source et contre la plage publiée.

| Écart trouvé | Combien | Ce qui a été fait |
|---|---|---|
| Statut mal employé | 5 | Les 5 hypothèses de `systemes.py` portaient ❌ « hors de la plage publiée » alors qu'elles n'ont aucune source : elles passent en ⬜ |
| Ligne de définition dépassée | 8 | Remises à jour (`env.py` avait glissé de 3 lignes, `fish.py` aussi) |
| Valeur de la fiche différente du code | 1 | `bio.P_atm_kPa` disait 101,3 ; le code dit 101,325 |
| Valeur hors de sa plage publiée, mais donnée pour dedans | 1 | `bio.f_CO2_O2` vaut 0,88 pour une plage publiée de 0,85 à 0,87 : passe de ✅ à 🟡 |
| Statut qui suppose une source, sans source citée | 2 | Source ajoutée à `bio.T_opt_nit_hi` et à `systemes.profondeur_etang` |
| **Reste** | **0** | |

**Une erreur de légende corrigée.** Le contrôle a montré que ⬜ était écrit « aucune référence
trouvée » alors qu'il sert aux paramètres dont **aucune valeur publiée** n'a été trouvée — une
source peut très bien décrire le phénomène sans donner de chiffre. C'est le cas de dix fiches.
La légende dit maintenant « aucune valeur publiée trouvée », dans les deux documents.

Les trois outils du dossier `outils/` peuvent être relancés à chaque changement du code :

    python outils/inventaire.py        # les champs, les variables, les nombres en dur
    python outils/lignes_calcul.py     # chaque calcul, et la formule qui le décrit
    python outils/verifier_fiches.py   # chaque fiche, contre le code

## Étape 5, faite le 30 décembre 2026

`REFERENTIEL_PARAMETRES.md` faisait 5 170 lignes. Son contenu est découpé, **sans rien changer**,
en 28 chapitres dans `referentiel/`, derrière `referentiel/index.md`. La somme des chapitres est
mot pour mot l'ancien fichier : le contrôle de remontage le vérifie. Le plus gros chapitre fait
512 lignes.

L'annexe des lignes de calcul est découpée de la même façon, un fichier par fichier de code, dans
`referentiel/lignes/`. Les deux anciens noms restent, comme index.

`outils/referentiel.py` relit le tout comme un seul texte, donc `guide/construire.py`,
`rapport/construire.py`, `outils/inventaire.py` et `outils/verifier_fiches.py` n'ont changé que
d'une ligne. Les trois contrôles répondent toujours zéro et les deux documents se construisent à
l'identique : 413 fiches, 261 formules au rapport, 291 au guide.

| Document | Avant | Après |
|---|---|---|
| `REFERENTIEL_PARAMETRES.md` | 5 170 lignes | 62 lignes d'index + 28 chapitres |
| `REFERENTIEL_FORMULES_LIGNES.md` | 1 483 lignes | 42 lignes d'index + 29 fichiers |
| Plus gros document du référentiel | 5 170 | **512** |

**Reste un document au-dessus de mille lignes : `projet_corrige.md`, 6 189 lignes.** C'est une
copie commentée du code, pas un référentiel, et elle date : elle montre encore des valeurs que le
code a changées depuis. Elle n'est lue par aucun programme. À supprimer ou à dater, au choix de
l'utilisateur.

## Étape 6, faite le 30 décembre 2026

Les deux documents reconstruits et relus dans un vrai navigateur, page par page.

| Contrôle | Rapport | Guide |
|---|---|---|
| Marques de gabarit laissées (`{{…}}`) | 0 | 0 |
| Ancres internes mortes | 0 | 0 |
| Erreurs de console | 0 | 0 |
| Fiches ouvertes une à une, sans trou | 905 (261 + 413 + 40 + 191) | 291 formules |
| Formules affichées en LaTeX | 261 sur 261 | 253 sur 291 |
| Images cassées | 0 | 0 |
| Liens extérieurs | — | 560, 89 sites |
| La page elle-même ne défile pas | oui | sans objet (document suivi) |
| Mobile 390 px, sans débordement | oui | oui |

**Deux corrections sorties de ce contrôle.**

1. Le guide affichait ses 291 formules en texte brut : KaTeX n'y était pas embarqué, alors que le
   rapport l'avait. Le guide le porte maintenant, avec la même mise en LaTeX. Il passe de 3,5 à
   4,2 Mo.
2. `latex()` ne reconnaissait pas une formule qui commence par une fonction, comme `max(0 ; N)` :
   elle n'a pas de signe `=`. Trois formules de plus s'affichent.

Les 38 qui restent en texte sont de vraies phrases, pas des équations : « voir plus haut »,
« mêmes formules que la partie C », « somme des réactions positives, négatives et de l'aération ».
Elles s'affichent telles quelles, ce qui est juste.

`projet_corrige.md` est supprimé. C'était une copie du code de 6 189 lignes : elle ne tenait que
14 fichiers sur 49, dont 10 ne correspondaient plus au code, et 35 fichiers du moteur n'y étaient
pas du tout. Les deux renvois (README, prompt) sont retirés. **Plus aucun document du dépôt ne
dépasse mille lignes.**

