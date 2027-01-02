/* useMaJournee (H01, H06, H08) : la journée du jour de chaque bassin (`/bassins/{b}/aujourdhui`),
 * lue par le cache des requêtes (hors ligne : dernière journée connue), fusionnée avec le journal
 * local par `construireMaJournee` (src/lib/maJournee.ts). Une seule route par bassin en attendant
 * `/api/journee` (tâche R03). */
import { useQueries } from '@tanstack/react-query';
import { useMemo } from 'react';

import { appel, HorsLigne, Journee, ResumeBassin } from './api';
import { useLecture, useReperes } from './lecture';
import { saisieLocale } from './lib/journal';
import { BassinDuJour, construireMaJournee, MaJournee } from './lib/maJournee';
import { jourDuCycle, journeeLocale } from './lib/planLocal';
import { flocParJour, type Repere } from './lib/seuils';
import { usePlansGardes } from './planGarde';
import { cleLecture } from './requetes';
import { useSession } from './session';

const PERIODE_MS = 10 * 60 * 1000;

export type EtatMaJournee = MaJournee & {
  /** Bassins de la ferme (même ceux sans journée lisible). */
  bassins: ResumeBassin[];
  /** Journées lues (serveur ou téléphone), une par bassin lisible. */
  lus: BassinDuJour[];
  chargement: boolean;
  /** Rien à montrer : erreur de la liste, ou aucune journée lue. */
  erreur: Error | null;
  /** Au moins une journée vient du téléphone faute de réseau. */
  ancien: boolean;
  /** Bassins dont la journée est construite sur le téléphone depuis le plan gardé (F10). */
  locales: string[];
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

  const plans = usePlansGardes(bassins.map((b) => b.bassin));
  const { reperes } = useReperes();

  // Un bassin illisible ne cache pas les autres.
  const lus: BassinDuJour[] = [];
  const locales: string[] = [];
  let majLe: number | null = null;
  let ancien = liste.ancien;
  const maintenant = new Date();
  jours.forEach((q, i) => {
    const b = bassins[i];
    const garde = plans[i];
    // F10 : sans journée d'aujourd'hui (pas de réseau depuis hier, ou jamais lue), le plan gardé suffit.
    const miseEnEau = (garde?.plan as { mise_en_eau?: string } | undefined)?.mise_en_eau;
    const jour = miseEnEau ? jourDuCycle(miseEnEau, maintenant) : null;
    if (garde && miseEnEau && jour !== null && (!q.data || q.data.j !== jour)) {
      const saisi = { ...(q.data?.j === jour ? numeriques(q.data.saisi) : {}), ...(saisieLocale(journal, b.bassin, jour)?.valeurs ?? {}) };
      const journee = journeeLocale(garde.plan, miseEnEau, jour, saisi, reperes as Record<string, Repere>, flocParJour({}, jour, saisi));
      lus.push({ bassin: b.bassin, nom: b.nom, journee });
      locales.push(b.bassin);
      ancien = true;
      majLe = majLe === null ? garde.garde_le : Math.min(majLe, garde.garde_le);
      return;
    }
    if (!q.data) return;
    lus.push({ bassin: b.bassin, nom: b.nom, journee: q.data });
    majLe = majLe === null ? q.dataUpdatedAt : Math.min(majLe, q.dataUpdatedAt);
    if (q.error instanceof HorsLigne || q.fetchStatus === 'paused') ancien = true;
  });
  const etat = construireMaJournee(lus, journal);
  const erreurJour = jours.find((q) => q.error && !q.data)?.error ?? null;
  const erreur = liste.erreur ?? (bassins.length && !lus.length && erreurJour ? erreurJour : null);

  return {
    ...etat,
    bassins,
    lus,
    chargement: liste.chargement || (bassins.length > 0 && !lus.length && jours.some((q) => q.isPending && q.fetchStatus === 'fetching')),
    erreur,
    ancien,
    locales,
    majLe,
    enRafraichissement: liste.enRafraichissement || jours.some((q) => q.isRefetching),
    rafraichir: () => Promise.all([liste.rafraichir(), ...jours.map((q) => q.refetch())]),
  };
}

function numeriques(v: Readonly<Record<string, number | null | undefined>>): Record<string, number> {
  return Object.fromEntries(Object.entries(v).filter((e): e is [string, number] => typeof e[1] === 'number'));
}
