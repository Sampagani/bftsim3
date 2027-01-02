/* Fiche d'un nouveau bassin (I03–I04) : étapes courtes, brouillon local, fautes par champ.
 * Le formulaire reste piloté par `/api/fiche` : seules les listes `TECHNIQUES` et `ETAPES` nomment des champs. */
import { ChampAControler, lireFiche } from './validation';

export type ValeursFiche = Record<string, string | boolean>;
export type ChampGroupe = ChampAControler & { groupe: string };
/** Un écran du formulaire : trois questions au plus, pour éviter de défiler. */
export type Etape<T> = { cle: string; titre: string; champs: T[] };

/** Brouillon gardé sur le téléphone : valeurs changées par l'éleveur et étape atteinte. */
export type Brouillon = { v: 1; modifs: ValeursFiche; etape: number };

/** Réglages techniques : jamais demandés au fermier, envoyés avec la valeur proposée par le serveur.
 * Les prix n'y sont pas : proposés dans une autre monnaie, ils fausseraient la marge sans se voir. */
export const TECHNIQUES: ReadonlySet<string> = new Set([
  'eau_analyse', 'alcalinite_eau', 'nitrate_eau', 'evaporation_mm', 'altitude_m',
  'ration_pct', 'ratio_cn', 'carbone_regle', 'mes_cible',
  'o2_cible', 'kla', 'rendement_aerateur',
]);

/** Questions posées au fermier : la fiche sans les réglages techniques. */
export function questionsSimples<T extends { cle: string }>(schema: readonly T[]): T[] {
  return schema.filter((c) => !TECHNIQUES.has(c.cle));
}

const ETAPES = [
  { cle: 'bassin', titre: 'Le bassin', champs: ['nom', 'volume_m3', 'profondeur_m'] },
  { cle: 'cycle', titre: 'Le cycle', champs: ['mise_en_eau', 'duree_j'] },
  { cle: 'poissons', titre: 'Les poissons', champs: ['n_poissons', 'poids_initial_g', 'pertes_depart_pct'] },
  { cle: 'eau', titre: 'L’eau', champs: ['temperature_c', 'eau_depart'] },
  { cle: 'aliment', titre: 'Les repas et le floc', champs: ['repas_j', 'carbone', 'probiotique_j'] },
  { cle: 'entretien', titre: 'L’entretien de l’eau', champs: ['echange_eau', 'sel', 'curage'] },
  { cle: 'vente', titre: 'Aliment et vente', champs: ['monnaie', 'prix_aliment', 'prix_poisson'] },
  { cle: 'energie', titre: 'Alevins, courant et eau', champs: ['prix_alevin', 'prix_kwh', 'prix_eau'] },
  { cle: 'produits', titre: 'Les produits', champs: ['prix_carbone', 'prix_bicarbonate', 'prix_probiotique'] },
  { cle: 'charges', titre: 'Autres frais', champs: ['prix_sel', 'charges_fixes', 'invendable_pct'] },
] as const;
const PAR_ETAPE = 3;

/** Questions rangées en écrans courts. Un champ que l'app ne connaît pas encore (serveur plus récent)
 * n'est jamais perdu : il passe dans « Autres réglages », à la fin. */
export function etapesDuFormulaire<T extends { cle: string }>(questions: readonly T[]): Etape<T>[] {
  const parCle = new Map(questions.map((q) => [q.cle, q]));
  const etapes: Etape<T>[] = [];
  for (const e of ETAPES) {
    const champs = e.champs.flatMap((k) => parCle.get(k) ?? []);
    if (champs.length) etapes.push({ cle: e.cle, titre: e.titre, champs });
  }
  const connus = new Set<string>(ETAPES.flatMap((e) => [...e.champs]));
  const autres = questions.filter((q) => !connus.has(q.cle));
  for (let i = 0; i < autres.length; i += PAR_ETAPE) etapes.push({ cle: `autres-${i}`, titre: 'Autres réglages', champs: autres.slice(i, i + PAR_ETAPE) });
  return etapes;
}

/** Lit un brouillon gardé ; ne garde que les champs encore connus du schéma (le serveur a pu changer). */
export function lireBrouillon(texte: string | null, schema: readonly ChampGroupe[]): Brouillon | null {
  if (!texte) return null;
  let b: unknown;
  try {
    b = JSON.parse(texte);
  } catch {
    return null;
  }
  if (!b || typeof b !== 'object' || (b as Brouillon).v !== 1) return null;
  const brut = (b as Brouillon).modifs ?? {};
  const types = new Map(schema.map((c) => [c.cle, c.type]));
  const modifs: ValeursFiche = {};
  for (const [k, x] of Object.entries(brut)) {
    const t = types.get(k);
    if (!t) continue;
    if (t === 'booleen' ? typeof x === 'boolean' : typeof x === 'string') modifs[k] = x;
  }
  const n = etapesDuFormulaire(schema).length;
  const etape = Math.max(0, Math.min(n - 1, Math.trunc(Number((b as Brouillon).etape) || 0)));
  return { v: 1, modifs, etape };
}

export function ecrireBrouillon(modifs: ValeursFiche, etape: number): string | null {
  // Rien de changé : pas de brouillon (le prochain « Nouveau bassin » repart des valeurs du modèle).
  return Object.keys(modifs).length ? JSON.stringify({ v: 1, modifs, etape } satisfies Brouillon) : null;
}

/** Fautes des champs affichés, par clé (contrôle avant « Suivant »). */
export function fautesDesChamps(champs: readonly ChampGroupe[], v: Readonly<ValeursFiche>): Record<string, string> {
  return lireFiche(champs, v).parChamp;
}

/** Coupe aux « ; » qui séparent les fautes, pas à ceux d'un intervalle « [1 ; 1000] » ni d'une liste. */
function decouper(detail: string): string[] {
  const morceaux: string[] = [];
  let profondeur = 0;
  let debut = 0;
  for (let i = 0; i < detail.length; i++) {
    const ch = detail[i];
    if (ch === '[' || ch === '(') profondeur++;
    else if ((ch === ']' || ch === ')') && profondeur > 0) profondeur--;
    else if (profondeur === 0 && detail.startsWith(' ; ', i)) {
      morceaux.push(detail.slice(debut, i));
      debut = i + 3;
      i += 2;
    }
  }
  morceaux.push(detail.slice(debut));
  return morceaux.map((t) => t.trim()).filter(Boolean);
}

/** Refus 422 du serveur (« Libellé : faute ; Libellé = 3 kg : hors de … ») rangé sous chaque champ.
 * Ce qui ne commence par aucun libellé connu reste dans `autres`. */
export function fautesServeur(schema: readonly { cle: string; libelle: string }[], detail: string): { parChamp: Record<string, string>; autres: string[] } {
  const parChamp: Record<string, string> = {};
  const autres: string[] = [];
  // Libellés les plus longs d'abord : « Poids moyen final » avant « Poids moyen ».
  const champs = [...schema].sort((a, b) => b.libelle.length - a.libelle.length);
  for (const morceau of decouper(detail)) {
    const ch = champs.find((c) => morceau.startsWith(c.libelle + ' :') || morceau.startsWith(c.libelle + ' ='));
    if (ch && !parChamp[ch.cle]) parChamp[ch.cle] = 'Refusé par le serveur : ' + morceau.slice(ch.libelle.length).replace(/^\s*[:=]\s*/, '').trim();
    else autres.push(morceau);
  }
  return { parChamp, autres };
}
