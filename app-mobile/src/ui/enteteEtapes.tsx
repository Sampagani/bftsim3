/* En-tête fixe d'un formulaire par étapes : retour, titre, étape et avancement.
 * Il reste en haut pendant que le contenu défile. */
import { StatusBar } from 'expo-status-bar';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { espace, rayon, tapMin, texte } from '../theme';
import * as I from './icones';
import { useCouleurs } from './theme';

export function EnteteEtapes({ titre, etape, total, retour, testID }: {
  titre: string;
  /** Étape affichée, à partir de 1. */
  etape: number; total: number;
  retour: () => void; testID?: string;
}) {
  const c = useCouleurs();
  const haut = useSafeAreaInsets().top;
  return (
    <View style={[styles.fond, { paddingTop: haut + 10, backgroundColor: c.abysse }]}>
      <StatusBar style="light" />
      <View style={styles.contenu}>
        <View style={styles.ligne}>
          <Pressable onPress={retour} accessibilityRole="button" accessibilityLabel="Retour" style={({ pressed }) => [styles.retour, { backgroundColor: c.surfaceContainer, opacity: pressed ? 0.7 : 1 }]}>
            <I.Retour couleur={c.onSurface} />
          </Pressable>
          <Text accessibilityRole="header" numberOfLines={1} style={[texte.headlineMd, { color: c.onVoile, flex: 1 }]}>{titre}</Text>
          <Text testID={testID} accessibilityLabel={`Étape ${etape} sur ${total}`} style={[texte.titleMd, { color: c.onVoile }]}>{etape} sur {total}</Text>
        </View>
        <View accessibilityRole="progressbar" accessibilityLabel="Étapes du formulaire" accessibilityValue={{ min: 0, max: total, now: etape }} style={styles.etapes}>
          {Array.from({ length: total }, (_, i) => (
            <View key={i} style={[styles.trait, { backgroundColor: c.onVoile, opacity: i < etape ? 1 : 0.3 }]} />
          ))}
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  fond: { borderBottomStartRadius: rayon.radiusLg, borderBottomEndRadius: rayon.radiusLg, paddingBottom: 18, marginBottom: 8 },
  contenu: { paddingHorizontal: espace.pageMargin, gap: 16, maxWidth: 640, width: '100%', alignSelf: 'center' },
  ligne: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  retour: { width: tapMin, height: tapMin, borderRadius: rayon.radiusMd, alignItems: 'center', justifyContent: 'center' },
  etapes: { flexDirection: 'row', gap: 4 },
  trait: { flex: 1, height: 4, borderRadius: 2 },
});
