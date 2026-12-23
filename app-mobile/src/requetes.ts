/* F01–F02 : cache des lectures du serveur (TanStack Query), gardé sur le téléphone.
 * - onlineManager suit le réseau (src/reseau.ts), focusManager suit AppState : les écrans se relisent au retour du
 *   réseau et au retour au premier plan ;
 * - le cache est écrit dans AsyncStorage (clé CLES.requetes) et relu au démarrage : hors ligne, un
 *   écran déjà ouvert affiche ses dernières données. */
import AsyncStorage from '@react-native-async-storage/async-storage';
import { createAsyncStoragePersister } from '@tanstack/query-async-storage-persister';
import { defaultShouldDehydrateQuery, focusManager, MutationCache, onlineManager, Query, QueryCache, QueryClient } from '@tanstack/react-query';
import { AppState, Platform } from 'react-native';

import { ouvrirPlans } from './depotJournal';
import { noterErreur } from './journalErreurs';
import { ecouterReseau } from './reseau';

import { CLES, VERSION_STOCKAGE } from './lib/cles';
import { reessayer } from './lib/reessayer';

const SEMAINE = 7 * 24 * 3600 * 1000;

onlineManager.setEventListener((setOnline) => ecouterReseau(setOnline));

if (Platform.OS !== 'web') {
  // En web, TanStack Query suit déjà le focus de la fenêtre.
  focusManager.setEventListener((setFocused) => {
    const s = AppState.addEventListener('change', (etat) => setFocused(etat === 'active'));
    return () => s.remove();
  });
}

export const clientRequetes = new QueryClient({
  // B09 : chaque lecture ou envoi en échec est noté (chemin de l'API seulement, sans code d'accès).
  queryCache: new QueryCache({ onError: (e, q) => noterErreur(String(q.queryKey.slice(2).join(' ') || q.queryKey[0]), e) }),
  mutationCache: new MutationCache({ onError: (e, _v, _c, m) => noterErreur(`envoi ${String(m.options.mutationKey ?? '')}`.trim(), e) }),
  defaultOptions: {
    queries: {
      // Essaie toujours une fois, même si NetInfo se trompe (réseau d'entreprise, web).
      networkMode: 'offlineFirst',
      staleTime: 30 * 1000,
      gcTime: SEMAINE, // au moins la durée de garde du cache, sinon il serait jeté avant d'être écrit
      // Une réponse du serveur (404, 422…) ne change pas en réessayant ; une coupure, si.
      retry: reessayer,
    },
  },
});

export const persisteur = createAsyncStoragePersister({ storage: AsyncStorage, key: CLES.requetes, throttleTime: 1000 });

export const optionsPersistance = {
  persister: persisteur,
  maxAge: SEMAINE,
  buster: String(VERSION_STOCKAGE), // nouveau format de stockage : ancien cache ignoré
  // Les plans gardés (F09) ont leur propre table : ne pas les recopier dans ce cache.
  dehydrateOptions: {
    shouldDehydrateQuery: (q: Query) => q.meta?.garder !== false && defaultShouldDehydrateQuery(q),
  },
};

/** Clé d'une lecture : serveur + chemin de l'API (le code d'accès n'y figure pas : il resterait en
 * clair dans le cache). Le cache est vidé à chaque changement de ferme. */
export function cleLecture(serveur: string, chemin: string): readonly string[] {
  return ['api', serveur, chemin];
}

/** Données de l'ancienne ferme : en mémoire et sur le téléphone. */
export async function viderRequetes(): Promise<void> {
  clientRequetes.clear();
  await persisteur.removeClient();
  await (await ouvrirPlans()).vider(); // plans gardés de l'ancienne ferme (F09)
}

/** Après une saisie acceptée (ou un archivage, R12) : relire la liste, la journée, le bassin et ses jours. */
export function relireBassin(serveur: string, bassin: string): Promise<void> {
  const prefixe = `/bassins/${encodeURIComponent(bassin)}`;
  return clientRequetes.invalidateQueries({
    predicate: (q) => q.queryKey[0] === 'api' && q.queryKey[1] === serveur && typeof q.queryKey[2] === 'string' && (q.queryKey[2] === '/bassins' || q.queryKey[2] === '/journee' || q.queryKey[2].startsWith(prefixe)),
  });
}
