# 05 — Authentification Supabase durcie (au lieu de Clerk)

<context>
`src/supabase.ts` crée le client avec `storage: AsyncStorage` et PKCE ; `connexionGoogle` passe par
`openAuthSessionAsync` puis `exchangeCodeForSession`. `jetonGoogle()` fournit le jeton envoyé au
serveur BFTSim (`Authorization: Bearer`), qui le vérifie dans `bftsim3/comptes.py`
(`utilisateur(jeton)`). Le code d'accès est dans SecureStore (`src/stockage.ts`).
Schéma : `supabase/migrations/20261219000000_profils_fermes.sql` (profils, fermes, membres,
déclencheurs `nouveau_profil`, `telephone_confirme`, politiques RLS, stockage avatars/fermes).
</context>

<read_first>`src/supabase.ts`, `src/session.tsx`, `src/stockage.ts`, `bftsim3/comptes.py`, `bftsim3/api.py` (`acces`), la migration.</read_first>

<task>
Durcir la session : stockage chiffré de la session Supabase, rafraîchissement du jeton, déconnexion
propre, suppression du compte, et garde des routes.
</task>

<constraints>
- Ne jamais demander ni écrire de secret ; ne pas utiliser le connecteur Supabase MCP.
- SecureStore limite la taille d'une valeur : utiliser un adaptateur qui chiffre la session dans
  AsyncStorage avec une clé gardée dans SecureStore (lire la doc Supabase + Expo SDK 58 avant).
- Toute migration SQL est un **nouveau** fichier dans `supabase/migrations/` ; l'utilisateur l'applique lui-même.
</constraints>

<steps>
1. Adaptateur de stockage chiffré pour `createClient` ; migration des sessions existantes.
2. `onAuthStateChange` dans `SessionProvider` ; `startAutoRefresh` / `stopAutoRefresh` selon `AppState`.
3. Garde de routes dans `_layout.tsx` (redirection unique au lieu des redirections 401/403 de chaque écran).
4. Déconnexion : vider caches (`CLES.cache`), file d'attente seulement après confirmation si elle n'est pas vide.
5. « Supprimer mon compte » dans `profil.tsx` : fonction SQL `supprimer_mon_compte()` (nouvelle migration) + confirmation.
</steps>

<verification>`npm run verifier` ; tests de l'adaptateur (aller-retour, clé absente) ; la migration est relue ligne par ligne.</verification>
<done_when>Tâches D07–D11, S01–S03 cochées.</done_when>
<out_of_scope>Clerk, Firebase, rôles multi-fermes (S05).</out_of_scope>
