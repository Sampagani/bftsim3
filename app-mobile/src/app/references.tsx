/* Références (X14) : les publications d'où viennent les paramètres du modèle (REFERENCES.md du
 * dépôt, lu par le serveur), groupées par section, avec ce que chacune apporte et le lien. */
import { router } from 'expo-router';
import { useState } from 'react';
import { Linking, Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { filtrerReferences, parSection, type Reference } from '@/lib/simulations';
import { useReferences } from '@/simulations';
import { texte } from '@/theme';
import { Badge, Button, Card, Discret, ErreurEcran, Field, Section, Squelette, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

export default function References() {
  const q = useReferences();
  const [cherche, setCherche] = useState('');
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/simulations'));

  if (q.isPending) return <Ecran titre="Références" retour={fermer}><Squelette lignes={5} /></Ecran>;
  if (q.error) return <Ecran titre="Références" retour={fermer}><ErreurEcran onReessayer={() => void q.refetch()}>{messageErreur(q.error)}</ErreurEcran></Ecran>;
  const trouvees = filtrerReferences(q.data, cherche);

  return (
    <Ecran titre="Références" retour={fermer}>
      <Discret>{q.data.length} publications utilisées par le modèle BFTSim, avec ce que chacune lui apporte.</Discret>
      <Field testID="references-cherche" libelle="Chercher" placeholder="auteur, sujet, grandeur…" value={cherche} onChangeText={setCherche} autoCorrect={false} />
      {!trouvees.length ? <Vide titre="Aucune référence">Rien ne correspond à « {cherche} ».</Vide> : null}
      {parSection(trouvees).map(([section, refs]) => (
        <View key={section} style={{ gap: 10 }}>
          <Section>{section}</Section>
          {refs.map((r) => <Fiche key={r.id} r={r} />)}
        </View>
      ))}
    </Ecran>
  );
}

function Fiche({ r }: { r: Reference }) {
  const c = useCouleurs();
  const toast = useToast();
  const ouvrir = async () => {
    if (!r.lien) return;
    try {
      await Linking.openURL(r.lien);
    } catch {
      toast('Impossible d’ouvrir le lien', { genre: 'erreur' });
    }
  };
  return (
    <Card style={{ gap: 6 }}>
      {r.sous_section ? <Text style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{r.sous_section}</Text> : null}
      <Text testID={`reference-${r.id}`} style={[texte.titleMd, { color: c.onSurface }]}>{r.titre}</Text>
      {r.precision ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{r.precision}</Text> : null}
      {r.apports.map((a, i) => (
        <View key={i} style={{ flexDirection: 'row', gap: 8 }}>
          <Text style={[texte.bodyMd, { color: c.secondary }]}>•</Text>
          <Text style={[texte.bodyMd, { color: c.onSurface, flex: 1 }]}>{a}</Text>
        </View>
      ))}
      {r.a_verifier ? <View style={{ alignSelf: 'flex-start' }}><Badge ton="vigilance">À vérifier</Badge></View> : null}
      {r.lien ? <Button titre="Ouvrir la publication" genre="tertiaire" onPress={() => void ouvrir()} /> : null}
    </Card>
  );
}
