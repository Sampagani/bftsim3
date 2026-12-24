'use client';

import { useId, useState, type ReactNode } from 'react';

export const enNombre = (t: string): number | null => {
  const s = t.trim().replace(/[\s\u202f]/g, '').replace(',', '.');
  const x = Number(s);
  return s === '' || !Number.isFinite(x) ? null : x;
};
export const enTexte = (x: number | null): string => (x === null ? '' : String(x).replace('.', ','));

/** Saisie d'un nombre, à la virgule ou au point ; null tant que ce n'est pas un nombre. */
export function Nombre({ id, valeur, change, faux, decrit, indice }: {
  id: string; valeur: number | null; change: (x: number | null) => void; faux?: boolean; decrit?: string; indice?: string;
}) {
  const [texte, setTexte] = useState(enTexte(valeur));
  return (
    <input
      id={id} className="saisie" inputMode="decimal" autoComplete="off" placeholder={indice}
      value={enNombre(texte) === valeur ? texte : enTexte(valeur)}
      aria-invalid={faux || undefined} aria-describedby={decrit}
      onChange={(e) => { setTexte(e.target.value); change(enNombre(e.target.value)); }}
    />
  );
}

/** Liste de choix ; les valeurs peuvent être des nombres. */
export function Menu<T extends string | number>({ id, valeur, choix, change }: {
  id: string; valeur: T; choix: readonly (readonly [T, string])[]; change: (x: T) => void;
}) {
  const i = choix.findIndex(([v]) => v === valeur);
  return (
    <div className="menu">
      <select id={id} value={i} onChange={(e) => change(choix[Number(e.target.value)][0])}>
        {i < 0 && <option value={-1} disabled>Choisir</option>}
        {choix.map(([v, nom], k) => <option key={v} value={k}>{nom}</option>)}
      </select>
    </div>
  );
}

export function Bascule({ oui, change, children }: { oui: boolean; change: (x: boolean) => void; children: ReactNode }) {
  return <label className="bascule"><input type="checkbox" role="switch" checked={oui} onChange={(e) => change(e.target.checked)} />{children}</label>;
}

/** Libellé, unité, aide repliée et erreur autour d'une saisie. */
export function Champ({ libelle, unite, aide, erreur, sousTexte, bascule, children }: {
  libelle: string; unite?: string; aide?: string; erreur?: string; sousTexte?: ReactNode; bascule?: boolean;
  children: (id: string, decrit?: string) => ReactNode;
}) {
  const id = useId();
  const [ouvert, setOuvert] = useState(false);
  return (
    <div className="champ">
      <div className="nom">
        {bascule ? children(id) : <label htmlFor={id}>{libelle}{unite && <span className="unite"> {unite}</span>}</label>}
        {aide && <button type="button" className="aide" aria-expanded={ouvert} aria-label={`Aide : ${libelle}`} onClick={() => setOuvert(!ouvert)}>?</button>}
      </div>
      {ouvert && <p className="discret">{aide}</p>}
      {!bascule && children(id, erreur ? `${id}-e` : undefined)}
      {erreur && <p id={`${id}-e`} className="faute"><span aria-hidden="true" className="ocre">▲</span> {erreur}</p>}
      {sousTexte}
    </div>
  );
}
