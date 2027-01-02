/* Accueil du fermier : quelle tâche montrer, quelle urgence passe en premier, l'état de chaque bassin.
 * Ne fait que choisir et ranger ce que le serveur envoie. Sans React. */
import type { Journee, ResumeBassin } from '../api';
import { enRetard, heureTri, type Tache, type UrgenceJour } from './maJournee';

/** Tâche à montrer : la plus tôt dans la journée parmi celles qui restent (un « Plus tard » attend son heure). */
export function prochaineTache(taches: readonly Tache[], maintenant: Date): Tache | null {
  const restent = taches.filter((t) => t.etat === 'a_faire' || (t.etat === 'plus_tard' && enRetard(t, maintenant)));
  return [...restent].sort((a, b) => heureTri(a).localeCompare(heureTri(b)))[0] ?? null;
}

/** Une tâche dont l'heure n'est pas encore arrivée n'est pas « à faire maintenant ». */
export function momentTache(t: Tache, maintenant: Date): string {
  if (enRetard(t, maintenant)) return 'En retard';
  const hm = `${String(maintenant.getHours()).padStart(2, '0')}:${String(maintenant.getMinutes()).padStart(2, '0')}`;
  return t.heure && t.heure.padStart(5, '0') > hm ? 'Ensuite' : 'À faire maintenant';
}

/** « 4 tâches faites sur 9 ». */
export function texteTaches(faites: number, total: number): string {
  if (total === 0) return 'Aucune tâche aujourd’hui';
  if (faites === total) return total === 1 ? 'La tâche du jour est faite' : `Les ${total} tâches sont faites`;
  return `${faites} tâche${faites > 1 ? 's' : ''} faite${faites > 1 ? 's' : ''} sur ${total}`;
}

/** « 2 tâches à faire ». */
export function texteReste(n: number): string {
  return n === 0 ? 'Tâches du jour faites' : `${n} tâche${n > 1 ? 's' : ''} à faire`;
}

/** Mesure qui va avec une alerte du serveur, d'après son premier mot (`actions_alerte`, bftsim3/ferme.py). */
const MESURES: [string, string, string, number][] = [
  ['Oxygène', 'o2', 'mg/L', 1], ['Eau trop', 'temp', '°C', 1], ['pH', 'ph', '', 1], ['Nitrate', 'no3', 'mg N/L', 0], ['MES', 'tss', 'mg/L', 0],
];

export type UrgenceAffichee = { bassin: string; nom: string; titre: string; quoiFaire: string; mesure: { valeur: number; unite: string; dec: number } | null };

/** « Oxygène bas : renforcez l'aération… » → titre, consigne entière, et la valeur mesurée si elle est connue. */
export function lireUrgence(u: UrgenceJour, saisi?: Journee['saisi']): UrgenceAffichee {
  const i = u.texte.indexOf(' : ');
  const titre = i > 0 ? u.texte.slice(0, i) : 'Alerte';
  const reste = i > 0 ? u.texte.slice(i + 3) : u.texte;
  const m = MESURES.find(([debut]) => titre.startsWith(debut));
  const valeur = m ? saisi?.[m[1]] : undefined;
  return {
    bassin: u.bassin, nom: u.nom, titre,
    quoiFaire: reste.charAt(0).toUpperCase() + reste.slice(1),
    mesure: m && typeof valeur === 'number' ? { valeur, unite: m[2], dec: m[3] } : null,
  };
}

/** L'oxygène passe avant tout ; sinon l'ordre du serveur. */
export function urgencesTriees(urgences: readonly UrgenceJour[]): UrgenceJour[] {
  const rang = (u: UrgenceJour) => (u.texte.startsWith('Oxygène') ? 0 : 1);
  return [...urgences].sort((a, b) => rang(a) - rang(b));
}

export type EtatBassin = { quand: string; puce: { etat: 'stable' | 'vigilance' | 'urgence'; texte: string } | null };

/** Ligne et pastille d'un bassin. Sans journée lue, pas de pastille : on n'écrit jamais « Pas d'alerte » sans le savoir. */
export function etatBassin(b: ResumeBassin, urgence: string | null, retard: boolean, lu: boolean): EtatBassin {
  const d = b.fiche.duree_j;
  const quand = b.jour < 0 ? `Démarre dans ${-b.jour} j` : b.jour >= d ? 'Cycle terminé' : `Jour ${b.jour} sur ${d}`;
  const st = b.plan?.statut;
  const puce: EtatBassin['puce'] = urgence ? { etat: 'urgence', texte: urgence }
    : st === 'echec' ? { etat: 'urgence', texte: 'Plan en échec' }
    : st !== 'pret' ? { etat: 'vigilance', texte: 'Plan en calcul' }
    : retard ? { etat: 'vigilance', texte: 'Saisie en retard' }
    : lu && b.jour >= 0 && b.jour < d ? { etat: 'stable', texte: 'Pas d’alerte' } : null;
  return { quand, puce };
}
