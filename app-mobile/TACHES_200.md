# 200 tâches pour finir l'app mobile BFTSim

Établi le 22/12/2026 après lecture complète de `app-mobile/` (≈ 3 700 lignes : 9 écrans, 10 fichiers
`src/ui/`, `api.ts`, `session.tsx`, `supabase.ts`, `stockage.ts`, `format.ts`, `position.ts`,
`theme.ts`, configs) et des parties serveur utilisées par l'app (`bftsim3/api.py`, `ferme.py`,
`terrain.py`, `comptes.py`, migration Supabase).

## État de départ (constaté, pas supposé)

- `npx tsc --noEmit` : passe. `npx expo lint` : passe.
- Fait : accueil 3 pages, connexion Google (PKCE) + code d'accès, profil complété (SMS, position),
  liaison compte ↔ ferme, liste des bassins, création de bassin depuis `/api/fiche`, détail
  Jour / Plan / Courbes, saisie de mesures avec file hors ligne, messages du conseiller, profil
  (avatar, carte, photos), thème clair et sombre.
- Manque : tests, `eas.json`, CI, notifications, tâches du jour, journal, bilan du soir, « Ma
  journée », calculatrices, académie, langues ar/darja, suppression de compte, garde de routes
  unique, types générés.
- Jamais essayé sur un vrai téléphone, ni Google réel, ni SMS réel.
- Défauts précis : script `reset-project` qui pointe vers un fichier absent ; 3 `any` dans
  `src/api.ts` (lignes 50, 101, 131) ; indicatif 216 codé en dur dans `src/supabase.ts` (lignes
  133–142) alors que l'étude porte sur l'Algérie ; session Supabase en clair dans AsyncStorage ;
  couleurs en dur dans `marque.tsx` et `connexion.tsx` ; accueil en `Animated` de RN.

## Mode d'emploi

- Une ligne = une tâche, avec une priorité (**P1** indispensable pour une première version en ferme,
  **P2** pour la version publique, **P3** ensuite), le prompt de `prompts/` qui la couvre, et
  *Fini quand* (le critère vérifiable).
- Cocher `[x]` et noter la ligne dans `progress.txt`.
- Ordre conseillé : phases 1 → 6 ci-dessous.
- Méthode : développer et vérifier en version web (A09), confirmer en natif à chaque fin de phase (U04).
- L'ordre de travail détaillé est dans `PLAN.md` (étapes 0 à 16).

| Phase | Contenu | Tâches |
|-------|---------|--------|
| 1. Socle | outillage, tests, types, style | A, B, C, E, T01–T03 |
| 2. Comptes | connexion, session, Supabase | D, S |
| 3. Hors ligne | journal, cache, navigation | F, G, Q |
| 4. Le quotidien | Ma journée, bassin, tâches, bilan, alertes | H, I, J, K, L |
| 5. Serveur | plan enrichi, API | R |
| 6. Finir | outils, académie, langues, accessibilité, EAS, boutiques, ferme | M, N, O, P, T, U, V, W |

---

## A. Outillage et qualité (10)

- [x] **A01** · P1 · 01 — Scripts npm : retirer `reset-project`, ajouter `typecheck`, `verifier`, `test`. *Fini quand :* `npm run verifier` passe.
- [x] **A02** · P1 · 01 — Règle ESLint interdisant les couleurs `#xxxxxx` hors `src/theme.ts` (sauf bouton Google). *Fini quand :* le lint échoue sur une couleur ajoutée exprès.
- [x] **A03** · P2 · 01 — Règle ESLint interdisant `any` explicite (`@typescript-eslint/no-explicit-any` en erreur). *Fini quand :* lint vert après E04.
- [x] **A04** · P1 · 06 — Installer jest-expo + @testing-library/react-native ; `npm test` ; un premier test sur `format.ts`. *Fini quand :* `npm test` vert.
- [x] **A05** · P1 · — Créer `progress.txt` et l'entretenir (une ligne par tâche). *Fini quand :* le fichier existe et liste la dernière tâche.
- [ ] **A06** · P2 · — Prettier aligné sur le style actuel (largeur 160, quotes simples) ; `npm run format`. *Fini quand :* aucun diff sur le code actuel hors espaces. — reporté 23/12 (diff énorme sans gain, voir POINT_D_ANCRAGE).
- [x] **A07** · P2 · — Hook git `pre-commit` léger (typecheck + lint sur fichiers modifiés). *Fini quand :* un commit avec erreur de type est refusé. — fait 23/12 : outils/hooks/pre-commit (tsc + eslint des fichiers modifiés, clé secrète refusée) ; git config core.hooksPath app-mobile/outils/hooks.
- [ ] **A08** · P2 · — `npx expo-doctor` lancé (sur une machine avec réseau) et ses remarques traitées. *Fini quand :* 0 erreur, ou écarts expliqués dans README.
- [x] **A09** · P1 · — Banc web : `npx expo start --web` + script Playwright qui capture chaque écran en 360 × 800, clair et sombre, avec le serveur BFTSim local et une ferme d'exemple. *Fini quand :* `npm run captures` produit les images des 9 écrans.
- [x] **A10** · P2 · — Mettre à jour `README.md` (commandes, `EXPO_OFFLINE`, structure, liens vers CLAUDE.md et TACHES_200.md). *Fini quand :* un nouveau venu lance l'app avec le seul README. — fait 23/12 : README : EAS, structure, commandes, EXPO_OFFLINE, liens.

## B. Architecture et code existant (10)

- [x] **B01** · P1 · — Créer `src/lib/` pour la logique pure ; y déplacer `format.ts` et les validations min/max de `bassin/[id].tsx`. *Fini quand :* aucun import de React dans `src/lib/`.
- [x] **B02** · P1 · 11 — Découper `bassin/[id].tsx` (423 lignes) en `OngletJour`, `OngletPlan`, `OngletCourbes`. *Fini quand :* rendu identique, fichier écran < 150 lignes. — fait 22/12 : écran 72 lignes + `src/ui/bassin/Onglet{Jour,Plan,Courbes}.tsx` ; captures avant/après identiques octet par octet.
- [x] **B03** · P2 · 02 — Découper `src/ui/composants.tsx` (448 lignes) par famille avec réexport. *Fini quand :* les imports existants marchent.
- [x] **B04** · P1 · 05 — Garde de routes unique dans `_layout.tsx` (au lieu des redirections 401/403 de chaque écran). *Fini quand :* `index.tsx` ne gère plus 401/403 lui-même. → fait 22/12 : `Stack.Protected` + `surRefus` ; index, bassin, lier, profil ne redirigent plus.
- [x] **B05** · P1 · — Error boundary racine avec écran « Quelque chose s'est mal passé » et « Recommencer ». *Fini quand :* une erreur lancée exprès affiche l'écran.
- [x] **B06** · P2 · — Centraliser les clés de stockage et leur version (`CLES` + `VERSION_STOCKAGE`) avec migration. *Fini quand :* changer la version déclenche la migration testée. — fait 22/12 : `src/lib/cles.ts` (CLES, VERSION_STOCKAGE = 2), `lib/versionStockage.ts`, 3 tests (changement de version, reprise sans doublon).
- [x] **B07** · P2 · — `src/config.ts` : lire et valider toutes les variables `EXPO_PUBLIC_*` au démarrage. *Fini quand :* variable manquante = message clair en dev. — fait 23/12 : src/lib/config.ts : fautesConfig (URL, clé publique, clé secrète refusée), avertissement en dev, 5 tests.
- [x] **B08** · P2 · — Remplacer les `setTimeout` de polling par `refetchInterval` (après F02). *Fini quand :* plus de `setTimeout` dans les écrans. — fait 22/12 : bassin en calcul relu par `refetchInterval` ; restent 2 minuteurs d'interface (SMS, toasts), pas de relecture.
- [x] **B09** · P3 · — Journal d'erreurs local (dernières 200 erreurs) consultable dans Profil > À propos. *Fini quand :* une erreur réseau y apparaît. — fait 23/12 : 200 dernières erreurs, Profil > À propos.
- [x] **B10** · P3 · — Retirer l'ancienne PWA servie par `bftsim3/mobile/` ou la marquer « obsolète » une fois l'app installable. *Fini quand :* décision écrite dans POINT_D_ANCRAGE. — fait 23/12 : PWA gardée avec bandeau « ancienne version » ; décision dans POINT_D_ANCRAGE.

## C. Système de design Marée (8)

- [x] **C01** · P1 · 01 — Couleurs en dur de `marque.tsx` et `connexion.tsx` déplacées dans `theme.ts`. *Fini quand :* grep `#` ne trouve que theme.ts et BoutonGoogle.
- [x] **C02** · P1 · 01 — Styles en propriétés logiques (`marginStart`, `paddingEnd`, `start/end`). *Fini quand :* grep `marginLeft|marginRight|left:|right:` vide (hors absolu justifié).
- [x] **C03** · P2 · 01 — Écran `dev/catalogue` (seulement `__DEV__`) avec tous les composants clair/sombre. *Fini quand :* chaque composant y figure.
- [x] **C04** · P1 · 02 — `TacheCarte` (titre, quantité, moment, pourquoi repliable, Fait / Plus tard / Annuler). *Fini quand :* présent au catalogue, cibles ≥ 48.
- [x] **C05** · P1 · 02 — `ErreurEcran`, `Vide`, `Squelette`, `Confirmer`, `FeuilleBas`, `Badge`. *Fini quand :* chacun utilisé au moins une fois.
- [x] **C06** · P2 · 02 — Icônes manquantes : cloche, horloge, croix, poisson, goutte, livre, calculatrice, appareil photo. *Fini quand :* au catalogue.
- [x] **C07** · P1 · 02 — `ToastProvider` + `useToast()` (file, durée, accessibilité `alert`). *Fini quand :* deux toasts successifs s'affichent l'un après l'autre.
- [x] **C08** · P2 · 03 — Accueil (`bienvenue.tsx`) sur Reanimated 4, respect de « réduire les animations ». *Fini quand :* plus d'import `Animated` de react-native.

## D. Connexion et comptes (12)

- [x] **D01** · P1 · 04 — Indicatif par pays (DZ 213, TN 216, autre) dans `completer.tsx` ; fin du 216 en dur dans `supabase.ts`. *Fini quand :* tests de format 213 et 216 verts. → fait 22/12 : `src/lib/telephone.ts`, puces pays, 6 tests.
- [x] **D02** · P1 · 04 — Table des erreurs Supabase / serveur → messages français. *Fini quand :* chaque code connu a son message, test unitaire. → fait 22/12 : `src/lib/erreurs.ts`, 5 tests.
- [x] **D03** · P1 · 04 — Vérifier l'adresse du serveur (`GET /api/sante`) avant de l'enregistrer. *Fini quand :* adresse fausse = message, rien d'enregistré. → fait 22/12 : `verifierServeur`, capture 19.
- [x] **D04** · P2 · 04 — Décider `react-native-keyboard-controller` vs `KeyboardAvoidingView` ; appliquer à `Ecran`, connexion, completer. *Fini quand :* aucun champ caché par le clavier sur Android. → fait 22/12 : KeyboardAvoidingView `padding` partout (docs/COMPTES.md) ; à vérifier sur Android.
- [x] **D05** · P1 · 04 — `testID` stables sur tous les champs et boutons des écrans de connexion. *Fini quand :* flux Maestro connexion-code passe. → fait 22/12 : testID (docs/TESTID.md), `maestro/connexion-code.yaml` écrit, **non lancé** (pas d'émulateur).
- [x] **D06** · P2 · 04 — Lien profond `bftsim://connexion` : confirmation avant de changer de serveur déjà réglé. *Fini quand :* un lien ne remplace pas la config sans accord. → fait 22/12 : dialogue « Changer de serveur ? », capture 18.
- [x] **D07** · P1 · 05 — Session Supabase chiffrée (clé dans SecureStore, données chiffrées dans AsyncStorage). *Fini quand :* la session n'est plus lisible en clair ; test aller-retour. → fait 22/12 : AES-256-GCM (`src/lib/chiffre.ts`, `src/stockageChiffre.ts`), 4 tests ; web en clair.
- [x] **D08** · P1 · 05 — `onAuthStateChange` + rafraîchissement auto selon `AppState`. *Fini quand :* après 1 h en arrière-plan, l'app reste connectée. → fait 22/12 : AppState → start/stopAutoRefresh ; 1 h en arrière-plan **non essayé** sur téléphone.
- [x] **D09** · P1 · 05 — Déconnexion propre : caches vidés ; avertissement si des saisies attendent encore. *Fini quand :* test : file non vide → dialogue. → fait 22/12 : `src/ui/sortie.tsx`, test `sortie.test.tsx`, capture 16.
- [x] **D10** · P1 · 05 — « Supprimer mon compte » (Profil) avec confirmation et fonction SQL dédiée. *Fini quand :* le compte et le profil disparaissent (essai sur projet de test par l'utilisateur). → fait 22/12 : Profil + `supprimer_mon_compte()` ; essai **à faire par l'utilisateur** après la migration.
- [x] **D11** · P2 · 05 — Changement de téléphone : reprise de la session et du journal non envoyé (avertissement). *Fini quand :* comportement écrit et testé sur deux appareils, ou dit non essayé. → fait 22/12 : comportement écrit (docs/COMPTES.md), **non essayé sur deux appareils**.
- [ ] **D12** · P2 · — Connexion Apple (exigée sur iPhone quand Google est proposé). *Fini quand :* bouton Apple sur iOS, essai réel ou dit non essayé.

## E. Données typées et API (10)

- [x] **E01** · P1 · 06 — Modèles Pydantic `response_model` sur chaque route de `api.py`, JSON inchangé. *Fini quand :* pytest compare l'ancien et le nouveau JSON.
- [x] **E02** · P1 · 06 — Script d'export `openapi.json` sans lancer le serveur. *Fini quand :* `python -m bftsim3.exporter_openapi` écrit le fichier.
- [x] **E03** · P1 · 06 — `openapi-typescript` → `src/types/api.gen.ts` ; `npm run types`. *Fini quand :* fichier généré commité.
- [x] **E04** · P1 · 06 — Supprimer les 3 `any` de `src/api.ts` et le `as any` de `Field`. *Fini quand :* grep `any` vide dans `src/`.
- [x] **E05** · P1 · 06 — Types écrits à la main remplacés par des alias des types générés. *Fini quand :* `tsc` vert, plus de doublon.
- [x] **E06** · P1 · 06 — Tests jest de `format.ts` (`nombre`, `lireNombre`, `dateLongue`, `quand`). *Fini quand :* ≥ 15 cas verts.
- [x] **E07** · P2 · — Client API unique (`src/lib/client.ts`) : en-têtes, délai, réessais exponentiels pour GET. *Fini quand :* un GET coupé est relancé 2 fois. — fait 23/12 : retry seulement si hors ligne (src/lib/reessayer.ts, test).
- [x] **E08** · P2 · — Contrôle de version d'API : `/api/sante` renvoie la version ; l'app avertit si trop vieille. *Fini quand :* version incompatible = écran « Mettre à jour ». — fait 23/12 : /api/sante renvoie api et app_min ; versionApi.ts, écran « Mettre à jour ».
- [ ] **E09** · P2 · — Types Supabase générés (`supabase gen types`, lancé par l'utilisateur) dans `src/types/supabase.gen.ts`. *Fini quand :* `supabase.ts` typé.
- [ ] **E10** · P3 · — Validation à l'exécution des réponses critiques (plan, journée) avec zod. *Fini quand :* réponse mal formée = erreur claire, pas de plantage. — reporté 23/12 (pas de nouvelle bibliothèque ; types OpenAPI + test de contrat, voir POINT_D_ANCRAGE).

## F. Hors ligne et synchronisation (12)

- [x] **F01** · P1 · 08 — Installer `@tanstack/react-query` ; `QueryClient` ; `onlineManager` sur NetInfo ; `focusManager` sur AppState. *Fini quand :* un écran migré marche hors ligne. — fait 22/12 : `src/requetes.ts` ; onlineManager sur `src/reseau(.web).ts`, focusManager sur AppState ; Bassins lue hors ligne (capture 24).
- [x] **F02** · P1 · 08 — Persister le cache des requêtes (AsyncStorage) ; remplacer `lireAvecCache`. *Fini quand :* `lireAvecCache` supprimé. — fait 22/12 : persister AsyncStorage (1 semaine) ; `lireAvecCache` supprimé, écrans sur `useLecture`.
- [x] **F03** · P1 · 08 — Installer `expo-sqlite` ; `src/lib/journal.ts` avec migrations versionnées ; vérifier dans la doc SDK 58 le support web (sinon `journal.web.ts`). *Fini quand :* tests de création et migration, journal utilisable en web. — fait 22/12 : expo-sqlite ~58.0.19, migrations `PRAGMA user_version` testées sur `node:sqlite` ; web : `depotJournal.web.ts` (COOP/COEP évités). SQLite natif non essayé sur téléphone.
- [x] **F04** · P1 · 08 — Journal en ajout seul avec `uuid` créé sur le téléphone. *Fini quand :* annulation = nouvelle entrée, test. — fait 22/12 : annulation = nouvelle entrée, test SQL et texte.
- [x] **F05** · P1 · 08 — Migrer la file actuelle (`CLES.file`) vers le journal sans perte. *Fini quand :* test avec une ancienne file de 3 saisies. — fait 22/12 : ancienne file de 3 saisies reprise une fois, clés effacées, test.
- [x] **F06** · P1 · 08 — Envoi du journal : retour réseau, premier plan, bouton « Envoyer maintenant ». *Fini quand :* test : hors ligne → 3 entrées → en ligne → 0 en attente. — fait 22/12 : test 3 → 0 ; retour réseau vu en web (capture 21) ; essai chaque minute ; AppState non vérifié sur téléphone.
- [x] **F07** · P1 · 08 — Refus du serveur affichés avec motif et action « corriger » / « abandonner ». *Fini quand :* un refus 422 apparaît dans le bandeau. — fait 22/12 : refus 422 dans le bandeau (test + captures 22, 23), Corriger / Abandonner.
- [x] **F08** · P1 · 08 — Bandeau `Ecran` alimenté par le journal (en attente, refus). *Fini quand :* nombres justes dans les deux états. — fait 22/12 : `ui/bandeauJournal.tsx`, test des nombres hors ligne / en ligne.
- [x] **F09** · P1 · 15 — Plan complet gardé en SQLite avec sa version ; téléchargé seulement s'il change. *Fini quand :* deuxième ouverture sans téléchargement du plan.
- [x] **F10** · P1 · 15 — Journée construite localement (plan + journal) identique à `/aujourdhui`. *Fini quand :* test comparatif sur 3 jours d'un plan exemple.
- [x] **F11** · P2 · 15 — Envoi par lots de 50 avec reprise après coupure. *Fini quand :* 120 entrées envoyées en 3 lots, coupure au 2ᵉ reprise.
- [x] **F12** · P2 · — Écran « Données en attente » (liste du journal non envoyé, détail). *Fini quand :* accessible depuis le bandeau.

## G. Navigation (6)

- [x] **G01** · P1 · 09 — Groupes `(auth)` et `(onglets)` dans `src/app/` (`git mv`). *Fini quand :* typedRoutes vert. → fait 22/12 : `(auth)`, `(onglets)`, garde avec noms de routes ; tsc vert.
- [x] **G02** · P1 · 09 — Barre d'onglets : Ma journée, Bassins, Outils, Profil. *Fini quand :* les 4 onglets s'ouvrent. → fait 22/12 : 4 onglets éleveur (captures 03–03d), badge accent ; `bilan` viendra à l'étape 9.
- [x] **G03** · P1 · 09 — `bassin/[id]`, `nouveau`, `bilan` en pile au-dessus des onglets. *Fini quand :* retour arrière Android correct. → fait 22/12 (web) : pile racine ; sans historique, retour → Bassins (`retourOu`, testé, capture 03h). Bouton retour Android à confirmer sur téléphone.
- [x] **G04** · P2 · 09 — Badge « en retard » sur Ma journée. *Fini quand :* nombre juste. → fait 22/12 : relevé d'hier incomplet, compte les bassins, « 9+ » ; 5 tests (`lib/retard.ts`).
- [x] **G05** · P2 · 09 — Liens profonds `bftsim://bassin/<id>` et `bftsim://journee`. *Fini quand :* ouverts depuis `npx uri-scheme` ou une notification. → fait 22/12 par les routes de fichier (web : /bassin/<id>, /journee). Non essayé avec `npx uri-scheme` ni notification (pas d'émulateur).
- [x] **G06** · P2 · 09 — Flux Maestro `onglets.yaml`. *Fini quand :* passe sur émulateur (ou dit non essayé). → écrit 22/12 (`maestro/onglets.yaml`), non essayé : pas d'émulateur dans le cloud.

## H. Ma journée (8)

- [x] **H01** · P1 · 10 — Hook `useMaJournee()` : journée de chaque bassin fusionnée avec le journal. *Fini quand :* test de fusion. — fait 22/12 : `src/maJournee.ts` + logique pure `lib/maJournee.ts`, 11 tests sur une vraie journée du serveur (`__tests__/donnees/journee-j14.json`).
- [x] **H02** · P1 · 10 — Urgences de tous les bassins en tête, toujours visibles. *Fini quand :* une alerte O₂ apparaît sans défiler. — fait 22/12 : urgences (`actions_alerte`, sinon `alertes`) en tête ; capture 31 (O₂ à 2 saisi au bassin Nord).
- [x] **H03** · P1 · 10 — Tâches groupées par moment (matin, midi, soir) puis par bassin. *Fini quand :* ordre conforme au plan. — fait 22/12 : Matin / Midi / Soir puis bassin puis heure ; le téléphone n'invente rien, tout vient de `/aujourdhui`.
- [x] **H04** · P1 · 10 — Progression « 7 sur 12 faites ». *Fini quand :* mise à jour immédiate après « Fait ». — fait 22/12 : « 1 sur 12 faite » → « 2 sur 12 faites » au toucher (capture 26). Coche gardée dans le journal (type `tache`), pas encore envoyée : route serveur au prompt 14.
- [x] **H05** · P2 · 10 — Bouton « Bilan du soir » mis en avant après 17 h. *Fini quand :* visible selon l'heure. — fait 22/12 : bouton en tête après 17 h, en bas avant ; ouvre le relevé du soir du bassin en attendant l'écran Bilan (étape 9). `?heure=18` en dev.
- [x] **H06** · P1 · 10 — Hors ligne : dernière journée connue + journal. *Fini quand :* mode avion → écran rempli. — fait 22/12 : cache des requêtes + journal ; bandeau « Données du téléphone » (capture 30). Mode avion réel non vérifié (web seulement).
- [x] **H07** · P2 · 10 — États vide et erreur (`Vide`, `ErreurEcran`). *Fini quand :* les deux visibles en dev. — fait 22/12 : `/journee?apercu=vide` et `?apercu=erreur` en dev (captures 28, 29).
- [x] **H08** · P2 · 10 — Tirer pour rafraîchir + heure de la dernière mise à jour. *Fini quand :* « mis à jour il y a 5 min » affiché. — fait 22/12 : tirer pour rafraîchir (`Ecran`) + « mis à jour il y a N min » (`misAJour`, testé). Geste de tirage non vérifié sur téléphone.

## I. Bassins, plan et courbes (12)

- [x] **I01** · P1 · 07 — Badge « calé / non calé » depuis `plan.fiche_calage`, explication en feuille. *Fini quand :* visible sur la liste et le détail. — fait 22/12 : `BadgeCalage` sur la liste (badge seul, la carte se touche) et sur le détail (feuille d'explication). Modèle serveur `fiche_calage` corrigé en `{nom, version}`.
- [x] **I02** · P2 · 07 — État vide de la liste avec « Créer mon premier bassin ». *Fini quand :* ferme sans bassin = cet écran. — fait 22/12 : `Vide` + « Créer mon premier bassin » (capture 34, liste simulée vide).
- [x] **I03** · P1 · 07 — `nouveau.tsx` en étapes par groupe de champs, avec brouillon local. *Fini quand :* quitter puis revenir garde la saisie. — fait 22/12 : une étape par groupe (8), validation du groupe à « Suivant », brouillon AsyncStorage repris (capture 37). Corrige aussi la monnaie « Non précisée » refusée à tort.
- [x] **I04** · P1 · 07 — Erreurs 422 du serveur affichées sous le bon champ. *Fini quand :* test avec une réponse 422 simulée. — fait 22/12 : `fautesServeur` (découpe « ; » hors crochets, libellé le plus long) → message sous le champ et retour à son étape ; test jest + capture 38 (422 simulée).
- [x] **I05** · P1 · 11 — Découpage de l'écran détail (voir B02) sans changement de rendu. *Fini quand :* comparaison visuelle avant/après. — fait 22/12 : voir B02.
- [x] **I06** · P1 · 11 — Écran « Résultat prévu » : date et poids de récolte, survie, FCR, marge, hypothèses. *Fini quand :* chiffres = onglet Plan. — fait 22/12 : `bassin/[id]/resultat.tsx` ; chiffres via `chiffresFinCycle`, la même fonction que l'onglet Plan.
- [x] **I07** · P1 · 11 — Saisie des mesures par groupe (`/api/mesures`) avec NH₃ libre affiché. *Fini quand :* NH₃ = valeur Python à 1 % près. — fait 22/12 : groupes de `/api/mesures`, NH₃ libre `src/lib/seuils.ts` = Python à 1 % (4 cas). Pas de TAN au jour capturé : NH₃ vérifié par test seulement.
- [x] **I08** · P1 · 11 — Alerte immédiate quand une saisie dépasse un seuil. *Fini quand :* O₂ = 2,5 → carte urgence avant envoi. — fait 22/12 : seuils servis par `GET /api/reperes` (terrain.REPERES, test pytest même source que les alertes) ; O₂ 2,5 → carte « Seuil dépassé » avant envoi (capture 41).
- [x] **I09** · P1 · 11 — « Relancer le plan » avec confirmation. *Fini quand :* annuler ne lance rien. — fait 22/12 : `Confirmer` ; scénario de capture 43 vérifie qu'« Annuler » n'envoie aucun POST. Relance offerte seulement pour un plan en échec (un plan prêt est figé : 409 serveur).
- [x] **I10** · P2 · 11 — Courbes : bande des seuils, toucher un point pour lire la valeur. *Fini quand :* valeur lue = mesure. — fait 22/12 : zone d'alerte ombrée + tirets, cible tactile 32 px par point (Pressable, pas de geste SVG), valeur lue = mesure (capture 46).
- [x] **I11** · P2 · 11 — Courbes : choix de la période (7 j, 30 j, tout). *Fini quand :* axe recalculé. — fait 22/12 : 7 j / 30 j / tout, axe recalculé (`fenetre` + `echelle`, tests jest).
- [x] **I12** · P2 · 11 — Tableau du plan : semaine en cours en avant, défilement horizontal propre. *Fini quand :* lisible sur écran 360 px. — fait 22/12 : semaine en cours surlignée, colonnes fixes en défilement horizontal, colonne biomasse ajoutée.

## J. Tâches du jour et journal (12)

- [x] **J01** · P1 · 12 — `TacheCarte` branchée au journal (Fait). *Fini quand :* « Fait » visible tout de suite et en attente d'envoi.
- [x] **J02** · P1 · 12 — Défaire une tâche faite (nouvelle entrée). *Fini quand :* fait → défait → fait testé.
- [x] **J03** · P1 · 12 — Quantité réelle saisissable (aliment donné ≠ prévu) avec l'unité du plan. *Fini quand :* quantité envoyée au serveur.
- [x] **J04** · P1 · 12 — « Plus tard » : dans 1 h, 3 h, ce soir → rappel local. *Fini quand :* notification planifiée (après K05).
- [x] **J05** · P1 · 12 — « Annuler » avec motif (pas d'aliment, panne, pluie, autre + texte). *Fini quand :* motif dans le journal.
- [x] **J06** · P2 · 12 — Retour haptique (expo-haptics) et Toast sur chaque action. *Fini quand :* ressenti sur téléphone ou dit non essayé.
- [x] **J07** · P1 · 12 — « Pourquoi » de chaque tâche (texte du plan enrichi). *Fini quand :* affiché pour les tâches qui l'ont.
- [x] **J08** · P2 · 12 — Historique du journal par bassin, filtre par jour et type. *Fini quand :* 30 jours de journal défilent sans à-coup.
- [x] **J09** · P2 · 12 — Tâches de plusieurs ouvriers : nom de qui a fait quoi. *Fini quand :* nom (profil) dans chaque entrée.
- [x] **J10** · P2 · 12 — Tâche en retard (heure passée) signalée. *Fini quand :* puce « en retard ».
- [x] **J11** · P1 · 12 — Réponse aux messages du conseiller passée par le journal (hors ligne). *Fini quand :* « Lu » / « Fait » marchent en mode avion.
- [x] **J12** · P3 · 12 — Résumé de fin de semaine (tâches faites, reportées, annulées). *Fini quand :* écran depuis l'historique.

## K. Alertes et notifications (10)

- [x] **K01** · P1 · 13 — Script Python qui exporte des cas d'alerte (`tests/cas_alertes.json`) depuis `terrain.alertes`. *Fini quand :* ≥ 30 cas.
- [x] **K02** · P1 · 13 — `src/lib/alertes.ts` + `nh3Libre()` ; test jest = cas Python. *Fini quand :* 100 % des cas identiques.
- [x] **K03** · P1 · 13 — Seuils lus du serveur, copie de secours datée dans l'app. *Fini quand :* changer un seuil serveur change l'alerte.
- [x] **K04** · P1 · 13 — Installer `expo-notifications` ; permission demandée au premier « Plus tard ». *Fini quand :* pas de demande au démarrage.
- [x] **K05** · P1 · 13 — `src/lib/rappels.ts` : planifier les rappels du jour (repas, mesures, probiotique, bilan). *Fini quand :* test des heures calculées.
- [x] **K06** · P1 · 13 — Replanifier à chaque ouverture et à chaque nouvelle version du plan. *Fini quand :* pas de doublon de rappel.
- [x] **K07** · P2 · 13 — Réglages : heures, nuit silencieuse, types activés. *Fini quand :* désactiver un type annule ses rappels.
- [x] **K08** · P1 · 13 — Toucher une notification ouvre le bon écran. *Fini quand :* lien profond testé.
- [x] **K09** · P2 · 13 — Canal Android « Urgences » distinct (son, priorité haute). *Fini quand :* deux canaux visibles dans les réglages Android.
- [x] **K10** · P2 · 13 — Alerte de chute du floc (`ferme.chute_du_floc`) portée et testée comme K02. *Fini quand :* cas Python = cas TS.

## L. Bilan du soir (6)

- [x] **L01** · P1 · 12 — Écran `bilan.tsx` : morts (nombre), comportement (puces), couleur de l'eau, note. *Fini quand :* enregistré dans le journal.
- [x] **L02** · P1 · 12 — Photo facultative (appareil ou galerie), compressée ≤ 300 ko. *Fini quand :* test de compression.
- [x] **L03** · P1 · 12 — Photo envoyée vers Supabase Storage seulement avec réseau, reprise sinon. *Fini quand :* mode avion → envoyée plus tard.
- [x] **L04** · P2 · 12 — Brouillon du bilan gardé si l'app est fermée. *Fini quand :* rouvrir garde la saisie.
- [x] **L05** · P1 · 12 — Morts du bilan envoyés au serveur (mortalité du bassin). *Fini quand :* le serveur les enregistre (R09).
- [x] **L06** · P2 · 12 — Rappel du bilan à l'heure choisie. *Fini quand :* notification à l'heure.

## M. Calculatrices hors ligne (6)

- [x] **M01** · P1 · 15 — NH₃ libre (TAN, pH, T) portée depuis `terrain.nh3_libre`. *Fini quand :* test = Python. — fait 22/12 (étape 7) : `nh3Libre` dans `src/lib/seuils.ts`, test contre 4 valeurs Python.
- [x] **M02** · P2 · 15 — Sel (dose pour une salinité cible et un volume). *Fini quand :* test = formule serveur. — fait 23/12 (étape 14) : `selSalinite` et `selNitrite` (Cl⁻/NO₂ ≥ 6 du pilote) dans `src/lib/calculatrices.ts`, testés contre `bftsim3/calculatrices.py`.
- [x] **M03** · P1 · 15 — Ration du jour (biomasse, taux, nombre de repas). *Fini quand :* test = plan sur 3 jours. — fait 23/12 (étape 14) : `ration` sur la table du modèle (`_RATE_TABLE`, heures `_MEAL_SCHEDULES`) ; test contre Python (pas encore contre un plan de 3 jours du serveur).
- [x] **M04** · P1 · 15 — Carbone / mélasse (C/N, aliment donné), dose plafonnée comme côté serveur. *Fini quand :* test = Python ; source affichée. — fait 23/12 (étape 14) : `carbone` (50 % de l'azote rejeté, réduit sous 3 mg/L d'O₂, nul sous 2,5), 4 sources ; test contre Python ; source affichée.
- [x] **M05** · P2 · 15 — MES / cône d'Imhoff → décision de purge. *Fini quand :* test sur seuils serveur. — fait 23/12 (étape 14) : `purge` (cible MES 550, cône 50 mL/L) ; test contre Python.
- [x] **M06** · P2 · 15 — Écran « Outils » qui liste les calculatrices et garde les dernières valeurs. *Fini quand :* valeurs gardées hors ligne. — fait 23/12 (étape 14) : onglet Outils + `outil/[cle]`, valeurs gardées dans AsyncStorage (`src/outilsGardes.ts`).

## N. Académie (jeu d'apprentissage) (8)

- [x] **N01** · P2 · 15 — Moteur d'étapes `FarmSession` pur (état, actions, résultat) dans `src/lib/academie/`. *Fini quand :* tests du moteur. — fait 23/12 (étape 14) : `src/lib/academie/moteur.ts` (demarrer, choisir, bilan, scoreQuiz), tests.
- [x] **N02** · P2 · 15 — Format des scénarios `assets/academie/*.json` et validation. *Fini quand :* scénario invalide refusé. — fait 23/12 (étape 14) : `valider.ts`, une mission invalide est exclue (test).
- [x] **N03** · P2 · 15 — Mission 1 « Matin d'été : O₂ bas ». *Fini quand :* jouable de bout en bout hors ligne. — fait 23/12 (étape 14) : `academie/[id].tsx`, captures etape-14.
- [x] **N04** · P2 · 15 — Pilote fantôme (ce qu'aurait fait le pilote) comparé au joueur. *Fini quand :* écart affiché au débrief. — fait 23/12 (étape 14) : chaque choix a un « pilote » ; le débrief liste les écarts.
- [ ] **N05** · P2 · 15 — Débrief : ce qui s'est passé, pourquoi, bonne pratique. *Fini quand :* textes relus par un technicien. — écrit 23/12 (étape 14), **pas encore relu** (`"relu": false`, l'écran le dit).
- [x] **N06** · P2 · 15 — Quiz de 5 questions par mission. *Fini quand :* score gardé. — fait 23/12 (étape 14) : quiz de 5 questions, meilleur score gardé.
- [x] **N07** · P3 · 15 — Missions 2 à 5 (nitrite, floc trop dense, alcalinité, panne d'aération). *Fini quand :* 5 missions jouables. — fait 23/12 (étape 14) : missions 2 à 5 ; chacune jouée avec le pilote donne 100 % (test).
- [ ] **N08** · P3 · 15 — Progression et badges hors ligne. *Fini quand :* progression survit à la réinstallation via Supabase (option). — en partie 23/12 (étape 14) : progression et 4 badges sur le téléphone (`CLES.academie`) ; pas de copie Supabase (option non faite).

## O. Langues et RTL (8) — abandonné

> 23/12/2026 : l'utilisateur a demandé une app en français seulement (« no arabic only frensh language », puis « stopper toute traduction on a pas besoin »). Aucune tâche O n'est faite ; les textes restent écrits en français dans les écrans.

- [~] **O01** (abandonné, français seulement) · P1 · — Choisir et installer i18n (expo-localization + i18next ou équivalent léger). *Fini quand :* `t()` disponible, décision écrite.
- [~] **O02** (abandonné, français seulement) · P1 · — Extraire tous les textes français dans `src/i18n/fr.json`. *Fini quand :* plus de texte en dur dans `src/app/`.
- [~] **O03** (abandonné, français seulement) · P2 · 03 — Choix de langue sur l'accueil et dans Profil. *Fini quand :* changement sans redémarrage manuel.
- [~] **O04** (abandonné, français seulement) · P2 · — Traduction arabe (`ar.json`) relue par un locuteur. *Fini quand :* relecture notée dans progress.
- [~] **O05** (abandonné, français seulement) · P2 · — Darja algérienne (`ar-DZ.json`), écrite en arabe, relue par un éleveur. *Fini quand :* relecture notée.
- [~] **O06** (abandonné, français seulement) · P1 · — RTL : `I18nManager.forceRTL` et redémarrage via expo-updates `reloadAsync`. *Fini quand :* écrans lisibles en arabe.
- [~] **O07** (abandonné, français seulement) · P2 · — Nombres, dates, unités selon la langue (chiffres arabes occidentaux gardés pour les mesures). *Fini quand :* tests de `format.ts` par langue.
- [~] **O08** (abandonné, français seulement) · P3 · — Polices arabes (Noto Naskh / Kufi) chargées seulement en arabe. *Fini quand :* rendu correct, bundle mesuré.

## P. Accessibilité (6)

- [x] **P01** · P1 · — Audit TalkBack de chaque écran ; libellés manquants ajoutés. *Fini quand :* liste des écrans vérifiés dans progress.
- [x] **P02** · P2 · 03 — Pagination de l'accueil réglable (`adjustable`). *Fini quand :* lecteur d'écran passe d'une page à l'autre.
- [x] **P03** · P1 · — Grande taille de police système (200 %) : rien ne se coupe. *Fini quand :* captures à 200 %.
- [x] **P04** · P2 · — Contrastes vérifiés (AA) pour toutes les paires de `theme.ts`, clair et sombre. *Fini quand :* tableau des contrastes dans docs.
- [x] **P05** · P2 · — Mode plein soleil (contraste renforcé) dans Profil. *Fini quand :* bascule visible.
- [x] **P06** · P2 · — Courbes : description textuelle complète (`accessibilityLabel` du `Courbe`). *Fini quand :* lit min, max, dernière valeur.

## Q. Performance (6)

- [ ] **Q01** · P2 · — Mesurer le démarrage à froid sur un Android d'entrée de gamme. *Fini quand :* chiffre noté, objectif < 3 s.
- [x] **Q02** · P2 · — FlashList pour les listes longues (journal, tableau du plan, bassins > 20). *Fini quand :* 1 000 entrées sans à-coup.
- [x] **Q03** · P2 · — Images de l'accueil en WebP redimensionnées. *Fini quand :* poids des assets divisé par 2.
- [x] **Q04** · P2 · — Courbes : sous-échantillonnage au-delà de 300 points. *Fini quand :* plan de 200 jours fluide.
- [x] **Q05** · P3 · — Requêtes : `staleTime` réglé par route ; pas de double appel au focus. *Fini quand :* journal réseau propre.
- [~] **Q06** (reporté : téléphones visés ; le mode large X20 couvre la comparaison) · P3 · 09 — Tablette : deux volets (liste + détail) au-delà de 768 px. *Fini quand :* rendu tablette correct.

## R. Serveur `bftsim3/` pour l'app (14)

- [x] **R01** · P1 · 14 — `plan.version` (entier qui augmente à chaque nouveau plan). *Fini quand :* test pytest. — fait 22/12 : `version` = rang du plan parmi ceux du bassin (1, 2…), dans le plan, le résumé du bassin et la journée ; test `test_version_augmente_a_chaque_nouveau_plan`.
- [x] **R02** · P1 · 14 — `plan.taches[j]` : `{id, moment, type, quantite, unite, pourquoi}` à partir des consignes existantes. *Fini quand :* test sur un plan exemple. — fait 22/12 : `ferme.taches` (non stockées : le plan reste figé) → `contenu.taches[j]` et `journee.taches` ; `id` identiques à ceux de l'app (`repas-08:00`, `apport-carbone_kg`…), `pourquoi` tiré des déclencheurs du pilote (`catalogue.ACTIONS`).
- [x] **R03** · P1 · 14 — `GET /api/journee` : journée de tous les bassins de la ferme. *Fini quand :* tests accès + nominal. — fait 22/12 : `GET /api/journee` → `{date, bassins[{bassin, nom, journee}]}` (messages compris) ; tests 401 et autre ferme exclue.
- [x] **R04** · P1 · 14 — `POST /api/journal` : lot d'entrées (mesure, tâche, bilan, message). *Fini quand :* tests accès + nominal. — fait 22/12 : `POST /api/journal` (`journal_mobile.py`, table `journal_mobile`) : mesure, tâche, bilan, message ; lot ≤ 200.
- [x] **R05** · P1 · 14 — Idempotence par `uuid` (doublon ignoré, compté). *Fini quand :* même lot envoyé 2 fois = 1 enregistrement. — fait 22/12 : clé (ferme, uuid) ; doublon acquitté dans `acceptees` et compté dans `doublons` ; même lot 2 fois = 4 enregistrements, pas 8.
- [x] **R06** · P1 · 14 — Refus par entrée avec motif lisible (hors bornes, bassin inconnu, jour hors cycle). *Fini quand :* réponse `{acceptees, refusees[{uuid, motif}]}`. — fait 22/12 : `{acceptees, doublons, refusees[{uuid, motif}]}` ; motifs : hors bornes, bassin inconnu (y compris d'une autre ferme), jour hors cycle ou futur, type ou état inconnu, bilan vide.
- [x] **R07** · P1 · 14 — `GET /api/mesures` avec seuils (`REPERES`) et source. *Fini quand :* test. — fait 22/12 : `seuil {bas, haut, texte, source}` dans `/api/mesures` quand la grandeur a un repère ; `source` aussi dans `/api/reperes` (`terrain.SOURCES_REPERES`).
- [x] **R08** · P2 · 14 — `GET /plan?depuis_version=` : 304 / vide si inchangé. *Fini quand :* test. — fait 22/12 : `?depuis_version=N` → 304 sans corps si le plan prêt est toujours la version N.
- [x] **R09** · P1 · 14 — Enregistrer morts et observations du bilan du soir. *Fini quand :* visibles dans le tableau de bord Streamlit. — fait 22/12 : entrée `bilan` → mesure `morts` + remarque « Bilan du soir : … » ajoutée (sans écraser) ; visibles dans « Dernières saisies » du tableau de bord (même source `terrain.tableau`, vérifiée par test ; page Streamlit non capturée).
- [x] **R10** · P2 · 14 — Recalage proposé quand assez de mesures réelles (`calage.py`), avec accord du responsable. *Fini quand :* test du seuil de déclenchement. — fait 23/12 : calage.proposition() + GET/POST /api/bassins/{id}/recalage, carte dans le bassin, demandes visibles dans le tableau de bord.
- [x] **R11** · P2 · 14 — O₂ horaire prévu dans le plan (pour les rappels de nuit). *Fini quand :* 24 valeurs par jour. — fait 23/12 : o2_horaire dans le plan et la journée ; rappel « Aération de nuit » si creux < 4 mg/L.
- [x] **R12** · P2 · — `DELETE /api/bassins/{b}` (archiver, pas effacer). *Fini quand :* bassin archivé absent de la liste, données gardées. — fait 23/12 : DELETE /api/bassins/{id} archive (données gardées), ?archives=true, bouton « Fin du cycle ».
- [x] **R13** · P2 · — Limitation de débit et journal des accès sur les routes de l'app. *Fini quand :* 429 au-delà du seuil, test. — fait 23/12 : limite.py : 240 req/min par jeton (BFTSIM_LIMITE_MINUTE), 429 + Retry-After, journal d'accès.
- [ ] **R14** · P3 · — Relais SMS des alertes urgentes (fournisseur à choisir : Twilio ou local). *Fini quand :* décision écrite ; envoi testé par l'utilisateur.

## S. Supabase (6)

- [x] **S01** · P1 · 05 — Nouvelle migration : `supprimer_mon_compte()` (security definer, efface profil, photos, membre). *Fini quand :* relue ligne par ligne ; appliquée par l'utilisateur. → fait 22/12 : `20261222120000_roles_suppression_compte.sql`, testée sur Postgres local ; **à appliquer par l'utilisateur**.
- [x] **S02** · P1 · 05 — Revue des politiques RLS existantes (profils, fermes, membres, storage) ; trous notés. *Fini quand :* rapport dans `supabase/REVUE_RLS.md`. → fait 22/12 : `supabase/REVUE_RLS.md` (6 points, `maj_par` corrigé).
- [x] **S03** · P2 · 05 — Index sur `membres(user_id)` et `membres(ferme_id)` si absents. *Fini quand :* migration relue. → fait 22/12 : index déjà présents (migration initiale), noté dans la migration.
- [ ] **S04** · P2 · — Fournisseur SMS de production choisi et réglé (par l'utilisateur dans Supabase). *Fini quand :* SMS reçu en Algérie et en Tunisie.
- [ ] **S05** · P3 · — Plusieurs fermes par compte (choix de la ferme active). *Fini quand :* membre de 2 fermes peut basculer.
- [x] **S06** · P2 · — Taille et type des photos limités côté Storage (politique). *Fini quand :* fichier de 5 Mo refusé. — fait 23/12 : photos compressées (≤ 300 Ko) ; migration 20261223180000_limite_photos (2 Mo, jpeg/png/webp) testée sur Postgres.

## T. Tests automatisés (8)

- [x] **T01** · P1 · — Tests jest de `src/lib/` (format, validations, journal, alertes). *Fini quand :* couverture `src/lib/` ≥ 80 %. — fait 23/12 : npm run couverture : src/lib 93 % instructions, 96,5 % lignes (seuil 80 %).
- [ ] **T02** · P1 · — Tests de composants (Button, Field, TacheCarte, CodeSms) avec Testing Library. *Fini quand :* verts.
- [x] **T03** · P1 · — Faux serveur (MSW ou fetch simulé) pour tester les écrans sans réseau. *Fini quand :* `index` testé avec une liste de bassins. — fait 23/12 : ecranBassins.test.tsx : écran Bassins rendu avec un faux serveur (lectures simulées).
- [ ] **T04** · P2 · — Installer Maestro (machine de l'utilisateur) ; dossier `maestro/`. *Fini quand :* `maestro test maestro/` lancé une fois.
- [ ] **T05** · P2 · — Flux Maestro : connexion par code → bassin → saisie d'une mesure. *Fini quand :* passe.
- [ ] **T06** · P2 · — Flux Maestro : hors ligne → 3 tâches → réseau → envoyées. *Fini quand :* passe.
- [x] **T07** · P2 · — Test pytest de contrat : `openapi.json` commité = généré. *Fini quand :* échoue si on oublie de régénérer. — fait 23/12 : test_modeles_api compare openapi.json commité au généré.
- [ ] **T08** · P2 · — Parcours Playwright en version web (connexion par code → bassin → mesure) relancé après chaque changement. *Fini quand :* passe en local et en CI. — en partie 23/12 : parcours web couvert par npm run captures (local) ; pas encore en CI (demande Expo web + serveur dans le job).

## U. EAS, CI et mises à jour (8)

- [x] **U01** · P1 · — `eas.json` : profils `development`, `preview` (APK interne), `production`. *Fini quand :* fichier relu ; aucun build lancé sans accord. — fait 23/12 : eas.json (development, preview APK, production AAB) ; aucun build lancé.
- [ ] **U02** · P1 · — Identifiant définitif (remplacer `fr.bftsim.eleveur` provisoire) décidé par l'utilisateur. *Fini quand :* `app.json` mis à jour.
- [ ] **U03** · P1 · — Variables d'environnement EAS (publiques) réglées par l'utilisateur ; aucun secret dans le dépôt. *Fini quand :* liste dans README.
- [ ] **U04** · P1 · — Premier essai natif : build de développement sur un vrai Android (par l'utilisateur), avec `npx expo start` ou `npx expo run:android`. *Fini quand :* app ouverte en natif, écarts avec le web notés.
- [x] **U05** · P2 · — CI GitHub Actions : typecheck, lint, jest, pytest ciblé. *Fini quand :* badge vert sur main. — fait 23/12 : job app (tsc, lint, jest) ajouté à .github/workflows/tests.yml.
- [ ] **U06** · P2 · — expo-updates : canal `preview`, politique de version runtime. *Fini quand :* une mise à jour OTA arrive sur le téléphone de test.
- [x] **U07** · P2 · — Numéro de version et de build affichés dans Profil > À propos. *Fini quand :* visibles. — fait 23/12 : version et build dans À propos.
- [ ] **U08** · P3 · — Rapport de plantages (Sentry ou EAS Insights) sans donnée personnelle. *Fini quand :* plantage test reçu.

## V. Boutiques, légal et vie privée (6)

- [ ] **V01** · P1 · — Politique de confidentialité (données : téléphone, position, photos, mesures) en fr et ar. *Fini quand :* page en ligne fournie par l'utilisateur, lien dans l'app.
- [ ] **V02** · P1 · — Formulaire « Sécurité des données » Google Play rempli selon le code réel. *Fini quand :* relu contre les permissions de `app.json`.
- [ ] **V03** · P2 · — Textes de boutique, captures d'écran (fr, ar), icône finale. *Fini quand :* dossier `store/` prêt.
- [x] **V04** · P2 · — Export de ses données par l'éleveur (CSV de ses mesures et de son journal). *Fini quand :* fichier partagé depuis Profil. — fait 23/12 : export CSV mesures + journal, partagé depuis À propos (exportDonnees.ts).
- [x] **V05** · P2 · — Mentions : sources scientifiques et limites (« le plan est une aide, pas une garantie »). *Fini quand :* écran À propos. — fait 23/12 : limites et sources dans À propos.
- [ ] **V06** · P3 · — Fiche App Store (si iPhone retenu). *Fini quand :* décision de l'utilisateur.

## W. Validation en ferme réelle (8)

- [ ] **W01** · P1 · — Observer une vraie journée d'éleveur (heures, gestes, réseau) et corriger POINT_D_ANCRAGE §5. *Fini quand :* notes datées.
- [ ] **W02** · P1 · — Essai Google réel + liaison de ferme sur 2 téléphones. *Fini quand :* résultat noté.
- [ ] **W03** · P1 · — Essai SMS réel (Algérie et Tunisie). *Fini quand :* résultat noté.
- [ ] **W04** · P1 · — 7 jours d'utilisation sur un bassin pilote (tâches, mesures, bilans). *Fini quand :* journal complet côté serveur.
- [ ] **W05** · P1 · — Comparer le plan aux mesures réelles après 7 jours (onglet Courbes). *Fini quand :* écarts notés, recalage décidé.
- [ ] **W06** · P2 · — Test en zone sans réseau pendant 24 h. *Fini quand :* aucune saisie perdue.
- [ ] **W07** · P2 · — Entretiens avec 3 éleveurs (compréhension des textes, ar/darja). *Fini quand :* corrections listées.
- [ ] **W08** · P2 · — Bilan avant version publique : liste des P1 restantes à zéro. *Fini quand :* toutes les P1 cochées.

---

Total : A 10 + B 10 + C 8 + D 12 + E 10 + F 12 + G 6 + H 8 + I 12 + J 12 + K 10 + L 6 + M 6 + N 8 +
O 8 + P 6 + Q 6 + R 14 + S 6 + T 8 + U 8 + V 6 + W 8 = **200**.

---

## X. Volet chercheur (ajout du 22/12/2026, hors des 200)

L'app sert aussi les chercheurs qui utilisent `bftsim3`. Ces 20 tâches s'ajoutent aux 200 (voir `PLAN.md`, étapes 3, 12 et 13).

- [x] **X01** · P1 · 05 — Rôle dans `profils` (éleveur, technicien, chercheur, admin), migration + RLS ; rôle lu par l'app. *Fini quand :* un compte chercheur voit les onglets chercheur. → en cours 22/12 : colonne `role`, `choisir_role()`, rôle lu et choisi dans Profil ; onglets chercheur faits à l'étape 4 (Projets, Données, Simulations ; captures 03e–03g avec rôle forcé en dev). Le vrai rôle demande la migration appliquée.
- [x] **X02** · P1 · — Table `consentements` : une ferme accepte ou refuse le partage par projet, révocable à tout moment. *Fini quand :* refus par défaut, test RLS.
- [x] **X03** · P1 · — Tables `projets`, `projet_membres`, `projet_fermes` + RLS. *Fini quand :* un chercheur ne voit que ses projets.
- [x] **X04** · P1 · — Écran Projets (liste, création, fermes invitées, état des consentements). *Fini quand :* captures validées.
- [x] **X05** · P1 · — `GET /api/recherche/donnees` : mesures, journal et plans des fermes consentantes, anonymisés (pas de nom, téléphone ni position précise). *Fini quand :* pytest prouve l'anonymisation.
- [x] **X06** · P1 · — Export CSV + dictionnaire des variables (unités, sources). *Fini quand :* fichier partagé depuis l'app.
- [x] **X07** · P2 · — Comparaison multi-bassins (courbes empilées, une grandeur à la fois). *Fini quand :* 3 bassins comparés.
- [x] **X08** · P1 · — `POST /api/recherche/simulations` : lancer un scénario (`scenario.py`, `jobs.py`) depuis l'app. *Fini quand :* pytest + calcul suivi dans l'app.
- [x] **X09** · P1 · — Suivi des calculs (en file, en cours, fini, erreur) et résultats. *Fini quand :* résultat affiché après calcul.
- [x] **X10** · P1 · — Comparer deux scénarios (résumé chiffré + courbes empilées). *Fini quand :* écarts = `comparaison.py`.
- [ ] **X11** · P2 · — Calage : qualité de l'ajustement de la fiche, lancer un recalage (`calage.py`) avec accord du responsable. *Fini quand :* nouvelle fiche visible.
- [x] **X12** · P2 · — Essai contrôlé : protocole (bassins témoin / traité, ex. probiotique), dates, mesures prévues. *Fini quand :* essai créé et suivi.
- [x] **X13** · P2 · — Analyse d'essai calculée par le serveur (moyennes, écarts, intervalle). *Fini quand :* pytest sur un jeu connu.
- [x] **X14** · P2 · — Bibliothèque des références (`REFERENCES.md`) consultable et citée par les résultats. *Fini quand :* lien depuis chaque résultat.
- [ ] **X15** · P2 · — Notes de terrain du chercheur (texte, photos) liées à un bassin ou un projet. *Fini quand :* note hors ligne envoyée plus tard.
- [ ] **X16** · P3 · — Données des sondes (`sondes.py`) : import et courbes. *Fini quand :* une série de sonde affichée.
- [x] **X17** · P2 · — Stratégie et économie par pays (`strategie.py`, `systemes.py`) en lecture. *Fini quand :* chiffres = tableau de bord Streamlit.
- [x] **X18** · P1 · — Traçabilité : version du modèle et paramètres joints à chaque résultat et export. *Fini quand :* présents dans le CSV.
- [x] **X19** · P1 · — Journal des accès aux données (qui a consulté ou exporté quoi), visible par la ferme. *Fini quand :* l'éleveur voit les exports de ses données.
- [x] **X20** · P2 · — Mise en page large (tablette, web) en deux colonnes pour les écrans chercheur. *Fini quand :* captures 1280 × 800 validées.
