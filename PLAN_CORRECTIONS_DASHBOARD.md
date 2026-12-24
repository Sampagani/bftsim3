# Plan de correction — revue de `dashboard_advanced.py` et `GUIDE.md`

Source : revue externe du tableau de bord, vérifiée ligne par ligne dans le code le 24/12/2026.
Règle de travail : une correction à la fois, un commit par correction. **Aucune simulation et
aucun test lancés sans l'accord de l'utilisateur.** Aucun chiffre du modèle ne change.

| N° | Correction | Remarque de la revue | Gravité | État |
|---|---|---|---|---|
| 1 | Empreinte du cache : inclure le code de `_simulate` et de ses aides | B | Haute | fait, à tester |
| 1 bis | Statut « actuel / ancien » des résultats : même angle mort que le cache | B | Moyenne | fait, à tester |
| 2 | Comparaison : une variante retirée n’est plus enregistrée comme scénario | C | Moyenne | fait, à tester |
| 3 | `--selftest` : titres français du CSV | A | Moyenne | fait, à tester |
| 4 | Nettoyage : message mort `modified`, imports en double, liste de l'onglet Import | D, 3D | Faible | fait, à tester |
| 5 | `GUIDE.md` : fonctions manquantes, seuil de colmatage, unité du CO₂ | 4 | Faible | fait |
| 6 | Opérateur : voir seulement les bassins de sa ferme | 3C | Haute (plusieurs fermes sur un serveur) | en cours |
| — | Réponses lues à l'ouverture (E), `return` de l'onglet Import (F), `left = right` (3B) | E, F, 3B | Très faible | laissés tels quels (voir plus bas) |

## 1. Empreinte du cache (B)

**Problème.** `_signature_code()` ignore `dashboard_advanced.py`. Or le cache disque de Streamlit
ne regarde que le code de `_simulate_versionne`, pas celui de `_simulate` qu'il appelle. Un
changement des séries dérivées (MES, boue au fond, H2S, alcalinité titrée…) laisse servir
d'anciens résultats.

**Correction.** Ajouter à l'empreinte le texte source de `_simulate`, `_apply`, `_base_config`,
`_plain` et `_clamp` (avec `inspect.getsource`). Le reste du fichier (l'affichage) n'entre pas dans
l'empreinte : modifier une page ne vide pas le cache.

**À savoir.** L'empreinte des résultats enregistrés (`fiches.empreinte_modele`, statut
« actuel / ancien ») ne couvre que le moteur. Elle a le même angle mort ; à traiter dans le
point 1 bis : fait (accord du 24/12/2026). Effet voulu : tous les résultats déjà enregistrés passent à « ancien ».

## 2. Variante retirée enregistrée (C)

**Problème.** `_comparer_page` déduit « variante ou scénario » de la liste actuelle des
variantes. Une variante retirée après « Comparer » reste dans `cmp_demande`, est prise pour un
scénario, puis enregistrée dans les résultats.

**Correction.** Garder dans `st.session_state["cmp_variantes"]` les noms des variantes au moment
du clic sur « Comparer », et décider avec cette liste-là.

## 3. Selftest (A)

**Correction.** Remplacer les noms techniques par `MES (g MS/m³)`, `Boue au fond (g MS/m²)` et
`H2S libre (mg S/L)` (encodés en UTF-8) dans l'assertion de `_selftest`.

## 4. Nettoyage (D et imports)

- Retirer le bandeau « Réglages modifiés… non enregistrés » de la barre latérale : il ne peut
  plus s'afficher (le lancement est bloqué avant). Garder `params_origin` (encore lu ailleurs ?
  à vérifier avant de retirer).
- Retirer l'import local de `journal_eco` dans `_audit` (déjà importé en haut) et regrouper
  `import html`.
- Onglet Import de Saisie terrain : afficher « Ferme · Bassin (identifiant) » dans la liste,
  comme les autres pages.

## 5. Guide (`bftsim3/GUIDE.md`)

- Repères terrain : ajouter le seuil de colmatage 600 mg/L tracé sur la courbe MES (550 reste
  le repère de purge).
- CO₂ : préciser que 20 mg CO₂/L ≈ 5,5 g C/m³, l'unité de la courbe « CO₂ dissous ».
- Simulation : décrire Mes aliments (tranches de poids), Mes prix et la monnaie, les prix
  d'exemple, la fenêtre de vérification, le bandeau « Calé / Non calé » et le choix de la
  fiche calée.
- Actions : « Calculer sans le pilote ».
- Résultats enregistrés : statut « actuel / ancien ».
- Saisie terrain : rappels et urgences du jour venus du plan de ferme.

## 6. Opérateur et fermes (3C) — décision à prendre

Aujourd'hui, Saisie terrain et Mesures listent tous les bassins, de toutes les fermes. Si un
même serveur sert plusieurs fermes, un opérateur voit les mesures des autres. Choix possibles :
rattacher chaque compte opérateur à une ferme, ou laisser tel quel (un serveur par ferme).

## Laissés tels quels

- **E** : la réponse de l'éleveur reste affichée en entier ; seul le badge disparaît, comme un
  e-mail ouvert.
- **F** : l'onglet Import est le dernier bloc de la fonction, le `return` ne saute rien ;
  `st.stop()` serait pire (il arrête toute la page).
- **3B** : `left = right = st.container()` fonctionne ; à renommer lors d'un futur découpage du
  fichier en modules.

## Vérification (après accord)

`python -m bftsim3.dashboard_advanced --selftest`, `pytest -q tests`, puis un passage dans le
navigateur sur Simulation, Comparer et Saisie terrain.
