/* Historique d'un bassin (J08, J09, J12) : entrées reçues par le serveur (tous les téléphones de la
 * ferme) et entrées de ce téléphone pas encore envoyées, fusionnées par uuid, filtrables par jour et
 * par type ; résumé des 7 derniers jours. Sans React : testé dans src/__tests__/historique.test.ts. */
import type { EntreeRecue } from '../api';
import { nombre } from './format';
import { aEnvoyer, corpsMesures, Entree, etatDe, lireCorpsTache, observationsBilan, refusees, type CorpsBilan } from './journal';

export type TypeLigne = 'mesure' | 'tache' | 'bilan' | 'message';
export const FILTRES_TYPE: [TypeLigne | 'tout', string][] = [['tout', 'Tout'], ['tache', 'Tâches'], ['mesure', 'Mesures'], ['bilan', 'Bilans'], ['message', 'Messages']];

export type Ligne = {
  uuid: string; type: TypeLigne; jour: number; quand: number;
  titre: string; detail: string; par: string;
  statut: 'serveur' | 'envoyee' | 'attente' | 'refusee';
  /** Pour le résumé : état de la tâche, morts du bilan. */
  etat?: string; morts?: number | null;
};

const TITRES_FIXES: Record<string, string> = {
  'mesures-matin': 'Mesures du matin', pesee: 'Pesée', 'releve-soir': 'Relevé du soir',
  'apport-carbone_kg': 'Carbone', 'apport-bicarbonate_kg': 'Bicarbonate',
  'apport-purge_m3': 'Purge des boues', 'apport-echange_m3': 'Renouvellement d’eau',
  'apport-curage_m3': 'Curage du fond', 'apport-curage_boues_kg': 'Curage du fond', 'apport-sel_kg': 'Sel', 'apport-phosphore_g': 'Phosphore', 'apport-probiotique': 'Probiotique',
};

export function titreTache(id: string): string {
  if (id.startsWith('repas-')) return `Repas de ${id.slice(6)}`;
  return TITRES_FIXES[id] ?? id;
}

const ETATS: Record<string, string> = { fait: 'Fait', defait: 'Remis à faire', plus_tard: 'Reporté', annule: 'Annulé' };

function versLigne(uuid: string, type: TypeLigne, jour: number, quand: number, corps: Record<string, unknown>, par: string, statut: Ligne['statut']): Ligne {
  if (type === 'tache') {
    const t = lireCorpsTache({ corps: JSON.stringify(corps) } as Entree);
    const etat = t ? etatDe(t) : 'fait';
    const morceaux = [ETATS[etat] ?? etat];
    if (t?.quantite != null) morceaux.push(`${nombre(t.quantite, 2)} ${t.unite ?? ''}`.trim());
    if (t?.motif) morceaux.push(t.motif);
    return { uuid, type, jour, quand, statut, titre: titreTache(t?.tache ?? '?'), detail: morceaux.join(' · '), par: t?.par || par, etat };
  }
  if (type === 'bilan') {
    const b = corps as Partial<CorpsBilan> & { observations?: string };
    const morts = typeof b.morts === 'number' ? b.morts : null;
    const obs = b.observations || observationsBilan(b);
    const detail = [morts != null ? `${morts} mort${morts > 1 ? 's' : ''}` : '', obs].filter(Boolean).join(' · ');
    return { uuid, type, jour, quand, statut, titre: 'Bilan du soir', detail: detail || '—', par: (b.par as string | undefined) || par, morts };
  }
  if (type === 'message') {
    const rep = typeof corps.reponse === 'string' && corps.reponse ? ` : « ${corps.reponse} »` : '';
    return { uuid, type, jour, quand, statut, titre: 'Réponse au conseiller', detail: `${corps.statut === 'fait' ? 'Fait' : 'Lu'}${rep}`, par };
  }
  const valeurs = (corps.valeurs ?? {}) as Record<string, unknown>;
  const n = Object.values(valeurs).filter((v) => typeof v === 'number').length;
  return { uuid, type, jour, quand, statut, titre: 'Mesures', detail: `${n} valeur${n > 1 ? 's' : ''}${corps.remarque ? ` · ${String(corps.remarque)}` : ''}`, par };
}

/** Nom lisible de l'auteur côté serveur : « ferme3:Ali » → « Ali ». */
function nomPar(par: string): string {
  const i = par.indexOf(':');
  return i >= 0 ? par.slice(i + 1) : par;
}

export function fusionner(serveur: EntreeRecue[], journal: Entree[], bassin: string): Ligne[] {
  const out = new Map<string, Ligne>();
  for (const e of serveur) {
    const type = (['mesure', 'tache', 'bilan', 'message'] as const).find((t) => t === e.type);
    if (!type) continue;
    const t = Date.parse(e.recu_le);
    out.set(e.uuid, versLigne(e.uuid, type, e.jour, Number.isNaN(t) ? 0 : t, e.corps, nomPar(e.par), 'serveur'));
  }
  for (const e of journal) {
    if (e.bassin !== bassin || e.type === 'annulation' || out.has(e.uuid)) continue;
    const type: TypeLigne = e.type === 'mesures' ? 'mesure' : e.type;
    let corps: Record<string, unknown>;
    try {
      corps = e.type === 'mesures' ? { ...corpsMesures(e) } : (JSON.parse(e.corps) as Record<string, unknown>);
    } catch {
      continue;
    }
    const statut = e.envoye_le !== null ? 'envoyee' : e.refus !== null ? 'refusee' : 'attente';
    out.set(e.uuid, versLigne(e.uuid, type, e.jour, e.cree_le, corps, '', statut));
  }
  return [...out.values()].sort((a, b) => b.jour - a.jour || b.quand - a.quand);
}

export function filtrer(lignes: Ligne[], type: TypeLigne | 'tout', jour: number | null): Ligne[] {
  return lignes.filter((l) => (type === 'tout' || l.type === type) && (jour === null || l.jour === jour));
}

/** J12 : résumé des 7 derniers jours (jour courant compris). Pour chaque tâche, sa dernière action compte. */
export function resumeSemaine(lignes: Ligne[], jourCourant: number): { faites: number; annulees: number; morts: number; joursMesures: number; bilans: number } {
  const debut = jourCourant - 6;
  const semaine = lignes.filter((l) => l.jour >= debut && l.jour <= jourCourant);
  const derniere = new Map<string, Ligne>();
  for (const l of [...semaine].sort((a, b) => a.quand - b.quand)) if (l.type === 'tache') derniere.set(`${l.jour}|${l.titre}`, l);
  const etats = [...derniere.values()].map((l) => l.etat);
  // Un bilan par jour compte (le plus récent) : un second bilan complète, il ne double pas les morts.
  const bilans = new Map<number, Ligne>();
  for (const l of [...semaine].sort((a, b) => a.quand - b.quand)) if (l.type === 'bilan') bilans.set(l.jour, l);
  return {
    faites: etats.filter((e) => e === 'fait').length,
    annulees: etats.filter((e) => e === 'annule').length,
    morts: [...bilans.values()].reduce((s, l) => s + (l.morts ?? 0), 0),
    joursMesures: new Set(semaine.filter((l) => l.type === 'mesure').map((l) => l.jour)).size,
    bilans: bilans.size,
  };
}

/** F12 : une saisie de ce téléphone pas encore acceptée par le serveur. */
export type LigneAttente = Ligne & { bassin: string; motif: string | null };

/** F12 : saisies en attente du réseau puis refusées, tous bassins, dans l'ordre où elles partiront ;
 * et l'heure du dernier envoi accepté (null si aucun). */
export function donneesEnAttente(journal: Entree[]): { lignes: LigneAttente[]; attente: number; refus: number; dernierEnvoi: number | null } {
  const lignes: LigneAttente[] = [];
  for (const [e, statut] of [...aEnvoyer(journal).map((x) => [x, 'attente'] as const), ...refusees(journal).map((x) => [x, 'refusee'] as const)]) {
    if (e.type === 'annulation') continue;
    let corps: Record<string, unknown>;
    try {
      corps = e.type === 'mesures' ? { ...corpsMesures(e) } : (JSON.parse(e.corps) as Record<string, unknown>);
    } catch {
      continue;
    }
    const type: TypeLigne = e.type === 'mesures' ? 'mesure' : e.type;
    lignes.push({ ...versLigne(e.uuid, type, e.jour, e.cree_le, corps, '', statut), bassin: e.bassin, motif: e.refus });
  }
  const envois = journal.map((e) => e.envoye_le).filter((x): x is number => x !== null);
  return {
    lignes,
    attente: lignes.filter((l) => l.statut === 'attente').length,
    refus: lignes.filter((l) => l.statut === 'refusee').length,
    dernierEnvoi: envois.length ? Math.max(...envois) : null,
  };
}
