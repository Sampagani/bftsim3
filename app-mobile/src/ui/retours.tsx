/* Composants Marée : retours. */
import { ReactNode, useEffect } from 'react';
import { ActivityIndicator, Text, View } from 'react-native';
import Animated, { useAnimatedStyle, useReducedMotion, useSharedValue, withRepeat, withTiming } from 'react-native-reanimated';

import { espace, rayon, texte } from '../theme';
import { Button } from './boutons';
import { Discret } from './textes';
import * as I from './icones';
import { s } from './styles';
import { useCouleurs } from './theme';

export function Banner({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  return (
    <View accessibilityRole="alert" style={[s.banner, { backgroundColor: c.vigilanceContainer }]}>
      <I.HorsReseau couleur={c.vigilance} taille={18} />
      <Text style={[texte.bodyMd, { color: c.onVigilanceContainer, flex: 1 }]}>{children}</Text>
    </View>
  );
}

export function Toast({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  return (
    <View accessibilityRole="alert" style={[s.toast, { backgroundColor: c.stableContainer }]}>
      <I.Coche couleur={c.stable} />
      <Text style={[texte.labelLg, { color: c.onStableContainer, flex: 1 }]}>{children}</Text>
    </View>
  );
}

export function ProgressBar({ part, libelle = 'Avancement' }: { part: number; libelle?: string }) {
  const c = useCouleurs();
  const p = Math.max(0.05, Math.min(1, part));
  return (
    <View accessibilityRole="progressbar" accessibilityLabel={libelle} accessibilityValue={{ min: 0, max: 100, now: Math.round(p * 100) }} style={[s.rail, { backgroundColor: c.surfaceContainerHigh }]}>
      <View style={{ width: `${p * 100}%`, height: '100%', borderRadius: rayon.radiusSm, backgroundColor: c.secondary }} />
    </View>
  );
}

export function Chargement() {
  const c = useCouleurs();
  return (
    <View style={{ paddingVertical: 40, alignItems: 'center', gap: 12 }}>
      <ActivityIndicator color={c.secondary} />
      <Discret>Chargement…</Discret>
    </View>
  );
}

/** État sans données : dit pourquoi c'est vide et quoi faire. */
export function Vide({ titre, children, action }: { titre: string; children?: ReactNode; action?: ReactNode }) {
  const c = useCouleurs();
  return (
    <View style={{ alignItems: 'center', paddingVertical: espace.section, paddingHorizontal: espace.gutterLg, gap: 10 }}>
      <I.Poisson couleur={c.outline} taille={40} />
      <Text accessibilityRole="header" style={[texte.titleLg, { color: c.onSurface, textAlign: 'center' }]}>{titre}</Text>
      {children ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant, textAlign: 'center' }]}>{children}</Text> : null}
      {action ? <View style={{ marginTop: 8, alignSelf: 'stretch' }}>{action}</View> : null}
    </View>
  );
}

/** Blocs gris qui respirent pendant le chargement (immobiles si « réduire les animations »). */
export function Squelette({ lignes = 3 }: { lignes?: number }) {
  const c = useCouleurs();
  const reduit = useReducedMotion();
  const opacite = useSharedValue(1);
  useEffect(() => {
    if (!reduit) opacite.value = withRepeat(withTiming(0.45, { duration: 700 }), -1, true);
  }, [reduit, opacite]);
  const anime = useAnimatedStyle(() => ({ opacity: opacite.value }));
  return (
    <Animated.View style={[{ gap: 12 }, anime]} accessible accessibilityLabel="Chargement" accessibilityRole="progressbar">
      {Array.from({ length: lignes }, (_, i) => (
        <View key={i} style={{ height: i === 0 ? 96 : 56, borderRadius: rayon.radiusLg, backgroundColor: c.surfaceContainerHigh }} />
      ))}
    </Animated.View>
  );
}

/** Erreur dans un écran (réseau, serveur) avec un bouton « Réessayer ». */
export function ErreurEcran({ titre = 'Impossible de charger', children, onReessayer }: { titre?: string; children: ReactNode; onReessayer: () => void }) {
  const c = useCouleurs();
  return (
    <View accessibilityRole="alert" style={{ alignItems: 'center', paddingVertical: espace.section, gap: 10 }}>
      <I.HorsReseau couleur={c.vigilance} taille={36} />
      <Text style={[texte.titleLg, { color: c.onSurface, textAlign: 'center' }]}>{titre}</Text>
      <Text style={[texte.bodyMd, { color: c.onSurfaceVariant, textAlign: 'center' }]}>{children}</Text>
      <Button titre="Réessayer" genre="fonce" onPress={onReessayer} style={{ marginTop: 8, alignSelf: 'stretch' }} />
    </View>
  );
}
