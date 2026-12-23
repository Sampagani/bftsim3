/* Notifications (cloche du Profil) : urgences, oxygène de nuit, retards, calculs et rappels du jour. */
import { router } from 'expo-router';
import { Text, View } from 'react-native';

import { useAvis, type Avis } from '@/avis';
import { retourOu } from '@/lib/navigation';
import { texte } from '@/theme';
import { Button, Card, Chargement, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

function Ligne({ a }: { a: Avis }) {
  const c = useCouleurs();
  const k = a.ton === 'danger' ? { fond: c.urgence, encre: c.onUrgence }
    : a.ton === 'attention' ? { fond: c.vigilanceContainer, encre: c.onVigilanceContainer }
    : a.ton === 'ok' ? { fond: c.stable, encre: c.ecume }
    : { fond: c.secondaryContainer, encre: c.onSecondaryContainer };
  return (
    <Card onPress={() => router.push(a.url as Parameters<typeof router.push>[0])} libelle={`${a.titre}. ${a.texte}`} style={{ backgroundColor: k.fond, gap: 4 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <I.Cloche couleur={k.encre} taille={18} />
        <Text style={[texte.titleMd, { color: k.encre, flex: 1 }]}>{a.titre}</Text>
        <I.Fleche couleur={k.encre} />
      </View>
      {a.texte ? <Text style={[texte.bodyMd, { color: k.encre }]}>{a.texte}</Text> : null}
    </Card>
  );
}

export default function Notifications() {
  const c = useCouleurs();
  const { avis, chargement } = useAvis(true);
  return (
    <Ecran titre="Notifications" retour={() => retourOu(router)}>
      {chargement && !avis.length ? <Chargement /> : null}
      {!chargement && !avis.length ? <Vide titre="Rien à signaler">Les urgences, les retards et les calculs finis s’afficheront ici.</Vide> : null}
      {avis.map((a) => <Ligne key={a.cle} a={a} />)}
      <Button genre="secondaire" titre="Régler les rappels" icone={<I.Reglages couleur={c.onSurface} taille={18} />} onPress={() => router.push('/rappels')} />
    </Ecran>
  );
}
