/* Contrôles des saisies avant envoi au serveur (le serveur recontrôle : ceci évite un aller-retour). */

import { lireNombre, nombre } from './format';

/** Ce qu'il faut savoir d'un champ numérique pour le contrôler. */
export type Borne = { libelle: string; unite?: string | null; mini?: number | null; maxi?: number | null };

function suffixe(unite?: string | null): string {
  return unite ? ' ' + unite : '';
}

/** Message d'erreur pour la valeur lue `n` (null = illisible), ou null si elle convient. */
export function fauteNombre(ch: Borne, n: number | null): string | null {
  if (n === null) return `${ch.libelle} : un nombre est attendu.`;
  const bas = ch.mini ?? null;
  const haut = ch.maxi ?? null;
  if ((bas !== null && n < bas) || (haut !== null && n > haut)) {
    if (bas !== null && haut !== null) return `${ch.libelle} : entre ${nombre(bas, 2)} et ${nombre(haut, 2)}${suffixe(ch.unite)}.`;
    if (bas !== null) return `${ch.libelle} : au moins ${nombre(bas, 2)}${suffixe(ch.unite)}.`;
    return `${ch.libelle} : au plus ${nombre(haut, 2)}${suffixe(ch.unite)}.`;
  }
  return null;
}

/** Mesures du jour : champs vides ignorés ; valeurs lues et fautes. */
export function lireMesures(
  prelevements: readonly (Borne & { cle: string })[],
  saisie: Readonly<Record<string, string | undefined>>,
): { valeurs: Record<string, number>; fautes: string[] } {
  const valeurs: Record<string, number> = {};
  const fautes: string[] = [];
  for (const m of prelevements) {
    const brut = saisie[m.cle];
    if (brut === undefined || brut.trim() === '') continue;
    const n = lireNombre(brut);
    const faute = fauteNombre(m, n);
    if (faute) fautes.push(faute);
    else if (n !== null) valeurs[m.cle] = n;
  }
  return { valeurs, fautes };
}

export type ChampAControler = Borne & {
  cle: string;
  type: 'nombre' | 'entier' | 'booleen' | 'choix' | 'date' | 'texte';
  /** Options d'un choix ([clé, libellé]) ; « '' » peut en être une (monnaie « Non précisée »). */
  choix?: readonly (readonly [string, string])[] | null;
};

/** Fiche d'un nouveau bassin : valeurs converties et fautes (tout champ est obligatoire). */
export function lireFiche(
  schema: readonly ChampAControler[],
  v: Readonly<Record<string, unknown>>,
): { fiche: Record<string, unknown>; fautes: string[]; parChamp: Record<string, string> } {
  const fiche: Record<string, unknown> = {};
  const fautes: string[] = [];
  const parChamp: Record<string, string> = {};
  const fauter = (cle: string, t: string) => {
    fautes.push(t);
    parChamp[cle] = t;
  };
  for (const ch of schema) {
    const x = v[ch.cle];
    if (ch.type === 'booleen') fiche[ch.cle] = !!x;
    else if (ch.type === 'nombre' || ch.type === 'entier') {
      const n = lireNombre(String(x ?? ''));
      const faute = fauteNombre(ch, n);
      if (faute) fauter(ch.cle, faute);
      fiche[ch.cle] = ch.type === 'entier' && n !== null ? Math.round(n) : n;
    } else if (ch.type === 'choix' && ch.choix?.length) {
      const t = String(x ?? '');
      if (!ch.choix.some(([k]) => k === t)) fauter(ch.cle, `${ch.libelle} : à choisir dans la liste.`);
      fiche[ch.cle] = t;
    } else {
      const t = String(x ?? '').trim();
      if (!t) fauter(ch.cle, `${ch.libelle} : à remplir.`);
      else if (ch.type === 'date' && !/^\d{4}-\d{2}-\d{2}$/.test(t)) fauter(ch.cle, `${ch.libelle} : au format AAAA-MM-JJ.`);
      fiche[ch.cle] = t;
    }
  }
  return { fiche, fautes, parChamp };
}
