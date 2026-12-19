/* Profil (compte Google) et ferme : nom, téléphone, photo, position détectée, emplacement de
 * la ferme sur la carte et photos de la ferme. Tout est gardé dans Supabase. */
import { Image } from 'expo-image';
import * as ImagePicker from 'expo-image-picker';
import * as Location from 'expo-location';
import { router } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Linking, Pressable, Text, View } from 'react-native';

import { lireNombre } from '@/format';
import { useSession } from '@/session';
import {
  adressesPhotos, avecDelai, envoyerPhoto, FermeInfo, lireFerme, lireProfil, modifierFerme, modifierProfil,
  moiGoogle, photosDeFerme, Profil, supprimerPhoto,
} from '@/supabase';
import { texte } from '@/theme';
import { Button, Card, Chargement, Discret, Field, Info, Section, T, Toast, Urgence, Vigilance } from '@/ui/composants';
import { Carte, Point } from '@/ui/carte';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

type Retour = { genre: 'ok' | 'erreur'; texte: string } | null;

function fx(x: number) {
  return x.toFixed(5).replace('.', ',');
}

async function choisirImage(source: 'camera' | 'galerie'): Promise<ImagePicker.ImagePickerAsset | null> {
  if (source === 'camera') {
    const p = await ImagePicker.requestCameraPermissionsAsync();
    if (!p.granted) throw new Error('L’appareil photo n’est pas autorisé pour BFTSim (réglages du téléphone).');
  }
  const options: ImagePicker.ImagePickerOptions = { mediaTypes: ['images'], quality: 0.7, allowsEditing: true };
  const r = source === 'camera' ? await ImagePicker.launchCameraAsync(options) : await ImagePicker.launchImageLibraryAsync(options);
  return r.canceled ? null : (r.assets[0] ?? null);
}

async function positionActuelle(): Promise<Location.LocationObject> {
  const p = await Location.requestForegroundPermissionsAsync();
  if (!p.granted) throw new Error('La position n’est pas autorisée pour BFTSim. Autorisez-la dans les réglages du téléphone, ou placez la ferme à la main sur la carte.');
  return Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.High });
}

async function adresseDe(p: Point): Promise<string | null> {
  try {
    const [a] = await Location.reverseGeocodeAsync({ latitude: p.lat, longitude: p.lng });
    if (!a) return null;
    return a.formattedAddress ?? [a.name, a.street, a.postalCode, a.city, a.region, a.country].filter(Boolean).join(', ');
  } catch {
    return null; // pas disponible partout (navigateur, hors réseau)
  }
}

export default function ProfilEcran() {
  const c = useCouleurs();
  const { cfg, deconnecter } = useSession();
  const [email, setEmail] = useState('');
  const [profil, setProfil] = useState<Profil | null>(null);
  const [ferme, setFerme] = useState<FermeInfo | null>(null);
  const [photos, setPhotos] = useState<string[]>([]);
  const [liens, setLiens] = useState<Record<string, string>>({});
  const [avatar, setAvatar] = useState<string | null>(null);
  const [nom, setNom] = useState('');
  const [tel, setTel] = useState('');
  const [point, setPoint] = useState<Point | null>(null);
  const [adresse, setAdresse] = useState('');
  const [latTxt, setLatTxt] = useState('');
  const [lngTxt, setLngTxt] = useState('');
  const [precision, setPrecision] = useState<number | null>(null);
  const [charge, setCharge] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const [retour, setRetour] = useState<Retour>(null);
  const [occupe, setOccupe] = useState<string | null>(null);

  const placer = useCallback((p: Point | null) => {
    setPoint(p);
    setLatTxt(p ? fx(p.lat) : '');
    setLngTxt(p ? fx(p.lng) : '');
  }, []);

  const charger = useCallback(async () => {
    try {
      const [u, pr, f] = await avecDelai(Promise.all([moiGoogle(), lireProfil(), lireFerme()]));
      setEmail(u?.email ?? '');
      setProfil(pr);
      setNom(pr?.nom ?? '');
      setTel(pr?.telephone ?? '');
      setFerme(f);
      if (f) {
        placer(f.lat !== null && f.lng !== null ? { lat: f.lat, lng: f.lng } : null);
        setAdresse(f.adresse ?? '');
      }
      const ph = f ? await photosDeFerme(f.id) : [];
      setPhotos(ph);
      const l = await adressesPhotos('fermes', ph);
      setLiens(l);
      if (pr?.photo_chemin) setAvatar((await adressesPhotos('avatars', [pr.photo_chemin]))[pr.photo_chemin] ?? null);
      else setAvatar(pr?.photo_google ?? null);
    } catch (e) {
      setErreur(e instanceof Error ? e.message : 'Pas de réseau : le profil ne peut pas être chargé.');
    } finally {
      setCharge(true);
    }
  }, [placer]);

  useEffect(() => {
    // charger() ne modifie l'état qu'après les réponses de Supabase (après un await).
    // eslint-disable-next-line react-hooks/set-state-in-effect
    charger();
  }, [charger]);

  const faire = async (quoi: string, action: () => Promise<string | void>) => {
    setRetour(null);
    setOccupe(quoi);
    try {
      const t = await avecDelai(action(), 60000);
      if (t) setRetour({ genre: 'ok', texte: t });
    } catch (e) {
      setRetour({ genre: 'erreur', texte: e instanceof Error ? e.message : String(e) });
    } finally {
      setOccupe(null);
    }
  };

  if (!cfg?.google) {
    return (
      <Ecran titre="Profil" retour={() => router.back()}>
        <Info>Le profil et la ferme sur la carte demandent une connexion avec Google.</Info>
      </Ecran>
    );
  }

  const changerAvatar = (source: 'camera' | 'galerie') =>
    faire('avatar', async () => {
      const u = await moiGoogle();
      const img = await choisirImage(source);
      if (!u || !img) return;
      const chemin = await envoyerPhoto('avatars', u.id, img.uri, img.mimeType ?? 'image/jpeg');
      const ancienne = profil?.photo_chemin;
      await modifierProfil({ photo_chemin: chemin });
      if (ancienne) await supprimerPhoto('avatars', ancienne).catch(() => undefined);
      await charger();
      return 'Photo de profil changée.';
    });

  const enregistrerProfil = () =>
    faire('profil', async () => {
      await modifierProfil({ nom: nom.trim() || null, telephone: tel.trim() || null });
      return 'Profil enregistré.';
    });

  const maPosition = () =>
    faire('position', async () => {
      const pos = await positionActuelle();
      const p = { lat: pos.coords.latitude, lng: pos.coords.longitude };
      setPrecision(pos.coords.accuracy ?? null);
      await modifierProfil({ position_lat: p.lat, position_lng: p.lng, position_le: new Date().toISOString() });
      if (ferme) {
        placer(p);
        const a = await adresseDe(p);
        if (a) setAdresse(a);
        return 'Position détectée : vérifiez le repère, puis enregistrez l’emplacement de la ferme.';
      }
      return 'Position détectée et enregistrée.';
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
      const chemin = await envoyerPhoto('fermes', ferme.id, img.uri, img.mimeType ?? 'image/jpeg');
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

  const initiale = (nom || email || '?').trim().charAt(0).toUpperCase();

  return (
    <Ecran titre="Profil et ferme" retour={() => router.back()}>
      {erreur ? <Urgence titre="Chargement impossible">{erreur}</Urgence> : null}
      {retour ? retour.genre === 'ok' ? <Toast>{retour.texte}</Toast> : <Urgence titre="Pas enregistré">{retour.texte}</Urgence> : null}
      {!charge ? <Chargement /> : null}

      {charge && !erreur ? (
        <>
          <Card style={{ flexDirection: 'row', alignItems: 'center', gap: 16 }}>
            <View style={{ width: 72, height: 72, borderRadius: 36, overflow: 'hidden', backgroundColor: c.secondaryContainer, alignItems: 'center', justifyContent: 'center' }}>
              {avatar ? (
                <Image source={{ uri: avatar }} style={{ width: 72, height: 72 }} contentFit="cover" accessibilityLabel="Votre photo de profil" />
              ) : (
                <Text style={[texte.headlineMd, { color: c.secondary }]}>{initiale}</Text>
              )}
            </View>
            <View style={{ flex: 1, gap: 2 }}>
              <T style={texte.titleMd}>{nom || 'Sans nom'}</T>
              <Discret>{email}</Discret>
              <Discret>{ferme ? ferme.nom : 'Ferme non encore enregistrée dans Supabase'}</Discret>
            </View>
          </Card>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Button style={{ flex: 1 }} genre="secondaire" titre="Photographier" icone={<I.Appareil couleur={c.onSurface} taille={18} />} onPress={() => changerAvatar('camera')} chargement={occupe === 'avatar'} />
            <Button style={{ flex: 1 }} genre="secondaire" titre="Galerie" onPress={() => changerAvatar('galerie')} desactive={occupe === 'avatar'} />
          </View>

          <Section>Mes informations</Section>
          <Card style={{ gap: 16 }}>
            <Field libelle="Nom" value={nom} onChangeText={setNom} maxLength={80} autoComplete="name" />
            <Field libelle="Téléphone" aide="pour que le conseiller puisse vous joindre" value={tel} onChangeText={setTel} maxLength={30} keyboardType="phone-pad" inputMode="tel" autoComplete="tel" />
          </Card>
          <Button titre="Enregistrer le profil" onPress={enregistrerProfil} chargement={occupe === 'profil'} />

          <Section>Ma position</Section>
          <Card style={{ gap: 12 }}>
            <T>La position est lue seulement quand vous touchez le bouton, jamais en continu.</T>
            {profil?.position_lat != null && profil.position_lng != null ? (
              <Discret>
                Dernière position : {fx(profil.position_lat)}, {fx(profil.position_lng)}
                {precision ? ` · précision ± ${Math.round(precision)} m` : ''}
              </Discret>
            ) : null}
            <Button genre="secondaire" titre="Détecter ma position" icone={<I.Cible couleur={c.onSurface} taille={18} />} onPress={maPosition} chargement={occupe === 'position'} />
          </Card>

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
                      style={{ position: 'absolute', top: 4, right: 4, width: 32, height: 32, borderRadius: 16, backgroundColor: c.surfaceContainer, alignItems: 'center', justifyContent: 'center' }}>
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

          <Button
            genre="tertiaire"
            titre="Se déconnecter"
            icone={<I.Sortie couleur={c.secondary} taille={18} />}
            onPress={async () => {
              await deconnecter();
              router.replace('/connexion');
            }}
          />
        </>
      ) : null}
    </Ecran>
  );
}
