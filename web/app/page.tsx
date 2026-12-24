'use client';

import { useCallback, useEffect, useState } from 'react';

import { ErreurApi, lireMoi, modeExemple, type Moi } from '@/lib/api';
import { deconnexion, supabase } from '@/lib/supabase';
import { Connexion } from '@/ui/connexion';
import { Marque } from '@/ui/marque';
import { Resultats } from '@/ui/resultats';

type Etat = { quoi: 'attente' } | { quoi: 'dehors' } | { quoi: 'refus'; erreur: ErreurApi } | { quoi: 'dedans'; moi: Moi };

const enErreur = (e: unknown) => (e instanceof ErreurApi ? e : new ErreurApi(0, 'Erreur inattendue. Rechargez la page.'));

export default function Page() {
  const [etat, setEtat] = useState<Etat>({ quoi: 'attente' });
  const [exemple, setExemple] = useState(false);

  const entrer = useCallback(async () => {
    setEtat({ quoi: 'attente' });
    try {
      setEtat({ quoi: 'dedans', moi: await lireMoi() });
    } catch (e) {
      const erreur = enErreur(e);
      setEtat(erreur.statut === 401 ? { quoi: 'dehors' } : { quoi: 'refus', erreur });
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

  if (etat.quoi === 'attente') return <main className="accueil" aria-busy="true"><p className="discret">Ouverture…</p></main>;
  if (etat.quoi === 'dehors') return <Connexion />;
  if (etat.quoi === 'refus') {
    return (
      <main className="accueil">
        <section className="carte vigilance" role="alert">
          <h1 className="titre-md"><span aria-hidden="true" className="ocre">▲</span> Accès impossible</h1>
          <p>{etat.erreur.message}</p>
          <div className="rangee">
            <button className="btn secondaire" onClick={() => void deconnexion()}>Changer de compte</button>
            <button className="btn secondaire" onClick={() => void entrer()}>Réessayer</button>
          </div>
        </section>
      </main>
    );
  }
  return (
    <>
      <header className="haut">
        <Marque />
        <span className="discret qui">{etat.moi.email}</span>
        {!exemple && <button className="btn tertiaire" onClick={() => void deconnexion()}>Se déconnecter</button>}
      </header>
      {exemple && <p className="bandeau"><span aria-hidden="true" className="ocre">▲</span> Données inventées, pour voir l’écran. Aucun chiffre ne vient du modèle.</p>}
      <Resultats moi={etat.moi} finDeSession={() => setEtat({ quoi: 'dehors' })} />
    </>
  );
}
