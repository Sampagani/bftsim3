Lis d'abord `AGENTS.md` et suis-le strictement.

Refais l'écran de connexion `src/app/(auth)/connexion.tsx` comme sur l'image jointe.

1. En haut : le logo sans rond (`LogoNu`), « BFTSim », la phrase et la photo de la ferme.
2. **Un seul bouton : « Se connecter avec Google ».** Pas de code d'accès, pas d'e-mail, pas de mot
   de passe, pas de Facebook ni d'Apple.
3. L'adresse du serveur est une petite ligne en bas, avec « Modifier ». Si elle n'est pas connue,
   le champ s'affiche au-dessus du bouton Google.
4. Après Google, la ferme s'ouvre directement : le serveur reconnaît le Gmail enregistré par le
   conseiller. Sinon, `lier.tsx` affiche un simple message, sans code. Sans Supabase (essai sur
   ordinateur), la connexion par code reste possible.
5. Garde les messages d'erreur et la question « Changer de serveur ? ».

Ne change pas les autres écrans.

À la fin : lance `npm run typecheck` et `npm run lint`, montre l'écran en 360 × 800, puis arrête-toi.

@docs/maquettes/02-connexion.png
