-- S06 : une photo de 5 Mo est refusée (taille max de l'espace sous 5 Mo), une photo compressée passe.
do $$
declare lim bigint; types text[];
begin
  select file_size_limit, allowed_mime_types into lim, types from storage.buckets where id = 'avatars';
  assert lim = 2097152, 'avatars : limite attendue 2 Mo';
  assert 5 * 1000 * 1000 > lim, 'une photo de 5 Mo doit dépasser la limite';
  assert 300 * 1024 <= lim, 'une photo compressée (300 Ko) doit passer';
  assert types = array['image/jpeg', 'image/png', 'image/webp'], 'types limités';
  select file_size_limit into lim from storage.buckets where id = 'fermes';
  assert lim = 2097152, 'fermes : limite attendue 2 Mo';
  raise notice 'S06 : limites des photos OK';
end $$;
