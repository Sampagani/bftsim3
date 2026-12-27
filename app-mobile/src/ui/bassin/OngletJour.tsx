/* Onglet « Aujourd'hui » du détail d'un bassin : consignes, prévu, saisie des mesures. */
import { useState } from 'react';
import { Text, View } from 'react-native';

import { Comparaison, ConsigneQuantite, ErreurApi, Journee, MesureSchema, ResumeBassin } from '@/api';
import { useLecture, useReperes } from '@/lecture';
import { reponsesLocales, saisieLocale } from '@/lib/journal';
import { avecUnite, dateLongue, nombre, quand } from '@/lib/format';
import { chuteDuFloc, depassements, flocParJour, mesuresParJour, nh3Libre, sauts } from '@/lib/seuils';
import { lireMesures } from '@/lib/validation';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Chargement, Confirmer, DayNav, Discret, Field, Filet, Info, MessageCard, Section, Toast, Urgence, ValueGrid, Vigilance } from '@/ui/composants';
import { useCouleurs } from '@/ui/theme';

const CONSIGNES: [ConsigneQuantite, string, string][] = [
  ['carbone_kg', 'Carbone à ajouter', 'kg'], ['bicarbonate_kg', 'Bicarbonate à ajouter', 'kg'],
  ['purge_m3', 'Purge des boues', 'm³'],
  ['echange_m3', 'Renouvellement d’eau', 'm³'], ['curage_m3', 'Curage du fond', 'm³'],
  ['sel_kg', 'Sel à ajouter', 'kg'], ['phosphore_g', 'Phosphore à ajouter', 'g P'],
];
const PREVUS: [string, string, string, number][] = [
  ['poids_moyen', 'Poids moyen', 'g', 1], ['o2', 'Oxygène', 'mg/L', 1], ['tan', 'TAN', 'mg N/L', 2],
  ['no2', 'Nitrite', 'mg N/L', 2], ['tss', 'MES', 'mg/L', 0], ['ph', 'pH', '', 2], ['temp', 'Température', '°C', 1],
];

export function OngletJour({ info, j, setJ }: { info: ResumeBassin; j: number; setJ: (j: number) => void }) {
  const c = useCouleurs();
  const { cfg, ajouterSaisie, journal, repondreMessage } = useSession();
  const bassin = info.bassin;
  const lecture = useLecture<Journee>(`/bassins/${encodeURIComponent(bassin)}/jour/${j}`);
  // Groupes des grandeurs et repères d'alerte : du serveur, gardés en cache (pas de seuil en dur).
  const schema = useLecture<MesureSchema[]>('/mesures').donnees ?? [];
  const { reperes } = useReperes();
  const reel = useLecture<Comparaison>(`/bassins/${encodeURIComponent(bassin)}/comparaison`).donnees?.reel;
  const d = lecture.donnees ?? null;
  const ancien = lecture.ancien;
  const [saisie, setSaisie] = useState<Record<string, string>>({});
  const [remarque, setRemarque] = useState('');
  const [retour, setRetour] = useState<{ genre: 'ok' | 'attente' | 'erreur'; texte: string } | null>(null);
  const [envoi, setEnvoi] = useState(false);
  const [doutes, setDoutes] = useState<string[]>([]);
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

  const enregistrer = async (sur = false) => {
    if (!cfg) return;
    setDoutes([]);
    const { valeurs, fautes } = lireMesures(d.prelevements, saisie);
    if (fautes.length) {
      setRetour({ genre: 'erreur', texte: fautes.join('\n') });
      return;
    }
    // Valeur très loin de la mesure d'avant : faute de frappe ? On demande avant de l'enregistrer.
    const etranges = sur || !reel ? [] : sauts(valeurs, mesuresParJour(reel as Record<string, [number, number][]>), d.j);
    if (etranges.length) {
      setDoutes(etranges);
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

  // J11 : la réponse au conseiller passe par le journal (marche hors ligne, part avec le réseau).
  const suiteMessage = async (mid: number, statut: 'lu' | 'fait', reponse: string) => {
    try {
      await repondreMessage(bassin, j, { message: mid, statut, reponse });
      await lecture.rafraichir().catch(() => undefined);
    } catch (e) {
      setRetour({ genre: 'erreur', texte: e instanceof Error ? e.message : String(e) });
    }
  };
  const repondus = reponsesLocales(journal, bassin);

  const ch = d.consignes;
  const autres = ch ? CONSIGNES.filter(([k]) => ch[k]) : [];
  // Saisie par groupe (ordre de `/api/mesures`), puis contrôle immédiat des valeurs déjà lisibles.
  const groupeDe = new Map(schema.map((m) => [m.cle, m.groupe]));
  const groupes: [string, typeof d.prelevements][] = [];
  for (const m of d.prelevements) {
    const g = groupeDe.get(m.cle) ?? 'À noter';
    const deja = groupes.find(([x]) => x === g);
    if (deja) deja[1].push(m);
    else groupes.push([g, [m]]);
  }
  const lues = lireMesures(d.prelevements, saisie).valeurs;
  const nh3 = lues.tan !== undefined && lues.ph !== undefined && lues.temp !== undefined ? nh3Libre(lues.tan, lues.ph, lues.temp) : null;
  const groupeNh3 = groupeDe.get('tan') ?? null;
  const alertes = depassements(lues, { ...reperes, ...(d.reperes ?? {}) });
  // K10 : chute du floc d'après la semaine passée et la saisie en cours ; pas en double si le serveur l'a déjà dite.
  const chute = reel ? chuteDuFloc(flocParJour(reel, d.j, lues), d.j) : null;
  const dejaDite = chute !== null && [...d.actions_alerte, ...(d.rappels ?? []), ...d.alertes].some((t) => t.includes('floc s’effondre') || t.includes("floc s'effondre"));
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
        <MessageCard key={m.id} quand={quand(m.cree_le)} texteMessage={m.texte} lu={m.statut === 'lu' || repondus.has(m.id)} reponseDeja={m.reponse ?? repondus.get(m.id) ?? null} onSuite={(st, rep) => suiteMessage(m.id, st, rep)} />
      ))}
      {d.alertes.length ? <Vigilance titre="Vigilance">{d.alertes.join('\n')}</Vigilance> : null}
      {chute && !dejaDite ? <View testID="jour-chute-floc"><Urgence titre="Floc">{chute}</Urgence></View> : null}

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
            {groupes.map(([groupe, liste], gi) => (
              <View key={groupe} style={{ gap: 16 }}>
                {gi ? <Filet /> : null}
                <Text style={[texte.labelSm, { color: c.onSurfaceVariant, textTransform: 'uppercase' }]}>{groupe}</Text>
                {liste.map((m) => {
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
                {groupe === groupeNh3 && nh3 !== null ? (
                  <View testID="jour-nh3" accessible accessibilityLabel={`NH₃ libre calculé : ${nombre(nh3, 3)} milligrammes d’azote par litre`}>
                    <ValueGrid lignes={[['NH₃ libre (calculé : TAN, pH, T)', avecUnite(nh3, 'mg N/L', 3)]]} />
                  </View>
                ) : null}
              </View>
            ))}
            <Filet />
            <Field libelle="Remarque" aide="ce que vous avez fait autrement, ce que vous avez vu" value={remarque} onChangeText={setRemarque} multiline maxLength={1000} />
          </Card>
          {alertes.length ? (
            <View testID="jour-alerte-seuil">
              <Urgence titre="Seuil dépassé">{alertes.map((a) => a.texte).join('\n') + '\nAgissez sans attendre l’envoi : renforcez l’aération ou suivez la consigne d’alerte.'}</Urgence>
            </View>
          ) : null}
          <Button titre="Enregistrer" onPress={() => void enregistrer()} chargement={envoi} testID="jour-enregistrer" />
          <Confirmer visible={doutes.length > 0} testID="jour-doute" titre="Êtes-vous sûr ?" confirmer="Oui, enregistrer" annuler="Corriger" onConfirmer={() => void enregistrer(true)} onAnnuler={() => setDoutes([])}>
            {`Très différent de la mesure d’avant :\n${doutes.join('\n').replace(/(\d)\.(\d)/g, '$1,$2')}`}
          </Confirmer>
        </View>
      ) : null}
    </>
  );
}
