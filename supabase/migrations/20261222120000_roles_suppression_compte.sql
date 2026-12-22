-- BFTSim, étape 3 : rôle de chaque compte et suppression du compte par son titulaire.
--
-- À appliquer après 20261219000000_profils_fermes.sql, dans Supabase → SQL Editor.
-- Tâches : X01 (rôle), S01 (supprimer_mon_compte), S03 (index, voir la fin).

-- ------------------------------------------------------------------------- rôle (X01)
-- éleveur     : suit ses bassins (par défaut) ;
-- technicien  : conseille une ou plusieurs fermes (mêmes écrans que l'éleveur pour l'instant) ;
-- chercheur   : voit les onglets de recherche ; il ne lit les données d'une ferme qu'avec son
--               consentement (tables de l'étape 12), jamais par ce seul rôle ;
-- admin       : donné seulement à la main, ici, par le propriétaire du projet.
alter table public.profils
  add column role text not null default 'eleveur'
  check (role in ('eleveur', 'technicien', 'chercheur', 'admin'));

-- Le rôle ne s'écrit pas par un simple UPDATE (la colonne reste hors du « grant update » de la
-- première migration) : la personne le choisit par cette fonction, qui refuse « admin » et ne
-- retire pas « admin » à un compte qui l'a déjà.
create function public.choisir_role(r text) returns text
language plpgsql security definer set search_path = '' as $$
declare
  actuel text;
begin
  if (select auth.uid()) is null then
    raise exception 'session absente' using errcode = '42501';
  end if;
  if r not in ('eleveur', 'technicien', 'chercheur') then
    raise exception 'rôle non permis : %', r using errcode = '22023';
  end if;
  select p.role into actuel from public.profils p where p.id = (select auth.uid());
  if actuel is null then
    raise exception 'profil introuvable' using errcode = 'P0002';
  end if;
  if actuel = 'admin' then
    return actuel;
  end if;
  update public.profils set role = r where id = (select auth.uid());
  return r;
end $$;
revoke execute on function public.choisir_role(text) from public, anon;
grant execute on function public.choisir_role(text) to authenticated;

-- Pour donner le rôle admin (à la main, dans le SQL Editor) :
--   update public.profils set role = 'admin' where email = '…';

-- ------------------------------------------------------------------------- suppression (S01, D10)
-- Efface le compte de la personne connectée : auth.users, et par cascade son profil et ses liens
-- « membre » (les fermes restent : elles appartiennent aussi au serveur BFTSim et aux autres
-- membres). Les photos de profil (espace « avatars ») sont effacées AVANT par l'app avec l'API
-- Storage : Supabase interdit d'effacer storage.objects en SQL. Les photos de ferme restent à la
-- ferme. Le serveur BFTSim désactive de son côté le lien du compte (DELETE /api/lier).
create function public.supprimer_mon_compte() returns void
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := (select auth.uid());
begin
  if moi is null then
    raise exception 'session absente' using errcode = '42501';
  end if;
  delete from auth.users where id = moi;
end $$;
revoke execute on function public.supprimer_mon_compte() from public, anon;
grant execute on function public.supprimer_mon_compte() to authenticated;

-- ------------------------------------------------------------------------- revue RLS (S02)
-- fermes.maj_par était écrit par l'app : un membre pouvait y mettre l'identifiant d'un autre.
-- Il est maintenant fixé par la base à la personne qui modifie (voir supabase/REVUE_RLS.md).
create function public.ferme_maj_par() returns trigger
language plpgsql set search_path = '' as $$
begin
  if (select auth.uid()) is not null then
    new.maj_par := (select auth.uid());
  end if;
  return new;
end $$;
create trigger fermes_maj_par before update on public.fermes
  for each row execute function public.ferme_maj_par();

-- ------------------------------------------------------------------------- index (S03)
-- membres(user_id) : index membres_user_idx, déjà créé par la première migration.
-- membres(ferme_id) : première colonne de la clé primaire (ferme_id, user_id), donc déjà indexée.
-- Rien à ajouter ; voir supabase/REVUE_RLS.md.
