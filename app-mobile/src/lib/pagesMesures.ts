/* Écran « Mesurer » : les prélèvements du jour (serveur) rangés en pages courtes. Sans React, testable. */

/** Une page : trois valeurs au plus. `consigne` : la mesure dont le « quand » vaut pour toute la page. */
export type PageMesures<T> = { cle: string; titre: string; consigne?: string; mesures: T[] };

const PAGES: { cle: string; titre: string; consigne?: string; cles: readonly string[] }[] = [
  { cle: 'eau', titre: 'L’eau', consigne: 'o2', cles: ['o2', 'temp', 'ph'] },
  { cle: 'azote', titre: 'L’azote', consigne: 'tan', cles: ['tan', 'no2', 'no3'] },
  { cle: 'mineraux', titre: 'Les minéraux', consigne: 'alk', cles: ['alk', 'po4'] },
  { cle: 'floc', titre: 'Le floc', consigne: 'imhoff', cles: ['imhoff', 'tss'] },
  { cle: 'pesee', titre: 'La pesée', consigne: 'poids_moyen', cles: ['poids_moyen', 'n_peses'] },
  { cle: 'journee', titre: 'Aliment et morts', cles: ['aliment', 'morts'] },
];
const PAR_PAGE = 3;

/** Pages du jour : seules celles qui ont une mesure à faire. Les apports « si fait » (carbone, sel,
 * purge…) vont ensemble dans la page « ajouts ». Une mesure inconnue de l'app (serveur plus récent)
 * n'est jamais perdue : elle passe dans « Autres mesures ». */
export function pagesDuJour<T extends { cle: string; si_fait: boolean }>(prelevements: readonly T[]): PageMesures<T>[] {
  const aMesurer = new Map(prelevements.filter((m) => !m.si_fait).map((m) => [m.cle, m]));
  const pages: PageMesures<T>[] = [];
  for (const { cles, ...page } of PAGES) {
    const mesures = cles.flatMap((k) => aMesurer.get(k) ?? []);
    for (const m of mesures) aMesurer.delete(m.cle);
    if (mesures.length) pages.push({ ...page, mesures });
  }
  const autres = [...aMesurer.values()];
  for (let i = 0; i < autres.length; i += PAR_PAGE) pages.push({ cle: `autres-${i / PAR_PAGE}`, titre: 'Autres mesures', mesures: autres.slice(i, i + PAR_PAGE) });
  const ajouts = prelevements.filter((m) => m.si_fait);
  if (ajouts.length) pages.push({ cle: 'ajouts', titre: 'Ajouté ou retiré', mesures: ajouts });
  return pages;
}

/** Quantité conseillée par le plan pour une valeur notée (clé de mesure → clé de consigne). */
const CONSEILS: Readonly<Record<string, string>> = {
  aliment: 'aliment_kg', carbone: 'carbone_kg', bicarbonate: 'bicarbonate_kg', purge_m3: 'purge_m3',
  echange_m3: 'echange_m3', curage_m3: 'curage_m3', sel_kg: 'sel_kg', phosphore_g: 'phosphore_g',
};

/** Quantité conseillée aujourd'hui, ou `null` si le plan ne demande rien. */
export function conseil(cle: string, consignes: object | null | undefined): number | null {
  const x = (consignes as Record<string, unknown> | null | undefined)?.[CONSEILS[cle] ?? ''];
  return typeof x === 'number' && x > 0 ? x : null;
}
