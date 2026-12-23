-- Profil : prénom, date de naissance et qualification, modifiables par la personne elle-même.
alter table public.profils
  add column if not exists prenom        text check (char_length(prenom) <= 80),
  add column if not exists naissance     date check (naissance >= date '1900-01-01'),
  add column if not exists qualification text check (char_length(qualification) <= 120);

grant update (prenom, naissance, qualification) on public.profils to authenticated;
