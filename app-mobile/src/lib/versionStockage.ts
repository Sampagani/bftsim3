/* B06 : version du stockage local. Chaque changement de format ajoute une étape à la fin de
 * `etapes` ; au démarrage, `migrerStockage` joue celles qui manquent, dans l'ordre, puis écrit la
 * nouvelle version. Une étape ratée arrête tout sans changer la version : elle sera rejouée au
 * prochain démarrage (chaque étape doit donc pouvoir être rejouée sans dommage). */

export type Etape = (outils: OutilsStockage) => Promise<void>;

export type OutilsStockage = {
  lire: (cle: string) => Promise<string | null>;
  ecrire: (cle: string, valeur: string | null) => Promise<void>;
  cles: () => Promise<readonly string[]>;
};

export async function migrerStockage(outils: OutilsStockage, cleVersion: string, etapes: Etape[]): Promise<{ avant: number; apres: number }> {
  const avant = Number((await outils.lire(cleVersion)) ?? '1') || 1; // pas de version écrite : 1 (avant l'étape 5)
  let v = avant;
  while (v - 1 < etapes.length) {
    await etapes[v - 1](outils);
    v++;
    await outils.ecrire(cleVersion, String(v));
  }
  return { avant, apres: v };
}
