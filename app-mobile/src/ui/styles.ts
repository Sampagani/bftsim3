/* Styles partagés des composants Marée. */
import { StyleSheet } from 'react-native';

import { couleurs, espace, rayon, tapMin } from '../theme';

export const s = StyleSheet.create({
  appbar: { flexDirection: 'row', alignItems: 'center', gap: 4, minHeight: 64, paddingHorizontal: 12, paddingBottom: 4 },
  rond: { width: tapMin, height: tapMin, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
  banner: { flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: espace.pageMargin, paddingVertical: 10 },
  carte: { paddingVertical: 18, paddingHorizontal: 20 },
  ombre: { shadowColor: couleurs.light.ombre, shadowOpacity: 0.12, shadowRadius: 12, shadowOffset: { width: 0, height: 3 }, elevation: 2 },
  toast: { flexDirection: 'row', alignItems: 'center', gap: 8, paddingVertical: 12, paddingHorizontal: 18, borderRadius: rayon.radiusFull },
  chip: { flexDirection: 'row', alignItems: 'center', gap: 6, paddingHorizontal: 14, paddingVertical: 5, minHeight: 30, borderRadius: rayon.radiusFull, alignSelf: 'flex-start' },
  point: { width: 10, height: 10, borderRadius: rayon.radiusFull },
  bouton: { minHeight: 52, borderRadius: rayon.radiusFull, paddingHorizontal: 20, paddingVertical: 12, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8 },
  champ: { flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: tapMin, paddingHorizontal: 14, borderRadius: rayon.radiusMd },
  interrupteur: { flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: tapMin },
  filtre: { minHeight: 36, paddingHorizontal: 14, paddingVertical: 6, justifyContent: 'center', borderRadius: rayon.radiusFull, borderWidth: 1 },
  option: { flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: tapMin + 4, paddingHorizontal: 14, borderRadius: rayon.radiusMd },
  onglets: { flexDirection: 'row', gap: 4, padding: 4, borderRadius: rayon.radiusFull },
  onglet: { flex: 1, minHeight: 40, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
  daynav: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  ligne: { flexDirection: 'row', alignItems: 'baseline', gap: 12 },
  rail: { height: 6, borderRadius: rayon.radiusSm, overflow: 'hidden', marginTop: 12 },
  reponse: { minHeight: tapMin, borderWidth: 1, borderRadius: rayon.radiusMd, paddingHorizontal: 14, paddingVertical: 10, marginBottom: 12 },
  badge: { alignSelf: 'flex-start', paddingHorizontal: 10, paddingVertical: 3, borderRadius: rayon.radiusFull },
  pourquoi: { flexDirection: 'row', alignItems: 'center', gap: 4, minHeight: tapMin, alignSelf: 'flex-start' },
  voile: { flex: 1, justifyContent: 'flex-end' },
  feuille: { borderTopStartRadius: rayon.radiusCard, borderTopEndRadius: rayon.radiusCard, paddingHorizontal: espace.pageMargin, paddingTop: 12 },
  poignee: { alignSelf: 'center', width: 40, height: 4, borderRadius: 2, marginBottom: 12 },
  dialogue: { margin: espace.pageMargin, borderRadius: rayon.radiusCard, padding: espace.gutterXl, gap: 12 },
});
