/* Appels à l'API BFTSim (bftsim3/api.py). Chaque requête porte le code d'accès de
 * l'éleveur, ou le jeton de sa session Google : « Authorization: Bearer <…> ». */
import type { components } from './types/api.gen';
import AsyncStorage from '@react-native-async-storage/async-storage';

import { CLES } from './stockage';
import { jetonGoogle } from './supabase';

export class ErreurApi extends Error {
  constructor(public statut: number, message: string) {
    super(message);
  }
}

/** Pas de réseau, serveur injoignable ou trop lent : ce n'est pas un refus du serveur. */
export class HorsLigne extends Error {}

/** google : connexion par compte Google (le code est alors vide). */
export type Config = { serveur: string; code: string; google?: boolean };

/** Le serveur connaît le compte Google mais il n'est relié à aucune ferme. */
export const COMPTE_NON_RELIE = 'compte non relié à une ferme';

export function adresse(serveur: string): string {
  let s = serveur.trim().replace(/\/+$/, '');
  if (s && !/^https?:\/\//i.test(s)) s = 'https://' + s;
  return s;
}

export async function appel<T>(cfg: Config, chemin: string, options: RequestInit = {}): Promise<T> {
  let r: Response;
  const jeton = cfg.google ? await jetonGoogle() : cfg.code;
  if (!jeton) throw new ErreurApi(401, 'session Google expirée');
  const ctl = new AbortController();
  const minuteur = setTimeout(() => ctl.abort(), 15000);
  try {
    r = await fetch(adresse(cfg.serveur) + '/api' + chemin, {
      ...options,
      signal: ctl.signal,
      headers: {
        'Content-Type': 'application/json',
        Authorization: 'Bearer ' + jeton,
        ...(options.headers ?? {}),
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
    throw new ErreurApi(r.status, typeof d === 'string' ? d : d ? JSON.stringify(d) : 'erreur ' + r.status);
  }
  return corps as T;
}

/** Lecture avec repli : la dernière réponse connue est gardée, et rendue hors réseau. */
export async function lireAvecCache<T>(cfg: Config, chemin: string): Promise<{ donnees: T; ancien: boolean }> {
  const cle = CLES.cache + chemin;
  try {
    const donnees = await appel<T>(cfg, chemin);
    AsyncStorage.setItem(cle, JSON.stringify(donnees)).catch(() => {});
    return { donnees, ancien: false };
  } catch (e) {
    if (!(e instanceof HorsLigne)) throw e;
    const gardee = await AsyncStorage.getItem(cle);
    if (gardee === null) throw e;
    return { donnees: JSON.parse(gardee) as T, ancien: true };
  }
}

export async function viderCache(): Promise<void> {
  const cles = (await AsyncStorage.getAllKeys()).filter((k) => k.startsWith(CLES.cache));
  await AsyncStorage.multiRemove(cles);
}

// ------------------------------------------------------------------ types de l'API
// Générés depuis le schéma OpenAPI du serveur (`npm run types`, ne pas éditer api.gen.ts).
// Ici seulement des alias, et le typage des quantités facultatives des consignes.
type S = components['schemas'];

export type ResumeBassin = S['ResumeBassin'];
export type Moi = S['Moi'];
export type ChampFiche = S['ChampFiche'];
export type Message = S['Message'];
export type Prelevement = S['Prelevement'];
export type Comparaison = S['Comparaison'];

/** Quantités facultatives d'une consigne du jour (`ferme.construire_plan`). */
export type ConsigneQuantite =
  | 'carbone_kg' | 'purge_m3' | 'purge_boues_kg' | 'echange_m3' | 'curage_boues_kg' | 'sel_kg' | 'phosphore_g' | 'probiotique';

/** Consigne d'un jour : champs nommés par le serveur + quantités facultatives (nombres). */
export type Consigne = S['Consigne'] & Partial<Record<ConsigneQuantite, number>>;

// Intersections et non `Omit` : `Omit` sur un type ouvert (signature d'index) perd les champs nommés.
export type Journee = S['Journee'] & { consignes?: Consigne | null };

export type Plan = S['Plan'] & {
  contenu?: (S['ContenuPlan'] & { consignes: Consigne[] }) | null;
};
