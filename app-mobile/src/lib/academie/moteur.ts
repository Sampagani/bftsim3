/* N01–N04 : moteur d'étapes de l'académie (« FarmSession »), sans React.
 * Une mission est une suite d'étapes ; chaque choix change l'état du bassin, rapporte des points
 * et mène à l'étape suivante. Le pilote fantôme est le choix que ferait le pilote de BFTSim. */

export const VARIABLES = {
  o2: { libelle: 'O₂', unite: 'mg/L', chiffres: 1 },
  tan: { libelle: 'TAN', unite: 'mg N/L', chiffres: 1 },
  no2: { libelle: 'Nitrite', unite: 'mg N/L', chiffres: 1 },
  ph: { libelle: 'pH', unite: '', chiffres: 1 },
  temp: { libelle: 'Température', unite: '°C', chiffres: 0 },
  alk: { libelle: 'Alcalinité', unite: 'mg CaCO₃/L', chiffres: 0 },
  imhoff: { libelle: 'Cône Imhoff', unite: 'mL/L', chiffres: 0 },
  mes: { libelle: 'MES', unite: 'mg/L', chiffres: 0 },
  stress: { libelle: 'Stress des poissons', unite: '/10', chiffres: 0 },
} as const;
export type Variable = keyof typeof VARIABLES;
export type Etat = Partial<Record<Variable, number>> & { heure: number };

export type ChoixMission = {
  id: string;
  texte: string;
  /** Changements de l'état (ajoutés), et heures écoulées. */
  effets?: Partial<Record<Variable, number>>;
  duree_h?: number;
  /** 2 = bonne pratique, 1 = acceptable, 0 = à éviter. */
  points: 0 | 1 | 2;
  retour: string;
  /** Étape suivante ; absente = étape d'après dans la liste ; « fin » termine. */
  suivante?: string;
};
export type EtapeMission = { id: string; texte: string; montrer: Variable[]; choix: ChoixMission[]; pilote: string };
export type Question = { question: string; reponses: string[]; bonne: number; explication: string };
export type Mission = {
  id: string;
  numero: number;
  titre: string;
  resume: string;
  depart: Etat;
  etapes: EtapeMission[];
  debrief: { quoi: string; pourquoi: string; bonnes_pratiques: string[] };
  quiz: Question[];
  relu: boolean;
};

export type Pas = { etape: string; choix: string; pilote: string; points: number };
export type Session = { mission: Mission; etat: Etat; etape: string | null; pas: Pas[] };

const BORNES: Partial<Record<Variable, [number, number]>> = { o2: [0, 15], tan: [0, 50], no2: [0, 50], ph: [4, 10], stress: [0, 10], imhoff: [0, 200], mes: [0, 3000], alk: [0, 400], temp: [10, 40] };
const borner = (k: Variable, v: number) => { const b = BORNES[k]; return b ? Math.min(b[1], Math.max(b[0], v)) : v; };

export function demarrer(m: Mission): Session {
  return { mission: m, etat: { ...m.depart }, etape: m.etapes[0]?.id ?? null, pas: [] };
}

export const etapeCourante = (s: Session) => s.mission.etapes.find((e) => e.id === s.etape) ?? null;

/** Applique un choix : nouvel état, pas noté, étape suivante (null = fin). */
export function choisir(s: Session, idChoix: string): Session {
  const e = etapeCourante(s);
  if (!e) return s;
  const ch = e.choix.find((x) => x.id === idChoix);
  if (!ch) throw new Error(`choix inconnu : ${idChoix}`);
  const etat: Etat = { ...s.etat, heure: (s.etat.heure + (ch.duree_h ?? 0)) % 24 };
  for (const [k, d] of Object.entries(ch.effets ?? {}) as [Variable, number][]) etat[k] = borner(k, Math.round(((etat[k] ?? 0) + d) * 100) / 100);
  const i = s.mission.etapes.indexOf(e);
  const suivante = ch.suivante === 'fin' ? null : ch.suivante ?? s.mission.etapes[i + 1]?.id ?? null;
  return { ...s, etat, etape: suivante, pas: [...s.pas, { etape: e.id, choix: ch.id, pilote: e.pilote, points: ch.points }] };
}

export const finie = (s: Session) => s.etape === null;

export type Bilan = { points: number; maximum: number; pourcent: number; ecarts: { etape: EtapeMission; joueur: ChoixMission; pilote: ChoixMission }[] };
/** Score et écarts avec le pilote fantôme (N04). */
export function bilan(s: Session): Bilan {
  const points = s.pas.reduce((a, p) => a + p.points, 0);
  const maximum = s.pas.length * 2;
  const ecarts = s.pas.filter((p) => p.choix !== p.pilote).map((p) => {
    const etape = s.mission.etapes.find((e) => e.id === p.etape)!;
    return { etape, joueur: etape.choix.find((c) => c.id === p.choix)!, pilote: etape.choix.find((c) => c.id === p.pilote)! };
  });
  return { points, maximum, pourcent: maximum ? Math.round((points / maximum) * 100) : 0, ecarts };
}

export const scoreQuiz = (q: Question[], reponses: (number | null)[]) => q.reduce((a, x, i) => a + (reponses[i] === x.bonne ? 1 : 0), 0);
