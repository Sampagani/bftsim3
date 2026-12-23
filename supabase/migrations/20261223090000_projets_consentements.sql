-- BFTSim, étape 12 : projets de recherche, consentements des fermes, journal des accès aux données.
--
-- À appliquer après 20261222120000_roles_suppression_compte.sql, dans Supabase → SQL Editor.
-- Tâches : X02 (consentements), X03 (projets, membres, fermes), X19 (journal des accès).
--
-- Principe :
-- 1. un chercheur crée un projet ; il reçoit un code de projet (8 caractères) ;
-- 2. il donne ce code à l'éleveur (de vive voix, par message) ; l'éleveur le saisit dans l'app :
--    sa ferme rejoint le projet, avec un consentement REFUSÉ par défaut ;
-- 3. l'éleveur accepte (ou non) le partage ; il peut le retirer à tout moment ;
-- 4. le chercheur ne voit jamais le nom ni la position d'une ferme : seulement un alias
--    (« F-3A2C », propre au projet) et l'état du consentement ;
-- 5. les données passent par le serveur BFTSim, qui appelle ouvrir_donnees() avec la session du
--    chercheur : la fonction vérifie qu'il est membre du projet, note l'accès dans
--    journal_acces_donnees (une ligne par ferme), et ne rend que les fermes consentantes.
--    L'éleveur voit ce journal pour sa ferme.

-- ------------------------------------------------------------------------- tables
create table public.projets (
  id        uuid primary key default gen_random_uuid(),
  titre     text not null check (char_length(titre) between 3 and 120),
  objet     text not null default '' check (char_length(objet) <= 2000),
  code      text not null unique default upper(substr(md5(gen_random_uuid()::text), 1, 8)),
  cree_par  uuid references auth.users (id) on delete set null default auth.uid(),
  cree_le   timestamptz not null default now(),
  clos_le   timestamptz            -- projet clos : plus d'accès aux données
);

create table public.projet_membres (
  projet_id  uuid not null references public.projets (id) on delete cascade,
  user_id    uuid not null references auth.users (id) on delete cascade,
  role       text not null default 'chercheur' check (role in ('responsable', 'chercheur')),
  ajoute_le  timestamptz not null default now(),
  primary key (projet_id, user_id)
);
create index projet_membres_user_idx on public.projet_membres (user_id);

create table public.projet_fermes (
  projet_id   uuid not null references public.projets (id) on delete cascade,
  ferme_id    uuid not null references public.fermes (id) on delete cascade,
  rejoint_par uuid references auth.users (id) on delete set null,
  rejoint_le  timestamptz not null default now(),
  primary key (projet_id, ferme_id)
);
create index projet_fermes_ferme_idx on public.projet_fermes (ferme_id);

-- X02 : une ligne par ferme et par projet ; « accorde » est faux tant que l'éleveur n'a pas dit oui.
create table public.consentements (
  projet_id   uuid not null,
  ferme_id    uuid not null,
  accorde     boolean not null default false,
  decide_par  uuid references auth.users (id) on delete set null,
  decide_le   timestamptz,
  primary key (projet_id, ferme_id),
  foreign key (projet_id, ferme_id) references public.projet_fermes (projet_id, ferme_id) on delete cascade
);

-- X19 : gardé même si le projet est supprimé (titre recopié) ; effacé avec la ferme.
create table public.journal_acces_donnees (
  id           bigint generated always as identity primary key,
  projet_id    uuid references public.projets (id) on delete set null,
  projet_titre text not null,
  ferme_id     uuid not null references public.fermes (id) on delete cascade,
  user_id      uuid references auth.users (id) on delete set null,
  qui          text not null,       -- nom du chercheur au moment de l'accès
  action       text not null check (action in ('consulter', 'exporter')),
  quoi         text not null default '' check (char_length(quoi) <= 200),
  le           timestamptz not null default now()
);
create index journal_acces_ferme_idx on public.journal_acces_donnees (ferme_id, le desc);
create index journal_acces_projet_idx on public.journal_acces_donnees (projet_id, le desc);

-- ------------------------------------------------------------------------- fonctions d'aide
create function public.est_membre_projet(p uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.projet_membres m where m.projet_id = p and m.user_id = (select auth.uid()));
$$;

create function public.est_responsable_projet(p uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.projet_membres m
                 where m.projet_id = p and m.user_id = (select auth.uid()) and m.role = 'responsable');
$$;

-- Une de mes fermes participe au projet (l'éleveur voit le titre et l'objet du projet).
create function public.ma_ferme_dans_projet(p uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.projet_fermes pf join public.membres m on m.ferme_id = pf.ferme_id
                 where pf.projet_id = p and m.user_id = (select auth.uid()));
$$;

create function public.est_chercheur() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profils p
                 where p.id = (select auth.uid()) and p.role in ('chercheur', 'admin'));
$$;

-- Alias d'une ferme dans un projet : le même pour le serveur et l'app, différent d'un projet à l'autre
-- (on ne peut pas suivre une ferme d'un projet à l'autre).
create function public.alias_ferme(p uuid, f uuid) returns text
language sql immutable set search_path = '' as $$
  select 'F-' || upper(substr(md5(p::text || ':' || f::text), 1, 4));
$$;

revoke execute on function public.est_membre_projet(uuid), public.est_responsable_projet(uuid),
  public.ma_ferme_dans_projet(uuid), public.est_chercheur(), public.alias_ferme(uuid, uuid) from public, anon;
grant execute on function public.est_membre_projet(uuid), public.est_responsable_projet(uuid),
  public.ma_ferme_dans_projet(uuid), public.est_chercheur(), public.alias_ferme(uuid, uuid) to authenticated;

-- Le créateur d'un projet en devient le responsable.
create function public.projet_cree() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  insert into public.projet_membres (projet_id, user_id, role) values (new.id, new.cree_par, 'responsable');
  return new;
end $$;
revoke execute on function public.projet_cree() from public, anon, authenticated;
create trigger projet_responsable after insert on public.projets
  for each row execute function public.projet_cree();

-- ------------------------------------------------------------------------- actions (RPC)
-- Chercheur : ajoute un autre chercheur (par l'adresse de son compte) à un projet dont il est responsable.
create function public.ajouter_chercheur(p uuid, adresse text) returns void
language plpgsql security definer set search_path = '' as $$
declare
  u uuid;
begin
  if not public.est_responsable_projet(p) then
    raise exception 'réservé au responsable du projet' using errcode = '42501';
  end if;
  select pr.id into u from public.profils pr
   where lower(pr.email) = lower(trim(adresse)) and pr.role in ('chercheur', 'admin');
  if u is null then
    raise exception 'aucun compte chercheur avec cette adresse' using errcode = 'P0002';
  end if;
  insert into public.projet_membres (projet_id, user_id) values (p, u) on conflict do nothing;
end $$;

-- Éleveur : sa ferme rejoint le projet du code ; consentement refusé tant qu'il n'a pas dit oui.
create function public.rejoindre_projet(code_projet text, ferme uuid) returns uuid
language plpgsql security definer set search_path = '' as $$
declare
  p uuid;
begin
  if not public.est_membre(ferme) then
    raise exception 'vous n’êtes pas membre de cette ferme' using errcode = '42501';
  end if;
  select id into p from public.projets
   where code = upper(trim(code_projet)) and clos_le is null;
  if p is null then
    raise exception 'code de projet inconnu ou projet clos' using errcode = 'P0002';
  end if;
  insert into public.projet_fermes (projet_id, ferme_id, rejoint_par) values (p, ferme, (select auth.uid()))
    on conflict do nothing;
  insert into public.consentements (projet_id, ferme_id) values (p, ferme) on conflict do nothing;
  return p;
end $$;

-- Éleveur : accorde ou retire le partage (révocable à tout moment).
create function public.decider_consentement(p uuid, ferme uuid, oui boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not public.est_membre(ferme) then
    raise exception 'vous n’êtes pas membre de cette ferme' using errcode = '42501';
  end if;
  update public.consentements
     set accorde = oui, decide_par = (select auth.uid()), decide_le = now()
   where projet_id = p and ferme_id = ferme;
  if not found then
    raise exception 'cette ferme ne participe pas à ce projet' using errcode = 'P0002';
  end if;
end $$;

-- Éleveur : quitte le projet (le consentement part avec ; le journal des accès reste).
create function public.quitter_projet(p uuid, ferme uuid) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not public.est_membre(ferme) then
    raise exception 'vous n’êtes pas membre de cette ferme' using errcode = '42501';
  end if;
  delete from public.projet_fermes where projet_id = p and ferme_id = ferme;
end $$;

-- Chercheur : fermes du projet, sans nom ni position (alias seulement).
create function public.fermes_du_projet(p uuid)
returns table (alias text, accorde boolean, rejoint_le timestamptz, decide_le timestamptz)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.est_membre_projet(p) then
    raise exception 'réservé aux membres du projet' using errcode = '42501';
  end if;
  return query
    select public.alias_ferme(pf.projet_id, pf.ferme_id), coalesce(c.accorde, false), pf.rejoint_le, c.decide_le
      from public.projet_fermes pf
      left join public.consentements c on c.projet_id = pf.projet_id and c.ferme_id = pf.ferme_id
     where pf.projet_id = p
     order by pf.rejoint_le;
end $$;

-- Chercheur : membres du projet (nom et rôle).
create function public.membres_du_projet(p uuid)
returns table (nom text, role text, ajoute_le timestamptz, moi boolean)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.est_membre_projet(p) then
    raise exception 'réservé aux membres du projet' using errcode = '42501';
  end if;
  return query
    select coalesce(pr.nom, 'Chercheur'), m.role, m.ajoute_le, m.user_id = (select auth.uid())
      from public.projet_membres m left join public.profils pr on pr.id = m.user_id
     where m.projet_id = p
     order by m.ajoute_le;
end $$;

-- Éleveur : projets auxquels participent ses fermes, avec l'état du consentement.
create function public.mes_participations()
returns table (projet_id uuid, titre text, objet text, responsable text, ferme_id uuid, ferme text,
               accorde boolean, rejoint_le timestamptz, decide_le timestamptz, clos boolean)
language sql stable security definer set search_path = '' as $$
  select pj.id, pj.titre, pj.objet, coalesce(pr.nom, 'Chercheur'), pf.ferme_id, f.nom,
         coalesce(c.accorde, false), pf.rejoint_le, c.decide_le, pj.clos_le is not null
    from public.projet_fermes pf
    join public.membres m on m.ferme_id = pf.ferme_id and m.user_id = (select auth.uid())
    join public.projets pj on pj.id = pf.projet_id
    join public.fermes f on f.id = pf.ferme_id
    left join public.profils pr on pr.id = pj.cree_par
    left join public.consentements c on c.projet_id = pf.projet_id and c.ferme_id = pf.ferme_id
   order by pf.rejoint_le desc;
$$;

-- Serveur BFTSim, avec la session du chercheur : vérifie, note l'accès, rend les fermes consentantes.
-- Le serveur ne livre les données qu'après cet appel : pas de données sans ligne au journal.
create function public.ouvrir_donnees(p uuid, action text, quoi text default '')
returns table (serveur_ferme_id integer, alias text)
language plpgsql security definer set search_path = '' as $$
declare
  t text;
  nom text;
begin
  if action not in ('consulter', 'exporter') then
    raise exception 'action inconnue : %', action using errcode = '22023';
  end if;
  if not public.est_membre_projet(p) or not public.est_chercheur() then
    raise exception 'réservé aux chercheurs membres du projet' using errcode = '42501';
  end if;
  select pj.titre into t from public.projets pj where pj.id = p and pj.clos_le is null;
  if t is null then
    raise exception 'projet clos' using errcode = 'P0002';
  end if;
  select coalesce(pr.nom, pr.email, 'Chercheur') into nom from public.profils pr where pr.id = (select auth.uid());
  insert into public.journal_acces_donnees (projet_id, projet_titre, ferme_id, user_id, qui, action, quoi)
    select p, t, c.ferme_id, (select auth.uid()), nom, action, left(coalesce(quoi, ''), 200)
      from public.consentements c where c.projet_id = p and c.accorde;
  return query
    select f.serveur_ferme_id, public.alias_ferme(p, f.id)
      from public.consentements c join public.fermes f on f.id = c.ferme_id
     where c.projet_id = p and c.accorde
     order by 2;
end $$;

revoke execute on function public.ajouter_chercheur(uuid, text), public.rejoindre_projet(text, uuid),
  public.decider_consentement(uuid, uuid, boolean), public.quitter_projet(uuid, uuid),
  public.fermes_du_projet(uuid), public.membres_du_projet(uuid), public.mes_participations(),
  public.ouvrir_donnees(uuid, text, text) from public, anon;
grant execute on function public.ajouter_chercheur(uuid, text), public.rejoindre_projet(text, uuid),
  public.decider_consentement(uuid, uuid, boolean), public.quitter_projet(uuid, uuid),
  public.fermes_du_projet(uuid), public.membres_du_projet(uuid), public.mes_participations(),
  public.ouvrir_donnees(uuid, text, text) to authenticated;

-- ------------------------------------------------------------------------- droits (RLS)
alter table public.projets               enable row level security;
alter table public.projet_membres        enable row level security;
alter table public.projet_fermes         enable row level security;
alter table public.consentements         enable row level security;
alter table public.journal_acces_donnees enable row level security;

revoke all on public.projets, public.projet_membres, public.projet_fermes, public.consentements,
  public.journal_acces_donnees from anon, authenticated;

-- Projets : lus par leur créateur (dès l'insertion, avant le déclencheur), leurs membres et les
-- éleveurs dont une ferme participe ; créés par un
-- chercheur (dont il devient responsable) ; titre, objet et clôture changés par le responsable.
grant select, insert (titre, objet), update (titre, objet, clos_le), delete on public.projets to authenticated;
create policy "projets : lire si membre ou ferme participante" on public.projets for select to authenticated
  using (cree_par = (select auth.uid()) or public.est_membre_projet(id) or public.ma_ferme_dans_projet(id));
create policy "projets : créer si chercheur" on public.projets for insert to authenticated
  with check (public.est_chercheur() and cree_par = (select auth.uid()));
create policy "projets : modifier si responsable" on public.projets for update to authenticated
  using (public.est_responsable_projet(id)) with check (public.est_responsable_projet(id));
create policy "projets : supprimer si responsable" on public.projets for delete to authenticated
  using (public.est_responsable_projet(id));

-- Membres : vus par les membres du projet ; on se retire soi-même, le responsable retire les autres.
grant select, delete on public.projet_membres to authenticated;
create policy "membres projet : lire si membre" on public.projet_membres for select to authenticated
  using (public.est_membre_projet(projet_id));
create policy "membres projet : se retirer ou retirer (responsable)" on public.projet_membres for delete to authenticated
  using (user_id = (select auth.uid()) or (public.est_responsable_projet(projet_id) and role <> 'responsable'));

-- Fermes du projet et consentements : pas de lecture directe par les chercheurs (ferme_id mène au
-- nom) ; ils passent par fermes_du_projet(). Les éleveurs lisent les lignes de leurs fermes.
grant select on public.projet_fermes, public.consentements to authenticated;
create policy "projet_fermes : lire les siennes" on public.projet_fermes for select to authenticated
  using (public.est_membre(ferme_id));
create policy "consentements : lire les siens" on public.consentements for select to authenticated
  using (public.est_membre(ferme_id));

-- Journal des accès : l'éleveur voit les accès à ses fermes ; les membres du projet voient ceux du
-- projet (sans ferme_id utile : seulement l'alias, par la vue ci-dessous). Personne n'y écrit
-- directement : seul ouvrir_donnees() y ajoute des lignes.
grant select on public.journal_acces_donnees to authenticated;
create policy "journal accès : lire ceux de ma ferme" on public.journal_acces_donnees for select to authenticated
  using (public.est_membre(ferme_id));

create function public.acces_du_projet(p uuid)
returns table (le timestamptz, qui text, action text, quoi text, alias text)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.est_membre_projet(p) then
    raise exception 'réservé aux membres du projet' using errcode = '42501';
  end if;
  return query
    select j.le, j.qui, j.action, j.quoi, public.alias_ferme(p, j.ferme_id)
      from public.journal_acces_donnees j where j.projet_id = p
     order by j.le desc limit 200;
end $$;
revoke execute on function public.acces_du_projet(uuid) from public, anon;
grant execute on function public.acces_du_projet(uuid) to authenticated;
