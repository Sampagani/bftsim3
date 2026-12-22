/* Session de l'éleveur : adresse du serveur, code d'accès ou compte Google, profil et rôle,
 * état du réseau, et file des saisies faites hors réseau (elles partent toutes seules quand le
 * réseau revient). La garde de routes du `_layout.tsx` lit `cfg` et `relie` (B04). */
import AsyncStorage from '@react-native-async-storage/async-storage';
import NetInfo from '@react-native-community/netinfo';
import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';

import { appel, COMPTE_NON_RELIE, Config, ErreurApi, HorsLigne, surRefus, viderCache } from './api';
import {
  choisirRole as choisirRoleSb, connexionGoogle, googleDispo, lireProfil, Profil, Role, sortieGoogle, supprimerMonCompte, surFinDeSession,
} from './supabase';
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
  /** Compte Google relié à une ferme : true, false (écran « Relier »), null (pas encore su). */
  relie: boolean | null;
  /** Profil Supabase (compte Google seulement). */
  profil: Profil | null;
  /** Rôle lu dans le profil ; « eleveur » pour une connexion par code (X01). */
  role: Role;
  rafraichirProfil: () => Promise<void>;
  choisirRole: (r: Exclude<Role, 'admin'>) => Promise<void>;
  /** Pourquoi la session s'est fermée toute seule (code désactivé, session Google expirée). */
  motifSortie: string | null;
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
  /** Déconnexion voulue : caches et saisies en attente effacés (D09 : l'écran prévient avant). */
  deconnecter: () => Promise<void>;
  /** D10 : supprime le compte Google (serveur BFTSim puis Supabase) et ferme la session. */
  supprimerCompte: () => Promise<void>;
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
  const [relie, setRelie] = useState<boolean | null>(null);
  const [profil, setProfil] = useState<Profil | null>(null);
  const [motifSortie, setMotifSortie] = useState<string | null>(null);
  const [accueilVu, setAccueilVu] = useState(true);
  // Développement seulement : rôle forcé (clé AsyncStorage « bftsim.dev.role ») pour voir les onglets
  // chercheur en web sans compte Google. Ignoré dans une version publiée (__DEV__ faux).
  const [roleDev, setRoleDev] = useState<Role | null>(null);
  const [enLigne, setEnLigne] = useState(true);
  const [attente, setAttente] = useState<SaisieEnAttente[]>([]);
  const envoi = useRef(false);
  const cfgRef = useRef<Config | null>(null);
  useEffect(() => {
    cfgRef.current = cfg;
  }, [cfg]);

  useEffect(() => {
    (async () => {
      const [serveur, code, mode, file, accueil] = await Promise.all([
        lire(CLES.serveur),
        lire(CLES.code),
        lire(CLES.mode),
        lire(CLES.file),
        lire(CLES.accueil),
      ]);
      if (__DEV__) {
        const r = await AsyncStorage.getItem('bftsim.dev.role');
        if (r === 'eleveur' || r === 'technicien' || r === 'chercheur' || r === 'admin') setRoleDev(r);
      }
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

  /** Fin de session subie : on garde les saisies en attente (elles repartiront après une
   * nouvelle connexion) mais on vide le cache de la ferme. */
  const sortieForcee = useCallback(async (motif: string) => {
    const c = cfgRef.current;
    if (!c) return;
    cfgRef.current = null;
    if (c.google) await sortieGoogle().catch(() => undefined);
    await ecrire(CLES.mode, null);
    await ecrire(CLES.code, null);
    await viderCache();
    setProfil(null);
    setRelie(null);
    setMotifSortie(motif);
    setCfg(null);
  }, []);

  // B04 : un 401 ou un 403 « non relié », de n'importe quel écran, est traité ici.
  useEffect(
    () =>
      surRefus((r) => {
        const c = cfgRef.current;
        if (!c) return;
        if (r === 'non-relie') setRelie(false);
        else sortieForcee(c.google ? 'Votre session Google a expiré : reconnectez-vous.' : 'Ce code d’accès n’est plus valable. Demandez-en un nouveau à votre conseiller.');
      }),
    [sortieForcee],
  );

  // D08 : session Google fermée ailleurs (jeton révoqué, compte supprimé sur un autre téléphone).
  useEffect(
    () =>
      surFinDeSession(() => {
        if (cfgRef.current?.google) sortieForcee('Votre session Google s’est fermée : reconnectez-vous.');
      }),
    [sortieForcee],
  );

  const rafraichirProfil = useCallback(async () => {
    if (!cfgRef.current?.google || !googleDispo) {
      setProfil(null);
      return;
    }
    try {
      setProfil(await lireProfil());
    } catch {
      /* hors réseau : on garde le profil connu */
    }
  }, []);

  useEffect(() => {
    // Le profil n'est modifié qu'après la réponse de Supabase.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    rafraichirProfil();
  }, [cfg, rafraichirProfil]);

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
          if (e instanceof HorsLigne || (e instanceof ErreurApi && (e.statut === 401 || e.statut === 403))) {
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

  const effacerLocal = useCallback(async () => {
    await ecrire(CLES.mode, null);
    await ecrire(CLES.code, null);
    await viderCache(); // données de l'ancienne ferme
    await AsyncStorage.removeItem(CLES.file);
    setAttente([]);
    setProfil(null);
    setRelie(null);
    setMotifSortie(null);
    cfgRef.current = null;
    setCfg(null);
  }, []);

  const valeur = useMemo<Session>(
    () => ({
      pret,
      cfg,
      relie,
      profil,
      role: roleDev ?? profil?.role ?? 'eleveur',
      rafraichirProfil,
      async choisirRole(r) {
        const nouveau = await choisirRoleSb(r);
        setProfil((p) => (p ? { ...p, role: nouveau } : p));
      },
      motifSortie,
      accueilVu,
      async marquerAccueilVu() {
        setAccueilVu(true);
        await ecrire(CLES.accueil, '1');
      },
      enLigne,
      attente,
      async connecter(serveur, code) {
        const c = { serveur: serveur.trim(), code: code.trim() };
        await appel(c, '/moi', { signaler: false }); // lève une erreur si le code ou l'adresse ne vont pas
        await ecrire(CLES.serveur, c.serveur);
        await ecrire(CLES.code, c.code);
        await ecrire(CLES.mode, 'code');
        setMotifSortie(null);
        setRelie(true);
        setCfg(c);
      },
      async connecterGoogle(serveur) {
        const c: Config = { serveur: serveur.trim(), code: '', google: true };
        await connexionGoogle();
        let ok = true;
        try {
          await appel(c, '/moi', { signaler: false });
        } catch (e) {
          if (e instanceof ErreurApi && e.statut === 403 && e.message === COMPTE_NON_RELIE) ok = false;
          else {
            await sortieGoogle();
            throw e;
          }
        }
        await ecrire(CLES.serveur, c.serveur);
        await ecrire(CLES.code, null);
        await ecrire(CLES.mode, 'google');
        setMotifSortie(null);
        setRelie(ok);
        setCfg(c);
        return ok;
      },
      async lier(code) {
        if (!cfg?.google) throw new Error('pas de session Google');
        await appel(cfg, '/lier', { method: 'POST', body: JSON.stringify({ code: code.trim() }), signaler: false });
        await viderCache();
        setRelie(true);
      },
      async deconnecter() {
        if (cfg?.google) await sortieGoogle().catch(() => undefined);
        await effacerLocal();
      },
      async supprimerCompte() {
        if (!cfg?.google) throw new Error('Seul un compte Google peut être supprimé ici.');
        // Le serveur BFTSim oublie le lien ; s'il est injoignable on continue : le jeton du
        // compte supprimé ne sera plus accepté de toute façon.
        await appel(cfg, '/lier', { method: 'DELETE', signaler: false }).catch((e) => {
          if (!(e instanceof HorsLigne)) throw e;
        });
        await supprimerMonCompte();
        await effacerLocal();
      },
      async mettreEnAttente(s) {
        await garderFile([...attente.filter((x) => !(x.bassin === s.bassin && x.j === s.j)), s]);
      },
      envoyerAttente,
    }),
    [pret, cfg, relie, profil, roleDev, rafraichirProfil, motifSortie, accueilVu, enLigne, attente, garderFile, envoyerAttente, effacerLocal],
  );

  return <Ctx.Provider value={valeur}>{children}</Ctx.Provider>;
}
