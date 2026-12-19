import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Image, Text, View } from 'react-native';

import { ErreurApi } from '@/api';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Field, Info, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';

export default function Connexion() {
  const c = useCouleurs();
  const { connecter } = useSession();
  // Lien donné par le conseiller : bftsim://connexion?serveur=…&code=…
  const p = useLocalSearchParams<{ serveur?: string; code?: string }>();
  const [serveur, setServeur] = useState(p.serveur ?? '');
  const [code, setCode] = useState(p.code ?? '');
  const [erreur, setErreur] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState(false);

  const valider = async () => {
    setErreur(null);
    setEnvoi(true);
    try {
      await connecter(serveur, code);
      router.replace('/');
    } catch (e) {
      setErreur(
        e instanceof ErreurApi
          ? e.statut === 401
            ? 'Ce code d’accès n’est pas reconnu, ou il a été désactivé. Vérifiez-le avec votre conseiller.'
            : e.message
          : 'Le serveur ne répond pas. Vérifiez l’adresse et le réseau, puis réessayez.',
      );
    } finally {
      setEnvoi(false);
    }
  };

  return (
    <Ecran titre="BFTSim">
      <View style={{ alignItems: 'center', gap: 8, marginVertical: 8 }}>
        <Image source={require('@/assets/images/logo-maree.png')} style={{ width: 132, height: 132 }} accessibilityLabel="Logo BFTSim : un tilapia qui saute d’une vague" />
        <Text style={[texte.message, { color: c.onSurfaceVariant, textAlign: 'center' }]}>Le plan du jour, au bord du bassin.</Text>
      </View>
      {erreur ? <Urgence titre="Connexion impossible">{erreur}</Urgence> : null}
      <Info>Entrez l’adresse du serveur et le code d’accès donnés par votre conseiller. Ils restent enregistrés sur ce téléphone.</Info>
      <Card style={{ gap: 16 }}>
        <Field libelle="Adresse du serveur" aide="ex. bftsim.ma-ferme.fr" value={serveur} onChangeText={setServeur} autoCapitalize="none" autoCorrect={false} keyboardType="url" inputMode="url" />
        <Field libelle="Code d’accès" value={code} onChangeText={setCode} autoCapitalize="characters" autoCorrect={false} placeholder="1A2B3C-4D5E6F-…" onSubmitEditing={valider} />
      </Card>
      <Button titre="Se connecter" onPress={valider} chargement={envoi} desactive={!serveur.trim() || !code.trim()} />
    </Ecran>
  );
}
