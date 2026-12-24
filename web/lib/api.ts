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

export type Scenario = { nom: string; description: string };
export type Fiche = { id: number; resume: string; statut: string };
export type Prix = {
  monnaie: string;
  prix: { libelle: string; prix: number; unite: string; exemple: boolean }[];
  tranches: { tranche: string; aliment: string; prix_kg: number; exemple: boolean }[];
  exemples: string[];
};
export type Calcul = {
  id: number;
  titre: string;
  statut: 'en_attente' | 'en_cours' | 'termine' | 'echec' | 'annule';
  progression: number;
  message: string;
  auteur: string;
  cree_le: string;
  resultat_id?: number | null;
  trace?: string;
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

type Envoi = { methode: 'POST' | 'DELETE'; corps?: unknown };

async function lire<T>(chemin: string, signal?: AbortSignal, envoi?: Envoi): Promise<T> {
  if (process.env.NODE_ENV === 'development' && modeExemple()) {
    const { reponseExemple } = await import('./exemple');
    return reponseExemple(chemin, envoi) as T;
  }
  const jeton = (await supabase?.auth.getSession())?.data.session?.access_token;
  if (!jeton) throw new ErreurApi(401, 'Session terminée : reconnectez-vous.');
  let r: Response;
  try {
    r = await fetch(`${BASE}/api/dashboard${chemin}`, {
      method: envoi?.methode ?? 'GET',
      headers: { Authorization: `Bearer ${jeton}`, ...(envoi?.corps ? { 'Content-Type': 'application/json' } : {}) },
      body: envoi?.corps ? JSON.stringify(envoi.corps) : undefined,
      signal,
    });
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

export const lireScenarios = (s?: AbortSignal) => lire<Scenario[]>('/scenarios', s);
export const lireFiches = (s?: AbortSignal) => lire<Fiche[]>('/fiches', s);
export const lirePrix = (nom: string, s?: AbortSignal) => lire<Prix>(`/scenarios/${encodeURIComponent(nom)}/prix`, s);
export const lireCalculs = (s?: AbortSignal) => lire<Calcul[]>('/calculs', s);
export const annulerCalcul = (id: number) => lire<Calcul>(`/calculs/${id}`, undefined, { methode: 'DELETE' });

/** Lance un scénario dont la personne vient de vérifier les prix ; `resultat_id` : déjà calculé. */
export const lancer = (scenario: string, fiche: number | null) =>
  lire<{ calcul?: Calcul; resultat_id?: number }>('/simulations', undefined, {
    methode: 'POST',
    corps: { scenario, fiche, prix_confirmes: true },
  });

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
