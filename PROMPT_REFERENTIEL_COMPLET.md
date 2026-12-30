# Prompt : construire le référentiel complet de BFTSim3

À copier tel quel dans une nouvelle session, avec le dépôt ouvert. Tout ce dont l'assistant a
besoin est écrit ici : il n'a pas à deviner l'état du projet.

---

## Ce que tu dois produire

Un **référentiel unique et complet du moteur Python BFTSim3** : pour chaque paramètre, chaque
variable d'état et chaque formule du code, une fiche qui dit sa valeur, sa plage publiée, sa
source, son statut de preuve et sa place exacte dans le code. Rien de ce qui est dans le code ne
doit manquer, et rien de ce qui n'y est pas ne doit y figurer.

Le périmètre est **le moteur Python seul** : le paquet `bftsim3/`. Pas le tableau de bord
Streamlit, pas l'API, pas l'app mobile Expo, pas le site Next.js, pas le site Vite.

## L'état des lieux, vérifié le 30 décembre 2026

| Ce qui est compté | Combien | Comment le revérifier |
|---|---|---|
| Champs de réglage (dataclasses) | 455 | `python outils/inventaire.py` |
| … avec une fiche complète | 391 | |
| … décrits en tableau, sans fiche | 29 | dont les 21 hypothèses de `systemes.py` |
| … ni l'un ni l'autre | 35 | boîtes de résultat et champs d'écran : **pas des paramètres** |
| Variables d'état suivies à chaque pas | 40 | la 41ᵉ, `N_STATES`, n'est qu'un compteur |
| Fonctions qui font du calcul | 328 | |
| Lignes de formule déjà écrites | 278 | `REFERENTIEL_FORMULES.md` |
| Nombres écrits en dur dans le code | 302 | |
| Constantes de module | 77 | |
| Sources lues ou vues en résumé | 191 | `REFERENCES.md` |

**Le trou principal** : 328 fonctions de calcul pour 278 lignes de formule, et 302 nombres en dur
dont beaucoup n'ont pas de fiche. C'est là que le travail commence.

## Les documents dont tu disposes, et ce que chacun vaut

### Les référentiels déjà écrits (à reprendre, pas à refaire)

| Fichier | Lignes | Ce qu'il contient | Comment l'utiliser |
|---|---|---|---|
| `referentiel/` | 28 fichiers | 413 fiches de paramètres, au format `#### \`classe.nom\`` + statut, derrière `referentiel/index.md` | **La base.** Garde son format exactement. Se relit d'un bloc avec `outils/referentiel.py`. |
| `REFERENTIEL_FORMULES.md` | 759 | 278 formules, groupes A à V | **La base** pour les formules. Les groupes R, S et V sont hors périmètre (interfaces). |
| `REFERENTIEL_FORMULES_LIGNES.md` | 3 325 | chaque formule reliée à sa ligne de code | Sert à vérifier qu'une formule existe encore après un changement de code. |
| `REFERENTIEL_RAS_ETANG.md` | 220 | les 21 hypothèses de `systemes.py`, avec valeurs bas/moyen/haut et sources | **À convertir en fiches.** Les sources y sont déjà. |
| `REFERENCES.md` | 469 | 191 sources, avec ce qu'elles disent et ce qu'elles ne disent pas | La bibliographie. Toute source nouvelle s'y ajoute. |
| `CATALOGUE_ETUDES_PROBIOTIQUES.md` | 89 | les 26 essais probiotiques lus, et ce que chacun appuie | Le modèle à suivre pour trier un lot d'études. |
| `REFERENTIEL_PLAN_DE_TRAVAIL.md` | 258 | l'inventaire du code et cinq propositions d'organisation | Le plan. Lis-le avant de commencer. |

### Les documents de contexte (à lire, pas à recopier)

| Fichier | Lignes | Ce qu'il apporte |
|---|---|---|
| `projet_corrige.md` | 6 189 | le code du moteur commenté, version de travail |
| `REVUE_100_DEFAUTS.md` | 620 | les défauts connus et leur état |
| `CALCULS_ET_ANALYSES.md` | 266 | comment les calculs s'enchaînent |
| `SCENARIOS_EXEMPLES.md` | 124 | les scénarios de référence et leurs résultats attendus |
| `MISE_EN_SERVICE.md` | 249 | comment lancer l'app |
| `README.md` | 314 | la vue d'ensemble |

### Les documents produits, qui montrent le format voulu

| Chemin | Ce que c'est |
|---|---|
| `rapport/RAPPORT_BFTSIM.html` | le référentiel en trois vues (tuiles, liste-fiche, dix écrans), construit par `rapport/construire.py` |
| `guide/GUIDE_BFTSIM.html` | le guide de recherche, 16 chapitres et annexes A à G |
| `guide/FICHES_BFTSIM.xlsx` | les fiches en tableur |
| `outils/inventaire.py` | relit le code et compte tout, **sans lancer de simulation** |

### Les sources extérieures

- **26 études probiotiques sur tilapia** (S001 à S026), lues et triées dans
  `CATALOGUE_ETUDES_PROBIOTIQUES.md`, repérées par leur DOI et leur identifiant PMC.
- **Environ 100 PDF sur le biofloc**, déjà dépouillés dans `REFERENCES.md`.
- Les fichiers eux-mêmes ne sont pas dans le dépôt : seuls les DOI et les identifiants y sont.

## Les règles de travail, sans exception

1. **Ne lance aucune simulation ni aucun test dans cette session.** Tu peux lire le code,
   l'analyser avec l'AST, compiler avec `py_compile`, calculer à la main. Pour tout essai réel,
   écris la commande que l'utilisateur lancera sur son PC Windows :
   `.\.venv\Scripts\python -m bftsim3.lancer`
2. **Toute modification suit la référence.** Une valeur ne change que si une source publiée le
   demande, et la source est citée dans la fiche au moment du changement.
3. **Ne change aucune valeur du moteur sans l'accord explicite de l'utilisateur.** Documenter un
   désaccord entre une valeur et une source, oui. Corriger la valeur de ta propre initiative, non.
4. **Un seul format de fiche**, celui de `REFERENTIEL_PARAMETRES.md` :
   ```
   #### `classe.nom` <statut>

   - **À quoi il sert :** une phrase, en mots simples
   - **Valeur dans l'app :** la valeur, et la plage du curseur s'il y en a un
   - **Plage publiée :** ce que les sources donnent, avec les chiffres
   - **Référence :** un lien par source
   - **Au minimum (x) :** ce qu'on voit changer
   - **Au maximum (y) :** ce qu'on voit changer
   - **Place dans le code :** défini `fichier.py:ligne` ; utilisé `fichier.py:ligne`
   - **À savoir :** ce qui nuance, ce qui manque, ce qui contredit
   ```
5. **Six statuts, et un seul vocabulaire.** ✅ dans la plage publiée · 🟡 proche, ou preuve
   partielle · ❌ hors de la plage publiée · ⬜ aucune valeur publiée trouvée · ⚙️ réglage de
   calcul · 📐 constante physique. Le vocabulaire de `REFERENTIEL_RAS_ETANG.md` (« sourcé », « vendeur », « hypothèse »)
   doit être ramené à ces six.
6. **Les formules en LaTeX.** `rapport/construire.py` contient déjà le convertisseur et KaTeX est
   embarqué dans le dépôt (`rapport/katex/`, licence MIT).
7. **Pas de page qui défile sans fin.** L'utilisateur l'a dit deux fois. Chaque vue tient dans un
   écran : des tuiles, une liste à gauche et une fiche à droite, ou des écrans qu'on fait défiler
   un par un.
8. **Français simple.** Des phrases courtes, des mots ordinaires, des tableaux quand ils aident.
   Pas de jargon quand un mot courant suffit.
9. **Les commits** portent `[skip ci]` et vont sur la branche `claude/guide-recherche`. Jamais de
   `git push --force`. Jamais de passage dans `main` sans que l'utilisateur écrive
   « Mettre dans main ».

## Le travail, dans l'ordre

### Étape 1 — Vérifier l'état des lieux (1 séance)
Lance `python outils/inventaire.py`. Compare ses chiffres à ceux du tableau plus haut. Si un
chiffre a bougé, dis-le avant de continuer : le code a changé depuis le 30 décembre.
**Livrable :** un écart constaté, ou la confirmation que rien n'a bougé.

### Étape 2 — Fermer les 29 champs sans fiche (1 séance)
Les 21 hypothèses de `systemes.py` ont déjà leurs valeurs et leurs sources dans
`REFERENTIEL_RAS_ETANG.md` : il s'agit de les mettre au format fiche et de ramener leur statut aux
six. Les 8 autres sont des sous-objets et des boîtes de diagnostic : une ligne suffit à dire
pourquoi ils n'ont pas de fiche.
**Livrable :** 455 champs, dont 0 sans décision.

### Étape 3 — Fermer l'écart des formules (2 séances)
328 fonctions de calcul, 278 lignes écrites. Pour chaque fonction absente du référentiel :
soit elle calcule quelque chose et elle mérite une ligne, soit elle ne fait que ranger des données
et elle est déclarée telle. Même chose pour les 302 nombres en dur : chacun reçoit une fiche ou
une mention « détail d'implémentation ».
**Livrable :** un tableau des fonctions et des nombres, chacun avec sa décision.

### Étape 4 — Mettre les preuves au même niveau (1 séance)
Pour chaque fiche, vérifier que la source citée dit vraiment ce que la fiche lui fait dire.
Les cinq paramètres probiotiques ont déjà été repris le 30 décembre : trois d'entre eux sont
contredits par les essais en élevage. Prends-les comme modèle de ce qu'est une relecture honnête.
**Livrable :** la liste des fiches dont le statut change, avec la raison.

### Étape 5 — Découper les référentiels (1 séance)
`REFERENTIEL_PARAMETRES.md` fait 4 960 lignes : personne ne le lit. Le découper en
`referentiel/<domaine>.md` derrière un index, un domaine par fichier (chimie, poisson, bactéries,
économie, systèmes…). Les scripts de construction lisent l'index, pas les fichiers un par un.
**Livrable :** le dossier `referentiel/` et son index, les scripts adaptés.

### Étape 6 — Reconstruire les documents (1 séance)
`python rapport/construire.py` et `python guide/construire.py`. Vérifier qu'aucun `{{…}}` ne
traîne, qu'aucun lien n'est mort, que les formules se composent, qu'aucune vue ne défile.
**Livrable :** `rapport/RAPPORT_BFTSIM.html` et `guide/GUIDE_BFTSIM.html` à jour.

## Comment on saura que c'est fini

- [ ] Tout champ du code a une fiche ou une raison écrite de ne pas en avoir.
- [ ] Toute fonction de calcul a une ligne de formule ou une raison écrite.
- [ ] Tout nombre en dur a une fiche ou la mention « détail d'implémentation ».
- [ ] Un seul vocabulaire de statut dans tout le dépôt.
- [ ] Chaque fiche cite une source qui dit vraiment ce qu'on lui fait dire.
- [ ] Aucun document ne dépasse 1 000 lignes.
- [ ] Les deux documents HTML se reconstruisent sans erreur et aucune vue ne défile sans fin.

## Ce qu'il ne faut pas faire

- Refaire ce qui existe. 392 fiches et 278 formules sont déjà écrites et sourcées.
- Changer une valeur du moteur sans l'accord écrit de l'utilisateur.
- Inventer une source, ou citer une étude sans l'avoir lue.
- Écrire « le modèle est validé » : il ne l'est pas, et l'utilisateur a demandé qu'on ne le
  laisse pas croire.
- Produire une page qui défile sans fin.
