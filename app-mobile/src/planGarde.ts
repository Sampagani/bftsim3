/* F09 : plan complet de chaque bassin gardé sur le téléphone (SQLite ; web : AsyncStorage).
 * Demandé avec `?depuis_version=` : le serveur répond 304 tant que le plan prêt n'a pas changé, et
 * rien n'est retéléchargé. Sans réseau, on rend le plan gardé. Ce plan ne passe pas par le cache
 * persistant des requêtes (meta.garder = false) : il est déjà dans sa propre table. */
import { useQueries } from '@tanstack/react-query';

import { appel, ErreurApi, HorsLigne, Plan } from './api';
import { ouvrirPlans } from './depotJournal';
import { cheminPlan, planAGarder, PlanGarde } from './lib/planLocal';
import { useSession } from './session';

const HEURE = 60 * 60 * 1000;

export async function synchroniserPlan(cfg: Parameters<typeof appel>[0], bassin: string): Promise<PlanGarde | null> {
  const depot = await ouvrirPlans();
  const garde = await depot.lire(bassin);
  try {
    const nouveau = planAGarder(bassin, await appel<Plan>(cfg, cheminPlan(bassin, garde)), Date.now());
    if (!nouveau) return garde; // plan en calcul ou en échec : on garde l'ancien prêt
    await depot.garder(nouveau);
    return nouveau;
  } catch (e) {
    if (e instanceof ErreurApi && e.statut === 304) return garde; // inchangé : rien téléchargé
    if (e instanceof HorsLigne && garde) return garde;
    throw e;
  }
}

/** Plans gardés des bassins (même ordre), mis à jour à l'ouverture puis toutes les heures. */
export function usePlansGardes(bassins: readonly string[]): (PlanGarde | null)[] {
  const { cfg } = useSession();
  const res = useQueries({
    queries: bassins.map((b) => ({
      queryKey: ['plan-garde', cfg?.serveur ?? '', b] as const,
      queryFn: () => synchroniserPlan(cfg!, b),
      enabled: !!cfg,
      staleTime: HEURE,
      refetchInterval: HEURE,
      meta: { garder: false },
    })),
  });
  return res.map((q) => q.data ?? null);
}
