/* E08 : l'app et le serveur parlent-ils la même version de l'API ? */

/** Version de l'API que cette app connaît. À monter avec VERSION_API côté serveur. */
export const API_APP = 1;
/** Plus vieille version du serveur que cette app sait lire. */
export const API_MIN = 1;

export type Compatibilite = 'ok' | 'serveur-ancien' | 'app-ancienne';

export function compatibilite(sante: { api?: unknown; app_min?: unknown } | null): Compatibilite {
  const api = typeof sante?.api === 'number' ? sante.api : 0; // serveur d'avant E08 : version 0
  const appMin = typeof sante?.app_min === 'number' ? sante.app_min : 0;
  if (appMin > API_APP) return 'app-ancienne';
  if (api < API_MIN) return 'serveur-ancien';
  return 'ok';
}
