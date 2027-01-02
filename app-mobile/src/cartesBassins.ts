/* Les bassins de la ferme, prêts à afficher (accueil et « Mes bassins ») : état du jour, tâches qui restent,
 * urgence en premier. */
import type { ResumeBassin } from './api';
import { etatBassin, type EtatBassin, lireUrgence, type UrgenceAffichee, urgencesTriees } from './lib/accueil';
import { type EtatMaJournee, useMaJournee } from './maJournee';
import { useEnRetard } from './retard';

export type CarteBassin = {
  b: ResumeBassin;
  etat: EtatBassin;
  /** Tâches du jour qui restent ; `null` si la journée n'est pas lue ou si le bassin n'a pas de tâche. */
  reste: number | null;
};

export function useCartesBassins(): { mj: EtatMaJournee; urgences: UrgenceAffichee[]; cartes: CarteBassin[] } {
  const mj = useMaJournee();
  const retard = useEnRetard(true);
  const urgences = urgencesTriees(mj.urgences).map((u) => lireUrgence(u, mj.lus.find((l) => l.bassin === u.bassin)?.journee.saisi));
  const cartes = mj.bassins
    .filter((b) => !b.archive_le)
    .map((b) => {
      const urgence = urgences.find((u) => u.bassin === b.bassin);
      const taches = mj.taches.filter((t) => t.bassin === b.bassin && t.etat !== 'annule');
      return {
        b, urgent: !!urgence,
        etat: etatBassin(b, urgence?.titre ?? null, retard.some((r) => r.bassin === b.bassin), mj.lus.some((l) => l.bassin === b.bassin)),
        reste: taches.length ? taches.filter((t) => !t.faite).length : null,
      };
    })
    .sort((x, y) => Number(y.urgent) - Number(x.urgent));
  return { mj, urgences, cartes };
}
