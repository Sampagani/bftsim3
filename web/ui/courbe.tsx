'use client';

import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react';

import type { Courbe, Trace } from '@/lib/api';
import { court } from '@/lib/format';
import { LETTRES, type Places } from './resultats';

const H = 240;
const M = { haut: 12, droite: 30, bas: 30, gauche: 52 };

/** Pas rond (1, 2 ou 5 × 10ⁿ) pour environ `n` graduations. */
function graduations(a: number, b: number, n: number): number[] {
  const brut = (b - a) / n || 1;
  const p = 10 ** Math.floor(Math.log10(brut));
  const pas = p * ([1, 2, 5, 10].find((k) => k * p >= brut) ?? 10);
  const r: number[] = [];
  for (let v = Math.ceil(a / pas - 1e-9) * pas; v <= b + pas * 1e-6; v += pas) r.push(Number(v.toPrecision(12)));
  return r;
}

/** Indice du point de la trace le plus proche du jour x (t croissant). */
function proche(t: Trace['t'], x: number): number {
  let a = 0;
  let b = t.length - 1;
  while (b - a > 1) {
    const m = (a + b) >> 1;
    if ((t[m] ?? 0) <= x) a = m;
    else b = m;
  }
  return Math.abs((t[a] ?? 0) - x) <= Math.abs((t[b] ?? 0) - x) ? a : b;
}

export function GraphiqueCourbe({ courbe, places, noms }: { courbe: Courbe; places: Places; noms: Record<number, string> }) {
  const boite = useRef<HTMLDivElement>(null);
  const [largeur, setLargeur] = useState(0);
  const [jour, setJour] = useState<number | null>(null);

  useEffect(() => {
    if (!boite.current) return;
    const o = new ResizeObserver(([e]) => setLargeur(Math.round(e.contentRect.width)));
    o.observe(boite.current);
    return () => o.disconnect();
  }, []);

  let bas = Infinity;
  let haut = -Infinity;
  let fin = 0;
  for (const tr of courbe.traces) {
    tr.y.forEach((v, i) => {
      if (v !== null) { bas = Math.min(bas, v); haut = Math.max(haut, v); }
      fin = Math.max(fin, tr.t[i] ?? 0);
    });
  }
  fin = Math.ceil(fin);
  const vide = !Number.isFinite(bas);
  const marge = (haut - bas) * 0.06 || Math.abs(haut) * 0.1 || 1;
  // L'axe part de zéro sauf si la courbe en est loin (pH, température) : un écart y serait invisible.
  const y0 = bas >= 0 && bas < haut * 0.5 ? 0 : bas - marge;
  const y1 = haut + marge;
  const x = (t: number) => M.gauche + (t / (fin || 1)) * (largeur - M.gauche - M.droite);
  const y = (v: number) => H - M.bas - ((v - y0) / (y1 - y0)) * (H - M.haut - M.bas);

  const chemin = (tr: Trace) => {
    let d = '';
    let leve = true;
    tr.y.forEach((v, i) => {
      const t = tr.t[i];
      if (v === null || t === null) { leve = true; return; }
      d += `${leve ? 'M' : 'L'}${x(t).toFixed(1)} ${y(v).toFixed(1)}`;
      leve = false;
    });
    return d;
  };

  // Lettre au bout de chaque courbe, sauf si elle en recouvrirait une autre (la légende suffit alors).
  const bouts: { id: number; x: number; y: number }[] = [];
  if (!vide && courbe.traces.length > 1) {
    for (const tr of courbe.traces) {
      const i = tr.y.findLastIndex((v) => v !== null);
      if (i < 0) continue;
      const b = { id: tr.id, x: x(tr.t[i] ?? 0), y: y(tr.y[i] as number) };
      if (bouts.every((a) => Math.abs(a.y - b.y) > 13 || Math.abs(a.x - b.x) > 18)) bouts.push(b);
    }
  }

  const lecture = jour === null || vide ? null : courbe.traces.flatMap((tr) => {
    const i = proche(tr.t, jour);
    const t = tr.t[i] ?? 0;
    const v = tr.y[i];
    return Math.abs(t - jour) > 1.5 ? [] : [{ id: tr.id, t, v }];
  });

  const viser = (e: PointerEvent<SVGSVGElement>) => {
    const px = e.clientX - e.currentTarget.getBoundingClientRect().left;
    const j = ((px - M.gauche) / (largeur - M.gauche - M.droite)) * fin;
    setJour(Math.min(fin, Math.max(0, j)));
  };
  const clavier = (e: KeyboardEvent) => {
    const pas = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (!pas) return;
    e.preventDefault();
    setJour((j) => Math.min(fin, Math.max(0, (j ?? fin) + pas)));
  };

  const titre = `t-${courbe.cle}`;
  const bulleX = jour === null ? 0 : x(jour);
  return (
    <section className="panneau graphique" aria-labelledby={titre}>
      <h3 id={titre}>{courbe.libelle}</h3>
      <div ref={boite} className="toile">
        {vide ? <p className="discret">Aucune valeur à tracer.</p> : largeur > 0 && (
          <svg width={largeur} height={H} tabIndex={0} role="img" aria-label={`${courbe.libelle} selon le jour. Flèches gauche et droite pour lire les valeurs.`}
            onPointerMove={viser} onPointerDown={viser} onPointerLeave={() => setJour(null)} onKeyDown={clavier} onBlur={() => setJour(null)}>
            {graduations(y0, y1, 4).map((v) => (
              <g key={v}>
                <line className="axe" x1={M.gauche} x2={largeur - M.droite} y1={y(v)} y2={y(v)} />
                <text className="grad" x={M.gauche - 8} y={y(v) + 4} textAnchor="end">{v.toLocaleString('fr-FR', { maximumFractionDigits: 3 })}</text>
              </g>
            ))}
            {graduations(0, fin, largeur < 480 ? 4 : 8).map((t) => (
              <text key={t} className="grad" x={x(t)} y={H - 10} textAnchor="middle">{t === 0 ? 'J0' : t}</text>
            ))}
            {courbe.traces.map((tr) => <path key={tr.id} className={`trait s${places.indexOf(tr.id)}`} d={chemin(tr)} />)}
            {bouts.map((b) => <text key={b.id} className="bout" x={b.x + 8} y={b.y + 4}>{LETTRES[places.indexOf(b.id)]}</text>)}
            {jour !== null && <line className="viseur" x1={bulleX} x2={bulleX} y1={M.haut} y2={H - M.bas} />}
            {lecture?.map((l) => l.v !== null && <circle key={l.id} className={`point s${places.indexOf(l.id)}`} cx={x(l.t)} cy={y(l.v)} r={4.5} />)}
          </svg>
        )}
        {lecture && jour !== null && (
          <div className="bulle" style={bulleX > largeur / 2 ? { right: largeur - bulleX + 12 } : { left: bulleX + 12 }}>
            <span className="repere">Jour {Math.floor(jour)}</span>
            {lecture.map((l) => (
              <span key={l.id} className="lu">
                <i className={`cle s${places.indexOf(l.id)}`} /><b>{l.v === null ? '–' : court(l.v)}</b>
                {courbe.traces.length > 1 && <span>{LETTRES[places.indexOf(l.id)]} · {noms[l.id]}</span>}
              </span>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
