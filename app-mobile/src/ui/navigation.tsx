/* Composants Marée : navigation. */
import { ReactNode } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { texte } from '../theme';
import * as I from './icones';
import { s } from './styles';
import { useCouleurs } from './theme';

export function AppBar({ titre, retour, repere, droite }: { titre: string; retour?: () => void; repere?: string; droite?: ReactNode }) {
  const c = useCouleurs();
  const haut = useSafeAreaInsets().top;
  return (
    <View style={[s.appbar, { paddingTop: haut, backgroundColor: c.surface }]}>
      {retour ? (
        <Pressable onPress={retour} accessibilityRole="button" accessibilityLabel="Retour" style={[s.rond, { backgroundColor: c.surfaceContainer }]}>
          <I.Retour couleur={c.onSurface} />
        </Pressable>
      ) : null}
      <View style={{ flex: 1, marginStart: retour ? 8 : 12 }}>
        <Text accessibilityRole="header" numberOfLines={retour ? 2 : 1} style={[retour ? texte.headlineMd : texte.headlineLgMobile, { color: c.onSurface }]}>
          {titre}
        </Text>
        {repere ? <Text numberOfLines={1} style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{repere}</Text> : null}
      </View>
      {droite}
    </View>
  );
}

export function Tabs<K extends string>({ onglets, actif, onChange }: { onglets: [K, string][]; actif: K; onChange: (k: K) => void }) {
  const c = useCouleurs();
  return (
    <View accessibilityRole="tablist" style={[s.onglets, { backgroundColor: c.surfaceContainerHigh }]}>
      {onglets.map(([k, l]) => {
        const on = k === actif;
        return (
          <Pressable key={k} onPress={() => onChange(k)} accessibilityRole="tab" accessibilityState={{ selected: on }} style={[s.onglet, on && { backgroundColor: c.primary }]}>
            <Text style={[texte.titleMd, { color: on ? c.onPrimary : c.onSurface }]}>{l}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

// ------------------------------------------------------------------ DayNav
export function DayNav({ j, duree, date, aujourdhui, precedent, suivant }: {
  j: number; duree: number; date: string; aujourdhui: boolean; precedent?: () => void; suivant?: () => void;
}) {
  const c = useCouleurs();
  const bouton = (sens: 'p' | 's', f?: () => void) => (
    <Pressable
      onPress={f}
      disabled={!f}
      accessibilityRole="button"
      accessibilityLabel={sens === 'p' ? 'Jour précédent' : 'Jour suivant'}
      style={[s.rond, { borderWidth: 1, borderColor: c.outline, backgroundColor: c.surfaceContainer }, !f && { opacity: 0.4 }]}>
      {sens === 'p' ? <I.Retour couleur={c.onSurface} /> : <I.Suivant couleur={c.onSurface} />}
    </Pressable>
  );
  return (
    <View style={s.daynav}>
      {bouton('p', precedent)}
      <View style={{ alignItems: 'center', flex: 1 }} accessibilityLiveRegion="polite">
        <Text style={[texte.headlineMd, { color: c.onSurface }]}>
          Jour {j} <Text style={[texte.bodyLg, { color: c.onSurfaceVariant }]}>sur {duree}</Text>
        </Text>
        <Text style={[texte.labelMd, { color: c.onSurfaceVariant, textAlign: 'center' }]}>
          {date}
          {aujourdhui ? ' · aujourd’hui' : ''}
        </Text>
      </View>
      {bouton('s', suivant)}
    </View>
  );
}
