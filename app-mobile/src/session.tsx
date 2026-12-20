/* Session de l'éleveur : adresse du serveur, code d'accès, état du réseau, et file des
 * saisies faites hors réseau (elles partent toutes seules quand le réseau revient). */
import AsyncStorage from '@react-native-async-storage/async-storage';
import NetInfo from '@react-native-community/netinfo';
import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';

import { appel, COMPTE_NON_RELIE, Config, ErreurApi, HorsLigne, viderCache } from './api';
import { connexionGoogle, sortieGoogle } from './supabase';
import { CLES, ecrire, lire } from './stockage';

export type SaisieEnAttente = {
  bassin: string;
  j: number;
  corps: { valeurs: Record<string, number>; remarque: string };
  refus?: string;
};

type Session = {
  pret: boolean;
  cfg: Config | null;
  /** L'accueil (trois écrans de présentation) a déjà été vu sur ce téléphone. */
  accueilVu: boolean;
  marquerAccueilVu: () => Promise<void>;
  enLigne: boolean;
  attente: SaisieEnAttente[];
  connecter: (serveur: string, code: string) => Promise<void>;
  /** Connexion Google ; renvoie false si le compte doit encore être relié à une ferme. */
  connecterGoogle: (serveur: string) => Promise<boolean>;
  /** Relie le compte Google à la ferme d'un code d'accès (une seule fois). */
  lier: (code: string) => Promise<void>;
  deconnecter: () => Promise<void>;
  mettreEnAttente: (s: SaisieEnAttente) => Promise<void>;
  envoyerAttente: () => Promise<void>;
};

const Ctx = createContext<Session | null>(null);

export function useSession(): Session {
  const s = useContext(Ctx);
  if (!s) throw new Error('useSession hors de SessionProvider');
  return s;
}

/** La configuration, quand on sait qu'elle existe (écrans après la connexion). */
export function useCfg(): Config {
  const { cfg } = useSession();
  return cfg ?? { serveur: '', code: '' };
}

export function SessionProvider({ children }: { children: ReactNode }) {
  const [pret, setPret] = useState(false);
  const [cfg, setCfg] = useState<Config | null>(null);
  const [accueilVu, setAccueilVu] = useState(true);
  const [enLigne, setEnLigne] = useState(true);
  const [attente, setAttente] = useState<SaisieEnAttente[]>([]);
  const envoi = useRef(false);

  useEffect(() => {
    (async () => {
      const [serveur, code, mode, file, accueil] = await Promise.all([
        lire(CLES.serveur),
        lire(CLES.code),
        lire(CLES.mode),
        lire(CLES.file),
        lire(CLES.accueil),
      ]);
      // Déjà connecté avant l'existence de l'accueil : on ne le montre pas.
      setAccueilVu(accueil === '1' || !!serveur);
      if (serveur && mode === 'google') setCfg({ serveur, code: '', google: true });
      else if (serveur && code) setCfg({ serveur, code });
      try {
        setAttente(file ? JSON.parse(file) : []);
      } catch {
        setAttente([]);
      }
      setPret(true);
    })();
    return NetInfo.addEventListener((e) => setEnLigne(e.isConnected !== false));
  }, []);

  const garderFile = useCallback(async (f: SaisieEnAttente[]) => {
    setAttente(f);
    await ecrire(CLES.file, JSON.stringify(f));
  }, []);

  const envoyerAttente = useCallback(async () => {
    if (!cfg || envoi.current) return;
    envoi.current = true;
    try {
      let f: SaisieEnAttente[] = JSON.parse((await lire(CLES.file)) || '[]');
      const restent: SaisieEnAttente[] = [];
      for (const s of f) {
        try {
          await appel(cfg, `/bassins/${encodeURIComponent(s.bassin)}/jour/${s.j}`, {
            method: 'PUT',
            body: JSON.stringify(s.corps),
          });
        } catch (e) {
          if (e instanceof HorsLigne) {
            restent.push(s);
            continue;
          }
          // Refus du serveur : on garde la saisie, signalée, pour que l'éleveur la voie.
          restent.push({ ...s, refus: e instanceof ErreurApi ? e.message : String(e) });
        }
      }
      f = restent;
      await garderFile(f);
    } finally {
      envoi.current = false;
    }
  }, [cfg, garderFile]);

  useEffect(() => {
    if (enLigne && attente.some((s) => !s.refus)) envoyerAttente();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [enLigne, cfg]);

  const valeur = useMemo<Session>(
    () => ({
      pret,
      cfg,
      accueilVu,
      async marquerAccueilVu() {
        setAccueilVu(true);
        await ecrire(CLES.accueil, '1');
      },
      enLigne,
      attente,
      async connecter(serveur, code) {
        const c = { serveur: serveur.trim(), code: code.trim() };
        await appel(c, '/moi'); // lève une erreur si le code ou l'adresse ne vont pas
        await ecrire(CLES.serveur, c.serveur);
        await ecrire(CLES.code, c.code);
        await ecrire(CLES.mode, 'code');
        setCfg(c);
      },
      async connecterGoogle(serveur) {
        const c: Config = { serveur: serveur.trim(), code: '', google: true };
        await connexionGoogle();
        let relie = true;
        try {
          await appel(c, '/moi');
        } catch (e) {
          if (e instanceof ErreurApi && e.statut === 403 && e.message === COMPTE_NON_RELIE) relie = false;
          else {
            await sortieGoogle();
            throw e;
          }
        }
        await ecrire(CLES.serveur, c.serveur);
        await ecrire(CLES.code, null);
        await ecrire(CLES.mode, 'google');
        setCfg(c);
        return relie;
      },
      async lier(code) {
        if (!cfg?.google) throw new Error('pas de session Google');
        await appel(cfg, '/lier', { method: 'POST', body: JSON.stringify({ code: code.trim() }) });
        await viderCache();
      },
      async deconnecter() {
        if (cfg?.google) await sortieGoogle().catch(() => undefined);
        await ecrire(CLES.mode, null);
        await ecrire(CLES.code, null);
        await viderCache(); // données de l'ancienne ferme
        await AsyncStorage.removeItem(CLES.file);
        setAttente([]);
        setCfg(null);
      },
      async mettreEnAttente(s) {
        await garderFile([...attente.filter((x) => !(x.bassin === s.bassin && x.j === s.j)), s]);
      },
      envoyerAttente,
    }),
    [pret, cfg, accueilVu, enLigne, attente, garderFile, envoyerAttente],
  );

  return <Ctx.Provider value={valeur}>{children}</Ctx.Provider>;
}
