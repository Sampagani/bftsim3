/* Supabase : connexion Google, profil, position et photos de la ferme.
 *
 * Réglages (fichier .env du dossier app-mobile, voir .env.example) :
 *   EXPO_PUBLIC_SUPABASE_URL              adresse du projet Supabase
 *   EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY  clé publique du projet (jamais la clé secrète)
 * Sans ces réglages, l'app marche comme avant, avec le code d'accès seulement. */
import AsyncStorage from '@react-native-async-storage/async-storage';
import { createClient, SupabaseClient } from '@supabase/supabase-js';
import { makeRedirectUri } from 'expo-auth-session';
import * as WebBrowser from 'expo-web-browser';
import { Platform } from 'react-native';

WebBrowser.maybeCompleteAuthSession();

const url = process.env.EXPO_PUBLIC_SUPABASE_URL ?? '';
const cle = process.env.EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY ?? '';

export const supabase: SupabaseClient | null =
  url && cle
    ? createClient(url, cle, {
        auth: {
          storage: AsyncStorage,
          autoRefreshToken: true,
          persistSession: true,
          detectSessionInUrl: Platform.OS === 'web',
          flowType: 'pkce',
        },
      })
    : null;

export const googleDispo = supabase !== null;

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
  if (error || !data.url) throw new Error(error?.message ?? 'Google ne répond pas.');
  const r = await WebBrowser.openAuthSessionAsync(data.url, adresseRetour);
  if (r.type !== 'success') throw new Annule('annulé');
  const retour = new URL(r.url);
  const erreur = retour.searchParams.get('error_description');
  if (erreur) throw new Error(erreur);
  const code = retour.searchParams.get('code');
  if (!code) throw new Error('Google n’a pas renvoyé de code de connexion.');
  const ex = await supabase.auth.exchangeCodeForSession(code);
  if (ex.error) throw new Error(ex.error.message);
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
  if (error) throw new Error(error.message);
  return data as Profil | null;
}

export async function modifierProfil(champs: Partial<Pick<Profil, 'nom' | 'photo_chemin' | 'position_lat' | 'position_lng' | 'position_le'>>): Promise<void> {
  const u = await moiGoogle();
  if (!u) throw new Error('session expirée');
  const { error } = await sb().from('profils').update(champs).eq('id', u.id);
  if (error) throw new Error(error.message);
}

// --------------------------------------------------------------------------- téléphone
/** Numéro au format international : « 20 123 456 » devient +21620123456 (Tunisie par défaut,
 * ou EXPO_PUBLIC_INDICATIF). Lève une erreur si le numéro n'est pas valable. */
export function numeroInternational(saisie: string): string {
  let s = saisie.replace(/[\s.\-()]/g, '');
  if (s.startsWith('00')) s = '+' + s.slice(2);
  if (!s.startsWith('+')) s = '+' + (process.env.EXPO_PUBLIC_INDICATIF ?? '216').replace('+', '') + s.replace(/^0+/, '');
  if (!/^\+[1-9]\d{7,14}$/.test(s)) throw new Error('Numéro non valable : vérifiez-le (ex. 20 123 456 ou +216 20 123 456).');
  return s;
}

/** Pour l'affichage : +21620123456 devient +216 20 123 456. */
export function numeroLisible(n: string | null | undefined): string {
  if (!n) return '—';
  const m = /^\+216(\d{2})(\d{3})(\d{3})$/.exec(n);
  return m ? `+216 ${m[1]} ${m[2]} ${m[3]}` : n;
}

/** Supabase envoie par SMS un code à 6 chiffres au numéro (le compte garde l'ancien numéro tant
 * que le code n'est pas vérifié). */
export async function demanderCodeTelephone(telephone: string): Promise<void> {
  const { error } = await sb().auth.updateUser({ phone: telephone });
  if (error) throw new Error(messageSms(error.message));
}

/** Vérifie le code ; Supabase confirme alors le numéro, recopié dans le profil. */
export async function verifierCodeTelephone(telephone: string, code: string): Promise<void> {
  const { error } = await sb().auth.verifyOtp({ phone: telephone, token: code, type: 'phone_change' });
  if (error) throw new Error(messageSms(error.message));
}

function messageSms(m: string): string {
  const t = m.toLowerCase();
  if (t.includes('expired') || t.includes('invalid')) return 'Code incorrect ou expiré. Vérifiez-le, ou demandez-en un nouveau.';
  if (t.includes('rate') || t.includes('seconds') || t.includes('too many')) return 'Trop de demandes : attendez une minute avant de redemander un code.';
  if (t.includes('provider') || t.includes('sms') || t.includes('phone')) return 'L’envoi de SMS n’est pas encore réglé sur le projet Supabase.';
  return m;
}

/** La ferme reliée à ce compte (créée par le serveur au moment de la liaison). */
export async function lireFerme(): Promise<FermeInfo | null> {
  const { data, error } = await sb().from('fermes').select('*').limit(1).maybeSingle();
  if (error) throw new Error(error.message);
  return data as FermeInfo | null;
}

export async function modifierFerme(id: string, champs: Partial<Pick<FermeInfo, 'lat' | 'lng' | 'adresse' | 'photo_chemin'>>): Promise<void> {
  const u = await moiGoogle();
  const { error } = await sb().from('fermes').update({ ...champs, maj_par: u?.id ?? null }).eq('id', id);
  if (error) throw new Error(error.message);
}

// --------------------------------------------------------------------------- photos
export type Espace = 'avatars' | 'fermes';

/** Envoie une image (adresse locale renvoyée par le sélecteur de photos) ; renvoie son chemin. */
export async function envoyerPhoto(espace: Espace, dossier: string, uri: string, type = 'image/jpeg'): Promise<string> {
  const corps = await (await fetch(uri)).arrayBuffer();
  const ext = type === 'image/png' ? 'png' : type === 'image/webp' ? 'webp' : 'jpg';
  const chemin = `${dossier}/${Date.now()}.${ext}`;
  const { error } = await sb().storage.from(espace).upload(chemin, corps, { contentType: type, upsert: false });
  if (error) throw new Error(error.message);
  return chemin;
}

export async function supprimerPhoto(espace: Espace, chemin: string): Promise<void> {
  const { error } = await sb().storage.from(espace).remove([chemin]);
  if (error) throw new Error(error.message);
}

/** Les photos sont privées : on obtient une adresse valable une heure. */
export async function adressesPhotos(espace: Espace, chemins: string[]): Promise<Record<string, string>> {
  if (!chemins.length) return {};
  const { data, error } = await sb().storage.from(espace).createSignedUrls(chemins, 3600);
  if (error) throw new Error(error.message);
  const r: Record<string, string> = {};
  for (const x of data) if (x.path && x.signedUrl) r[x.path] = x.signedUrl;
  return r;
}

export async function photosDeFerme(fermeId: string): Promise<string[]> {
  const { data, error } = await sb().storage.from('fermes').list(fermeId, { limit: 60, sortBy: { column: 'created_at', order: 'desc' } });
  if (error) throw new Error(error.message);
  return data.filter((f) => f.id).map((f) => `${fermeId}/${f.name}`);
}
