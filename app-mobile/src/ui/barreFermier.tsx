/* Barre du bas du fermier : barre claire creusée au milieu, Accueil dans un rond posé dans le creux,
 * deux onglets de chaque côté, un point sous l'onglet ouvert. Sans texte : chaque nom est lu par TalkBack. */
import type { BottomTabBarProps } from 'expo-router/js-tabs';
import { Pressable, StyleSheet, Text, useWindowDimensions, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import Svg, { Path } from 'react-native-svg';

import { texteBadge } from '../lib/retard';
import { rayon, texte } from '../theme';
import * as I from './icones';
import { useCouleurs } from './theme';

const BARRE = 64;
const ROND = 58;
/** Le centre du rond est un peu sous le bord de la barre ; il dépasse donc de `DEPASSE`. */
const CENTRE = 6;
const DEPASSE = ROND / 2 - CENTRE;
/** Creux : 6 d'espace autour du rond, et des bords adoucis. */
const CREUX = ROND / 2 + 6;
const ADOUCI = 10;

const ONGLETS = [
  { nom: 'journee', titre: 'Ma journée', icone: I.Taches },
  { nom: 'bassins', titre: 'Mes bassins', icone: I.Cuve },
  { nom: 'accueil', titre: 'Accueil', icone: I.Maison },
  { nom: 'outils', titre: 'Outils', icone: I.Calcul },
  { nom: 'profil', titre: 'Profil', icone: I.Personne },
] as const;

/** Contour de la barre, de largeur `l`, avec le creux au milieu. */
function contour(l: number): string {
  const r = rayon.radiusLg;
  const m = l / 2;
  const dx = Math.sqrt((CREUX + ADOUCI) ** 2 - (ADOUCI - CENTRE) ** 2);
  const k = CREUX / (CREUX + ADOUCI);
  const x = dx * k;
  const y = CENTRE + (ADOUCI - CENTRE) * k;
  return `M${r},0 H${m - dx} A${ADOUCI},${ADOUCI} 0 0 1 ${m - x},${y} A${CREUX},${CREUX} 0 0 0 ${m + x},${y} A${ADOUCI},${ADOUCI} 0 0 1 ${m + dx},0`
    + ` H${l - r} A${r},${r} 0 0 1 ${l},${r} V${BARRE - r} A${r},${r} 0 0 1 ${l - r},${BARRE} H${r} A${r},${r} 0 0 1 0,${BARRE - r} V${r} A${r},${r} 0 0 1 ${r},0 Z`;
}

export function BarreFermier({ state, emitter, navigateToTab, retard }: BottomTabBarProps & {
  /** Bassins dont le relevé d'hier est incomplet : pastille sur « Ma journée ». */
  retard: number;
}) {
  const c = useCouleurs();
  const bas = useSafeAreaInsets().bottom;
  const largeur = Math.min(useWindowDimensions().width - 32, 480);
  const ouvert = state.routes[state.index]?.name;
  const badge = texteBadge(retard);
  const d = contour(largeur);

  const aller = (nom: string) => {
    const route = state.routes.find((r) => r.name === nom);
    if (!route) return;
    const e = emitter.emit({ type: 'tabPress', target: route.key, canPreventDefault: true });
    if (nom !== ouvert && !e.defaultPrevented) navigateToTab(route.key);
  };

  return (
    // Le rond dépasse sur le contenu : la marge négative évite de perdre cette hauteur.
    <View accessibilityRole="tablist" style={[styles.zone, { width: largeur, marginBottom: 12 + bas }]}>
      <View style={styles.fond}>
        <Svg width={largeur + 2} height={BARRE + 5} viewBox={`-1 -1 ${largeur + 2} ${BARRE + 5}`}>
          <Path d={d} fill={c.ombre} opacity={0.08} transform="translate(0 3)" />
          <Path d={d} fill={c.surfaceContainer} stroke={c.outlineVariant} strokeWidth={1} />
        </Svg>
      </View>
      {ONGLETS.map(({ nom, titre, icone: Icone }) => {
        const actif = nom === ouvert;
        const milieu = nom === 'accueil';
        const pastille = nom === 'journee' ? badge : undefined;
        return (
          <Pressable
            key={nom}
            testID={`onglet-${nom}`}
            onPress={() => aller(nom)}
            accessibilityRole="tab"
            accessibilityState={{ selected: actif }}
            aria-selected={actif}
            accessibilityLabel={pastille ? `${titre}, ${retard} bassin${retard > 1 ? 's' : ''} en retard` : titre}
            style={({ pressed }) => [milieu ? styles.milieu : styles.onglet, { opacity: pressed ? 0.7 : 1 }]}>
            {milieu ? (
              <View style={[styles.rond, { backgroundColor: c.primary }]}><Icone couleur={c.onPrimary} taille={28} /></View>
            ) : (
              <Icone couleur={actif ? c.secondary : c.outline} taille={26} />
            )}
            {pastille ? (
              <View style={[styles.pastille, { backgroundColor: c.accent }]}>
                <Text allowFontScaling={false} style={[texte.labelSm, { color: c.onAccent }]}>{pastille}</Text>
              </View>
            ) : null}
            {actif ? <View style={[styles.point, { backgroundColor: c.secondary }]} /> : null}
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  zone: { alignSelf: 'center', flexDirection: 'row', height: BARRE + DEPASSE, marginTop: -DEPASSE, paddingHorizontal: 6, pointerEvents: 'box-none' },
  fond: { position: 'absolute', top: DEPASSE - 1, start: -1, pointerEvents: 'none' },
  onglet: { flex: 1, height: BARRE, marginTop: DEPASSE, alignItems: 'center', justifyContent: 'center' },
  milieu: { width: 2 * (CREUX + ADOUCI), height: BARRE + DEPASSE, alignItems: 'center' },
  rond: { width: ROND, height: ROND, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
  pastille: { position: 'absolute', top: 8, start: '50%', marginStart: 4, minWidth: 20, height: 20, borderRadius: 10, paddingHorizontal: 4, alignItems: 'center', justifyContent: 'center' },
  point: { position: 'absolute', bottom: 8, width: 6, height: 6, borderRadius: 3 },
});
