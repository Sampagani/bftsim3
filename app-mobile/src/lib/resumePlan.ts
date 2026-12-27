/* Chiffres d'un plan calculé, partagés par l'onglet Plan et l'écran « Résultat prévu » (I06) :
   une seule source, donc les mêmes chiffres partout. Pur, sans React. */
import { avecUnite, dateLongue, nombre } from './format';

export type ResumeFinCycle = {
  survie_pct?: number | null; fcr?: number | null; poids_final_g?: number | null; biomasse_finale_kg?: number | null;
  aliment_total_kg?: number | null; marge?: number | null; libelle_marge?: string | null; monnaie?: string | null;
  marges?: Record<string, number | null> | null; marges_texte?: string | null;
};

/** Une phrase sur ce que les trois marges comparent (vide pour un plan d'avant). */
export function texteMarges(s: ResumeFinCycle): string {
  return s.marges?.prudent != null ? s.marges_texte ?? '' : '';
}

/** Grands chiffres (survie, FCR) et lignes détaillées de la prévision de fin de cycle. */
export function chiffresFinCycle(s: ResumeFinCycle): { grands: [string, string][]; lignes: [string, string][] } {
  const argent = (v: number | null | undefined) => nombre(v, 0) + (s.monnaie ? '\u202f' + s.monnaie : '');
  const m = s.marges;
  const marge = s.libelle_marge || 'Marge';
  const marges: [string, string][] = m?.prudent != null
    ? [[`${marge}, cas prudent`, argent(m.prudent)], [`${marge}, cas prévu`, argent(s.marge)], [`${marge}, bon cas`, argent(m.bon)]]
    : [[marge, argent(s.marge)]];
  return {
    grands: [['Survie', nombre(s.survie_pct, 1) + '\u202f%'], ['FCR', nombre(s.fcr, 2)]],
    lignes: [
      ['Poids moyen final', avecUnite(s.poids_final_g, 'g', 0)],
      ['Biomasse finale', avecUnite(s.biomasse_finale_kg, 'kg', 0)],
      ['Aliment à distribuer', avecUnite(s.aliment_total_kg, 'kg', 0)],
      ...marges,
    ],
  };
}

/** Date de récolte prévue (AAAA-MM-JJ) : mise en charge + durée du plan, sans fuseau horaire. */
export function dateRecolte(miseEnEau: string, dureeJ: number): string | null {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(miseEnEau);
  if (!m) return null;
  const d = new Date(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]) + dureeJ));
  return d.toISOString().slice(0, 10);
}

export type Semaine = { n: number; debut: number; fin: number; aliment: number; carbone: number; poids: number | null; biomasse: number | null };

/** Tableau semaine par semaine : sommes d'aliment et de carbone, poids et biomasse en fin de semaine. */
export function semaines(
  consignes: readonly { aliment_kg?: number | null; carbone_kg?: number | null }[],
  poids: readonly (number | null)[],
  biomasse: readonly (number | null)[],
): Semaine[] {
  const out: Semaine[] = [];
  const fin = (serie: readonly (number | null)[], j: number) => (serie.length ? serie[Math.min(serie.length - 1, j)] ?? null : null);
  for (let w = 0; w * 7 < consignes.length; w++) {
    const sem = consignes.slice(w * 7, w * 7 + 7);
    out.push({
      n: w + 1,
      debut: w * 7,
      fin: w * 7 + sem.length - 1,
      aliment: sem.reduce((a, x) => a + (x.aliment_kg || 0), 0),
      carbone: sem.reduce((a, x) => a + (x.carbone_kg || 0), 0),
      poids: fin(poids, w * 7 + 7),
      biomasse: fin(biomasse, w * 7 + 7),
    });
  }
  return out;
}

/** Numéro de la semaine du jour j (1 = jours 0 à 6) ; null hors du cycle. */
export function semaineDuJour(j: number, dureeJ: number): number | null {
  return j >= 0 && j < dureeJ ? Math.floor(j / 7) + 1 : null;
}

export type ChampHypothese = { cle: string; libelle: string; unite: string; type: string; choix?: readonly (readonly [string, string])[] | null };

/** Hypothèses du plan lisibles : valeurs de la fiche avec libellé, unité et option choisie. */
export function hypotheses(schema: readonly ChampHypothese[], fiche: Readonly<Record<string, unknown>>, cles: readonly string[]): [string, string][] {
  const out: [string, string][] = [];
  for (const cle of cles) {
    const ch = schema.find((x) => x.cle === cle);
    const v = fiche[cle];
    if (!ch || v === undefined || v === null) continue;
    let t: string;
    if (ch.type === 'booleen') t = v ? 'Oui' : 'Non';
    else if (ch.type === 'choix') {
      const nom = ch.choix?.find(([k]) => k === String(v))?.[1] ?? String(v);
      t = nom.length > 30 ? nom.split(/ \(| :/)[0] : nom;  // sans la précision quand elle est trop longue
    }
    else if (ch.type === 'date' && typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v)) t = `${dateLongue(v)} ${v.slice(0, 4)}`;
    else if (typeof v === 'number') t = avecUnite(v, ch.unite, ch.type === 'entier' ? 0 : Number.isInteger(v) ? 0 : 2);
    else t = String(v) + (ch.unite ? '\u202f' + ch.unite : '');
    out.push([ch.libelle, t]);
  }
  return out;
}
