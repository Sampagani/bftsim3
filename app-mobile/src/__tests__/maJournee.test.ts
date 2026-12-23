import { describe, expect, it } from '@jest/globals';

import type { Journee } from '@/api';
import { aEnvoyer, corpsServeur, marqueTache, nouveauBilan, nouvelleSaisie, observationsBilan } from '@/lib/journal';
import { bilanMisEnAvant, choixPlusTard, construireMaJournee, enRetard, heurePlusTard, libelleSuite, misAJour, momentDeLHeure, texteProgression } from '@/lib/maJournee';

import j14 from './donnees/journee-j14.json';

// Journée réelle du jour 14 (prélèvements produits par bftsim3.ferme.prelevements(14, 7)).
const jour = j14 as unknown as Journee;
const nord = { bassin: 'F1-NORD', nom: 'Bassin Nord', journee: jour };
const sud = { bassin: 'F1-SUD', nom: 'Bassin Sud', journee: { ...jour, consignes: { ...jour.consignes!, carbone_kg: undefined, heures_repas: ['09:00', '16:00'] } } };

describe('Ma journée : tâches tirées du plan (H01, H03)', () => {
  it('rangées par moment, puis par bassin, puis dans l’ordre du plan', () => {
    const r = construireMaJournee([sud, nord], []);
    expect(r.taches.map((t) => `${t.moment} ${t.nom} ${t.id}`)).toEqual([
      'matin Bassin Nord mesures-matin',
      'matin Bassin Nord pesee',
      'matin Bassin Nord repas-08:00',
      'matin Bassin Sud mesures-matin',
      'matin Bassin Sud pesee',
      'matin Bassin Sud repas-09:00',
      'midi Bassin Nord apport-carbone_kg',
      'midi Bassin Nord apport-probiotique',
      'midi Bassin Nord repas-12:30',
      'midi Bassin Sud apport-probiotique',
      'soir Bassin Nord repas-17:00',
      'soir Bassin Nord releve-soir',
      'soir Bassin Sud repas-16:00',
      'soir Bassin Sud releve-soir',
    ]);
    const carbone = r.taches.find((t) => t.id === 'apport-carbone_kg')!;
    expect(carbone.detail).toBe('1,8 kg (mélasse)');
    expect(r.taches.find((t) => t.id === 'repas-08:00')!.detail).toBe('1,2 kg d’aliment');
    expect(r.taches.find((t) => t.id === 'releve-soir')!.cles).toEqual(['aliment', 'morts']);
  });

  it('hors cycle : aucune tâche, état vide', () => {
    const r = construireMaJournee([{ ...nord, journee: { ...jour, hors_cycle: true } }], []);
    expect(r.total).toBe(0);
    expect(texteProgression(r.faites, r.total)).toBe('Aucune tâche aujourd’hui');
  });
});

describe('fusion avec le journal (H01, H04, H06)', () => {
  it('une saisie locale pas encore envoyée rend les mesures faites tout de suite', () => {
    const valeurs = { temp: 27, o2: 5, ph: 7.4, tan: 0.3, no2: 0.1, no3: 20, po4: 3, tss: 300, imhoff: 12, alk: 140 };
    const journal = [nouvelleSaisie('u1', 'F1-NORD', 14, { valeurs, remarque: '' }, 1)];
    const r = construireMaJournee([nord], journal);
    expect(r.taches.find((t) => t.id === 'mesures-matin')!.faite).toBe(true);
    expect(r.taches.find((t) => t.id === 'releve-soir')!.faite).toBe(false);
  });

  it('« Fait » puis « défait » : la dernière entrée l’emporte, progression juste', () => {
    const avant = construireMaJournee([nord], []);
    expect(texteProgression(avant.faites, avant.total)).toBe('0 sur 8 faite');
    const fait = [marqueTache('a', 'F1-NORD', 14, { tache: 'repas-08:00', fait: true }, 1)];
    const apres = construireMaJournee([nord], fait);
    expect(apres.faites).toBe(1);
    expect(texteProgression(apres.faites, apres.total)).toBe('1 sur 8 faite');
    const defait = [...fait, marqueTache('b', 'F1-NORD', 14, { tache: 'repas-08:00', fait: false }, 2)];
    expect(construireMaJournee([nord], defait).faites).toBe(0);
    // Une coche d'un autre jour ne compte pas.
    expect(construireMaJournee([nord], [marqueTache('c', 'F1-NORD', 13, { tache: 'repas-08:00', fait: true }, 3)]).faites).toBe(0);
  });

  it('un apport noté dans les mesures compte comme fait', () => {
    const journal = [nouvelleSaisie('u1', 'F1-NORD', 14, { valeurs: { carbone: 1.8 }, remarque: '' }, 1)];
    expect(construireMaJournee([nord], journal).taches.find((t) => t.id === 'apport-carbone_kg')!.faite).toBe(true);
  });
});

describe('urgences (H02)', () => {
  it('l’action du serveur passe en tête, bassin par bassin', () => {
    const alerte = { ...nord, journee: { ...jour, alertes: ['Oxygène bas : 2,1 mg/L'], actions_alerte: ['Oxygène bas : renforcez l’aération tout de suite.'] } };
    const r = construireMaJournee([sud, alerte], []);
    expect(r.urgences).toEqual([{ bassin: 'F1-NORD', nom: 'Bassin Nord', titre: 'Bassin Nord', texte: 'Oxygène bas : renforcez l’aération tout de suite.' }]);
    expect(r.rappels).toHaveLength(2);
  });
  it('sans action, la mesure hors plage est montrée', () => {
    const r = construireMaJournee([{ ...nord, journee: { ...jour, alertes: ['pH bas : 6,2'] } }], []);
    expect(r.urgences[0].texte).toBe('pH bas : 6,2');
  });
});

describe('aides d’affichage (H03, H05, H08)', () => {
  it('moment de l’heure', () => {
    expect(['06:30', '10:59', '11:00', '14:59', '15:00', '20:00'].map(momentDeLHeure)).toEqual(['matin', 'matin', 'midi', 'midi', 'soir', 'soir']);
  });
  it('bilan du soir après 17 h', () => {
    expect(bilanMisEnAvant(new Date(2026, 11, 22, 16, 59))).toBe(false);
    expect(bilanMisEnAvant(new Date(2026, 11, 22, 17, 0))).toBe(true);
  });
  it('mis à jour il y a…', () => {
    const t = 1_000_000_000;
    expect(misAJour(t, t + 20_000)).toBe('mis à jour à l’instant');
    expect(misAJour(t, t + 5 * 60_000)).toBe('mis à jour il y a 5 min');
    expect(misAJour(t, t + 3 * 3_600_000)).toBe('mis à jour il y a 3 h');
    expect(misAJour(t, t + 30 * 3_600_000)).toBe('mis à jour hier');
  });
  it('progression complète', () => {
    expect(texteProgression(12, 12)).toBe('Les 12 tâches sont faites');
    expect(texteProgression(7, 12)).toBe('7 sur 12 faites');
  });
});

describe('réponses aux tâches (J01–J05, J07, J10)', () => {
  const at = (h: number, m = 0) => { const d = new Date(2026, 11, 22, h, m); return d; };

  it('fait avec la quantité réelle, puis défait : rien n’est effacé, la dernière entrée décide', () => {
    const journal = [
      marqueTache('a', 'F1-NORD', 14, { tache: 'repas-08:00', etat: 'fait', quantite: 1.5, unite: 'kg', par: 'Karim' }, 1),
    ];
    let t = construireMaJournee([nord], journal).taches.find((x) => x.id === 'repas-08:00')!;
    expect(t.etat).toBe('fait');
    expect(t.quantite).toBe(1.2); // prévu par le plan
    expect(libelleSuite(t)).toBe('Fait · 1,5 kg · Karim');
    journal.push(marqueTache('b', 'F1-NORD', 14, { tache: 'repas-08:00', etat: 'defait' }, 2));
    t = construireMaJournee([nord], journal).taches.find((x) => x.id === 'repas-08:00')!;
    expect(t.etat).toBe('a_faire');
    expect(t.faite).toBe(false);
    expect(journal).toHaveLength(2);
  });

  it('annulée avec motif : sort du compte de la journée', () => {
    const avant = construireMaJournee([nord], []);
    const journal = [marqueTache('a', 'F1-NORD', 14, { tache: 'repas-08:00', etat: 'annule', motif: 'Pas d’aliment' }, 1)];
    const r = construireMaJournee([nord], journal);
    expect(r.total).toBe(avant.total - 1);
    expect(libelleSuite(r.taches.find((x) => x.id === 'repas-08:00')!)).toBe('Annulée : Pas d’aliment');
  });

  it('plus tard : heure du rappel, retard une fois l’heure passée', () => {
    expect(heurePlusTard('1h', at(9)) - at(9).getTime()).toBe(3600_000);
    expect(new Date(heurePlusTard('soir', at(9))).getHours()).toBe(18);
    expect(choixPlusTard(at(9)).map((c) => c.cle)).toEqual(['1h', '3h', 'soir']);
    expect(choixPlusTard(at(17)).map((c) => c.cle)).toEqual(['1h', '3h']);
    const journal = [marqueTache('a', 'F1-NORD', 14, { tache: 'repas-08:00', etat: 'plus_tard', jusqu_a: at(10).getTime() }, 1)];
    const t = construireMaJournee([nord], journal).taches.find((x) => x.id === 'repas-08:00')!;
    expect(t.etat).toBe('plus_tard');
    expect(libelleSuite(t)).toBe('Plus tard, vers 10:00');
    expect(enRetard(t, at(9, 30))).toBe(false);
    expect(enRetard(t, at(10, 5))).toBe(true);
  });

  it('retard : plus d’une heure après l’heure du repas', () => {
    const t = construireMaJournee([nord], []).taches.find((x) => x.id === 'repas-08:00')!;
    expect(enRetard(t, at(8, 59))).toBe(false);
    expect(enRetard(t, at(9, 1))).toBe(true);
    expect(enRetard(construireMaJournee([nord], []).taches.find((x) => x.id === 'pesee')!, at(23))).toBe(false);
  });

  it('pourquoi : repris de la tâche du serveur (J07)', () => {
    const avecPourquoi = { ...nord, journee: { ...jour, taches: [{ id: 'repas-08:00', moment: 'matin', heure: '08:00', type: 'repas', titre: 'Repas', quantite: 1.2, unite: 'kg', pourquoi: 'Ration du plan.', cles: [] }] } } as typeof nord;
    const t = construireMaJournee([avecPourquoi], []).taches.find((x) => x.id === 'repas-08:00')!;
    expect(t.pourquoi).toBe('Ration du plan.');
  });
});

describe('journal : tâches, bilans et messages partent au serveur', () => {
  it('chaque action de tâche est à envoyer, la forme de l’étape 6 devient un état', () => {
    const ancien = marqueTache('a', 'F1-NORD', 14, { tache: 'repas-08:00', fait: true }, 1);
    const nouveau = marqueTache('b', 'F1-NORD', 14, { tache: 'repas-08:00', etat: 'defait' }, 2);
    expect(aEnvoyer([ancien, nouveau]).map((e) => e.uuid)).toEqual(['a', 'b']);
    expect(corpsServeur(ancien)).toEqual({ tache: 'repas-08:00', etat: 'fait' });
  });

  it('bilan : observations en une phrase', () => {
    const corps = { morts: 2, comportement: ['calmes', 'mangent bien'], eau: 'marron', note: 'RAS' };
    expect(observationsBilan(corps)).toBe('Comportement : calmes, mangent bien. Eau : marron. RAS');
    const e = nouveauBilan('c', 'F1-NORD', 14, corps, 3);
    expect(corpsServeur(e)).toMatchObject({ morts: 2, observations: 'Comportement : calmes, mangent bien. Eau : marron. RAS' });
  });
});
