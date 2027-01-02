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
