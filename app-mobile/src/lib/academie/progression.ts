/* N06, N08 : progression de l'académie (meilleurs scores, quiz) et badges, gardée hors ligne. */
export type Resultat = { meilleur: number; quiz: number | null; parties: number; derniere: string };
export type Progression = { version: 1; missions: Record<string, Resultat> };

export const VIDE: Progression = { version: 1, missions: {} };

export function lireProgression(t: string | null): Progression {
  try {
    const x: unknown = t ? JSON.parse(t) : null;
    if (x && typeof x === 'object' && (x as Progression).version === 1 && typeof (x as Progression).missions === 'object') return x as Progression;
  } catch {
    /* progression illisible : on repart de zéro */
  }
  return VIDE;
}

/** Note une partie finie (pourcentage du bilan) ou un quiz (sur 5). Garde le meilleur. */
export function noter(p: Progression, id: string, n: { partie?: number; quiz?: number }, quand: string): Progression {
  const a = p.missions[id] ?? { meilleur: 0, quiz: null, parties: 0, derniere: quand };
  const r: Resultat = {
    meilleur: n.partie !== undefined ? Math.max(a.meilleur, n.partie) : a.meilleur,
    quiz: n.quiz !== undefined ? Math.max(a.quiz ?? 0, n.quiz) : a.quiz,
    parties: a.parties + (n.partie !== undefined ? 1 : 0),
    derniere: quand,
  };
  return { ...p, missions: { ...p.missions, [id]: r } };
}

export type Badge = { cle: string; titre: string; texte: string; gagne: boolean };
export function badges(p: Progression, total: number): Badge[] {
  const r = Object.values(p.missions);
  const finies = r.filter((x) => x.parties > 0).length;
  return [
    { cle: 'premiere', titre: 'Premier pas', texte: 'Finir une mission', gagne: finies >= 1 },
    { cle: 'pilote', titre: 'Comme le pilote', texte: 'Une mission à 100\u00a0%', gagne: r.some((x) => x.meilleur === 100) },
    { cle: 'quiz', titre: 'Sans faute', texte: 'Un quiz à 5 sur 5', gagne: r.some((x) => x.quiz === 5) },
    { cle: 'toutes', titre: 'Éleveur confirmé', texte: `Finir les ${total} missions`, gagne: total > 0 && finies >= total },
  ];
}
