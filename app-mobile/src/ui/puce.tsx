/* Puce de choix (L01) : une option qu'on allume ou éteint d'un doigt (≥ 48 de haut). */
import { Pressable, Text } from 'react-native';

import { rayon, tapMin, texte } from '../theme';
import * as I from './icones';
import { useCouleurs } from './theme';

export function Puce({ titre, choisie, onPress, testID, seule }: { titre: string; choisie: boolean; onPress: () => void; testID?: string; seule?: boolean }) {
  const c = useCouleurs();
  return (
    <Pressable
      testID={testID}
      onPress={onPress}
      accessibilityRole={seule ? 'radio' : 'checkbox'}
      accessibilityState={seule ? { selected: choisie } : { checked: choisie }}
      accessibilityLabel={titre}
      style={({ pressed }) => [{
        minHeight: tapMin, paddingHorizontal: 14, borderRadius: rayon.radiusFull, flexDirection: 'row', alignItems: 'center', gap: 6,
        backgroundColor: choisie ? c.secondaryContainer : 'transparent', borderWidth: choisie ? 0 : 1, borderColor: c.outline,
      }, pressed && { opacity: 0.7 }]}>
      {choisie ? <I.Coche couleur={c.onSecondaryContainer} taille={16} /> : null}
      <Text style={[texte.labelLg, { color: choisie ? c.onSecondaryContainer : c.onSurface }]}>{titre}</Text>
    </Pressable>
  );
}
