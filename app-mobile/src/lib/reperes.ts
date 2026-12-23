/* K03 : seuils d'alerte. Source : le serveur (`GET /api/reperes`, la même que `terrain.alertes`).
 * Tant qu'il n'a pas répondu (premier lancement hors ligne), copie de secours datée, générée par
 * `outils/cas_alertes.py` et vérifiée à jour par `tests/test_cas_alertes.py`. */
import type { RepereSeuil } from '../api';
import secours from './reperesSecours.json';

export type Reperes = Record<string, RepereSeuil>;

export function reperesDeSecours(): { date: string; reperes: Reperes } {
  return { date: secours.date, reperes: secours.reperes as unknown as Reperes };
}

/** Seuils du serveur s'il en a donné, sinon la copie de secours (avec sa date, pour le dire). */
export function choisirReperes(serveur: Reperes | undefined): { reperes: Reperes; secoursDu: string | null } {
  if (serveur && Object.keys(serveur).length) return { reperes: serveur, secoursDu: null };
  const s = reperesDeSecours();
  return { reperes: s.reperes, secoursDu: s.date };
}
