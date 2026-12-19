/* Après la première connexion Google : relier le compte à sa ferme, une seule fois, avec le
 * code d'accès donné par le conseiller. */
import { router } from 'expo-router';
import { useState } from 'react';

import { ErreurApi } from '@/api';
import { useSession } from '@/session';
import { Button, Card, Field, Info, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';

export default function Lier() {
  const { lier, deconnecter } = useSession();
  const [code, setCode] = useState('');
  const [erreur, setErreur] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState(false);

  const valider = async () => {
    setErreur(null);
    setEnvoi(true);
    try {
      await lier(code);
      router.replace('/');
    } catch (e) {
      setErreur(
        e instanceof ErreurApi
          ? e.statut === 422
            ? 'Ce code d’accès n’est pas reconnu, ou il a été désactivé. Vérifiez-le avec votre conseiller.'
            : e.statut === 401
              ? 'La session Google a expiré : reconnectez-vous.'
              : e.message
          : 'Le serveur ne répond pas. Vérifiez le réseau, puis réessayez.',
      );
    } finally {
      setEnvoi(false);
    }
  };

  return (
    <Ecran titre="Relier votre ferme">
      <Info>
        Votre compte Google est bien reconnu. Il reste à le relier à votre ferme : entrez une seule fois le code d’accès donné par votre conseiller. Ensuite, Google suffira.
      </Info>
      {erreur ? <Urgence titre="Liaison impossible">{erreur}</Urgence> : null}
      <Card style={{ gap: 16 }}>
        <Field libelle="Code d’accès" value={code} onChangeText={setCode} autoCapitalize="characters" autoCorrect={false} placeholder="1A2B3C-4D5E6F-…" onSubmitEditing={valider} />
      </Card>
      <Button titre="Relier ma ferme" onPress={valider} chargement={envoi} desactive={!code.trim()} />
      <Button
        titre="Utiliser un autre compte"
        genre="tertiaire"
        onPress={async () => {
          await deconnecter();
          router.replace('/connexion');
        }}
      />
    </Ecran>
  );
}
