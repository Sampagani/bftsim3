# 08 — État et hors ligne (au lieu de Zustand seul)

<context>
Aujourd'hui : `SessionProvider` (contexte) porte `cfg`, `enLigne` (NetInfo) et `attente`, une file
JSON dans AsyncStorage de `PUT /bassins/{id}/jour/{j}` ; `lireAvecCache()` garde la dernière réponse
de chaque GET. Le rafraîchissement est manuel (`useFocusEffect`, tirer pour rafraîchir) et le plan
est relu toutes les 5 s pendant le calcul (`bassin/[id].tsx` ligne 57).
</context>

<read_first>`src/session.tsx`, `src/api.ts`, `src/stockage.ts`, `src/app/bassin/[id].tsx`, `src/ui/ecran.tsx`.</read_first>

<task>
Mettre en place : TanStack Query (cache serveur persistant, reprise au retour du réseau) et un
journal local en expo-sqlite, en ajout seul, pour toutes les saisies (mesures, tâches, bilans,
réponses aux messages). Zustand n'est ajouté que pour l'état d'UI partagé entre onglets, si besoin.
</task>

<constraints>
- `EXPO_OFFLINE=1 npx expo install @tanstack/react-query expo-sqlite` (lire la doc v58 d'expo-sqlite).
- Le journal est en ajout seul : on n'efface pas une ligne, on ajoute une annulation.
- Chaque entrée a un `uuid` créé sur le téléphone : le serveur doit pouvoir rejeter un doublon (R05).
- Migrer la file actuelle (`CLES.file`) vers le journal sans perdre une saisie.
</constraints>

<steps>
1. `src/lib/journal.ts` : schéma SQLite (`entrees(uuid, type, bassin, jour, corps, cree_le, envoye_le, refus)`), migrations versionnées.
2. `src/lib/requetes.ts` : `QueryClient`, persistance (AsyncStorage), `onlineManager` branché sur NetInfo, `focusManager` sur AppState.
3. Remplacer `lireAvecCache` écran par écran par `useQuery` ; polling du plan avec `refetchInterval` conditionnel.
4. Envoi du journal : au retour du réseau, au premier plan, et bouton « Envoyer maintenant » ; refus affichés.
5. Bandeau `Ecran` alimenté par le journal (nombre en attente, refus).
</steps>

<verification>`npm run verifier` ; tests du journal (ajout, annulation, migration de l'ancienne file, doublon).</verification>
<done_when>Tâches F01–F08 cochées.</done_when>
<out_of_scope>Synchro bidirectionnelle complète, résolution de conflits côté serveur (R05–R06).</out_of_scope>
