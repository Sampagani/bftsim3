/* Appels à l'API BFTSim (bftsim3/api.py). Chaque requête porte le code d'accès de
 * l'éleveur, ou le jeton de sa session Google : « Authorization: Bearer <…> ». */
import type { components } from './types/api.gen';

import { jetonGoogle } from './supabase';

import { ErreurApi, HorsLigne } from './lib/erreurs';
import { compatibilite } from './lib/versionApi';

export { ErreurApi, HorsLigne };

/** google : connexion par compte Google (le code est alors vide). */
export type Config = { serveur: string; code: string; google?: boolean };

/** Le serveur connaît le compte Google mais il n'est relié à aucune ferme. */
export const COMPTE_NON_RELIE = 'compte non relié à une ferme';

/** Refus qui concernent la session entière, et non un écran : la garde de routes du
 * `_layout.tsx` y répond (B04) ; les écrans n'ont plus à gérer 401 et 403. */
export type Refus = 'session' | 'non-relie';
const ecouteurs = new Set<(r: Refus) => void>();

export function surRefus(rappel: (r: Refus) => void): () => void {
  ecouteurs.add(rappel);
  return () => {
    ecouteurs.delete(rappel);
  };
}

export function adresse(serveur: string): string {
  let s = serveur.trim().replace(/\/+$/, '');
  if (s && !/^https?:\/\//i.test(s)) s = 'https://' + s;
  return s;
}

/** signaler : false pendant la connexion elle-même (un code faux n'est pas une session perdue). */
export async function appel<T>(cfg: Config, chemin: string, options: RequestInit & { signaler?: boolean } = {}): Promise<T> {
  let r: Response;
  const { signaler = true, ...init } = options;
  const jeton = cfg.google ? await jetonGoogle() : cfg.code;
  if (!jeton) {
    if (signaler) ecouteurs.forEach((f) => f('session'));
    throw new ErreurApi(401, 'session Google expirée');
  }
  const ctl = new AbortController();
  const minuteur = setTimeout(() => ctl.abort(), 15000);
  try {
    r = await fetch(adresse(cfg.serveur) + '/api' + chemin, {
      ...init,
      signal: ctl.signal,
      headers: {
        'Content-Type': 'application/json',
        Authorization: 'Bearer ' + jeton,
        ...(init.headers ?? {}),
      },
    });
  } catch {
    throw new HorsLigne('pas de réseau');
  } finally {
    clearTimeout(minuteur);
  }
  let corps: { detail?: unknown } | null = null;
  try {
    corps = await r.json();
  } catch {
    /* corps vide */
  }
  if (!r.ok) {
    const d = corps?.detail;
    const message = typeof d === 'string' ? d : d ? JSON.stringify(d) : 'erreur ' + r.status;
    if (signaler && r.status === 401) ecouteurs.forEach((f) => f('session'));
    if (signaler && r.status === 403 && message === COMPTE_NON_RELIE) ecouteurs.forEach((f) => f('non-relie'));
    throw new ErreurApi(r.status, message);
  }
  return corps as T;
}

/** D03 : l'adresse mène-t-elle à un serveur BFTSim ? (GET /api/sante, sans code). */
export async function verifierServeur(serveur: string): Promise<void> {
  const ctl = new AbortController();
  const minuteur = setTimeout(() => ctl.abort(), 8000);
  let r: Response;
  try {
    r = await fetch(adresse(serveur) + '/api/sante', { signal: ctl.signal });
  } catch {
    throw new HorsLigne('serveur injoignable');
  } finally {
    clearTimeout(minuteur);
  }
  const corps: unknown = await r.json().catch(() => null);
  if (!r.ok || (corps as { etat?: unknown } | null)?.etat !== 'ok') throw new ServeurInconnu();
  const compat = compatibilite(corps as { api?: unknown; app_min?: unknown });
  if (compat !== 'ok') throw new VersionIncompatible(compat);
}

/** E08 : le serveur et l'app ne parlent pas la même version. */
export class VersionIncompatible extends Error {
  constructor(public cas: 'serveur-ancien' | 'app-ancienne') {
    super(
      cas === 'app-ancienne'
        ? "Cette version de l'app est trop ancienne pour ce serveur. Mettez l'app à jour depuis le Play Store."
        : "Le serveur de votre ferme est trop ancien pour cette app. Demandez à votre conseiller de le mettre à jour.",
    );
    this.name = 'VersionIncompatible';
  }
}

/** L'adresse répond, mais ce n'est pas un serveur BFTSim. */
export class ServeurInconnu extends Error {
  constructor() {
    super('Cette adresse ne mène pas à un serveur BFTSim. Vérifiez-la avec votre conseiller.');
    this.name = 'ServeurInconnu';
  }
}

// ------------------------------------------------------------------ types de l'API
// Générés depuis le schéma OpenAPI du serveur (`npm run types`, ne pas éditer api.gen.ts).
// Ici seulement des alias, et le typage des quantités facultatives des consignes.
type S = components['schemas'];

export type ResumeBassin = S['ResumeBassin'];
export type Recalage = S['Recalage'];
export type Moi = S['Moi'];
export type Deliaison = S['Deliaison'];
export type ChampFiche = S['ChampFiche'];
export type MesureSchema = S['Mesure'];
export type RepereSeuil = S['Repere'];
export type Message = S['Message'];
export type Prelevement = S['Prelevement'];
export type Comparaison = S['Comparaison'];
// Étape 8 (serveur) : tâches structurées, journée de la ferme, journal par lots.
export type TacheServeur = S['Tache'];
export type JourneeFerme = S['JourneeFerme'];
export type ReponseJournal = S['ReponseJournal'];
export type EntreeJournal = S['EntreeJournal'];
export type EntreeRecue = S['EntreeRecue'];

/** Quantités facultatives d'une consigne du jour (`ferme.construire_plan`). */
export type ConsigneQuantite =
  | 'carbone_kg' | 'bicarbonate_kg' | 'purge_m3' | 'purge_boues_kg' | 'echange_m3' | 'curage_m3' | 'curage_boues_kg' | 'sel_kg' | 'phosphore_g' | 'probiotique';

/** Consigne d'un jour : champs nommés par le serveur + quantités facultatives (nombres). */
export type Consigne = S['Consigne'] & Partial<Record<ConsigneQuantite, number>>;

// Intersections et non `Omit` : `Omit` sur un type ouvert (signature d'index) perd les champs nommés.
export type Journee = S['Journee'] & { consignes?: Consigne | null };

export type Plan = S['Plan'] & {
  contenu?: (S['ContenuPlan'] & { consignes: Consigne[] }) | null;
};
