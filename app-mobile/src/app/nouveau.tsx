/* Nouveau bassin (I03–I04) : les questions simples de `/api/fiche`, trois par écran au plus ; les
 * réglages techniques partent avec la valeur proposée, sans être montrés. Brouillon gardé sur le
 * téléphone, fautes (locales ou refus 422 du serveur) sous le bon champ. */
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Image } from 'expo-image';
import { router } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { Text, useWindowDimensions, View } from 'react-native';

import { appel, ChampFiche, ErreurApi, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { CLES } from '@/lib/cles';
import { ecrireBrouillon, etapesDuFormulaire, fautesDesChamps, fautesServeur, lireBrouillon, questionsSimples, TECHNIQUES, ValeursFiche } from '@/lib/ficheBassin';
import { retourOu } from '@/lib/navigation';
import { lireFiche } from '@/lib/validation';
import { photosBassin } from '@/images';
import { relireBassin } from '@/requetes';
import { useCfg } from '@/session';
import { rayon, texte } from '@/theme';
import { Button, Card, Chargement, Choix, Discret, Field, Interrupteur, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { EnteteEtapes } from '@/ui/enteteEtapes';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

function valeurInitiale(ch: ChampFiche): string | boolean {
  if (ch.type === 'booleen') return !!ch.defaut;
  return ch.defaut === null || ch.defaut === undefined ? '' : String(ch.defaut).replace('.', ',');
}

/** Photo des étapes sans photo à elles (cycle, autres réglages). */
const PHOTO_DU_CYCLE = 'serre';

export default function Nouveau() {
  const cfg = useCfg();
  const c = useCouleurs();
  const petit = useWindowDimensions().height < 700;
  const toast = useToast();
  const fiche = useLecture<ChampFiche[]>('/fiche');
  const schema = fiche.donnees ?? null;
  const questions = useMemo(() => questionsSimples(schema ?? []), [schema]);
  const etapes = useMemo(() => etapesDuFormulaire(questions), [questions]);
  // Valeurs proposées par le serveur, puis ce que l'éleveur a changé (seul ceci va au brouillon).
  const [modifs, setModifs] = useState<ValeursFiche>({});
  const [etape, setEtape] = useState(0);
  const [repris, setRepris] = useState<boolean | null>(null); // null : brouillon pas encore relu
  const [fautes, setFautes] = useState<Record<string, string>>({});
  const [refus, setRefus] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState(false);

  const v = useMemo<ValeursFiche>(() => {
    const init: ValeursFiche = {};
    for (const ch of schema ?? []) init[ch.cle] = valeurInitiale(ch);
    return { ...init, ...modifs };
  }, [schema, modifs]);

  // Relit le brouillon une fois la fiche connue.
  useEffect(() => {
    if (!schema) return;
    let vivant = true;
    AsyncStorage.getItem(CLES.brouillonBassin)
      .then((t) => lireBrouillon(t, questions))
      .catch(() => null)
      .then((b) => {
        if (!vivant) return;
        if (b) {
          setModifs(b.modifs);
          setEtape(b.etape);
        }
        setRepris(!!b);
      });
    return () => {
      vivant = false;
    };
  }, [schema, questions]);

  // Enregistre le brouillon à chaque changement (quitter l'écran ou couper l'app ne perd rien).
  useEffect(() => {
    if (repris === null) return;
    const t = ecrireBrouillon(modifs, etape);
    (t ? AsyncStorage.setItem(CLES.brouillonBassin, t) : AsyncStorage.removeItem(CLES.brouillonBassin)).catch(() => undefined);
  }, [modifs, etape, repris]);

  const changer = (cle: string, x: string | boolean) => {
    setModifs((m) => ({ ...m, [cle]: x }));
    setFautes(({ [cle]: _, ...reste }) => reste);
  };
  const toutEffacer = () => {
    setModifs({});
    setEtape(0);
    setFautes({});
    setRefus(null);
    setRepris(false);
  };
  const allerA = (i: number) => setEtape(Math.max(0, Math.min(etapes.length - 1, i)));
  /** Première étape qui contient une faute. */
  const etapeDe = (f: Record<string, string>) => etapes.findIndex((e) => e.champs.some((ch) => f[ch.cle]));

  const suivant = () => {
    const f = fautesDesChamps(etapes[etape].champs, v);
    setFautes(f);
    if (!Object.keys(f).length) allerA(etape + 1);
  };

  const creer = async () => {
    if (!schema) return;
    const lu = lireFiche(schema, v);
    if (lu.fautes.length) {
      setFautes(lu.parChamp);
      allerA(etapeDe(lu.parChamp));
      return;
    }
    setRefus(null);
    setEnvoi(true);
    try {
      const b = await appel<ResumeBassin>(cfg, '/bassins', { method: 'POST', body: JSON.stringify(lu.fiche) });
      await AsyncStorage.removeItem(CLES.brouillonBassin).catch(() => undefined);
      relireBassin(cfg.serveur, b.bassin).catch(() => undefined);
      toast(`Bassin « ${b.nom} » créé : le plan est en calcul.`);
      router.replace({ pathname: '/bassin/[id]', params: { id: b.bassin } });
    } catch (e) {
      if (e instanceof ErreurApi && e.statut === 422) {
        const r = fautesServeur(schema, e.message);
        setFautes(r.parChamp);
        // Un refus sur un réglage technique n'a pas de champ à l'écran : il s'affiche en entier.
        const caches = schema.filter((ch) => TECHNIQUES.has(ch.cle) && r.parChamp[ch.cle]).map((ch) => `${ch.libelle} : ${r.parChamp[ch.cle]}`);
        const autres = [...r.autres, ...caches];
        setRefus(autres.length ? autres.join('\n') : null);
        const i = etapeDe(r.parChamp);
        if (i >= 0) allerA(i);
      } else setRefus(e instanceof ErreurApi ? e.message : 'Pas de réseau : le bassin n’est pas créé. Votre saisie est gardée ; réessayez quand le réseau revient.');
    } finally {
      setEnvoi(false);
    }
  };

  const erreurFiche = fiche.erreur ? (fiche.erreur instanceof ErreurApi ? fiche.erreur.message : 'Pas de réseau : la fiche ne peut pas être chargée.') : null;
  const dernier = etape === etapes.length - 1;
  const e = etapes[etape];

  if (!schema || repris === null || !e)
    return (
      <Ecran titre="Nouveau bassin" retour={() => retourOu(router)}>
        {erreurFiche ? <Urgence titre="Fiche indisponible">{erreurFiche}</Urgence> : <Chargement />}
      </Ecran>
    );

  return (
    <Ecran
      titre="Nouveau bassin"
      page={e.cle}
      entete={
        <EnteteEtapes
          testID="nouveau-etape"
          titre="Nouveau bassin"
          etape={etape + 1}
          total={etapes.length}
          retour={() => retourOu(router)}
        />
      }
      pied={
        <>
          {etape > 0 ? <Button testID="nouveau-precedent" genre="secondaire" titre="Précédent" onPress={() => allerA(etape - 1)} style={{ flex: 1 }} /> : null}
          {dernier ? (
            <Button testID="nouveau-creer" titre="Créer le bassin" onPress={creer} chargement={envoi} style={{ flex: 1.3 }} />
          ) : (
            <Button testID="nouveau-suivant" titre="Suivant" onPress={suivant} style={{ flex: 1.3 }} />
          )}
        </>
      }>
      {refus ? <Urgence titre="Bassin pas créé">{refus}</Urgence> : null}
      <Card style={{ gap: 16, paddingTop: 10 }}>
        {/* Photo bord à bord de la carte, comme l'image modèle ; plus basse sur un petit téléphone. */}
        <Image
          source={photosBassin[e.cle as keyof typeof photosBassin] ?? photosBassin[PHOTO_DU_CYCLE]}
          style={{ height: petit ? 84 : 130, marginHorizontal: -10, borderRadius: rayon.radiusMd }}
          contentFit="cover"
          transition={200}
          accessible={false}
        />
        <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface }]}>{e.titre}</Text>
        {e.champs.map((ch) => {
          const faute = fautes[ch.cle];
          if (ch.type === 'booleen') return <Interrupteur key={ch.cle} libelle={ch.libelle} valeur={!!v[ch.cle]} onChange={(x) => changer(ch.cle, x)} />;
          if (ch.type === 'choix' && ch.choix)
            return (
              <View key={ch.cle} style={{ gap: 4 }}>
                <Choix testID={`fiche-${ch.cle}`} libelle={ch.libelle} options={ch.choix} valeur={String(v[ch.cle] ?? '')} onChange={(x) => changer(ch.cle, x)} />
                {faute ? <Text accessibilityRole="alert" style={[texte.bodyMd, { color: c.texteErreur }]}>{faute}</Text> : null}
              </View>
            );
          const num = ch.type === 'nombre' || ch.type === 'entier';
          return (
            <Field
              key={ch.cle}
              testID={`fiche-${ch.cle}`}
              libelle={ch.libelle}
              aide={ch.aide || (ch.type === 'date' ? 'AAAA-MM-JJ' : undefined)}
              unite={ch.unite || undefined}
              nombreSaisi={num}
              erreur={faute}
              value={String(v[ch.cle] ?? '')}
              onChangeText={(x) => changer(ch.cle, x)}
              keyboardType={num ? (ch.type === 'entier' ? 'number-pad' : 'decimal-pad') : 'default'}
              inputMode={num ? (ch.type === 'entier' ? 'numeric' : 'decimal') : 'text'}
              maxLength={ch.type === 'texte' ? 60 : undefined}
            />
          );
        })}
      </Card>
      {repris ? (
        <Discret>
          Brouillon repris.
          <Text onPress={toutEffacer} accessibilityRole="button" style={{ color: c.secondary, textDecorationLine: 'underline' }}> Tout effacer</Text>
        </Discret>
      ) : etape === 0 ? (
        <Discret>Répondez avec les chiffres de votre ferme. Les réglages techniques sont remplis pour vous.</Discret>
      ) : null}
      {dernier ? <Discret>Le serveur calcule ensuite le plan. Une fois calculé, il ne change plus.</Discret> : null}
    </Ecran>
  );
}
