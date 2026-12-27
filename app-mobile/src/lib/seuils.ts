/* Calculatrice NH₃ libre (M01) et alertes à seuils (I08), portées de `bftsim3/terrain.py`.
   Les seuils ne sont pas écrits ici : ils viennent du serveur (`GET /api/reperes`). */

/** pKa de NH₄⁺ en eau douce (`chemistry.pka_nh4`, salinité nulle). */
export function pkaNh4(tempC: number): number {
  return 0.09018 + 2729.92 / (tempC + 273.15);
}

/** NH₃ libre (mg N/L) à partir du TAN, du pH et de la température (`terrain.nh3_libre`). */
export function nh3Libre(tan: number, ph: number, tempC: number): number {
  return tan / (1 + 10 ** (pkaNh4(tempC) - ph));
}

export type Repere = { libelle: string; unite: string; bas?: number | null; haut?: number | null; texte: string };

/** `sens` : la valeur est sous le repère (« bas ») ou au-dessus (« haut »). */
export type Depassement = { cle: string; valeur: number; sens: 'bas' | 'haut'; texte: string };

/** Valeurs hors repères (même règle que `terrain.alertes`) ; NH₃ libre calculé si TAN, pH et T sont là. */
export function depassements(valeurs: Readonly<Record<string, number>>, reperes: Readonly<Record<string, Repere>>): Depassement[] {
  const v: Record<string, number> = { ...valeurs };
  if (v.tan !== undefined && v.ph !== undefined && v.temp !== undefined) v.nh3_libre = nh3Libre(v.tan, v.ph, v.temp);
  const out: Depassement[] = [];
  for (const [cle, r] of Object.entries(reperes)) {
    const x = v[cle];
    if (x === undefined) continue;
    const bas = r.bas ?? null, haut = r.haut ?? null;
    const sous = bas !== null && x < bas, dessus = haut !== null && x > haut;
    if (!sous && !dessus) continue;
    const u = r.unite ? `\u202f${r.unite}` : '';
    const borne = bas !== null && haut !== null ? `hors de ${fr(bas)}–${fr(haut)}` : sous ? `< ${fr(bas!)}` : `> ${fr(haut!)}`;
    out.push({ cle, valeur: x, sens: sous ? 'bas' : 'haut', texte: `${r.libelle} ${fr(x)}${u} ${borne} : ${r.texte}` });
  }
  return out;
}

function fr(x: number): string {
  return String(Number(x.toPrecision(3))).replace('.', ',');
}

/** Chute de moitié en une semaine (`ferme.CHUTE_FLOC`). */
export const CHUTE_FLOC = 0.5;

/** Python `{:g}` pour des valeurs de terrain (6 chiffres significatifs, sans zéros inutiles). */
function g(x: number): string {
  return String(Number(x.toPrecision(6)));
}

/** K10 : texte si l'Imhoff ou les MES du jour `j` ont chuté de moitié en une semaine (`ferme.chute_du_floc`). */
export function chuteDuFloc(parJour: Readonly<Record<number, Readonly<Record<string, number>>>>, j: number): string | null {
  for (const [cle, nom, unite] of [['imhoff', 'Imhoff', 'mL/L'], ['tss', 'MES', 'mg/L']] as const) {
    const v = parJour[j]?.[cle];
    const avant: number[] = [];
    for (let k = j - 7; k < j; k++) {
      const x = parJour[k]?.[cle];
      if (x !== undefined) avant.push(x);
    }
    if (v === undefined || !avant.length) continue;
    const haut = Math.max(...avant);
    if (haut > 0 && v < CHUTE_FLOC * haut) {
      return `Le floc s'effondre (${nom} ${g(haut)} → ${g(v)} ${unite}) : donnez le probiotique et la source de carbone aujourd'hui pour réensemencer, sans attendre le rappel.`;
    }
  }
  return null;
}

/** Sauts étonnants entre deux mesures (`terrain.SAUTS`) : recul en jours, règle, valeur sous laquelle on ignore. */
const SAUTS: [string, string, number, 'fois' | 'ecart' | 'baisse', number, number][] = [
  ['tan', 'Azote ammoniacal total (TAN)', 7, 'fois', 5, 2], ['no2', 'Nitrite', 7, 'fois', 5, 2], ['no3', 'Nitrate', 14, 'fois', 5, 50],
  ['tss', 'Matières en suspension (MES)', 7, 'fois', 5, 200], ['alk', 'Alcalinité titrée', 7, 'fois', 5, 50],
  ['imhoff', 'Cône Imhoff', 7, 'fois', 5, 10], ['ph', 'pH', 3, 'ecart', 1.5, 0],
  ['temp', 'Température', 3, 'ecart', 6, 0], ['poids_moyen', 'Poids moyen (pesée)', 60, 'baisse', 0.1, 0],
];

/** Questions « êtes-vous sûr ? » : valeurs très loin de la mesure précédente. */
export function sauts(valeurs: Readonly<Record<string, number>>, avant: Readonly<Record<number, Readonly<Record<string, number>>>>, j: number): string[] {
  const out: string[] = [];
  for (const [cle, libelle, recul, regle, seuil, mini] of SAUTS) {
    const v = valeurs[cle];
    const jours = Object.keys(avant).map(Number).filter((k) => k >= j - recul && k < j && avant[k][cle] !== undefined);
    if (v === undefined || !jours.length) continue;
    const jour = Math.max(...jours);
    const p = avant[jour][cle];
    const etrange = regle === 'fois' ? Math.max(v, p) >= mini && (v > seuil * p || p > seuil * v) : regle === 'ecart' ? Math.abs(v - p) > seuil : v < p * (1 - seuil);
    if (etrange) out.push(`${libelle} : ${g(v)} contre ${g(p)} au jour ${jour}`);
  }
  return out;
}

/** Séries réelles du serveur (`/comparaison`) rangées par jour du cycle. */
export function mesuresParJour(reel: Readonly<Record<string, readonly (readonly [number, number])[]>>): Record<number, Record<string, number>> {
  const out: Record<number, Record<string, number>> = {};
  for (const [cle, points] of Object.entries(reel)) for (const [jour, v] of points) (out[jour] ??= {})[cle] = v;
  return out;
}

/** Valeurs par jour (`{ j: { imhoff, tss } }`) depuis les séries réelles du serveur (`/comparaison`),
 * complétées par la saisie en cours du jour `j` (K10 : la chute du floc se voit avant l'envoi). */
export function flocParJour(reel: Readonly<Record<string, readonly (readonly [number, number])[]>>, j: number, saisie: Readonly<Record<string, number>>): Record<number, Record<string, number>> {
  const out: Record<number, Record<string, number>> = {};
  for (const cle of ['imhoff', 'tss']) {
    for (const [jour, v] of reel[cle] ?? []) (out[jour] ??= {})[cle] = v;
    if (saisie[cle] !== undefined) (out[j] ??= {})[cle] = saisie[cle];
  }
  return out;
}
