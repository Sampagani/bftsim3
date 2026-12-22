# Supabase — BFTSim

Le projet Supabase de l'app est sur le compte de l'utilisateur. Claude n'y a pas accès : chaque
changement de base est un nouveau fichier dans `migrations/`, que l'utilisateur colle dans
**Supabase → SQL Editor**, dans l'ordre des noms.

| Fichier | Contenu | Étape |
|---|---|---|
| `migrations/20261219000000_profils_fermes.sql` | profils, fermes, membres, photos | avant le plan |
| `migrations/20261222120000_roles_suppression_compte.sql` | `profils.role`, `choisir_role()`, `supprimer_mon_compte()`, `maj_par` fixé par la base | 3 |

Revue des droits : [`REVUE_RLS.md`](REVUE_RLS.md).

## Essayer les migrations sans Supabase

`tests/00_stub_supabase.sql` imite le strict nécessaire (rôles `anon` et `authenticated`,
`auth.users`, `auth.uid()` lu dans `request.uid`, `storage`). Avec un Postgres 16 local :

```bash
createdb essai
psql -d essai -v ON_ERROR_STOP=1 -f tests/00_stub_supabase.sql -f migrations/20261219000000_profils_fermes.sql -f migrations/20261222120000_roles_suppression_compte.sql
psql -d essai -f tests/10_roles_suppression.sql
```

Ce n'est pas Supabase : les déclencheurs de `auth.users` et l'API Storage réels ne sont essayés
que sur le vrai projet.
