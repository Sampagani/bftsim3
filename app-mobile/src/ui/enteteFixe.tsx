/* En-tête fixe, vert foncé : retour, titre, alertes et réglages. Il reste en haut pendant que
 * le contenu défile. `children` : ligne du dessous (étapes d'un formulaire, jour du cycle). */
import { StatusBar } from 'expo-status-bar';
import { ReactNode } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { espace, rayon, tapMin, texte } from '../theme';
import { IconesDuHaut } from './cloche';
import * as I from './icones';
import { useCouleurs } from './theme';

export function EnteteFixe({ titre, repere, lectureRepere, retour, children, testID }: {
  titre: string;
  /** Petit texte sous le titre (« 3 sur 10 »), et sa version lue à voix haute. */
  repere?: string; lectureRepere?: string;
  /** Absent sur un onglet : rien derrière. */
  retour?: () => void; children?: ReactNode;
  /** Posé sur le repère. */
  testID?: string;
}) {
  const c = useCouleurs();
  const haut = useSafeAreaInsets().top;
  return (
    <View style={[styles.fond, { paddingTop: haut + 10, backgroundColor: c.abysse }]}>
      <StatusBar style="light" />
      <View style={styles.contenu}>
        <View style={styles.ligne}>
          {retour ? <Pressable onPress={retour} accessibilityRole="button" accessibilityLabel="Retour" style={({ pressed }) => [styles.retour, { backgroundColor: c.surfaceContainer, borderColor: c.outlineVariant, opacity: pressed ? 0.7 : 1 }]}>
            <I.Retour couleur={c.onSurface} />
          </Pressable> : null}
          <View style={{ flex: 1 }}>
            <Text accessibilityRole="header" numberOfLines={1} style={[texte.headlineMd, { color: c.onVoile }]}>{titre}</Text>
            {repere ? <Text testID={testID} accessibilityLabel={lectureRepere} numberOfLines={1} style={[texte.bodyMd, { color: c.onVoile }]}>{repere}</Text> : null}
          </View>
          <IconesDuHaut surVert />
        </View>
        {children}
      </View>
    </View>
  );
}

/** En-tête d'un formulaire en plusieurs écrans. `etape` commence à 1. */
export function EnteteEtapes({ titre, etape, total, retour, testID }: { titre: string; etape: number; total: number; retour: () => void; testID?: string }) {
  const c = useCouleurs();
  return (
    <EnteteFixe titre={titre} repere={`Étape ${etape} sur ${total}`} lectureRepere={`Étape ${etape} sur ${total}`} retour={retour} testID={testID}>
      <View accessibilityRole="progressbar" accessibilityLabel="Étapes du formulaire" accessibilityValue={{ min: 0, max: total, now: etape }} style={styles.etapes}>
        {Array.from({ length: total }, (_, i) => (
          <View key={i} style={[styles.trait, { backgroundColor: c.onVoile, opacity: i < etape ? 1 : 0.3 }]} />
        ))}
      </View>
    </EnteteFixe>
  );
}

const styles = StyleSheet.create({
  fond: { borderBottomStartRadius: rayon.radiusLg, borderBottomEndRadius: rayon.radiusLg, paddingBottom: 18, marginBottom: 8 },
  contenu: { paddingHorizontal: espace.pageMargin, gap: 16, maxWidth: 640, width: '100%', alignSelf: 'center' },
  ligne: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  retour: { width: tapMin, height: tapMin, borderRadius: rayon.radiusMd, borderWidth: 1, alignItems: 'center', justifyContent: 'center' },
  etapes: { flexDirection: 'row', gap: 4 },
  trait: { flex: 1, height: 4, borderRadius: 2 },
});
