# Plan de correction — revue de `dashboard_advanced.py` et `GUIDE.md`

Source : revue externe du tableau de bord, vérifiée ligne par ligne dans le code le 24/12/2026.
Règle de travail : une correction à la fois, un commit par correction. **Aucune simulation et
aucun test lancés sans l'accord de l'utilisateur.** Aucun chiffre du modèle ne change.

| N° | Correction | Remarque de la revue | Gravité | État |
|---|---|---|---|---|
| 1 | Empreinte du cache : inclure le code de `_simulate` et de ses aides | B | Haute | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| 1 bis | Statut « actuel / ancien » des résultats : même angle mort que le cache | B | Moyenne | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| 2 | Comparaison : une variante retirée n’est plus enregistrée comme scénario | C | Moyenne | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| 3 | `--selftest` : titres français du CSV | A | Moyenne | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| 4 | Nettoyage : message mort `modified`, imports en double, liste de l'onglet Import | D, 3D | Faible | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| 5 | `GUIDE.md` : fonctions manquantes, seuil de colmatage, unité du CO₂ | 4 | Faible | fait |
| 6 | Cloisonnement : l'administrateur voit tout ; chercheur et opérateur, leurs fermes et leur travail | 3C | Haute (plusieurs fermes sur un serveur) | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| R1 | Expérience jumelle bloquée pour un compte sans ferme | 2e revue B | Moyenne | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| R2 | Stratégie nationale (admin) : une case vide n'écrit plus « nan » | 2e revue C | Faible | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| R3 | Comparer, Sensibilité, Optimisation, Calage : prix d'aliment du scénario, plus 1,15 en dur | 2e revue D | Faible | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| R4 | « Voir le résultat » d'un plan : ouvre Suivi des bassins sur le bon bassin | 2e revue E (`fer_voir`) | Faible | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| R5 | Réponses de l'éleveur : bouton « Marquer les réponses comme lues » | E | Très faible | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| R6 | Onglet Import dans sa propre fonction `_import_fichier` | F | Très faible | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| R7 | `left = right` et `c1 = c2` remplacés par un seul nom `zone` | 3B | Très faible | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| R8 | Repères CO₂ et PO₄ tracés sur les courbes Eau & azote | 2e revue, guide | Faible | fait, testé (PC Windows, 196 tests passés, 24 déc. 2026) |
| J1 | File de calculs : un calcul fini pendant l'annulation reste « Terminé » | revue `jobs.py` 1.3 | Faible | fait, testé (PC Windows, 200 tests passés, 24 déc. 2026) |
| J2 | File de calculs : la sortie d'erreur d'un processus mort est gardée (4 000 derniers octets) | revue `jobs.py` 1.5 | Moyenne | fait, testé (PC Windows, 200 tests passés, 24 déc. 2026) |
| J3 | Résultats enregistrés : `charger()` lit tout en une seule requête | revue `resultats.py` 2.1 | Faible | fait, testé (PC Windows, 200 tests passés, 24 déc. 2026) |
| J4 | Résultats enregistrés : une colonne de texte reste relisible | revue `resultats.py` 2.3 | Très faible (aucune aujourd'hui) | fait, testé (PC Windows, 200 tests passés, 24 déc. 2026) |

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

## 6. Cloisonnement par ferme et par auteur (3C) — décision du 24/12/2026

Décision : plusieurs fermes tournent sur un même serveur. **L'administrateur voit tout ; un
chercheur ou un opérateur ne voit que son travail.**

- Nouvelles tables (`ferme.py`) : `utilisateurs_fermes` (compte → fermes) et
  `bassins_terrain_ferme` (bassin saisi dans le tableau de bord → ferme). Droit
  `toutes_fermes` réservé à l'administrateur (`store.DROITS`).
- Bassins : Saisie terrain (jour, import CSV, sonde), Mesures, Calage, demandes de recalage et
  Suivi des bassins ne listent que les bassins des fermes du compte. Toute écriture dans un
  bassin hors de ses fermes est refusée ; un nouveau bassin est rangé dans la ferme du compte
  (choix de la ferme s'il en a plusieurs) ; un nom en `F<n>-…` (réservé à l'app) est refusé.
- Travail : Résultats enregistrés et relevés de sonde comparés à une simulation : les siens
  seulement. Fiches de calage : les siennes (les fiches validées restent proposées dans la page
  Simulation). Un résultat identique est gardé une fois **par auteur** (l'auteur entre dans
  l'empreinte du résultat).
- Administration → Comptes et rôles : fermes de chaque compte, rattachement des bassins sans
  ferme.
- Mode local (aucune connexion configurée) : pas de cloisonnement.
- Déjà cloisonnés avant : app mobile (par ferme), calculs longs, journal économique.

**À tester** : un chercheur et un opérateur de deux fermes différentes, un compte sans ferme,
un import CSV qui vise un bassin d'une autre ferme.

## Deuxième revue (24/12/2026) : corrections R1 à R8

Vérifiée dans le code avant correction. Les remarques sur `GUIDE.md` (cloisonnement, fonctions
manquantes) portaient sur une ancienne version : déjà corrigées par les points 5 et 6.

- **R1.** Un chercheur sans ferme créait un bassin jumeau rangé nulle part, donc invisible pour
  lui. Le bouton est grisé avec le même message que la Saisie terrain.
- **R2.** `_texte()` lit les cases de texte des tableaux Sources, Feuille de route, Intrants et
  Autres investissements : vide pour une case vide ou `NaN`. Une ligne vide est ignorée.
- **R3.** `_params_compares` calcule le catalogue d'aliments scénario par scénario, avec le prix
  du scénario (ou celui du compte), comme la page Simulation.
- **R4.** Le bouton écrivait `fer_voir`, jamais lu. Il ouvre maintenant Suivi des bassins avec
  le bassin du plan (`ferme.bassin_du_calcul`).
- **R5.** Ouvrir un bassin ne marque plus les réponses comme lues : un bouton le fait.
- **R6.** Le contenu de l'onglet Import est dans `_import_fichier` : ses `return` ne quittent que
  cette fonction, un bloc ajouté après l'onglet ne sera plus sauté.
- **R7.** Renommage seulement, rien ne change à l'écran.
- **R4 bis (3e relecture).** Les pages cibles de « Voir le résultat » étaient dans un dict global
  au module, partagé par toutes les sessions du serveur, et la cible « plan » n'était remplie que
  pour l'administrateur. Elles sont maintenant refaites à chaque passage, selon les droits du
  compte, et gardées dans la session (`_pages_cibles()`). Au passage : `cat` (qui masquait le
  module `catalogue as cat`) renommé `cat_al`, variable inutilisée `catalogue` retirée (ruff propre).
- **R8.** CO₂ : 20 mg CO₂/L × 12/44 ≈ 5,5 g C/m³. PO₄ : 0,05 mg P/L (= g P/m³). Les deux valeurs
  viennent de `PilotConfig` (mêmes seuils que les alertes).

## Vérification (après accord)

`python -m bftsim3.dashboard_advanced --selftest`, `pytest -q tests`, puis un passage dans le
navigateur sur Simulation, Comparer et Saisie terrain ; pour R1 à R8 : Calage (jumeau, compte
sans ferme), Stratégie nationale (ligne vide), Calculs → « Voir le résultat » d'un plan, Suivi des
bassins (bouton « lues »), Saisie terrain → Import, courbes Eau & azote.
