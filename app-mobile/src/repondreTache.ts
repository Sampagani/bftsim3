/* Répondre à une tâche (J01–J06) : chaque réponse est une nouvelle entrée du journal, suivie d'un retour
 * au toucher et d'un message. Partagé par l'accueil et Ma journée. */
import { heurePlusTard, type Tache } from './lib/maJournee';
import { hhmm } from './lib/rappels';
import { demanderPermission } from './notifications';
import { useSession } from './session';
import type { Reponse } from './ui/feuilleTache';
import { useToast } from './ui/toast';
import { vibrer } from './vibrer';

export function useRepondreTache(): (t: Tache, r: Reponse) => Promise<void> {
  const { agirTache } = useSession();
  const toast = useToast();
  return async (t, r) => {
    const base = { tache: t.id };
    if (r.etat === 'fait') {
      await agirTache(t.bassin, t.jour, { ...base, etat: 'fait', quantite: r.quantite ?? t.quantite, unite: t.unite });
      vibrer();
      toast(`${t.titre} : fait`);
    } else if (r.etat === 'defait') {
      await agirTache(t.bassin, t.jour, { ...base, etat: 'defait' });
      vibrer('leger');
      toast(`${t.titre} : à faire`, { genre: 'info' });
    } else if (r.etat === 'plus_tard') {
      const jusqu = heurePlusTard(r.choix, new Date());
      await agirTache(t.bassin, t.jour, { ...base, etat: 'plus_tard', jusqu_a: jusqu });
      vibrer('leger');
      toast(`${t.titre} : rappel à ${hhmm(jusqu)}`, { genre: 'info' });
      // K04 : la permission des rappels n'est demandée qu'ici, au premier « Plus tard ».
      void demanderPermission();
    } else {
      await agirTache(t.bassin, t.jour, { ...base, etat: 'annule', motif: r.motif });
      vibrer('leger');
      toast(`${t.titre} : annulée (${r.motif})`, { genre: 'info' });
    }
  };
}
