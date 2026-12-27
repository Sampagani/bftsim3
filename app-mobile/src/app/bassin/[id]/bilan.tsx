/* Bilan du soir (L01–L05, prompt 12) : morts, comportement, couleur de l'eau, photo facultative et
 * note. Gardé en brouillon à chaque frappe (L04), puis noté au journal du téléphone et envoyé au
 * serveur (POST /api/journal, type « bilan » : les morts vont au relevé du jour, L05). La photo,
 * compressée sous 300 Ko, part vers Supabase Storage quand le réseau le permet (L02, L03). */
import { randomUUID } from 'expo-crypto';
import * as ImagePicker from 'expo-image-picker';
import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Image, Text, View } from 'react-native';

import { ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { BROUILLON_VIDE, Brouillon, bilansDuJour, brouillonVide, cheminPhotoBilan, corpsBilan, COMPORTEMENTS, COULEURS_EAU, fauteMorts, lireBrouillon } from '@/lib/bilan';
import { quandHeure } from '@/lib/format';
import { retourOu } from '@/lib/navigation';
import { ajouterPhoto, compresser } from '@/photos';
import { useSession } from '@/session';
import { CLES, ecrire, lire } from '@/stockage';
import { texte } from '@/theme';
import { Button, Card, Discret, Field, Section, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { Puce } from '@/ui/puce';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';
import { vibrer } from '@/vibrer';

async function prendrePhoto(source: 'camera' | 'galerie'): Promise<string | null> {
  if (source === 'camera') {
    const p = await ImagePicker.requestCameraPermissionsAsync();
    if (!p.granted) throw new Error('L’appareil photo n’est pas autorisé pour BFTSim (réglages du téléphone).');
  }
  const options: ImagePicker.ImagePickerOptions = { mediaTypes: ['images'], quality: 0.8 };
  const r = source === 'camera' ? await ImagePicker.launchCameraAsync(options) : await ImagePicker.launchImageLibraryAsync(options);
  return r.canceled ? null : (r.assets[0]?.uri ?? null);
}

export default function Bilan() {
  const { id, j: jLien } = useLocalSearchParams<{ id: string; j?: string }>();
  const c = useCouleurs();
  const toast = useToast();
  const { cfg, journal, ajouterBilan } = useSession();
  const info = useLecture<ResumeBassin>(`/bassins/${encodeURIComponent(id)}`).donnees ?? null;
  const j = jLien !== undefined && /^\d+$/.test(jLien) ? Number(jLien) : info ? Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1)) : null;
  const cle = j === null ? null : `${CLES.brouillonBilan}${id}.${j}`;

  const [b, setB] = useState<Brouillon>(BROUILLON_VIDE);
  const [pret, setPret] = useState(false);
  const [envoi, setEnvoi] = useState(false);
  const [photoEnCours, setPhotoEnCours] = useState(false);
  const [faute, setFaute] = useState<string | null>(null);
  const charge = useRef<string | null>(null);

  // L04 : reprendre le brouillon de ce bassin et de ce jour.
  useEffect(() => {
    if (!cle || charge.current === cle) return;
    charge.current = cle;
    lire(cle).then((t) => { setB(lireBrouillon(t)); setPret(true); }).catch(() => setPret(true));
  }, [cle]);
  const changer = (m: Partial<Brouillon>) => {
    setB((x) => {
      const n = { ...x, ...m };
      if (cle && pret) ecrire(cle, brouillonVide(n) ? null : JSON.stringify(n)).catch(() => undefined);
      return n;
    });
  };

  const photo = async (source: 'camera' | 'galerie') => {
    setFaute(null);
    setPhotoEnCours(true);
    try {
      const uri = await prendrePhoto(source);
      if (uri) changer({ photo: (await compresser(uri)).uri });
    } catch (e) {
      setFaute(e instanceof Error ? e.message : String(e));
    } finally {
      setPhotoEnCours(false);
    }
  };

  const envoyer = async () => {
    if (j === null) return;
    const chemin = b.photo ? cheminPhotoBilan(id, j, randomUUID()) : null;
    const corps = corpsBilan(b, chemin);
    if ('faute' in corps) { setFaute(corps.faute); return; }
    setEnvoi(true);
    try {
      if (b.photo && chemin) await ajouterPhoto({ uri: b.photo, chemin });
      const sort = await ajouterBilan(id, j, corps);
      if (cle) await ecrire(cle, null);
      vibrer();
      if (sort === 'envoyee') toast('Bilan envoyé');
      else if (sort === 'attente') toast('Bilan gardé sur le téléphone : il partira avec le réseau', { genre: 'info' });
      else { setFaute(`Refusé par le serveur : ${sort.refus}`); return; }
      retourOu(router);
    } catch (e) {
      setFaute(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  };

  if (!cfg) return null;
  const deja = j === null ? [] : bilansDuJour(journal, id, j);
  const fauteM = fauteMorts(b.morts);
  const basculer = (x: string) => changer({ comportement: b.comportement.includes(x) ? b.comportement.filter((y) => y !== x) : [...b.comportement, x] });

  return (
    <Ecran titre="Bilan du soir" retour={() => retourOu(router)} repere={j !== null ? `J${j}` : undefined}>
      {info ? <Text style={[texte.titleLg, { color: c.onSurfaceVariant }]}>{info.nom}</Text> : null}
      {deja.length ? (
        <Card variante="info" style={{ gap: 4 }}>
          <Text testID="bilan-deja" style={[texte.bodyLg, { color: c.onSecondaryContainer }]}>
            Bilan déjà noté à {quandHeure(deja[0].quand)}{deja[0].morts != null ? ` : ${deja[0].morts} mort${deja[0].morts > 1 ? 's' : ''}` : ''}.
          </Text>
          <Text style={[texte.bodyMd, { color: c.onSecondaryContainer }]}>Si vous en notez un autre, écrivez le total des morts de la journée : il remplace ce nombre. Vos observations s’ajoutent.</Text>
        </Card>
      ) : null}

      <Field
        testID="bilan-morts" libelle="Poissons morts aujourd’hui" aide="Total de la journée, 0 si aucun. Retirez-les du bassin." nombreSaisi keyboardType="number-pad"
        value={b.morts} onChangeText={(t) => changer({ morts: t })} erreur={fauteM}
      />

      <View style={{ gap: 8 }}>
        <Section>Comportement</Section>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {COMPORTEMENTS.map((x) => <Puce key={x} testID={`bilan-comportement-${x}`} titre={x} choisie={b.comportement.includes(x)} onPress={() => basculer(x)} />)}
        </View>
      </View>

      <View style={{ gap: 8 }}>
        <Section>Couleur de l’eau</Section>
        <View accessibilityRole="radiogroup" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {COULEURS_EAU.map((x) => <Puce key={x} seule testID={`bilan-eau-${x}`} titre={x} choisie={b.eau === x} onPress={() => changer({ eau: b.eau === x ? null : x })} />)}
        </View>
      </View>

      {cfg.google ? (
        <View style={{ gap: 8 }}>
          <Section>Photo (facultative)</Section>
          {b.photo ? (
            <View style={{ gap: 8 }}>
              <Image source={{ uri: b.photo }} accessibilityLabel="Photo du bassin" style={{ width: '100%', aspectRatio: 4 / 3, borderRadius: 16 }} resizeMode="cover" />
              <Button titre="Retirer la photo" genre="tertiaire" onPress={() => changer({ photo: null })} />
            </View>
          ) : (
            <View style={{ flexDirection: 'row', gap: 8 }}>
              <Button testID="bilan-photo-camera" titre="Prendre" genre="secondaire" icone={<I.Photo couleur={c.secondary} taille={18} />} chargement={photoEnCours} onPress={() => photo('camera')} style={{ flex: 1 }} />
              <Button testID="bilan-photo-galerie" titre="Galerie" genre="secondaire" desactive={photoEnCours} onPress={() => photo('galerie')} style={{ flex: 1 }} />
            </View>
          )}
          <Discret>Réduite à moins de 300 Ko, envoyée quand le réseau le permet.</Discret>
        </View>
      ) : null}

      <Field testID="bilan-note" libelle="Note" aide="facultative" multiline value={b.note} onChangeText={(t) => changer({ note: t })} maxLength={1000} />

      {faute ? <Urgence titre="Bilan non envoyé">{faute}</Urgence> : null}
      <Button testID="bilan-envoyer" titre="Envoyer le bilan" genre="fonce" chargement={envoi} desactive={!!fauteM || j === null} onPress={envoyer} />
      {!brouillonVide(b) ? <Discret>Brouillon gardé sur le téléphone.</Discret> : null}
    </Ecran>
  );
}
