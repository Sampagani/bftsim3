/* Petite pilule d'aide (« Comment mesurer ? », « Comprendre ») : discrète, à côté du contenu qu'elle explique. */
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { rayon, tapMin, texte } from '../theme';
import * as I from './icones';
import { useCouleurs } from './theme';

export function BoutonAide({ testID, titre, onPress }: { testID: string; titre: string; onPress: () => void }) {
  const c = useCouleurs();
  return (
    <Pressable testID={testID} onPress={onPress} accessibilityRole="button" style={({ pressed }) => [styles.zone, { opacity: pressed ? 0.7 : 1 }]}>
      <View style={[styles.pilule, { backgroundColor: c.surfaceContainer, borderColor: c.outlineVariant }]}>
        <I.Livre couleur={c.secondary} taille={18} />
        <Text style={[texte.labelMd, { color: c.secondary }]}>{titre}</Text>
      </View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  zone: { minHeight: tapMin, justifyContent: 'center', alignSelf: 'flex-start' },
  pilule: { flexDirection: 'row', alignItems: 'center', gap: 6, height: 34, paddingHorizontal: 12, borderRadius: rayon.radiusFull, borderWidth: 1 },
});
