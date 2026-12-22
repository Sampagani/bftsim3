-- Essais des migrations (rôle, suppression du compte, maj_par). Les lignes « doit échouer »
-- doivent afficher une ERROR ; voir supabase/README.md pour lancer.
\set ON_ERROR_STOP 0
insert into auth.users (id, email, raw_user_meta_data) values
 ('11111111-1111-1111-1111-111111111111','a@x','{"full_name":"Ali"}'),
 ('22222222-2222-2222-2222-222222222222','b@x','{}');
insert into public.fermes (id, serveur_ferme_id, nom) values ('33333333-3333-3333-3333-333333333333', 1, 'F1');
insert into public.membres (ferme_id, user_id) values ('33333333-3333-3333-3333-333333333333','11111111-1111-1111-1111-111111111111'),('33333333-3333-3333-3333-333333333333','22222222-2222-2222-2222-222222222222');
set role authenticated; set request.uid = '11111111-1111-1111-1111-111111111111';
select 'role défaut', role from public.profils;
update public.profils set role = 'admin';  -- doit échouer (droit de colonne)
select 'choisir admin'; select public.choisir_role('admin');  -- doit échouer
select 'choisir chercheur', public.choisir_role('chercheur');
select 'role lu', role from public.profils;
select 'profils visibles', count(*) from public.profils;
reset role; update public.profils set role='admin' where email='b@x'; set role authenticated;
set request.uid = '22222222-2222-2222-2222-222222222222';
select 'admin garde', public.choisir_role('eleveur');
set request.uid = '11111111-1111-1111-1111-111111111111';
select 'suppression', public.supprimer_mon_compte();
reset role;
select 'users restants', count(*) from auth.users;
select 'profils restants', count(*) from public.profils;
select 'membres restants', count(*) from public.membres;
select 'fermes restantes', count(*) from public.fermes;
set role anon; select public.supprimer_mon_compte(); -- doit échouer (pas de droit)
reset role; set role authenticated; set request.uid = ''; select public.supprimer_mon_compte(); -- session absente
-- maj_par fixé par la base (S02)
reset role; insert into auth.users (id, email) values ('44444444-4444-4444-4444-444444444444','c@x');
insert into public.membres (ferme_id, user_id) values ('33333333-3333-3333-3333-333333333333','44444444-4444-4444-4444-444444444444');
set role authenticated; set request.uid = '44444444-4444-4444-4444-444444444444';
update public.fermes set adresse = 'Route 1', maj_par = '22222222-2222-2222-2222-222222222222';
select 'maj_par = soi', maj_par = '44444444-4444-4444-4444-444444444444' as ok from public.fermes;
