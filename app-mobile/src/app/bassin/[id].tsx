import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { appel, Comparaison, Consigne, ConsigneQuantite, ErreurApi, Journee, Plan, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { saisieLocale } from '@/lib/journal';
import { avecUnite, dateLongue, nombre, quand } from '@/lib/format';
import { lireMesures } from '@/lib/validation';
import { retourOu } from '@/lib/navigation';
import { useSession } from '@/session';
import { police, texte } from '@/theme';
import {
  Button, Card, Chargement, Choix, Discret, DayNav, Field, Filet, Info, MessageCard, ProgressBar,
  Section, StatusChip, Tabs, Toast, Urgence, ValueGrid, Vigilance,
} from '@/ui/composants';
import { Courbe } from '@/ui/courbe';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';

type Onglet = 'jour' | 'plan' | 'courbes';

const CONSIGNES: [ConsigneQuantite, string, string][] = [
  ['carbone_kg', 'Carbone à ajouter', 'kg'], ['purge_m3', 'Purge des boues', 'm³'],
  ['echange_m3', 'Renouvellement d’eau', 'm³'], ['curage_boues_kg', 'Curage du fond', 'kg'],
  ['sel_kg', 'Sel à ajouter', 'kg'], ['phosphore_g', 'Phosphore à ajouter', 'g P'],
];
const PREVUS: [string, string, string, number][] = [
  ['poids_moyen', 'Poids moyen', 'g', 1], ['o2', 'Oxygène', 'mg/L', 1], ['tan', 'TAN', 'mg N/L', 2],
  ['no2', 'Nitrite', 'mg N/L', 2], ['tss', 'MES', 'mg/L', 0], ['ph', 'pH', '', 2], ['temp', 'Température', '°C', 1],
];
const COURBES: [string, string][] = [
  ['poids_moyen', 'Poids'], ['aliment_kg', 'Aliment'], ['o2', 'O₂'], ['tan', 'TAN'], ['no2', 'Nitrite'],
  ['no3', 'Nitrate'], ['tss', 'MES'], ['alk', 'Alcalinité'], ['ph', 'pH'], ['temp', 'Temp.'],
];
const UNITES: Record<string, string> = {
  poids_moyen: 'g', aliment_kg: 'kg/j', o2: 'mg/L', tan: 'mg N/L', no2: 'mg N/L', no3: 'mg N/L', tss: 'mg/L', alk: 'mg CaCO₃/L', ph: '', temp: '°C',
};

export default function Bassin() {
  // j : jour à ouvrir (lien « Corriger » d'une saisie refusée, F07).
  const { id, j: jLien } = useLocalSearchParams<{ id: string; j?: string }>();
  const c = useCouleurs();
  const { cfg } = useSession();
  // B08 : tant que le plan est en calcul, relu toutes les 5 s (refetchInterval, plus de setTimeout).
  const lecture = useLecture<ResumeBassin>(`/bassins/${encodeURIComponent(id)}`, {
    refetchInterval: (d) => (d && (!d.plan || d.plan.statut === 'calcul') ? 5000 : false),
  });
  const info = lecture.donnees ?? null;
  const [onglet, setOnglet] = useState<Onglet>('jour');
  const [jChoisi, setJ] = useState<number | null>(jLien !== undefined && /^\d+$/.test(jLien) ? Number(jLien) : null);
  const j = jChoisi ?? (info ? Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1)) : null);
  const [faute, setFaute] = useState<string | null>(null);
  const erreur = faute ?? (lecture.erreur ? (lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ce bassin n’a pas encore été ouvert sur ce téléphone.') : null);

  const p = info?.plan;
  const relancer = async () => {
    if (!cfg) return;
    try {
      await appel(cfg, `/bassins/${encodeURIComponent(id)}/plan`, { method: 'POST' });
      setFaute(null);
      await lecture.rafraichir();
    } catch (e) {
      setFaute(e instanceof ErreurApi ? e.message : 'Pas de réseau : réessayez quand le réseau revient.');
    }
  };

  return (
    <Ecran titre={info?.nom ?? 'Bassin'} retour={() => retourOu(router)} repere={info && j !== null ? `J${j} / ${info.fiche.duree_j}` : undefined}>
      {erreur ? <Urgence titre="Problème">{erreur}</Urgence> : null}
      {!info && !erreur ? <Chargement /> : null}
      {info && (!p || p.statut === 'calcul') ? (
        <Card variante="info">
          <Text style={[texte.labelLg, { fontSize: 16, color: c.onSecondaryContainer }]}>Calcul du plan du cycle en cours</Text>
          <Discret>Environ une minute. Cet écran se met à jour tout seul.</Discret>
          <ProgressBar part={p?.progression ?? 0} />
        </Card>
      ) : null}
      {p?.statut === 'echec' ? (
        <Vigilance titre="Plan en échec">
          {(p.message ?? 'Le calcul du plan a échoué.') + '\n'}
          <Text onPress={relancer} accessibilityRole="button" style={{ fontFamily: police.sansDemi, textDecorationLine: 'underline' }}>Relancer le calcul</Text>
        </Vigilance>
      ) : null}
      {info ? (
        <Tabs<Onglet> onglets={[['jour', 'Aujourd’hui'], ['plan', 'Plan'], ['courbes', 'Courbes']]} actif={onglet} onChange={setOnglet} />
      ) : null}
      {info && j !== null && onglet === 'jour' ? <OngletJour key={`${j}-${info.plan?.statut ?? 'aucun'}`} info={info} j={j} setJ={setJ} /> : null}
      {info && onglet === 'plan' ? <OngletPlan bassin={info.bassin} /> : null}
      {info && onglet === 'courbes' ? <OngletCourbes bassin={info.bassin} /> : null}
    </Ecran>
  );
}

// ------------------------------------------------------------------ Aujourd'hui
function OngletJour({ info, j, setJ }: { info: ResumeBassin; j: number; setJ: (j: number) => void }) {
  const c = useCouleurs();
  const { cfg, ajouterSaisie, journal } = useSession();
  const bassin = info.bassin;
  const lecture = useLecture<Journee>(`/bassins/${encodeURIComponent(bassin)}/jour/${j}`);
  const d = lecture.donnees ?? null;
  const ancien = lecture.ancien;
  const [saisie, setSaisie] = useState<Record<string, string>>({});
  const [remarque, setRemarque] = useState('');
  const [retour, setRetour] = useState<{ genre: 'ok' | 'attente' | 'erreur'; texte: string } | null>(null);
  const [envoi, setEnvoi] = useState(false);
  // Formulaire rempli une fois, à la première réponse (ou au cache) ; une saisie du journal pas
  // encore acceptée l'emporte sur ce que le serveur connaît. (Mise à jour d'état pendant le rendu,
  // gardée par `rempli` : motif « état dérivé » de React.)
  const [rempli, setRempli] = useState(false);
  if (d && !rempli) {
    setRempli(true);
    const s: Record<string, string> = {};
    for (const [k, v] of Object.entries(d.saisi)) if (v !== null && v !== undefined) s[k] = String(v).replace('.', ',');
    const local = saisieLocale(journal, bassin, j);
    if (local) for (const [k, v] of Object.entries(local.valeurs)) s[k] = String(v).replace('.', ',');
    setSaisie(s);
    setRemarque(local?.remarque ?? '');
  }
  const echec = !d && lecture.erreur ? (lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ce jour n’a pas encore été ouvert sur ce téléphone.') : null;

  if (!d) return echec ? <Urgence titre="Chargement impossible">{echec}</Urgence> : <Chargement />;

  const enregistrer = async () => {
    if (!cfg) return;
    const { valeurs, fautes } = lireMesures(d.prelevements, saisie);
    if (fautes.length) {
      setRetour({ genre: 'erreur', texte: fautes.join('\n') });
      return;
    }
    setEnvoi(true);
    try {
      // Toute saisie entre d'abord au journal du téléphone, puis part si le réseau le permet.
      const sort = await ajouterSaisie(bassin, d.j, { valeurs, remarque });
      if (sort === 'envoyee') setRetour({ genre: 'ok', texte: 'Mesures enregistrées.' });
      else if (sort === 'attente') setRetour({ genre: 'attente', texte: 'Pas de réseau : la saisie est gardée sur le téléphone et partira toute seule.' });
      else setRetour({ genre: 'erreur', texte: `Le serveur refuse la saisie : ${sort.refus}. Corrigez puis enregistrez à nouveau.` });
    } catch (e) {
      setRetour({ genre: 'erreur', texte: e instanceof Error ? e.message : String(e) });
    } finally {
      setEnvoi(false);
    }
  };

  const suiteMessage = async (mid: number, statut: 'lu' | 'fait', reponse: string) => {
    if (!cfg) return;
    try {
      await appel(cfg, `/bassins/${encodeURIComponent(bassin)}/messages/${mid}`, { method: 'POST', body: JSON.stringify({ statut, reponse }) });
      await lecture.rafraichir();
    } catch (e) {
      setRetour({ genre: 'attente', texte: e instanceof ErreurApi ? e.message : 'Pas de réseau : réessayez quand le réseau revient.' });
    }
  };

  const ch = d.consignes;
  const autres = ch ? CONSIGNES.filter(([k]) => ch[k]) : [];
  const prevus = PREVUS.filter(([k]) => d.prevu[k] !== null && d.prevu[k] !== undefined);

  return (
    <>
      <DayNav
        j={d.j}
        duree={d.duree_d}
        date={dateLongue(d.date)}
        aujourdhui={d.j === info.jour}
        precedent={j > 0 ? () => setJ(j - 1) : undefined}
        suivant={j < d.duree_d - 1 ? () => setJ(j + 1) : undefined}
      />
      {retour?.genre === 'ok' ? <Toast>{retour.texte}</Toast> : null}
      {retour?.genre === 'attente' ? <Vigilance titre="Hors ligne">{retour.texte}</Vigilance> : null}
      {retour?.genre === 'erreur' ? <Urgence titre="À corriger">{retour.texte}</Urgence> : null}
      {ancien ? <Vigilance titre="Données du téléphone">Pas de réseau : voici les dernières consignes connues pour ce jour.</Vigilance> : null}

      {d.actions_alerte.map((a, i) => <Urgence key={'a' + i} titre="Urgence">{a}</Urgence>)}
      {(d.rappels ?? []).map((a, i) => <Vigilance key={'r' + i} titre="Rappel">{a}</Vigilance>)}
      {(d.messages ?? []).map((m) => (
        <MessageCard key={m.id} quand={quand(m.cree_le)} texteMessage={m.texte} lu={m.statut === 'lu'} reponseDeja={m.reponse} onSuite={(st, rep) => suiteMessage(m.id, st, rep)} />
      ))}
      {d.alertes.length ? <Vigilance titre="Vigilance">{d.alertes.join('\n')}</Vigilance> : null}

      {ch ? (
        <View style={{ gap: 8 }}>
          <Section>Ce qu’il faut faire</Section>
          <Card>
            <Discret>Aliment à distribuer</Discret>
            <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: 6, marginVertical: 2 }}>
              <Text style={[texte.bigNumber, { color: c.onSurface }]}>{nombre(ch.aliment_kg, 2)}</Text>
              <Text style={[texte.monoMd, { fontSize: 15, color: c.onSurfaceVariant }]}>kg</Text>
            </View>
            <Text style={[texte.monoMd, { color: c.onSurfaceVariant }]}>
              {ch.repas} × {avecUnite(ch.aliment_par_repas_kg, 'kg', 2)} · {ch.heures_repas.join(' · ')}
            </Text>
            {autres.length ? (
              <>
                <Filet />
                <ValueGrid
                  lignes={autres.map(([k, l, u]) => [k === 'carbone_kg' && ch.carbone_source ? `${l} (${ch.carbone_source})` : l, avecUnite(ch[k], u, 2)])}
                />
              </>
            ) : null}
            <Text style={[texte.bodyMd, { color: c.onSurfaceVariant, marginTop: 14 }]}>
              Consignes du plan théorique : si une mesure déclenche une alerte, suivez l’alerte d’abord. Notez toujours ce que vous avez réellement fait.
            </Text>
          </Card>
        </View>
      ) : !d.hors_cycle ? (
        <Info>Les consignes apparaîtront quand le plan sera calculé.</Info>
      ) : null}

      {prevus.length ? (
        <View style={{ gap: 8 }}>
          <Section>Ce que le modèle prévoit</Section>
          <Card>
            <ValueGrid lignes={prevus.map(([k, l, u, nd]) => [l, avecUnite(d.prevu[k], u, nd)])} />
          </Card>
        </View>
      ) : null}

      {d.prelevements.length ? (
        <View style={{ gap: 8 }}>
          <Section>À mesurer et à noter</Section>
          <Card style={{ gap: 16 }}>
            {d.prelevements.map((m) => {
              const pv = d.prevu[m.cle];
              return (
                <View key={m.cle} style={{ gap: 4 }}>
                  <Field
                    libelle={m.libelle}
                    aide={m.quand}
                    unite={m.unite || undefined}
                    nombreSaisi
                    testID={`mesure-${m.cle}`}
                    value={saisie[m.cle] ?? ''}
                    onChangeText={(x) => setSaisie({ ...saisie, [m.cle]: x })}
                    keyboardType="decimal-pad"
                    inputMode="decimal"
                  />
                  {pv !== null && pv !== undefined ? (
                    <Text style={[texte.monoMd, { fontSize: 12, color: c.onSurfaceVariant }]}>prévu {nombre(pv, 2)}</Text>
                  ) : null}
                </View>
              );
            })}
            <Field libelle="Remarque" aide="ce que vous avez fait autrement, ce que vous avez vu" value={remarque} onChangeText={setRemarque} multiline maxLength={1000} />
          </Card>
          <Button titre="Enregistrer" onPress={enregistrer} chargement={envoi} testID="jour-enregistrer" />
        </View>
      ) : null}
    </>
  );
}

// ------------------------------------------------------------------ Plan
function OngletPlan({ bassin }: { bassin: string }) {
  const c = useCouleurs();
  const lecture = useLecture<Plan>(`/bassins/${encodeURIComponent(bassin)}/plan`);
  const r = lecture.donnees ?? null;
  const erreur = lecture.erreur ? (lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau.') : null;
  if (erreur) return <Info>{erreur === 'pas de plan pour ce bassin' ? 'Le plan n’est pas encore prêt.' : erreur}</Info>;
  if (!r) return <Chargement />;
  if (!r.contenu) return <Info>Le plan n’est pas encore prêt.</Info>;
  const s = r.contenu.resume, poids = r.contenu.series.poids_moyen ?? [];
  const cs: Consigne[] = r.contenu.consignes; // quantités facultatives typées en nombres
  const semaines: [number, number, number, number | null][] = [];
  for (let w = 0; w * 7 < cs.length; w++) {
    const sem = cs.slice(w * 7, w * 7 + 7);
    semaines.push([
      w + 1,
      sem.reduce((a, x) => a + (x.aliment_kg || 0), 0),
      sem.reduce((a, x) => a + (x.carbone_kg || 0), 0),
      poids[Math.min(poids.length - 1, w * 7 + 7)] ?? null,
    ]);
  }
  const cell = [texte.monoMd, { color: c.onSurface, flex: 1, textAlign: 'right' as const }]; // chiffres alignés à droite, aussi en RTL
  const tete = [texte.labelMd, { color: c.onSurfaceVariant, flex: 1, textAlign: 'right' as const }];
  return (
    <>
      <View style={{ gap: 8 }}>
        <Section>Prévision de fin de cycle</Section>
        <Card style={{ gap: 14 }}>
          <View style={{ flexDirection: 'row', gap: 12 }}>
            {[['Survie', nombre(s.survie_pct, 1) + '\u202f%'], ['FCR', nombre(s.fcr, 2)]].map(([k, v], i) => (
              <View key={k} style={[{ flex: 1 }, i ? { borderStartWidth: 1, borderStartColor: c.surfaceContainerHigh, paddingStart: 12 } : null]}>
                <Text style={[texte.labelSm, { color: c.onSurfaceVariant, textTransform: 'uppercase' }]}>{k}</Text>
                <Text style={[texte.displayLgMobile, { color: c.onSurface }]}>{v}</Text>
              </View>
            ))}
          </View>
          <Filet />
          <ValueGrid
            lignes={[
              ['Poids moyen final', avecUnite(s.poids_final_g, 'g', 0)],
              ['Biomasse finale', avecUnite(s.biomasse_finale_kg, 'kg', 0)],
              ['Aliment total', avecUnite(s.aliment_total_kg, 'kg', 0)],
              [s.libelle_marge || 'Marge', nombre(s.marge, 0) + (s.monnaie ? '\u202f' + s.monnaie : '')],
            ]}
          />
        </Card>
        <Discret>
          Plan calculé le {(r.plan.pret_le || '').slice(0, 10)} et figé. Ce sont des valeurs théoriques d’un modèle pas encore validé sur votre ferme : vos mesures servent justement à le vérifier.
        </Discret>
      </View>
      <View style={{ gap: 8 }}>
        <Section>Semaine par semaine</Section>
        <Card>
          <View style={{ flexDirection: 'row', paddingBottom: 8, borderBottomWidth: 1, borderBottomColor: c.surfaceContainerHigh }}>
            <Text style={[...tete, { textAlign: 'left', flex: 0.8 }]}>Sem.</Text>
            <Text style={tete}>Aliment kg</Text>
            <Text style={tete}>Carbone kg</Text>
            <Text style={tete}>Poids g</Text>
          </View>
          {semaines.map(([w, al, cb, pf], i) => (
            <View key={w} style={{ flexDirection: 'row', paddingVertical: 8, borderBottomWidth: i < semaines.length - 1 ? 1 : 0, borderBottomColor: c.surfaceContainerHigh }}>
              <Text style={[...cell, { textAlign: 'left', flex: 0.8 }]}>{w}</Text>
              <Text style={cell}>{nombre(al, 1)}</Text>
              <Text style={cell}>{nombre(cb, 1)}</Text>
              <Text style={cell}>{nombre(pf, 0)}</Text>
            </View>
          ))}
        </Card>
      </View>
    </>
  );
}

// ------------------------------------------------------------------ Courbes
function OngletCourbes({ bassin }: { bassin: string }) {
  const c = useCouleurs();
  const lecture = useLecture<Comparaison>(`/bassins/${encodeURIComponent(bassin)}/comparaison`);
  const r = lecture.donnees ?? null;
  const [choix, setChoix] = useState('poids_moyen');
  const erreur = lecture.erreur ? (lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau.') : null;
  if (erreur) return <Urgence titre="Chargement impossible">{erreur}</Urgence>;
  if (!r) return <Chargement />;
  const prevu = r.prevu ? r.prevu[choix] ?? null : null;
  const reel = r.reel[choix] ?? [];
  const u = UNITES[choix];
  let ecart: string | null = null;
  if (prevu && reel.length) {
    const [jr, v] = reel[reel.length - 1];
    const pv = prevu[jr];
    if (pv !== null && pv !== undefined && Math.abs(pv) > 1e-9) {
      const e = (100 * (v - pv)) / pv;
      ecart = `Dernière mesure (jour ${jr}) : ${avecUnite(v, u, 2)} contre ${nombre(pv, 2)} prévu, soit ${e > 0 ? '+' : ''}${nombre(e, 0)}\u202f%.`;
    }
  }
  const libelle = COURBES.find(([k]) => k === choix)?.[1] ?? choix;
  return (
    <>
      <Choix libelle="Grandeur" options={COURBES} valeur={choix} onChange={setChoix} />
      <Card>
        {prevu || reel.length ? (
          <>
            <Courbe prevu={prevu} reel={reel} description={`${libelle} : courbe prévue et ${reel.length} mesure(s)`} />
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 16, marginTop: 6 }}>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                <View style={{ width: 16, height: 3, borderRadius: 2, backgroundColor: c.chartPlanned }} />
                <Discret>prévu (plan du jour 0)</Discret>
              </View>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: c.chartMeasured }} />
                <Discret>mesuré</Discret>
              </View>
            </View>
            {ecart ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant, marginTop: 8 }]}>{ecart}</Text> : null}
          </>
        ) : (
          <Discret>Rien à afficher pour l’instant.</Discret>
        )}
      </Card>
      {reel.length ? <StatusChip etat="stable">{reel.length} mesure{reel.length > 1 ? 's' : ''} saisie{reel.length > 1 ? 's' : ''}</StatusChip> : null}
    </>
  );
}
