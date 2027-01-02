/* Raccourcis d'un bassin : une icône ronde et un mot, trois par ligne. */
import { Pressable, StyleSheet, Text, View } from 'react-native';
import type { ReactNode } from 'react';

import { rayon, tapMin, texte } from '@/theme';
import { Card } from '@/ui/composants';
import { useCouleurs } from '@/ui/theme';

export type Raccourci = { cle: string; titre: string; icone: ReactNode; onPress: () => void };

export function Raccourcis({ liste }: { liste: Raccourci[] }) {
  const c = useCouleurs();
  return (
    <Card style={styles.grille}>
      {liste.map((r) => (
        <Pressable key={r.cle} testID={`detail-${r.cle}`} onPress={r.onPress} accessibilityRole="button" style={({ pressed }) => [styles.case, pressed && { opacity: 0.6 }]}>
          <View style={[styles.rond, { backgroundColor: c.secondaryContainer }]}>{r.icone}</View>
          <Text style={[texte.labelMd, { color: c.onSurface, textAlign: 'center' }]}>{r.titre}</Text>
        </Pressable>
      ))}
    </Card>
  );
}

const styles = StyleSheet.create({
  grille: { flexDirection: 'row', flexWrap: 'wrap', rowGap: 12, paddingHorizontal: 8 },
  case: { width: '33.33%', alignItems: 'center', gap: 4, paddingHorizontal: 4 },
  rond: { width: tapMin, height: tapMin, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
});
