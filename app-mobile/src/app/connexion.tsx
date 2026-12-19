import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Image, Text, View } from 'react-native';

import { ErreurApi } from '@/api';
import { useSession } from '@/session';
import { Annule, googleDispo } from '@/supabase';
import { texte } from '@/theme';
import { BoutonGoogle, Button, Card, Field, Info, Ou, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs, useSombre } from '@/ui/theme';

export default function Connexion() {
  const c = useCouleurs();
  const sombre = useSombre();
  const { connecter, connecterGoogle } = useSession();
  // Lien donné par le conseiller : bftsim://connexion?serveur=…&code=…
  const p = useLocalSearchParams<{ serveur?: string; code?: string }>();
  const [serveur, setServeur] = useState(p.serveur ?? '');
  const [code, setCode] = useState(p.code ?? '');
  const [erreur, setErreur] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState(false);
  const [envoiG, setEnvoiG] = useState(false);

  const google = async () => {
    setErreur(null);
    setEnvoiG(true);
    try {
      const relie = await connecterGoogle(serveur);
      router.replace(relie ? '/' : '/lier');
    } catch (e) {
      if (e instanceof Annule) return;
      setErreur(
        e instanceof ErreurApi
          ? e.statut === 503
            ? 'Le serveur ne peut pas vérifier les comptes Google pour le moment. Utilisez votre code d’accès, ou réessayez plus tard.'
            : e.message
          : e instanceof Error && e.message.includes('réseau')
            ? e.message
            : 'La connexion Google n’a pas abouti. Vérifiez l’adresse du serveur et le réseau, puis réessayez.',
      );
    } finally {
      setEnvoiG(false);
    }
  };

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
        {/* Logo sans fond : en thème sombre, posé sur une pastille crème (le poisson est vert foncé). */}
        <View style={{ width: 148, height: 148, borderRadius: 74, alignItems: 'center', justifyContent: 'center', backgroundColor: sombre ? '#F2ECDB' : 'transparent' }}>
          <Image source={require('@/assets/images/logo-maree.png')} style={{ width: 132, height: 132 }} accessibilityLabel="Logo BFTSim : un tilapia qui saute d’une vague" />
        </View>
        <Text style={[texte.message, { color: c.onSurfaceVariant, textAlign: 'center' }]}>Le plan du jour, au bord du bassin.</Text>
      </View>
      {erreur ? <Urgence titre="Connexion impossible">{erreur}</Urgence> : null}
      <Info>
        {googleDispo
          ? 'Entrez l’adresse du serveur donnée par votre conseiller, puis connectez-vous avec votre compte Google ou avec votre code d’accès.'
          : 'Entrez l’adresse du serveur et le code d’accès donnés par votre conseiller. Ils restent enregistrés sur ce téléphone.'}
      </Info>
      <Card style={{ gap: 16 }}>
        <Field libelle="Adresse du serveur" aide="ex. bftsim.ma-ferme.fr" value={serveur} onChangeText={setServeur} autoCapitalize="none" autoCorrect={false} keyboardType="url" inputMode="url" />
      </Card>
      {googleDispo ? (
        <>
          <BoutonGoogle onPress={google} chargement={envoiG} desactive={!serveur.trim() || envoi} />
          <Ou>ou avec un code d’accès</Ou>
        </>
      ) : null}
      <Card style={{ gap: 16 }}>
        <Field libelle="Code d’accès" value={code} onChangeText={setCode} autoCapitalize="characters" autoCorrect={false} placeholder="1A2B3C-4D5E6F-…" onSubmitEditing={valider} />
      </Card>
      <Button titre="Se connecter avec le code" genre={googleDispo ? 'secondaire' : 'principal'} onPress={valider} chargement={envoi} desactive={!serveur.trim() || !code.trim() || envoiG} />
    </Ecran>
  );
}
