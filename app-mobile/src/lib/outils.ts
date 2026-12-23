/* Calculatrices de l'onglet Outils (M01–M05) : champs, valeurs par défaut et mise en forme du
 * résultat. Sans React : les formules sont dans `calculatrices.ts` et `seuils.ts`. */
import { carbone, IMHOFF_HAUT, MES_CIBLE, purge, ration, selNitrite, selSalinite, SOURCES_CARBONE, type SourceCarbone } from './calculatrices';
import { lireNombre, nombre } from './format';
import { nh3Libre } from './seuils';

export type CleOutil = 'nh3' | 'ration' | 'carbone' | 'sel' | 'mes';
export type Champ = { cle: string; libelle: string; unite: string; defaut: string; aide?: string; facultatif?: boolean };
export type Choix = { cle: string; libelle: string; options: { valeur: string; libelle: string }[]; defaut: string };
export type Valeurs = Record<string, string>;
export type Resultat = {
  chiffre: string;
  unite: string;
  phrase: string;
  ton: 'ok' | 'attention' | 'neutre';
  lignes: [string, string][];
  source: string;
};
export type Outil = { cle: CleOutil; titre: string; resume: string; champs: Champ[]; choix?: Choix; calculer: (v: Valeurs) => Resultat | string };

const n = (v: Valeurs, cle: string) => lireNombre(v[cle] ?? '');
const heure = (h: number) => `${Math.floor(h)} h${h % 1 ? String(Math.round((h % 1) * 60)).padStart(2, '0') : ''}`;

/** Seuil d'ammoniac libre du pilote (repères du serveur, valeur de secours). */
export const NH3_HAUT = 0.08;

export const OUTILS: Outil[] = [
  {
    cle: 'nh3',
    titre: 'Ammoniac libre (NH₃)',
    resume: 'La part toxique du TAN selon le pH et la température.',
    champs: [
      { cle: 'tan', libelle: 'TAN mesuré', unite: 'mg N/L', defaut: '' },
      { cle: 'ph', libelle: 'pH', unite: '', defaut: '' },
      { cle: 'temp', libelle: 'Température', unite: '°C', defaut: '28' },
    ],
    calculer(v) {
      const tan = n(v, 'tan'), ph = n(v, 'ph'), t = n(v, 'temp');
      if (tan === null || ph === null || t === null) return 'Entrez le TAN, le pH et la température.';
      if (ph < 4 || ph > 11) return 'Le pH doit être entre 4 et 11.';
      const x = nh3Libre(tan, ph, t);
      const haut = x > NH3_HAUT;
      return {
        chiffre: nombre(x, 3), unite: 'mg N/L',
        phrase: haut ? `Au-dessus du seuil de ${nombre(NH3_HAUT, 2)} : réduisez la ration et vérifiez le carbone.` : `Sous le seuil de ${nombre(NH3_HAUT, 2)} mg N/L.`,
        ton: haut ? 'attention' : 'ok',
        lignes: [['Part libre', `${nombre(tan > 0 ? (x / tan) * 100 : 0, 1)} % du TAN`]],
        source: 'Équilibre NH₄⁺/NH₃ (Emerson et al., 1975), formule du serveur (terrain.nh3_libre).',
      };
    },
  },
  {
    cle: 'ration',
    titre: 'Ration du jour',
    resume: 'Aliment à donner selon le nombre et le poids des poissons.',
    champs: [
      { cle: 'nombre', libelle: 'Poissons dans le bassin', unite: '', defaut: '' },
      { cle: 'poids', libelle: 'Poids moyen', unite: 'g', defaut: '' },
      { cle: 'part', libelle: 'Part de la table', unite: '%', defaut: '100', aide: 'Moins de 100 % par temps froid ou eau chargée.' },
    ],
    choix: { cle: 'repas', libelle: 'Repas par jour', defaut: '3', options: ['2', '3', '4', '5'].map((r) => ({ valeur: r, libelle: r })) },
    calculer(v) {
      const nb = n(v, 'nombre'), w = n(v, 'poids'), part = n(v, 'part') ?? 100;
      if (nb === null || w === null) return 'Entrez le nombre de poissons et leur poids moyen.';
      if (w <= 0 || nb <= 0) return 'Le nombre et le poids doivent être positifs.';
      const r = ration(nb, w, Number(v.repas ?? '3'), part / 100);
      return {
        chiffre: nombre(r.ration_kg, 2), unite: 'kg / jour',
        phrase: `${r.heures.length} repas de ${nombre(r.par_repas_kg, 2)} kg, à ${r.heures.map(heure).join(', ')}.`,
        ton: 'neutre',
        lignes: [['Biomasse', `${nombre(r.biomasse_kg, 1)} kg`], ['Taux de la table', `${nombre(r.taux_pct, 2)} % par jour`]],
        source: 'Table de ration du modèle BFTSim (fish._RATE_TABLE) ; le plan du bassin l’ajuste chaque jour.',
      };
    },
  },
  {
    cle: 'carbone',
    titre: 'Carbone (mélasse…)',
    resume: 'Dose du jour pour que le floc capte l’ammonium rejeté.',
    champs: [
      { cle: 'aliment', libelle: 'Aliment donné aujourd’hui', unite: 'kg', defaut: '' },
      { cle: 'proteine', libelle: 'Protéine de l’aliment', unite: '%', defaut: '30' },
      { cle: 'o2', libelle: 'O₂ mesuré (facultatif)', unite: 'mg/L', defaut: '', facultatif: true, aide: 'Sous 3 mg/L, la dose baisse ; sous 2,5 mg/L, pas de carbone.' },
    ],
    choix: {
      cle: 'source', libelle: 'Produit', defaut: 'molasses',
      options: (Object.keys(SOURCES_CARBONE) as SourceCarbone[]).map((k) => ({ valeur: k, libelle: SOURCES_CARBONE[k].libelle })),
    },
    calculer(v) {
      const a = n(v, 'aliment'), p = n(v, 'proteine'), o2 = n(v, 'o2');
      if (a === null || p === null) return 'Entrez l’aliment donné et sa protéine.';
      if (p > 60) return 'La protéine dépasse rarement 60 %.';
      const source = (v.source in SOURCES_CARBONE ? v.source : 'molasses') as SourceCarbone;
      const r = carbone(a, p, source, o2);
      const reduit = r.part_o2 < 1;
      return {
        chiffre: nombre(r.produit_kg, 2), unite: 'kg',
        phrase: r.part_o2 === 0 ? 'Oxygène trop bas : pas de carbone aujourd’hui, aérez d’abord.'
          : reduit ? `Dose réduite à ${nombre(r.part_o2 * 100, 0)} % à cause de l’oxygène bas.`
          : `${SOURCES_CARBONE[source].libelle}, en une fois après le repas de midi.`,
        ton: reduit ? 'attention' : 'neutre',
        lignes: [['Azote rejeté (estimé)', `${nombre(r.n_rejete_kg, 3)} kg N`], ['DCO apportée par kg', `${nombre(r.dco_par_g, 2)} kg`]],
        source: 'Avnimelech (1999) : moitié de l’azote rejetée ; ratio DCO/N et baisse avec l’O₂ du modèle BFTSim.',
      };
    },
  },
  {
    cle: 'sel',
    titre: 'Sel (NaCl)',
    resume: 'Contre le nitrite, ou pour une salinité visée.',
    champs: [
      { cle: 'volume', libelle: 'Volume d’eau', unite: 'm³', defaut: '' },
      { cle: 'no2', libelle: 'Nitrite mesuré', unite: 'mg N/L', defaut: '', facultatif: true },
      { cle: 'salinite', libelle: 'Salinité actuelle', unite: 'g/L', defaut: '0' },
      { cle: 'visee', libelle: 'Salinité visée (facultatif)', unite: 'g/L', defaut: '', facultatif: true },
    ],
    calculer(v) {
      const vol = n(v, 'volume'), no2 = n(v, 'no2'), sal = n(v, 'salinite') ?? 0, visee = n(v, 'visee');
      if (vol === null) return 'Entrez le volume d’eau du bassin.';
      if (visee !== null) {
        const kg = selSalinite(vol, sal, visee);
        return {
          chiffre: nombre(kg, 1), unite: 'kg', ton: 'neutre',
          phrase: kg > 0 ? 'Dissoudre dans un seau d’eau du bassin, verser en plusieurs fois.' : 'La salinité est déjà au niveau visé.',
          lignes: [['Écart', `${nombre(Math.max(0, visee - sal), 2)} g/L`]],
          source: '1 g/L = 1 kg par m³.',
        };
      }
      if (no2 === null) return 'Entrez le nitrite mesuré, ou une salinité visée.';
      const r = selNitrite(vol, no2, sal);
      return {
        chiffre: nombre(r.sel_kg, 1), unite: 'kg',
        phrase: r.sel_kg > 0 ? `Pour tenir le chlorure à ${nombre(r.ratio, 0)} fois le nitrite.` : 'Le chlorure de l’eau protège déjà les poissons.',
        ton: r.sel_kg > 0 ? 'attention' : 'ok',
        lignes: [['Chlorure visé', `${nombre(r.cl_vise_mg_l, 1)} mg/L`], ['Chlorure estimé', `${nombre(r.cl_mg_l, 0)} mg/L`]],
        source: 'Salage du modèle BFTSim : Cl⁻/NO₂ ≥ 6 (pilote) ; chlorure ≈ 55 % de la salinité.',
      };
    },
  },
  {
    cle: 'mes',
    titre: 'MES et purge',
    resume: 'Cône Imhoff ou MES : faut-il purger, et combien ?',
    champs: [
      { cle: 'volume', libelle: 'Volume d’eau', unite: 'm³', defaut: '' },
      { cle: 'imhoff', libelle: 'Cône Imhoff (15 min)', unite: 'mL/L', defaut: '', facultatif: true },
      { cle: 'mes', libelle: 'MES mesurées (facultatif)', unite: 'mg/L', defaut: '', facultatif: true },
    ],
    calculer(v) {
      const vol = n(v, 'volume'), im = n(v, 'imhoff'), mes = n(v, 'mes');
      if (vol === null) return 'Entrez le volume d’eau du bassin.';
      if (im === null && mes === null) return 'Entrez le cône Imhoff ou les MES.';
      const r = purge(vol, mes, im);
      return {
        chiffre: r.purger ? (r.volume_m3 > 0 ? nombre(r.volume_m3, 1) : 'Oui') : 'Non', unite: r.purger && r.volume_m3 > 0 ? 'm³ à purger' : '',
        phrase: !r.purger ? `Floc dans la plage : pas de purge (MES ≤ ${MES_CIBLE} mg/L, Imhoff ≤ ${IMHOFF_HAUT} mL/L).`
          : r.raison === 'mes' ? 'Purger le décanteur aujourd’hui, puis refaire le cône demain.'
          : `Cône au-dessus de ${IMHOFF_HAUT} mL/L : purger le décanteur un peu chaque jour ; mesurez les MES pour un volume.`,
        ton: r.purger ? 'attention' : 'ok',
        lignes: mes !== null ? [['Cible de MES', `${MES_CIBLE} mg/L`]] : [],
        source: 'Bilan de purge du modèle BFTSim (floc décanté ×4,5) ; seuils prudents de terrain.',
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
