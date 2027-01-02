/* Saisie des mesures d'un jour, en pages courtes : l'eau, l'azote, le floc… puis la vérification et
 * l'enregistrement. On peut s'arrêter avant la fin et revenir plus tard (les morts se notent le soir). */
import { Image } from 'expo-image';
import { router, useFocusEffect } from 'expo-router';
import { useCallback, useMemo, useState } from 'react';
import { BackHandler, Text, useWindowDimensions, View } from 'react-native';

import { Comparaison, ErreurApi, Journee, ResumeBassin } from '@/api';
import { photosBassin } from '@/images';
import { useLecture, useReperes } from '@/lecture';
import { avecUnite, dateLongue } from '@/lib/format';
import { saisieLocale } from '@/lib/journal';
import { conseil, pagesDuJour } from '@/lib/pagesMesures';
import { chuteDuFloc, depassements, flocParJour, mesuresParJour, nh3Libre, sauts } from '@/lib/seuils';
import { lireMesures } from '@/lib/validation';
import { useSession } from '@/session';
import { rayon, texte } from '@/theme';
import { Button, Card, Chargement, Choix, Confirmer, Discret, Field, Urgence, ValueGrid, Vigilance } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { EnteteEtapes, EnteteFixe } from '@/ui/enteteFixe';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

import { CommentMesurer } from './CommentMesurer';

type Mesure = Journee['prelevements'][number];

const PHOTOS: Record<string, number> = {
  eau: photosBassin.eau, azote: photosBassin.produits, mineraux: photosBassin.charges, floc: photosBassin.entretien,
  pesee: photosBassin.poissons, journee: photosBassin.aliment, ajouts: photosBassin.bassin,
};

const phrase = (t: string) => (t ? `${t[0].toUpperCase()}${t.slice(1)}.` : '');

export function Mesures({ info, j }: { info: ResumeBassin; j: number }) {
  const c = useCouleurs();
  const petit = useWindowDimensions().height < 700;
  const toast = useToast();
  const { cfg, ajouterSaisie, journal } = useSession();
  const bassin = info.bassin;
  const lecture = useLecture<Journee>(`/bassins/${encodeURIComponent(bassin)}/jour/${j}`);
  const { reperes } = useReperes(); // seuils d'alerte : du serveur, gardés en cache
  const reel = useLecture<Comparaison>(`/bassins/${encodeURIComponent(bassin)}/comparaison`).donnees?.reel;
  const d = lecture.donnees ?? null;
  const pages = useMemo(() => pagesDuJour(d?.prelevements ?? []), [d]);
  const [etape, setEtape] = useState(0);
  const [saisie, setSaisie] = useState<Record<string, string>>({});
  const [remarque, setRemarque] = useState('');
  const [change, setChange] = useState(false); // quelque chose a été tapé et n'est pas enregistré
  const [ajouts, setAjouts] = useState<string[]>([]); // apports choisis dans la liste
  const [fautes, setFautes] = useState<Record<string, string>>({});
  const [doutes, setDoutes] = useState<{ textes: string[]; suite: 'page' | 'fin' | 'envoi' } | null>(null);
  const [surs, setSurs] = useState<string[]>([]); // valeurs étonnantes déjà confirmées
  const [refus, setRefus] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState(false);
  const [quitter, setQuitter] = useState(false);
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
    // Apports montrés d'emblée : déjà notés, conseillés par le plan, ou rappel du jour.
    setAjouts(d.prelevements.filter((m) => m.si_fait && (s[m.cle] !== undefined || m.rappel || conseil(m.cle, d.consignes) !== null)).map((m) => m.cle));
  }

  const partir = () => {
    if (router.canGoBack()) router.back();
    else router.replace({ pathname: '/bassin/[id]', params: { id: bassin } });
  };
  const retour = () => (change ? setQuitter(true) : partir());
  // Bouton retour d'Android : même question que la flèche de l'en-tête.
  useFocusEffect(
    useCallback(() => {
      if (!change) return;
      const ecoute = BackHandler.addEventListener('hardwareBackPress', () => {
        setQuitter(true);
        return true;
      });
      return () => ecoute.remove();
    }, [change]),
  );

  if (!d || !pages.length)
    return (
      <Ecran titre="Mesurer" entete={<EnteteFixe titre="Mesurer" repere={info.nom} retour={retour} />}>
        {d ? (
          <Vigilance titre="Rien à mesurer">Ce jour est hors du cycle.</Vigilance>
        ) : lecture.erreur ? (
          <Urgence titre="Chargement impossible">{lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ce jour n’a pas encore été ouvert sur ce téléphone.'}</Urgence>
        ) : <Chargement />}
      </Ecran>
    );

  const fin = pages.length; // dernière page : vérifier et enregistrer
  const page = etape < fin ? pages[etape] : null;
  const lues = lireMesures(d.prelevements, saisie).valeurs;

  const fautesDe = (mesures: readonly Mesure[]) => {
    const out: Record<string, string> = {};
    for (const m of mesures) {
      const f = lireMesures([m], saisie).fautes[0];
      if (f) out[m.cle] = f;
    }
    return out;
  };
  const allerA = (i: number) => {
    setRefus(null);
    setEtape(Math.max(0, Math.min(fin, i)));
  };
  /** Valeurs très loin de la mesure d'avant (faute de frappe ?), pas encore confirmées. */
  const etonnantes = (mesures: readonly Mesure[]) =>
    reel ? sauts(lireMesures(mesures, saisie).valeurs, mesuresParJour(reel as Record<string, [number, number][]>), d.j).filter((t) => !surs.includes(t)) : [];

  const changer = (cle: string, x: string) => {
    setSaisie((s) => ({ ...s, [cle]: x }));
    setFautes(({ [cle]: _, ...reste }) => reste);
    setChange(true);
  };

  /** Quitte la page vers la suivante ou vers la vérification, si ses valeurs sont bonnes. */
  const avancer = (suite: 'page' | 'fin') => {
    if (!page) return;
    const f = fautesDe(page.mesures);
    setFautes(f);
    if (Object.keys(f).length) return;
    const textes = etonnantes(page.mesures);
    if (textes.length) setDoutes({ textes, suite });
    else allerA(suite === 'fin' ? fin : etape + 1);
  };

  const enregistrer = async (sur = false) => {
    if (!cfg) return;
    setRefus(null);
    const f = fautesDe(d.prelevements);
    setFautes(f);
    const fautive = pages.findIndex((p) => p.mesures.some((m) => f[m.cle]));
    if (fautive >= 0) return allerA(fautive);
    const textes = sur ? [] : etonnantes(d.prelevements);
    if (textes.length) return setDoutes({ textes, suite: 'envoi' });
    setEnvoi(true);
    try {
      // Toute saisie entre d'abord au journal du téléphone, puis part si le réseau le permet.
      const sort = await ajouterSaisie(bassin, d.j, { valeurs: lues, remarque });
      if (sort === 'envoyee' || sort === 'attente') {
        toast(sort === 'envoyee' ? 'Mesures enregistrées.' : 'Pas de réseau : vos mesures sont gardées sur le téléphone et partiront toutes seules.', sort === 'envoyee' ? undefined : { genre: 'info' });
        partir();
      } else setRefus(`Le serveur refuse la saisie : ${sort.refus}. Corrigez puis enregistrez à nouveau.`);
    } catch (e) {
      setRefus(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  };

  const confirmerDoute = () => {
    if (!doutes) return;
    setSurs((s) => [...s, ...doutes.textes]);
    setDoutes(null);
    if (doutes.suite === 'envoi') void enregistrer(true);
    else allerA(doutes.suite === 'fin' ? fin : etape + 1);
  };

  // Contrôle immédiat : sur la page où la valeur est tapée, et toutes ensemble à la vérification.
  const surPage = (cle: string) => !page || page.mesures.some((m) => m.cle === cle);
  const alertes = depassements(lues, { ...reperes, ...(d.reperes ?? {}) }).filter((a) => surPage(a.cle === 'nh3_libre' ? 'tan' : a.cle));
  const nh3 = surPage('tan') && lues.tan !== undefined && lues.ph !== undefined && lues.temp !== undefined ? nh3Libre(lues.tan, lues.ph, lues.temp) : null;
  // K10 : chute du floc d'après la semaine passée et la saisie en cours ; pas en double si le serveur l'a déjà dite.
  const chute = reel && (surPage('imhoff') || surPage('tss')) ? chuteDuFloc(flocParJour(reel, d.j, lues), d.j) : null;
  const dejaDite = chute !== null && [...d.actions_alerte, ...(d.rappels ?? []), ...d.alertes].some((t) => t.includes('floc s’effondre') || t.includes("floc s'effondre"));

  const consigne = page?.consigne ? page.mesures.find((m) => m.cle === page.consigne)?.quand : undefined;
  const auxAjouts = page?.cle === 'ajouts';
  const champs = page ? (auxAjouts ? page.mesures.filter((m) => ajouts.includes(m.cle)) : page.mesures) : [];
  const resteAjouts = auxAjouts ? page.mesures.filter((m) => !ajouts.includes(m.cle)) : [];
  const sansPhoto = auxAjouts && champs.length > 2;
  const comment = page ? <CommentMesurer key={page.cle} cles={(champs.length ? champs : page.mesures).map((m) => m.cle)} /> : null;
  const notees = d.prelevements.filter((m) => lues[m.cle] !== undefined);

  /** Repère sous le champ : ce que le plan conseille ou prévoit, et le moment s'il est propre à la mesure. */
  const repereDe = (m: Mesure) => {
    const q = d.actions_alerte.length && m.cle === 'aliment' ? null : conseil(m.cle, d.consignes);
    const pv = d.prevu[m.cle];
    return [
      q !== null ? `Conseillé : ${avecUnite(q, m.unite, 2)}` : typeof pv === 'number' ? `Prévu : ${avecUnite(pv, m.unite, 2)}` : '',
      m.rappel || (!consigne && !auxAjouts) ? phrase(m.quand) : '',
    ].filter(Boolean).join('\n');
  };

  return (
    <Ecran
      titre="Mesurer"
      page={page?.cle ?? 'fin'}
      entete={<EnteteEtapes testID="mesurer-etape" titre="Mesurer" etape={etape + 1} total={fin + 1} retour={retour} />}
      fleches={{
        precedent: etape > 0 ? { testID: 'mesurer-precedent', libelle: 'Page précédente', onPress: () => allerA(etape - 1) } : null,
        suivant: page ? { testID: 'mesurer-suivant', libelle: 'Page suivante', onPress: () => avancer('page') } : null,
      }}
      pied={page ? undefined : <Button testID="jour-enregistrer" titre="Enregistrer" onPress={() => void enregistrer()} chargement={envoi} desactive={!notees.length && !remarque.trim()} style={{ flex: 1 }} />}>
      {refus ? <Urgence titre="Pas enregistré">{refus}</Urgence> : null}
      {etape === 0 ? d.actions_alerte.map((a, i) => <Urgence key={'a' + i} titre="Urgence">{a}</Urgence>) : null}
      {etape === 0 && lecture.ancien ? <Vigilance titre="Données du téléphone">Pas de réseau : voici les dernières valeurs connues pour ce jour.</Vigilance> : null}

      {alertes.length ? (
        <View testID="jour-alerte-seuil">
          <Urgence titre="Seuil dépassé">{alertes.map((a) => a.texte).join('\n') + '\nAgissez sans attendre l’envoi : renforcez l’aération ou suivez la consigne d’alerte.'}</Urgence>
        </View>
      ) : null}
      {chute && !dejaDite ? <View testID="jour-chute-floc"><Urgence titre="Floc">{chute}</Urgence></View> : null}

      {page ? (
        <Card style={{ gap: 14, paddingTop: sansPhoto ? 16 : 10 }}>
          {/* Pas de photo quand il y a beaucoup de champs : la page tiendrait mal à l'écran. */}
          {sansPhoto ? null : (
            <View>
              <Image source={PHOTOS[page.cle] ?? photosBassin.bassin} style={{ height: petit ? 64 : 84, marginHorizontal: -10, borderRadius: rayon.radiusMd }} contentFit="cover" transition={200} accessible={false} />
              <View style={{ position: 'absolute', end: 0, bottom: 0 }}>{comment}</View>
            </View>
          )}
          <View style={{ gap: 2 }}>
            <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface }]}>{page.titre}</Text>
            <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>
              {auxAjouts ? 'Quantité totale de la journée. Rien ajouté, rien retiré ? Passez.' : consigne ? phrase(consigne) : `Jour ${d.j}, ${dateLongue(d.date)}.`}
            </Text>
          </View>
          {sansPhoto ? comment : null}
          {champs.map((m) => {
            const repere = repereDe(m);
            return (
              <View key={m.cle} style={{ gap: 4 }}>
                <Field
                  libelle={m.libelle}
                  unite={m.unite || undefined}
                  nombreSaisi
                  erreur={fautes[m.cle]}
                  testID={`mesure-${m.cle}`}
                  value={saisie[m.cle] ?? ''}
                  onChangeText={(x) => changer(m.cle, x)}
                  keyboardType="decimal-pad"
                  inputMode="decimal"
                />
                {repere ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{repere}</Text> : null}
              </View>
            );
          })}
          {resteAjouts.length ? (
            <Choix testID="mesurer-ajout" libelle="Noter autre chose" options={resteAjouts.map((m) => [m.cle, m.libelle] as [string, string])} valeur="" onChange={(k) => setAjouts((l) => [...l, k])} />
          ) : null}
          {nh3 !== null ? (
            <View testID="jour-nh3" accessible accessibilityLabel={`NH₃ libre calculé : ${avecUnite(nh3, 'milligrammes d’azote par litre', 3)}`}>
              <ValueGrid lignes={[['NH₃ libre (calculé)', avecUnite(nh3, 'mg N/L', 3)]]} />
            </View>
          ) : null}
        </Card>
      ) : (
        <Card style={{ gap: 14 }}>
          <View style={{ gap: 2 }}>
            <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface }]}>Vérifiez, puis enregistrez</Text>
            <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{`Jour ${d.j}, ${dateLongue(d.date)}.`}</Text>
          </View>
          {notees.length ? <ValueGrid lignes={notees.map((m) => [m.libelle, avecUnite(lues[m.cle], m.unite === 'nombre' ? '' : m.unite, 2)])} /> : <Discret>Aucune mesure notée pour ce jour.</Discret>}
          <Field testID="mesurer-remarque" libelle="Remarque" aide="facultatif" value={remarque} onChangeText={(x) => { setRemarque(x); setChange(true); }} multiline maxLength={1000} />
        </Card>
      )}
      {page && change ? <Button testID="mesurer-terminer" genre="tertiaire" titre="Terminer maintenant" onPress={() => avancer('fin')} /> : null}
      {!page ? <Discret>Vous pourrez revenir aujourd’hui pour compléter ou corriger.</Discret> : null}

      <Confirmer visible={doutes !== null} testID="jour-doute" titre="Êtes-vous sûr ?" confirmer="Oui, c’est juste" annuler="Corriger" onConfirmer={confirmerDoute} onAnnuler={() => setDoutes(null)}>
        {`Très différent de la mesure d’avant :\n${(doutes?.textes ?? []).join('\n').replace(/(\d)\.(\d)/g, '$1,$2')}`}
      </Confirmer>
      <Confirmer visible={quitter} testID="mesurer-quitter" titre="Quitter sans enregistrer ?" confirmer="Quitter" annuler="Rester" danger onConfirmer={() => { setQuitter(false); partir(); }} onAnnuler={() => setQuitter(false)}>
        Les valeurs tapées seront perdues.
      </Confirmer>
    </Ecran>
  );
}
