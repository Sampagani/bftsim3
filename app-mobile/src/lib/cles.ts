/* B06 : toutes les clés du stockage local, sa version et les étapes de migration. */
import { AncienneSaisie, Depot, depuisAncienneFile } from './journal';
import type { Etape } from './versionStockage';

export const CLES = {
  code: 'bftsim.code',
  serveur: 'bftsim.serveur',
  mode: 'bftsim.mode',
  accueil: 'bftsim.accueil',
  /** Version du format du stockage (absente = 1, avant l'étape 5). */
  version: 'bftsim.version',
  /** Cache des requêtes (TanStack Query, F02). */
  requetes: 'bftsim.requetes',
  /** Journal des saisies en web seulement (le téléphone utilise SQLite). */
  journalWeb: 'bftsim.journal',
  /** Préfixe des plans gardés en web (`bftsim.plan.<bassin>`), F09. */
  planWeb: 'bftsim.plan',
  /** Brouillon du formulaire « Nouveau bassin » (I03), effacé après création. */
  brouillonBassin: 'bftsim.brouillon.bassin',
  /** Brouillon du bilan du soir (L04), suivi de « <bassin>.<jour> », effacé après l'envoi. */
  brouillonBilan: 'bftsim.brouillon.bilan.',
  /** Photos du bilan en attente d'envoi vers Supabase Storage (L03). */
  photos: 'bftsim.photos',
  /** Réglages des rappels (K07) et urgences déjà montrées aujourd'hui (une seule fois). */
  rappels: 'bftsim.rappels',
  urgencesVues: 'bftsim.rappels.urgences',
  /** La permission des notifications a déjà été demandée une fois (K04). */
  permissionDemandee: 'bftsim.rappels.permission',
  /** Rôle forcé en développement (voir session.tsx). */
  roleDev: 'bftsim.dev.role',
  /** Mode plein soleil (P05) : '1' si choisi. */
  soleil: 'bftsim.soleil',
  /** Dernières erreurs (B09), Profil > À propos. */
  erreurs: 'bftsim.erreurs',
  /** Dernières valeurs des calculatrices (M06), suivi de la clé de l'outil. */
  outils: 'bftsim.outils.',
  /** Fiche de la personne (Profil) : nom, prénom, naissance, qualification, petite photo. */
  fichePerso: 'bftsim.fiche.perso',
  /** Anciennes clés, lues seulement par les migrations. */
  fileV1: 'bftsim.file',
  cacheV1: 'bftsim.cache.',
} as const;

/** Petit condensé stable : la même saisie de l'ancienne file reçoit le même identifiant, si bien
 * qu'une migration interrompue puis rejouée n'ajoute pas de doublon. */
function condense(t: string): string {
  let h = 5381;
  for (let i = 0; i < t.length; i++) h = ((h * 33) ^ t.charCodeAt(i)) >>> 0;
  return h.toString(36);
}

export function etapesStockage(depot: Depot, maintenant: () => number): Etape[] {
  return [
    // 1 → 2 (étape 5) : la file JSON devient le journal (F05), l'ancien cache laisse place à
    // celui de TanStack Query (F02).
    async ({ lire, ecrire, cles }) => {
      let file: AncienneSaisie[] = [];
      try {
        file = JSON.parse((await lire(CLES.fileV1)) ?? '[]') as AncienneSaisie[];
      } catch {
        file = []; // file illisible : rien à sauver
      }
      let i = 0;
      const entrees = depuisAncienneFile(file, () => `v1-${i}-${condense(JSON.stringify(file[i++]))}`, maintenant());
      const deja = new Set((await depot.toutes()).map((e) => e.uuid));
      for (const e of entrees) if (!deja.has(e.uuid)) await depot.ajouter(e);
      await ecrire(CLES.fileV1, null);
      for (const k of await cles()) if (k.startsWith(CLES.cacheV1)) await ecrire(k, null);
    },
  ];
}

export const VERSION_STOCKAGE = 1 + 1; // 1 + nombre d'étapes de etapesStockage
