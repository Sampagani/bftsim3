/* Contenu d'aide écrit à la main (src/contenu/) : ce que le fermier lit, sans aucun calcul. */

/** Familles de mesures : mêmes clés que les pages de l'écran « Mesurer » (src/lib/pagesMesures.ts). */
export type CleFamille = 'eau' | 'azote' | 'mineraux' | 'floc' | 'pesee' | 'journee' | 'ajouts';

export type Famille = {
  cle: CleFamille;
  nom: string;
  /** Une phrase : à quoi sert cette famille. */
  resume: string;
};

/** Mot technique expliqué en une phrase simple. */
export type MotExplique = { mot: string; sens: string };

export type FicheMesure = {
  /** Clé envoyée par le serveur (`prelevements`, bftsim3/ferme.py). */
  cle: string;
  famille: CleFamille;
  /** Nom simple, lu par le fermier. */
  nom: string;
  pourquoi: string;
  materiel: readonly string[];
  /** Gestes dans l'ordre, cinq au plus. Jamais de seuil, de dose ni d'horaire : ils viennent du serveur. */
  gestes: readonly string[];
  mot?: MotExplique;
  /** D'où vient le texte : fichier du dépôt ou page lue (pour relire, pas affiché). */
  sources: readonly string[];
  /** Ce qui manque dans nos sources (pour relire, pas affiché). */
  aCompleter?: string;
};

/** Un côté du plan : vos mesures passent au-dessus, ou en dessous. */
export type CoteCourbe = {
  /** Ce que cela veut dire, sans chiffre. */
  sens: string;
  /** Gestes si les mesures entrent dans la zone rouge, trois au plus. Absent : pas d'alerte de ce côté. */
  faire?: readonly string[];
};

export type FicheCourbe = {
  /** Clé de la grandeur dans l'écran « Courbes ». */
  cle: string;
  nom: string;
  /** Une phrase : ce que la courbe montre. */
  montre: string;
  auDessus: CoteCourbe;
  enDessous: CoteCourbe;
  /** À regarder en même temps, si une autre courbe aide à comprendre. */
  regarderAussi?: string;
  /** D'où vient le texte (pour relire, pas affiché). */
  sources: readonly string[];
};
