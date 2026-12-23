/* Références, deux onglets :
 * - « Outils » : explications et sources des calculatrices (sur le téléphone, hors ligne) ;
 * - « Modèle » (X14) : les publications d'où viennent les paramètres du modèle (REFERENCES.md du
 *   dépôt, lu par le serveur), groupées par section, avec ce que chacune apporte et le lien. */
import { router } from 'expo-router';
import { useState } from 'react';
import { Linking, Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { NOTES_OUTILS, OUTILS } from '@/lib/outils';
import { filtrerReferences, parSection, type Reference } from '@/lib/simulations';
import { useReferences } from '@/simulations';
import { texte } from '@/theme';
import { Badge, Button, Card, Discret, ErreurEcran, Field, Section, Squelette, Tabs, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { espaceDuRole } from '@/lib/navigation';
import { useSession } from '@/session';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

type Onglet = 'outils' | 'modele';

export default function References() {
  const { role } = useSession();
  const [onglet, setOnglet] = useState<Onglet>(espaceDuRole(role) === 'chercheur' ? 'modele' : 'outils');
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/'));
  return (
    <Ecran titre="Références" retour={fermer}>
      <Tabs<Onglet> onglets={[['outils', 'Outils'], ['modele', 'Modèle']]} actif={onglet} onChange={setOnglet} />
      {onglet === 'outils' ? <NotesOutils /> : <Publications />}
    </Ecran>
  );
}

/** Explications et sources de chaque calculatrice. */
function NotesOutils() {
  const c = useCouleurs();
  return (
    <>
      {OUTILS.map((o) => {
        const n = NOTES_OUTILS[o.cle];
        return (
          <Card key={o.cle} style={{ gap: 8 }}>
            <Text testID={`reference-outil-${o.cle}`} style={[texte.titleMd, { color: c.onSurface }]}>{o.titre}</Text>
            {n.explications.map((e, i) => (
              <View key={i} style={{ flexDirection: 'row', gap: 8 }}>
                <Text style={[texte.bodyMd, { color: c.secondary }]}>•</Text>
                <Text style={[texte.bodyMd, { color: c.onSurface, flex: 1 }]}>{e}</Text>
              </View>
            ))}
            <Text style={[texte.labelMd, { color: c.onSurfaceVariant, marginTop: 4 }]}>Sources</Text>
            {n.sources.map((x, i) => <Text key={i} style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{x}</Text>)}
          </Card>
        );
      })}
    </>
  );
}

/** Publications du modèle, lues sur le serveur. */
function Publications() {
  const q = useReferences();
  const [cherche, setCherche] = useState('');
  if (q.isPending) return <Squelette lignes={5} />;
  if (q.error) return <ErreurEcran onReessayer={() => void q.refetch()}>{messageErreur(q.error)}</ErreurEcran>;
  const trouvees = filtrerReferences(q.data, cherche);
  return (
    <>
      <Discret>{q.data.length} publications utilisées par le modèle BFTSim, avec ce que chacune lui apporte.</Discret>
      <Field testID="references-cherche" libelle="Chercher" placeholder="auteur, sujet, grandeur…" value={cherche} onChangeText={setCherche} autoCorrect={false} />
      {!trouvees.length ? <Vide titre="Aucune référence">Rien ne correspond à « {cherche} ».</Vide> : null}
      {parSection(trouvees).map(([section, refs]) => (
        <View key={section} style={{ gap: 10 }}>
          <Section>{section}</Section>
          {refs.map((r) => <Fiche key={r.id} r={r} />)}
        </View>
      ))}
    </>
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
