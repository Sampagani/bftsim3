/* Saisie des mesures d'un jour (écran « Mesurer »). Les consignes et les messages sont sur la page du bassin. */
import { useState } from 'react';
import { Text, View } from 'react-native';

import { Comparaison, ErreurApi, Journee, MesureSchema, ResumeBassin } from '@/api';
import { useLecture, useReperes } from '@/lecture';
import { saisieLocale } from '@/lib/journal';
import { avecUnite, dateLongue, nombre } from '@/lib/format';
import { chuteDuFloc, depassements, flocParJour, mesuresParJour, nh3Libre, sauts } from '@/lib/seuils';
import { lireMesures } from '@/lib/validation';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Chargement, Confirmer, DayNav, Field, Filet, Section, Toast, Urgence, ValueGrid, Vigilance } from '@/ui/composants';
import { useCouleurs } from '@/ui/theme';

export function Mesures({ info, j, setJ }: { info: ResumeBassin; j: number; setJ: (j: number) => void }) {
  const c = useCouleurs();
  const { cfg, ajouterSaisie, journal } = useSession();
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
      {ancien ? <Vigilance titre="Données du téléphone">Pas de réseau : voici les dernières valeurs connues pour ce jour.</Vigilance> : null}

      {d.actions_alerte.map((a, i) => <Urgence key={'a' + i} titre="Urgence">{a}</Urgence>)}
      {chute && !dejaDite ? <View testID="jour-chute-floc"><Urgence titre="Floc">{chute}</Urgence></View> : null}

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
