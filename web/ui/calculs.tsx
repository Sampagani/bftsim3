'use client';

import Link from 'next/link';
import { useCallback, useEffect, useRef, useState } from 'react';

import {
  annulerCalcul, lancer, lireCalculs, lireFiches, lirePrix, lireScenarios, type Calcul, type Fiche, type Prix, type Scenario,
} from '@/lib/api';
import { heure, prix as montant } from '@/lib/format';
import { useSession } from './cadre';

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
    <main className="page">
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

function NouveauCalcul({ lance }: { lance: () => void }) {
  const { vers, expliquer } = useSession();
  const [scenarios, setScenarios] = useState<Scenario[] | null>(null);
  const [fiches, setFiches] = useState<Fiche[]>([]);
  const [nom, setNom] = useState('');
  const [fiche, setFiche] = useState('');
  const [prix, setPrix] = useState<Prix | null>(null);
  const [essai, setEssai] = useState(0);
  const [envoi, setEnvoi] = useState(false);
  const [erreur, setErreur] = useState('');
  const [fait, setFait] = useState<{ resultat: number | null } | null>(null);

  useEffect(() => {
    const ici = new AbortController();
    setErreur('');
    Promise.all([lireScenarios(ici.signal), lireFiches(ici.signal)])
      .then(([s, f]) => { setScenarios(s); setFiches(f); })
      .catch((e) => { if (!ici.signal.aborted) setErreur(expliquer(e) ?? ''); });
    return () => ici.abort();
  }, [expliquer, essai]);

  // Les prix sont relus à chaque choix : on ne lance que ce qu'on vient de voir.
  useEffect(() => {
    setPrix(null);
    if (!nom) return;
    const ici = new AbortController();
    setErreur('');
    lirePrix(nom, ici.signal)
      .then(setPrix)
      .catch((e) => { if (!ici.signal.aborted) setErreur(expliquer(e) ?? ''); });
    return () => ici.abort();
  }, [nom, expliquer, essai]);

  async function partir() {
    setEnvoi(true);
    setErreur('');
    setFait(null);
    try {
      const r = await lancer(nom, fiche ? Number(fiche) : null);
      setFait({ resultat: r.resultat_id ?? null });
      lance();
    } catch (e) {
      setErreur(expliquer(e) ?? '');
    } finally {
      setEnvoi(false);
    }
  }

  const choisi = scenarios?.find((s) => s.nom === nom);
  return (
    <section className="choix libre" aria-labelledby="t-nouveau">
      <h1 id="t-nouveau">Nouveau calcul</h1>
      <p className="discret">Un scénario enregistré se lance tel quel. Pour changer ses réglages, passez par le tableau de bord Streamlit.</p>

      <div className="champ">
        <label htmlFor="scenario">Scénario</label>
        <div><select id="scenario" value={nom} disabled={!scenarios || envoi} onChange={(e) => { setNom(e.target.value); setFait(null); }}>
          <option value="">{scenarios ? 'Choisir un scénario' : 'Chargement…'}</option>
          {scenarios?.map((s) => <option key={s.nom}>{s.nom}</option>)}
        </select></div>
        {choisi?.description && <p className="discret">{choisi.description}</p>}
      </div>
      {fiches.length > 0 && (
        <div className="champ">
          <label htmlFor="fiche">Fiche de calage <small>· facultatif</small></label>
          <div><select id="fiche" value={fiche} disabled={envoi} onChange={(e) => { setFiche(e.target.value); setFait(null); }}>
            <option value="">Aucune : valeurs du scénario</option>
            {fiches.map((f) => <option key={f.id} value={f.id}>{f.resume}</option>)}
          </select></div>
        </div>
      )}

      {nom && !prix && !erreur && <p className="discret" aria-busy="true">Lecture des prix…</p>}
      {prix && <VerifierPrix prix={prix} />}

      {erreur && (
        <div className="carte vigilance" role="alert">
          <p><span aria-hidden="true" className="ocre">▲</span> {erreur}</p>
          {(!scenarios || (nom && !prix)) && <button className="btn secondaire" onClick={() => setEssai((n) => n + 1)}>Réessayer</button>}
        </div>
      )}
      {prix && (
        <button className="btn principal" disabled={envoi} onClick={() => void partir()}>
          {envoi ? 'Envoi…' : 'Lancer avec ces prix'}
        </button>
      )}
      <div role="status">
        {fait && (fait.resultat === null
          ? <p className="toast">✓ Calcul lancé. Vous pouvez quitter la page, il continue.</p>
          : <p className="toast">✓ Déjà calculé avec ces réglages. <Link href={vers(`/?ouvrir=${fait.resultat}`)}>Ouvrir le résultat</Link></p>)}
      </div>
    </section>
  );
}

function VerifierPrix({ prix }: { prix: Prix }) {
  const origine = (exemple: boolean) => exemple && <small className="exemple"><span aria-hidden="true" className="ocre">▲</span> exemple</small>;
  return (
    <section className="carte" aria-labelledby="t-prix">
      <h2 id="t-prix" className="titre-lg">Vérifiez les prix</h2>
      <p className="discret">Monnaie : {prix.monnaie || 'non choisie, les montants seront sans unité'}</p>
      {prix.exemples.length > 0 && (
        <p className="note"><span aria-hidden="true" className="ocre">▲</span> Certains prix sont des exemples, jamais vérifiés pour votre compte. Comparez-les à vos factures : en lançant, vous les gardez comme les vôtres.</p>
      )}
      <table>
        <thead className="cache"><tr><th scope="col">Intrant</th><th scope="col">Prix</th></tr></thead>
        <tbody>
          {prix.prix.map((p) => (
            <tr key={p.libelle}><th scope="row">{p.libelle}<span className="unite"> {p.unite}</span></th><td>{montant(p.prix)}{origine(p.exemple)}</td></tr>
          ))}
          {prix.tranches.length > 0 && <tr className="groupe"><th scope="rowgroup" colSpan={2}>Aliment par poids de poisson, prix par kg</th></tr>}
          {prix.tranches.map((t) => (
            <tr key={`${t.tranche} ${t.aliment}`} className="tranche"><th scope="row">{t.aliment}<span className="unite"> {t.tranche}</span></th><td>{montant(t.prix_kg)}{origine(t.exemple)}</td></tr>
          ))}
        </tbody>
      </table>
      <p className="discret">Un prix à corriger ? Changez-le dans le tableau de bord Streamlit (Prix et monnaie, Mes aliments), puis revenez ici.</p>
    </section>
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
