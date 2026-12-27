/* Session de l'éleveur : adresse du serveur, code d'accès ou compte Google, profil et rôle,
 * état du réseau, et journal des saisies (F04–F08) : chaque saisie y entre d'abord, puis part
 * au serveur tout de suite, au retour du réseau ou au retour au premier plan.
 * La garde de routes du `_layout.tsx` lit `cfg` et `relie` (B04). */
import AsyncStorage from '@react-native-async-storage/async-storage';
import { randomUUID } from 'expo-crypto';
import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { AppState } from 'react-native';

import { envoyerPhotos } from './photos';
import { appel, COMPTE_NON_RELIE, Config, ErreurApi, HorsLigne, ReponseJournal, surRefus } from './api';
import { ouvrirJournal } from './depotJournal';
import { toutAnnuler } from './notifications';
import { etapesStockage } from './lib/cles';
import {
  aEnvoyer, annulation, compter, corpsServeur, marqueTache, CorpsBilan, CorpsMesures, CorpsTache, Depot, Entree, envoyerJournal as envoyerDepot, Issue, IssueLot, nouveauBilan, nouvelleSaisie, refusees, suiteMessage,
  ageSecondes, corpsMesures,
} from './lib/journal';
import { migrerStockage } from './lib/versionStockage';
import { ecouterReseau } from './reseau';
import { relireBassin, viderRequetes } from './requetes';
import {
  choisirRole as choisirRoleSb, connexionGoogle, googleDispo, lireProfil, Profil, Role, sortieGoogle, supprimerMonCompte, surFinDeSession,
} from './supabase';
import { CLES, ecrire, lire } from './stockage';

/** Sort d'une saisie juste après son entrée au journal. */
export type SortSaisie = 'envoyee' | 'attente' | { refus: string };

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
  /** Toutes les entrées du journal (en ajout seul). */
  journal: Entree[];
  /** Saisies à envoyer, et saisies refusées par le serveur (F08). */
  compteJournal: { attente: number; refus: number };
  connecter: (serveur: string, code: string) => Promise<void>;
  /** Connexion Google ; renvoie false si le compte doit encore être relié à une ferme. */
  connecterGoogle: (serveur: string) => Promise<boolean>;
  /** Relie le compte Google à la ferme d'un code d'accès (une seule fois). */
  lier: (code: string) => Promise<void>;
  /** Déconnexion voulue : caches vidés, saisies non envoyées abandonnées (D09 : l'écran prévient avant). */
  deconnecter: () => Promise<void>;
  /** D10 : supprime le compte Google (serveur BFTSim puis Supabase) et ferme la session. */
  supprimerCompte: () => Promise<void>;
  /** Toute saisie passe par le journal, puis part tout de suite si le réseau le permet. */
  ajouterSaisie: (bassin: string, j: number, corps: CorpsMesures) => Promise<SortSaisie>;
  /** F07 : abandonner une saisie refusée (une annulation est ajoutée au journal). */
  abandonner: (uuid: string) => Promise<void>;
  /** F06 : bouton « Envoyer maintenant », retour du réseau, premier plan. */
  envoyerJournal: () => Promise<void>;
  /** H04 : cocher ou décocher une tâche du plan (nouvelle entrée du journal, visible tout de suite). */
  agirTache: (bassin: string, j: number, corps: CorpsTache) => Promise<void>;
  /** L01 : bilan du soir (journal, puis POST /api/journal). */
  ajouterBilan: (bassin: string, j: number, corps: CorpsBilan) => Promise<SortSaisie>;
  /** J11 : suite donnée à un message du conseiller, par le journal (marche hors ligne). */
  repondreMessage: (bassin: string, j: number, corps: { message: number; statut: 'lu' | 'fait'; reponse: string }) => Promise<void>;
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
  const [journal, setJournal] = useState<Entree[]>([]);
  const depot = useRef<Depot | null>(null);
  const envoi = useRef<Promise<void> | null>(null);
  const encore = useRef(false);
  const cfgRef = useRef<Config | null>(null);
  useEffect(() => {
    cfgRef.current = cfg;
  }, [cfg]);

  useEffect(() => {
    (async () => {
      // B06 : formats anciens mis à jour avant toute lecture (la file d'avant l'étape 5 entre au journal).
      try {
        const d = await ouvrirJournal();
        await migrerStockage(
          { lire, ecrire, cles: () => AsyncStorage.getAllKeys() },
          CLES.version,
          etapesStockage(d, Date.now),
        );
        depot.current = d;
        setJournal(await d.toutes());
      } catch {
        /* journal illisible : l'app reste utilisable en ligne, la migration sera rejouée */
      }
      const [serveur, code, mode, accueil] = await Promise.all([
        lire(CLES.serveur),
        lire(CLES.code),
        lire(CLES.mode),
        lire(CLES.accueil),
      ]);
      if (__DEV__) {
        const r = await AsyncStorage.getItem(CLES.roleDev);
        if (r === 'eleveur' || r === 'technicien' || r === 'chercheur' || r === 'admin') setRoleDev(r);
      }
      // Déjà connecté avant l'existence de l'accueil : on ne le montre pas.
      setAccueilVu(accueil === '1' || !!serveur);
      if (serveur && mode === 'google') setCfg({ serveur, code: '', google: true });
      else if (serveur && code) setCfg({ serveur, code });
      setPret(true);
    })();
    return ecouterReseau(setEnLigne);
  }, []);

  /** Fin de session subie : on garde les saisies du journal (elles repartiront après une
   * nouvelle connexion) mais on vide le cache de la ferme. */
  const sortieForcee = useCallback(async (motif: string) => {
    const c = cfgRef.current;
    if (!c) return;
    cfgRef.current = null;
    if (c.google) await sortieGoogle().catch(() => undefined);
    await ecrire(CLES.mode, null);
    await ecrire(CLES.code, null);
    await viderRequetes();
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

  const relireJournal = useCallback(async () => {
    if (depot.current) setJournal(await depot.current.toutes());
  }, []);

  /** Envoie les saisies en attente ; un seul envoi à la fois (les appels suivants l'attendent). */
  const envoyerJournal = useCallback((): Promise<void> => {
    const c = cfgRef.current, d = depot.current;
    if (!c || !d) return Promise.resolve();
    // Une entrée ajoutée pendant un envoi n'en fait pas partie : on refait un tour juste après.
    if (envoi.current) {
      encore.current = true;
      return envoi.current;
    }
    const envoyer = async (e: Entree): Promise<Issue> => {
      try {
        if (e.type === 'mesures') {
          await appel(c, `/bassins/${encodeURIComponent(e.bassin)}/jour/${e.jour}`, {
            method: 'PUT',
            body: JSON.stringify({ ...corpsMesures(e), age_s: ageSecondes(e, Date.now()) }),
            headers: { 'Idempotency-Key': e.uuid }, // R05 : le serveur pourra écarter un doublon
          });
          return { ok: true };
        }
        return { refus: 'entrée envoyée hors lot' }; // les autres types partent par envoyerLot
      } catch (err) {
        // Coupure, session à refaire, serveur en panne : on réessaiera. Sinon : refus motivé.
        if (err instanceof HorsLigne || (err instanceof ErreurApi && (err.statut === 401 || err.statut === 403 || err.statut >= 500))) return { plusTard: true };
        return { refus: err instanceof ErreurApi ? err.message : String(err) };
      }
    };
    // F11 : tâches, bilans, messages : POST /api/journal par lots de 50 (R05, idempotent par uuid).
    const envoyerLot = async (lot: Entree[]): Promise<IssueLot> => {
      try {
        const r = await appel<ReponseJournal>(c, '/journal', {
          method: 'POST',
          body: JSON.stringify({ entrees: lot.map((e) => ({ uuid: e.uuid, type: e.type, bassin: e.bassin, jour: e.jour, corps: corpsServeur(e), age_s: ageSecondes(e, Date.now()) })) }),
        });
        return { refus: Object.fromEntries(r.refusees.map((x) => [x.uuid, x.motif])) };
      } catch (err) {
        if (err instanceof HorsLigne || (err instanceof ErreurApi && (err.statut === 401 || err.statut === 403 || err.statut >= 500))) return { plusTard: true };
        // Lot entier refusé (422 de forme) : chaque entrée porte le motif, l'éleveur corrige ou abandonne.
        const motif = err instanceof ErreurApi ? err.message : String(err);
        return { refus: Object.fromEntries(lot.map((e) => [e.uuid, motif])) };
      }
    };
    envoi.current = (async () => {
      try {
        do {
          encore.current = false;
          const r = await envoyerDepot(d, envoyer, Date.now, envoyerLot);
          // L03 : les photos du bilan suivent quand le réseau le permet (compte Google : Supabase).
          if (c.google) envoyerPhotos().catch(() => undefined);
          for (const b of new Set(r.envoyees.map((e) => e.bassin))) relireBassin(c.serveur, b).catch(() => undefined);
          if (r.reste) break; // « plus tard » : le prochain essai viendra du réseau ou de la minuterie
        } while (encore.current);
      } finally {
        envoi.current = null;
        await relireJournal();
      }
    })();
    return envoi.current;
  }, [relireJournal]);

  // F06 : retour du réseau, nouvelle session, retour au premier plan.
  useEffect(() => {
    if (enLigne && cfg && pret) envoyerJournal();
  }, [enLigne, cfg, pret, envoyerJournal]);
  useEffect(() => {
    const s = AppState.addEventListener('change', (e) => e === 'active' && envoyerJournal());
    return () => s.remove();
  }, [envoyerJournal]);
  // Serveur en panne ou réseau trompeur : nouvel essai chaque minute tant qu'une saisie attend.
  const resteAEnvoyer = aEnvoyer(journal).length > 0;
  useEffect(() => {
    if (!resteAEnvoyer || !enLigne || !cfg) return;
    const t = setInterval(() => envoyerJournal(), 60 * 1000);
    return () => clearInterval(t);
  }, [resteAEnvoyer, enLigne, cfg, envoyerJournal]);

  const effacerLocal = useCallback(async () => {
    await ecrire(CLES.mode, null);
    await ecrire(CLES.code, null);
    await viderRequetes(); // données de l'ancienne ferme
    await toutAnnuler().catch(() => undefined); // les rappels de l'ancienne ferme ne sonnent plus
    // Journal en ajout seul : les saisies non envoyées ne sont pas effacées mais abandonnées,
    // pour ne jamais partir vers une autre ferme.
    const d = depot.current;
    if (d) {
      const t = await d.toutes();
      for (const e of [...aEnvoyer(t), ...refusees(t)]) await d.ajouter(annulation(randomUUID(), e, Date.now()));
      setJournal(await d.toutes());
    }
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
      journal,
      compteJournal: compter(journal),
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
        await viderRequetes();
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
      async ajouterSaisie(bassin, j, corps) {
        const d = depot.current;
        if (!d) throw new Error('Le journal du téléphone ne s’ouvre pas : redémarrez l’application.');
        const e = nouvelleSaisie(randomUUID(), bassin, j, corps, Date.now());
        await d.ajouter(e);
        await relireJournal();
        await envoyerJournal();
        const apres = (await d.toutes()).find((x) => x.uuid === e.uuid);
        if (apres?.envoye_le) return 'envoyee';
        if (apres?.refus) return { refus: apres.refus };
        return 'attente';
      },
      async abandonner(uuid) {
        const d = depot.current;
        const cible = journal.find((e) => e.uuid === uuid);
        if (!d || !cible) return;
        await d.ajouter(annulation(randomUUID(), cible, Date.now()));
        await relireJournal();
      },
      envoyerJournal,
      async agirTache(bassin, j, corps) {
        const d = depot.current;
        if (!d) return;
        const par = profil?.nom ?? '';
        const e = marqueTache(randomUUID(), bassin, j, { ...corps, ...(par ? { par } : {}) }, Date.now());
        await d.ajouter(e);
        setJournal((t) => [...t, e]);
        envoyerJournal();
      },
      async ajouterBilan(bassin, j, corps) {
        const d = depot.current;
        if (!d) throw new Error('Le journal du téléphone ne s’ouvre pas : redémarrez l’application.');
        const par = profil?.nom ?? '';
        const e = nouveauBilan(randomUUID(), bassin, j, { ...corps, ...(par ? { par } : {}) }, Date.now());
        await d.ajouter(e);
        await relireJournal();
        await envoyerJournal();
        const apres = (await d.toutes()).find((x) => x.uuid === e.uuid);
        if (apres?.envoye_le) return 'envoyee';
        if (apres?.refus) return { refus: apres.refus };
        return 'attente';
      },
      async repondreMessage(bassin, j, corps) {
        const d = depot.current;
        if (!d) return;
        const e = suiteMessage(randomUUID(), bassin, j, corps, Date.now());
        await d.ajouter(e);
        await relireJournal();
        await envoyerJournal();
      },
    }),
    [pret, cfg, relie, profil, roleDev, rafraichirProfil, motifSortie, accueilVu, enLigne, journal, relireJournal, envoyerJournal, effacerLocal],
  );

  return <Ctx.Provider value={valeur}>{children}</Ctx.Provider>;
}
