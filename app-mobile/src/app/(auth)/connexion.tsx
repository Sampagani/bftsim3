import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useState } from 'react';
import { KeyboardAvoidingView, Pressable, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { adresse, ErreurApi, HorsLigne, verifierServeur } from '@/api';
import { messageErreur } from '@/lib/erreurs';
import { useSession } from '@/session';
import { Annule, avecDelai, googleDispo, lireProfil } from '@/supabase';
import { CLES, lire } from '@/stockage';
import { espace, rayon, texte } from '@/theme';
import { BoutonGoogle, Button, Confirmer, Field, Ou, Urgence, Vigilance } from '@/ui/composants';
import * as I from '@/ui/icones';
import { CartePhoto, Logo, MotMarque } from '@/ui/marque';
import { useCouleurs, useSombre } from '@/ui/theme';

/** Serveur proposé d'office (facultatif) : EXPO_PUBLIC_BFTSIM_SERVEUR dans .env. */
const SERVEUR_DEFAUT = process.env.EXPO_PUBLIC_BFTSIM_SERVEUR ?? '';

/** D03 : l'adresse mène-t-elle à un serveur BFTSim ? Rien n'est enregistré avant. */
async function controlerServeur(serveur: string): Promise<string | null> {
  try {
    await verifierServeur(serveur);
    return null;
  } catch (e) {
    if (e instanceof HorsLigne) return `Le serveur ne répond pas à l’adresse « ${serveur.trim()} ». Vérifiez-la et le réseau, puis réessayez.`;
    return messageErreur(e);
  }
}

export default function Connexion() {
  const c = useCouleurs();
  const sombre = useSombre();
  const { top: haut, bottom: bas } = useSafeAreaInsets();
  const { connecter, connecterGoogle, motifSortie } = useSession();
  // Lien donné par le conseiller : bftsim://connexion?serveur=…&code=…
  const p = useLocalSearchParams<{ serveur?: string; code?: string }>();
  const [serveur, setServeur] = useState<string>(p.serveur ?? SERVEUR_DEFAUT);
  const [modifServeur, setModifServeur] = useState(false);
  const [ouvert, setOuvert] = useState(!!p.code);
  const [code, setCode] = useState(p.code ?? '');
  const [erreur, setErreur] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState(false);
  const [envoiG, setEnvoiG] = useState(false);
  /** D06 : serveur proposé par un lien alors qu'un autre est déjà réglé sur ce téléphone. */
  const [lienAutreServeur, setLienAutreServeur] = useState<string | null>(null);

  // Dernier serveur utilisé sur ce téléphone. Un lien vers un autre serveur ne le remplace
  // pas sans accord : on garde l'ancien et on demande.
  useEffect(() => {
    lire(CLES.serveur).then((v) => {
      if (!v) return;
      if (!p.serveur) setServeur((x) => x || v);
      else if (adresse(p.serveur) !== adresse(v)) {
        setServeur(v);
        setCode('');
        setLienAutreServeur(p.serveur);
      }
    });
  }, [p.serveur]);

  const google = async () => {
    setErreur(null);
    if (!serveur.trim()) {
      setModifServeur(true);
      setErreur('Entrez d’abord l’adresse du serveur donnée par votre conseiller.');
      return;
    }
    setEnvoiG(true);
    try {
      const faute = await controlerServeur(serveur);
      if (faute) {
        setModifServeur(true);
        setErreur(faute);
        return;
      }
      const relie = await connecterGoogle(serveur);
      const suite = relie ? '/' : '/lier';
      // Téléphone pas encore vérifié : on propose de compléter le profil d'abord.
      const p = await avecDelai(lireProfil(), 8000).catch(() => null);
      if (p && !p.telephone_verifie_le) router.replace({ pathname: '/completer', params: { suite } });
      else router.replace(suite);
    } catch (e) {
      // Page Google fermée avant la fin (retour arrière, ou adresse de retour refusée par Supabase).
      if (e instanceof Annule) {
        setErreur('La connexion Google n’a pas abouti. Réessayez ; si cela recommence, vérifiez dans Supabase les adresses de retour (exp://** et bftsim://auth).');
        return;
      }
      setErreur(e instanceof ErreurApi && e.statut === 401 ? 'Le serveur n’a pas reconnu votre compte Google. Réessayez, ou utilisez votre code d’accès.' : messageErreur(e));
    } finally {
      setEnvoiG(false);
    }
  };

  const valider = async () => {
    setErreur(null);
    if (!serveur.trim()) {
      setModifServeur(true);
      setErreur('Entrez d’abord l’adresse du serveur donnée par votre conseiller.');
      return;
    }
    setEnvoi(true);
    try {
      const faute = await controlerServeur(serveur);
      if (faute) {
        setModifServeur(true);
        setErreur(faute);
        return;
      }
      await connecter(serveur, code);
      router.replace('/');
    } catch (e) {
      setErreur(messageErreur(e));
    } finally {
      setEnvoi(false);
    }
  };

  const serveurAffiche = serveur.trim().replace(/^https?:\/\//, '').replace(/\/$/, '');
  const codeOuvert = ouvert || !googleDispo;

  return (
    <View style={{ flex: 1, backgroundColor: c.surface }}>
      {/* D04 : « padding » aussi sur Android : l'app est bord à bord, la fenêtre ne se redimensionne plus pour le clavier (guide Expo « Keyboard handling »). */}
      <KeyboardAvoidingView style={{ flex: 1 }} behavior="padding">
        <ScrollView
          keyboardShouldPersistTaps="handled"
          contentContainerStyle={{
            paddingTop: haut + 24,
            paddingBottom: bas + 24,
            paddingHorizontal: espace.pageMargin,
            gap: espace.gutterLg,
            width: '100%',
            maxWidth: 480,
            alignSelf: 'center',
            flexGrow: 1,
          }}>
          <View style={{ alignItems: 'center', gap: 6 }}>
            <Logo />
            <MotMarque />
            <Text style={[texte.bodyMd, { color: c.onSurfaceVariant, textAlign: 'center', maxWidth: 280 }]}>
              Pilotez votre biofloc avec précision, de la simulation à la ferme.
            </Text>
          </View>

          <CartePhoto source={require('@/assets/images/accueil/ferme.webp')} description="Bassins ronds de biofloc sous serre, avec des tilapias rouges" ratio={16 / 9} />

          {motifSortie && !erreur ? <Vigilance titre="Vous avez été déconnecté">{motifSortie}</Vigilance> : null}
          {erreur ? <Urgence titre="Connexion impossible">{erreur}</Urgence> : null}

          {serveurAffiche && !modifServeur ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 4 }}>
              <Text style={[texte.labelSm, { color: c.onSurfaceVariant }]}>SERVEUR</Text>
              <Text style={[texte.monoMd, { color: c.onSurface, flex: 1 }]} numberOfLines={1}>
                {serveurAffiche}
              </Text>
              <Button titre="Modifier" genre="tertiaire" onPress={() => setModifServeur(true)} testID="connexion-serveur-modifier" />
            </View>
          ) : (
            <Field
              libelle="Adresse du serveur"
              aide="donnée par votre conseiller"
              placeholder="bftsim.ma-ferme.fr"
              value={serveur}
              onChangeText={setServeur}
              autoCapitalize="none"
              autoCorrect={false}
              keyboardType="url"
              inputMode="url"
              testID="connexion-serveur"
            />
          )}

          {googleDispo ? (
            <>
              <BoutonGoogle onPress={google} chargement={envoiG} desactive={envoi} />
              <Ou>OU</Ou>
            </>
          ) : null}

          <View style={{ backgroundColor: c.abysse, borderRadius: rayon.radiusLg, overflow: 'hidden', borderWidth: sombre ? 1 : 0, borderColor: c.outlineVariant }}>
            <Pressable
              testID="connexion-code-ouvrir"
              onPress={() => googleDispo && setOuvert(!ouvert)}
              disabled={!googleDispo}
              accessibilityRole={googleDispo ? 'button' : undefined}
              accessibilityState={googleDispo ? { expanded: codeOuvert } : undefined}
              style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 14, paddingHorizontal: 16, paddingVertical: 14, opacity: pressed ? 0.85 : 1 })}>
              <View style={{ width: 40, height: 40, borderRadius: 20, alignItems: 'center', justifyContent: 'center', backgroundColor: c.pastilleIcone }}>
                <I.Cle couleur={c.floc} taille={20} />
              </View>
              <View style={{ flex: 1, gap: 2 }}>
                <Text style={[texte.titleMd, { color: c.ecume }]}>Code d’accès</Text>
                <Text style={[texte.labelMd, { color: c.floc }]}>Donné par votre conseiller · hors-ligne dès la connexion</Text>
              </View>
              {googleDispo ? (
                <View style={{ transform: [{ rotate: codeOuvert ? '180deg' : '0deg' }] }}>
                  <I.Bas couleur={c.ecume} taille={20} />
                </View>
              ) : null}
            </Pressable>
            {codeOuvert ? (
              <View style={{ backgroundColor: c.surfaceContainer, margin: 6, marginTop: 0, padding: 14, gap: 14, borderRadius: rayon.radiusMd }}>
                <Field
                  libelle="Code d’accès"
                  value={code}
                  onChangeText={setCode}
                  autoCapitalize="characters"
                  autoCorrect={false}
                  placeholder="1A2B3C-4D5E6F-…"
                  onSubmitEditing={valider}
                  testID="connexion-code"
                />
                <Button
                  titre="Se connecter avec le code"
                  genre="fonce"
                  onPress={valider}
                  chargement={envoi}
                  desactive={!code.trim() || envoiG}
                  testID="connexion-valider"
                />
              </View>
            ) : null}
          </View>

          <View style={{ flex: 1, minHeight: 16 }} />
          <View style={{ alignItems: 'center', gap: 4 }}>
            <Text style={[texte.labelMd, { color: c.onSurface }]}>BFTSim Farm &amp; Academy</Text>
            <Text style={[texte.labelSm, { color: c.secondary }]}>Aquaculture · Innovation · Réussite</Text>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
      <Confirmer
        visible={!!lienAutreServeur}
        titre="Changer de serveur ?"
        confirmer="Utiliser le nouveau serveur"
        annuler="Garder l’ancien"
        testID="connexion-lien"
        onConfirmer={() => {
          setServeur(lienAutreServeur ?? serveur);
          setCode(p.code ?? '');
          setOuvert(!!p.code);
          setLienAutreServeur(null);
        }}
        onAnnuler={() => setLienAutreServeur(null)}>
        {`Ce lien propose le serveur « ${(lienAutreServeur ?? '').replace(/^https?:\/\//, '')} », mais ce téléphone utilise « ${serveur.replace(/^https?:\/\//, '')} ». Ne changez que si votre conseiller vous l’a demandé.`}
      </Confirmer>
    </View>
  );
}
