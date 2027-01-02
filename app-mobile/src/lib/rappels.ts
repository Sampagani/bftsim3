/* K05–K07, J04, L06 : rappels du jour calculés depuis Ma journée et les réglages.
 * Rien de natif ici : la liste est planifiée par `src/notifications.ts`. Les identifiants sont stables
 * (type, jour, heure) : replanifier deux fois la même journée ne crée pas de doublon (K06).
 * Sans React : testé dans src/__tests__/rappels.test.ts. */
import { nombre } from './format';
import type { CreuxO2, MaJournee, Tache } from './maJournee';

export type TypeRappel = 'repas' | 'mesures' | 'probiotique' | 'bilan' | 'plus_tard' | 'aeration';
export const TYPES_RAPPEL: { cle: TypeRappel; titre: string; aide: string }[] = [
  { cle: 'repas', titre: 'Repas', aide: 'À l’heure de chaque repas du plan' },
  { cle: 'mesures', titre: 'Mesures du matin', aide: 'Oxygène, température, pH' },
  { cle: 'probiotique', titre: 'Probiotique', aide: 'Les jours de rappel du plan' },
  { cle: 'bilan', titre: 'Bilan du soir', aide: 'Morts, comportement, couleur de l’eau' },
  { cle: 'plus_tard', titre: 'Tâches reportées', aide: 'Quand vous choisissez « Plus tard »' },
  { cle: 'aeration', titre: 'Aération de nuit', aide: 'Le soir, si l’oxygène prévu avant l’aube est bas' },
];

export type Reglages = {
  actifs: Record<TypeRappel, boolean>;
  /** « HH:MM ». */
  heureMesures: string;
  heureProbiotique: string;
  heureBilan: string;
  /** Nuit silencieuse : aucun rappel entre ces heures (« 21:00 » → « 06:00 »). */
  nuit: { active: boolean; debut: string; fin: string };
};

export const REGLAGES_DEFAUT: Reglages = {
  actifs: { repas: true, mesures: true, probiotique: true, bilan: true, plus_tard: true, aeration: true },
  heureMesures: '07:00',
  heureProbiotique: '12:00',
  heureBilan: '18:30',
  nuit: { active: true, debut: '21:00', fin: '06:00' },
};

/** Réglages lus du stockage, complétés par les valeurs par défaut (un champ ajouté plus tard ne casse rien). */
export function lireReglages(texte: string | null): Reglages {
  try {
    const r = JSON.parse(texte ?? '{}') as Partial<Reglages>;
    return {
      ...REGLAGES_DEFAUT, ...r,
      actifs: { ...REGLAGES_DEFAUT.actifs, ...(r.actifs ?? {}) },
      nuit: { ...REGLAGES_DEFAUT.nuit, ...(r.nuit ?? {}) },
    };
  } catch {
    return REGLAGES_DEFAUT;
  }
}

export type Canal = 'rappels' | 'urgences';
export type Rappel = {
  /** Stable : `bftsim-<type>-<AAAA-MM-JJ>-<HHMM>`. */
  id: string;
  type: TypeRappel | 'urgence';
  quand: number;
  titre: string;
  corps: string;
  /** Écran ouvert au toucher (K08). */
  url: string;
  canal: Canal;
};

export const PREFIXE = 'bftsim-';

function minutes(hhmm: string): number {
  const [h, m] = hhmm.split(':').map(Number);
  return (h || 0) * 60 + (m || 0);
}

function aLHeure(jour: Date, hhmm: string): number {
  const d = new Date(jour);
  d.setHours(0, 0, 0, 0);
  return d.getTime() + minutes(hhmm) * 60_000;
}

function cleJour(t: number): string {
  const d = new Date(t);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function cleHeure(t: number): string {
  const d = new Date(t);
  return `${String(d.getHours()).padStart(2, '0')}${String(d.getMinutes()).padStart(2, '0')}`;
}

/** « HH:MM » d'un instant, en heure locale. */
export function hhmm(t: number): string {
  const h = cleHeure(t);
  return `${h.slice(0, 2)}:${h.slice(2)}`;
}

/** Dans la nuit silencieuse ? (la fenêtre peut passer minuit.) */
export function dansLaNuit(t: number, nuit: Reglages['nuit']): boolean {
  if (!nuit.active) return false;
  const d = new Date(t);
  const m = d.getHours() * 60 + d.getMinutes();
  const a = minutes(nuit.debut), b = minutes(nuit.fin);
  return a <= b ? m >= a && m < b : m >= a || m < b;
}

/** Un rappel tombé la nuit glisse à la fin de la nuit, s'il reste dans la même journée ; sinon il saute. */
function horsNuit(t: number, nuit: Reglages['nuit']): number | null {
  if (!dansLaNuit(t, nuit)) return t;
  const fin = aLHeure(new Date(t), nuit.fin);
  return fin > t && cleJour(fin) === cleJour(t) ? fin : null;
}

function liste(noms: string[]): string {
  return noms.length <= 1 ? noms.join('') : `${noms.slice(0, -1).join(', ')} et ${noms[noms.length - 1]}`;
}

function aFaire(t: Tache): boolean {
  return t.etat === 'a_faire';
}

const URL_JOURNEE = '/journee';

/**
 * Rappels encore à venir aujourd'hui (au moins une minute après `maintenant`), un par heure et par type :
 * deux bassins nourris à 08:00 donnent un seul rappel qui les cite tous les deux.
 */
export function rappelsDuJour(mj: Pick<MaJournee, 'taches' | 'urgences' | 'o2Nuit'>, reglages: Reglages, maintenant: Date): Rappel[] {
  const t0 = maintenant.getTime() + 60_000;
  const groupes = new Map<string, { type: TypeRappel; quand: number; taches: Tache[] }>();
  const ajouter = (type: TypeRappel, quand: number, t: Tache) => {
    if (!reglages.actifs[type]) return;
    const q = horsNuit(quand, reglages.nuit);
    if (q === null || q < t0 || cleJour(q) !== cleJour(maintenant.getTime())) return;
    const cle = `${type}-${q}`;
    const g = groupes.get(cle) ?? { type, quand: q, taches: [] };
    g.taches.push(t);
    groupes.set(cle, g);
  };

  for (const t of mj.taches) {
    if (t.etat === 'plus_tard' && t.suite?.jusqu_a) {
      ajouter('plus_tard', t.suite.jusqu_a, t);
      continue;
    }
    if (!aFaire(t)) continue;
    if (t.genre === 'repas' && t.heure) ajouter('repas', aLHeure(maintenant, t.heure), t);
    else if (t.id === 'mesures-matin') ajouter('mesures', aLHeure(maintenant, reglages.heureMesures), t);
    else if (t.id === 'apport-probiotique') ajouter('probiotique', aLHeure(maintenant, reglages.heureProbiotique), t);
    else if (t.id === 'releve-soir') ajouter('bilan', aLHeure(maintenant, reglages.heureBilan), t);
  }

  const out: Rappel[] = [];
  for (const g of groupes.values()) {
    const noms = liste([...new Set(g.taches.map((t) => t.nom))]);
    const un = g.taches.length === 1 ? g.taches[0] : null;
    const id = `${PREFIXE}${g.type}-${cleJour(g.quand)}-${cleHeure(g.quand)}`;
    // Un seul bassin : le toucher ouvre ce bassin (bilan : son écran de bilan) ; sinon Ma journée.
    const urlBassin = un ? `/bassin/${encodeURIComponent(un.bassin)}/mesurer?j=${un.jour}` : URL_JOURNEE;
    let titre = '', corps = '', url = URL_JOURNEE;
    switch (g.type) {
      case 'repas': {
        const qte = g.taches.map((t) => (t.quantite != null ? `${t.nom} : ${nombre(t.quantite, 2)} ${t.unite}` : t.nom));
        titre = `Repas de ${hhmm(g.quand)}`;
        corps = qte.join(' · ');
        break;
      }
      case 'mesures':
        titre = 'Mesures du matin';
        corps = `Oxygène, température et pH : ${noms}, avant le premier repas.`;
        url = urlBassin;
        break;
      case 'probiotique':
        titre = 'Donner le probiotique';
        corps = `${noms} : notez la quantité versée.`;
        break;
      case 'bilan':
        titre = 'Bilan du soir';
        corps = `${noms} : morts, comportement, couleur de l’eau.`;
        url = un ? `/bassin/${encodeURIComponent(un.bassin)}/bilan?j=${un.jour}` : URL_JOURNEE;
        break;
      case 'plus_tard':
        titre = un ? `À faire maintenant : ${un.titre}` : 'Tâches reportées';
        corps = un ? `${un.nom} · reportée tout à l’heure` : liste(g.taches.map((t) => `${t.titre} (${t.nom})`));
        break;
    }
    out.push({ id, type: g.type, quand: g.quand, titre, corps, url, canal: 'rappels' });
  }

  // R11 : creux d'O₂ prévu avant l'aube → un rappel le soir, juste avant la nuit silencieuse (sinon 21:00),
  // pour vérifier les aérateurs avant de dormir. Le plan d'aujourd'hui sert pour la nuit qui vient.
  const creux: CreuxO2[] = mj.o2Nuit ?? [];
  const soir = aLHeure(maintenant, reglages.nuit.active ? reglages.nuit.debut : '21:00') - 30 * 60_000;
  if (reglages.actifs.aeration && creux.length && soir >= t0 && cleJour(soir) === cleJour(maintenant.getTime())) {
    const pire = creux.reduce((a, b) => (b.valeur < a.valeur ? b : a));
    out.push({
      id: `${PREFIXE}aeration-${cleJour(soir)}-${cleHeure(soir)}`, type: 'aeration', quand: soir,
      titre: 'Aération de nuit',
      corps: creux.map((c) => `${c.nom} : ${nombre(c.valeur, 1)} mg/L vers ${String(c.heure).padStart(2, '0')} h`).join(' · ') +
        '. Vérifiez les aérateurs et le courant avant de dormir.',
      url: creux.length === 1 ? `/bassin/${encodeURIComponent(pire.bassin)}` : URL_JOURNEE, canal: 'rappels',
    });
  }

  // Urgences du serveur (oxygène bas…) : tout de suite, canal « Urgences » (K09). Une même urgence sonne une
  // fois par jour et par bassin ; une urgence différente (l'oxygène après les morts) sonne aussi.
  for (const u of mj.urgences) {
    out.push({
      id: `${PREFIXE}urgence-${cleJour(maintenant.getTime())}-${u.bassin}-${code(u.texte)}`,
      type: 'urgence', quand: maintenant.getTime(), titre: `Urgence · ${u.nom}`, corps: u.texte,
      url: `/bassin/${encodeURIComponent(u.bassin)}`, canal: 'urgences',
    });
  }
  return out.sort((a, b) => a.quand - b.quand || a.id.localeCompare(b.id));
}

/** Jours suivants dont les rappels sont planifiés d'avance : ils sonnent même si l'app n'est pas ouverte. */
export const JOURS_D_AVANCE = 3;
/** iOS ne garde que 64 notifications planifiées par application : on laisse un peu de marge. */
export const RAPPELS_MAX = 60;

/** Rappels d'aujourd'hui, puis ceux des jours suivants (`prochains[0]` = demain), les plus proches d'abord. */
export function rappelsAVenir(
  aujourdhui: Parameters<typeof rappelsDuJour>[0],
  prochains: readonly Pick<MaJournee, 'taches' | 'o2Nuit'>[],
  reglages: Reglages,
  maintenant: Date,
): Rappel[] {
  const out = rappelsDuJour(aujourdhui, reglages, maintenant);
  prochains.slice(0, JOURS_D_AVANCE).forEach((mj, i) => {
    const jour = new Date(maintenant.getFullYear(), maintenant.getMonth(), maintenant.getDate() + i + 1);
    out.push(...rappelsDuJour({ ...mj, urgences: [] }, reglages, jour));
  });
  return out.slice(0, RAPPELS_MAX);
}

/** Petite empreinte d'un texte, pour distinguer deux urgences du même bassin le même jour. */
function code(t: string): string {
  let h = 0;
  for (let i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) >>> 0;
  return h.toString(36);
}

/** Empreinte d'un rappel (heure et texte), gardée dans la notification pour savoir s'il a changé. */
export function empreinte(r: Rappel): string {
  return `${r.quand}|${r.titre}|${r.corps}|${r.url}`;
}

/** K06 : ce qu'il faut annuler et planifier pour passer des rappels déjà planifiés (`id`, `empreinte`) à
 * la nouvelle liste. Un rappel inchangé reste tel quel. Une urgence déjà montrée aujourd'hui (`dejaVues`)
 * ne revient pas. */
export function difference(planifies: { id: string; empreinte: string | null }[], voulus: Rappel[], dejaVues: ReadonlySet<string>): { annuler: string[]; planifier: Rappel[] } {
  const avant = new Map(planifies.filter((p) => p.id.startsWith(PREFIXE)).map((p) => [p.id, p.empreinte]));
  const gardes = voulus.filter((r) => !(r.type === 'urgence' && dejaVues.has(r.id)));
  const ids = new Set(gardes.map((r) => r.id));
  const planifier = gardes.filter((r) => avant.get(r.id) !== empreinte(r));
  return {
    // Un rappel modifié est annulé puis replanifié sous le même identifiant.
    annuler: [...avant.keys()].filter((id) => !ids.has(id) || planifier.some((r) => r.id === id)),
    planifier,
  };
}

/** « 7:5 », « 07h05 », « 7.05 » → « 07:05 » ; null si ce n'est pas une heure. */
export function heureSaisie(t: string): string | null {
  const m = /^\s*(\d{1,2})\s*[:hH.]\s*(\d{1,2})?\s*$/.exec(t) ?? /^\s*(\d{1,2})\s*$/.exec(t);
  if (!m) return null;
  const h = Number(m[1]), mi = Number(m[2] ?? 0);
  if (h > 23 || mi > 59) return null;
  return `${String(h).padStart(2, '0')}:${String(mi).padStart(2, '0')}`;
}
