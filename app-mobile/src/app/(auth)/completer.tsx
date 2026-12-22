/* Compléter mon profil, après la première connexion Google : on reprend du compte Google le
 * nom, l'adresse e-mail et la photo ; on ajoute le téléphone (vérifié par un code SMS à
 * 6 chiffres envoyé par Supabase) et la position du téléphone (demandée et lue automatiquement). */
import { Image } from 'expo-image';
import { router, useLocalSearchParams } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Text, View } from 'react-native';

import { usePositionAuto } from '@/position';
import { messageErreur } from '@/lib/erreurs';
import { exemple, numeroInternational, numeroLisible, Pays, PAYS, paysDuNumero, paysParDefaut } from '@/lib/telephone';
import { avecDelai, demanderCodeTelephone, lireProfil, modifierProfil, Profil, verifierCodeTelephone } from '@/supabase';
import { texte } from '@/theme';
import { Button, Card, Chargement, Choix, Discret, Field, Info, Section, StatusChip, T, Toast, Urgence } from '@/ui/composants';
import { CodeSms } from '@/ui/code';
import { Ecran } from '@/ui/ecran';
import { CartePosition } from '@/ui/position';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

const ATTENTE_RENVOI_S = 60;

const CHOIX_PAYS: [Pays, string][] = [['DZ', `${PAYS.DZ.nom} +${PAYS.DZ.indicatif}`], ['TN', `${PAYS.TN.nom} +${PAYS.TN.indicatif}`], ['autre', 'Autre pays']];

type Etape = 'numero' | 'code';

export default function Completer() {
  const c = useCouleurs();
  // suite : '/' (accueil), '/lier' (compte à relier à une ferme) ou 'retour' (depuis le profil).
  const { suite = '/' } = useLocalSearchParams<{ suite?: string }>();
  const [profil, setProfil] = useState<Profil | null>(null);
  const [charge, setCharge] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);
  const [occupe, setOccupe] = useState<string | null>(null);

  const [changer, setChanger] = useState(false);
  const [etape, setEtape] = useState<Etape>('numero');
  const [pays, setPays] = useState<Pays>(paysParDefaut());
  const [saisie, setSaisie] = useState('');
  const [numero, setNumero] = useState('');
  const [code, setCode] = useState('');
  const [codeFaux, setCodeFaux] = useState(false);
  const [renvoi, setRenvoi] = useState(0);

  // Position : demandée et lue automatiquement à l'ouverture de l'écran, puis gardée dans le profil.
  const pos = usePositionAuto(async (p) => {
    await avecDelai(modifierProfil({ position_lat: p.lat, position_lng: p.lng, position_le: new Date().toISOString() }));
  });

  const charger = useCallback(async () => {
    try {
      const pr = await avecDelai(lireProfil());
      setProfil(pr);
      if (pr?.telephone) setPays(paysDuNumero(pr.telephone));
    } catch (e) {
      setErreur(messageErreur(e));
    } finally {
      setCharge(true);
    }
  }, []);

  useEffect(() => {
    // charger() ne modifie l'état qu'après la réponse de Supabase (après un await).
    // eslint-disable-next-line react-hooks/set-state-in-effect
    charger();
  }, [charger]);

  // Compte à rebours avant de pouvoir redemander un code.
  useEffect(() => {
    if (renvoi <= 0) return;
    const t = setTimeout(() => setRenvoi(renvoi - 1), 1000);
    return () => clearTimeout(t);
  }, [renvoi]);

  const faire = async (quoi: string, action: () => Promise<string | void>) => {
    setErreur(null);
    setOk(null);
    setOccupe(quoi);
    try {
      const t = await avecDelai(action(), 30000);
      if (t) setOk(t);
    } catch (e) {
      setErreur(messageErreur(e));
    } finally {
      setOccupe(null);
    }
  };

  const envoyer = () =>
    faire('envoi', async () => {
      const n = numeroInternational(saisie || numero, pays);
      await demanderCodeTelephone(n);
      setNumero(n);
      setCode('');
      setCodeFaux(false);
      setEtape('code');
      setRenvoi(ATTENTE_RENVOI_S);
    });

  const verifier = (valeur = code) =>
    faire('code', async () => {
      try {
        await verifierCodeTelephone(numero, valeur);
      } catch (e) {
        setCodeFaux(true);
        throw e;
      }
      await charger();
      setChanger(false);
      setEtape('numero');
      setSaisie('');
      return 'Numéro vérifié.';
    });

  const continuer = () => {
    if (suite === 'retour') router.back();
    else router.replace(suite === '/lier' ? '/lier' : '/');
  };

  if (!charge) return <Ecran titre="Votre profil"><Chargement /></Ecran>;

  const verifie = !!profil?.telephone_verifie_le;
  const aPosition = profil?.position_lat != null && profil.position_lng != null;
  const saisieTelephone = !verifie || changer;

  return (
    <Ecran titre="Votre profil" retour={suite === 'retour' ? () => router.back() : undefined}>
      <Info>Votre conseiller s’en sert pour vous joindre et situer votre ferme. Rien n’est partagé en dehors de BFTSim.</Info>
      {erreur && !codeFaux ? <Urgence titre="À corriger">{erreur}</Urgence> : null}

      <Section>Compte Google</Section>
      <Card style={{ flexDirection: 'row', alignItems: 'center', gap: 14 }}>
        <View style={{ width: 56, height: 56, borderRadius: 28, overflow: 'hidden', backgroundColor: c.secondaryContainer, alignItems: 'center', justifyContent: 'center' }}>
          {profil?.photo_google ? (
            <Image source={{ uri: profil.photo_google }} style={{ width: 56, height: 56 }} contentFit="cover" accessibilityLabel="Photo du compte Google" />
          ) : (
            <I.Personne couleur={c.secondary} taille={26} />
          )}
        </View>
        <View style={{ flex: 1, gap: 2 }}>
          <T style={texte.titleMd}>{profil?.nom || 'Sans nom'}</T>
          <Discret>{profil?.email ?? ''}</Discret>
        </View>
        <I.G taille={20} />
      </Card>

      <Section>Téléphone</Section>
      <Card style={{ gap: 14 }}>
        {!saisieTelephone ? (
          <>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
              <Text style={[texte.monoInput, { color: c.onSurface, flex: 1 }]}>{numeroLisible(profil?.telephone)}</Text>
              <StatusChip etat="stable">vérifié</StatusChip>
            </View>
            <Button genre="tertiaire" titre="Changer de numéro" onPress={() => setChanger(true)} style={{ alignSelf: 'flex-start' }} />
          </>
        ) : etape === 'numero' ? (
          <>
            <Choix libelle="Pays" options={CHOIX_PAYS} valeur={pays} onChange={(k) => setPays(k as Pays)} testID="completer-pays" />
            <Field
              libelle="Numéro de téléphone"
              aide="un code vous sera envoyé par SMS"
              placeholder={exemple(pays)}
              testID="completer-numero"
              value={saisie}
              onChangeText={setSaisie}
              keyboardType="phone-pad"
              inputMode="tel"
              autoComplete="tel"
              textContentType="telephoneNumber"
              maxLength={20}
              onSubmitEditing={envoyer}
            />
            <Button testID="completer-envoyer" genre="fonce" titre="Recevoir le code par SMS" onPress={envoyer} chargement={occupe === 'envoi'} desactive={!saisie.trim()} />
            {verifie ? <Button genre="tertiaire" titre="Garder mon numéro actuel" onPress={() => setChanger(false)} /> : null}
          </>
        ) : (
          <>
            <T>
              Code envoyé au <Text style={texte.monoMd}>{numeroLisible(numero)}</Text>. Saisissez les 6 chiffres reçus par SMS.
            </T>
            <CodeSms
              valeur={code}
              erreur={codeFaux}
              desactive={occupe === 'code'}
              onChange={(v) => {
                setCode(v);
                setCodeFaux(false);
                if (v.length === 6) verifier(v);
              }}
            />
            {codeFaux && erreur ? <Text style={[texte.labelMd, { color: c.urgence, textAlign: 'center' }]}>{erreur}</Text> : null}
            <Button testID="completer-verifier" titre="Vérifier" onPress={() => verifier()} chargement={occupe === 'code'} desactive={code.length !== 6} />
            <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
              <Button genre="tertiaire" titre="Changer de numéro" onPress={() => setEtape('numero')} />
              <Button
                testID="completer-renvoyer"
                genre="tertiaire"
                titre={renvoi > 0 ? `Renvoyer (${renvoi} s)` : 'Renvoyer le code'}
                onPress={envoyer}
                desactive={renvoi > 0}
                chargement={occupe === 'envoi'}
              />
            </View>
          </>
        )}
      </Card>

      <Section>Ma position</Section>
      <CartePosition {...pos} enregistree={aPosition ? { lat: profil!.position_lat!, lng: profil!.position_lng! } : null} />

      {ok ? <Toast>{ok}</Toast> : null}
      <Button testID="completer-continuer" titre="Continuer" onPress={continuer} desactive={!verifie} icone={<I.Fleche couleur={c.onAccent} taille={18} />} />
      {!verifie ? <Button testID="completer-plus-tard" genre="tertiaire" titre="Plus tard" onPress={continuer} /> : null}
    </Ecran>
  );
}
