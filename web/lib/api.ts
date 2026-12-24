import { supabase } from './supabase';

/* Formes de l'API /api/dashboard (bftsim3/api_dashboard.py). */
export type Moi = { email: string; nom: string; role: 'operateur' | 'chercheur' | 'admin'; droits: string[] };

export type Resume = {
  id: number;
  nom: string;
  note: string;
  auteur: string;
  cree_le: string;
  duree_d: number;
  monnaie: string;
  modele_actuel: boolean;
};

export type Indicateur = {
  cle: string;
  libelle: string;
  unite: string;
  chiffres: number;
  valeurs: (number | null)[];
  ecarts_pct: (number | null)[];
  meilleur: number | null;
};

export type Trace = { id: number; t: (number | null)[]; y: (number | null)[] };
export type Courbe = { cle: string; libelle: string; traces: Trace[] };

export type Comparaison = {
  resultats: { id: number; nom: string; duree_d: number; monnaie: string; modele_actuel: boolean }[];
  monnaie: string | null;
  indicateurs: Indicateur[];
  entrees: { libelle: string; valeurs: string[] }[];
  courbes_disponibles: Record<string, string>;
  courbes: Courbe[];
};

export class ErreurApi extends Error {
  constructor(readonly statut: number, message: string) {
    super(message);
  }
}

const BASE = (process.env.NEXT_PUBLIC_BFTSIM_API ?? 'http://localhost:8000').replace(/\/$/, '');

/** Données inventées, avec /?exemple, en développement seulement. */
export const modeExemple = (): boolean =>
  process.env.NODE_ENV === 'development' && new URLSearchParams(window.location.search).has('exemple');

async function lire<T>(chemin: string, signal?: AbortSignal): Promise<T> {
  if (process.env.NODE_ENV === 'development' && modeExemple()) {
    const { reponseExemple } = await import('./exemple');
    return reponseExemple(chemin) as T;
  }
  const jeton = (await supabase?.auth.getSession())?.data.session?.access_token;
  if (!jeton) throw new ErreurApi(401, 'Session terminée : reconnectez-vous.');
  let r: Response;
  try {
    r = await fetch(`${BASE}/api/dashboard${chemin}`, { headers: { Authorization: `Bearer ${jeton}` }, signal });
  } catch (e) {
    if (signal?.aborted) throw e;
    throw new ErreurApi(0, 'Le serveur BFTSim ne répond pas. Vérifiez qu’il est démarré, puis réessayez.');
  }
  if (!r.ok) {
    const corps = (await r.json().catch(() => null)) as { detail?: unknown } | null;
    throw new ErreurApi(r.status, typeof corps?.detail === 'string' ? corps.detail : `Erreur du serveur (${r.status}).`);
  }
  return (await r.json()) as T;
}

export const lireMoi = (s?: AbortSignal) => lire<Moi>('/moi', s);
export const lireResultats = (s?: AbortSignal) => lire<Resume[]>('/resultats', s);

/** 1 résultat : on l'ouvre ; 2 à 4 : on les compare au premier. */
export const comparer = (ids: number[], courbes: string[], journalier: boolean, s?: AbortSignal) =>
  lire<Comparaison>(
    `/resultats/comparaison?${new URLSearchParams({
      ids: ids.join(','),
      courbes: courbes.join(','),
      journalier: String(journalier),
    })}`,
    s,
  );
