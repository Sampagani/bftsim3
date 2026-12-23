/* useLecture : lecture d'une route GET du serveur, avec cache gardé sur le téléphone (F01–F02).
 * Remplace l'ancien `lireAvecCache`. */
import { useQuery } from '@tanstack/react-query';

import { appel, ErreurApi, HorsLigne } from './api';
import { cleLecture } from './requetes';
import { useSession } from './session';
import { fraicheur } from './lib/fraicheur';
import { choisirReperes, type Reperes } from './lib/reperes';

export type Lecture<T> = {
  donnees: T | undefined;
  /** Données du téléphone : la dernière lecture a échoué faute de réseau. */
  ancien: boolean;
  /** Erreur à montrer : refus du serveur, ou pas de réseau et rien en cache. */
  erreur: Error | null;
  chargement: boolean;
  enRafraichissement: boolean;
  rafraichir: () => Promise<unknown>;
};

export function useLecture<T>(chemin: string | null, options: { refetchInterval?: (d: T | undefined) => number | false; actif?: boolean } = {}): Lecture<T> {
  const { cfg } = useSession();
  const q = useQuery<T, Error>({
    queryKey: cleLecture(cfg?.serveur ?? '', chemin ?? ''),
    queryFn: () => appel<T>(cfg!, chemin!),
    enabled: !!cfg && !!chemin && options.actif !== false,
    staleTime: fraicheur(chemin ?? ''),
    refetchInterval: options.refetchInterval ? (query) => options.refetchInterval!(query.state.data) : undefined,
  });
  const coupure = q.error instanceof HorsLigne || (q.fetchStatus === 'paused' && q.data !== undefined);
  return {
    donnees: q.data,
    ancien: q.data !== undefined && coupure,
    erreur: q.data === undefined ? q.error : q.error instanceof ErreurApi ? q.error : null,
    chargement: q.isPending && q.fetchStatus === 'fetching',
    enRafraichissement: q.isRefetching,
    rafraichir: q.refetch,
  };
}

/** Seuils d'alerte (K03) : ceux du serveur, sinon la copie de secours datée de l'app. */
export function useReperes(): { reperes: Reperes; secoursDu: string | null } {
  return choisirReperes(useLecture<Reperes>('/reperes').donnees);
}
