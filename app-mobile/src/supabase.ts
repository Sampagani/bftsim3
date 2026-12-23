/* Supabase : connexion Google, profil, position et photos de la ferme.
 *
 * Réglages (fichier .env du dossier app-mobile, voir .env.example) :
 *   EXPO_PUBLIC_SUPABASE_URL              adresse du projet Supabase
 *   EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY  clé publique du projet (jamais la clé secrète)
 * Sans ces réglages, l'app marche comme avant, avec le code d'accès seulement. */
import { createClient, SupabaseClient } from '@supabase/supabase-js';
import { makeRedirectUri } from 'expo-auth-session';
import * as WebBrowser from 'expo-web-browser';
import { AppState, Platform } from 'react-native';

import { env } from './config';
import { versErreurSupabase } from './lib/erreurs';
import { stockageSession } from './stockageChiffre';

WebBrowser.maybeCompleteAuthSession();

const url = env.EXPO_PUBLIC_SUPABASE_URL ?? '';
const cle = env.EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY ?? '';

export const supabase: SupabaseClient | null =
  url && cle
    ? createClient(url, cle, {
        auth: {
          storage: stockageSession, // chiffré sur téléphone (D07)
          autoRefreshToken: true,
          persistSession: true,
          detectSessionInUrl: Platform.OS === 'web',
          flowType: 'pkce',
        },
      })
    : null;

export const googleDispo = supabase !== null;

/* D08 : le jeton se renouvelle tant que l'app est au premier plan ; en arrière-plan on arrête
 * (le système peut geler les minuteurs), et au retour le renouvellement reprend tout de suite,
 * même après une heure : la session reste ouverte tant que le jeton de rafraîchissement vaut. */
if (supabase && Platform.OS !== 'web') {
  AppState.addEventListener('change', (etat) => {
    if (etat === 'active') supabase.auth.startAutoRefresh();
    else supabase.auth.stopAutoRefresh();
  });
}

/** Prévient quand la session Google se ferme ailleurs (jeton révoqué, compte supprimé). */
export function surFinDeSession(rappel: () => void): () => void {
  if (!supabase) return () => undefined;
  const { data } = supabase.auth.onAuthStateChange((evenement, session) => {
    if (evenement === 'SIGNED_OUT' || (evenement === 'TOKEN_REFRESHED' && !session)) rappel();
  });
  return () => data.subscription.unsubscribe();
}

/** Adresse de retour après Google : bftsim://auth dans l'app installée, exp://…/--/auth
 * dans Expo Go. Elle doit figurer dans Supabase → Authentication → URL Configuration. */
export const adresseRetour = makeRedirectUri({ scheme: 'bftsim', path: 'auth' });

export class Annule extends Error {}

/** Ouvre la page Google, puis ouvre la session Supabase. */
export async function connexionGoogle(): Promise<void> {
  if (!supabase) throw new Error('Connexion Google non réglée dans cette version de l’app.');
  const { data, error } = await supabase.auth.signInWithOAuth({
    provider: 'google',
    options: { redirectTo: adresseRetour, skipBrowserRedirect: true, queryParams: { prompt: 'select_account' } },
  });
  if (error) throw versErreurSupabase(error);
  if (!data.url) throw new Error('Google ne répond pas.');
  const r = await WebBrowser.openAuthSessionAsync(data.url, adresseRetour);
  if (r.type !== 'success') throw new Annule('annulé');
  const retour = new URL(r.url);
  const erreur = retour.searchParams.get('error_description');
  if (erreur) throw new Error(erreur);
  const code = retour.searchParams.get('code');
  if (!code) throw new Error('Google n’a pas renvoyé de code de connexion.');
  const ex = await supabase.auth.exchangeCodeForSession(code);
  if (ex.error) throw versErreurSupabase(ex.error);
}

/** Jeton de la session Google en cours (renouvelé au besoin), ou null. */
export async function jetonGoogle(): Promise<string | null> {
  if (!supabase) return null;
  const { data } = await supabase.auth.getSession();
  return data.session?.access_token ?? null;
}

export async function sortieGoogle(): Promise<void> {
  if (supabase) await supabase.auth.signOut();
}

// --------------------------------------------------------------------------- données
export type Profil = {
  id: string;
  nom: string | null;
  email: string | null;
  /** Écrit seulement par le serveur, après vérification du code SMS. */
  telephone: string | null;
  telephone_verifie_le: string | null;
  photo_google: string | null;
  photo_chemin: string | null;
  position_lat: number | null;
  position_lng: number | null;
  position_le: string | null;
  /** Migration du 24/12 : absents tant qu'elle n'est pas appliquée. */
  prenom?: string | null;
  naissance?: string | null;
  qualification?: string | null;
  /** Rôle (migration de l'étape 3) ; absent tant qu'elle n'est pas appliquée. */
  role?: Role;
};

export type Role = 'eleveur' | 'technicien' | 'chercheur' | 'admin';

export const ROLES: Record<Role, string> = {
  eleveur: 'Éleveur',
  technicien: 'Technicien',
  chercheur: 'Chercheur',
  admin: 'Administrateur',
};

export type FermeInfo = {
  id: string;
  serveur_ferme_id: number;
  nom: string;
  lat: number | null;
  lng: number | null;
  adresse: string | null;
  photo_chemin: string | null;
};

/** Abandonne au bout de `ms` : sans réseau, Supabase peut attendre très longtemps. */
export function avecDelai<T>(p: Promise<T>, ms = 15000): Promise<T> {
  return new Promise((ok, ko) => {
    const t = setTimeout(() => ko(new Error('Supabase ne répond pas : vérifiez le réseau, puis réessayez.')), ms);
    p.then((v) => { clearTimeout(t); ok(v); }, (e) => { clearTimeout(t); ko(e); });
  });
}

function sb(): SupabaseClient {
  if (!supabase) throw new Error('Supabase non réglé');
  return supabase;
}

export async function moiGoogle(): Promise<{ id: string; email: string } | null> {
  const { data } = await sb().auth.getUser();
  return data.user ? { id: data.user.id, email: data.user.email ?? '' } : null;
}

export async function lireProfil(): Promise<Profil | null> {
  const u = await moiGoogle();
  if (!u) return null;
  const { data, error } = await sb().from('profils').select('*').eq('id', u.id).maybeSingle();
  if (error) throw versErreurSupabase(error);
  return data as Profil | null;
}

export async function modifierProfil(champs: Partial<Pick<Profil, 'nom' | 'prenom' | 'naissance' | 'qualification' | 'photo_chemin' | 'position_lat' | 'position_lng' | 'position_le'>>): Promise<void> {
  const u = await moiGoogle();
  if (!u) throw new Error('session expirée');
  const { error } = await sb().from('profils').update(champs).eq('id', u.id);
  if (error) throw versErreurSupabase(error);
}

// --------------------------------------------------------------------------- téléphone
/** Supabase envoie par SMS un code à 6 chiffres au numéro (le compte garde l'ancien numéro tant
 * que le code n'est pas vérifié). */
export async function demanderCodeTelephone(telephone: string): Promise<void> {
  const { error } = await sb().auth.updateUser({ phone: telephone });
  if (error) throw versErreurSupabase(error);
}

/** Vérifie le code ; Supabase confirme alors le numéro, recopié dans le profil. */
export async function verifierCodeTelephone(telephone: string, code: string): Promise<void> {
  const { error } = await sb().auth.verifyOtp({ phone: telephone, token: code, type: 'phone_change' });
  if (error) throw versErreurSupabase(error);
}


/** La ferme reliée à ce compte (créée par le serveur au moment de la liaison). */
export async function lireFerme(): Promise<FermeInfo | null> {
  const { data, error } = await sb().from('fermes').select('*').limit(1).maybeSingle();
  if (error) throw versErreurSupabase(error);
  return data as FermeInfo | null;
}

export async function modifierFerme(id: string, champs: Partial<Pick<FermeInfo, 'lat' | 'lng' | 'adresse' | 'photo_chemin'>>): Promise<void> {
  const u = await moiGoogle();
  const { error } = await sb().from('fermes').update({ ...champs, maj_par: u?.id ?? null }).eq('id', id);
  if (error) throw versErreurSupabase(error);
}

/** Choisit son rôle (éleveur, technicien, chercheur) ; « admin » ne se choisit pas. */
export async function choisirRole(r: Exclude<Role, 'admin'>): Promise<Role> {
  const { data, error } = await sb().rpc('choisir_role', { r });
  if (error) throw versErreurSupabase(error);
  return data as Role;
}

/** D10 : efface les photos de profil (API Storage), puis le compte, le profil et les liens
 * « membre » (fonction SQL supprimer_mon_compte), puis ferme la session. */
export async function supprimerMonCompte(): Promise<void> {
  const u = await moiGoogle();
  if (!u) throw new Error('session expirée');
  const { data: fichiers, error: e1 } = await sb().storage.from('avatars').list(u.id, { limit: 1000 });
  if (e1) throw versErreurSupabase(e1);
  if (fichiers.length) {
    const { error: e2 } = await sb().storage.from('avatars').remove(fichiers.map((f) => `${u.id}/${f.name}`));
    if (e2) throw versErreurSupabase(e2);
  }
  const { error } = await sb().rpc('supprimer_mon_compte');
  if (error) throw versErreurSupabase(error);
  await sb().auth.signOut({ scope: 'local' });
}

// --------------------------------------------------------------------------- photos
export type Espace = 'avatars' | 'fermes';

/** Envoie une image (adresse locale renvoyée par le sélecteur de photos) ; renvoie son chemin. */
export async function envoyerPhoto(espace: Espace, dossier: string, uri: string, type = 'image/jpeg'): Promise<string> {
  const corps = await (await fetch(uri)).arrayBuffer();
  const ext = type === 'image/png' ? 'png' : type === 'image/webp' ? 'webp' : 'jpg';
  const chemin = `${dossier}/${Date.now()}.${ext}`;
  const { error } = await sb().storage.from(espace).upload(chemin, corps, { contentType: type, upsert: false });
  if (error) throw versErreurSupabase(error);
  return chemin;
}

/** L03 : envoi à un chemin fixé d'avance. Un nouvel essai après coupure ne crée pas de doublon :
 * le fichier déjà présent est signalé « deja ». */
export async function envoyerPhotoA(espace: Espace, chemin: string, uri: string): Promise<'ok' | 'deja'> {
  const corps = await (await fetch(uri)).arrayBuffer();
  const { error } = await sb().storage.from(espace).upload(chemin, corps, { contentType: 'image/jpeg', upsert: false });
  if (!error) return 'ok';
  const statut = (error as { statusCode?: string | number }).statusCode;
  if (String(statut) === '409' || /exist/i.test(error.message)) return 'deja';
  throw versErreurSupabase(error);
}

export async function supprimerPhoto(espace: Espace, chemin: string): Promise<void> {
  const { error } = await sb().storage.from(espace).remove([chemin]);
  if (error) throw versErreurSupabase(error);
}

/** Les photos sont privées : on obtient une adresse valable une heure. */
export async function adressesPhotos(espace: Espace, chemins: string[]): Promise<Record<string, string>> {
  if (!chemins.length) return {};
  const { data, error } = await sb().storage.from(espace).createSignedUrls(chemins, 3600);
  if (error) throw versErreurSupabase(error);
  const r: Record<string, string> = {};
  for (const x of data) if (x.path && x.signedUrl) r[x.path] = x.signedUrl;
  return r;
}

export async function photosDeFerme(fermeId: string): Promise<string[]> {
  const { data, error } = await sb().storage.from('fermes').list(fermeId, { limit: 60, sortBy: { column: 'created_at', order: 'desc' } });
  if (error) throw versErreurSupabase(error);
  return data.filter((f) => f.id).map((f) => `${fermeId}/${f.name}`);
}
