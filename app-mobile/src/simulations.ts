/* Volet chercheur, étape 13 : simulations sur le serveur, comparaison, stratégie, références (serveur
 * BFTSim) et essais contrôlés (Supabase, table essais : supabase/migrations/20261223150000_essais.sql).
 * Rien n'est gardé sur le téléphone (meta garder: false) : ce sont des résultats de calcul. */
import { useQuery } from '@tanstack/react-query';

import { appel, type Config } from './api';
import { versErreurSupabase } from './lib/erreurs';
import {
  estActive, type AnalyseEssai, type CatalogueSimulations, type ComparaisonSimulations, type Essai, type Reference,
  type ReglagesSimulation, type ResumeSimulation, type Simulation, type Strategie,
} from './lib/simulations';
import { useSession } from './session';
import { supabase } from './supabase';

const PAS_GARDER = { garder: false } as const;
const R = '/recherche';

// --------------------------------------------------------------------------- appels serveur
export const lireCatalogue = (cfg: Config) => appel<CatalogueSimulations>(cfg, `${R}/scenarios`, { signaler: false });
export const lireSimulations = (cfg: Config) => appel<ResumeSimulation[]>(cfg, `${R}/simulations`, { signaler: false });
export const lireSimulation = (cfg: Config, id: number) => appel<Simulation>(cfg, `${R}/simulations/${id}`, { signaler: false });
export const lireComparaison = (cfg: Config, a: number, b: number) => appel<ComparaisonSimulations>(cfg, `${R}/comparaison?a=${a}&b=${b}`, { signaler: false });
export const lireStrategie = (cfg: Config) => appel<Strategie>(cfg, `${R}/strategie`, { signaler: false });
export const lireReferences = (cfg: Config) => appel<Reference[]>(cfg, `${R}/references`, { signaler: false });

export function lancerSimulation(cfg: Config, scenario: string, reglages: ReglagesSimulation): Promise<ResumeSimulation> {
  return appel<ResumeSimulation>(cfg, `${R}/simulations`, { method: 'POST', body: JSON.stringify({ scenario, reglages }), signaler: false });
}

export function annulerSimulation(cfg: Config, id: number): Promise<ResumeSimulation> {
  return appel<ResumeSimulation>(cfg, `${R}/simulations/${id}`, { method: 'DELETE', signaler: false });
}

export function analyserEssai(cfg: Config, e: Pick<Essai, 'projet_id' | 'variable' | 'temoins' | 'traites' | 'j_debut' | 'j_fin'>): Promise<AnalyseEssai> {
  const q = new URLSearchParams({
    projet: e.projet_id, variable: e.variable, temoin: e.temoins.join(','), traite: e.traites.join(','),
    j_debut: String(e.j_debut), j_fin: String(e.j_fin),
  });
  return appel<AnalyseEssai>(cfg, `${R}/essais/analyse?${q.toString()}`, { signaler: false });
}

// --------------------------------------------------------------------------- essais (Supabase)
const COLONNES = 'id, projet_id, titre, traitement, variable, temoins, traites, j_debut, j_fin, mesures_prevues, cree_le';

function sb() {
  if (!supabase) throw new Error('Connexion Google (Supabase) non réglée dans cette version de l’app.');
  return supabase;
}

export async function essaisDuProjet(projet: string): Promise<Essai[]> {
  const { data, error } = await sb().from('essais').select(COLONNES).eq('projet_id', projet).order('cree_le', { ascending: false });
  if (error) throw versErreurSupabase(error);
  return (data ?? []) as Essai[];
}

export async function lireEssai(id: string): Promise<Essai | null> {
  const { data, error } = await sb().from('essais').select(COLONNES).eq('id', id).maybeSingle();
  if (error) throw versErreurSupabase(error);
  return (data ?? null) as Essai | null;
}

export async function creerEssai(e: Omit<Essai, 'id' | 'cree_le'>): Promise<Essai> {
  const { data: u } = await sb().auth.getUser();
  const { data, error } = await sb().from('essais').insert({ ...e, titre: e.titre.trim(), cree_par: u.user?.id }).select(COLONNES).single();
  if (error) throw versErreurSupabase(error);
  return data as Essai;
}

export async function supprimerEssai(id: string): Promise<void> {
  const { error } = await sb().from('essais').delete().eq('id', id);
  if (error) throw versErreurSupabase(error);
}

// --------------------------------------------------------------------------- lectures (hooks)
export function useCatalogue() {
  const { cfg } = useSession();
  return useQuery({ queryKey: ['simulations', 'catalogue', cfg?.serveur], queryFn: () => lireCatalogue(cfg!), enabled: !!cfg, staleTime: 3600_000, meta: PAS_GARDER });
}

/** Liste relue toutes les 2 s tant qu'un calcul tourne (X08 : progression visible). */
export function useSimulations() {
  const { cfg } = useSession();
  return useQuery({
    queryKey: ['simulations', 'liste', cfg?.serveur],
    queryFn: () => lireSimulations(cfg!),
    enabled: !!cfg,
    refetchInterval: (q) => (q.state.data?.some(estActive) ? 2000 : false),
    meta: PAS_GARDER,
  });
}

export function useSimulation(id: number) {
  const { cfg } = useSession();
  return useQuery({
    queryKey: ['simulations', 'une', cfg?.serveur, id],
    queryFn: () => lireSimulation(cfg!, id),
    enabled: !!cfg && Number.isFinite(id),
    refetchInterval: (q) => (q.state.data && estActive(q.state.data) ? 1500 : false),
    meta: PAS_GARDER,
  });
}

export function useComparaison(a: number, b: number) {
  const { cfg } = useSession();
  return useQuery({
    queryKey: ['simulations', 'comparaison', cfg?.serveur, a, b],
    queryFn: () => lireComparaison(cfg!, a, b),
    enabled: !!cfg && Number.isFinite(a) && Number.isFinite(b) && a !== b,
    staleTime: Infinity,
    meta: PAS_GARDER,
  });
}

export function useStrategie() {
  const { cfg } = useSession();
  return useQuery({ queryKey: ['recherche', 'strategie', cfg?.serveur], queryFn: () => lireStrategie(cfg!), enabled: !!cfg, staleTime: 3600_000, meta: PAS_GARDER });
}

export function useReferences() {
  const { cfg } = useSession();
  return useQuery({ queryKey: ['recherche', 'references', cfg?.serveur], queryFn: () => lireReferences(cfg!), enabled: !!cfg, staleTime: 3600_000, meta: PAS_GARDER });
}

export function useEssais(projet: string) {
  return useQuery({ queryKey: ['recherche', 'essais', projet], queryFn: () => essaisDuProjet(projet), enabled: !!supabase && !!projet, meta: PAS_GARDER });
}

export function useEssai(id: string) {
  return useQuery({ queryKey: ['recherche', 'essai', id], queryFn: () => lireEssai(id), enabled: !!supabase && !!id, meta: PAS_GARDER });
}

/** Analyse à la demande : chaque lecture est notée au journal des fermes, donc pas de relecture auto. */
export function useAnalyse(e: Essai | null | undefined, actif: boolean) {
  const { cfg } = useSession();
  return useQuery({
    queryKey: ['recherche', 'analyse', e?.id],
    queryFn: () => analyserEssai(cfg!, e!),
    enabled: !!cfg && !!e && actif,
    staleTime: Infinity, refetchOnWindowFocus: false, refetchOnReconnect: false, retry: false,
    meta: PAS_GARDER,
  });
}
