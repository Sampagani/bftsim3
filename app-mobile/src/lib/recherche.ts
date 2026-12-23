/* Volet chercheur (étape 12) : logique pure, sans React ni réseau, testée.
 * Projets et consentements viennent de Supabase ; les données anonymisées, du serveur BFTSim
 * (GET /api/recherche/donnees). */
import type { components } from '../types/api.gen';

export type DonneesRecherche = components['schemas']['DonneesRecherche'];
export type BassinRecherche = components['schemas']['BassinRecherche'];
export type VariableRecherche = components['schemas']['VariableRecherche'];

/** Ferme d'un projet vue par le chercheur : alias seulement (fonction SQL fermes_du_projet). */
export type FermeProjet = { alias: string; accorde: boolean; rejoint_le: string; decide_le: string | null };

export type EtatConsentement = 'accepte' | 'attente' | 'retire';

/** Pas encore décidé = en attente ; décidé puis non = retiré (ou refusé). Refus par défaut. */
export function etatConsentement(f: Pick<FermeProjet, 'accorde' | 'decide_le'>): EtatConsentement {
  if (f.accorde) return 'accepte';
  return f.decide_le ? 'retire' : 'attente';
}

export const LIBELLE_CONSENTEMENT: Record<EtatConsentement, string> = {
  accepte: 'Partage accepté',
  attente: 'En attente',
  retire: 'Refusé ou retiré',
};

export function compterConsentements(fermes: readonly FermeProjet[]): Record<EtatConsentement, number> {
  const n = { accepte: 0, attente: 0, retire: 0 };
  for (const f of fermes) n[etatConsentement(f)] += 1;
  return n;
}

/** Code de projet : 8 caractères hexadécimaux (majuscules), espaces et tirets ignorés. */
export function normaliserCode(saisie: string): string {
  return saisie.replace(/[\s-]/g, '').toUpperCase();
}

export function codeValide(saisie: string): boolean {
  return /^[0-9A-F]{8}$/.test(normaliserCode(saisie));
}

/** « 3F2A 9C1B » : plus facile à dicter au téléphone. */
export function codeLisible(code: string): string {
  const c = normaliserCode(code);
  return c.length === 8 ? `${c.slice(0, 4)} ${c.slice(4)}` : c;
}

export function erreurTitre(titre: string): string | null {
  const t = titre.trim();
  if (t.length < 3) return 'Au moins 3 caractères.';
  if (t.length > 120) return '120 caractères au plus.';
  return null;
}

export type Resume = { fermes: number; bassins: number; jours: number; valeurs: number };

export function resumeDonnees(d: DonneesRecherche): Resume {
  let bassins = 0, jours = 0, valeurs = 0;
  for (const f of d.fermes) {
    for (const b of f.bassins) {
      bassins += 1;
      for (const j of b.jours) {
        const n = Object.keys(j.mesures).length;
        if (n) jours += 1;
        valeurs += n;
      }
    }
  }
  return { fermes: d.fermes.length, bassins, jours, valeurs };
}

/** Grandeurs mesurées (au moins une valeur), dans l'ordre du dictionnaire, avec leur nombre de valeurs. */
export function variablesMesurees(d: DonneesRecherche, dico: readonly VariableRecherche[]): { variable: VariableRecherche; n: number }[] {
  const n = new Map<string, number>();
  for (const f of d.fermes) for (const b of f.bassins) for (const j of b.jours) {
    for (const k of Object.keys(j.mesures)) n.set(k, (n.get(k) ?? 0) + 1);
  }
  return dico.filter((v) => n.has(v.variable)).map((v) => ({ variable: v, n: n.get(v.variable)! }));
}

export type Serie = { bassin: string; points: [number, number][] };

/** X07 : une grandeur, une série par bassin (jour du cycle, valeur), bassins sans valeur écartés. */
export function series(d: DonneesRecherche, variable: string): Serie[] {
  const out: Serie[] = [];
  for (const f of d.fermes) for (const b of f.bassins) {
    const points: [number, number][] = [];
    for (const j of b.jours) {
      const v = j.mesures[variable];
      if (typeof v === 'number') points.push([j.j, v]);
    }
    if (points.length) out.push({ bassin: b.alias, points: points.sort((a, z) => a[0] - z[0]) });
  }
  return out;
}

/** Bassins à comparer d'abord : les 3 qui ont le plus de valeurs pour la grandeur. */
export function bassinsParDefaut(s: readonly Serie[], n = 3): string[] {
  return [...s].sort((a, z) => z.points.length - a.points.length || a.bassin.localeCompare(z.bassin)).slice(0, n).map((x) => x.bassin);
}

/** Même échelle pour toutes les courbes empilées : on compare d'un coup d'œil. */
export function bornesCommunes(s: readonly Serie[]): { jMin: number; jMax: number; min: number; max: number } | null {
  const pts = s.flatMap((x) => x.points);
  if (!pts.length) return null;
  const vs = pts.map((p) => p[1]);
  const js = pts.map((p) => p[0]);
  return { jMin: Math.min(...js), jMax: Math.max(...js), min: Math.min(...vs), max: Math.max(...vs) };
}

export function nomFichier(prefixe: string, jour: string): string {
  return `${prefixe}-${jour}.csv`;
}

/** Ligne du journal des accès, en français simple. */
export function phraseAcces(a: { qui: string; action: string; quoi: string }): string {
  const verbe = a.action === 'exporter' ? 'a exporté' : 'a consulté';
  return `${a.qui} ${verbe} ${a.quoi || 'les données'}`;
}
