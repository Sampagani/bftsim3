# Revue des droits Supabase (tâche S02) — 22/12/2026

Relu : `migrations/20261219000000_profils_fermes.sql`. Essais : `tests/` sur Postgres 16 local.

## Ce qui tient

| Objet | Droit | Constat |
|---|---|---|
| `profils` | lecture et modification de **son** profil | `anon` n'a rien. Le téléphone ne s'écrit pas depuis l'app (droit de colonne) : seul le déclencheur, après vérification SMS, le remplit. Le rôle (`role`, étape 3) suit la même règle : il passe par `choisir_role()`. |
| `fermes` | lecture et position, adresse, photo si membre | ni le nom ni `serveur_ferme_id` ne changent depuis l'app. |
| `membres` | lecture de ses propres liens | création seulement par le serveur (clé secrète). |
| `est_membre()` | `security definer`, `search_path = ''` | exécutable par `authenticated` seulement. |
| Storage `avatars` | dossier `<id de la personne>/` | lecture, ajout, remplacement, suppression limités à son dossier ; sans `with check`, l'`using` s'applique aussi à la nouvelle ligne. |
| Storage `fermes` | dossier `<id de la ferme>/` si membre | pas de remplacement (pas de politique `update`). |

## Trous trouvés

| # | Trou | Gravité | Suite |
|---|---|---|---|
| 1 | `fermes.maj_par` écrit par l'app : un membre pouvait y mettre l'identifiant d'un autre. | faible | **corrigé** : déclencheur `fermes_maj_par` (migration de l'étape 3). |
| 2 | Tout membre peut supprimer **toutes** les photos de la ferme. | moyenne | à restreindre au propriétaire ou à l'auteur quand les rôles de ferme serviront (étape 10, photos). |
| 3 | `choisir_role('chercheur')` est libre : n'importe qui peut se dire chercheur. | moyenne | sans danger tant que le rôle n'ouvre aucune donnée ; les données de recherche passeront par les consentements des fermes (étape 12, X02–X03), jamais par le rôle seul. |
| 4 | Supabase donne par défaut les droits des **nouvelles** tables à `anon` et `authenticated`. | à surveiller | chaque migration future commence par `revoke all … from anon, authenticated` puis donne le strict nécessaire. |
| 5 | Un membre ne voit pas les autres membres de sa ferme. | voulu | à ouvrir (lecture seule, même ferme) quand l'écran « équipe » existera. |
| 6 | Effacer un compte ne retire pas sa ligne `comptes_ferme` côté serveur BFTSim. | faible (le jeton n'est plus valide) | l'app appelle `DELETE /api/lier` avant `supprimer_mon_compte()`. |

## Index (tâche S03)

`membres(user_id)` : `membres_user_idx` existe. `membres(ferme_id)` : première colonne de la clé
primaire `(ferme_id, user_id)`, déjà indexée. Aucune migration nécessaire.
