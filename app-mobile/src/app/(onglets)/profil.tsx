/* Onglet Profil : la fiche de la personne (nom, prénom, date de naissance, qualification, photo
 * facultative). En haut, la cloche (notifications) et la roue dentée (réglages).
 * Connexion par code : fiche gardée sur le téléphone. Compte Google : fiche dans Supabase, plus le
 * téléphone vérifié, le rôle, la position et la ferme sur la carte. */
import { Image } from 'expo-image';
import * as ImagePicker from 'expo-image-picker';
import { router, useFocusEffect } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Linking, Pressable, Text, View } from 'react-native';

import { ecrireFichePerso, lireFichePerso, petitePhoto } from '@/fichePerso';
import { messageErreur } from '@/lib/erreurs';
import { initiale, lireNaissance, naissanceLisible, QUALIFICATIONS, type FichePerso } from '@/lib/fichePerso';
import { lireNombre } from '@/lib/format';
import { espaceDuRole } from '@/lib/navigation';
import { numeroLisible } from '@/lib/telephone';
import { adresseDe, fx, usePositionAuto } from '@/position';
import { compresser } from '@/photos';
import { useSession } from '@/session';
import {
  adressesPhotos, avecDelai, envoyerPhoto, FermeInfo, lireFerme, lireProfil, modifierFerme, modifierProfil,
  moiGoogle, photosDeFerme, Profil, Role, ROLES, supprimerPhoto,
} from '@/supabase';
import { texte } from '@/theme';
import { Button, Card, Chargement, Choix, Discret, Field, Section, StatusChip, T, Toast, Urgence, Vigilance } from '@/ui/composants';
import { Carte, Point } from '@/ui/carte';
import { BoutonReglages, Cloche } from '@/ui/cloche';
import { Ecran } from '@/ui/ecran';
import { CartePosition } from '@/ui/position';
import * as I from '@/ui/icones';
import { Puce } from '@/ui/puce';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

type Retour = { genre: 'ok' | 'erreur'; texte: string } | null;

const CHOIX_ROLES: [Exclude<Role, 'admin'>, string][] = [['eleveur', ROLES.eleveur], ['technicien', ROLES.technicien], ['chercheur', ROLES.chercheur]];

async function choisirImage(source: 'camera' | 'galerie'): Promise<ImagePicker.ImagePickerAsset | null> {
  if (source === 'camera') {
    const p = await ImagePicker.requestCameraPermissionsAsync();
    if (!p.granted) throw new Error('L’appareil photo n’est pas autorisé pour BFTSim (réglages du téléphone).');
  }
  const options: ImagePicker.ImagePickerOptions = { mediaTypes: ['images'], quality: 0.7, allowsEditing: true };
  const r = source === 'camera' ? await ImagePicker.launchCameraAsync(options) : await ImagePicker.launchImageLibraryAsync(options);
  return r.canceled ? null : (r.assets[0] ?? null);
}

/** Fiche commune aux deux connexions : photo facultative et quatre champs (clé = fiche, pour repartir des valeurs enregistrées). */
function FicheEditable({ fiche, photo, sousTitre, droite, occupe, onPhoto, onRetirerPhoto, onEnregistrer }: {
  fiche: FichePerso; photo: string | null; sousTitre?: string; droite?: React.ReactNode; occupe: string | null;
  onPhoto: (source: 'camera' | 'galerie') => void; onRetirerPhoto?: () => void; onEnregistrer: (f: FichePerso, naissanceIso: string | null) => void;
}) {
  const c = useCouleurs();
  const [f, setF] = useState(fiche);
  const [faute, setFaute] = useState<string | null>(null);
  const maj = (k: keyof FichePerso, v: string) => setF((x) => ({ ...x, [k]: v }));
  const enregistrer = () => {
    const n = lireNaissance(f.naissance);
    if ('erreur' in n) { setFaute(n.erreur); return; }
    setFaute(null);
    onEnregistrer({ ...f, nom: f.nom.trim(), prenom: f.prenom.trim(), qualification: f.qualification.trim() }, n.iso);
  };
  const complet = [f.prenom, f.nom].filter(Boolean).join(' ');
  return (
    <>
      <Card style={{ alignItems: 'center', gap: 12, paddingVertical: 20 }}>
        <View style={{ width: 104, height: 104, borderRadius: 52, overflow: 'hidden', backgroundColor: c.secondaryContainer, alignItems: 'center', justifyContent: 'center' }}>
          {photo ? (
            <Image source={{ uri: photo }} style={{ width: 104, height: 104 }} contentFit="cover" accessibilityLabel="Votre photo de profil" />
          ) : (
            <Text style={[texte.headlineMd, { color: c.secondary, fontSize: 40, lineHeight: 48 }]}>{initiale(f)}</Text>
          )}
        </View>
        <T style={[texte.titleMd, { textAlign: 'center' }]}>{complet || 'Votre nom'}</T>
        {f.qualification || sousTitre ? <Discret>{[f.qualification, sousTitre].filter(Boolean).join(' · ')}</Discret> : null}
        {droite}
        <View style={{ flexDirection: 'row', gap: 8, alignSelf: 'stretch' }}>
          <Button style={{ flex: 1 }} genre="secondaire" titre="Photo" icone={<I.Appareil couleur={c.onSurface} taille={18} />} onPress={() => onPhoto('camera')} chargement={occupe === 'avatar'} />
          <Button style={{ flex: 1 }} genre="secondaire" titre="Galerie" onPress={() => onPhoto('galerie')} desactive={occupe === 'avatar'} />
        </View>
        {photo && onRetirerPhoto ? <Button genre="tertiaire" titre="Retirer la photo" onPress={onRetirerPhoto} /> : null}
      </Card>

      <Section>Mes informations</Section>
      <Card style={{ gap: 16 }}>
        <Field testID="profil-prenom" libelle="Prénom" value={f.prenom} onChangeText={(t) => maj('prenom', t)} maxLength={80} autoComplete="given-name" />
        <Field testID="profil-nom" libelle="Nom" value={f.nom} onChangeText={(t) => maj('nom', t)} maxLength={80} autoComplete="family-name" />
        <Field testID="profil-naissance" libelle="Date de naissance" aide="jour/mois/année, ex. 07/03/1990" value={f.naissance} onChangeText={(t) => maj('naissance', t)} maxLength={10} keyboardType="numbers-and-punctuation" erreur={faute ?? undefined} />
        <View style={{ gap: 8 }}>
          <Field testID="profil-qualification" libelle="Qualification" value={f.qualification} onChangeText={(t) => maj('qualification', t)} maxLength={120} />
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            {QUALIFICATIONS.map((q) => <Puce key={q} titre={q} seule choisie={f.qualification === q} onPress={() => maj('qualification', q)} />)}
          </View>
        </View>
      </Card>
      <Button testID="profil-enregistrer" titre="Enregistrer" icone={<I.Coche couleur={c.onAccent} taille={18} />} onPress={enregistrer} chargement={occupe === 'profil'} />
    </>
  );
}

function EnTete() {
  const { role } = useSession();
  return (
    <View style={{ flexDirection: 'row', gap: 8 }}>
      {espaceDuRole(role) !== 'chercheur' ? <Cloche /> : null}
      <BoutonReglages />
    </View>
  );
}

export default function ProfilEcran() {
  const { cfg } = useSession();
  return cfg?.google ? <ProfilGoogle /> : <ProfilCode />;
}

/** Connexion par code d'accès : pas de compte, la fiche reste sur ce téléphone. */
function ProfilCode() {
  const toast = useToast();
  const [fiche, setFiche] = useState<FichePerso | null>(null);
  const [occupe, setOccupe] = useState<string | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  useEffect(() => { void lireFichePerso().then(setFiche); }, []);
  const garder = async (f: FichePerso, message: string) => {
    await ecrireFichePerso(f);
    setFiche(f);
    toast(message);
  };
  const photo = async (source: 'camera' | 'galerie') => {
    if (!fiche) return;
    setErreur(null);
    setOccupe('avatar');
    try {
      const img = await choisirImage(source);
      if (img) await garder({ ...fiche, photo: await petitePhoto(img.uri) }, 'Photo changée.');
    } catch (e) {
      setErreur(messageErreur(e));
    } finally {
      setOccupe(null);
    }
  };
  return (
    <Ecran titre="Profil" droite={<EnTete />}>
      {erreur ? <Urgence titre="Pas enregistré">{erreur}</Urgence> : null}
      {!fiche ? <Chargement /> : (
        <FicheEditable
          key={JSON.stringify(fiche)}
          fiche={{ ...fiche, naissance: naissanceLisible(fiche.naissance) || fiche.naissance }}
          photo={fiche.photo}
          occupe={occupe}
          onPhoto={(s) => void photo(s)}
          onRetirerPhoto={() => void garder({ ...fiche, photo: null }, 'Photo retirée.')}
          onEnregistrer={(f, iso) => void garder({ ...f, naissance: iso ?? '', photo: fiche.photo }, 'Profil enregistré.')}
        />
      )}
    </Ecran>
  );
}

function ProfilGoogle() {
  const c = useCouleurs();
  const { cfg, role, choisirRole } = useSession();
  const [email, setEmail] = useState('');
  const [profil, setProfil] = useState<Profil | null>(null);
  const [ferme, setFerme] = useState<FermeInfo | null>(null);
  const [photos, setPhotos] = useState<string[]>([]);
  const [liens, setLiens] = useState<Record<string, string>>({});
  const [avatar, setAvatar] = useState<string | null>(null);
  const [point, setPoint] = useState<Point | null>(null);
  const [adresse, setAdresse] = useState('');
  const [latTxt, setLatTxt] = useState('');
  const [lngTxt, setLngTxt] = useState('');
  const [charge, setCharge] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const [retour, setRetour] = useState<Retour>(null);
  const [occupe, setOccupe] = useState<string | null>(null);

  const placer = useCallback((p: Point | null) => {
    setPoint(p);
    setLatTxt(p ? fx(p.lat) : '');
    setLngTxt(p ? fx(p.lng) : '');
  }, []);

  // Position du téléphone : demandée et lue automatiquement, gardée dans le profil. Si la ferme
  // n'est pas encore placée, le repère part de cette position (à vérifier puis enregistrer).
  const pos = usePositionAuto(async (p) => {
    if (!cfg?.google) return;
    await avecDelai(modifierProfil({ position_lat: p.lat, position_lng: p.lng, position_le: new Date().toISOString() }));
    setPoint((x) => x ?? { lat: p.lat, lng: p.lng });
    setLatTxt((x) => x || fx(p.lat));
    setLngTxt((x) => x || fx(p.lng));
    if (p.adresse) setAdresse((x) => x || p.adresse!);
  }, !!cfg?.google);

  const charger = useCallback(async () => {
    try {
      const [u, pr, f] = await avecDelai(Promise.all([moiGoogle(), lireProfil(), lireFerme()]));
      setEmail(u?.email ?? '');
      setProfil(pr);
      setFerme(f);
      if (f) {
        // Ferme pas encore placée : on garde le repère posé par la position détectée.
        if (f.lat !== null && f.lng !== null) placer({ lat: f.lat, lng: f.lng });
        setAdresse(f.adresse ?? '');
      }
      const ph = f ? await photosDeFerme(f.id) : [];
      setPhotos(ph);
      const l = await adressesPhotos('fermes', ph);
      setLiens(l);
      if (pr?.photo_chemin) setAvatar((await adressesPhotos('avatars', [pr.photo_chemin]))[pr.photo_chemin] ?? null);
      else setAvatar(pr?.photo_google ?? null);
    } catch (e) {
      setErreur(messageErreur(e));
    } finally {
      setCharge(true);
    }
  }, [placer]);

  // Recharge aussi au retour de « Compléter mon profil » (téléphone vérifié).
  useFocusEffect(
    useCallback(() => {
      charger();
    }, [charger]),
  );

  const faire = async (quoi: string, action: () => Promise<string | void>) => {
    setRetour(null);
    setOccupe(quoi);
    try {
      const t = await avecDelai(action(), 60000);
      if (t) setRetour({ genre: 'ok', texte: t });
    } catch (e) {
      setRetour({ genre: 'erreur', texte: messageErreur(e) });
    } finally {
      setOccupe(null);
    }
  };

  const changerAvatar = (source: 'camera' | 'galerie') =>
    faire('avatar', async () => {
      const u = await moiGoogle();
      const img = await choisirImage(source);
      if (!u || !img) return;
      // S06 : compressée comme les photos du bilan (≤ 300 Ko) ; Storage refuse au-delà de 2 Mo.
      const chemin = await envoyerPhoto('avatars', u.id, (await compresser(img.uri)).uri, 'image/jpeg');
      const ancienne = profil?.photo_chemin;
      await modifierProfil({ photo_chemin: chemin });
      if (ancienne) await supprimerPhoto('avatars', ancienne).catch(() => undefined);
      await charger();
      return 'Photo de profil changée.';
    });

  const enregistrerProfil = (f: FichePerso, naissance: string | null) =>
    faire('profil', async () => {
      await modifierProfil({ nom: f.nom || null, prenom: f.prenom || null, naissance, qualification: f.qualification || null });
      await charger();
      return 'Profil enregistré.';
    });

  const retirerAvatar = () =>
    faire('avatar', async () => {
      const ancienne = profil?.photo_chemin;
      await modifierProfil({ photo_chemin: null });
      if (ancienne) await supprimerPhoto('avatars', ancienne).catch(() => undefined);
      await charger();
      return 'Photo retirée.';
    });


  const saisieCoordonnees = (lat: string, lng: string) => {
    setLatTxt(lat);
    setLngTxt(lng);
    const a = lireNombre(lat);
    const b = lireNombre(lng);
    if (a !== null && b !== null && Math.abs(a) <= 90 && Math.abs(b) <= 180) setPoint({ lat: a, lng: b });
  };

  const enregistrerFerme = () =>
    faire('ferme', async () => {
      if (!ferme) return;
      if (!point) throw new Error('Placez d’abord la ferme : détection de la position, carte ou coordonnées.');
      await modifierFerme(ferme.id, { lat: point.lat, lng: point.lng, adresse: adresse.trim() || null });
      return 'Emplacement de la ferme enregistré.';
    });

  const ajouterPhoto = (source: 'camera' | 'galerie') =>
    faire('photo', async () => {
      if (!ferme) return;
      const img = await choisirImage(source);
      if (!img) return;
      const chemin = await envoyerPhoto('fermes', ferme.id, (await compresser(img.uri)).uri, 'image/jpeg');
      if (!ferme.photo_chemin) await modifierFerme(ferme.id, { photo_chemin: chemin });
      await charger();
      return 'Photo ajoutée.';
    });

  const retirerPhoto = (chemin: string) =>
    faire('photo', async () => {
      if (!ferme) return;
      await supprimerPhoto('fermes', chemin);
      if (ferme.photo_chemin === chemin) await modifierFerme(ferme.id, { photo_chemin: null });
      await charger();
      return 'Photo retirée.';
    });

  const fiche: FichePerso = {
    nom: profil?.nom ?? '', prenom: profil?.prenom ?? '', naissance: naissanceLisible(profil?.naissance),
    qualification: profil?.qualification ?? '', photo: null,
  };

  return (
    <Ecran titre="Profil" droite={<EnTete />}>
      {erreur ? <Urgence titre="Chargement impossible">{erreur}</Urgence> : null}
      {retour ? retour.genre === 'ok' ? <Toast>{retour.texte}</Toast> : <Urgence titre="Pas enregistré">{retour.texte}</Urgence> : null}
      {!charge ? <Chargement /> : null}

      {charge && !erreur ? (
        <>
          <FicheEditable
            key={JSON.stringify(fiche)}
            fiche={fiche}
            photo={avatar}
            sousTitre={email}
            droite={<StatusChip etat="stable">{ROLES[role]}</StatusChip>}
            occupe={occupe}
            onPhoto={changerAvatar}
            onRetirerPhoto={profil?.photo_chemin ? retirerAvatar : undefined}
            onEnregistrer={enregistrerProfil}
          />

          <Section>Téléphone</Section>
          <Card style={{ gap: 6 }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
              <Text style={[texte.monoInput, { color: c.onSurface, flex: 1 }]}>{numeroLisible(profil?.telephone)}</Text>
              {profil?.telephone_verifie_le ? <StatusChip etat="stable">vérifié</StatusChip> : <StatusChip etat="vigilance">à vérifier</StatusChip>}
            </View>
            <Button
              genre="tertiaire"
              titre={profil?.telephone ? 'Changer de numéro' : 'Ajouter et vérifier mon numéro'}
              onPress={() => router.push({ pathname: '/completer', params: { suite: 'retour' } })}
              style={{ alignSelf: 'flex-start' }}
            />
          </Card>

          <Section>Mon rôle</Section>
          <Card style={{ gap: 12 }}>
            {role === 'admin' ? (
              <T>Administrateur : ce rôle est donné par le responsable du projet.</T>
            ) : (
              <Choix
                libelle="Je suis"
                options={CHOIX_ROLES}
                valeur={role}
                testID="profil-role"
                onChange={(k) => faire('role', async () => {
                  await choisirRole(k as Exclude<Role, 'admin'>);
                  return `Rôle enregistré : ${ROLES[k as Role]}.`;
                })}
              />
            )}
            <Discret>Le rôle chercheur ouvre les outils de recherche. Il ne donne accès aux données d’une ferme qu’avec l’accord de cette ferme.</Discret>
          </Card>

          <Section>Ma position</Section>
          <CartePosition {...pos} enregistree={profil?.position_lat != null && profil.position_lng != null ? { lat: profil.position_lat, lng: profil.position_lng } : null} />

          <Section>Ma ferme sur la carte</Section>
          {ferme ? (
            <>
              <Carte point={point} onChange={(p) => { placer(p); adresseDe(p).then((a) => a && setAdresse(a)); }} />
              <Discret>Touchez la carte ou faites glisser le repère pour placer les bassins avec précision.</Discret>
              <Card style={{ gap: 16 }}>
                <View style={{ flexDirection: 'row', gap: 12 }}>
                  <View style={{ flex: 1 }}>
                    <Field libelle="Latitude" value={latTxt} onChangeText={(x) => saisieCoordonnees(x, lngTxt)} nombreSaisi keyboardType="numbers-and-punctuation" />
                  </View>
                  <View style={{ flex: 1 }}>
                    <Field libelle="Longitude" value={lngTxt} onChangeText={(x) => saisieCoordonnees(latTxt, x)} nombreSaisi keyboardType="numbers-and-punctuation" />
                  </View>
                </View>
                <Field libelle="Adresse ou repère" aide="ex. route de Sidi Thabet, après le pont" value={adresse} onChangeText={setAdresse} maxLength={200} multiline />
              </Card>
              <Button titre="Enregistrer l’emplacement" icone={<I.Repere couleur={c.onAccent} taille={18} />} onPress={enregistrerFerme} chargement={occupe === 'ferme'} />
              {point ? (
                <Button
                  genre="tertiaire"
                  titre="Ouvrir dans Google Maps"
                  onPress={() => Linking.openURL(`https://www.google.com/maps/search/?api=1&query=${point.lat},${point.lng}`)}
                />
              ) : null}

              <Section>Photos de la ferme</Section>
              {photos.length === 0 ? <Discret>Aucune photo pour l’instant : bassins, aérateurs, décanteur…</Discret> : null}
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                {photos.map((p) => (
                  <View key={p} style={{ width: '31%', aspectRatio: 1, borderRadius: 12, overflow: 'hidden', backgroundColor: c.surfaceContainerHigh }}>
                    {liens[p] ? <Image source={{ uri: liens[p] }} style={{ flex: 1 }} contentFit="cover" accessibilityLabel="Photo de la ferme" /> : null}
                    <Pressable
                      onPress={() => retirerPhoto(p)}
                      accessibilityRole="button"
                      accessibilityLabel="Retirer cette photo"
                      hitSlop={6}
                      style={{ position: 'absolute', top: 4, end: 4, width: 32, height: 32, borderRadius: 16, backgroundColor: c.surfaceContainer, alignItems: 'center', justifyContent: 'center' }}>
                      <I.Poubelle couleur={c.onSurface} taille={16} />
                    </Pressable>
                  </View>
                ))}
              </View>
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <Button style={{ flex: 1 }} genre="secondaire" titre="Photographier" icone={<I.Appareil couleur={c.onSurface} taille={18} />} onPress={() => ajouterPhoto('camera')} chargement={occupe === 'photo'} />
                <Button style={{ flex: 1 }} genre="secondaire" titre="Galerie" onPress={() => ajouterPhoto('galerie')} desactive={occupe === 'photo'} />
              </View>
            </>
          ) : (
            <Vigilance titre="Ferme pas encore disponible">
              Le serveur n’a pas encore enregistré votre ferme dans Supabase. Demandez à votre conseiller de vérifier le réglage SUPABASE_SECRET_KEY du serveur, puis reliez de nouveau votre compte.
            </Vigilance>
          )}

        </>
      ) : null}
    </Ecran>
  );
}
