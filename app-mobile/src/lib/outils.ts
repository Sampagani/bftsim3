/* Calculatrices de l'onglet Outils (M01–M05) : champs, valeurs par défaut et mise en forme du
 * résultat. Sans React : les formules sont dans `calculatrices.ts` et `seuils.ts`. */
import { carbone, IMHOFF_HAUT, MES_CIBLE, purge, ration, selNitrite, selSalinite, SOURCES_CARBONE, type SourceCarbone } from './calculatrices';
import { lireNombre, nombre } from './format';
import { nh3Libre } from './seuils';

export type CleOutil = 'nh3' | 'ration' | 'carbone' | 'sel' | 'mes';
export type Champ = {
  cle: string; libelle: string; unite: string; defaut: string; facultatif?: boolean;
  /** Plage plausible : en dehors, pas de calcul et le résultat passe au rouge. */
  min: number; max: number;
  /** Rempli par le volume du bassin choisi (modifiable). */
  volumeBassin?: boolean;
};
export type Choix = { cle: string; libelle: string; options: { valeur: string; libelle: string }[]; defaut: string; enHaut?: boolean };
export type Valeurs = Record<string, string>;
export type Resultat = {
  chiffre: string;
  unite: string;
  phrase: string;
  /** ok vert, attention orange, danger rouge, info bleu-vert. */
  ton: 'ok' | 'attention' | 'danger' | 'info';
  lignes: [string, string][];
};
/** Message à la place d'un chiffre : il manque une valeur (neutre) ou une valeur est impossible (danger). */
export type Manque = { message: string; ton: 'neutre' | 'danger' };
export type Outil = { cle: CleOutil; titre: string; resume: string; champs: Champ[]; choix?: Choix; calculer: (v: Valeurs) => Resultat | string };


const n = (v: Valeurs, cle: string) => lireNombre(v[cle] ?? '');
const heure = (h: number) => `${Math.floor(h)} h${h % 1 ? String(Math.round((h % 1) * 60)).padStart(2, '0') : ''}`;

/** Seuil d'ammoniac libre du pilote (repères du serveur, valeur de secours). */
export const NH3_HAUT = 0.08;

/** Valeur hors de la plage plausible d'un champ : message rouge, pas de calcul. */
export function horsPlage(o: Outil, v: Valeurs): string | null {
  for (const c of o.champs) {
    const x = n(v, c.cle);
    if (x === null) continue;
    if (x < c.min || x > c.max) return `${c.libelle} : ${nombre(x, 2)}${c.unite ? ` ${c.unite}` : ''} n’est pas possible (entre ${nombre(c.min, 2)} et ${nombre(c.max, 2)}).`;
  }
  return null;
}

/** Résultat ou message, avec sa couleur ; vérifie d'abord les plages. */
export function evaluer(o: Outil, v: Valeurs): Resultat | Manque {
  const faute = horsPlage(o, v);
  if (faute) return { message: faute, ton: 'danger' };
  const r = o.calculer(v);
  return typeof r === 'string' ? { message: r, ton: 'neutre' } : r;
}

/** pH sous lequel le floc et les bactéries nitrifiantes souffrent. */
export const PH_BAS = 6.5;

export const OUTILS: Outil[] = [
  {
    cle: 'nh3',
    titre: 'Ammoniac libre (NH₃)',
    resume: 'La part toxique du TAN selon le pH et la température.',
    champs: [
      { cle: 'tan', libelle: 'TAN mesuré', unite: 'mg N/L', defaut: '', min: 0, max: 50 },
      { cle: 'ph', libelle: 'pH', unite: '', defaut: '', min: 4, max: 11 },
      { cle: 'temp', libelle: 'Température', unite: '°C', defaut: '28', min: 5, max: 40 },
    ],
    calculer(v) {
      const tan = n(v, 'tan'), ph = n(v, 'ph'), t = n(v, 'temp');
      if (tan === null || ph === null || t === null) return 'Entrez le TAN, le pH et la température.';
      const x = nh3Libre(tan, ph, t);
      const danger = x > 2 * NH3_HAUT, haut = x > NH3_HAUT, acide = ph < PH_BAS;
      return {
        chiffre: nombre(x, 3), unite: 'mg N/L',
        phrase: danger ? 'Danger : arrêtez le repas et changez une partie de l’eau.'
          : haut ? 'Au-dessus du seuil : réduisez la ration et vérifiez le carbone.'
          : acide ? 'Ammoniac faible, mais pH trop bas : ajoutez de la chaux ou du bicarbonate.'
          : 'Sous le seuil : pas de danger.',
        ton: danger ? 'danger' : haut || acide ? 'attention' : 'ok',
        lignes: [['Seuil', `${nombre(NH3_HAUT, 2)} mg N/L`], ['Part libre', `${nombre(tan > 0 ? (x / tan) * 100 : 0, 1)} % du TAN`]],
      };
    },
  },
  {
    cle: 'ration',
    titre: 'Ration du jour',
    resume: 'Aliment à donner selon le nombre et le poids des poissons.',
    champs: [
      { cle: 'nombre', libelle: 'Poissons dans le bassin', unite: '', defaut: '', min: 1, max: 1_000_000 },
      { cle: 'poids', libelle: 'Poids moyen', unite: 'g', defaut: '', min: 0.1, max: 3000 },
      { cle: 'part', libelle: 'Part de la table', unite: '%', defaut: '100', min: 0, max: 150 },
    ],
    choix: { cle: 'repas', libelle: 'Repas par jour', defaut: '3', options: ['2', '3', '4', '5'].map((r) => ({ valeur: r, libelle: r })) },
    calculer(v) {
      const nb = n(v, 'nombre'), w = n(v, 'poids'), part = n(v, 'part') ?? 100;
      if (nb === null || w === null) return 'Entrez le nombre de poissons et leur poids moyen.';
      const r = ration(nb, w, Number(v.repas ?? '3'), part / 100);
      return {
        chiffre: nombre(r.ration_kg, 2), unite: 'kg / jour',
        phrase: r.heures.map(heure).join(' · '),
        ton: 'info',
        lignes: [['Par repas', `${nombre(r.par_repas_kg, 2)} kg`], ['Biomasse', `${nombre(r.biomasse_kg, 1)} kg`], ['Taux', `${nombre(r.taux_pct, 2)} % par jour`]],
      };
    },
  },
  {
    cle: 'carbone',
    titre: 'Carbone',
    resume: 'Quantité de mélasse, farine ou son à verser aujourd’hui.',
    champs: [
      { cle: 'aliment', libelle: 'Aliment donné aujourd’hui', unite: 'kg', defaut: '', min: 0, max: 5000 },
      { cle: 'proteine', libelle: 'Protéine de l’aliment', unite: '%', defaut: '30', min: 10, max: 60 },
      { cle: 'o2', libelle: 'O₂ mesuré (facultatif)', unite: 'mg/L', defaut: '', facultatif: true, min: 0, max: 20 },
    ],
    choix: {
      cle: 'source', libelle: 'Carbone', defaut: 'molasses', enHaut: true,
      options: (Object.keys(SOURCES_CARBONE) as SourceCarbone[]).map((k) => ({ valeur: k, libelle: SOURCES_CARBONE[k].libelle })),
    },
    calculer(v) {
      const a = n(v, 'aliment'), p = n(v, 'proteine'), o2 = n(v, 'o2');
      if (a === null || p === null) return 'Entrez l’aliment donné et sa protéine.';
      const source = (v.source in SOURCES_CARBONE ? v.source : 'molasses') as SourceCarbone;
      const r = carbone(a, p, source, o2);
      const reduit = r.part_o2 < 1;
      return {
        chiffre: nombre(r.produit_kg, 2), unite: 'kg',
        phrase: r.part_o2 === 0 ? 'Oxygène trop bas : pas de carbone aujourd’hui, aérez d’abord.'
          : reduit ? `Dose réduite à ${nombre(r.part_o2 * 100, 0)} % : oxygène bas.`
          : `${SOURCES_CARBONE[source].libelle}, après le repas de midi.`,
        ton: r.part_o2 === 0 ? 'danger' : reduit ? 'attention' : 'info',
        lignes: [],
      };
    },
  },
  {
    cle: 'sel',
    titre: 'Sel (NaCl)',
    resume: 'Sel à ajouter selon le nitrite ou la salinité visée.',
    champs: [
      { cle: 'volume', libelle: 'Volume d’eau', unite: 'm³', defaut: '', min: 0.1, max: 10000, volumeBassin: true },
      { cle: 'no2', libelle: 'Nitrite mesuré', unite: 'mg N/L', defaut: '', facultatif: true, min: 0, max: 50 },
      { cle: 'salinite', libelle: 'Salinité actuelle', unite: 'g/L', defaut: '0', min: 0, max: 40 },
      { cle: 'visee', libelle: 'Salinité visée (facultatif)', unite: 'g/L', defaut: '', facultatif: true, min: 0, max: 40 },
    ],
    calculer(v) {
      const vol = n(v, 'volume'), no2 = n(v, 'no2'), sal = n(v, 'salinite') ?? 0, visee = n(v, 'visee');
      if (vol === null) return 'Entrez le volume d’eau du bassin.';
      if (visee !== null) {
        const kg = selSalinite(vol, sal, visee);
        return {
          chiffre: nombre(kg, 1), unite: 'kg', ton: kg > 0 ? 'info' : 'ok',
          phrase: kg > 0 ? 'Dissoudre dans un seau d’eau du bassin, verser en plusieurs fois.' : 'La salinité est déjà au niveau visé.',
          lignes: [],
        };
      }
      if (no2 === null) return 'Entrez le nitrite mesuré, ou une salinité visée.';
      const r = selNitrite(vol, no2, sal);
      return {
        chiffre: nombre(r.sel_kg, 1), unite: 'kg',
        phrase: r.sel_kg > 0 ? 'Dissoudre dans un seau d’eau du bassin, verser en plusieurs fois.' : 'Pas besoin de sel.',
        ton: r.sel_kg > 0 ? 'attention' : 'ok',
        lignes: [],
      };
    },
  },
  {
    cle: 'mes',
    titre: 'MES et purge',
    resume: 'Faut-il purger, et combien ?',
    champs: [
      { cle: 'volume', libelle: 'Volume d’eau', unite: 'm³', defaut: '', min: 0.1, max: 10000, volumeBassin: true },
      { cle: 'imhoff', libelle: 'Cône Imhoff (15 min)', unite: 'mL/L', defaut: '', facultatif: true, min: 0, max: 1000 },
      { cle: 'mes', libelle: 'MES mesurées (facultatif)', unite: 'mg/L', defaut: '', facultatif: true, min: 0, max: 5000 },
    ],
    calculer(v) {
      const vol = n(v, 'volume'), im = n(v, 'imhoff'), mes = n(v, 'mes');
      if (vol === null) return 'Entrez le volume d’eau du bassin.';
      if (im === null && mes === null) return 'Entrez le cône Imhoff ou les MES.';
      const r = purge(vol, mes, im);
      return {
        chiffre: r.purger ? (r.volume_m3 > 0 ? nombre(r.volume_m3, 1) : 'Oui') : 'Non', unite: r.purger && r.volume_m3 > 0 ? 'm³ à purger' : '',
        phrase: !r.purger ? 'Pas de purge aujourd’hui.'
          : r.raison === 'mes' ? 'Purger le décanteur aujourd’hui.'
          : 'Purger le décanteur un peu chaque jour.',
        ton: r.purger ? 'attention' : 'ok',
        lignes: [],
      };
    },
  },
];

export const outil = (cle: string) => OUTILS.find((o) => o.cle === cle);

/** Valeurs de départ : les dernières gardées, sinon les valeurs par défaut. */
export function valeursDeDepart(o: Outil, gardees: Valeurs | null): Valeurs {
  const v: Valeurs = {};
  for (const c of o.champs) v[c.cle] = gardees?.[c.cle] ?? c.defaut;
  if (o.choix) v[o.choix.cle] = gardees?.[o.choix.cle] ?? o.choix.defaut;
  return v;
}

/** Explications et sources des calculatrices : montrées dans Références (onglet « Outils »),
 * pas dans les calculatrices elles-mêmes. */
export type NoteOutil = { explications: string[]; sources: string[] };

export const NOTES_OUTILS: Record<CleOutil, NoteOutil> = {
  nh3: {
    explications: [
      'Calcule la part toxique (NH₃ libre) du TAN mesuré, selon le pH et la température.',
      `Seuil : ${nombre(NH3_HAUT, 2)} mg N/L. Au-dessus : réduisez la ration et vérifiez le carbone. Au-delà de ${nombre(2 * NH3_HAUT, 2)} : arrêtez le repas et changez une partie de l’eau.`,
      `Plus le pH et la température montent, plus la part toxique grandit. Un pH sous ${nombre(PH_BAS, 1)} est signalé à part.`,
    ],
    sources: ['Emerson et al. (1975) : équilibre NH₄⁺ / NH₃.', 'Formule du serveur BFTSim (terrain.nh3_libre).'],
  },
  ration: {
    explications: [
      'Aliment du jour selon le nombre et le poids moyen des poissons, réparti en repas à heures fixes.',
      'Part de la table : moins de 100 % par temps froid ou quand l’eau est chargée.',
    ],
    sources: ['Table de ration du modèle BFTSim (fish._RATE_TABLE). Le plan du bassin l’ajuste chaque jour.'],
  },
  carbone: {
    explications: [
      'Dose de carbone du jour pour que le floc capte l’ammonium rejeté par les poissons.',
      'Oxygène sous 3 mg/L : la dose baisse. Sous 2,5 mg/L : pas de carbone, aérez d’abord.',
      'À donner en une fois, après le repas de midi.',
    ],
    sources: ['Avnimelech (1999) : la moitié de l’azote de l’aliment est rejetée.', 'Rapport DCO/N et baisse selon l’O₂ : modèle BFTSim.'],
  },
  sel: {
    explications: [
      'Sel à ajouter contre le nitrite, ou pour atteindre une salinité visée.',
      'Contre le nitrite : le chlorure de l’eau doit faire au moins 6 fois le nitrite mesuré. Exemple : 6 mg N/L de nitrite → 36 mg/L de chlorure.',
      'Le chlorure fait environ 55 % de la salinité. 1 g/L = 1 kg de sel par m³.',
      'Dissoudre dans un seau d’eau du bassin et verser en plusieurs fois.',
    ],
    sources: ['Salage du modèle BFTSim : Cl⁻ / NO₂ ≥ 6 (valeur du pilote).'],
  },
  mes: {
    explications: [
      'Dit s’il faut purger le décanteur, et combien d’eau retirer, à partir du cône Imhoff ou des MES.',
      `Pas de purge si les MES restent sous ${MES_CIBLE} mg/L et le cône Imhoff sous ${IMHOFF_HAUT} mL/L (15 min).`,
      'Avec le cône seul, on sait s’il faut purger ; il faut les MES pour calculer le volume.',
    ],
    sources: ['Bilan de purge du modèle BFTSim (floc décanté × 4,5).', 'Seuils prudents de terrain.'],
  },
};
