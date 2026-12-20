/* Position du téléphone (au premier plan seulement, sur demande) et adresse d'un point. */
import * as Location from 'expo-location';

import type { Point } from './ui/carte';

export async function positionActuelle(): Promise<Location.LocationObject> {
  const p = await Location.requestForegroundPermissionsAsync();
  if (!p.granted) throw new Error('La position n’est pas autorisée pour BFTSim. Autorisez-la dans les réglages du téléphone, ou placez la ferme à la main sur la carte.');
  return Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.High });
}

export async function adresseDe(p: Point): Promise<string | null> {
  try {
    const [a] = await Location.reverseGeocodeAsync({ latitude: p.lat, longitude: p.lng });
    if (!a) return null;
    return a.formattedAddress ?? [a.name, a.street, a.postalCode, a.city, a.region, a.country].filter(Boolean).join(', ');
  } catch {
    return null; // pas disponible partout (navigateur, hors réseau)
  }
}

export function fx(x: number) {
  return x.toFixed(5).replace('.', ',');
}
