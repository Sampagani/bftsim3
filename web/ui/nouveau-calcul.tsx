'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';

import {
  garderPrix, lancer, lireFiches, lireReglages, lireScenarios, type Fiche, type Reglages, type Scenario, type Valeur,
} from '@/lib/api';
import { MesAliments, Programmes, Tranches, fauteProgramme } from './aliments';
import { useSession } from './cadre';
import { Bascule, Champ, Menu, Nombre } from './champs';
import { Sections, differe, faute, visible } from './reglages';

const DEFAUT = 'Défaut';
type Fini = { resultat: number | null; enregistre: string | null };

export function NouveauCalcul({ lance }: { lance: () => void }) {
  const { vers, expliquer } = useSession();
  const [scenarios, setScenarios] = useState<Scenario[] | null>(null);
  const [fiches, setFiches] = useState<Fiche[]>([]);
  const [nom, setNom] = useState(DEFAUT);
  const [fiche, setFiche] = useState('');
  const [reglages, setReglages] = useState<{ nom: string; version: number; r: Reglages } | null>(null);
  const [essai, setEssai] = useState(0);
  const [erreur, setErreur] = useState('');
  const [fait, setFait] = useState<Fini | null>(null);

  useEffect(() => {
    const ici = new AbortController();
    Promise.all([lireScenarios(ici.signal), lireFiches(ici.signal)])
      .then(([s, f]) => { setScenarios(s); setFiches(f); })
      .catch((e) => { if (!ici.signal.aborted) setErreur(expliquer(e) ?? ''); });
    return () => ici.abort();
  }, [expliquer, essai]);

  useEffect(() => {
    const ici = new AbortController();
    setErreur('');
    lireReglages(nom, ici.signal)
      .then((r) => setReglages({ nom, version: essai, r }))
      .catch((e) => { if (!ici.signal.aborted) setErreur(expliquer(e) ?? ''); });
    return () => ici.abort();
  }, [nom, expliquer, essai]);

  const choisi = scenarios?.find((s) => s.nom === nom);
  const pret = reglages?.nom === nom ? reglages : null;
  return (
    <section className="formulaire" aria-labelledby="t-nouveau">
      <h1 id="t-nouveau">Nouveau calcul</h1>
      <div className="carte grille">
        <Champ libelle="Scénario" sousTexte={choisi?.description && <p className="discret">{choisi.description}</p>}>
          {(id) => <Menu id={id} valeur={nom} choix={(scenarios ?? [{ nom }]).map((s) => [s.nom, s.nom] as const)} change={(x) => { setNom(x); setFait(null); }} />}
        </Champ>
        {fiches.length > 0 && (
          <Champ libelle="Fiche de calage" unite="facultatif">
            {(id) => <Menu id={id} valeur={fiche} choix={[['', 'Aucune : valeurs du scénario'], ...fiches.map((f) => [String(f.id), f.resume] as const)]} change={(x) => { setFiche(x); setFait(null); }} />}
          </Champ>
        )}
      </div>

      {erreur && (
        <div className="carte vigilance" role="alert">
          <p><span aria-hidden="true" className="ocre">▲</span> {erreur}</p>
          <button className="btn secondaire" onClick={() => setEssai((n) => n + 1)}>Réessayer</button>
        </div>
      )}
      {!pret && !erreur && <p className="discret" aria-busy="true">Lecture des réglages…</p>}
      {pret && (
        <Formulaire
          key={`${pret.nom} ${pret.version}`} nom={nom} r={pret.r} noms={(scenarios ?? []).map((s) => s.nom)} fiche={fiche ? Number(fiche) : null}
          touche={() => setFait(null)}
          fini={(f) => {
            setFait(f);
            lance();
            if (f.enregistre) { setNom(f.enregistre); setEssai((n) => n + 1); }
          }}
        />
      )}
      <div role="status">
        {fait && (
          <p className="toast">
            ✓ {fait.enregistre && `Scénario « ${fait.enregistre} » enregistré. `}
            {fait.resultat === null
              ? <>Calcul lancé, il continue si vous quittez la page. <a href="#t-suivi">Voir l’avancement</a></>
              : <>Déjà calculé avec ces réglages. <Link href={vers(`/?ouvrir=${fait.resultat}`)}>Ouvrir le résultat</Link></>}
          </p>
        )}
      </div>
    </section>
  );
}

function Formulaire({ nom, r, noms, fiche, touche, fini }: {
  nom: string; r: Reglages; noms: string[]; fiche: number | null; touche: () => void; fini: (f: Fini) => void;
}) {
  const { expliquer } = useSession();
  const [valeurs, setValeurs] = useState(r.valeurs);
  const [prix, setPrix] = useState<Record<string, number | null>>(() => Object.fromEntries(r.prix.map((p) => [p.cle, p.prix])));
  const [gardes, setGardes] = useState({ prix, monnaie: r.monnaie });   // dernier état connu du compte
  const [vus, setVus] = useState(false);                                // prix d'exemple confirmés
  const [monnaie, setMonnaie] = useState(r.monnaie);
  const [garder, setGarder] = useState(true);
  const [aliments, setAliments] = useState(r.aliments);
  const [alimentsOuverts, setAlimentsOuverts] = useState(false);          // modifiés, pas encore gardés
  const [programme, setProgramme] = useState(r.programme);
  const [programmes, setProgrammes] = useState(r.programmes);
  const [nommer, setNommer] = useState(false);
  const [titre, setTitre] = useState(nom === DEFAUT ? '' : nom);
  const [envoi, setEnvoi] = useState(false);
  const [message, setMessage] = useState<{ bon: boolean; texte: string } | null>(null);

  const changer = <T,>(poser: (x: T) => void) => (x: T) => { poser(x); setMessage(null); touche(); };
  const champs = r.sections.flatMap((s) => s.champs).filter((c) => visible(c, valeurs));
  const modifie = champs.some((c) => differe(valeurs[c.cle], r.valeurs[c.cle]));
  const prixChanges = monnaie !== gardes.monnaie || r.prix.some((p) => prix[p.cle] !== gardes.prix[p.cle]);
  const enregistrer = modifie || nommer;
  const propre = titre.trim();
  const pris = noms.find((n) => n.toLocaleLowerCase('fr') === propre.toLocaleLowerCase('fr'));

  const fautePrix = (p: Reglages['prix'][number]) => {
    const x = prix[p.cle];
    return x === null || x < 0 || x > p.maxi ? `Entre 0 et ${p.maxi.toLocaleString('fr-FR')}` : '';
  };
  const aCorriger = [
    ...champs.filter((c) => faute(c, valeurs[c.cle])).map((c) => c.libelle),
    ...r.prix.filter(fautePrix).map((p) => `prix ${p.libelle}`),
    ...(fauteProgramme(programme, aliments) ? ['aliments par poids'] : []),
    ...(alimentsOuverts ? ['Mes aliments (à garder)'] : []),
  ];
  const secondes = Math.round((valeurs.duration as number) * (r.secondes_par_jour[valeurs.precision as string] ?? 0));

  async function agir(f: () => Promise<void>) {
    setEnvoi(true);
    setMessage(null);
    try {
      await f();
    } catch (e) {
      setMessage({ bon: false, texte: expliquer(e) ?? '' });
    } finally {
      setEnvoi(false);
    }
  }

  const partir = () => agir(async () => {
    const x = await lancer({
      scenario: nom, fiche, prix_confirmes: true, prix: prix as Record<string, number>, monnaie, garder_prix: garder, programme,
      ...(enregistrer ? { enregistrer_sous: propre, remplacer: !!pris, valeurs: Object.fromEntries(champs.map((c) => [c.cle, valeurs[c.cle]])) } : {}),
    });
    if (garder) { setGardes({ prix, monnaie }); setVus(true); }
    fini({ resultat: x.resultat_id ?? null, enregistre: enregistrer ? (x.scenario ?? propre) : null });
  });

  const garderMesPrix = () => agir(async () => {
    await garderPrix(prix as Record<string, number>, monnaie);
    setGardes({ prix, monnaie });
    setVus(true);
    setMessage({ bon: true, texte: 'Prix gardés.' });
  });

  const exemples = !vus && r.prix.some((p) => p.exemple && prix[p.cle] === p.prix);
  return (
    <>
      <h2>Réglages</h2>
      {!r.modifiable && <p className="discret">Votre compte lance les scénarios tels quels : ces réglages sont en lecture seule. Les prix et les aliments restent les vôtres.</p>}
      <Sections sections={r.sections} valeurs={valeurs} origine={r.valeurs} modifiable={r.modifiable && !envoi} change={(cle, x: Valeur) => changer(setValeurs)({ ...valeurs, [cle]: x })} />
      {modifie && <button type="button" className="btn tertiaire" onClick={() => changer(setValeurs)(r.valeurs)}>Revenir aux valeurs du scénario</button>}

      <h2>Aliments</h2>
      <Programmes programmes={programmes} tranches={programme} aliments={aliments} change={changer(setProgramme)} changeListe={setProgrammes} />
      <Tranches tranches={programme} aliments={aliments} prixAliment={prix.fee_price} change={changer(setProgramme)} />
      <MesAliments aliments={aliments} prixAliment={prix.fee_price} change={changer(setAliments)} enAttente={setAlimentsOuverts} />

      <h2>Prix</h2>
      <section className="carte" aria-label="Prix">
        {exemples && <p className="note haute"><span aria-hidden="true" className="ocre">▲</span> Les prix marqués « exemple » n’ont jamais été vérifiés pour votre compte. Comparez-les à vos factures avant de lancer.</p>}
        <div className="grille">
          <Champ libelle="Monnaie" sousTexte={gardes.monnaie && monnaie !== gardes.monnaie && <p className="discret">Les prix ne sont pas convertis : vérifiez-les.</p>}>
            {(id) => <Menu id={id} valeur={monnaie} choix={[...(gardes.monnaie ? [] : [['', 'À choisir'] as const]), ...Object.entries(r.monnaies)]} change={changer(setMonnaie)} />}
          </Champ>
          {r.prix.map((p) => (
            <Champ key={p.cle} libelle={p.libelle} unite={p.unite} erreur={fautePrix(p)} sousTexte={!vus && p.exemple && prix[p.cle] === p.prix && <p className="discret"><span aria-hidden="true" className="ocre">▲</span> exemple</p>}>
              {(id, decrit) => <Nombre id={id} valeur={prix[p.cle]} faux={!!fautePrix(p)} decrit={decrit} change={(x) => changer(setPrix)({ ...prix, [p.cle]: x })} />}
            </Champ>
          ))}
        </div>
        <Bascule oui={garder} change={changer(setGarder)}>Garder ces prix comme les miens au lancement</Bascule>
        {!garder && <p className="discret">Prix pour voir : utilisés pour ce calcul, pas gardés.</p>}
        {prixChanges && <button type="button" className="btn secondaire" disabled={envoi || r.prix.some(fautePrix)} onClick={() => void garderMesPrix()}>Garder mes prix sans lancer</button>}
      </section>

      <h2>Lancer</h2>
      {enregistrer ? (
        <div className="carte">
          <Champ libelle="Nom du scénario" sousTexte={(
            <p className="discret">{pris && pris !== DEFAUT ? <><span aria-hidden="true" className="ocre">▲</span> « {pris} » sera remplacé pour tous les comptes. Changez le nom pour garder l’ancien.</> : 'Les réglages sont enregistrés sous ce nom, puis calculés.'}</p>
          )}>
            {(id) => <input id={id} className="saisie" maxLength={80} placeholder="ex. Bassin 2 été 2027" value={titre} onChange={(e) => changer(setTitre)(e.target.value)} />}
          </Champ>
        </div>
      ) : r.modifiable && <button type="button" className="btn tertiaire" onClick={() => { setNommer(true); setTitre(''); }}>Enregistrer aussi sous un autre nom</button>}
      {aCorriger.length > 0 && <p className="note" role="alert"><span aria-hidden="true" className="ocre">▲</span> À corriger : {aCorriger.join(', ')}.</p>}
      {message && (message.bon ? <p className="toast" role="status">✓ {message.texte}</p> : <p className="note" role="alert"><span aria-hidden="true" className="ocre">▲</span> {message.texte}</p>)}
      <button type="button" className="btn principal" disabled={envoi || aCorriger.length > 0 || (enregistrer && (!propre || pris === DEFAUT))} onClick={() => void partir()}>
        {envoi ? 'Envoi…' : enregistrer ? 'Enregistrer et lancer' : 'Lancer avec ces prix'}
      </button>
      <p className="discret">Environ {secondes} s de calcul pour {valeurs.duration as number} jours.</p>
    </>
  );
}
