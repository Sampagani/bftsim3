/* B09 : dernières erreurs gardées sur le téléphone (Profil > À propos), pour aider le conseiller.
 * Rien de personnel : le moment, la source (chemin de l'API, sans code d'accès) et le message. */
export type ErreurNotee = { quand: string; source: string; message: string };
export const MAX_ERREURS = 200;

export function ajouterErreur(liste: ErreurNotee[], e: ErreurNotee, max = MAX_ERREURS): ErreurNotee[] {
  const nette = { ...e, message: e.message.replace(/(code|token|jeton|bearer)[=: ]+\S+/gi, '$1=…').slice(0, 300) };
  return [nette, ...liste].slice(0, max);
}

export function lireErreurs(texte: string | null): ErreurNotee[] {
  try {
    const v: unknown = JSON.parse(texte ?? '[]');
    return Array.isArray(v) ? v.filter((x): x is ErreurNotee => !!x && typeof x === 'object' && typeof (x as ErreurNotee).message === 'string') : [];
  } catch {
    return [];
  }
}
