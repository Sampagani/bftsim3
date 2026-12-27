/* Simulations, comparaison, essais et références du chercheur (étape 13) : logique pure, testée.
 * Le serveur calcule tout (simulations, écarts, analyse d'essai) ; ici on met en forme. */
import type { components } from '../types/api.gen';
import { nombre } from './format';

type S = components['schemas'];
export type CatalogueSimulations = S['CatalogueSimulations'];
export type Scenario = S['Scenario'];
export type Reglage = S['Reglage'];
export type ReglagesSimulation = S['ReglagesSimulation'];
export type ResumeSimulation = S['ResumeSimulation'];
export type Simulation = S['Simulation'];
export type ComparaisonSimulations = S['ComparaisonSimulations'];
export type LigneComparaison = S['LigneComparaison'];
export type AnalyseEssai = S['AnalyseEssai'];
export type Strategie = S['Strategie'];
export type Reference = S['Reference'];
export type LibelleIndicateur = S['LibelleIndicateur'];
export type StatutCalcul = ResumeSimulation['statut'];

export const LIBELLE_STATUT: Record<StatutCalcul, string> = {
  en_attente: 'En file',
  en_cours: 'En cours',
  termine: 'Terminée',
  echec: 'Erreur',
  annule: 'Annulée',
};
export const TON_STATUT: Record<StatutCalcul, 'stable' | 'vigilance' | 'neutre'> = {
  en_attente: 'neutre',
  en_cours: 'neutre',
  termine: 'stable',
  echec: 'vigilance',
  annule: 'neutre',
};

export const estActive = (s: { statut: StatutCalcul }) => s.statut === 'en_attente' || s.statut === 'en_cours';
export const terminees = <T extends { statut: StatutCalcul }>(l: readonly T[]) => l.filter((s) => s.statut === 'termine');

/** Indicateurs montrés en premier sur un résultat (les autres sont dans « Tous les indicateurs »). */
export const INDICATEURS_CLES = ['w_final', 'biomasse', 'survie', 'fcr_dist', 'fcr', 'o2_min', 'nh3_max', 'marge', 'cout_kg'] as const;

export function valeur(v: number | null | undefined, chiffres: number, unite: string): string {
  if (v === null || v === undefined || !Number.isFinite(v)) return '—';
  return unite ? `${nombre(v, chiffres)} ${unite}` : nombre(v, chiffres);
}

/** « +12,3 % », « −4 % », « = » ; null : pas d'écart calculable. */
export function ecartLisible(pct: number | null | undefined): string {
  if (pct === null || pct === undefined || !Number.isFinite(pct)) return '—';
  if (Math.abs(pct) < 0.05) return '=';
  const t = nombre(Math.abs(pct), Math.abs(pct) < 10 ? 1 : 0);
  return `${pct > 0 ? '+' : '−'}${t} %`;
}

/** Curseur à pas fixe : valeur suivante ou précédente, bornée et arrondie au pas. */
export function ajuster(v: number, r: Pick<Reglage, 'mini' | 'maxi' | 'pas'>, sens: 1 | -1): number {
  const n = Math.round((v + sens * r.pas - r.mini) / r.pas) * r.pas + r.mini;
  return Math.min(r.maxi, Math.max(r.mini, Number(n.toFixed(4))));
}

/** Réglages envoyés : seulement ceux qui diffèrent du scénario (titre et traçabilité plus courts). */
export function reglagesModifies(scenario: ReglagesSimulation, choisis: ReglagesSimulation): ReglagesSimulation {
  const out: ReglagesSimulation = {};
  for (const k of ['duration', 't_c', 'densite'] as const) {
    const v = choisis[k];
    if (v !== undefined && v !== null && Math.abs(v - (scenario[k] ?? NaN)) > 1e-9) out[k] = v;
  }
  return out;
}

/** Série journalière d'un résultat → tableau indexé par jour (trait continu de Courbe). */
export function serieParJour(points: readonly (readonly number[])[] | undefined): (number | null)[] {
  if (!points?.length) return [];
  const fin = Math.max(...points.map((p) => p[0]));
  const out: (number | null)[] = Array.from({ length: fin + 1 }, () => null);
  for (const [j, v] of points) out[j] = v;
  return out;
}

export function bornesSeries(listes: readonly (readonly (readonly number[])[] | undefined)[]) {
  const pts = listes.flatMap((l) => l ?? []);
  if (!pts.length) return null;
  return {
    jMin: Math.min(...pts.map((p) => p[0])), jMax: Math.max(...pts.map((p) => p[0])),
    min: Math.min(...pts.map((p) => p[1])), max: Math.max(...pts.map((p) => p[1])),
  };
}

/** X20 : deux colonnes sur tablette et web large. */
export const deuxColonnes = (largeur: number) => largeur >= 900;

export function tempsCalcul(s: Pick<ResumeSimulation, 'statut' | 'progression' | 'message'>): string {
  if (s.statut === 'en_attente') return 'En file d’attente';
  if (s.statut === 'en_cours') return `${Math.round(s.progression * 100)} % · ${s.message || 'calcul'}`;
  if (s.statut === 'echec') return s.message || 'Le calcul a échoué';
  return LIBELLE_STATUT[s.statut];
}

// --------------------------------------------------------------------------- essais (X12, X13)
export type Essai = {
  id: string; projet_id: string; titre: string; traitement: string; variable: string;
  temoins: string[]; traites: string[]; j_debut: number; j_fin: number; mesures_prevues: string; cree_le: string;
};

export function erreurEssai(e: { titre: string; temoins: string[]; traites: string[]; j_debut: number | null; j_fin: number | null }): string | null {
  if (e.titre.trim().length < 3) return 'Donnez un titre d’au moins 3 caractères.';
  if (!e.temoins.length || !e.traites.length) return 'Choisissez au moins un bassin témoin et un bassin traité.';
  if (e.temoins.some((b) => e.traites.includes(b))) return 'Un bassin ne peut pas être à la fois témoin et traité.';
  if (e.j_debut === null || e.j_fin === null || e.j_debut < 0) return 'Indiquez le jour de début et le jour de fin.';
  if (e.j_fin < e.j_debut) return 'Le jour de fin doit venir après le jour de début.';
  return null;
}

/** Phrase de conclusion d'une analyse, sans jargon. */
export function conclusion(a: AnalyseEssai, unite: string): string {
  if (a.difference === null || a.difference === undefined) return 'Pas assez de mesures dans la fenêtre de l’essai pour conclure.';
  const sens = a.difference > 0 ? 'plus haut' : 'plus bas';
  const d = `${nombre(Math.abs(a.difference), 2)}${unite ? ' ' + unite : ''}`;
  if (!a.ic95) return `Traité ${sens} de ${d} que le témoin. Il faut au moins deux bassins par groupe pour savoir si l’écart est net.`;
  const [lo, hi] = a.ic95;
  const net = lo > 0 || hi < 0;
  return net
    ? `Traité ${sens} de ${d} que le témoin : écart net (l’intervalle à 95 % ne contient pas 0).`
    : `Traité ${sens} de ${d} que le témoin, mais l’écart n’est pas net : l’intervalle à 95 % contient 0.`;
}

// --------------------------------------------------------------------------- références (X14)
export function parSection(refs: readonly Reference[]): [string, Reference[]][] {
  const m = new Map<string, Reference[]>();
  for (const r of refs) m.set(r.section, [...(m.get(r.section) ?? []), r]);
  return [...m.entries()];
}

export function filtrerReferences(refs: readonly Reference[], q: string): Reference[] {
  const t = q.trim().toLowerCase();
  if (!t) return [...refs];
  return refs.filter((r) => [r.titre, r.precision, r.section, r.sous_section, ...r.apports].some((x) => x.toLowerCase().includes(t)));
}

// --------------------------------------------------------------------------- stratégie (X17)
export function partPoste(montant: number, total: number): number {
  return total > 0 ? Math.max(0, Math.min(1, montant / total)) : 0;
}

/** « ¤ » des indicateurs monétaires remplacé par la monnaie du résultat (« DA/kg ») ; « monnaie »
 * si le scénario n'en a pas (comme le tableau de bord). */
export const uniteMonnaie = (unite: string, monnaie: string) => unite.replace('¤', monnaie || 'monnaie');

/** Résumé lisible d'une série : début, fin, plus bas, plus haut. */
export function resumeSerie(points: readonly (readonly number[])[] | undefined): { debut: number; fin: number; min: number; max: number } | null {
  if (!points?.length) return null;
  const v = points.map((p) => p[1]);
  return { debut: v[0], fin: v[v.length - 1], min: Math.min(...v), max: Math.max(...v) };
}
