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
| 3 | `choisir_role('chercheur')` est libre : n'importe qui peut se dire chercheur. | moyenne | **tenu à l'étape 12** : le rôle seul n'ouvre rien. Il faut aussi être membre du projet (ajouté par son responsable) et que la ferme ait accepté ; chaque lecture est notée au journal que la ferme voit. |
| 4 | Supabase donne par défaut les droits des **nouvelles** tables à `anon` et `authenticated`. | à surveiller | chaque migration future commence par `revoke all … from anon, authenticated` puis donne le strict nécessaire. |
| 5 | Un membre ne voit pas les autres membres de sa ferme. | voulu | à ouvrir (lecture seule, même ferme) quand l'écran « équipe » existera. |
| 6 | Effacer un compte ne retire pas sa ligne `comptes_ferme` côté serveur BFTSim. | faible (le jeton n'est plus valide) | l'app appelle `DELETE /api/lier` avant `supprimer_mon_compte()`. |

## Étape 12 : projets et consentements (X02, X03, X19)

| Table | Lecture | Écriture |
|---|---|---|
| `projets` | créateur, membres du projet, membres d'une ferme participante | création : rôle chercheur ou admin ; modification et suppression : responsable |
| `projet_membres` | membres du même projet | ajout par `ajouter_chercheur()` (responsable) ; retrait de soi, ou d'un non-responsable par le responsable |
| `projet_fermes`, `consentements` | membres de **la ferme** seulement (le chercheur n'y a pas accès) | `rejoindre_projet()`, `decider_consentement()`, `quitter_projet()` : membres de la ferme |
| `journal_acces_donnees` | membres de la ferme concernée | aucune écriture directe : seule `ouvrir_donnees()` écrit |

- Le chercheur ne voit les fermes que par `fermes_du_projet()` : alias `F-XXXX` (md5 du projet et de la ferme), accord, dates. Ni nom, ni position, ni identifiant.
- Refus par défaut : rejoindre un projet ne partage rien. Retirer l'accord coupe toute nouvelle lecture ; quitter le projet efface le consentement, le journal reste.
- Projet clos : `ouvrir_donnees()` refuse ; les fermes gardent leur journal.
- `anon` n'a aucun droit sur ces tables et fonctions.
- Test : `tests/20_projets_consentements.sql` (deux chercheurs, deux éleveurs), essayé sur Postgres 16 local.

## Étape 13 : essais (X12)

| Table | Lecture | Écriture |
|---|---|---|
| `essais` | membres du projet (`est_membre_projet`) | création : membre, projet ouvert, `cree_par = auth.uid()` ; modification : auteur ou responsable, projet ouvert ; suppression : auteur ou responsable |

- L'essai ne contient que des alias `F-XXXX/bassin` : aucune donnée d'élevage. Les mesures sont lues par
  le serveur via `ouvrir_donnees()` (accord vérifié et noté au journal à chaque analyse).
- Contraintes : témoins et traités disjoints, 1 à 50 bassins par groupe, `j_fin >= j_debut`, grandeur en `[a-z0-9_]`.
- Éleveurs et `anon` : aucun essai visible. Projet clos : plus de création ni de modification.
- Test : `tests/30_essais.sql` (après `tests/20`), essayé sur Postgres 16 local.

## Index (tâche S03)

`membres(user_id)` : `membres_user_idx` existe. `membres(ferme_id)` : première colonne de la clé
primaire `(ferme_id, user_id)`, déjà indexée. Aucune migration nécessaire.
