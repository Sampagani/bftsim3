/* useMaJournee (H01, H06, H08) : la journée du jour de chaque bassin (`/bassins/{b}/aujourdhui`),
 * lue par le cache des requêtes (hors ligne : dernière journée connue), fusionnée avec le journal
 * local par `construireMaJournee` (src/lib/maJournee.ts). Une seule route par bassin en attendant
 * `/api/journee` (tâche R03). */
import { useQueries } from '@tanstack/react-query';
import { useMemo } from 'react';

import { appel, HorsLigne, Journee, ResumeBassin } from './api';
import { useLecture } from './lecture';
import { BassinDuJour, construireMaJournee, MaJournee } from './lib/maJournee';
import { cleLecture } from './requetes';
import { useSession } from './session';

const PERIODE_MS = 10 * 60 * 1000;

export type EtatMaJournee = MaJournee & {
  /** Bassins de la ferme (même ceux sans journée lisible). */
  bassins: ResumeBassin[];
  chargement: boolean;
  /** Rien à montrer : erreur de la liste, ou aucune journée lue. */
  erreur: Error | null;
  /** Au moins une journée vient du téléphone faute de réseau. */
  ancien: boolean;
  /** Heure de la plus ancienne lecture affichée (ms), pour « mis à jour il y a… ». */
  majLe: number | null;
  enRafraichissement: boolean;
  rafraichir: () => Promise<unknown>;
};

export function useMaJournee(): EtatMaJournee {
  const { cfg, journal } = useSession();
  const liste = useLecture<ResumeBassin[]>('/bassins', { refetchInterval: () => PERIODE_MS });
  const bassins = useMemo(() => liste.donnees ?? [], [liste.donnees]);
  const jours = useQueries({
    queries: bassins.map((b) => {
      const chemin = `/bassins/${encodeURIComponent(b.bassin)}/aujourdhui`;
      return {
        queryKey: cleLecture(cfg?.serveur ?? '', chemin),
        queryFn: () => appel<Journee>(cfg!, chemin),
        enabled: !!cfg,
        refetchInterval: PERIODE_MS,
      };
    }),
  });

  // Un bassin illisible ne cache pas les autres.
  const lus: BassinDuJour[] = [];
  let majLe: number | null = null;
  let ancien = liste.ancien;
  jours.forEach((q, i) => {
    if (!q.data) return;
    lus.push({ bassin: bassins[i].bassin, nom: bassins[i].nom, journee: q.data });
    majLe = majLe === null ? q.dataUpdatedAt : Math.min(majLe, q.dataUpdatedAt);
    if (q.error instanceof HorsLigne || q.fetchStatus === 'paused') ancien = true;
  });
  const etat = construireMaJournee(lus, journal);
  const erreurJour = jours.find((q) => q.error && !q.data)?.error ?? null;
  const erreur = liste.erreur ?? (bassins.length && !lus.length && erreurJour ? erreurJour : null);

  return {
    ...etat,
    bassins,
    chargement: liste.chargement || (bassins.length > 0 && !lus.length && jours.some((q) => q.isPending && q.fetchStatus === 'fetching')),
    erreur,
    ancien,
    majLe,
    enRafraichissement: liste.enRafraichissement || jours.some((q) => q.isRefetching),
    rafraichir: () => Promise.all([liste.rafraichir(), ...jours.map((q) => q.refetch())]),
  };
}
