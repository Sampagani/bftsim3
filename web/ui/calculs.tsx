'use client';

import Link from 'next/link';
import { useCallback, useEffect, useRef, useState } from 'react';

import { annulerCalcul, lireCalculs, type Calcul } from '@/lib/api';
import { heure } from '@/lib/format';
import { useSession } from './cadre';
import { NouveauCalcul } from './nouveau-calcul';

const actif = (c: Calcul) => c.statut === 'en_attente' || c.statut === 'en_cours';

export function Calculs() {
  const { vers, expliquer } = useSession();
  const [calculs, setCalculs] = useState<Calcul[] | null>(null);
  const [erreur, setErreur] = useState('');
  const minuterie = useRef<ReturnType<typeof setTimeout>>(undefined);
  const tour = useRef(0);

  /** Relit la liste ; recommence toutes les 3 s tant qu'un calcul avance et que la page est visible. */
  const suivre = useCallback(async () => {
    clearTimeout(minuterie.current);
    const ici = ++tour.current;
    let encore = true;
    try {
      const liste = await lireCalculs();
      if (ici !== tour.current) return;
      setCalculs(liste);
      setErreur('');
      encore = liste.some(actif);
    } catch (e) {
      if (ici !== tour.current) return;
      const m = expliquer(e);
      if (m === null) return;
      setErreur(m);
    }
    if (encore && !document.hidden) minuterie.current = setTimeout(() => void suivre(), 3000);
  }, [expliquer]);

  useEffect(() => {
    void suivre();
    const retour = () => { if (!document.hidden) void suivre(); };
    document.addEventListener('visibilitychange', retour);
    return () => {
      document.removeEventListener('visibilitychange', retour);
      clearTimeout(minuterie.current);
      tour.current++;
    };
  }, [suivre]);

  return (
    <main className="page lancer">
      <NouveauCalcul lance={() => void suivre()} />
      <section className="vue" aria-labelledby="t-suivi">
        <h2 id="t-suivi" className="titre-page">Calculs lancés</h2>
        {erreur && (
          <div className="carte vigilance" role="alert">
            <p><span aria-hidden="true" className="ocre">▲</span> {erreur}</p>
            <button className="btn secondaire" onClick={() => void suivre()}>Réessayer</button>
          </div>
        )}
        {!calculs && !erreur && <p className="discret" aria-busy="true">Lecture des calculs…</p>}
        {calculs?.length === 0 && (
          <div className="carte info">
            <h3>Aucun calcul pour l’instant</h3>
            <p>Choisissez un scénario et lancez-le : son avancement s’affichera ici.</p>
          </div>
        )}
        {calculs && calculs.length > 0 && (
          <ul className="carte liste">
            {calculs.map((c) => <LigneCalcul key={c.id} c={c} vers={vers} change={() => void suivre()} />)}
          </ul>
        )}
      </section>
    </main>
  );
}

const PUCES: Record<Calcul['statut'], [string, string, string]> = {
  en_attente: ['neutre', '•', 'En attente'],
  en_cours: ['neutre', '•', 'En cours'],
  termine: ['stable', '✓', 'Terminé'],
  echec: ['vigilance', '▲', 'Échec'],
  annule: ['neutre', '–', 'Annulé'],
};

function LigneCalcul({ c, vers, change }: { c: Calcul; vers: (x: string) => string; change: () => void }) {
  const { moi, expliquer } = useSession();
  const [sur, setSur] = useState(false);
  const [envoi, setEnvoi] = useState(false);
  const [erreur, setErreur] = useState('');
  const [genre, signe, mot] = PUCES[c.statut];
  const pct = Math.round(c.progression * 100);
  const attendLongtemps = c.statut === 'en_attente' && Date.now() - Date.parse(c.cree_le) > 60_000;

  async function annuler() {
    setEnvoi(true);
    setErreur('');
    try {
      await annulerCalcul(c.id);
      setSur(false);
      change();
    } catch (e) {
      setErreur(expliquer(e) ?? '');
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <li className="calcul">
      <div className="tete">
        <b>{c.titre}</b>
        <span className={`puce ${genre}`}><span aria-hidden="true">{signe}</span> {mot}</span>
      </div>
      <span className="repere">n° {c.id} · {heure(c.cree_le)}{c.auteur !== moi.email && moi.role === 'admin' ? ` · ${c.auteur}` : ''}</span>

      {c.statut === 'en_cours' && (
        <>
          <div className="barre" role="progressbar" aria-label={c.titre} aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}><span style={{ width: `${pct}%` }} /></div>
          <p className="discret">{c.message || 'Démarrage'} · {pct} %</p>
        </>
      )}
      {c.statut === 'en_attente' && (
        <p className="discret">{attendLongtemps ? 'Il attend son tour, ou le serveur de calcul n’est pas démarré.' : 'Il partira dès qu’une place se libère.'}</p>
      )}
      {c.statut === 'echec' && <p className="discret">{c.message.replace(/^\w+(Error|Exception): /, '') || 'Le calcul s’est arrêté.'}</p>}
      {c.trace && <details><summary>Détail technique</summary><pre tabIndex={0}>{c.trace}</pre></details>}
      {erreur && <p role="alert">{erreur}</p>}

      {c.resultat_id != null && <Link className="btn secondaire" href={vers(`/?ouvrir=${c.resultat_id}`)}>Ouvrir le résultat</Link>}
      {actif(c) && (sur ? (
        <div className="rangee">
          <button className="btn secondaire" disabled={envoi} onClick={() => setSur(false)}>Le laisser finir</button>
          <button className="btn secondaire" disabled={envoi} onClick={() => void annuler()}>Oui, annuler</button>
        </div>
      ) : <button className="btn tertiaire" aria-label={`Annuler ${c.titre}, n° ${c.id}`} onClick={() => setSur(true)}>Annuler</button>)}
    </li>
  );
}
