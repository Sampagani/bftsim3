-- Essais de l'étape 12 (projets, consentements, journal des accès). Les lignes « doit échouer »
-- doivent afficher une ERROR ; chaque « attendu » dit la valeur juste. Voir supabase/README.md.
\set ON_ERROR_STOP 0
-- c1 chercheur responsable, c2 autre chercheur, e1 éleveur de F1, e2 éleveur de F2, x éleveur sans ferme.
insert into auth.users (id, email, raw_user_meta_data) values
 ('c1000000-0000-0000-0000-000000000001','c1@x','{"full_name":"Dr Amel"}'),
 ('c2000000-0000-0000-0000-000000000002','c2@x','{"full_name":"Dr Karim"}'),
 ('e1000000-0000-0000-0000-000000000001','e1@x','{"full_name":"Salah"}'),
 ('e2000000-0000-0000-0000-000000000002','e2@x','{"full_name":"Nadia"}'),
 ('e3000000-0000-0000-0000-000000000003','x@x','{}');
update public.profils set role = 'chercheur' where email in ('c1@x', 'c2@x');
insert into public.fermes (id, serveur_ferme_id, nom, lat, lng) values
 ('f1000000-0000-0000-0000-000000000001', 11, 'Ferme Salah', 36.7, 3.1),
 ('f2000000-0000-0000-0000-000000000002', 12, 'Ferme Nadia', 35.2, 1.4);
insert into public.membres (ferme_id, user_id) values
 ('f1000000-0000-0000-0000-000000000001','e1000000-0000-0000-0000-000000000001'),
 ('f2000000-0000-0000-0000-000000000002','e2000000-0000-0000-0000-000000000002');

set role authenticated;
-- X03 : un éleveur ne crée pas de projet ; un chercheur oui, et en devient responsable.
set request.uid = 'e1000000-0000-0000-0000-000000000001';
insert into public.projets (titre) values ('Essai éleveur');  -- doit échouer (pas chercheur)
set request.uid = 'c1000000-0000-0000-0000-000000000001';
insert into public.projets (titre, objet) values ('Mélasse contre son', 'Comparer deux sources de carbone') returning 'créé', char_length(code) as longueur_code_8;
select 'attendu responsable', role from public.projet_membres;
reset role; create temp table t as select id, code from public.projets; grant select on t to authenticated; set role authenticated;

-- X03 : un autre chercheur ne voit pas ce projet tant qu'il n'est pas membre.
set request.uid = 'c2000000-0000-0000-0000-000000000002';
select 'attendu 0 projet', count(*) from public.projets;
select public.fermes_du_projet((select id from t));            -- doit échouer (pas membre)
select public.ajouter_chercheur((select id from t), 'c2@x');   -- doit échouer (pas responsable)

-- X02 : l'éleveur rejoint avec le code : consentement REFUSÉ par défaut.
set request.uid = 'e1000000-0000-0000-0000-000000000001';
select 'rejoint', public.rejoindre_projet(lower((select code from t)), 'f1000000-0000-0000-0000-000000000001') is not null;
select public.rejoindre_projet((select code from t), 'f2000000-0000-0000-0000-000000000002');  -- doit échouer (pas sa ferme)
select 'attendu f (refus par défaut)', accorde from public.consentements;
select 'attendu 1 projet vu par l’éleveur', count(*) from public.projets;
update public.consentements set accorde = true;                -- doit échouer (pas de droit direct)
select 'attendu f', accorde from public.consentements;

set request.uid = 'e2000000-0000-0000-0000-000000000002';
select 'rejoint F2', public.rejoindre_projet((select code from t), 'f2000000-0000-0000-0000-000000000002') is not null;
select 'attendu 1 (ses lignes seulement)', count(*) from public.consentements;
select 'consenti F2', public.decider_consentement((select id from t), 'f2000000-0000-0000-0000-000000000002', true);

-- Le chercheur voit des alias, jamais le nom ni la position.
set request.uid = 'c1000000-0000-0000-0000-000000000001';
select 'fermes du projet', alias ~ '^F-[0-9A-F]{4}$' as alias_ok, accorde from public.fermes_du_projet((select id from t)) order by accorde;
select 'attendu 0 (pas de lecture directe)', count(*) from public.projet_fermes;
select 'attendu 0 ferme visible', count(*) from public.fermes;
select 'ajout c2', public.ajouter_chercheur((select id from t), 'C2@X ');
select public.ajouter_chercheur((select id from t), 'e1@x');  -- doit échouer (pas chercheur)

-- Accès aux données : seule F2 (consentante) est rendue, et l'accès est noté.
select 'ouvrir', serveur_ferme_id as attendu_12, alias from public.ouvrir_donnees((select id from t), 'consulter', 'mesures');
select public.ouvrir_donnees((select id from t), 'effacer');   -- doit échouer (action inconnue)
set request.uid = 'e1000000-0000-0000-0000-000000000001';
select public.ouvrir_donnees((select id from t), 'consulter');  -- doit échouer (pas chercheur membre)

-- X19 : chaque éleveur voit les accès à sa ferme, et seulement ceux-là.
select 'attendu 0 accès pour F1', count(*) from public.journal_acces_donnees;
set request.uid = 'e2000000-0000-0000-0000-000000000002';
select 'accès vus par F2', qui, action, quoi from public.journal_acces_donnees;
insert into public.journal_acces_donnees (projet_titre, ferme_id, qui, action) values ('x', 'f2000000-0000-0000-0000-000000000002', 'x', 'consulter'); -- doit échouer
delete from public.journal_acces_donnees;                       -- aucun droit : 0 ligne ou erreur
select 'attendu 1 (toujours là)', count(*) from public.journal_acces_donnees;

-- Révocation : après le retrait, plus rien n'est rendu (et rien n'est noté).
select 'retrait F2', public.decider_consentement((select id from t), 'f2000000-0000-0000-0000-000000000002', false);
set request.uid = 'c2000000-0000-0000-0000-000000000002';
select 'attendu 0 ferme après retrait', count(*) from public.ouvrir_donnees((select id from t), 'exporter', 'csv');
select 'accès du projet (vu par c2)', count(*) as attendu_1 from public.acces_du_projet((select id from t));
select 'membres', nom, role from public.membres_du_projet((select id from t));
update public.projets set titre = 'Pris par c2';                -- 0 ligne (pas responsable)
delete from public.projet_membres where role = 'responsable';  -- 0 ligne (on ne retire pas le responsable)

-- L'éleveur voit sa participation (titre, responsable) ; il quitte : le journal reste.
set request.uid = 'e2000000-0000-0000-0000-000000000002';
select 'participation', titre, responsable, ferme, accorde from public.mes_participations();
select 'quitte', public.quitter_projet((select id from t), 'f2000000-0000-0000-0000-000000000002');
select 'attendu 0 participation', count(*) from public.mes_participations();
select 'attendu 1 accès gardé', count(*) from public.journal_acces_donnees;

-- Projet clos : plus de code, plus d'accès.
set request.uid = 'c1000000-0000-0000-0000-000000000001';
update public.projets set clos_le = now();
select public.ouvrir_donnees((select id from t), 'consulter');  -- doit échouer (projet clos)
set request.uid = 'e2000000-0000-0000-0000-000000000002';
select public.rejoindre_projet((select code from t), 'f2000000-0000-0000-0000-000000000002');  -- doit échouer (clos)
set role anon;
select count(*) from public.projets;                            -- doit échouer (anon)
reset role;
