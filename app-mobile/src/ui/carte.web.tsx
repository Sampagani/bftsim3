/* Version navigateur : react-native-maps n'existe pas sur le web. On montre l'emplacement
 * dans Google Maps (lecture seule) ; la position se règle par la détection ou à la main. */
import { createElement } from 'react';
import { View } from 'react-native';

import { galet } from '@/theme';
import { T } from './composants';
import { useCouleurs } from './theme';

export type Point = { lat: number; lng: number };

export function Carte({ point, hauteur = 260 }: { point: Point | null; onChange?: (p: Point) => void; hauteur?: number }) {
  const c = useCouleurs();
  return (
    <View style={{ height: hauteur, overflow: 'hidden', ...galet, borderWidth: 1, borderColor: c.outlineVariant, backgroundColor: c.surfaceContainerHigh, alignItems: 'center', justifyContent: 'center' }}>
      {point ? (
        createElement('iframe', {
          title: 'Emplacement de la ferme sur Google Maps',
          src: `https://maps.google.com/maps?q=${point.lat},${point.lng}&z=15&t=k&output=embed`,
          style: { border: 0, width: '100%', height: '100%' },
          loading: 'lazy',
        })
      ) : (
        <T couleur={c.onSurfaceVariant}>La ferme n’est pas encore placée.</T>
      )}
    </View>
  );
}
