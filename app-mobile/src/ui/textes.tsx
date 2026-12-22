/* Composants Marée : textes. */
import { ReactNode } from 'react';
import { StyleProp, Text, TextStyle } from 'react-native';

import { espace, texte } from '../theme';
import { useCouleurs } from './theme';

type TP = { children: ReactNode; style?: StyleProp<TextStyle>; couleur?: string; lignes?: number };

export function T({ children, style, couleur, lignes }: TP) {
  const c = useCouleurs();
  return (
    <Text numberOfLines={lignes} style={[texte.bodyLg, { color: couleur ?? c.onSurface }, style]}>
      {children}
    </Text>
  );
}

export function Discret({ children, style }: TP) {
  const c = useCouleurs();
  return <Text style={[texte.labelMd, { color: c.onSurfaceVariant }, style]}>{children}</Text>;
}

export function Section({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  return <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface, marginTop: espace.gutterSm }]}>{children}</Text>;
}
