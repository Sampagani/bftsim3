/* Compte Google que le serveur ne connaît pas : aucune ferme n'est enregistrée pour ce Gmail.
 * Un fermier enregistré par son conseiller ne voit jamais cet écran, il entre dans sa ferme. */
import { router } from 'expo-router';
import { useState } from 'react';
import { ScrollView, Text, useWindowDimensions, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { COMPTE_NON_RELIE, ErreurApi } from '@/api';
import { messageErreur } from '@/lib/erreurs';
import { useSession } from '@/session';
import { espace, texte } from '@/theme';
import { Button, Urgence, Vigilance } from '@/ui/composants';
import { LogoNu } from '@/ui/marque';
import { useCouleurs } from '@/ui/theme';

export default function NonRelie() {
  const c = useCouleurs();
  const { top, bottom } = useSafeAreaInsets();
  const compact = useWindowDimensions().height < 760;
  const { profil, verifierLien, deconnecter, choisirRole } = useSession();
  const [occupe, setOccupe] = useState<'essai' | 'chercheur' | null>(null);
  const [toujours, setToujours] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);

  const faire = async (quoi: 'essai' | 'chercheur', action: () => Promise<void>) => {
    setErreur(null);
    setToujours(false);
    setOccupe(quoi);
    try {
      await action();
      router.replace('/');
    } catch (e) {
      if (e instanceof ErreurApi && e.statut === 403 && e.message === COMPTE_NON_RELIE) setToujours(true);
      else setErreur(messageErreur(e));
    } finally {
      setOccupe(null);
    }
  };

  return (
    <ScrollView
      style={{ flex: 1, backgroundColor: c.surface }}
      contentContainerStyle={{ flexGrow: 1, paddingTop: top + 24, paddingBottom: bottom + 24, paddingHorizontal: espace.pageMargin, gap: 16, width: '100%', maxWidth: 480, alignSelf: 'center' }}>
      <View style={{ flexGrow: 1, justifyContent: 'center', gap: 16 }}>
        <View style={{ alignItems: 'center' }}>
          <LogoNu taille={compact ? 77 : 125} />
        </View>
        <Text accessibilityRole="header" style={[texte.headlineLgMobile, { color: c.onSurface, textAlign: 'center' }]}>
          Votre compte n’est pas encore relié
        </Text>
        <Text style={[texte.bodyLg, { color: c.onSurfaceVariant, textAlign: 'center' }]}>
          Donnez votre adresse Gmail à votre conseiller. Il l’enregistre, et votre ferme s’ouvre ici.
        </Text>
        {profil?.email ? <Text style={[texte.titleMd, { color: c.onSurface, textAlign: 'center' }]}>{profil.email}</Text> : null}
        {toujours ? <Vigilance titre="Pas encore">Votre conseiller n’a pas encore enregistré cette adresse.</Vigilance> : null}
        {erreur ? <Urgence titre="Vérification impossible">{erreur}</Urgence> : null}
      </View>
      <View style={{ gap: 8 }}>
        <Button testID="lier-reessayer" titre="Réessayer" onPress={() => faire('essai', verifierLien)} chargement={occupe === 'essai'} desactive={!!occupe} />
        <Button testID="lier-autre-compte" titre="Utiliser un autre compte" genre="secondaire" onPress={deconnecter} />
        <Button testID="lier-chercheur" titre="Je suis chercheur" genre="tertiaire" onPress={() => faire('chercheur', () => choisirRole('chercheur'))} chargement={occupe === 'chercheur'} desactive={!!occupe} />
      </View>
    </ScrollView>
  );
}
