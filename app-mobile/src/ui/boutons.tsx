/* Composants Marée : boutons. */
import { ReactNode } from 'react';
import { ActivityIndicator, Pressable, StyleProp, Text, View, ViewStyle } from 'react-native';

import { google, texte } from '../theme';
import * as I from './icones';
import { s } from './styles';
import { useCouleurs } from './theme';

type Genre = 'principal' | 'fonce' | 'secondaire' | 'tertiaire' | 'surAccentClair' | 'surAccentContour';

/** testID : nom stable pour les essais automatiques (Maestro, D05). */
export function Button({ titre, onPress, genre = 'principal', desactive, chargement, icone, style, testID }: {
  titre: string; onPress: () => void; genre?: Genre; desactive?: boolean; chargement?: boolean; icone?: ReactNode; style?: StyleProp<ViewStyle>; testID?: string;
}) {
  const c = useCouleurs();
  const v = {
    principal: { fond: c.accent, texte: c.onAccent, bord: 'transparent' },
    fonce: { fond: c.primary, texte: c.onPrimary, bord: 'transparent' },
    secondaire: { fond: 'transparent', texte: c.onSurface, bord: c.onSurface },
    tertiaire: { fond: 'transparent', texte: c.secondary, bord: 'transparent' },
    surAccentClair: { fond: c.onPrimary, texte: c.primary, bord: 'transparent' },
    surAccentContour: { fond: 'transparent', texte: c.onPrimary, bord: c.onPrimary },
  }[genre];
  const off = desactive || chargement;
  // Désactivé : fond neutre et texte lisible (pas de couleur pâlie, illisible au soleil).
  if (desactive && !chargement && genre !== 'tertiaire') {
    v.fond = genre === 'secondaire' || genre === 'surAccentContour' ? 'transparent' : c.surfaceContainerHigh;
    v.texte = c.onSurfaceVariant;
    v.bord = v.bord === 'transparent' ? 'transparent' : c.outline;
  }
  return (
    <Pressable
      testID={testID}
      onPress={onPress}
      disabled={off}
      accessibilityRole="button"
      accessibilityState={{ disabled: !!off, busy: !!chargement }}
      style={({ pressed }) => [
        s.bouton,
        { backgroundColor: v.fond, borderColor: v.bord, borderWidth: v.bord === 'transparent' ? 0 : 1.5 },
        genre === 'tertiaire' && { paddingHorizontal: 8 },
        chargement && { opacity: 0.75 },
        desactive && genre === 'tertiaire' && { opacity: 0.5 },
        pressed && { transform: [{ scale: 0.98 }] },
        style,
      ]}>
      {chargement ? <ActivityIndicator color={v.texte} /> : null}
      <Text style={[texte.labelLg, { color: v.texte }]}>{titre}</Text>
      {icone}
    </Pressable>
  );
}

/** Bouton « Se connecter avec Google » : fond blanc et « G » en couleurs, comme le demande
 * Google, dans la forme pilule du référentiel. */
export function BoutonGoogle({ onPress, chargement, desactive, testID = 'connexion-google' }: { onPress: () => void; chargement?: boolean; desactive?: boolean; testID?: string }) {
  const c = useCouleurs();
  const off = desactive || chargement;
  return (
    <Pressable
      testID={testID}
      onPress={onPress}
      disabled={off}
      accessibilityRole="button"
      accessibilityState={{ disabled: !!off, busy: !!chargement }}
      style={({ pressed }) => [s.bouton, { backgroundColor: google.fond, borderColor: c.outline, borderWidth: 1, gap: 10 }, off && { opacity: 0.45 }, pressed && { transform: [{ scale: 0.98 }] }]}>
      {chargement ? <ActivityIndicator color={google.texte} /> : <I.G taille={20} />}
      <Text style={[texte.labelLg, { color: google.texte }]}>Se connecter avec Google</Text>
    </Pressable>
  );
}

/** Séparateur « ou » entre deux façons de faire. */
export function Ou({ children = 'ou' }: { children?: ReactNode }) {
  const c = useCouleurs();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }} accessibilityRole="text">
      <View style={{ flex: 1, height: 1, backgroundColor: c.outlineVariant }} />
      <Text style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{children}</Text>
      <View style={{ flex: 1, height: 1, backgroundColor: c.outlineVariant }} />
    </View>
  );
}
