/* Projets de recherche du chercheur (X02) : ses projets (créés ou rejoints), avec le nombre de
 * fermes et leur accord ; « Nouveau projet ». Données Supabase, jamais gardées sur le téléphone. */
import { router } from 'expo-router';
import { Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { quand } from '@/lib/format';
import { codeLisible } from '@/lib/recherche';
import { rechercheDispo, useProjets, type Projet } from '@/recherche';
import { texte } from '@/theme';
import { Badge, Button, Card, Discret, ErreurEcran, Info, Squelette, T, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

export default function Projets() {
  const c = useCouleurs();
  const q = useProjets();
  const projets = q.data ?? [];
  const ouverts = projets.filter((p) => !p.clos_le);
  const clos = projets.filter((p) => p.clos_le);
  const nouveau = (
    <Button testID="projets-nouveau" titre="Nouveau projet" icone={<I.Plus couleur={c.onAccent} taille={18} />} onPress={() => router.push('/projet/nouveau')} />
  );

  return (
    <Ecran titre="Projets" rafraichir={rechercheDispo ? () => void q.refetch() : undefined} enRafraichissement={q.isRefetching}>
      <Discret>Vos projets de recherche et les fermes qui acceptent d’y participer.</Discret>
      {!rechercheDispo ? (
        <Info>Les projets demandent la connexion Google (Supabase), qui n’est pas réglée dans cette version de l’app.</Info>
      ) : q.isPending ? (
        <Squelette lignes={3} />
      ) : q.error ? (
        <ErreurEcran onReessayer={() => void q.refetch()}>{messageErreur(q.error)}</ErreurEcran>
      ) : !projets.length ? (
        <Vide titre="Aucun projet pour l’instant" action={nouveau}>
          Créez un projet, puis donnez son code aux éleveurs : chacun choisit s’il partage les mesures de sa ferme, et peut retirer son accord à tout moment.
        </Vide>
      ) : (
        <>
          {nouveau}
          {ouverts.map((p) => <CarteProjet key={p.id} p={p} />)}
          {clos.length ? <Discret>Projets clos</Discret> : null}
          {clos.map((p) => <CarteProjet key={p.id} p={p} />)}
        </>
      )}
    </Ecran>
  );
}

function CarteProjet({ p }: { p: Projet }) {
  const c = useCouleurs();
  return (
    <Card onPress={() => router.push({ pathname: '/projet/[id]', params: { id: p.id } })} libelle={`Projet ${p.titre}`} style={{ gap: 6 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <T style={[texte.titleMd, { flex: 1 }]} lignes={2}>{p.titre}</T>
        {p.clos_le ? <Badge>Clos</Badge> : <Badge ton="stable">Ouvert</Badge>}
      </View>
      {p.objet ? <Discret>{p.objet}</Discret> : null}
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <Text style={[texte.monoMd, { color: c.onSurface }]} testID={`projet-code-${p.id}`}>{codeLisible(p.code)}</Text>
        <Discret>· créé le {quand(p.cree_le)}</Discret>
      </View>
    </Card>
  );
}
