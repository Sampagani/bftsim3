'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';

import { ErreurApi, lireMoi, modeExemple, type Moi } from '@/lib/api';
import { deconnexion, supabase } from '@/lib/supabase';
import { Connexion } from './connexion';
import { Marque } from './marque';

type Etat = { quoi: 'attente' } | { quoi: 'dehors' } | { quoi: 'refus'; message: string } | { quoi: 'dedans'; moi: Moi };
type Session = {
  moi: Moi;
  /** Adresse d'un écran ; garde le mode exemple. */
  vers: (chemin: string) => string;
  /** Texte d'une erreur à montrer, ou null si la session est finie (retour à la connexion). */
  expliquer: (e: unknown) => string | null;
};

const Contexte = createContext<Session | null>(null);

export function useSession(): Session {
  const s = useContext(Contexte);
  if (!s) throw new Error('useSession hors du cadre');
  return s;
}

const ECRANS = [['/calculs', 'Calculs'], ['/', 'Résultats']] as const;

/** Connexion, barre du haut et accès : commun à tous les écrans, gardé quand on en change. */
export function Cadre({ children }: { children: ReactNode }) {
  const [etat, setEtat] = useState<Etat>({ quoi: 'attente' });
  const [exemple, setExemple] = useState(false);
  const ici = usePathname().replace(/(.)\/$/, '$1');

  const entrer = useCallback(async () => {
    setEtat({ quoi: 'attente' });
    try {
      setEtat({ quoi: 'dedans', moi: await lireMoi() });
    } catch (e) {
      if (e instanceof ErreurApi && e.statut === 401) setEtat({ quoi: 'dehors' });
      else setEtat({ quoi: 'refus', message: e instanceof ErreurApi ? e.message : 'Erreur inattendue. Rechargez la page.' });
    }
  }, []);

  useEffect(() => {
    if (modeExemple()) {
      setExemple(true);
      void entrer();
      return;
    }
    if (!supabase) {
      setEtat({ quoi: 'dehors' });
      return;
    }
    let personne: string | null | undefined;
    const { data } = supabase.auth.onAuthStateChange((_, session) => {
      const id = session?.user.id ?? null;
      if (id === personne) return; // simple renouvellement du jeton
      personne = id;
      // Hors du rappel : Supabase interdit d'attendre une de ses fonctions ici.
      if (id) setTimeout(() => void entrer(), 0);
      else setEtat({ quoi: 'dehors' });
    });
    return () => data.subscription.unsubscribe();
  }, [entrer]);

  const moi = etat.quoi === 'dedans' ? etat.moi : null;
  const session = useMemo<Session | null>(() => moi && {
    moi,
    vers: (chemin) => (exemple ? `${chemin}${chemin.includes('?') ? '&' : '?'}exemple` : chemin),
    expliquer: (e) => {
      if (!(e instanceof ErreurApi)) return 'Erreur inattendue. Réessayez.';
      if (e.statut !== 401) return e.message;
      setEtat({ quoi: 'dehors' });
      return null;
    },
  }, [moi, exemple]);

  if (etat.quoi === 'attente') return <main className="accueil" aria-busy="true"><p className="discret">Ouverture…</p></main>;
  if (etat.quoi === 'refus') {
    return (
      <main className="accueil">
        <section className="carte vigilance" role="alert">
          <h1 className="titre-md"><span aria-hidden="true" className="ocre">▲</span> Accès impossible</h1>
          <p>{etat.message}</p>
          <div className="rangee">
            <button className="btn secondaire" onClick={() => void deconnexion()}>Changer de compte</button>
            <button className="btn secondaire" onClick={() => void entrer()}>Réessayer</button>
          </div>
        </section>
      </main>
    );
  }
  if (!session) return <Connexion />;
  return (
    <Contexte value={session}>
      <header className="haut">
        <div className="haut-contenu">
          <Marque />
          <nav className="onglets" aria-label="Écrans">
            {ECRANS.map(([chemin, nom]) => (
              <Link key={chemin} href={session.vers(chemin)} aria-current={ici === chemin ? 'page' : undefined}>{nom}</Link>
            ))}
          </nav>
          <span className="discret qui">{session.moi.email}</span>
          {!exemple && <button className="btn tertiaire" onClick={() => void deconnexion()}>Se déconnecter</button>}
        </div>
      </header>
      {exemple && <p className="bandeau"><span aria-hidden="true" className="ocre">▲</span> Données inventées, pour voir l’écran. Aucun chiffre ne vient du modèle.</p>}
      {children}
    </Contexte>
  );
}
