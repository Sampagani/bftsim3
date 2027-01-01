/** Calculatrices de terrain, portées de `bftsim3/calculatrices.py` (mêmes constantes que le moteur).
 * Les tests comparent chaque fonction aux cas écrits par le Python (`calculatricesCas.json`). */

/** Rapport des masses molaires Na/Cl (NaCl). */
export const NA_SUR_CL = 22.98977 / 35.453;
/** Part du chlorure dans la salinité (moteur : 0,55 × SAL). */
export const CL_PAR_SAL = 0.55;
/** Avnimelech (1999) : la moitié de l'azote de l'aliment est rejetée en ammonium. */
export const PART_N_REJETEE = 0.5;
export const PROTEINE_PAR_N = 6.25;
/** Ratio massique Cl⁻/NO₂ protecteur du pilote (advisor.PilotConfig.cl_no2_min_ratio). */
export const RATIO_CL_NO2 = 6;
/** Ratio DCO/N du carbone (biology.BioParams.carbon_ratio), seuil et rampe d'O₂ qui le réduisent. */
export const RATIO_DCO_N = 16.14;
export const O2_MIN_CARBONE = 2.5;
export const RAMPE_O2_CARBONE = 0.5;
export const CONCENTRATION_PURGE = 4.5;
/** Cible de purge du modèle, comme calculatrices.py ; 200 à 500 mg/L : Hargreaves 2013. */
export const MES_CIBLE = 400;
export const IMHOFF_HAUT = 50;

/** Table de ration du modèle (fish._RATE_TABLE) : poids (g) → part de la biomasse par jour. */
const TABLE_RATION: readonly (readonly [number, number])[] = [
  [0.1, 0.3], [1, 0.1], [5, 0.06], [20, 0.04], [100, 0.03], [250, 0.02], [500, 0.015], [2000, 0.012],
];
/** Heures des repas (fish._MEAL_SCHEDULES). */
export const HEURES_REPAS: Record<number, number[]> = {
  2: [8, 16], 3: [8, 12.5, 17], 4: [7, 11, 15, 19], 5: [7.5, 10.25, 13, 15.75, 18.5],
};

export type SourceCarbone = 'molasses' | 'wheat_flour' | 'wheat_bran' | 'rice_bran';
/** DCO par gramme de produit (biology.CARBON_SOURCES). */
export const SOURCES_CARBONE: Record<SourceCarbone, { libelle: string; dco: number }> = {
  molasses: { libelle: 'Mélasse', dco: 0.7 },
  wheat_flour: { libelle: 'Farine de blé', dco: 1.05 },
  wheat_bran: { libelle: 'Son de blé', dco: 0.95 },
  rice_bran: { libelle: 'Son de riz', dco: 1.15 },
};

const arrondi = (x: number, n: number) => Math.round(x * 10 ** n) / 10 ** n;
const pos = (x: number) => Math.max(0, x);

function interpLog(w: number): number {
  const x = Math.max(1e-3, w);
  if (x <= TABLE_RATION[0][0]) return TABLE_RATION[0][1];
  for (let i = 1; i < TABLE_RATION.length; i++) {
    const [w0, v0] = TABLE_RATION[i - 1];
    const [w1, v1] = TABLE_RATION[i];
    if (x <= w1) return v0 + ((Math.log(x) - Math.log(w0)) / (Math.log(w1) - Math.log(w0))) * (v1 - v0);
  }
  return TABLE_RATION[TABLE_RATION.length - 1][1];
}

/** Sel (kg) pour passer d'une salinité à une autre : 1 g/L = 1 kg/m³. */
export const selSalinite = (volume: number, actuelle: number, visee: number) => arrondi(pos(visee - actuelle) * pos(volume), 3);

export type SelNitrite = { ratio: number; cl_vise_mg_l: number; cl_mg_l: number; sel_kg: number };
/** Sel (kg) pour tenir Cl⁻/NO₂ ≥ ratio, comme le salage du moteur. */
export function selNitrite(volume: number, no2: number, salinite = 0, ratio = RATIO_CL_NO2): SelNitrite {
  const clVise = ratio * pos(no2);
  const cl = CL_PAR_SAL * pos(salinite) * 1000;
  const kg = (pos(clVise - cl) * (1 + NA_SUR_CL) * pos(volume)) / 1000;
  return { ratio, cl_vise_mg_l: arrondi(clVise, 3), cl_mg_l: arrondi(cl, 3), sel_kg: arrondi(kg, 3) };
}

export type Ration = { taux_pct: number; biomasse_kg: number; ration_kg: number; par_repas_kg: number; heures: number[] };
/** Ration du jour selon la table du modèle, répartie en 2 à 5 repas. */
export function ration(nombre: number, poids: number, repas = 3, partTable = 1): Ration {
  const n = Math.min(5, Math.max(2, Math.trunc(repas)));
  const taux = interpLog(poids);
  const biomasse = (pos(nombre) * pos(poids)) / 1000;
  const kg = taux * biomasse * pos(partTable);
  return { taux_pct: arrondi(taux * 100, 4), biomasse_kg: arrondi(biomasse, 3), ration_kg: arrondi(kg, 3), par_repas_kg: arrondi(kg / n, 3), heures: HEURES_REPAS[n] };
}

export type Carbone = { n_rejete_kg: number; ratio_dco_n: number; dco_par_g: number; part_o2: number; produit_kg: number };
/** Produit carboné (kg) : ratio DCO/N du moteur × ammonium rejeté, réduit quand l'O₂ baisse. */
export function carbone(aliment: number, proteinePct: number, source: SourceCarbone = 'molasses', o2?: number | null): Carbone {
  const dco = SOURCES_CARBONE[source].dco;
  const n = ((pos(aliment) * pos(proteinePct)) / 100 / PROTEINE_PAR_N) * PART_N_REJETEE;
  const f = o2 === undefined || o2 === null ? 1 : Math.min(1, Math.max(0, (o2 - O2_MIN_CARBONE) / RAMPE_O2_CARBONE));
  return { n_rejete_kg: arrondi(n, 4), ratio_dco_n: RATIO_DCO_N, dco_par_g: dco, part_o2: arrondi(f, 4), produit_kg: arrondi((RATIO_DCO_N * n * f) / dco, 3) };
}

export type Purge = { purger: boolean; volume_m3: number; raison: '' | 'mes' | 'imhoff' };
/** Décision de purge et volume d'eau boueuse à retirer pour revenir à la cible de MES. */
export function purge(volume: number, mes?: number | null, imhoff?: number | null, cible = MES_CIBLE): Purge {
  const tropMes = mes !== undefined && mes !== null && mes > cible;
  const tropImhoff = imhoff !== undefined && imhoff !== null && imhoff > IMHOFF_HAUT;
  const v = tropMes && mes ? (pos(volume) * (mes - cible)) / (CONCENTRATION_PURGE * mes) : 0;
  return { purger: tropMes || tropImhoff, volume_m3: arrondi(pos(v), 3), raison: tropMes ? 'mes' : tropImhoff ? 'imhoff' : '' };
}
