'use client';

import { useState } from 'react';

import { garderAliments, garderProgramme, supprimerProgramme, type Aliment, type Programme, type Tranche } from '@/lib/api';
import { prix as montant } from '@/lib/format';
import { useSession } from './cadre';
import { Champ, enTexte, Menu, Nombre } from './champs';

/** Aliment du modèle, sans composition à saisir (bftsim3/aliments.py, DEFAUT). */
const DEFAUT = 'Aliment par défaut';

export function fauteProgramme(tranches: Tranche[], aliments: Aliment[]): string {
  let avant = 0;
  for (const [i, t] of tranches.entries()) {
    if (t.aliment !== DEFAUT && !aliments.some((a) => a.nom === t.aliment)) return `Tranche ${i + 1} : choisissez un aliment`;
    if (i === tranches.length - 1) break;
    if (t.jusqu_a_g === null || t.jusqu_a_g <= avant) return `Tranche ${i + 1} : le poids doit dépasser ${enTexte(avant)} g`;
    avant = t.jusqu_a_g;
  }
  return '';
}

export function Tranches({ tranches, aliments, prixAliment, change }: {
  tranches: Tranche[]; aliments: Aliment[]; prixAliment: number | null; change: (t: Tranche[]) => void;
}) {
  const mettre = (i: number, x: Partial<Tranche>) => change(tranches.map((t, j) => (j === i ? { ...t, ...x } : t)));
  const retirer = (i: number) => {
    const reste = tranches.filter((_, j) => j !== i);
    change(reste.map((t, j) => (j === reste.length - 1 ? { ...t, jusqu_a_g: null } : t)));
  };
  const choix = [DEFAUT, ...aliments.map((a) => a.nom)].map((n) => [n, n] as const);
  const erreur = fauteProgramme(tranches, aliments);
  return (
    <details className="carte section">
      <summary>
        <span className="tete"><b>Aliments par poids de poisson</b>{erreur && <span className="puce vigilance"><span aria-hidden="true">▲</span> À corriger</span>}</span>
        <span className="discret">{tranches.map((t) => t.aliment).join(' · ')}</span>
      </summary>
      <div className="rang">
        {tranches.map((t, i) => {
          const a = aliments.find((x) => x.nom === t.aliment);
          const p = !a || a.exemple ? prixAliment : a.prix;
          const derniere = i === tranches.length - 1;
          return (
            <div key={i} className="trio">
              <Champ libelle="Jusqu’à" unite={derniere ? '' : 'g'}>
                {(id) => (derniere
                  ? <input id={id} className="saisie" value="la fin du cycle" readOnly />
                  : <Nombre id={id} valeur={t.jusqu_a_g} change={(x) => mettre(i, { jusqu_a_g: x })} />)}
              </Champ>
              <Champ libelle="Aliment" sousTexte={p !== null && <p className="discret">{montant(p)} par kg</p>}>
                {(id) => <Menu id={id} valeur={t.aliment} choix={choix} change={(x) => mettre(i, { aliment: x })} />}
              </Champ>
              {tranches.length > 1 && <button type="button" className="btn tertiaire" aria-label={`Retirer la tranche ${i + 1}`} onClick={() => retirer(i)}>Retirer</button>}
            </div>
          );
        })}
        {erreur && <p className="faute"><span aria-hidden="true" className="ocre">▲</span> {erreur}</p>}
        <button type="button" className="btn secondaire" onClick={() => change([...tranches.slice(0, -1), { jusqu_a_g: null, aliment: tranches[tranches.length - 1].aliment }, ...tranches.slice(-1)])}>Ajouter une tranche</button>
      </div>
    </details>
  );
}

const PERSO = 'Personnalisé';
const memes = (a: Tranche[], b: Tranche[]) =>
  a.length === b.length && a.every((t, i) => t.jusqu_a_g === b[i].jusqu_a_g && t.aliment === b[i].aliment);

/** Programmes d'aliments : ceux fournis et ceux du compte, à choisir, garder ou supprimer. */
export function Programmes({ programmes, tranches, aliments, change, changeListe }: {
  programmes: Programme[]; tranches: Tranche[]; aliments: Aliment[];
  change: (t: Tranche[]) => void; changeListe: (p: Programme[]) => void;
}) {
  const { expliquer } = useSession();
  const pareils = programmes.filter((p) => memes(p.tranches, tranches));
  const [choisi, setChoisi] = useState(pareils[0]?.nom ?? '');
  const actuel = pareils.find((p) => p.nom === choisi) ?? pareils[0];
  const [nom, setNom] = useState(actuel?.a_moi ? actuel.nom : '');
  const [envoi, setEnvoi] = useState(false);
  const [message, setMessage] = useState<{ bon: boolean; texte: string } | null>(null);
  const possibles = programmes.filter((p) => p === actuel || !fauteProgramme(p.tranches, aliments));
  const absents = programmes.filter((p) => !possibles.includes(p));
  const propre = nom.trim().replace(/\s+/g, ' ');
  const pris = programmes.find((p) => p.a_moi && p.nom.toLocaleLowerCase('fr') === propre.toLocaleLowerCase('fr'));

  async function agir(f: () => Promise<Programme[]>, texte: string, garde: string) {
    setEnvoi(true);
    setMessage(null);
    try {
      changeListe(await f());
      setChoisi(garde);
      setNom(garde);
      setMessage({ bon: true, texte });
    } catch (e) {
      setMessage({ bon: false, texte: expliquer(e) ?? '' });
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <section className="carte rang" aria-label="Programme d’aliments">
      <Champ libelle="Programme d’aliments" aide="Aliments donnés selon le poids des poissons. Changez les tranches ci-dessous, puis donnez un nom pour garder votre programme.">
        {(id) => (
          <Menu id={id} valeur={actuel?.nom ?? ''} choix={[...(actuel ? [] : [['', PERSO] as const]), ...possibles.map((p) => [p.nom, p.nom] as const)]}
            change={(x) => {
              const p = programmes.find((y) => y.nom === x);
              if (!p) return;
              setChoisi(p.nom);
              setNom(p.a_moi ? p.nom : '');
              setMessage(null);
              change(p.tranches);
            }} />
        )}
      </Champ>
      {absents.length > 0 && <p className="discret">Pas proposé, un aliment manque dans « Mes aliments » : {absents.map((p) => p.nom).join(', ')}.</p>}
      <div className="trio">
        <Champ libelle="Nom pour le garder" sousTexte={pris && pris !== actuel && <p className="discret"><span aria-hidden="true" className="ocre">▲</span> « {pris.nom} » sera remplacé.</p>}>
          {(id) => <input id={id} className="saisie" maxLength={60} placeholder="ex. Mon fournisseur 32 %" value={nom} onChange={(e) => { setNom(e.target.value); setMessage(null); }} />}
        </Champ>
        <button type="button" className="btn secondaire" disabled={envoi || !propre || !!fauteProgramme(tranches, aliments)}
          onClick={() => void agir(() => garderProgramme(propre, tranches), `Programme « ${propre} » gardé.`, propre)}>{envoi ? 'Envoi…' : 'Garder'}</button>
        {actuel?.a_moi && (
          <button type="button" className="btn tertiaire" disabled={envoi}
            onClick={() => void agir(() => supprimerProgramme(actuel.nom), `Programme « ${actuel.nom} » supprimé. Les scénarios enregistrés gardent leurs tranches.`, '')}>Supprimer</button>
        )}
      </div>
      <div role="status">{message && (message.bon ? <p className="toast">✓ {message.texte}</p> : <p className="note"><span aria-hidden="true" className="ocre">▲</span> {message.texte}</p>)}</div>
    </section>
  );
}

/** Composition affichée en % ; gardée en parts, comme dans le modèle. */
const COMPOSITION = [['cp', 'Protéine'], ['fat', 'Lipides'], ['ash', 'Cendres'], ['fiber', 'Fibres'], ['moisture', 'Humidité'], ['P', 'Phosphore']] as const;
type Brouillon = Omit<Aliment, 'cp' | 'fat' | 'ash' | 'fiber' | 'moisture' | 'P' | 'prix'>
  & Record<(typeof COMPOSITION)[number][0] | 'prix', number | null> & { rang: number };

export function MesAliments({ aliments, prixAliment, change, enAttente }: {
  aliments: Aliment[]; prixAliment: number | null; change: (a: Aliment[]) => void; enAttente: (oui: boolean) => void;
}) {
  const { expliquer } = useSession();
  // Un aliment d'exemple suit le prix « Aliment » tant qu'il n'est pas gardé.
  const partir = (l: Aliment[]): Brouillon[] => l.filter((a) => a.a_moi).map((a, rang) => ({ ...a, rang }));
  const [liste, setListe] = useState(() => partir(aliments));
  const [touche, setTouche] = useState(false);
  const [envoi, setEnvoi] = useState(false);
  const [message, setMessage] = useState<{ bon: boolean; texte: string } | null>(null);
  const poser = (l: Brouillon[]) => { setListe(l); setTouche(true); enAttente(true); setMessage(null); };
  const prixDe = (a: Brouillon) => (a.exemple && a.prix === aliments.find((x) => x.nom === a.nom)?.prix ? prixAliment : a.prix);

  async function garder() {
    const vide = liste.find((a) => !a.nom.trim() || prixDe(a) === null || COMPOSITION.some(([k]) => a[k] === null));
    if (vide) {
      setMessage({ bon: false, texte: `${vide.nom.trim() || 'Nouvel aliment'} : remplissez le nom, la composition et le prix.` });
      return;
    }
    setEnvoi(true);
    try {
      const gardes = await garderAliments(liste.map((a) => ({
        nom: a.nom, cp: a.cp!, fat: a.fat!, ash: a.ash!, fiber: a.fiber!, moisture: a.moisture!, P: a.P!, DE: a.DE, prix: prixDe(a)!,
      })));
      const noms = new Set(gardes.map((a) => a.nom));
      const tous = [...gardes, ...aliments.filter((a) => !a.a_moi && !noms.has(a.nom))];
      change(tous);
      setListe(partir(tous));
      setTouche(false);
      enAttente(false);
      setMessage({ bon: true, texte: 'Aliments gardés.' });
    } catch (e) {
      setMessage({ bon: false, texte: expliquer(e) ?? '' });
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <details className="carte section">
      <summary>
        <span className="tete"><b>Mes aliments</b>{touche && <span className="puce vigilance"><span aria-hidden="true">▲</span> Non gardés</span>}</span>
        <span className="discret">Composition de l’étiquette et prix par kg</span>
      </summary>
      <div className="rang">
        {liste.map((a) => {
          const mettre = (x: Partial<Brouillon>) => poser(liste.map((b) => (b.rang === a.rang ? { ...b, ...x } : b)));
          return (
            <details key={a.rang} className="sous" open={!a.nom || undefined}>
              <summary><b>{a.nom || 'Nouvel aliment'}</b>{a.exemple && <span className="discret"> · <span aria-hidden="true" className="ocre">▲</span> exemple</span>}</summary>
              <div className="grille">
                <Champ libelle="Nom">{(id) => <input id={id} className="saisie" maxLength={120} value={a.nom} onChange={(e) => mettre({ nom: e.target.value })} />}</Champ>
                <Champ libelle="Prix" unite="par kg">{(id) => <Nombre id={id} valeur={prixDe(a)} change={(prix) => mettre({ prix, exemple: false })} />}</Champ>
                {COMPOSITION.map(([k, nom]) => (
                  <Champ key={k} libelle={nom} unite="%">
                    {(id) => <Nombre id={id} valeur={a[k] === null ? null : Number((100 * a[k]!).toFixed(4))} change={(x) => mettre({ [k]: x === null ? null : Number((x / 100).toFixed(8)) })} />}
                  </Champ>
                ))}
                <Champ libelle="Énergie digestible" unite="MJ/kg" aide="Laissez vide pour la calculer depuis la composition, ou mettez celle de l’étiquette.">
                  {(id) => <Nombre id={id} valeur={a.DE} indice={a.energie === null ? 'calculée' : `calculée (${montant(a.energie)})`} change={(DE) => mettre({ DE })} />}
                </Champ>
              </div>
              {liste.length > 1 && <button type="button" className="btn tertiaire" onClick={() => poser(liste.filter((b) => b.rang !== a.rang))}>Retirer cet aliment</button>}
            </details>
          );
        })}
        <div className="rangee">
          <button type="button" className="btn secondaire" onClick={() => poser([...liste, { nom: '', cp: null, fat: null, ash: null, fiber: null, moisture: null, P: null, DE: null, prix: prixAliment, energie: null, a_moi: true, exemple: false, rang: Math.max(-1, ...liste.map((b) => b.rang)) + 1 }])}>Ajouter un aliment</button>
          {touche && <button type="button" className="btn secondaire" disabled={envoi} onClick={() => void garder()}>{envoi ? 'Envoi…' : 'Garder mes aliments'}</button>}
        </div>
        <div role="status">{message && (message.bon ? <p className="toast">✓ {message.texte}</p> : <p className="note"><span aria-hidden="true" className="ocre">▲</span> {message.texte}</p>)}</div>
      </div>
    </details>
  );
}
