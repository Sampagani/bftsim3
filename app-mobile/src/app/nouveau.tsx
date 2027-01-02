/* Nouveau bassin (I03–I04) : les questions simples de `/api/fiche`, une étape par groupe ; les
 * réglages techniques partent avec la valeur proposée, sans être montrés. Brouillon gardé sur le
 * téléphone, fautes (locales ou refus 422 du serveur) sous le bon champ. */
import AsyncStorage from '@react-native-async-storage/async-storage';
import { router } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { Text, View } from 'react-native';

import { appel, ChampFiche, ErreurApi, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { CLES } from '@/lib/cles';
import { ecrireBrouillon, etapesDuSchema, fautesDuGroupe, fautesServeur, lireBrouillon, questionsSimples, TECHNIQUES, ValeursFiche } from '@/lib/ficheBassin';
import { retourOu } from '@/lib/navigation';
import { lireFiche } from '@/lib/validation';
import { relireBassin } from '@/requetes';
import { useCfg } from '@/session';
import { texte } from '@/theme';
import { Button, Card, Chargement, Choix, Discret, Field, Info, Interrupteur, ProgressBar, Section, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

function valeurInitiale(ch: ChampFiche): string | boolean {
  if (ch.type === 'booleen') return !!ch.defaut;
  return ch.defaut === null || ch.defaut === undefined ? '' : String(ch.defaut).replace('.', ',');
}

export default function Nouveau() {
  const cfg = useCfg();
  const c = useCouleurs();
  const toast = useToast();
  const fiche = useLecture<ChampFiche[]>('/fiche');
  const schema = fiche.donnees ?? null;
  const questions = useMemo(() => questionsSimples(schema ?? []), [schema]);
  const groupes = useMemo(() => etapesDuSchema(questions), [questions]);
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
  const allerA = (i: number) => setEtape(Math.max(0, Math.min(groupes.length - 1, i)));
  /** Première étape qui contient une faute. */
  const etapeDe = (f: Record<string, string>) => groupes.findIndex((g) => questions.some((ch) => ch.groupe === g && f[ch.cle]));

  const suivant = () => {
    const f = fautesDuGroupe(questions, groupes[etape], v);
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
  const dernier = etape === groupes.length - 1;
  const g = groupes[etape];

  return (
    <Ecran titre="Nouveau bassin" retour={() => retourOu(router)}>
      {erreurFiche && !schema ? <Urgence titre="Fiche indisponible">{erreurFiche}</Urgence> : null}
      {!schema || repris === null ? (!erreurFiche ? <Chargement /> : null) : (
        <>
          {repris ? (
            <Info>
              Brouillon repris : vos valeurs sont gardées sur ce téléphone jusqu’à la création du bassin.
              <Text onPress={toutEffacer} accessibilityRole="button" style={{ color: c.secondary, textDecorationLine: 'underline' }}> Tout effacer</Text>
            </Info>
          ) : etape === 0 ? (
            <Info>Répondez avec les chiffres de votre ferme. Les réglages techniques sont remplis pour vous. Une fois calculé, le plan ne change plus.</Info>
          ) : null}
          <View style={{ gap: 8 }}>
            <View testID="nouveau-etape"><Discret>Étape {etape + 1} sur {groupes.length}</Discret></View>
            <ProgressBar part={(etape + 1) / groupes.length} libelle="Étapes du formulaire" />
          </View>
          <Section>{g}</Section>
          <Card style={{ gap: 16 }}>
            {questions.filter((ch) => ch.groupe === g).map((ch) => {
              const faute = fautes[ch.cle];
              if (ch.type === 'booleen') return <Interrupteur key={ch.cle} libelle={ch.libelle} valeur={!!v[ch.cle]} onChange={(x) => changer(ch.cle, x)} />;
              if (ch.type === 'choix' && ch.choix)
                return (
                  <View key={ch.cle} style={{ gap: 4 }}>
                    <Choix libelle={ch.libelle} options={ch.choix} valeur={String(v[ch.cle] ?? '')} onChange={(x) => changer(ch.cle, x)} />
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
          {refus ? <Urgence titre="Bassin pas créé">{refus}</Urgence> : null}
          {dernier ? (
            <Button testID="nouveau-creer" titre="Créer le bassin et calculer le plan" onPress={creer} chargement={envoi} />
          ) : (
            <Button testID="nouveau-suivant" titre={`Suivant : ${groupes[etape + 1]}`} onPress={suivant} />
          )}
          {etape > 0 ? <Button testID="nouveau-precedent" genre="secondaire" titre="Précédent" onPress={() => allerA(etape - 1)} /> : null}
        </>
      )}
    </Ecran>
  );
}
