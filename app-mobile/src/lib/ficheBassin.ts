/* Fiche d'un nouveau bassin (I03–I04) : étapes par groupe, brouillon local, fautes par champ.
 * Le formulaire reste piloté par `/api/fiche` : seule la liste `TECHNIQUES` nomme des champs. */
import { ChampAControler, lireFiche } from './validation';

export type ValeursFiche = Record<string, string | boolean>;
export type ChampGroupe = ChampAControler & { groupe: string };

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

/** Groupes du schéma dans l'ordre où le serveur les donne : une étape par groupe. */
export function etapesDuSchema<T extends { groupe: string }>(schema: readonly T[]): string[] {
  return [...new Set(schema.map((c) => c.groupe))];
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
  const n = etapesDuSchema(schema).length;
  const etape = Math.max(0, Math.min(n - 1, Math.trunc(Number((b as Brouillon).etape) || 0)));
  return { v: 1, modifs, etape };
}

export function ecrireBrouillon(modifs: ValeursFiche, etape: number): string | null {
  // Rien de changé : pas de brouillon (le prochain « Nouveau bassin » repart des valeurs du modèle).
  return Object.keys(modifs).length ? JSON.stringify({ v: 1, modifs, etape } satisfies Brouillon) : null;
}

/** Fautes d'un groupe, par clé de champ (contrôle avant « Suivant »). */
export function fautesDuGroupe(schema: readonly ChampGroupe[], groupe: string, v: Readonly<ValeursFiche>): Record<string, string> {
  return lireFiche(schema.filter((c) => c.groupe === groupe), v).parChamp;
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
