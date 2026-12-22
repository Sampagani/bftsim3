/* Composants Marée : dialogues (confirmation, feuille du bas). */
import { ReactNode } from 'react';
import { Modal, Pressable, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { texte } from '../theme';
import { Button } from './boutons';
import { s } from './styles';
import { useCouleurs } from './theme';

/** Demande de confirmation avant une action qu'on ne peut pas défaire. */
export function Confirmer({ visible, titre, children, confirmer = 'Confirmer', annuler = 'Annuler', danger, onConfirmer, onAnnuler, chargement, testID }: {
  visible: boolean; titre: string; children?: ReactNode; confirmer?: string; annuler?: string; danger?: boolean;
  onConfirmer: () => void; onAnnuler: () => void; chargement?: boolean;
  /** Boutons : « <testID>-confirmer » et « <testID>-annuler ». */
  testID?: string;
}) {
  const c = useCouleurs();
  return (
    <Modal visible={visible} transparent animationType="fade" onRequestClose={onAnnuler}>
      <View style={[s.voile, { justifyContent: 'center', backgroundColor: c.voile }]}>
        <View accessibilityViewIsModal style={[s.dialogue, { backgroundColor: c.surfaceContainer }]}>
          <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface }]}>{titre}</Text>
          {children ? <Text style={[texte.bodyLg, { color: c.onSurfaceVariant }]}>{children}</Text> : null}
          <View style={{ gap: 8, marginTop: 8 }}>
            <Button titre={confirmer} genre={danger ? 'principal' : 'fonce'} onPress={onConfirmer} chargement={chargement} testID={testID && `${testID}-confirmer`} />
            <Button titre={annuler} genre="secondaire" onPress={onAnnuler} desactive={chargement} testID={testID && `${testID}-annuler`} />
          </View>
        </View>
      </View>
    </Modal>
  );
}

/** Feuille qui monte du bas de l'écran (saisie rapide, choix). Toucher le voile la ferme. */
export function FeuilleBas({ visible, titre, children, onFermer }: { visible: boolean; titre: string; children: ReactNode; onFermer: () => void }) {
  const c = useCouleurs();
  const bas = useSafeAreaInsets().bottom;
  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onFermer}>
      <View style={s.voile}>
        <Pressable style={{ flex: 1 }} onPress={onFermer} accessibilityRole="button" accessibilityLabel="Fermer" />
        <View accessibilityViewIsModal style={[s.feuille, { backgroundColor: c.surfaceContainer, paddingBottom: bas + 16 }]}>
          <View style={[s.poignee, { backgroundColor: c.outline }]} />
          <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface, marginBottom: 12 }]}>{titre}</Text>
          {children}
        </View>
      </View>
    </Modal>
  );
}
