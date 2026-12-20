/* Compléter mon profil, après la première connexion Google : on reprend du compte Google le
 * nom, l'adresse e-mail et la photo ; on ajoute le téléphone (vérifié par un code SMS à
 * 6 chiffres envoyé par Supabase) et la position du téléphone (lue une fois, sur demande). */
import { Image } from 'expo-image';
import { router, useLocalSearchParams } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Text, View } from 'react-native';

import { adresseDe, fx, positionActuelle } from '@/position';
import {
  avecDelai, demanderCodeTelephone, lireProfil, modifierProfil, numeroInternational, numeroLisible, Profil, verifierCodeTelephone,
} from '@/supabase';
import { texte } from '@/theme';
import { Button, Card, Chargement, Discret, Field, Info, Section, StatusChip, T, Toast, Urgence } from '@/ui/composants';
import { CodeSms } from '@/ui/code';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

const ATTENTE_RENVOI_S = 60;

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
  const [saisie, setSaisie] = useState('');
  const [numero, setNumero] = useState('');
  const [code, setCode] = useState('');
  const [codeFaux, setCodeFaux] = useState(false);
  const [renvoi, setRenvoi] = useState(0);
  const [adresse, setAdresse] = useState<string | null>(null);

  const charger = useCallback(async () => {
    try {
      setProfil(await avecDelai(lireProfil()));
    } catch (e) {
      setErreur(e instanceof Error ? e.message : String(e));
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
      setErreur(e instanceof Error ? e.message : String(e));
    } finally {
      setOccupe(null);
    }
  };

  const envoyer = () =>
    faire('envoi', async () => {
      const n = numeroInternational(saisie || numero);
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

  const position = () =>
    faire('position', async () => {
      const pos = await positionActuelle();
      const p = { lat: pos.coords.latitude, lng: pos.coords.longitude };
      await modifierProfil({ position_lat: p.lat, position_lng: p.lng, position_le: new Date().toISOString() });
      await charger();
      setAdresse(await adresseDe(p));
      return 'Position enregistrée.';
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
            <Field
              libelle="Numéro de téléphone"
              aide="un code vous sera envoyé par SMS"
              placeholder="20 123 456"
              value={saisie}
              onChangeText={setSaisie}
              keyboardType="phone-pad"
              inputMode="tel"
              autoComplete="tel"
              textContentType="telephoneNumber"
              maxLength={20}
              onSubmitEditing={envoyer}
            />
            <Button genre="fonce" titre="Recevoir le code par SMS" onPress={envoyer} chargement={occupe === 'envoi'} desactive={!saisie.trim()} />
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
            <Button titre="Vérifier" onPress={() => verifier()} chargement={occupe === 'code'} desactive={code.length !== 6} />
            <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
              <Button genre="tertiaire" titre="Changer de numéro" onPress={() => setEtape('numero')} />
              <Button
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
      <Card style={{ gap: 12 }}>
        <T>Lue une seule fois, quand vous touchez le bouton : jamais en continu, jamais en arrière-plan.</T>
        {aPosition ? (
          <Discret>
            {fx(profil!.position_lat!)}, {fx(profil!.position_lng!)}
            {adresse ? ` · ${adresse}` : ''}
          </Discret>
        ) : null}
        <Button
          genre="secondaire"
          titre={aPosition ? 'Mettre à jour ma position' : 'Détecter ma position'}
          icone={<I.Cible couleur={c.onSurface} taille={18} />}
          onPress={position}
          chargement={occupe === 'position'}
        />
      </Card>

      {ok ? <Toast>{ok}</Toast> : null}
      <Button titre="Continuer" onPress={continuer} desactive={!verifie} icone={<I.Fleche couleur={c.onAccent} taille={18} />} />
      {!verifie ? <Button genre="tertiaire" titre="Plus tard" onPress={continuer} /> : null}
    </Ecran>
  );
}
