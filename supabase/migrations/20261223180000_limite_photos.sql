-- S06 : taille et type des photos limités par Storage lui-même (pas seulement par l'app).
-- L'app compresse chaque photo sous 300 Ko (src/photos.ts) ; 2 Mo laisse de la marge et refuse
-- une photo brute de téléphone (5 Mo et plus). Types : JPEG, PNG, WebP seulement.
-- À appliquer dans le SQL Editor après les migrations précédentes. Rejouable.
update storage.buckets
   set file_size_limit = 2097152,
       allowed_mime_types = array['image/jpeg', 'image/png', 'image/webp']
 where id in ('avatars', 'fermes');
