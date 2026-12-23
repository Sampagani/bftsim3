/* Onglet Profil. Connexion par code : ferme, serveur et sortie. Compte Google : profil et ferme : nom, téléphone vérifié, photo, position détectée, emplacement de
 * la ferme sur la carte et photos de la ferme. Tout est gardé dans Supabase. */
import { Image } from 'expo-image';
import * as ImagePicker from 'expo-image-picker';
import { router, useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Linking, Pressable, Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { lireNombre } from '@/lib/format';
import { espaceDuRole } from '@/lib/navigation';
import { numeroLisible } from '@/lib/telephone';
import { adresse as adresseServeur, Moi } from '@/api';
import { useLecture } from '@/lecture';
import { adresseDe, fx, usePositionAuto } from '@/position';
import { compresser } from '@/photos';
import { useSession } from '@/session';
import { reglerSoleil, useSoleil } from '@/soleil';
import {
  adressesPhotos, avecDelai, envoyerPhoto, FermeInfo, lireFerme, lireProfil, modifierFerme, modifierProfil,
  moiGoogle, photosDeFerme, Profil, Role, ROLES, supprimerPhoto,
} from '@/supabase';
import { texte } from '@/theme';
import { Button, Card, Chargement, Choix, Confirmer, Discret, Field, Info, Interrupteur, Section, StatusChip, T, Toast, Urgence, Vigilance } from '@/ui/composants';
import { Carte, Point } from '@/ui/carte';
import { Ecran } from '@/ui/ecran';
import { CartePosition } from '@/ui/position';
import { ConfirmerSortie } from '@/ui/sortie';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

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

/** U07, V05 : version, limites du plan, export des données, erreurs récentes. */
function APropos() {
  const c = useCouleurs();
  return <Button testID="profil-apropos" genre="secondaire" titre="À propos, mes données" icone={<I.Livre couleur={c.onSurface} taille={18} />} onPress={() => router.push('/a-propos')} />;
}

/** P05 : contraste renforcé pour lire dehors en plein soleil. */
function PleinSoleil() {
  const soleil = useSoleil();
  return (
    <Card style={{ gap: 6 }}>
      <Interrupteur libelle="Mode plein soleil" valeur={soleil} onChange={(v) => void reglerSoleil(v)} />
      <Discret>Fond blanc, textes noirs et traits plus épais de couleur : plus lisible dehors, en pleine lumière.</Discret>
    </Card>
  );
}

export default function ProfilEcran() {
  const { cfg } = useSession();
  return cfg?.google ? <ProfilGoogle /> : <ProfilCode />;
}

/** Connexion par code d'accès : pas de compte, donc pas de profil ; la ferme vient du serveur. */
function ProfilCode() {
  const c = useCouleurs();
  const { cfg, compteJournal, deconnecter } = useSession();
  const moi = useLecture<Moi>('/moi').donnees;
  const attente = compteJournal.attente + compteJournal.refus;
  const [sortie, setSortie] = useState(false);
  if (!cfg) return null;
  return (
    <Ecran titre="Profil">
      <Card style={{ flexDirection: 'row', alignItems: 'center', gap: 14 }}>
        <View style={{ width: 56, height: 56, borderRadius: 28, backgroundColor: c.secondaryContainer, alignItems: 'center', justifyContent: 'center' }}>
          <I.Cle couleur={c.secondary} taille={26} />
        </View>
        <View style={{ flex: 1, gap: 2 }}>
          <T style={texte.titleMd}>{moi?.ferme ?? 'Ma ferme'}</T>
          <Discret>Connecté avec un code d’accès</Discret>
        </View>
        <StatusChip etat="stable">{ROLES.eleveur}</StatusChip>
      </Card>
      <Card style={{ gap: 6 }}>
        <Discret>Serveur</Discret>
        <Text style={[texte.monoMd, { color: c.onSurface }]} selectable>{adresseServeur(cfg.serveur)}</Text>
      </Card>
      <Info>Pour une photo, un téléphone vérifié et la ferme sur la carte, connectez-vous avec Google puis reliez ce code.</Info>
      <Section>Rappels</Section>
      <Button testID="profil-rappels" genre="secondaire" titre="Rappels et notifications" icone={<I.Cloche couleur={c.onSurface} taille={18} />} onPress={() => router.push('/rappels')} />
      <Section>Recherche</Section>
      <Button testID="profil-partage" genre="secondaire" titre="Partage avec la recherche" icone={<I.Dossier couleur={c.onSurface} taille={18} />} onPress={() => router.push('/partage')} />
      <Section>Affichage</Section>
      <PleinSoleil />
      <APropos />
      <Section>Compte</Section>
      <Button testID="profil-sortie" genre="secondaire" titre="Changer de code d’accès" icone={<I.Sortie couleur={c.onSurface} taille={18} />} onPress={() => setSortie(true)} />
      <ConfirmerSortie
        visible={sortie}
        attente={attente}
        google={false}
        onAnnuler={() => setSortie(false)}
        onConfirmer={async () => {
          setSortie(false);
          await deconnecter();
        }}
      />
    </Ecran>
  );
}

function ProfilGoogle() {
  const c = useCouleurs();
  const { cfg, deconnecter, compteJournal, role, choisirRole, supprimerCompte } = useSession();
  const attente = compteJournal.attente + compteJournal.refus;
  const [dialogue, setDialogue] = useState<'sortie' | 'suppression' | null>(null);
  const [email, setEmail] = useState('');
  const [profil, setProfil] = useState<Profil | null>(null);
  const [ferme, setFerme] = useState<FermeInfo | null>(null);
  const [photos, setPhotos] = useState<string[]>([]);
  const [liens, setLiens] = useState<Record<string, string>>({});
  const [avatar, setAvatar] = useState<string | null>(null);
  const [nom, setNom] = useState('');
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
      setNom(pr?.nom ?? '');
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

  const enregistrerProfil = () =>
    faire('profil', async () => {
      await modifierProfil({ nom: nom.trim() || null });
      return 'Profil enregistré.';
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

  const initiale = (nom || email || '?').trim().charAt(0).toUpperCase();

  return (
    <Ecran titre="Profil et ferme">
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
            <StatusChip etat="stable">{ROLES[role]}</StatusChip>
          </Card>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Button style={{ flex: 1 }} genre="secondaire" titre="Photographier" icone={<I.Appareil couleur={c.onSurface} taille={18} />} onPress={() => changerAvatar('camera')} chargement={occupe === 'avatar'} />
            <Button style={{ flex: 1 }} genre="secondaire" titre="Galerie" onPress={() => changerAvatar('galerie')} desactive={occupe === 'avatar'} />
          </View>

          <Section>Mes informations</Section>
          <Card style={{ gap: 16 }}>
            <Field libelle="Nom" value={nom} onChangeText={setNom} maxLength={80} autoComplete="name" />
            <View style={{ gap: 6 }}>
              <T style={texte.labelLg}>Téléphone</T>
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
            </View>
          </Card>
          <Button titre="Enregistrer le profil" onPress={enregistrerProfil} chargement={occupe === 'profil'} />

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

          {espaceDuRole(role) !== 'chercheur' ? (
            <>
              <Section>Rappels</Section>
              <Button testID="profil-rappels" genre="secondaire" titre="Rappels et notifications" icone={<I.Cloche couleur={c.onSurface} taille={18} />} onPress={() => router.push('/rappels')} />
              <Section>Recherche</Section>
              <Button testID="profil-partage" genre="secondaire" titre="Partage avec la recherche" icone={<I.Dossier couleur={c.onSurface} taille={18} />} onPress={() => router.push('/partage')} />
            </>
          ) : null}
          <Section>Affichage</Section>
          <PleinSoleil />
          <APropos />
          <Section>Compte</Section>
          <Button
            testID="profil-sortie"
            genre="secondaire"
            titre="Se déconnecter"
            icone={<I.Sortie couleur={c.onSurface} taille={18} />}
            onPress={() => setDialogue('sortie')}
          />
          <Button testID="profil-supprimer" genre="tertiaire" titre="Supprimer mon compte" icone={<I.Poubelle couleur={c.secondary} taille={18} />} onPress={() => setDialogue('suppression')} />
        </>
      ) : null}
      <ConfirmerSortie
        visible={dialogue === 'sortie'}
        attente={attente}
        google
        onAnnuler={() => setDialogue(null)}
        onConfirmer={async () => {
          setDialogue(null);
          await deconnecter();
        }}
      />
      <Confirmer
        visible={dialogue === 'suppression'}
        titre="Supprimer votre compte ?"
        confirmer="Supprimer définitivement"
        danger
        chargement={occupe === 'suppression'}
        testID="suppression"
        onAnnuler={() => setDialogue(null)}
        onConfirmer={() => faire('suppression', async () => {
          await supprimerCompte();
        }).finally(() => setDialogue(null))}>
        {`Votre profil, votre téléphone, votre photo et votre lien avec la ferme seront effacés. Les bassins, les mesures et les photos de la ferme restent à la ferme.${attente ? ` ${attente} saisie(s) pas encore envoyée(s) seront perdues.` : ''} Cette action ne peut pas être annulée.`}
      </Confirmer>
    </Ecran>
  );
}
