/* B07 : lecture des variables publiques. Chaque process.env.EXPO_PUBLIC_* est écrit en entier : Expo ne
 * remplace que ces accès-là au moment du build. */
import { type Env, fautesConfig } from './lib/config';

export const env: Env = {
  EXPO_PUBLIC_SUPABASE_URL: process.env.EXPO_PUBLIC_SUPABASE_URL,
  EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY: process.env.EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY,
  EXPO_PUBLIC_BFTSIM_SERVEUR: process.env.EXPO_PUBLIC_BFTSIM_SERVEUR,
  EXPO_PUBLIC_INDICATIF: process.env.EXPO_PUBLIC_INDICATIF,
};

/** En développement, un message clair dans la console pour chaque variable mal réglée. */
export function verifierConfig(): void {
  if (!__DEV__) return;
  for (const f of fautesConfig(env)) console.warn(`[config] ${f}`);
}
