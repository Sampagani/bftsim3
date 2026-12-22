# 04 — Écrans de connexion (`connexion`, `completer`, `lier`)

<context>
`connexion.tsx` : adresse du serveur (lien `bftsim://connexion?serveur=&code=`), bouton Google,
carte repliable « code d'accès », pied « BFTSim Farm & Academy ». `completer.tsx` : après Google,
téléphone vérifié par SMS (OTP 6 chiffres, `CodeSms`, renvoi à 60 s), position automatique,
« Continuer » / « Plus tard ». `lier.tsx` : lier le compte Google à la ferme avec un code d'accès.
</context>

<read_first>Les trois écrans, `src/session.tsx`, `src/supabase.ts`, `src/ui/code.tsx`, `src/ui/position.tsx`.</read_first>

<task>
Fiabiliser les parcours de connexion : messages d'erreur clairs par cas, indicatif par pays
(Algérie 213 et Tunisie 216), clavier géré, état « déjà connecté », et parcours testables par Maestro.
</task>

<constraints>
- Pas de nouveau fournisseur d'identité (pas de Clerk) : Google via Supabase + code d'accès.
- L'indicatif ne doit plus être codé en dur à 216 dans `supabase.ts` (`numeroInternational`,
  `numeroLisible`) : choix du pays dans l'écran, défaut lu de `EXPO_PUBLIC_INDICATIF`.
- `testID` stables sur chaque champ et bouton (pour Maestro).
</constraints>

<steps>
1. Sélecteur de pays (puces DZ / TN / autre) dans `completer.tsx` ; formats d'affichage par pays.
2. Table des erreurs Supabase → message français (code invalide, trop de demandes, réseau, expiré).
3. Remplacer `KeyboardAvoidingView` par `react-native-keyboard-controller` si la tâche D04 le valide
   (sinon garder et le dire).
4. Valider l'adresse du serveur avant d'enregistrer (`GET /api/sante`), avec message si injoignable.
5. Ajouter `testID` partout et un flux Maestro `maestro/connexion-code.yaml`.
</steps>

<verification>`npm run verifier` ; tests unitaires du formatage des numéros (213 et 216).</verification>
<done_when>Tâches D01–D06 cochées.</done_when>
<out_of_scope>Connexion par e-mail ou mot de passe, Apple Sign-In (tâche D12 séparée).</out_of_scope>
