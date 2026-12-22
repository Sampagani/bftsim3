/* Courbe prévu (trait Lagon) contre mesuré (points d'encre), en SVG. */
import { useState } from 'react';
import { LayoutChangeEvent, View } from 'react-native';
import Svg, { Circle, G, Line, Polyline, Text as SvgText } from 'react-native-svg';

import { nombre } from '../lib/format';
import { police } from '../theme';
import { useCouleurs } from './theme';

export function Courbe({ prevu, reel, description }: { prevu: (number | null)[] | null; reel: [number, number][]; description: string }) {
  const c = useCouleurs();
  const [W, setW] = useState(320);
  const H = 200, g = 40, d = 10, hb = 22;
  const xs: number[] = [], ys: number[] = [];
  (prevu ?? []).forEach((v, j) => { if (v !== null && v !== undefined) { xs.push(j); ys.push(v); } });
  reel.forEach(([j, v]) => { xs.push(j); ys.push(v); });
  if (!ys.length) return null;
  const x0 = Math.min(0, ...xs), x1 = Math.max(1, ...xs);
  let y0 = Math.min(...ys), y1 = Math.max(...ys);
  if (y1 - y0 < 1e-9) { y0 -= 1; y1 += 1; }
  const m = (y1 - y0) * 0.08;
  y0 = Math.max(0, y0 - m); y1 += m;
  const X = (j: number) => g + ((j - x0) / (x1 - x0)) * (W - g - d);
  const Y = (v: number) => H - hb - ((v - y0) / (y1 - y0)) * (H - hb - d);
  const points = (prevu ?? []).map((v, j) => (v === null || v === undefined ? null : `${X(j).toFixed(1)},${Y(v).toFixed(1)}`)).filter(Boolean).join(' ');
  return (
    <View onLayout={(e: LayoutChangeEvent) => setW(Math.max(240, e.nativeEvent.layout.width))} accessible accessibilityLabel={description}>
      <Svg width={W} height={H}>
        {[0, 1, 2, 3, 4].map((k) => {
          const v = y0 + (k * (y1 - y0)) / 4, y = Y(v);
          return (
            <G key={'y' + k}>
              <Line x1={g} x2={W - d} y1={y} y2={y} stroke={c.surfaceContainerHigh} />
              <SvgText x={g - 4} y={y + 4} fontSize={10} textAnchor="end" fill={c.onSurfaceVariant} fontFamily={police.mono}>{nombre(v, v < 10 ? 2 : 0)}</SvgText>
            </G>
          );
        })}
        {[0, 1, 2, 3, 4].map((k) => {
          const j = x0 + (k * (x1 - x0)) / 4;
          return <SvgText key={'x' + k} x={X(j)} y={H - 6} fontSize={10} textAnchor="middle" fill={c.onSurfaceVariant} fontFamily={police.mono}>{`j${Math.round(j)}`}</SvgText>;
        })}
        {points ? <Polyline points={points} fill="none" stroke={c.chartPlanned} strokeWidth={2.5} strokeLinecap="round" strokeLinejoin="round" /> : null}
        {reel.map(([j, v], i) => <Circle key={i} cx={X(j)} cy={Y(v)} r={4.5} fill={c.chartMeasured} />)}
      </Svg>
    </View>
  );
}
