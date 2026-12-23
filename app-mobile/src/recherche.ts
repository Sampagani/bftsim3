/* Volet chercheur et partage des données (étape 12, X02–X07, X19).
 * Supabase : projets, membres, fermes du projet, consentements, journal des accès (droits : RLS,
 * voir supabase/migrations/20261223090000_projets_consentements.sql).
 * Serveur BFTSim : données anonymisées des fermes consentantes, export CSV, dictionnaire. */
import type { SupabaseClient } from '@supabase/supabase-js';
import { useQuery } from '@tanstack/react-query';

import { adresse, appel, type Config } from './api';
import { versErreurSupabase } from './lib/erreurs';
import type { DonneesRecherche, FermeProjet, VariableRecherche } from './lib/recherche';
import { normaliserCode } from './lib/recherche';
import { jetonGoogle, supabase } from './supabase';
import { useSession } from './session';

export type Projet = { id: string; titre: string; objet: string; code: string; cree_le: string; clos_le: string | null };
export type MembreProjet = { nom: string; role: 'responsable' | 'chercheur'; ajoute_le: string; moi: boolean };
export type AccesProjet = { le: string; qui: string; action: string; quoi: string; alias: string };
export type Participation = {
  projet_id: string; titre: string; objet: string; responsable: string; ferme_id: string; ferme: string;
  accorde: boolean; rejoint_le: string; decide_le: string | null; clos: boolean;
};
export type AccesFerme = { id: number; projet_titre: string; qui: string; action: string; quoi: string; le: string };

/** Supabase est réglé dans cette version de l'app (sinon : pas de projets ni de partage). */
export const rechercheDispo = supabase !== null;

function sb(): SupabaseClient {
  if (!supabase) throw new Error('Connexion Google (Supabase) non réglée dans cette version de l’app.');
  return supabase;
}

async function rpc<T>(nom: string, args: Record<string, unknown> = {}): Promise<T> {
  const { data, error } = await sb().rpc(nom, args);
  if (error) throw versErreurSupabase(error);
  return data as T;
}

// --------------------------------------------------------------------------- chercheur
export async function mesProjets(): Promise<Projet[]> {
  const { data, error } = await sb().from('projets').select('id, titre, objet, code, cree_le, clos_le').order('cree_le', { ascending: false });
  if (error) throw versErreurSupabase(error);
  return (data ?? []) as Projet[];
}

export async function creerProjet(titre: string, objet: string): Promise<Projet> {
  const { data, error } = await sb().from('projets').insert({ titre: titre.trim(), objet: objet.trim() }).select('id, titre, objet, code, cree_le, clos_le').single();
  if (error) throw versErreurSupabase(error);
  return data as Projet;
}

export async function cloreProjet(id: string): Promise<void> {
  const { error } = await sb().from('projets').update({ clos_le: new Date().toISOString() }).eq('id', id);
  if (error) throw versErreurSupabase(error);
}

export const fermesDuProjet = (p: string) => rpc<FermeProjet[]>('fermes_du_projet', { p });
export const membresDuProjet = (p: string) => rpc<MembreProjet[]>('membres_du_projet', { p });
export const accesDuProjet = (p: string) => rpc<AccesProjet[]>('acces_du_projet', { p });
export const ajouterChercheur = (p: string, adresse: string) => rpc<null>('ajouter_chercheur', { p, adresse });

// --------------------------------------------------------------------------- éleveur
export const mesParticipations = () => rpc<Participation[]>('mes_participations');
export const rejoindreProjet = (code: string, ferme: string) => rpc<string>('rejoindre_projet', { code_projet: normaliserCode(code), ferme });
export const deciderConsentement = (p: string, ferme: string, oui: boolean) => rpc<null>('decider_consentement', { p, ferme, oui });
export const quitterProjet = (p: string, ferme: string) => rpc<null>('quitter_projet', { p, ferme });

/** X19 : accès des chercheurs aux données de mes fermes (RLS : membres de la ferme seulement). */
export async function accesAMesFermes(): Promise<AccesFerme[]> {
  const { data, error } = await sb().from('journal_acces_donnees').select('id, projet_titre, qui, action, quoi, le').order('le', { ascending: false }).limit(100);
  if (error) throw versErreurSupabase(error);
  return (data ?? []) as AccesFerme[];
}

// --------------------------------------------------------------------------- serveur BFTSim
/** Les routes de recherche veulent la session Google du chercheur (son rôle et ses projets sont
 * dans Supabase) ; le serveur refuse un code d'accès (401) sauf en mode d'essai sans Supabase. */
const cfgRecherche = (cfg: Config): Config => cfg;

export function lireDonnees(cfg: Config, projet: string): Promise<DonneesRecherche> {
  return appel<DonneesRecherche>(cfgRecherche(cfg), `/recherche/donnees?projet=${encodeURIComponent(projet)}`, { signaler: false });
}

export function lireDictionnaire(cfg: Config): Promise<VariableRecherche[]> {
  return appel<VariableRecherche[]>(cfgRecherche(cfg), '/recherche/dictionnaire', { signaler: false });
}

/** Texte d'un CSV du serveur (le corps n'est pas du JSON : pas d'appel()). */
export async function lireCsv(cfg: Config, chemin: string): Promise<string> {
  const c = cfgRecherche(cfg);
  const jeton = c.google ? await jetonGoogle() : c.code;
  const r = await fetch(adresse(c.serveur) + '/api' + chemin, { headers: { Authorization: 'Bearer ' + (jeton ?? '') } });
  if (!r.ok) {
    let detail = 'erreur ' + r.status;
    try {
      const j = (await r.json()) as { detail?: unknown };
      if (typeof j.detail === 'string') detail = j.detail;
    } catch {
      /* corps illisible */
    }
    throw new Error(detail);
  }
  return r.text();
}

// --------------------------------------------------------------------------- lectures (hooks)
// Données de recherche : jamais gardées sur le téléphone (meta garder: false), relues à la demande.
const PAS_GARDER = { garder: false } as const;

export function useProjets() {
  const { cfg } = useSession();
  return useQuery({ queryKey: ['recherche', 'projets', cfg?.serveur], queryFn: mesProjets, enabled: rechercheDispo, meta: PAS_GARDER });
}

export function useProjet(id: string) {
  const projets = useProjets();
  const fermes = useQuery({ queryKey: ['recherche', 'fermes', id], queryFn: () => fermesDuProjet(id), enabled: rechercheDispo && !!id, meta: PAS_GARDER });
  const membres = useQuery({ queryKey: ['recherche', 'membres', id], queryFn: () => membresDuProjet(id), enabled: rechercheDispo && !!id, meta: PAS_GARDER });
  const acces = useQuery({ queryKey: ['recherche', 'acces', id], queryFn: () => accesDuProjet(id), enabled: rechercheDispo && !!id, meta: PAS_GARDER });
  return { projet: projets.data?.find((p) => p.id === id), projets, fermes, membres, acces };
}

/** Chaque lecture est notée au journal des accès des fermes : pas de relecture automatique. */
export function useDonnees(projet: string | null) {
  const { cfg } = useSession();
  return useQuery({
    queryKey: ['recherche', 'donnees', cfg?.serveur, projet],
    queryFn: () => lireDonnees(cfg!, projet!),
    enabled: !!cfg && !!projet,
    staleTime: Infinity,
    refetchOnWindowFocus: false,
    refetchOnReconnect: false,
    retry: false,
    meta: PAS_GARDER,
  });
}

export function useDictionnaire() {
  const { cfg } = useSession();
  return useQuery({ queryKey: ['recherche', 'dictionnaire', cfg?.serveur], queryFn: () => lireDictionnaire(cfg!), enabled: !!cfg, staleTime: Infinity, meta: PAS_GARDER });
}

export function useParticipations(actif: boolean) {
  return useQuery({ queryKey: ['partage', 'participations'], queryFn: mesParticipations, enabled: rechercheDispo && actif, meta: PAS_GARDER });
}

export function useAccesAMesFermes(actif: boolean) {
  return useQuery({ queryKey: ['partage', 'acces'], queryFn: accesAMesFermes, enabled: rechercheDispo && actif, meta: PAS_GARDER });
}
