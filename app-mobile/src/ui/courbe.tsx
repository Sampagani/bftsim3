/* Courbe prévu (trait Lagon) contre mesuré (points d'encre), en SVG.
 * Zone d'alerte ombrée au-delà des seuils du serveur (I10) ; toucher un point affiche sa valeur. */
import { useState } from 'react';
import { LayoutChangeEvent, Pressable, Text, View } from 'react-native';
import Svg, { Circle, G, Line, Polyline, Rect, Text as SvgText } from 'react-native-svg';

import { Bande, echelle, resumeCourbe, sousEchantillon } from '../lib/courbe';
import { avecUnite, nombre } from '../lib/format';
import { police, texte } from '../theme';
import { useCouleurs } from './theme';

const GAUCHE = 40, DROITE = 10, BAS = 22, HAUT = 10;

/** bornes : même échelle pour plusieurs courbes empilées (comparaison de bassins, X07). */
export function Courbe({ prevu, reel, description, bande, unite = '', bornes, hauteur = 200 }: {
  prevu: (number | null)[] | null; reel: [number, number][]; description: string; bande?: Bande | null; unite?: string;
  bornes?: { jMin: number; jMax: number; min: number; max: number } | null; hauteur?: number;
}) {
  const c = useCouleurs();
  const H = hauteur;
  const [W, setW] = useState(320);
  const [choisi, setChoisi] = useState<number | null>(null);
  const pourEchelle: [number, number][] = bornes ? [...reel, [bornes.jMin, bornes.min], [bornes.jMax, bornes.max]] : reel;
  const e = echelle(prevu, pourEchelle, bande ?? null, { W, H, gauche: GAUCHE, droite: DROITE, bas: BAS, haut: HAUT });
  if (!e) return null;
  const { X, Y, x0, x1, y0, y1 } = e;
  const points = sousEchantillon(prevu ?? []).map(([j, v]) => `${X(j).toFixed(1)},${Y(v).toFixed(1)}`).join(' ');
  const bas = bande?.bas ?? null, haut = bande?.haut ?? null;
  const p = choisi !== null ? reel[choisi] ?? null : null;
  const pv = p && prevu ? prevu[p[0]] ?? null : null;
  return (
    <View style={{ gap: 6 }}>
      <View onLayout={(ev: LayoutChangeEvent) => setW(Math.max(240, ev.nativeEvent.layout.width))} accessible accessibilityLabel={`${description}. ${resumeCourbe(prevu, reel, unite)}`}>
        <Svg width={W} height={H}>
          {/* Zone d'alerte : sous le seuil bas, au-dessus du seuil haut. */}
          {bas !== null && bas > y0 ? (
            <G>
              <Rect x={GAUCHE} y={Y(Math.min(bas, y1))} width={W - GAUCHE - DROITE} height={Y(y0) - Y(Math.min(bas, y1))} fill={c.texteErreur} fillOpacity={0.12} />
              <Line x1={GAUCHE} x2={W - DROITE} y1={Y(bas)} y2={Y(bas)} stroke={c.texteErreur} strokeDasharray="5 4" />
            </G>
          ) : null}
          {haut !== null && haut < y1 ? (
            <G>
              <Rect x={GAUCHE} y={Y(y1)} width={W - GAUCHE - DROITE} height={Y(Math.max(haut, y0)) - Y(y1)} fill={c.texteErreur} fillOpacity={0.12} />
              <Line x1={GAUCHE} x2={W - DROITE} y1={Y(haut)} y2={Y(haut)} stroke={c.texteErreur} strokeDasharray="5 4" />
            </G>
          ) : null}
          {[0, 1, 2, 3, 4].map((k) => {
            const v = y0 + (k * (y1 - y0)) / 4, y = Y(v);
            return (
              <G key={'y' + k}>
                <Line x1={GAUCHE} x2={W - DROITE} y1={y} y2={y} stroke={c.surfaceContainerHigh} />
                <SvgText x={GAUCHE - 4} y={y + 4} fontSize={10} textAnchor="end" fill={c.onSurfaceVariant} fontFamily={police.mono}>{nombre(v, v < 10 ? 2 : y1 - y0 < 10 ? 1 : 0)}</SvgText>
              </G>
            );
          })}
          {[0, 1, 2, 3, 4].map((k) => {
            const j = x0 + (k * (x1 - x0)) / 4;
            return <SvgText key={'x' + k} x={X(j)} y={H - 6} fontSize={10} textAnchor="middle" fill={c.onSurfaceVariant} fontFamily={police.mono}>{`j${Math.round(j)}`}</SvgText>;
          })}
          {points ? <Polyline points={points} fill="none" stroke={c.chartPlanned} strokeWidth={2.5} strokeLinecap="round" strokeLinejoin="round" /> : null}
          {p ? <Line x1={X(p[0])} x2={X(p[0])} y1={HAUT} y2={H - BAS} stroke={c.onSurfaceVariant} strokeDasharray="2 3" /> : null}
          {reel.map(([j, v], i) => (
            <Circle key={i} cx={X(j)} cy={Y(v)} r={i === choisi ? 7 : 4.5} fill={c.chartMeasured} stroke={i === choisi ? c.chartPlanned : 'none'} strokeWidth={2} />
          ))}
        </Svg>
        {/* Cibles tactiles (32 px) posées sur les points : des Pressable, pas des gestes SVG, pour le web comme le téléphone.
            « left » et non « start » : les coordonnées du SVG ne s'inversent pas en arabe. */}
        {reel.map(([j, v], i) => (
          <Pressable
            key={'t' + i}
            testID={`courbe-point-${i}`}
            onPress={() => setChoisi(i === choisi ? null : i)}
            accessibilityRole="button"
            accessibilityLabel={`Mesure du jour ${j} : ${avecUnite(v, unite, 2)}`}
            style={{ position: 'absolute', left: X(j) - 16, top: Y(v) - 16, width: 32, height: 32, borderRadius: 16 }}
          />
        ))}
      </View>
      {p ? (
        <View testID="courbe-valeur" accessibilityLiveRegion="polite">
          <Text style={[texte.monoMd, { color: c.onSurface }]}>
            Jour {p[0]} : {avecUnite(p[1], unite, 2)} mesuré{pv !== null ? ` · ${nombre(pv, 2)} prévu` : ''}
          </Text>
        </View>
      ) : reel.length ? (
        <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>Touchez un point pour lire la mesure.</Text>
      ) : null}
    </View>
  );
}
