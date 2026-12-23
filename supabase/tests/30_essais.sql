-- Essais de l'étape 13 (essais contrôlés). À lancer après tests/20 dans la même base.
-- Les lignes « doit échouer » doivent afficher une ERROR ; chaque « attendu » dit la valeur juste.
\set ON_ERROR_STOP 0
set role authenticated;

-- Le projet de tests/20 est clos : c1 en crée un autre, y ajoute c2 ; la ferme de e1 le rejoint.
set request.uid = 'c1000000-0000-0000-0000-000000000001';
insert into public.projets (titre) values ('Probiotique 2027');
reset role; create temp table p2 as select id, code from public.projets where titre = 'Probiotique 2027';
grant select on p2 to authenticated; set role authenticated;
select 'ajout c2', public.ajouter_chercheur((select id from p2), 'c2@x');
set request.uid = 'e1000000-0000-0000-0000-000000000001';
select 'rejoint', public.rejoindre_projet((select code from p2), 'f1000000-0000-0000-0000-000000000001') is not null;
set request.uid = 'c1000000-0000-0000-0000-000000000001';
select 'attendu 0 essai au départ', count(*) from public.essais;
insert into public.essais (projet_id, titre, variable, temoins, traites, j_debut, j_fin)
  select id, 'Probiotique', 'o2', '{F-AAAA/B1}', '{F-AAAA/B2}', 0, 30 from p2
  returning 'créé', titre;
insert into public.essais (projet_id, titre, variable, temoins, traites, j_debut, j_fin)
  select id, 'Mêmes bassins', 'o2', '{F-AAAA/B1}', '{F-AAAA/B1}', 0, 30 from p2;  -- doit échouer (témoin = traité)
insert into public.essais (projet_id, titre, variable, temoins, traites, j_debut, j_fin)
  select id, 'Fin avant début', 'o2', '{F-AAAA/B1}', '{F-AAAA/B2}', 10, 3 from p2;  -- doit échouer (fenêtre)

-- Un éleveur (même participant) ne voit pas les essais ; un non-membre non plus.
set request.uid = 'e1000000-0000-0000-0000-000000000001';
select 'attendu 0 essai (éleveur)', count(*) from public.essais;
insert into public.essais (projet_id, titre, variable, temoins, traites, j_debut, j_fin)
  values ((select id from p2), 'Éleveur', 'o2', '{a}', '{b}', 0, 1);  -- doit échouer
set request.uid = 'e3000000-0000-0000-0000-000000000003';
select 'attendu 0 essai (inconnu)', count(*) from public.essais;

-- c2, membre non responsable : lit, mais ne modifie pas l'essai de c1.
set request.uid = 'c2000000-0000-0000-0000-000000000002';
select 'attendu 1 essai (membre)', count(*) from public.essais;
update public.essais set titre = 'Changé par c2';
select 'attendu Probiotique', titre from public.essais;
-- c1 le modifie ; une fois le projet clos, plus de création ni de modification.
set request.uid = 'c1000000-0000-0000-0000-000000000001';
update public.essais set mesures_prevues = 'O2 matin et soir' returning 'modifié', mesures_prevues;
reset role; update public.projets set clos_le = now() where id = (select id from p2); set role authenticated;
set request.uid = 'c1000000-0000-0000-0000-000000000001';
update public.essais set titre = 'Après clôture' returning 'attendu aucune ligne';
select 'attendu Probiotique (projet clos)', titre from public.essais;
insert into public.essais (projet_id, titre, variable, temoins, traites, j_debut, j_fin)
  select id, 'Trop tard', 'o2', '{x}', '{y}', 0, 1 from p2;  -- doit échouer (projet clos)
reset role;
