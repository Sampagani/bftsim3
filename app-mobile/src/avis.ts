/* Cloche du Profil : ce qui demande l'attention de l'éleveur, rassemblé en une liste.
 * Urgences du jour, oxygène de nuit, bassins en retard, rappels du plan, calculs en cours ou finis. */
import { useMemo } from 'react';

import { nombre } from './lib/format';
import { useMaJournee } from './maJournee';
import { useEnRetard } from './retard';

export type Avis = { cle: string; ton: 'danger' | 'attention' | 'info' | 'ok'; titre: string; texte: string; url: string };

export function useAvis(actif: boolean): { avis: Avis[]; importants: number; chargement: boolean } {
  const mj = useMaJournee();
  const retard = useEnRetard(actif);
  const avis = useMemo(() => {
    if (!actif) return [];
    const lien = (b: string) => `/bassin/${encodeURIComponent(b)}`;
    const l: Avis[] = [];
    for (const u of mj.urgences) l.push({ cle: `u-${u.bassin}-${u.titre}`, ton: 'danger', titre: u.titre && u.titre !== u.nom ? `${u.nom} : ${u.titre}` : `${u.nom} : urgence`, texte: u.texte, url: lien(u.bassin) });
    for (const o of mj.o2Nuit ?? []) l.push({ cle: `o2-${o.bassin}`, ton: 'attention', titre: `${o.nom} : oxygène bas cette nuit`, texte: `${nombre(o.valeur, 1)} mg/L prévu vers ${o.heure} h. Laissez les aérateurs en marche.`, url: lien(o.bassin) });
    for (const r of retard) l.push({ cle: `r-${r.bassin}`, ton: 'attention', titre: `${r.nom} : saisie en retard`, texte: r.manquants.join(', '), url: lien(r.bassin) });
    for (const b of mj.bassins) {
      if (b.archive_le) continue;
      if (!b.plan || b.plan.statut === 'calcul') l.push({ cle: `c-${b.bassin}`, ton: 'info', titre: `${b.nom} : calcul du plan`, texte: `${Math.round((b.plan?.progression ?? 0) * 100)} % fait.`, url: lien(b.bassin) });
      else if (b.plan.statut === 'echec') l.push({ cle: `e-${b.bassin}`, ton: 'danger', titre: `${b.nom} : plan en échec`, texte: b.plan.message ?? 'Le calcul du plan a échoué. Ouvrez le bassin pour le relancer.', url: lien(b.bassin) });
    }
    mj.rappels.forEach((r, i) => l.push({ cle: `p-${r.bassin}-${i}`, ton: 'info', titre: r.nom, texte: r.texte, url: lien(r.bassin) }));
    return l;
  }, [actif, mj.urgences, mj.o2Nuit, mj.bassins, mj.rappels, retard]);
  return { avis, importants: avis.filter((a) => a.ton === 'danger' || a.ton === 'attention').length, chargement: mj.chargement };
}
