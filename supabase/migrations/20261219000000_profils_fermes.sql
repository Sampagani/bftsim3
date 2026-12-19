-- BFTSim : comptes (connexion Google), profils, fermes, position et photos.
--
-- Répartition : Supabase garde les personnes, les fermes (nom, position, photos) et qui
-- appartient à quelle ferme. Le serveur BFTSim garde les bassins, les plans et les mesures.
-- Seul le serveur (clé secrète) crée les fermes et les liens « membre » : un éleveur relie
-- son compte Google à sa ferme en saisissant une fois le code d'accès donné par son conseiller.

-- ------------------------------------------------------------------------- tables
create table public.profils (
  id            uuid primary key references auth.users (id) on delete cascade,
  nom           text check (char_length(nom) <= 80),
  telephone     text check (char_length(telephone) <= 30),
  photo_google  text,                 -- photo du compte Google (adresse)
  photo_chemin  text,                 -- photo choisie dans l'app (espace « avatars »)
  position_lat  double precision check (position_lat between -90 and 90),
  position_lng  double precision check (position_lng between -180 and 180),
  position_le   timestamptz,
  cree_le       timestamptz not null default now(),
  maj_le        timestamptz not null default now()
);

create table public.fermes (
  id                uuid primary key default gen_random_uuid(),
  serveur_ferme_id  integer not null unique,   -- identifiant de la ferme sur le serveur BFTSim
  nom               text not null,
  lat               double precision check (lat between -90 and 90),
  lng               double precision check (lng between -180 and 180),
  adresse           text check (char_length(adresse) <= 200),
  photo_chemin      text,                      -- photo principale (espace « fermes »)
  maj_par           uuid references auth.users (id) on delete set null,
  maj_le            timestamptz not null default now()
);

create table public.membres (
  ferme_id  uuid not null references public.fermes (id) on delete cascade,
  user_id   uuid not null references auth.users (id) on delete cascade,
  role      text not null default 'eleveur' check (role in ('proprietaire', 'eleveur', 'conseiller')),
  lie_le    timestamptz not null default now(),
  primary key (ferme_id, user_id)
);
create index membres_user_idx on public.membres (user_id);

-- ------------------------------------------------------------------------- fonctions
create function public.est_membre(f uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.membres m where m.ferme_id = f and m.user_id = (select auth.uid()));
$$;
revoke execute on function public.est_membre(uuid) from public, anon;
grant execute on function public.est_membre(uuid) to authenticated;

-- Profil créé à la première connexion, avec le nom et la photo du compte Google.
create function public.nouveau_profil() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profils (id, nom, photo_google)
  values (new.id,
          left(coalesce(new.raw_user_meta_data ->> 'full_name', new.raw_user_meta_data ->> 'name'), 80),
          new.raw_user_meta_data ->> 'avatar_url')
  on conflict (id) do nothing;
  return new;
end $$;
revoke execute on function public.nouveau_profil() from public, anon, authenticated;
create trigger profil_a_la_creation after insert on auth.users
  for each row execute function public.nouveau_profil();

create function public.horodater() returns trigger
language plpgsql set search_path = '' as $$
begin
  new.maj_le := now();
  return new;
end $$;
create trigger profils_maj before update on public.profils for each row execute function public.horodater();
create trigger fermes_maj before update on public.fermes for each row execute function public.horodater();

-- ------------------------------------------------------------------------- droits
alter table public.profils enable row level security;
alter table public.fermes  enable row level security;
alter table public.membres enable row level security;

revoke all on public.profils, public.fermes, public.membres from anon;
revoke all on public.profils, public.fermes, public.membres from authenticated;

-- Profil : chacun lit et modifie le sien.
grant select, update (nom, telephone, photo_chemin, position_lat, position_lng, position_le)
  on public.profils to authenticated;
create policy "profil : lire le sien" on public.profils for select to authenticated
  using (id = (select auth.uid()));
create policy "profil : modifier le sien" on public.profils for update to authenticated
  using (id = (select auth.uid())) with check (id = (select auth.uid()));

-- Ferme : les membres la lisent et règlent position, adresse et photo ; ni le nom ni le lien
-- avec le serveur ne se changent depuis l'app.
grant select, update (lat, lng, adresse, photo_chemin, maj_par) on public.fermes to authenticated;
create policy "ferme : lire si membre" on public.fermes for select to authenticated
  using (public.est_membre(id));
create policy "ferme : modifier si membre" on public.fermes for update to authenticated
  using (public.est_membre(id)) with check (public.est_membre(id));

-- Membres : chacun voit ses propres liens.
grant select on public.membres to authenticated;
create policy "membres : voir les siens" on public.membres for select to authenticated
  using (user_id = (select auth.uid()));

-- ------------------------------------------------------------------------- photos
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types) values
  ('avatars', 'avatars', false, 5242880,  array['image/jpeg', 'image/png', 'image/webp']),
  ('fermes',  'fermes',  false, 10485760, array['image/jpeg', 'image/png', 'image/webp'])
on conflict (id) do nothing;

-- avatars/<id de la personne>/…
create policy "avatars : lire le sien" on storage.objects for select to authenticated
  using (bucket_id = 'avatars' and (storage.foldername(name))[1] = (select auth.uid())::text);
create policy "avatars : ajouter le sien" on storage.objects for insert to authenticated
  with check (bucket_id = 'avatars' and (storage.foldername(name))[1] = (select auth.uid())::text);
create policy "avatars : remplacer le sien" on storage.objects for update to authenticated
  using (bucket_id = 'avatars' and (storage.foldername(name))[1] = (select auth.uid())::text);
create policy "avatars : supprimer le sien" on storage.objects for delete to authenticated
  using (bucket_id = 'avatars' and (storage.foldername(name))[1] = (select auth.uid())::text);

-- fermes/<id de la ferme>/…
create policy "fermes : lire si membre" on storage.objects for select to authenticated
  using (bucket_id = 'fermes' and exists (select 1 from public.membres m
         where m.ferme_id::text = (storage.foldername(name))[1] and m.user_id = (select auth.uid())));
create policy "fermes : ajouter si membre" on storage.objects for insert to authenticated
  with check (bucket_id = 'fermes' and exists (select 1 from public.membres m
         where m.ferme_id::text = (storage.foldername(name))[1] and m.user_id = (select auth.uid())));
create policy "fermes : supprimer si membre" on storage.objects for delete to authenticated
  using (bucket_id = 'fermes' and exists (select 1 from public.membres m
         where m.ferme_id::text = (storage.foldername(name))[1] and m.user_id = (select auth.uid())));
