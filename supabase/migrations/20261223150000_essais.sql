-- BFTSim, étape 13 : essais contrôlés d'un projet de recherche (X12).
--
-- À appliquer après 20261223090000_projets_consentements.sql, dans Supabase → SQL Editor.
--
-- Un essai décrit un protocole : bassins témoins et traités (alias du projet, « F-3A2C/B1 »),
-- traitement, grandeur suivie, fenêtre en jours du cycle et mesures prévues. Il ne contient
-- aucune donnée de ferme : l'analyse est calculée par le serveur BFTSim, qui relit les mesures
-- des fermes consentantes (et note l'accès au journal des fermes).
-- Droits : les membres du projet lisent et créent ; l'auteur ou le responsable modifie et
-- supprime ; plus de création ni de modification une fois le projet clos.

create table public.essais (
  id               uuid primary key default gen_random_uuid(),
  projet_id        uuid not null references public.projets (id) on delete cascade,
  titre            text not null check (char_length(titre) between 3 and 120),
  traitement       text not null default '' check (char_length(traitement) <= 500),
  variable         text not null check (variable ~ '^[a-z0-9_]{1,40}$'),
  temoins          text[] not null check (cardinality(temoins) between 1 and 50),
  traites          text[] not null check (cardinality(traites) between 1 and 50),
  j_debut          integer not null check (j_debut >= 0),
  j_fin            integer not null,
  mesures_prevues  text not null default '' check (char_length(mesures_prevues) <= 1000),
  cree_par         uuid references auth.users (id) on delete set null default auth.uid(),
  cree_le          timestamptz not null default now(),
  check (j_fin >= j_debut),
  check (not (temoins && traites))
);
create index essais_projet_idx on public.essais (projet_id);

alter table public.essais enable row level security;
revoke all on public.essais from anon, authenticated;
grant select, insert, update, delete on public.essais to authenticated;

create function public.projet_ouvert(p uuid) returns boolean
  language sql stable security definer set search_path = public as $$
    select exists (select 1 from public.projets where id = p and clos_le is null);
  $$;
revoke execute on function public.projet_ouvert(uuid) from public, anon;
grant execute on function public.projet_ouvert(uuid) to authenticated;

create policy essais_lire on public.essais for select to authenticated
  using (public.est_membre_projet(projet_id));
create policy essais_creer on public.essais for insert to authenticated
  with check (public.est_membre_projet(projet_id) and public.projet_ouvert(projet_id)
              and cree_par = auth.uid());
create policy essais_modifier on public.essais for update to authenticated
  using ((cree_par = auth.uid() or public.est_responsable_projet(projet_id))
         and public.projet_ouvert(projet_id))
  with check (public.est_membre_projet(projet_id));
create policy essais_supprimer on public.essais for delete to authenticated
  using (cree_par = auth.uid() or public.est_responsable_projet(projet_id));
