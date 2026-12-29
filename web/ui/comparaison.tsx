'use client';

import type { Comparaison, Indicateur } from '@/lib/api';
import { nombre, pourcent } from '@/lib/format';
import { GraphiqueCourbe } from './courbe';
import { LETTRES, type Places } from './resultats';

const GROUPES: [string, string[]][] = [
  ['Croissance', ['w_final', 'biomasse', 'fcr_dist', 'fcr', 'survie', 'aliment']],
  ['Économie', ['marge', 'cout_kg', 'kwh_kg']],
  ['Qualité de l’eau', ['o2_min', 'nh3_max', 'no2_max', 'no3_final', 'tss_moy', 'alk_min']],
  ['Apports et rejets', ['carbone', 'bicarbonate', 'eau', 'purges']],
];

/** Familles de courbes, d'après le début de leur clé. */
const FAMILLES = [['Élevage et eau', ''], ['Décisions du pilote', 'pilot.'], ['Flux de gaz', 'gas.']] as const;

/** Les quatre chiffres qui résument un cycle, dans l'ordre de lecture. */
const ESSENTIEL = ['w_final', 'marge', 'o2_min', 'survie'];

function grouper(lignes: Indicateur[]): [string, Indicateur[]][] {
  const connus = new Set(GROUPES.flatMap(([, c]) => c));
  return [
    ...GROUPES.map(([g, c]): [string, Indicateur[]] => [g, lignes.filter((l) => c.includes(l.cle))]),
    ['Autres', lignes.filter((l) => !connus.has(l.cle))] as [string, Indicateur[]],
  ].filter(([, l]) => l.length > 0);
}

type Props = {
  data: Comparaison;
  places: Places;
  courbes: string[];
  journalier: boolean;
  changer: (c: { courbes?: string[]; journalier?: boolean }) => void;
};

export function VueComparaison({ data, places, courbes, journalier, changer }: Props) {
  const plusieurs = data.resultats.length > 1;
  const place = (id: number) => places.indexOf(id);
  const anciens = data.resultats.filter((r) => !r.modele_actuel);
  const durees = new Set(data.resultats.map((r) => r.duree_d));
  const alertes = [
    plusieurs && durees.size > 1 && 'Les durées sont différentes : le poids final, la marge et les totaux ne se comparent pas directement.',
    plusieurs && data.monnaie === null && 'Les monnaies sont différentes ou non précisées : la marge et le coût ne se comparent pas.',
    anciens.length > 0 && `Calculé avec une version plus ancienne du modèle : ${anciens.map((r) => (plusieurs ? LETTRES[place(r.id)] : `n° ${r.id}`)).join(', ')}.${plusieurs ? ' Une partie de l’écart peut venir de là.' : ''}`,
  ].filter((x): x is string => Boolean(x));

  const entetes = data.resultats.map((r) => (
    <th key={r.id} scope="col"><span className={`lettre s${place(r.id)}`}>{LETTRES[place(r.id)]}</span><span className="cache"> {r.nom}</span></th>
  ));

  const ref = data.resultats[0];
  const lettreRef = LETTRES[place(ref.id)];
  const jours = [...new Set(data.resultats.map((r) => r.duree_d))];
  const monnaies = [...new Set(data.resultats.map((r) => r.monnaie).filter(Boolean))];
  const repere = [
    jours.length === 1 ? `${jours[0]} jours` : 'Durées différentes',
    data.monnaie ?? (monnaies.length > 0 ? monnaies.join(' / ') : 'Monnaie non précisée'),
  ].join(' · ');
  const essentiel = ESSENTIEL.flatMap((cle) => {
    const l = data.indicateurs.find((x) => x.cle === cle);
    if (!l || l.valeurs.length === 0) return [];
    return [{ l, gagnant: l.meilleur === null ? -1 : data.resultats.findIndex((r) => r.id === l.meilleur) }];
  });

  return (
    <>
      <header className="entete-vue">
        <div className="titre-vue">
          <h2 className="titre-page">{plusieurs ? `Comparaison de ${data.resultats.length} résultats` : ref.nom}</h2>
          <p className="repere">{repere}</p>
        </div>
        {plusieurs && (
          <ul className="legende">
            {data.resultats.map((r, i) => (
              <li key={r.id}><span className={`lettre s${place(r.id)}`} aria-hidden="true">{LETTRES[place(r.id)]}</span>{r.nom}{i === 0 && <span className="repere">référence</span>}</li>
            ))}
          </ul>
        )}
      </header>

      {alertes.map((a) => (
        <p key={a} className="carte vigilance"><span aria-hidden="true" className="ocre">▲</span> {a}</p>
      ))}

      {essentiel.length > 0 && (
        <section className="essentiel" aria-labelledby="t-essentiel">
          <div className="tete-bloc">
            <h3 id="t-essentiel">Chiffres clés</h3>
            <span className="repere">{plusieurs ? `Référence ${lettreRef} · meilleur en dessous` : 'Fin de cycle'}</span>
          </div>
          <dl className="chiffres">
            {essentiel.map(({ l, gagnant: iMieux }) => {
              const vGagnant = iMieux >= 0 ? l.valeurs[iMieux] : null;
              const gagnant = iMieux >= 0 ? data.resultats[iMieux] : null;
              return (
                <div key={l.cle} className="chiffre">
                  <dt>
                    {l.libelle}
                    {plusieurs && <span className={`lettre s${place(ref.id)}`} aria-hidden="true">{lettreRef}</span>}
                  </dt>
                  <dd>
                    <span className="valeur"><span>{nombre(l.valeurs[0], l.chiffres)}</span>{l.unite && <small>{l.unite}</small>}</span>
                  </dd>
                  {plusieurs && gagnant && vGagnant !== null && (
                    <dd className="meilleur">
                      <span>Meilleur :</span>
                      <span className="gagnant">
                        <span className={`lettre s${place(gagnant.id)}`} aria-hidden="true">{LETTRES[place(gagnant.id)]}</span>
                        <span className="repere">
                          <span className="cache">scénario {LETTRES[place(gagnant.id)]}, </span>
                          {nombre(vGagnant, l.chiffres)}{l.unite && ` ${l.unite}`}
                        </span>
                      </span>
                    </dd>
                  )}
                </div>
              );
            })}
          </dl>
        </section>
      )}

      <section className="panneau" aria-labelledby="t-ind">
        <h3 id="t-ind">{plusieurs ? 'Qui fait mieux, et de combien' : 'Résultats de fin de cycle'}</h3>
        {plusieurs && <p className="discret"><span className="mieux"><b>✓</b></span> meilleur pour cette ligne · % : écart à la référence</p>}
        <div className="defile" tabIndex={0} role="region" aria-labelledby="t-ind">
          <table>
            <thead><tr><th scope="col">Indicateur</th>{plusieurs ? entetes : <th scope="col">Valeur</th>}</tr></thead>
            {grouper(data.indicateurs).map(([g, lignes]) => (
              <tbody key={g}>
                <tr className="groupe"><th scope="rowgroup" colSpan={data.resultats.length + 1}><span>{g}</span></th></tr>
                {lignes.map((l) => (
                  <tr key={l.cle}>
                    <th scope="row">{l.libelle}{l.unite && <span className="unite"> {l.unite}</span>}</th>
                    {l.valeurs.map((v, i) => {
                      const mieux = l.meilleur === data.resultats[i].id;
                      const ecart = l.ecarts_pct[i];
                      return (
                        <td key={data.resultats[i].id}>
                          <span className={mieux ? 'mieux' : undefined}>{mieux && <b aria-label="meilleur">✓ </b>}{nombre(v, l.chiffres)}</span>
                          {ecart !== null && <small>{pourcent(ecart)}</small>}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            ))}
          </table>
        </div>
      </section>

      {plusieurs && (
        <section className="panneau" aria-labelledby="t-ent">
          <h3 id="t-ent">Réglages qui changent</h3>
          {data.entrees.length === 0 ? <p className="discret">Tous les réglages sont identiques.</p> : (
            <>
              {data.entrees.length > 1 && <p className="discret">Plusieurs réglages changent à la fois : l’écart mélange leurs effets.</p>}
              <div className="defile" tabIndex={0} role="region" aria-labelledby="t-ent">
                <table>
                  <thead><tr><th scope="col">Réglage</th>{entetes}</tr></thead>
                  <tbody>
                    {data.entrees.map((e, k) => (
                      <tr key={`${k} ${e.libelle}`}><th scope="row">{e.libelle}</th>{e.valeurs.map((v, i) => <td key={data.resultats[i].id}>{v}</td>)}</tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </section>
      )}

      {data.bilans.length > 0 && (
        <section className="panneau" aria-labelledby="t-bil">
          <h3 id="t-bil">Bilans du cycle</h3>
          <p className="discret">Aliment, floc, boues, eau et énergie, du premier au dernier jour.</p>
          <div className="defile" tabIndex={0} role="region" aria-labelledby="t-bil">
            <table>
              <thead><tr><th scope="col">Bilan</th>{plusieurs ? entetes : <th scope="col">Valeur</th>}</tr></thead>
              <tbody>
                {data.bilans.map((b) => (
                  <tr key={`${b.libelle} ${b.unite}`}>
                    <th scope="row">{b.libelle}<span className="unite"> {b.unite}</span></th>
                    {b.valeurs.map((v, i) => <td key={data.resultats[i].id}>{nombre(v, b.unite === 'nombre' ? 0 : 1)}</td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <div className="reglages">
        <h2 className="titre-md">Courbes</h2>
        <label className="bascule">
          Moyenne par jour
          <input type="checkbox" role="switch" checked={journalier} onChange={(e) => changer({ journalier: e.target.checked })} />
        </label>
      </div>
      {FAMILLES.map(([famille, debut]) => {
        const siennes = Object.entries(data.courbes_disponibles).filter(([cle]) => (debut ? cle.startsWith(debut) : !cle.includes('.')));
        return siennes.length > 0 && (
          <div key={famille} className="puces" role="group" aria-label={`Courbes : ${famille}`}>
            <span className="famille">{famille}</span>
            {siennes.map(([cle, lib]) => {
              const actif = courbes.includes(cle);
              return (
                <button key={cle} className="puce filtre" aria-pressed={actif}
                  onClick={() => changer({ courbes: actif ? courbes.filter((c) => c !== cle) : [...courbes, cle] })}>
                  {lib.replace(/ \(.*\)$/, '')}
                </button>
              );
            })}
          </div>
        );
      })}
      {!journalier && <p className="discret">Tous les points : on voit le cycle jour et nuit, donc les minimums d’oxygène.</p>}
      {data.courbes.map((c) => <GraphiqueCourbe key={c.cle} courbe={c} places={places} noms={Object.fromEntries(data.resultats.map((r) => [r.id, r.nom]))} />)}
    </>
  );
}
