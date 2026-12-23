# PLAN — l'app BFTSim complète, étape par étape

Fixé le 22/12/2026. C'est le fichier à suivre. Il s'appuie sur `CLAUDE.md`, `AGENTS.md`,
`POINT_D_ANCRAGE.md`, `TACHES_200.md` (A–W + volet chercheur X) et `prompts/01–15`.

## But

Une seule app Expo (Android, iPhone, web) pour deux publics, branchée sur le moteur `bftsim3` :

- **L'éleveur** : sa journée (tâches, mesures, alertes, bilan du soir), ses bassins, son plan,
  hors ligne, en français simple (app en français seulement, décision du 23/12/2026).
- **Le chercheur** : projets, données anonymisées des fermes qui l'acceptent, simulations et
  comparaisons de scénarios, calage du modèle sur le terrain, essais contrôlés, exports.

Le calcul reste sur le serveur `bftsim3` (FastAPI). Supabase porte les comptes, les rôles, les
fermes, les consentements, les projets de recherche et les photos.

## Point de départ

L'app actuelle (9 écrans, `tsc` et lint verts) n'est pas jetée : on la **reprend étape par étape**.
Chaque étape réécrit ce qui doit l'être (découpage, typage, hors ligne) et ajoute ce qui manque.
Ce qui marche et qui est déjà conforme est gardé.

## Règle de chaque étape (toujours la même)

1. **Lire** : ce plan, `progress.txt`, le prompt et les tâches de l'étape, puis les fichiers touchés en entier.
2. **Aperçu** : construire d'abord les écrans avec des données d'exemple (route `dev/`), les
   capturer en version web au format 360 × 800, en clair et en sombre (1280 × 800 pour les écrans chercheur).
3. **Contrôle visuel** : regarder chaque capture (texte coupé, contraste, alignement).
   On corrige avant d'aller plus loin.
4. **Brancher** : vraies données (serveur `bftsim3` local avec une ferme d'exemple, Supabase).
5. **Vérifier** : `npx tsc --noEmit`, `EXPO_OFFLINE=1 npx expo lint`, `npm test`, le pytest du
   module serveur touché, nouvelles captures.
6. **Publier** : commit puis push sur `main` **seulement quand le résultat est sûr visuellement**.
   Le message du commit liste les tâches faites. Les captures vont dans `docs/captures/<étape>/`.
7. **Noter** : `progress.txt` (tâches faites, ce qui reste à confirmer sur téléphone), cases de `TACHES_200.md`.

Ce qui n'est vérifiable que sur téléphone (carte, caméra, notifications, SecureStore, SQLite natif,
clavier, retour Android) est noté « à confirmer sur téléphone ». L'utilisateur le confirme avec
`npx expo start` sur son appareil.

## Supabase

Le projet Supabase est sur un autre compte que le connecteur de Claude. Chaque changement de base
est donc un **nouveau fichier** `supabase/migrations/AAAAMMJJhhmmss_<sujet>.sql`, relu ligne par
ligne, que l'utilisateur applique lui-même (SQL Editor). Jamais de clé secrète dans le chat ni dans le code.

Tables prévues, en plus de `profils`, `fermes` et `membres` :

| Table | Rôle | Étape |
|-------|------|-------|
| `profils.role` | éleveur, technicien, chercheur, admin | 3 |
| `consentements` | une ferme accepte (ou non) de partager ses données, par projet, révocable | 12 |
| `projets`, `projet_membres`, `projet_fermes` | projets de recherche et qui y participe | 12 |
| `notes_terrain` | notes et photos du chercheur, liées à un bassin ou un projet | 13 |
| `journal_acces_donnees` | qui a consulté ou exporté quelles données | 12 |

Chaque table a ses politiques RLS et un test SQL de lecture interdite.

## Les étapes

| # | Étape | Prompts | Tâches | Ce qu'on voit à la fin |
|---|-------|---------|--------|------------------------|
| 0 | Banc de vérification visuelle | — | A01, A04, A05, A09, B05 | captures « avant » des 9 écrans actuels |
| 1 | Style et composants Marée | 01, 02, 03 | A02, A03, B03, C01–C08 | catalogue des composants en clair et en sombre |
| 2 | Données typées et logique pure | 06 | B01, E01–E06 | même rendu ; plus aucun `any` ; tests verts |
| 3 | Comptes et rôles (éleveur, chercheur) | 04, 05 | D01–D11, B04, S01–S03, X01 | connexion, choix du pays, rôle affiché, suppression du compte |
| 4 | Navigation par rôle | 09 | G01–G06 | onglets éleveur : Ma journée, Bassins, Outils, Profil ; onglets chercheur : Projets, Données, Simulations, Profil |
| 5 | Hors ligne | 08 | F01–F08, B06, B08 | bandeau « en attente » juste ; mode avion sans perte |
| 6 | Ma journée | 10 | H01–H08 | tâches du jour de tous les bassins, urgences en tête |
| 7 | Bassins et plan | 07, 11 | I01–I12, B02 | badge calé/non calé, résultat prévu, courbes avec seuils |
| 8 | Serveur : plan enrichi et API | 14 | R01–R09 | routes testées ; types TS régénérés |
| 9 | Tâches du jour et bilan du soir | 12 | J01–J12, L01–L06 | Fait / Plus tard / Annuler ; bilan avec photo |
| 10 | Alertes et rappels | 13 | K01–K10 | alerte dès la saisie ; rappels planifiés |
| 11 | Synchro complète | 15 | F09–F12 | plan versionné sur le téléphone ; envoi par lots |
| 12 | Chercheur 1 : projets, consentements, données | — | X02–X07, X19 | projet créé, fermes consentantes, export CSV |
| 13 | Chercheur 2 : simulations, calage, essais | — | X08–X18, X20 | scénario lancé, comparé, recalage, essai témoin/traité |
| 14 | Outils et académie | 15 | M01–M06, N01–N08 | calculatrices = Python ; mission 1 jouable |
| 15 | Accessibilité, performance | — | P, Q (O abandonné : français seulement) | TalkBack ; démarrage mesuré |
| 16 | Qualité, publication, terrain | — | T, U, V, W, R10–R14, S04–S06, A06–A08, A10, B07, B09, B10, D12, E07–E10 | CI verte ; premier essai sur téléphone ; ferme pilote |

L'ordre suit les dépendances : le style et les types avant les écrans, le hors ligne avant les
tâches, l'API serveur (étape 8) avant les tâches (9) et la synchro (11), les rôles (3) avant le volet chercheur (12–13).

## Côté chercheur : ce qui vient de `bftsim3`

| Besoin | Module serveur existant | Nouvelle route (étape) |
|--------|-------------------------|------------------------|
| Lancer une simulation | `scenario.py`, `engine.py`, `jobs.py` | `POST /api/recherche/simulations` (13) |
| Scénarios d'exemple | `scenarios_exemples.py` | `GET /api/recherche/scenarios` (13) |
| Comparer des scénarios | `comparaison.py`, `resultats.py` | `GET /api/recherche/comparaison` (13) |
| Caler sur le terrain | `calage.py`, `calib.py`, `terrain.py` | `POST /api/recherche/calage` (13) |
| Données capteurs | `sondes.py` | `GET /api/recherche/sondes` (13) |
| Économie, stratégie, systèmes | `economics.py`, `strategie.py`, `systemes.py` | `GET /api/recherche/strategie` (13) |
| Données des fermes | `ferme.py`, `terrain.py`, `suivi.py` | `GET /api/recherche/donnees` anonymisées (12) |

Les écrans chercheur sont pensés pour la tablette et le web large (deux colonnes), avec les
graphiques toujours empilés, jamais côte à côte.

## Ce qui reste ouvert (à trancher par l'utilisateur)

1. Identifiant définitif de l'app (`fr.bftsim.eleveur` est provisoire).
2. Fournisseur SMS de production (Algérie, Tunisie).
3. Le serveur `bftsim3` en ligne : où et avec quelle adresse (nécessaire pour un vrai téléphone).
4. Règles de partage des données : ce qu'un chercheur voit d'une ferme (anonymisation, précision de la position).
5. Ordre entre le volet chercheur (12–13) et l'académie (14) si le temps manque.
