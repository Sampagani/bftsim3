/* N02 : validation d'une mission lue en JSON. Une mission invalide est refusée avec ses erreurs. */
import { VARIABLES, type Mission, type Variable } from './moteur';

const estTexte = (x: unknown): x is string => typeof x === 'string' && x.trim().length > 0;
const obj = (x: unknown): x is Record<string, unknown> => !!x && typeof x === 'object' && !Array.isArray(x);

export function validerMission(x: unknown): { mission: Mission | null; erreurs: string[] } {
  const err: string[] = [];
  if (!obj(x)) return { mission: null, erreurs: ['la mission n’est pas un objet'] };
  for (const k of ['id', 'titre', 'resume']) if (!estTexte(x[k])) err.push(`${k} manquant`);
  if (typeof x.numero !== 'number') err.push('numero manquant');
  if (!obj(x.depart) || typeof x.depart.heure !== 'number') err.push('depart.heure manquant');
  else for (const k of Object.keys(x.depart)) if (k !== 'heure' && !(k in VARIABLES)) err.push(`variable inconnue au départ : ${k}`);
  const etapes = Array.isArray(x.etapes) ? x.etapes : [];
  if (etapes.length === 0) err.push('aucune étape');
  const ids = new Set<string>();
  for (const e of etapes) if (obj(e) && estTexte(e.id)) { if (ids.has(e.id)) err.push(`étape en double : ${e.id}`); ids.add(e.id); }
  etapes.forEach((e: unknown, i: number) => {
    const ou = `étape ${i + 1}`;
    if (!obj(e) || !estTexte(e.id) || !estTexte(e.texte)) { err.push(`${ou} : id ou texte manquant`); return; }
    if (!Array.isArray(e.montrer) || e.montrer.some((v) => !(String(v) in VARIABLES))) err.push(`${ou} : variables à montrer inconnues`);
    const choix = Array.isArray(e.choix) ? e.choix : [];
    if (choix.length < 2) err.push(`${ou} : au moins deux choix`);
    const idsChoix = new Set<string>();
    for (const c of choix) {
      if (!obj(c) || !estTexte(c.id) || !estTexte(c.texte) || !estTexte(c.retour)) { err.push(`${ou} : choix incomplet`); continue; }
      if (idsChoix.has(c.id)) err.push(`${ou} : choix en double ${c.id}`);
      idsChoix.add(c.id);
      if (![0, 1, 2].includes(c.points as number)) err.push(`${ou} : points de ${c.id} hors de 0, 1, 2`);
      if (c.suivante !== undefined && c.suivante !== 'fin' && !ids.has(String(c.suivante))) err.push(`${ou} : suivante inconnue ${String(c.suivante)}`);
      if (c.effets !== undefined && (!obj(c.effets) || Object.keys(c.effets).some((k) => !(k in VARIABLES) || typeof (c.effets as Record<string, unknown>)[k] !== 'number'))) err.push(`${ou} : effets invalides pour ${c.id}`);
    }
    if (!estTexte(e.pilote) || !idsChoix.has(e.pilote)) err.push(`${ou} : choix du pilote absent`);
    else if ((choix.find((c) => obj(c) && c.id === e.pilote) as { points?: number } | undefined)?.points !== 2) err.push(`${ou} : le choix du pilote doit valoir 2 points`);
  });
  const d = x.debrief;
  if (!obj(d) || !estTexte(d.quoi) || !estTexte(d.pourquoi) || !Array.isArray(d.bonnes_pratiques) || d.bonnes_pratiques.length === 0) err.push('débrief incomplet');
  const quiz = Array.isArray(x.quiz) ? x.quiz : [];
  if (quiz.length !== 5) err.push('le quiz doit avoir 5 questions');
  quiz.forEach((q: unknown, i: number) => {
    if (!obj(q) || !estTexte(q.question) || !estTexte(q.explication) || !Array.isArray(q.reponses) || q.reponses.length < 2 || !q.reponses.every(estTexte)) err.push(`question ${i + 1} incomplète`);
    else if (typeof q.bonne !== 'number' || q.bonne < 0 || q.bonne >= q.reponses.length) err.push(`question ${i + 1} : bonne réponse hors liste`);
  });
  if (typeof x.relu !== 'boolean') err.push('relu manquant');
  return err.length ? { mission: null, erreurs: err } : { mission: x as unknown as Mission, erreurs: [] };
}

export type { Variable };
