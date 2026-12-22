/* Erreurs : celles du serveur BFTSim, de Supabase et du réseau, traduites en messages français
 * simples (D02). Logique pure, testée dans src/__tests__/erreurs.test.ts. */

/** Refus du serveur BFTSim (statut HTTP et « detail » renvoyé). */
export class ErreurApi extends Error {
  constructor(public statut: number, message: string) {
    super(message);
    this.name = 'ErreurApi';
  }
}

/** Pas de réseau, serveur injoignable ou trop lent : ce n'est pas un refus du serveur. */
export class HorsLigne extends Error {
  constructor(message = 'pas de réseau') {
    super(message);
    this.name = 'HorsLigne';
  }
}

/** Erreur renvoyée par Supabase (auth, tables, photos), avec son code quand il y en a un. */
export class ErreurSupabase extends Error {
  constructor(public code: string, message: string, public statut?: number) {
    super(message);
    this.name = 'ErreurSupabase';
  }
}

/** Tout ce que Supabase peut renvoyer comme erreur (AuthError, PostgrestError, StorageError). */
export function versErreurSupabase(e: { message: string; code?: unknown; status?: unknown; statusCode?: unknown }): ErreurSupabase {
  const code = typeof e.code === 'string' ? e.code : '';
  const s = Number(e.status ?? e.statusCode);
  return new ErreurSupabase(code, e.message, Number.isFinite(s) ? s : undefined);
}

/** Codes Supabase connus → message. Les codes viennent de @supabase/auth-js (ErrorCode),
 * de PostgREST (PGRST…) et de Postgres (42501, 23505…). */
export const MESSAGES_SUPABASE: Record<string, string> = {
  otp_expired: 'Code incorrect ou expiré. Vérifiez-le, ou demandez-en un nouveau.',
  otp_disabled: 'La vérification par code n’est pas activée sur ce projet.',
  over_sms_send_rate_limit: 'Trop de SMS demandés : attendez une minute avant de redemander un code.',
  over_request_rate_limit: 'Trop de demandes : attendez une minute, puis réessayez.',
  sms_send_failed: 'Le SMS n’a pas pu partir. Vérifiez le numéro, ou réessayez plus tard.',
  phone_provider_disabled: 'L’envoi de SMS n’est pas encore réglé sur le projet Supabase.',
  phone_exists: 'Ce numéro est déjà utilisé par un autre compte.',
  validation_failed: 'Donnée refusée : vérifiez ce que vous avez saisi.',
  session_not_found: 'Votre session a expiré : reconnectez-vous.',
  session_expired: 'Votre session a expiré : reconnectez-vous.',
  refresh_token_not_found: 'Votre session a expiré : reconnectez-vous.',
  refresh_token_already_used: 'Votre session a expiré : reconnectez-vous.',
  bad_jwt: 'Votre session a expiré : reconnectez-vous.',
  user_not_found: 'Ce compte n’existe plus.',
  user_banned: 'Ce compte est suspendu. Contactez votre conseiller.',
  provider_disabled: 'La connexion Google n’est pas activée sur le projet Supabase.',
  bad_oauth_state: 'La connexion Google a été interrompue. Réessayez.',
  bad_oauth_callback: 'La connexion Google a été interrompue. Réessayez.',
  flow_state_expired: 'La connexion Google a pris trop de temps. Réessayez.',
  flow_state_not_found: 'La connexion Google a été interrompue. Réessayez.',
  bad_code_verifier: 'La connexion Google a été interrompue. Réessayez.',
  request_timeout: 'Supabase ne répond pas : vérifiez le réseau, puis réessayez.',
  PGRST301: 'Votre session a expiré : reconnectez-vous.',
  PGRST303: 'Votre session a expiré : reconnectez-vous.',
  '42501': 'Vous n’avez pas le droit de faire cela.',
  '23505': 'Cet élément existe déjà.',
  '22023': 'Valeur non permise.',
};

/** Statuts du serveur BFTSim → message, quand le serveur ne dit rien de plus utile. */
export const MESSAGES_SERVEUR: Record<number, string> = {
  401: 'Ce code d’accès n’est pas reconnu, ou il a été désactivé. Vérifiez-le avec votre conseiller.',
  403: 'Votre compte n’a pas accès à cette ferme.',
  404: 'Introuvable : la donnée a peut-être été supprimée.',
  429: 'Trop de demandes : attendez une minute, puis réessayez.',
  503: 'Le serveur ne peut pas vérifier les comptes Google pour le moment. Utilisez votre code d’accès, ou réessayez plus tard.',
};

const RESEAU = 'Pas de réseau, ou le serveur ne répond pas. Vérifiez la connexion, puis réessayez.';

/** Message à montrer à l'éleveur pour n'importe quelle erreur. */
export function messageErreur(e: unknown): string {
  if (e instanceof HorsLigne) return RESEAU;
  if (e instanceof ErreurSupabase) {
    if (e.code && MESSAGES_SUPABASE[e.code]) return MESSAGES_SUPABASE[e.code];
    if (e.statut === 429) return MESSAGES_SUPABASE.over_request_rate_limit;
    return messageTexte(e.message);
  }
  if (e instanceof ErreurApi) {
    if (e.statut === 422 || e.statut === 409) return premiereLettre(e.message);
    if (e.statut >= 500 && e.statut !== 503) return 'Le serveur a eu un problème. Réessayez dans un moment.';
    return MESSAGES_SERVEUR[e.statut] ?? premiereLettre(e.message);
  }
  if (e instanceof Error) return messageTexte(e.message);
  return 'Une erreur inattendue est survenue.';
}

/** Messages anglais connus (anciennes versions, fetch) ; sinon le texte tel quel. */
function messageTexte(m: string): string {
  const t = m.toLowerCase();
  if (t.includes('network request failed') || t.includes('failed to fetch') || t.includes('networkerror') || t.includes('load failed')) return RESEAU;
  if (t.includes('expired') || t.includes('invalid otp') || t.includes('token has expired')) return MESSAGES_SUPABASE.otp_expired;
  if (t.includes('rate limit') || t.includes('too many')) return MESSAGES_SUPABASE.over_request_rate_limit;
  return premiereLettre(m);
}

function premiereLettre(m: string): string {
  return m ? m[0].toUpperCase() + m.slice(1) : m;
}
