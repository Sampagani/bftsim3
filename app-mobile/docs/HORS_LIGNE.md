# Hors ligne (étape 5 : F01–F08, B06, B08)

Le réseau des fermes coupe souvent. Deux mécanismes, séparés :

| | Lecture (ce que le serveur envoie) | Saisie (ce que l'éleveur écrit) |
|---|---|---|
| Outil | TanStack Query v5 + cache persistant | Journal local en ajout seul |
| Fichier | `src/requetes.ts`, `src/lecture.ts` (`useLecture`) | `src/lib/journal.ts`, `src/depotJournal(.web).ts`, `src/session.tsx` |
| Stockage | AsyncStorage, clé `bftsim.requetes`, gardé 1 semaine | Téléphone : SQLite `journal.db` (WAL). Web : AsyncStorage `bftsim.journal` |
| Hors ligne | l'écran garde ses dernières données (`ancien` = vrai) | l'entrée reste « en attente », le bandeau la compte |

## Lecture

- `useLecture<T>(chemin, { refetchInterval, actif })` → `{ donnees, ancien, erreur, chargement, enRafraichissement, rafraichir }`.
- Clé : `['api', serveur, chemin]` (jamais le code d'accès). `viderRequetes()` à la déconnexion.
- `networkMode: 'offlineFirst'` : un essai est toujours fait, même si le téléphone se croit hors ligne.
- Nouvel essai seulement pour `HorsLigne` (2 fois) ; une erreur 4xx s'affiche tout de suite.
- `onlineManager` suit `ecouterReseau` (`src/reseau.ts`) ; `focusManager` suit AppState (pas en web).
- B08 : le plan en calcul est relu par `refetchInterval` (5 s), plus de `setTimeout` de relecture.
  Restent deux minuteurs d'interface, qui ne relisent rien : le compte à rebours du SMS (`completer.tsx`) et les toasts.
- Après une saisie envoyée ou un bassin créé : `relireBassin(serveur, id)`.

## Journal des saisies

- Une entrée = `{ uuid, type: 'mesures' | 'annulation' | 'tache' | 'bilan' | 'message', bassin, jour, corps, cree_le, envoye_le, refus }`.
  L'uuid est créé sur le téléphone (`expo-crypto`).
- **Ajout seul** (F04) : rien n'est modifié ni effacé, sauf `envoye_le` / `refus` (marquage). Annuler = ajouter
  une entrée `annulation` qui vise l'uuid. Par (bassin, jour), seule la dernière saisie non annulée compte.
- Saisir : `ajouterSaisie(bassin, jour, corps)` → `'envoyee' | 'attente' | { refus }`.
- Étape 9 : `agirTache` (fait, défait, plus tard, annulée avec motif, quantité réelle, nom de qui l'a faite),
  `ajouterBilan` (bilan du soir) et `repondreMessage` (réponse au conseiller) ajoutent une entrée `tache`,
  `bilan` ou `message`. Pour une tâche, la dernière action l'emporte (`suitesTaches`). Ces entrées partent par
  `POST /api/journal` (idempotent par uuid) ; les mesures gardent `PUT /bassins/{b}/jour/{j}`.
- Lots (F11, étape 11) : les entrées `tache`, `bilan`, `message` qui se suivent partent ensemble, 50 au plus par
  `POST /api/journal` (`TAILLE_LOT`, le serveur en accepte 200). Une mesure coupe le lot et part seule, pour garder
  l'ordre. Un lot coupé (réseau, 401/403/5xx) n'est pas marqué : l'envoi suivant reprend à ce lot ; les lots déjà
  acceptés ne repartent pas. Un refus par uuid ne bloque que son entrée ; un 422 du lot entier marque chaque entrée.
- Dépôt web (AsyncStorage) : lire-tout / réécrire-tout, donc les opérations passent en file l'une après
  l'autre ; une entrée ajoutée pendant un envoi déclenche un tour de plus juste après.
- Photos du bilan (L02, L03) : compressées sur le téléphone (≤ 300 ko), mises dans une file à part
  (`bftsim.photos`) et envoyées vers Supabase Storage (`fermes/<ferme_id>/bilans/…`) après chaque envoi du
  journal, compte Google seulement. Un échec reste dans la file (essais + 1) ; un doublon compte comme envoyé.
- Brouillon du bilan (L04) : `bftsim.brouillon.bilan.<bassin>.<jour>`, effacé après l'envoi.
- Envoi (F06) : au retour du réseau, au retour au premier plan, à l'ouverture de la session, avec le bouton
  « Envoyer maintenant », et chaque minute tant qu'une saisie attend. Dans l'ordre, arrêt à la première coupure.
  - Coupure, 401, 403, 5xx → on réessaiera ;
  - autre erreur (422…) → refus gardé avec le motif du serveur (F07).
- En-tête `Idempotency-Key: <uuid>` à chaque envoi, pour que le serveur ignore un doublon (R05, côté serveur à faire).
  Le serveur l'autorise dans CORS (`bftsim3/api.py`).
- Déconnexion : le journal n'est pas effacé, une annulation est ajoutée pour chaque entrée non envoyée.

## Bandeau (F07, F08)

`src/ui/bandeauJournal.tsx`, affiché par `Ecran` dès qu'une session existe :

- hors ligne : « Hors ligne : N saisie(s) attend(ent) le réseau. » ;
- en ligne avec attente : « N saisie(s) pas encore envoyée(s). », « Voir » et « Envoyer » ;
- « Voir » (F12) ouvre « Données en attente » (`src/app/attente.tsx`) : chaque saisie non acceptée, par bassin,
  dans l'ordre d'envoi, les refusées avec motif, « Corriger » et « Abandonner », le bouton d'envoi et l'heure du
  dernier envoi réussi. Absent sur cet écran lui-même ;
- refus (3 au plus, puis un résumé) : « Saisie refusée · Bassin, jour J », le motif, « Corriger » (ouvre le bassin
  au bon jour) et « Abandonner » (annulation).

## Plan gardé et journée sans réseau (F09, F10, étape 11)

- `GET /bassins/{b}/plan` renvoie le plan figé avec `contenu.protocole` (`ferme.protocole`) : les clés à mesurer
  chaque jour, une fiche par mesure, les deux textes des jours de rappel du probiotique. Quelques ko de plus.
- `src/planGarde.ts` garde le dernier plan **prêt** de chaque bassin : table `plans` de `journal.db` (migration 2) ;
  web : `bftsim.plan.<bassin>`. Il redemande avec `?depuis_version=v` à l'ouverture puis toutes les heures : le
  serveur répond 304 tant que rien n'a changé (rien n'est téléchargé). Sans réseau, le plan gardé est rendu. Il ne
  passe pas par le cache des requêtes (`meta.garder = false`). Changer de ferme vide les plans gardés.
- `journeeLocale` (`src/lib/planLocal.ts`) construit la journée comme `ferme.journee` : consignes, prélèvements,
  tâches, valeurs prévues, rappel du probiotique, alertes et conduite à tenir. `useMaJournee` s'en sert quand la
  journée d'aujourd'hui n'est pas dans le cache (nouveau jour sans réseau) ; l'écran le dit (« construite sur le
  téléphone à partir du plan gardé »). Saisies prises en compte : celles du journal de ce téléphone ; la chute du floc
  n'y est vue que si les mesures des 7 jours sont sur le téléphone.
- Test : `python app-mobile/outils/cas_journee.py` → `tests/cas_journee.json` (10 jours, dont alertes, chute du floc
  et hors cycle, lus par l'API) ; `planLocal.test.ts` refait chaque journée et la compare.

## Migrations

- SQLite : `MIGRATIONS` dans `src/lib/journal.ts`, numérotées par `PRAGMA user_version`, chacune dans une transaction.
  On ajoute une migration à la fin, on n'en modifie jamais une ancienne.
- Clés AsyncStorage (B06) : `CLES` et `VERSION_STOCKAGE` dans `src/lib/cles.ts`, étapes dans `etapesStockage`.
  La version 2 reprend l'ancienne file `bftsim.file` dans le journal (F05 : uuids stables, rejouable sans doublon),
  puis efface la file et l'ancien cache `bftsim.cache.*`.
- Le cache des requêtes porte `buster = VERSION_STOCKAGE` : changer la version l'invalide.

## Web et téléphone

- `expo-sqlite` en web demande des en-têtes COOP/COEP, qui gêneraient la fenêtre Google et la carte. En web, le journal
  est donc un JSON dans AsyncStorage (`depotTexte`), avec la même logique et les mêmes tests.
- NetInfo web écoute `navigator.connection` quand il existe et rate alors le passage hors ligne. `src/reseau.web.ts`
  suit `navigator.onLine`.

## Tests et vérifications

- `src/__tests__/journal.test.ts` : migrations SQLite réelles (`node:sqlite`), ajout seul, 3 hors ligne → 0, refus 422,
  reprise de l'ancienne file, migration interrompue rejouée.
- `src/__tests__/bandeauJournal.test.tsx` : nombres dans les deux états, refus avec ses actions.
- Captures `docs/captures/etape-5/20…24` : saisie hors ligne, retour du réseau, refus, liste lue dans le cache sans serveur.
- Étape 11 : `journal.test.ts` (120 entrées → 3 lots, coupure au 2ᵉ puis reprise ; une mesure coupe le lot),
  `planLocal.test.ts` (journée locale = serveur, dépôt des plans en vrai SQLite et en texte), `historique.test.ts`
  (données en attente), `tests/test_ferme.py::test_protocole_redonne_les_prelevements`. Captures
  `docs/captures/etape-11` (60 journée construite sans réseau, 61 bandeau « Voir », 62–63 données en attente).
- **Pas vérifié sur téléphone** : SQLite natif, mode avion réel, retour au premier plan (AppState), NetInfo Android.

## Rappels et alertes sans réseau (étape 10)

- Les rappels du jour sont calculés dans le téléphone (`src/lib/rappels.ts`) à partir de la dernière
  journée connue (cache) et du journal local : une tâche cochée hors ligne annule son rappel.
- Les notifications sont planifiées dans le téléphone (expo-notifications) : elles sonnent sans réseau.
- Seuils d'alerte : ceux du serveur (`/reperes`) ; sans réseau ni cache, la copie de secours datée
  `src/lib/reperesSecours.json` (régénérée par `python app-mobile/outils/cas_alertes.py`).
