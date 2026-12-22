/* Squelette d'un écran : barre du haut, bandeau réseau, contenu qui défile. */
import { ReactNode } from 'react';
import { KeyboardAvoidingView, RefreshControl, ScrollView, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { useSession } from '../session';
import { espace } from '../theme';
import { AppBar, Banner } from './composants';
import { useCouleurs } from './theme';

export function Ecran({ titre, retour, repere, droite, children, rafraichir, enRafraichissement }: {
  titre: string;
  retour?: () => void;
  repere?: string;
  droite?: ReactNode;
  children: ReactNode;
  rafraichir?: () => void;
  enRafraichissement?: boolean;
}) {
  const c = useCouleurs();
  const bas = useSafeAreaInsets().bottom;
  const { enLigne, attente } = useSession();
  const enAttente = attente.filter((x) => !x.refus).length;
  return (
    <View style={{ flex: 1, backgroundColor: c.surface }}>
      <AppBar titre={titre} retour={retour} repere={repere} droite={droite} />
      {!enLigne ? (
        <Banner>
          Hors ligne{enAttente ? ` : ${enAttente} saisie${enAttente > 1 ? 's' : ''} attend${enAttente > 1 ? 'ent' : ''} le réseau.` : ' : les saisies sont gardées sur le téléphone.'}
        </Banner>
      ) : enAttente ? (
        <Banner>{enAttente} saisie{enAttente > 1 ? 's' : ''} en cours d’envoi.</Banner>
      ) : null}
      {/* D04 : « padding » aussi sur Android : l'app est bord à bord, la fenêtre ne se redimensionne plus pour le clavier (guide Expo « Keyboard handling »). */}
      <KeyboardAvoidingView style={{ flex: 1 }} behavior="padding">
        <ScrollView
          keyboardShouldPersistTaps="handled"
          refreshControl={rafraichir ? <RefreshControl refreshing={!!enRafraichissement} onRefresh={rafraichir} tintColor={c.secondary} /> : undefined}
          contentContainerStyle={{ paddingHorizontal: espace.pageMargin, paddingTop: 8, paddingBottom: espace.section + bas, gap: espace.gutterLg, maxWidth: 640, width: '100%', alignSelf: 'center' }}>
          {children}
        </ScrollView>
      </KeyboardAvoidingView>
    </View>
  );
}
