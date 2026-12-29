'use client';

import { useCallback, useEffect, useRef, useState } from 'react';

import { comparer, lireResultats, type Comparaison, type Resume } from '@/lib/api';
import { date } from '@/lib/format';
import { useSession } from './cadre';
import { VueComparaison } from './comparaison';
import { Icone } from './icones';

export const LETTRES = ['A', 'B', 'C', 'D'] as const;
/** Quatre places fixes : une lettre et sa couleur ne changent pas quand on décoche un autre résultat. */
export type Places = (number | null)[];
type Demande = { places: Places; courbes: string[]; journalier: boolean };

const COURBES = ['w', 'o2', 'no2', 'tss'];
const choisis = (p: Places) => p.filter((x): x is number => x !== null);

export function Resultats() {
  const { moi, expliquer } = useSession();
  const [liste, setListe] = useState<Resume[] | null>(null);
  const [erreurListe, setErreurListe] = useState('');
  const [cherche, setCherche] = useState('');
  const [places, setPlaces] = useState<Places>([null, null, null, null]);
  const [vue, setVue] = useState<{ demande: Demande; data: Comparaison } | null>(null);
  const [charge, setCharge] = useState(false);
  const [erreurVue, setErreurVue] = useState('');
  const enCours = useRef<AbortController | null>(null);
  const zone = useRef<HTMLElement>(null);

  const chargerListe = useCallback(async () => {
    setErreurListe('');
    try {
      setListe(await lireResultats());
    } catch (e) {
      setErreurListe(expliquer(e) ?? '');
    }
  }, [expliquer]);

  const afficher = useCallback(async (demande: Demande, montrer = false) => {
    enCours.current?.abort();
    const ici = new AbortController();
    enCours.current = ici;
    setCharge(true);
    setErreurVue('');
    try {
      const data = await comparer(choisis(demande.places), demande.courbes, demande.journalier, ici.signal);
      if (ici.signal.aborted) return;
      setVue({ demande, data });
      // Sur téléphone, le résultat est sous la liste.
      if (montrer && window.matchMedia('(max-width: 959px)').matches) {
        requestAnimationFrame(() => zone.current?.scrollIntoView({ block: 'start' }));
      }
    } catch (e) {
      if (ici.signal.aborted) return;
      setErreurVue(expliquer(e) ?? '');
    } finally {
      if (enCours.current === ici) setCharge(false);
    }
  }, [expliquer]);

  useEffect(() => {
    void chargerListe();
    // Lien « Ouvrir le résultat » de l'écran Calculs.
    const id = Number(new URLSearchParams(window.location.search).get('ouvrir'));
    if (Number.isInteger(id) && id > 0) {
      const p: Places = [id, null, null, null];
      setPlaces(p);
      void afficher({ places: p, courbes: COURBES, journalier: true }, true);
    }
    return () => enCours.current?.abort();
  }, [chargerListe, afficher]);

  function basculer(id: number) {
    setPlaces((p) => {
      const ou = p.indexOf(id);
      const place = ou >= 0 ? ou : p.indexOf(null);
      return place < 0 ? p : p.map((x, i) => (i === place ? (ou >= 0 ? null : id) : x));
    });
  }

  const n = choisis(places).length;
  const dejaVu = vue !== null && String(vue.demande.places) === String(places);
  const mots = cherche.trim().toLocaleLowerCase('fr');
  const visibles = liste?.filter((r) => !mots || `${r.nom} ${r.id} ${r.note}`.toLocaleLowerCase('fr').includes(mots) || places.includes(r.id));

  return (
    <main className="page">
      <section className="choix" aria-labelledby="t-resultats">
        <h1 id="t-resultats">Résultats</h1>
        <p className="discret">Cochez un résultat pour l’ouvrir, ou jusqu’à quatre pour les comparer.</p>

        {erreurListe && (
          <div className="carte vigilance" role="alert">
            <p><span aria-hidden="true" className="ocre">▲</span> {erreurListe}</p>
            <button className="btn secondaire" onClick={() => void chargerListe()}>Réessayer</button>
          </div>
        )}
        {!liste && !erreurListe && <p className="discret" aria-busy="true">Chargement des résultats…</p>}
        {liste?.length === 0 && (
          <div className="carte info">
            <h2 className="titre-lg avec-icone"><Icone nom="info" />Aucun résultat enregistré</h2>
            <p>Lancez un scénario dans l’écran Calculs : son résultat apparaîtra ici.</p>
          </div>
        )}

        {liste && liste.length > 0 && (
          <>
            {liste.length > 6 && (
              <div className="recherche-boite">
                <Icone nom="recherche" />
                <input className="recherche" type="search" placeholder="Chercher un résultat" aria-label="Chercher un résultat"
                  value={cherche} onChange={(e) => setCherche(e.target.value)} />
              </div>
            )}
            <ul className="carte liste">
              {visibles?.map((r) => {
                const place = places.indexOf(r.id);
                return (
                  <li key={r.id}>
                    <label className={place < 0 && n === 4 ? 'ligne plein' : 'ligne'}>
                      <input type="checkbox" checked={place >= 0} disabled={place < 0 && n === 4} onChange={() => basculer(r.id)} />
                      <span className={place >= 0 ? `lettre s${place}` : 'lettre'} aria-hidden="true">{place >= 0 ? LETTRES[place] : ''}</span>
                      <span className="texte">
                        <b>{r.nom}</b>
                        <span className="repere">n° {r.id} · {date(r.cree_le)}{r.auteur !== moi.email && moi.role === 'admin' ? ` · ${r.auteur}` : ''}</span>
                        {!r.modele_actuel && <span className="puce vigilance"><span aria-hidden="true" className="ocre">▲</span> Ancien modèle</span>}
                      </span>
                    </label>
                  </li>
                );
              })}
              {visibles?.length === 0 && <li className="discret vide">Aucun résultat ne porte ce nom.</li>}
            </ul>
            <div className="action">
              <button className="btn principal" disabled={n === 0 || charge || dejaVu}
                onClick={() => void afficher({ places, courbes: vue?.demande.courbes ?? COURBES, journalier: vue?.demande.journalier ?? true }, true)}>
                {n > 1 ? `Comparer ${n} résultats` : 'Ouvrir le résultat'}
              </button>
              {n === 4 && <p className="discret">Quatre au maximum : décochez-en un pour changer.</p>}
            </div>
          </>
        )}
      </section>

      <section className="vue" ref={zone} aria-live="polite" aria-busy={charge}>
        {erreurVue && (
          <div className="carte vigilance" role="alert">
            <p><span aria-hidden="true" className="ocre">▲</span> {erreurVue}</p>
          </div>
        )}
        {vue ? (
          <div className={charge ? 'attend' : undefined}>
            <VueComparaison data={vue.data} places={vue.demande.places} courbes={vue.demande.courbes} journalier={vue.demande.journalier}
              changer={(c) => void afficher({ ...vue.demande, ...c })} />
          </div>
        ) : (
          !erreurVue && liste && liste.length > 0 && (
            <div className="carte info vide-vue">
              <svg className="vague" viewBox="0 0 120 16" width="96" height="13" aria-hidden="true" focusable="false">
                <path d="M1 8c10-7 20-7 30 0s20 7 30 0 20-7 30 0 20 7 28 0" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
              </svg>
              <h2 className="titre-lg">{charge ? 'Lecture des résultats…' : 'Rien d’ouvert pour l’instant'}</h2>
              {!charge && <p>Le premier résultat coché sert de référence : les écarts sont calculés par rapport à lui.</p>}
              {!charge && <p className="discret">Cochez un résultat à gauche, puis choisissez « Ouvrir le résultat ».</p>}
            </div>
          )
        )}
      </section>
    </main>
  );
}
