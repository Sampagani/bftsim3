import { createClient, type SupabaseClient } from '@supabase/supabase-js';

const url = process.env.NEXT_PUBLIC_SUPABASE_URL ?? '';
const cle = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY ?? '';

/** null tant que .env.local n'est pas rempli. */
export const supabase: SupabaseClient | null =
  url && cle ? createClient(url, cle, { auth: { flowType: 'pkce', detectSessionInUrl: true } }) : null;

export async function connexionGoogle(): Promise<void> {
  if (!supabase) return;
  const { error } = await supabase.auth.signInWithOAuth({
    provider: 'google',
    options: { redirectTo: window.location.origin, queryParams: { prompt: 'select_account' } },
  });
  if (error) throw error;
}

export async function deconnexion(): Promise<void> {
  await supabase?.auth.signOut({ scope: 'local' });
}
