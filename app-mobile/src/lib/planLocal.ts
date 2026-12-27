/* F09–F10 : plan gardé sur le téléphone et journée construite sans réseau.
 *
 * Le téléphone ne simule pas : tout vient du plan figé envoyé par le serveur (`GET /plan`), y compris
 * le protocole de prélèvements (`ferme.protocole`). On ne fait ici que choisir le jour, comme
 * `ferme.journee` ; les alertes à seuils restent celles de `seuils.ts` (portées et testées).
 * `planLocal.test.ts` compare le résultat aux journées du serveur (`outils/cas_journee.py`). */
import type { Journee, Plan, Prelevement } from '@/api';

import type { BaseSql } from './journal';
import { chuteDuFloc, depassements, type Depassement, type Repere } from './seuils';

/** Plan gardé : seul un plan prêt, avec son contenu, sert à construire une journée. */
export type PlanGarde = { bassin: string; version: number; plan: Plan; garde_le: number };

/** Plan à garder (F09) : prêt, avec contenu et protocole ; sinon null (on garde l'ancien). */
export function planAGarder(bassin: string, plan: Plan | null | undefined, maintenant: number): PlanGarde | null {
  if (!plan || plan.plan.statut !== 'pret' || !plan.contenu?.protocole) return null;
  return { bassin, version: plan.plan.version ?? 0, plan, garde_le: maintenant };
}

/** Chemin de la requête : `?depuis_version=` quand on a déjà ce plan (le serveur répond 304). */
export function cheminPlan(bassin: string, garde: PlanGarde | null | undefined): string {
  const base = `/bassins/${encodeURIComponent(bassin)}/plan`;
  return garde ? `${base}?depuis_version=${garde.version}` : base;
}

/** Jour du cycle à une date (jour local de l'éleveur), comme le serveur : `date - mise_en_eau`. */
export function jourDuCycle(miseEnEau: string, aujourdhui: Date): number {
  const [a, m, d] = miseEnEau.split('-').map(Number);
  const debut = Date.UTC(a, m - 1, d);
  const jour = Date.UTC(aujourdhui.getFullYear(), aujourdhui.getMonth(), aujourdhui.getDate());
  return Math.round((jour - debut) / 86_400_000);
}

function dateDuJour(miseEnEau: string, j: number): string {
  const [a, m, d] = miseEnEau.split('-').map(Number);
  return new Date(Date.UTC(a, m - 1, d + j)).toISOString().slice(0, 10);
}

/** `ferme.ACTION_PH_BAS`, `ferme.ACTION_PH_HAUT` : le bicarbonate est le remède du pH bas seulement. */
const PH_BAS = 'Alcalinité ou pH bas : ajoutez du bicarbonate de sodium, en plusieurs petites doses.';
const PH_HAUT = "pH trop haut : n'ajoutez ni bicarbonate ni chaux. Mesurez le TAN (l'ammoniac est plus toxique à pH haut), réduisez la ration et mesurez de nouveau le pH demain matin.";

const temp = (sens: 'bas' | 'haut') => (d: Depassement) => d.cle === 'temp' && d.sens === sens;

/** Conduites à tenir, dans l'ordre et avec les mots du serveur (`ferme.journee`). */
const ACTIONS: [(d: Depassement) => boolean, string][] = [
  [({ cle: c }) => c === 'o2', "Oxygène bas : renforcez l'aération tout de suite et réduisez ou sautez le prochain repas, quoi que dise le plan."],
  [({ cle: c }) => c === 'morts', "Mortalité anormale : mesurez tout de suite l'oxygène, le TAN, le nitrite et le pH, retirez les morts et prévenez votre conseiller ou un vétérinaire."],
  [({ cle: c }) => c === 'no2' || c === 'nh3_libre', "Azote toxique : réduisez la ration, vérifiez l'apport de carbone ; un renouvellement d'eau partiel est possible."],
  [temp('bas'), 'Eau trop froide : les poissons mangent et digèrent mal. Réduisez la ration et protégez ou chauffez le bassin.'],
  [temp('haut'), "Eau trop chaude : elle tient moins d'oxygène. Renforcez l'aération, ombragez le bassin et réduisez la ration."],
  [({ cle: c }) => c === 'tss', "MES hautes : purgez le décanteur aujourd'hui."],
  [({ cle: c, sens }) => c === 'alk' || (c === 'ph' && sens === 'bas'), PH_BAS],
  [({ cle: c, sens }) => c === 'ph' && sens === 'haut', PH_HAUT],
  [({ cle: c }) => c === 'no3', "Nitrate haut : renouvelez une partie de l'eau avec une eau saine, à la même température, et mesurez de nouveau dans quelques jours."],
];

/** Repères dépassés et conduite à tenir (`ferme.journee` : chute du floc d'abord, puis par grandeur). */
export function alertesDuJour(
  saisi: Readonly<Record<string, number>>,
  reperes: Readonly<Record<string, Repere>>,
  floc: Readonly<Record<number, Readonly<Record<string, number>>>>,
  j: number,
): { alertes: string[]; actions: string[]; chute: string | null } {
  const dep = depassements(saisi, reperes);
  const alertes = dep.map((d) => d.texte);
  if (saisi.n_peses !== undefined && saisi.poids_moyen !== undefined && saisi.n_peses < 30)
    alertes.push(`Seulement ${saisi.n_peses.toFixed(0)} poissons pesés : moyenne peu fiable (≥ 30 conseillé)`);
  const chute = chuteDuFloc(floc, j);
  const actions = chute ? [chute] : [];
  for (const [touche, texte] of ACTIONS) if (dep.some(touche)) actions.push(texte);
  return { alertes, actions, chute };
}

/** F10 : la journée `j` construite depuis le plan gardé, identique à `GET /jour/{j}` (sans messages). */
export function journeeLocale(
  plan: Plan,
  miseEnEau: string,
  j: number,
  saisi: Readonly<Record<string, number>>,
  reperes: Readonly<Record<string, Repere>>,
  floc: Readonly<Record<number, Readonly<Record<string, number>>>>,
): Journee {
  const c = plan.contenu;
  const duree = plan.plan.duree_d ?? c?.duree_d ?? 0;
  const dansCycle = j >= 0 && j < duree;
  const p = c?.protocole ?? null;
  const prevu: Record<string, number | null> = {};
  if (c && j >= 0 && j <= duree) for (const k of Object.keys(c.unites ?? {})) prevu[k] = c.series[k]?.[j] ?? null;
  const rappel = !!p && j % Math.max(1, p.probiotique_j) === 0;
  const prelevements: Prelevement[] = dansCycle && p
    ? (p.cles[j] ?? []).map((cle) => {
        const m = p.mesures[cle];
        return cle === 'probiotique_g' && rappel ? { ...m, quand: p.quand_rappel, rappel: true } : m;
      })
    : [];
  // Seuils propres au bassin (morts selon le stock, MES selon la cible) : ils remplacent les généraux.
  const duBassin = c?.reperes ?? {};
  const { alertes, actions, chute } = alertesDuJour(saisi, { ...reperes, ...(duBassin as Record<string, Repere>) }, floc, j);
  return {
    j,
    date: dateDuJour(miseEnEau, j),
    duree_d: duree,
    hors_cycle: !dansCycle,
    plan: { id: plan.plan.id, statut: plan.plan.statut, message: plan.plan.message ?? null, version: plan.plan.version ?? null },
    consignes: c && dansCycle ? c.consignes[j] : null,
    prelevements,
    taches: dansCycle ? (c?.taches?.[j] ?? []) : [],
    o2_horaire: dansCycle ? (c?.o2_horaire?.[j] ?? []) : [],
    prevu,
    saisi: { ...saisi },
    alertes,
    actions_alerte: actions,
    rappels: !chute && dansCycle && rappel && p ? [p.rappel] : [],
    reperes: duBassin,
    messages: [],
  };
}

/** Plans gardés par bassin (un seul par bassin : le dernier prêt). */
export type DepotPlans = {
  lire(bassin: string): Promise<PlanGarde | null>;
  garder(g: PlanGarde): Promise<void>;
  vider(): Promise<void>;
};

/** Téléphone : table `plans` de journal.db (migration 2 de `journal.ts`). */
export function depotPlansSql(base: BaseSql): DepotPlans {
  return {
    async lire(bassin) {
      const r = await base.getFirstAsync<{ contenu: string; version: number; garde_le: number }>(
        'SELECT contenu, version, garde_le FROM plans WHERE bassin = ?', bassin);
      return r ? { bassin, version: r.version, garde_le: r.garde_le, plan: JSON.parse(r.contenu) as Plan } : null;
    },
    async garder(g) {
      await base.runAsync(
        'INSERT OR REPLACE INTO plans (bassin, version, contenu, garde_le) VALUES (?, ?, ?, ?)',
        g.bassin, g.version, JSON.stringify(g.plan), g.garde_le);
    },
    async vider() {
      await base.runAsync('DELETE FROM plans');
    },
  };
}

/** Web : une clé texte par bassin (préfixe), le web ne sert qu'à l'aperçu. */
export function depotPlansTexte(
  lire: (cle: string) => Promise<string | null>,
  ecrire: (cle: string, v: string) => Promise<void>,
  effacerTout: () => Promise<void>,
): DepotPlans {
  return {
    async lire(bassin) {
      const t = await lire(bassin);
      return t ? (JSON.parse(t) as PlanGarde) : null;
    },
    garder: (g) => ecrire(g.bassin, JSON.stringify(g)),
    vider: effacerTout,
  };
}
