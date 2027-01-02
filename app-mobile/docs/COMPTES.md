# Comptes, sessions et rôles (étape 3)

## Deux façons d'entrer

1. **Compte Google** (Supabase, PKCE), la façon normale. L'administrateur enregistre le Gmail du
   fermier pour sa ferme (tableau de bord, page Fermes et app mobile) ; à la première connexion, le
   serveur reconnaît l'adresse vérifiée par Google et relie le compte, sans code. La session est **chiffrée** (AES-256-GCM) dans AsyncStorage,
   la clé dans SecureStore (D07, `src/stockageChiffre.ts`). Sur le web, la session reste dans le
   stockage du navigateur.
2. **Code d'accès** (ancienne façon) : gardé dans le trousseau du téléphone (SecureStore).

Avant d'enregistrer une adresse de serveur, l'app appelle `GET /api/sante` (D03) : une adresse
fausse donne un message, rien n'est enregistré. Un lien `bftsim://connexion?serveur=…` vers un
autre serveur que celui déjà réglé demande une confirmation (D06).

## Garde de routes (B04)

`src/app/_layout.tsx` décide seul ce qui s'ouvre : sans session, accueil et connexion ; compte
Google non relié, « Votre compte n’est pas encore relié » ; sinon les écrans de la ferme. Un 401 ou un 403 « non relié »
venu de n'importe quel appel prévient la session (`surRefus` dans `src/api.ts`), qui se ferme
ou passe à ce message. Les écrans ne redirigent plus eux-mêmes.

## Renouvellement de la session (D08)

Le jeton Supabase se renouvelle tant que l'app est au premier plan (`startAutoRefresh`), s'arrête
en arrière-plan et reprend au retour (`AppState`). Après une heure en arrière-plan, le jeton
d'accès a expiré mais le jeton de rafraîchissement le remplace au retour : l'app reste connectée.
**Non essayé sur téléphone** (cloud sans émulateur).

## Déconnexion (D09)

Voulue : caches et saisies en attente effacés ; si des saisies attendent encore le réseau, un
dialogue le dit avant (« Des saisies attendent encore »). Subie (code désactivé, session expirée) :
le cache est vidé mais les saisies en attente sont gardées ; l'écran de connexion dit pourquoi.

## Changement de téléphone (D11)

Comportement voulu, écrit ici :
- la session Google se reprend sur le nouveau téléphone en se reconnectant avec Google ;
  le lien avec la ferme est sur le serveur, il n'y a pas à le refaire ;
- un code d'accès se saisit à nouveau ;
- les saisies **pas encore envoyées** sont seulement sur l'ancien téléphone : elles ne passent
  pas sur le nouveau. Le dialogue de déconnexion le dit. Conseil : ouvrir l'app sur l'ancien
  téléphone avec du réseau avant de changer.

**Non essayé sur deux appareils** (pas d'appareil dans le cloud).

## Rôles (X01)

`profils.role` : `eleveur` (défaut), `technicien`, `chercheur`, `admin`. La personne choisit
les trois premiers dans Profil (fonction SQL `choisir_role`) ; `admin` se donne à la main en SQL.
Une connexion par code a le rôle `eleveur`. Le rôle chercheur ne donne accès à aucune donnée de
ferme sans consentement (étape 12). Les onglets par rôle arrivent à l'étape 4.

## Supprimer mon compte (D10, S01)

Profil → « Supprimer mon compte » → confirmation. L'app : `DELETE /api/lier` (le serveur oublie
le lien), efface les photos de profil (API Storage), appelle `supprimer_mon_compte()` (efface
`auth.users`, et par cascade le profil et les liens « membre »), puis efface tout sur le téléphone.
Les fermes, bassins, mesures et photos de ferme restent. **À essayer par l'utilisateur** sur son
projet, après la migration `20261222120000_roles_suppression_compte.sql`.

## Clavier (D04)

Décision : garder `KeyboardAvoidingView`, avec `behavior="padding"` sur Android aussi (l'app est
bord à bord : la fenêtre ne se redimensionne plus, l'ancien réglage laissait les champs sous le
clavier). `react-native-keyboard-controller` n'est pas ajouté : un module natif de plus pour des
écrans à deux ou trois champs. À revoir si un formulaire long en a besoin (saisie du jour).
**À vérifier sur un téléphone Android.**
