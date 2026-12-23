-- Fiche de l'éleveur : prénom, date de naissance et qualification, modifiables par la personne.
do $$
begin
  assert has_column_privilege('authenticated', 'public.profils', 'prenom', 'UPDATE'), 'prenom modifiable';
  assert has_column_privilege('authenticated', 'public.profils', 'naissance', 'UPDATE'), 'naissance modifiable';
  assert has_column_privilege('authenticated', 'public.profils', 'qualification', 'UPDATE'), 'qualification modifiable';
  begin
    update public.profils set naissance = date '1850-01-01' where false;
    insert into auth.users (id) values ('00000000-0000-0000-0000-0000000000e1');
    insert into public.profils (id, naissance) values ('00000000-0000-0000-0000-0000000000e1', date '1850-01-01');
    raise exception 'naissance en 1850 acceptée';
  exception when check_violation then null;
  end;
  raise notice 'Profil éleveur : colonnes et contrôles OK';
end $$;
