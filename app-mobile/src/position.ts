/* Position du téléphone (au premier plan seulement, lue une fois) et adresse d'un point. */
import * as Location from 'expo-location';
import { useCallback, useEffect, useRef, useState } from 'react';
import { Linking, Platform } from 'react-native';

import type { Point } from './ui/carte';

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

// --------------------------------------------------------------------------- détection automatique
export type EtatPosition = 'attente' | 'lecture' | 'ok' | 'refusee' | 'erreur';

export type PositionLue = { lat: number; lng: number; precision: number | null; adresse: string | null };

/** À l'ouverture de l'écran : demande l'autorisation (fenêtre du téléphone, la première fois),
 * lit la position une fois, puis appelle `enregistrer`. Jamais en continu ni en arrière-plan. */
export function usePositionAuto(enregistrer: (p: PositionLue) => Promise<void>, actif = true) {
  const [etat, setEtat] = useState<EtatPosition>('attente');
  const [lue, setLue] = useState<PositionLue | null>(null);
  const [redemander, setRedemander] = useState(true);
  const [message, setMessage] = useState<string | null>(null);
  const garde = useRef(enregistrer);
  useEffect(() => {
    garde.current = enregistrer;
  });

  const lire = useCallback(async () => {
    setEtat('lecture');
    setMessage(null);
    try {
      const perm = await Location.requestForegroundPermissionsAsync();
      if (!perm.granted) {
        setRedemander(perm.canAskAgain);
        setEtat('refusee');
        return;
      }
      const pos = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.High });
      const point = { lat: pos.coords.latitude, lng: pos.coords.longitude };
      const p: PositionLue = { ...point, precision: pos.coords.accuracy ?? null, adresse: await adresseDe(point) };
      await garde.current(p);
      setLue(p);
      setEtat('ok');
    } catch (e) {
      setMessage(e instanceof Error ? e.message : String(e));
      setEtat('erreur');
    }
  }, []);

  useEffect(() => {
    // lire() ne change l'état qu'après les réponses du téléphone (après un await).
    // eslint-disable-next-line react-hooks/set-state-in-effect
    if (actif) lire();
  }, [lire, actif]);

  /** Après un refus : redemander, ou ouvrir les réglages si le téléphone ne redemande plus. */
  const autoriser = useCallback(() => {
    if (!redemander && Platform.OS !== 'web') Linking.openSettings();
    else lire();
  }, [redemander, lire]);

  return { etat, lue, message, autoriser, relire: lire, redemander };
}
