import { describe, expect, it } from '@jest/globals';

import { ERREURS_MISSIONS, MISSIONS } from '@/lib/academie/missions';
import { bilan, choisir, demarrer, etapeCourante, finie, scoreQuiz, type Session } from '@/lib/academie/moteur';
import { badges, lireProgression, noter, VIDE } from '@/lib/academie/progression';
import { validerMission } from '@/lib/academie/valider';

const jouer = (s: Session, quoi: 'pilote' | 'pire'): Session => {
  let x = s;
  for (let i = 0; i < 20 && !finie(x); i++) {
    const e = etapeCourante(x)!;
    const id = quoi === 'pilote' ? e.pilote : [...e.choix].sort((a, b) => a.points - b.points)[0].id;
    x = choisir(x, id);
  }
  return x;
};

describe('académie', () => {
  it('cinq missions valides, dans l’ordre', () => {
    expect(ERREURS_MISSIONS).toEqual([]);
    expect(MISSIONS.map((m) => m.numero)).toEqual([1, 2, 3, 4, 5]);
  });

  it('chaque mission se joue jusqu’au bout ; le pilote fait 100 %', () => {
    for (const m of MISSIONS) {
      const s = jouer(demarrer(m), 'pilote');
      expect(finie(s)).toBe(true);
      expect(bilan(s).pourcent).toBe(100);
      expect(bilan(s).ecarts).toEqual([]);
    }
  });

  it('les écarts avec le pilote sont listés', () => {
    const s = jouer(demarrer(MISSIONS[0]), 'pire');
    const b = bilan(s);
    expect(b.pourcent).toBeLessThan(30);
    expect(b.ecarts.length).toBe(s.pas.length);
    expect(b.ecarts[0].pilote.id).toBe('aerer');
  });

  it('les effets changent l’état, bornés', () => {
    const s = choisir(demarrer(MISSIONS[0]), 'aerer');
    expect(s.etat.o2).toBeCloseTo(4.2);
    expect(s.etat.heure).toBeCloseTo(6.5);
    const pire = choisir(choisir(demarrer(MISSIONS[4]), 'attendre'), 'dormir');
    expect(pire.etat.o2).toBeGreaterThanOrEqual(0);
  });

  it('une mission invalide est refusée', () => {
    const m = JSON.parse(JSON.stringify(MISSIONS[0]));
    m.etapes[0].pilote = 'nourrir';
    m.quiz = m.quiz.slice(0, 4);
    m.etapes[1].choix[0].suivante = 'nulle-part';
    const r = validerMission(m);
    expect(r.mission).toBeNull();
    expect(r.erreurs).toEqual(expect.arrayContaining([
      'étape 1 : le choix du pilote doit valoir 2 points', 'le quiz doit avoir 5 questions', 'étape 2 : suivante inconnue nulle-part',
    ]));
    expect(validerMission(null).mission).toBeNull();
  });

  it('quiz et progression', () => {
    const q = MISSIONS[0].quiz;
    expect(scoreQuiz(q, q.map((x) => x.bonne))).toBe(5);
    expect(scoreQuiz(q, [null, null, null, null, null])).toBe(0);
    let p = noter(VIDE, 'o2-matin', { partie: 50 }, '2026-12-23');
    p = noter(p, 'o2-matin', { partie: 100 }, '2026-12-23');
    p = noter(p, 'o2-matin', { quiz: 5 }, '2026-12-23');
    expect(p.missions['o2-matin']).toEqual({ meilleur: 100, quiz: 5, parties: 2, derniere: '2026-12-23' });
    expect(badges(p, 5).filter((b) => b.gagne).map((b) => b.cle)).toEqual(['premiere', 'pilote', 'quiz']);
    expect(lireProgression(JSON.stringify(p))).toEqual(p);
    expect(lireProgression('{abc')).toEqual(VIDE);
  });
});
