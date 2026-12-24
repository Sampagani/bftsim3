'use client';

import type { ChampReglage, Panne, Section, Valeur, Valeurs } from '@/lib/api';
import { Bascule, Champ, enTexte, Menu, Nombre } from './champs';

export const visible = (c: ChampReglage, v: Valeurs): boolean => c.si.every(([cle, ...bonnes]) => bonnes.includes(v[cle] as string | boolean));
export const differe = (a: Valeur, b: Valeur): boolean => JSON.stringify(a) !== JSON.stringify(b);

/** Ce qui ne va pas dans une valeur saisie ; vide si elle convient. Le serveur revérifie. */
export function faute(c: ChampReglage, x: Valeur): string {
  if (c.genre === 'pannes') {
    const i = (x as Panne[]).findIndex(([d, f, a]) => d === null || f === null || a === null || d < 0 || f <= d || a < 0 || a > 1);
    return i < 0 ? '' : `Panne ${i + 1} : la fin vient après le début, l’air restant va de 0 à 1`;
  }
  if (c.genre !== 'nombre' && c.genre !== 'entier') return '';
  if (typeof x !== 'number' || x < c.mini || x > c.maxi) return `Entre ${enTexte(c.mini)} et ${enTexte(c.maxi)}`;
  return c.genre === 'entier' && !Number.isInteger(x) ? 'Un nombre entier' : '';
}

function rappel(c: ChampReglage, x: Valeur): string {
  if (c.genre === 'oui_non') return x ? 'activé' : 'désactivé';
  if (c.genre === 'pannes') return (x as Panne[]).length ? `${(x as Panne[]).length} prévue(s)` : 'aucune';
  const texte = c.genre === 'choix' ? (c.choix.find(([v]) => v === x)?.[1] ?? '') : enTexte(x as number | null);
  return c.unite ? `${texte} ${c.unite}` : texte;
}

export function Sections({ sections, valeurs, origine, modifiable, change }: {
  sections: Section[]; valeurs: Valeurs; origine: Valeurs; modifiable: boolean; change: (cle: string, x: Valeur) => void;
}) {
  return sections.map((s) => {
    const vus = s.champs.filter((c) => visible(c, valeurs));
    const n = vus.filter((c) => differe(valeurs[c.cle], origine[c.cle])).length;
    const fautes = vus.filter((c) => faute(c, valeurs[c.cle])).length;
    return (
      <details key={s.cle} className="carte section">
        <summary>
          <span className="tete">
            <b>{s.titre}</b>
            {fautes > 0
              ? <span className="puce vigilance"><span aria-hidden="true">▲</span> À corriger</span>
              : n > 0 && <span className="puce stable">{n} modifié{n > 1 && 's'}</span>}
          </span>
          <span className="discret">
            {s.resume.map((cle) => s.champs.find((c) => c.cle === cle)!).map((c) => (
              c.genre === 'oui_non' && s.resume.length > 1 ? `${c.libelle} : ${rappel(c, valeurs[c.cle])}` : rappel(c, valeurs[c.cle])
            )).join(' · ')}
          </span>
        </summary>
        <fieldset disabled={!modifiable}>
          <legend className="cache">{s.titre}</legend>
          {vus.map((c) => <Reglage key={c.cle} c={c} x={valeurs[c.cle]} change={(x) => change(c.cle, x)} />)}
        </fieldset>
      </details>
    );
  });
}

function Reglage({ c, x, change }: { c: ChampReglage; x: Valeur; change: (x: Valeur) => void }) {
  if (c.genre === 'oui_non') {
    return <Champ libelle={c.libelle} aide={c.aide} bascule>{() => <Bascule oui={x as boolean} change={change}>{c.libelle}</Bascule>}</Champ>;
  }
  if (c.genre === 'pannes') return <Pannes c={c} pannes={x as Panne[]} change={change} />;
  const erreur = faute(c, x);
  return (
    <Champ libelle={c.libelle} unite={c.unite} aide={c.aide} erreur={erreur}>
      {(id, decrit) => (c.genre === 'choix'
        ? <Menu id={id} valeur={x as string | number} choix={c.choix} change={change} />
        : <Nombre id={id} valeur={x as number | null} change={change} faux={!!erreur} decrit={decrit} />)}
    </Champ>
  );
}

function Pannes({ c, pannes, change }: { c: ChampReglage; pannes: Panne[]; change: (x: Panne[]) => void }) {
  const mettre = (i: number, k: number, x: number | null) => change(pannes.map((p, j) => (j === i ? p.map((y, m) => (m === k ? x : y)) as Panne : p)));
  const erreur = faute(c, pannes);
  return (
    <div className="large rang">
      <p className="discret">{c.aide}</p>
      {pannes.map((p, i) => (
        <div key={i} className="trio">
          {(['Début (jour)', 'Fin (jour)', 'Air restant (0 à 1)'] as const).map((nom, k) => (
            <Champ key={nom} libelle={nom}>{(id) => <Nombre id={id} valeur={p[k]} change={(x) => mettre(i, k, x)} />}</Champ>
          ))}
          <button type="button" className="btn tertiaire" aria-label={`Retirer la panne ${i + 1}`} onClick={() => change(pannes.filter((_, j) => j !== i))}>Retirer</button>
        </div>
      ))}
      {erreur && <p className="faute"><span aria-hidden="true" className="ocre">▲</span> {erreur}</p>}
      <button type="button" className="btn secondaire" onClick={() => change([...pannes, [null, null, 0]])}>Ajouter une panne</button>
    </div>
  );
}
