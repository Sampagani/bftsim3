/* Carte de la ferme (Android : Google Maps ; iPhone : Plans d'Apple, ou Google Maps si une clé
 * iOS est réglée). On touche la carte ou on fait glisser le repère pour placer la ferme. */
import { useEffect, useRef } from 'react';
import { Platform, View } from 'react-native';
import MapView, { Marker, PROVIDER_GOOGLE } from 'react-native-maps';

import { galet } from '@/theme';
import { useCouleurs } from './theme';

export type Point = { lat: number; lng: number };

export function Carte({ point, onChange, hauteur = 260 }: { point: Point | null; onChange?: (p: Point) => void; hauteur?: number }) {
  const c = useCouleurs();
  const carte = useRef<MapView>(null);
  const centre = point ?? { lat: 20, lng: 5 };

  useEffect(() => {
    if (point) carte.current?.animateToRegion({ latitude: point.lat, longitude: point.lng, latitudeDelta: 0.01, longitudeDelta: 0.01 }, 400);
  }, [point]);

  return (
    <View style={{ height: hauteur, overflow: 'hidden', ...galet, borderWidth: 1, borderColor: c.outlineVariant }} accessibilityLabel={point ? `Carte : la ferme est placée à ${point.lat.toFixed(5)}, ${point.lng.toFixed(5)}` : 'Carte : la ferme n’est pas encore placée'}>
      <MapView
        ref={carte}
        style={{ flex: 1 }}
        provider={Platform.OS === 'android' ? PROVIDER_GOOGLE : undefined}
        mapType="hybrid"
        initialRegion={{ latitude: centre.lat, longitude: centre.lng, latitudeDelta: point ? 0.01 : 60, longitudeDelta: point ? 0.01 : 60 }}
        onPress={(e) => onChange?.({ lat: e.nativeEvent.coordinate.latitude, lng: e.nativeEvent.coordinate.longitude })}
        showsUserLocation
        toolbarEnabled={false}>
        {point ? (
          <Marker
            coordinate={{ latitude: point.lat, longitude: point.lng }}
            draggable={!!onChange}
            onDragEnd={(e) => onChange?.({ lat: e.nativeEvent.coordinate.latitude, lng: e.nativeEvent.coordinate.longitude })}
            pinColor={c.accent}
            title="La ferme"
          />
        ) : null}
      </MapView>
    </View>
  );
}
