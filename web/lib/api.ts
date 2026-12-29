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
  bilans: { libelle: string; unite: string; valeurs: (number | null)[] }[];
  courbes_disponibles: Record<string, string>;
  courbes: Courbe[];
};

export type Scenario = { nom: string; description: string };
export type Fiche = { id: number; resume: string; statut: string };
/** [début (jour), fin (jour), part de l'air restante] ; null : case vide. */
export type Panne = [number | null, number | null, number | null];
export type Valeur = string | number | boolean | null | Panne[];
export type Valeurs = Record<string, Valeur>;
/** Description d'un réglage (bftsim3/reglages_web.py). */
export type ChampReglage = {
  cle: string;
  libelle: string;
  unite: string;
  genre: 'nombre' | 'entier' | 'choix' | 'oui_non' | 'pannes';
  aide: string;
  mini: number;
  maxi: number;
  choix: [string | number, string][];
  si: [string, ...(string | boolean)[]][];
};
export type Section = { cle: string; titre: string; resume: string[]; champs: ChampReglage[] };
export type Tranche = { jusqu_a_g: number | null; aliment: string };
export type AlimentSaisi = {
  nom: string; cp: number; fat: number; ash: number; fiber: number; moisture: number; P: number; DE: number | null; prix: number;
};
export type Aliment = AlimentSaisi & { energie: number | null; a_moi: boolean; exemple: boolean };
export type Programme = { nom: string; tranches: Tranche[]; a_moi: boolean };
export type Reglages = {
  sections: Section[];
  valeurs: Valeurs;
  modifiable: boolean;
  prix: { cle: string; libelle: string; unite: string; prix: number; maxi: number; exemple: boolean }[];
  monnaie: string;
  monnaies: Record<string, string>;
  aliments: Aliment[];
  programme: Tranche[];
  programmes: Programme[];
  secondes_par_jour: Record<string, number>;
};
export type Demande = {
  scenario: string;
  fiche: number | null;
  prix_confirmes: true;
  prix: Record<string, number>;
  monnaie: string;
  garder_prix: boolean;
  programme: Tranche[];
  valeurs?: Valeurs;
  enregistrer_sous?: string;
  remplacer?: boolean;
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

type Envoi = { methode: 'POST' | 'PUT' | 'DELETE'; corps?: unknown };

/**
 * `signal` : l'écran n'attend plus la réponse, elle est ignorée (erreur que l'appelant écarte).
 * Il n'est pas donné à fetch : le serveur finirait son travail quand même, et une extension du
 * navigateur qui copie les réponses ferait apparaître une AbortError que personne ne reçoit.
 */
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
    });
  } catch {
    throw new ErreurApi(0, 'Le serveur BFTSim ne répond pas. Vérifiez qu’il est démarré, puis réessayez.');
  }
  if (!r.ok) {
    const corps = (await r.json().catch(() => null)) as { detail?: unknown } | null;
    const texte = typeof corps?.detail === 'string' ? corps.detail : (corps?.detail as { message?: string } | undefined)?.message;
    throw new ErreurApi(r.status, texte ?? `Erreur du serveur (${r.status}).`);
  }
  const recu = (r.status === 204 ? undefined : await r.json()) as T;
  if (signal?.aborted) throw new ErreurApi(0, 'Réponse ignorée : l’écran a changé.');
  return recu;
}

export const lireMoi = (s?: AbortSignal) => lire<Moi>('/moi', s);
export const lireResultats = (s?: AbortSignal) => lire<Resume[]>('/resultats', s);

export const lireScenarios = (s?: AbortSignal) => lire<Scenario[]>('/scenarios', s);
export const lireFiches = (s?: AbortSignal) => lire<Fiche[]>('/fiches', s);
export const lireReglages = (nom: string, s?: AbortSignal) => lire<Reglages>(`/scenarios/${encodeURIComponent(nom)}/reglages`, s);
export const garderPrix = (prix: Record<string, number>, monnaie: string) =>
  lire<void>('/prix', undefined, { methode: 'PUT', corps: { prix, monnaie } });
export const garderAliments = (liste: AlimentSaisi[]) => lire<Aliment[]>('/aliments', undefined, { methode: 'PUT', corps: liste });
export const garderProgramme = (nom: string, tranches: Tranche[]) =>
  lire<Programme[]>('/programmes', undefined, { methode: 'PUT', corps: { nom, tranches } });
export const supprimerProgramme = (nom: string) =>
  lire<Programme[]>(`/programmes?${new URLSearchParams({ nom })}`, undefined, { methode: 'DELETE' });
export const lireCalculs = (s?: AbortSignal) => lire<Calcul[]>('/calculs', s);
export const annulerCalcul = (id: number) => lire<Calcul>(`/calculs/${id}`, undefined, { methode: 'DELETE' });

/** Lance un scénario avec les prix affichés ; `resultat_id` : déjà calculé ; `scenario` : nom retenu. */
export const lancer = (corps: Demande) =>
  lire<{ calcul?: Calcul; resultat_id?: number; scenario?: string }>('/simulations', undefined, { methode: 'POST', corps });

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
