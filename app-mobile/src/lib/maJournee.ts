/* Ma journée (H01–H05) : la journée de chaque bassin, telle que le serveur l'envoie
 * (`/bassins/{b}/aujourdhui`), mise en tâches et fusionnée avec le journal local.
 * Le téléphone n'invente aucune tâche : chaque tâche vient d'une consigne, d'un prélèvement ou d'un
 * rappel du plan. Il ne fait que les ranger (moment, bassin) et dire lesquelles sont faites.
 * Sans React : testé dans src/__tests__/maJournee.test.ts. */
import type { Consigne, ConsigneQuantite, Journee } from '../api';
import { Entree, saisieLocale, tachesFaites } from './journal';

export type Moment = 'matin' | 'midi' | 'soir';
export const MOMENTS: { cle: Moment; titre: string }[] = [
  { cle: 'matin', titre: 'Matin' },
  { cle: 'midi', titre: 'Midi' },
  { cle: 'soir', titre: 'Soir' },
];

export type Genre = 'repas' | 'mesures' | 'apport' | 'releve';

export type Tache = {
  /** Unique dans un bassin et un jour : `repas-08:00`, `mesures-matin`, `apport-carbone_kg`… */
  id: string;
  bassin: string;
  nom: string;
  jour: number;
  moment: Moment;
  /** « 08:00 » pour un repas. */
  heure: string | null;
  genre: Genre;
  titre: string;
  detail: string;
  faite: boolean;
  /** Se coche au doigt (repas, apport) ; sinon elle est faite quand les valeurs sont saisies. */
  cochable: boolean;
  /** Mesures qui la rendent faite (vide pour un repas). */
  cles: string[];
};

export type UrgenceJour = { bassin: string; nom: string; titre: string; texte: string };

export type BassinDuJour = { bassin: string; nom: string; journee: Journee };

export type MaJournee = {
  urgences: UrgenceJour[];
  /** Rangées par moment, puis par bassin, puis dans l'ordre du plan. */
  taches: Tache[];
  faites: number;
  total: number;
  rappels: { bassin: string; nom: string; texte: string }[];
};

/** Heure « HH:MM » → moment : avant 11 h le matin, avant 15 h midi, ensuite le soir. */
export function momentDeLHeure(heure: string): Moment {
  const h = Number(heure.split(':')[0]);
  if (!Number.isFinite(h) || h < 11) return 'matin';
  return h < 15 ? 'midi' : 'soir';
}

/** Apports du plan : quantité de la consigne → mesure qui dit qu'ils sont faits. */
const APPORTS: { cle: ConsigneQuantite; mesure: string; titre: string; unite: string }[] = [
  { cle: 'carbone_kg', mesure: 'carbone', titre: 'Ajouter le carbone', unite: 'kg' },
  { cle: 'purge_m3', mesure: 'purge_m3', titre: 'Purger les boues', unite: 'm³' },
  { cle: 'echange_m3', mesure: 'echange_m3', titre: 'Renouveler l’eau', unite: 'm³' },
  { cle: 'curage_boues_kg', mesure: 'curage_m3', titre: 'Curer le fond', unite: 'kg de matière sèche' },
  { cle: 'sel_kg', mesure: 'sel_kg', titre: 'Ajouter le sel', unite: 'kg' },
  { cle: 'phosphore_g', mesure: 'phosphore_g', titre: 'Ajouter le phosphore', unite: 'g P' },
];

function nombre(x: number): string {
  return String(Math.round(x * 100) / 100).replace('.', ',');
}

function liste(mots: string[]): string {
  // Une carte lisible d'un coup d'œil : au-delà de trois, « et N autres ».
  if (mots.length > 3) return `${mots.slice(0, 3).join(', ')} et ${mots.length - 3} autres`;
  return mots.length <= 1 ? mots.join('') : `${mots.slice(0, -1).join(', ')} et ${mots[mots.length - 1]}`;
}

/** Valeurs connues du jour : celles du serveur, puis celles du journal pas encore envoyées. */
function valeursDuJour(b: BassinDuJour, journal: Entree[]): Record<string, number | null | undefined> {
  const locale = saisieLocale(journal, b.bassin, b.journee.j);
  return { ...b.journee.saisi, ...(locale?.valeurs ?? {}) };
}

/** Tâches d'un bassin pour son jour, dans l'ordre du plan. */
export function tachesDuBassin(b: BassinDuJour, journal: Entree[]): Tache[] {
  const d = b.journee;
  if (d.hors_cycle) return [];
  const saisi = valeursDuJour(b, journal);
  const coche = tachesFaites(journal, b.bassin, d.j);
  const vu = (cle: string) => saisi[cle] !== null && saisi[cle] !== undefined;
  const base = { bassin: b.bassin, nom: b.nom, jour: d.j };
  const out: Tache[] = [];

  // Mesures : regroupées par moment (« le matin… », « le soir »…), faites quand tout est saisi.
  const PESEE = ['poids_moyen', 'n_peses'];
  const mesures = d.prelevements.filter((p) => !p.si_fait && !PESEE.includes(p.cle));
  const pesee = d.prelevements.filter((p) => PESEE.includes(p.cle));
  const parMoment: Record<Moment, typeof mesures> = { matin: [], midi: [], soir: [] };
  for (const p of mesures) {
    const soir = p.quand.includes('soir') || p.quand.startsWith('total');
    parMoment[soir ? 'soir' : 'matin'].push(p);
  }
  if (parMoment.matin.length) {
    out.push({
      ...base, id: 'mesures-matin', moment: 'matin', heure: null, genre: 'mesures', cochable: false,
      titre: 'Mesures du matin', detail: liste(parMoment.matin.map((p) => p.libelle)),
      cles: parMoment.matin.map((p) => p.cle), faite: parMoment.matin.every((p) => vu(p.cle)),
    });
  }

  if (pesee.length) {
    out.push({
      ...base, id: 'pesee', moment: 'matin', heure: null, genre: 'mesures', cochable: false,
      titre: 'Pesée', detail: 'Au moins 30 poissons, avant le repas', cles: pesee.map((p) => p.cle),
      faite: vu('poids_moyen'),
    });
  }

  // Repas : un par heure du plan, avec la ration.
  const c: Consigne | null | undefined = d.consignes;
  if (c && c.aliment_kg > 0) {
    for (const h of c.heures_repas) {
      const id = `repas-${h}`;
      out.push({
        ...base, id, moment: momentDeLHeure(h), heure: h, genre: 'repas', cochable: true, cles: [],
        titre: `Repas de ${h}`, detail: `${nombre(c.aliment_par_repas_kg)} kg d’aliment`, faite: coche.has(id),
      });
    }
  }

  // Apports prévus par le plan ce jour-là (carbone, purge…), faits si cochés ou si la quantité est notée.
  if (c) {
    for (const a of APPORTS) {
      const q = c[a.cle];
      if (!q || q <= 0) continue;
      const id = `apport-${a.cle}`;
      const quoi = a.cle === 'carbone_kg' && c.carbone_source ? ` (${c.carbone_source})` : '';
      out.push({
        ...base, id, moment: 'midi', heure: null, genre: 'apport', cochable: true, cles: [a.mesure],
        titre: a.titre, detail: `${nombre(q)} ${a.unite}${quoi}`, faite: coche.has(id) || vu(a.mesure),
      });
    }
  }
  // Probiotique : rappel du plan ou consigne du jour.
  const rappelProbio = d.prelevements.find((p) => p.cle === 'probiotique_g' && p.rappel);
  if (rappelProbio || (c?.probiotique ?? 0) > 0) {
    const id = 'apport-probiotique';
    out.push({
      ...base, id, moment: 'midi', heure: null, genre: 'apport', cochable: true, cles: ['probiotique_g'],
      titre: 'Donner le probiotique', detail: 'Notez la quantité versée', faite: coche.has(id) || vu('probiotique_g'),
    });
  }

  if (parMoment.soir.length) {
    out.push({
      ...base, id: 'releve-soir', moment: 'soir', heure: null, genre: 'releve', cochable: false,
      titre: 'Relevé du soir', detail: liste(parMoment.soir.map((p) => p.libelle)),
      cles: parMoment.soir.map((p) => p.cle), faite: parMoment.soir.every((p) => vu(p.cle)),
    });
  }
  return out;
}

const RANG_MOMENT: Record<Moment, number> = { matin: 0, midi: 1, soir: 2 };
/** Heure de tri des tâches sans heure : mesures avant la pesée, pesée avant le premier repas,
 * apports en fin de matinée, relevé du soir en dernier. */
const HEURE_TRI: Record<string, string> = { 'mesures-matin': '06:00', pesee: '07:30', 'releve-soir': '19:00' };
const heureTri = (t: Tache) => t.heure ?? HEURE_TRI[t.id] ?? '11:00';

/** H01–H04 : toutes les tâches du jour, urgences en tête, progression. */
export function construireMaJournee(bassins: BassinDuJour[], journal: Entree[]): MaJournee {
  const tries = [...bassins].sort((a, b) => a.nom.localeCompare(b.nom, 'fr'));
  const urgences: UrgenceJour[] = [];
  const rappels: MaJournee['rappels'] = [];
  const parBassin: Tache[][] = [];
  for (const b of tries) {
    // Le serveur explique quoi faire (actions_alerte) ; sinon on montre la mesure hors plage.
    const actions = b.journee.actions_alerte;
    for (const t of actions.length ? actions : b.journee.alertes) {
      urgences.push({ bassin: b.bassin, nom: b.nom, titre: b.nom, texte: t });
    }
    for (const t of b.journee.rappels) rappels.push({ bassin: b.bassin, nom: b.nom, texte: t });
    parBassin.push(tachesDuBassin(b, journal));
  }
  // Tri stable : moment, puis bassin (ordre alphabétique ci-dessus), puis heure dans la journée.
  const taches = parBassin
    .flatMap((ts, ib) => ts.map((t, it) => ({ t, ib, it })))
    .sort((x, y) => RANG_MOMENT[x.t.moment] - RANG_MOMENT[y.t.moment] || x.ib - y.ib || heureTri(x.t).localeCompare(heureTri(y.t)) || x.it - y.it)
    .map((x) => x.t);
  const faites = taches.filter((t) => t.faite).length;
  return { urgences, taches, faites, total: taches.length, rappels };
}

/** H04 : « 7 sur 12 faites ». */
export function texteProgression(faites: number, total: number): string {
  if (total === 0) return 'Aucune tâche aujourd’hui';
  if (faites === total) return total === 1 ? 'La tâche du jour est faite' : `Les ${total} tâches sont faites`;
  return `${faites} sur ${total} faite${faites > 1 ? 's' : ''}`;
}

/** H05 : le bilan du soir est mis en avant à partir de 17 h. */
export function bilanMisEnAvant(maintenant: Date): boolean {
  return maintenant.getHours() >= 17;
}

/** H08 : « mis à jour il y a 5 min ». */
export function misAJour(quand: number, maintenant: number): string {
  const min = Math.floor((maintenant - quand) / 60000);
  if (min < 1) return 'mis à jour à l’instant';
  if (min < 60) return `mis à jour il y a ${min} min`;
  const h = Math.floor(min / 60);
  if (h < 24) return `mis à jour il y a ${h} h`;
  const j = Math.floor(h / 24);
  return j === 1 ? 'mis à jour hier' : `mis à jour il y a ${j} jours`;
}
