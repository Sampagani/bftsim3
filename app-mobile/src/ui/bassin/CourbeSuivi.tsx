/* Courbe du fermier : le prévu (trait de couleur, aire en dégradé) et ses mesures (trait et points d'encre).
 * Les courbes se tracent de gauche à droite à chaque ouverture de la page, sauf si le téléphone réduit les animations.
 * Toucher ou glisser sur la courbe choisit un jour ; l'écran affiche ses deux valeurs au-dessus. */
import { useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { GestureResponderEvent, LayoutChangeEvent, View } from 'react-native';
import Animated, { Easing, useAnimatedStyle, useReducedMotion, useSharedValue, withTiming } from 'react-native-reanimated';
import Svg, { Circle, Defs, G, Line, LinearGradient, Polygon, Polyline, Rect, Stop, Text as SvgText } from 'react-native-svg';

import { Bande, echelle, graduations, resumeCourbe, sousEchantillon } from '@/lib/courbe';
import { nombre } from '@/lib/format';
import { police } from '@/theme';
import { useCouleurs } from '@/ui/theme';

const GAUCHE = 38, DROITE = 10, BAS = 24, HAUT = 18;
/** Au-delà, les points se touchent : seul le trait reste, avec la dernière mesure. */
const MAX_POINTS = 45;

export function CourbeSuivi({ prevu, reel, aujourdhui, choisi, onChoisir, bande, unite, description, hauteur, couleur, nom }: {
  prevu: (number | null)[] | null; reel: [number, number][]; aujourdhui: number; choisi: number; onChoisir: (j: number) => void;
  bande: Bande | null; unite: string; description: string; hauteur: number;
  /** Couleur de la grandeur, et son nom (identifiant du dégradé). */
  couleur: string; nom: string;
}) {
  const c = useCouleurs();
  const [W, setW] = useState(300);
  const H = hauteur;
  const reduit = useReducedMotion();
  const trace = useSharedValue(0);
  useFocusEffect(
    useCallback(() => {
      trace.set(reduit ? 1 : 0);
      if (!reduit) trace.set(withTiming(1, { duration: 1100, easing: Easing.out(Easing.cubic) }));
    }, [reduit, trace]),
  );
  const rideau = useAnimatedStyle(() => ({ width: W * trace.get() }));
  const e = echelle(prevu, reel, bande, { W, H, gauche: GAUCHE, droite: DROITE, bas: BAS, haut: HAUT });
  if (!e) return null;
  const { X, Y, x0, x1, y0, y1 } = e;
  const droite = W - DROITE;
  const trait = (points: readonly (readonly [number, number])[]) => points.map(([j, v]) => `${X(j).toFixed(1)},${Y(v).toFixed(1)}`).join(' ');
  const bas = bande?.bas ?? null, haut = bande?.haut ?? null;
  const gy = graduations(y0, y1);
  const dec = gy.length > 1 ? Math.max(0, Math.min(3, -Math.floor(Math.log10(gy[1] - gy[0]) + 1e-9))) : 0;
  const decY = gy.some((v) => Math.abs(v * 10 ** dec - Math.round(v * 10 ** dec)) > 1e-6) ? dec + 1 : dec;
  const ordonnes = [...reel].sort((a, b) => a[0] - b[0]);
  const visibles = ordonnes.length > MAX_POINTS ? ordonnes.slice(-1) : ordonnes;
  const mesure = ordonnes.find(([j]) => j === choisi)?.[1];
  const pv = prevu?.[choisi] ?? null;
  // Aire sous le prévu ; sous les mesures quand le plan ne prévoit rien.
  const ligne: readonly (readonly [number, number])[] = prevu ? sousEchantillon(prevu) : ordonnes;
  const aire = ligne.length > 1 ? `${X(ligne[0][0]).toFixed(1)},${Y(y0)} ${trait(ligne)} ${X(ligne[ligne.length - 1][0]).toFixed(1)},${Y(y0)}` : null;
  const borner = (j: number) => Math.max(Math.ceil(x0), Math.min(Math.floor(x1), j));
  const viser = (ev: GestureResponderEvent) => onChoisir(borner(Math.round(x0 + ((ev.nativeEvent.locationX - GAUCHE) / (droite - GAUCHE)) * (x1 - x0))));
  const xAuj = aujourdhui > x0 && aujourdhui < x1 ? X(aujourdhui) : null;
  const ancre = xAuj === null ? 'middle' : xAuj > droite - 36 ? 'end' : xAuj < GAUCHE + 36 ? 'start' : 'middle';
  return (
    <View
      testID="courbe-zone"
      onLayout={(ev: LayoutChangeEvent) => setW(Math.max(240, ev.nativeEvent.layout.width))}
      accessible
      accessibilityRole="adjustable"
      accessibilityLabel={`${description}. ${resumeCourbe(prevu, reel, unite)}`}
      accessibilityValue={{ text: `Jour ${choisi}` }}
      accessibilityActions={[{ name: 'increment', label: 'Jour suivant' }, { name: 'decrement', label: 'Jour précédent' }]}
      onAccessibilityAction={(ev) => onChoisir(borner(choisi + (ev.nativeEvent.actionName === 'increment' ? 1 : -1)))}
      onStartShouldSetResponder={() => true}
      onResponderGrant={viser}
      onResponderMove={viser}>
      {/* Le dessin ne reçoit pas le toucher : la position lue est toujours celle de la zone. */}
      <View pointerEvents="none">
        <Svg width={W} height={H}>
          {gy.map((v) => (
            <G key={'y' + v}>
              <Line x1={GAUCHE} x2={droite} y1={Y(v)} y2={Y(v)} stroke={c.surfaceContainerHigh} />
              <SvgText x={GAUCHE - 6} y={Y(v) + 4} fontSize={12} textAnchor="end" fill={c.onSurfaceVariant} fontFamily={police.mono}>{nombre(v, decY)}</SvgText>
            </G>
          ))}
          {bas !== null && bas > y0 ? (
            <G>
              <Rect x={GAUCHE} y={Y(Math.min(bas, y1))} width={droite - GAUCHE} height={Y(y0) - Y(Math.min(bas, y1))} fill={c.texteErreur} fillOpacity={0.12} />
              <Line x1={GAUCHE} x2={droite} y1={Y(bas)} y2={Y(bas)} stroke={c.texteErreur} strokeDasharray="5 4" />
            </G>
          ) : null}
          {haut !== null && haut < y1 ? (
            <G>
              <Rect x={GAUCHE} y={Y(y1)} width={droite - GAUCHE} height={Y(Math.max(haut, y0)) - Y(y1)} fill={c.texteErreur} fillOpacity={0.12} />
              <Line x1={GAUCHE} x2={droite} y1={Y(haut)} y2={Y(haut)} stroke={c.texteErreur} strokeDasharray="5 4" />
            </G>
          ) : null}
          {graduations(x0, x1).filter(Number.isInteger).map((j) => (
            <SvgText key={'x' + j} x={X(j)} y={H - 6} fontSize={12} textAnchor={X(j) > droite - 14 ? 'end' : 'middle'} fill={c.onSurfaceVariant} fontFamily={police.mono}>{`j${j}`}</SvgText>
          ))}
          {xAuj !== null ? (
            <G>
              <Line x1={xAuj} x2={xAuj} y1={HAUT} y2={H - BAS} stroke={c.outline} strokeDasharray="2 4" />
              <SvgText x={xAuj} y={12} fontSize={12} textAnchor={ancre} fill={c.onSurfaceVariant} fontFamily={police.sansMoyen}>aujourd’hui</SvgText>
            </G>
          ) : null}
        </Svg>
        <Animated.View style={[{ position: 'absolute', top: 0, left: 0, height: H, overflow: 'hidden' }, rideau]}>
          <Svg width={W} height={H}>
            <Defs>
              <LinearGradient id={`aire-${nom}`} x1="0" y1="0" x2="0" y2="1">
                <Stop offset="0" stopColor={couleur} stopOpacity={0.5} />
                <Stop offset="1" stopColor={couleur} stopOpacity={0} />
              </LinearGradient>
            </Defs>
            {aire ? <Polygon points={aire} fill={`url(#aire-${nom})`} /> : null}
            {prevu ? <Polyline points={trait(ligne)} fill="none" stroke={couleur} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" /> : null}
            <Polyline points={trait(ordonnes)} fill="none" stroke={c.chartMeasured} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
            {visibles.map(([j, v]) => (
              <Circle key={j} cx={X(j)} cy={Y(v)} r={4.5} fill={c.chartMeasured} stroke={c.surfaceContainer} strokeWidth={1.5} />
            ))}
            {choisi >= x0 && choisi <= x1 ? (
              <G>
                <Line x1={X(choisi)} x2={X(choisi)} y1={HAUT} y2={H - BAS} stroke={c.onSurface} strokeWidth={1} />
                {pv !== null ? <Circle cx={X(choisi)} cy={Y(pv)} r={6} fill={couleur} stroke={c.surfaceContainer} strokeWidth={2} /> : null}
                {mesure !== undefined ? <Circle cx={X(choisi)} cy={Y(mesure)} r={7} fill={c.chartMeasured} stroke={c.surfaceContainer} strokeWidth={2} /> : null}
              </G>
            ) : null}
          </Svg>
        </Animated.View>
      </View>
    </View>
  );
}
