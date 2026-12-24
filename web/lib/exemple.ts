/* Données INVENTÉES pour voir l'écran sans serveur (/?exemple, en développement seulement).
 * Aucun chiffre ne vient du modèle. */
import type { Calcul, Comparaison, Moi, Prix, Resume } from './api';

type Cas = Resume & { pousse: number; o2: number; no2: number; tss: number; densite: number };

const base = { note: '', auteur: 'exemple', monnaie: 'DZD', modele_actuel: true, duree_d: 120 };
const CAS: Cas[] = [
  { ...base, id: 14, nom: 'Densité basse · 120 j', cree_le: '2026-12-23T09:12:00Z', pousse: 1.12, o2: 5.6, no2: 0.8, tss: 380, densite: 4000 },
  { ...base, id: 13, nom: 'Densité moyenne · 120 j', cree_le: '2026-12-23T08:40:00Z', pousse: 1, o2: 5, no2: 1.4, tss: 450, densite: 6000 },
  { ...base, id: 12, nom: 'Densité haute · 120 j', cree_le: '2026-12-22T17:05:00Z', pousse: 0.86, o2: 4.1, no2: 2.6, tss: 540, densite: 8000 },
  { ...base, id: 11, nom: 'Haute + aération forte · 120 j', cree_le: '2026-12-22T16:20:00Z', pousse: 0.95, o2: 5.3, no2: 2, tss: 520, densite: 8000 },
  { ...base, id: 7, nom: 'Premier essai · 90 j', cree_le: '2026-12-12T10:00:00Z', pousse: 0.9, o2: 4.8, no2: 1.9, tss: 470, densite: 6000, duree_d: 90, modele_actuel: false },
];

const COURBES: Record<string, [string, (c: Cas, j: number) => number]> = {
  w: ['Poids moyen (g)', (c, j) => 15 + 385 * c.pousse * (1 / (1 + Math.exp(-(j - 70) / 22)) - 0.04)],
  biomass: ['Biomasse (kg)', (c, j) => (c.densite * (15 + 385 * c.pousse / (1 + Math.exp(-(j - 70) / 22)))) / 1100],
  o2: ['O₂ (mg/L)', (c, j) => c.o2 + 1.2 * Math.exp(-j / 40) + 0.12 * Math.sin(j / 4)],
  no2: ['Nitrite (mg N/L)', (c, j) => 0.15 + c.no2 * Math.exp(-(((j - 24) / 11) ** 2)) + 0.05 * Math.sin(j / 5)],
  tss: ['MES (mg/L)', (c, j) => Math.min(c.tss, 80 + j * 9 * c.pousse) - ((j % 6) * c.tss) / 45],
};

function comparaison(q: URLSearchParams): Comparaison {
  const cas = (q.get('ids') ?? '').split(',').flatMap((i) => CAS.filter((c) => c.id === Number(i)));
  const fin = (c: Cas) => COURBES.w[1](c, c.duree_d);
  const lignes: [string, string, string, number, 1 | -1 | 0, (c: Cas) => number][] = [
    ['w_final', 'Poids final', 'g', 0, 1, fin],
    ['biomasse', 'Biomasse finale', 'kg', 0, 1, (c) => (fin(c) * c.densite * 0.93) / 1000],
    ['fcr', 'FCR ingéré', '', 3, -1, (c) => 1.52 / c.pousse ** 0.6],
    ['survie', 'Survie', '%', 1, 1, (c) => 88 + 6 * c.pousse],
    ['marge', 'Marge', 'DZD', 0, 1, (c) => fin(c) * c.densite * 0.12 - c.densite * 28],
    ['cout_kg', 'Coût par kg de poisson', 'DZD/kg', 2, -1, (c) => 395 / c.pousse],
    ['o2_min', 'O₂ minimum', 'mg/L', 2, 1, (c) => c.o2 - 0.9],
    ['no2_max', 'Nitrite maximum', 'mg N/L', 2, -1, (c) => c.no2 + 0.2],
    ['eau', 'Eau renouvelée et purgée', 'm³', 1, -1, (c) => c.tss / 11],
  ];
  return {
    resultats: cas,
    monnaie: 'DZD',
    indicateurs: lignes.map(([cle, libelle, unite, chiffres, sens, f]) => {
      const v = cas.map(f);
      const m = sens > 0 ? Math.max(...v) : Math.min(...v);
      return {
        cle, libelle, unite, chiffres, valeurs: v,
        ecarts_pct: v.map((x, i) => (i ? (100 * (x - v[0])) / Math.abs(v[0]) : null)),
        meilleur: sens && cas.length > 1 ? cas[v.indexOf(m)].id : null,
      };
    }),
    entrees: cas.length < 2 ? [] : [
      { libelle: 'Nombre de poissons', valeurs: cas.map((c) => c.densite.toLocaleString('fr-FR')) },
      { libelle: 'Puissance d’aération, kLa à 20 °C (1/h)', valeurs: cas.map((c) => (c.id === 11 ? '9' : '6')) },
    ],
    courbes_disponibles: Object.fromEntries(Object.entries(COURBES).map(([k, [l]]) => [k, l])),
    courbes: (q.get('courbes') ?? '').split(',').filter((k) => k in COURBES).map((k) => ({
      cle: k,
      libelle: COURBES[k][0],
      traces: cas.map((c) => {
        const t = Array.from({ length: c.duree_d }, (_, j) => j + 0.5);
        return { id: c.id, t, y: t.map((j) => COURBES[k][1](c, j)) };
      }),
    })),
  };
}

const PRIX: Prix = {
  monnaie: 'DZD',
  prix: [
    { libelle: 'Poisson vendu', prix: 650, unite: '/kg', exemple: false },
    { libelle: 'Aliment', prix: 180, unite: '/kg', exemple: false },
    { libelle: 'Mélasse', prix: 45, unite: '/kg', exemple: true },
    { libelle: 'Électricité', prix: 5.5, unite: '/kWh', exemple: false },
    { libelle: 'Alevin', prix: 12, unite: '/pièce', exemple: true },
  ],
  tranches: [
    { tranche: 'jusqu’à 30 g', aliment: 'Aliment démarrage', prix_kg: 240, exemple: false },
    { tranche: 'jusqu’à la fin', aliment: 'Aliment croissance', prix_kg: 180, exemple: false },
  ],
  exemples: ['Mélasse', 'Alevin'],
};

const ilYA = (min: number) => new Date(Date.now() - min * 60_000).toISOString();
const calcul = (id: number, titre: string, statut: Calcul['statut'], min: number, plus: Partial<Calcul> = {}): Calcul =>
  ({ id, titre, statut, progression: 0, message: '', auteur: 'exemple', cree_le: ilYA(min), ...plus });
let calculs: Calcul[] = [
  calcul(31, 'Densité haute · 120 j', 'en_attente', 0.2),
  calcul(30, 'Densité moyenne · 120 j', 'en_cours', 2, { progression: 0.35, message: 'Simulation du cycle' }),
  calcul(29, 'Densité basse · 120 j', 'termine', 95, { progression: 1, resultat_id: 14 }),
  calcul(28, 'Essai sans aération · 120 j', 'echec', 140, { message: 'RuntimeError: simulation interrompue (valeurs non finies)' }),
];

/** Fait avancer les calculs inventés à chaque lecture. */
function avancer(): Calcul[] {
  calculs = calculs.map((c) => {
    if (c.statut !== 'en_cours') return c;
    const progression = c.progression + 0.05;
    return progression < 1 ? { ...c, progression } : { ...c, progression: 1, statut: 'termine', resultat_id: 13 };
  });
  return calculs;
}

export function reponseExemple(chemin: string, envoi?: { methode: string; corps?: unknown }): unknown {
  const [route, q] = chemin.split('?');
  if (envoi?.methode === 'POST') {
    const { scenario } = envoi.corps as { scenario: string };
    const nouveau = calcul(Math.max(...calculs.map((c) => c.id)) + 1, `${scenario} · 120 j`, 'en_cours', 0, { message: 'Simulation du cycle' });
    calculs = [nouveau, ...calculs];
    return { calcul: nouveau };
  }
  if (envoi?.methode === 'DELETE') {
    const id = Number(route.split('/').pop());
    calculs = calculs.map((c) => (c.id === id ? { ...c, statut: 'annule' } : c));
    return calculs.find((c) => c.id === id);
  }
  if (route === '/scenarios') return [{ nom: 'Défaut', description: '' }, ...['Densité basse', 'Densité moyenne', 'Densité haute'].map((nom) => ({ nom, description: 'Scénario inventé pour l’exemple.' }))];
  if (route === '/fiches') return [{ id: 1, resume: 'Bassin pilote v1 (validée) · Bassin 1', statut: 'valide' }];
  if (route.endsWith('/prix')) return PRIX;
  if (route === '/calculs') return avancer();
  if (route === '/moi') return { email: 'exemple', nom: 'Exemple', role: 'chercheur', droits: ['simuler'] } satisfies Moi;
  if (route === '/resultats') return CAS;
  return comparaison(new URLSearchParams(q));
}
