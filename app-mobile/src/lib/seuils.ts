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

export type Depassement = { cle: string; valeur: number; texte: string };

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
    out.push({ cle, valeur: x, texte: `${r.libelle} ${fr(x)}${u} ${borne} : ${r.texte}` });
  }
  return out;
}

function fr(x: number): string {
  return String(Number(x.toPrecision(3))).replace('.', ',');
}
