/* B07 : variables publiques (EXPO_PUBLIC_*) lues et vérifiées au démarrage. Toutes facultatives :
 * sans Supabase, l'app marche avec un code d'accès seulement. Une valeur mal formée est une faute. */
export type Env = {
  EXPO_PUBLIC_SUPABASE_URL?: string;
  EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY?: string;
  EXPO_PUBLIC_BFTSIM_SERVEUR?: string;
  EXPO_PUBLIC_INDICATIF?: string;
};

export function fautesConfig(e: Env): string[] {
  const f: string[] = [];
  const url = e.EXPO_PUBLIC_SUPABASE_URL ?? '';
  const cle = e.EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY ?? '';
  if (!!url !== !!cle) f.push('EXPO_PUBLIC_SUPABASE_URL et EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY vont ensemble : l’une manque.');
  if (url && !/^https:\/\/[^/]+$/.test(url.replace(/\/$/, ''))) f.push(`EXPO_PUBLIC_SUPABASE_URL doit être https://<projet>.supabase.co (reçu : ${url}).`);
  if (/^sb_secret_|service_role/.test(cle)) f.push('EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY est une clé SECRÈTE : la retirer tout de suite, mettre la clé publishable.');
  else if (cle && !/^(sb_publishable_|eyJ)/.test(cle)) f.push('EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY ne ressemble pas à une clé publishable (sb_publishable_…).');
  const s = e.EXPO_PUBLIC_BFTSIM_SERVEUR ?? '';
  if (s && /\s/.test(s)) f.push(`EXPO_PUBLIC_BFTSIM_SERVEUR contient un espace (reçu : « ${s} »).`);
  const i = e.EXPO_PUBLIC_INDICATIF ?? '';
  if (i && !/^\+?\d{1,4}$/.test(i)) f.push(`EXPO_PUBLIC_INDICATIF doit être un indicatif comme 213 ou 216 (reçu : ${i}).`);
  return f;
}
