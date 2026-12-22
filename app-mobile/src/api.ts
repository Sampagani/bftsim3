/* Appels à l'API BFTSim (bftsim3/api.py). Chaque requête porte le code d'accès de
 * l'éleveur, ou le jeton de sa session Google : « Authorization: Bearer <…> ». */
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
export type ResumeBassin = {
  bassin: string;
  nom: string;
  fiche: { duree_j: number; mise_en_eau: string; [k: string]: unknown };
  jour: number;
  plan: { id: number; statut: 'calcul' | 'pret' | 'echec'; message: string | null; progression: number | null } | null;
};

export type Moi = { ferme: string; ferme_id: number; nom: string };

export type ChampFiche = {
  cle: string;
  libelle: string;
  groupe: string;
  type: 'nombre' | 'entier' | 'booleen' | 'choix' | 'date' | 'texte';
  unite?: string;
  aide?: string;
  defaut: string | number | boolean | null;
  mini?: number;
  maxi?: number;
  choix?: [string, string][];
};

export type Message = {
  id: number;
  texte: string;
  statut: 'envoye' | 'lu' | 'fait';
  cree_le: string;
  reponse: string | null;
};

export type Prelevement = { cle: string; libelle: string; unite: string; quand: string; mini: number; maxi: number };

/** Quantités facultatives d'une consigne du jour (`ferme.construire_plan`). */
export type ConsigneQuantite =
  | 'carbone_kg' | 'purge_m3' | 'purge_boues_kg' | 'echange_m3' | 'curage_boues_kg' | 'sel_kg' | 'phosphore_g' | 'probiotique';

export type Journee = {
  j: number;
  duree_d: number;
  date: string;
  hors_cycle?: boolean;
  actions_alerte: string[];
  rappels?: string[];
  alertes: string[];
  consignes: null | {
    aliment_kg: number;
    repas: number;
    aliment_par_repas_kg: number;
    heures_repas: string[];
    carbone_source?: string;
  } & Partial<Record<ConsigneQuantite, number>>;
  prevu: Record<string, number | null>;
  prelevements: Prelevement[];
  saisi: Record<string, number | null>;
  messages?: Message[];
};

export type Plan = {
  plan: { pret_le?: string; statut: string };
  contenu: null | {
    resume: Record<string, number | null>;
    consignes: { aliment_kg?: number; carbone_kg?: number }[];
    series: Record<string, (number | null)[]>;
  };
};

export type Comparaison = {
  prevu: Record<string, (number | null)[]> | null;
  reel: Record<string, [number, number][]>;
};
