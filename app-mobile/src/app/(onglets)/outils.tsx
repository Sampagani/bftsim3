/* Onglet Outils : calculatrices hors ligne (M01–M06) et académie (N01–N08). */
import { router } from 'expo-router';
import { Text, View } from 'react-native';

import { useProgression } from '@/academie';
import { MISSIONS } from '@/lib/academie/missions';
import { badges } from '@/lib/academie/progression';
import { OUTILS } from '@/lib/outils';
import { texte } from '@/theme';
import { Badge, Card, Discret, Section } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

export default function Outils() {
  const c = useCouleurs();
  const p = useProgression();
  const b = badges(p, MISSIONS.length);
  return (
    <Ecran titre="Outils">
      <Discret>Des calculs rapides au bord du bassin, sans réseau, et une académie pour apprendre le biofloc pas à pas.</Discret>

      <Section>Calculatrices</Section>
      {OUTILS.map((o) => (
        <Card key={o.cle} onPress={() => router.push({ pathname: '/outil/[cle]', params: { cle: o.cle } })} libelle={o.titre} style={{ gap: 4 }}>
          <View testID={`outils-${o.cle}`} style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
            <I.Calcul couleur={c.primary} />
            <Text style={[texte.titleMd, { color: c.onSurface, flex: 1 }]}>{o.titre}</Text>
            <I.Fleche couleur={c.onSurfaceVariant} />
          </View>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{o.resume}</Text>
        </Card>
      ))}

      <Section>Académie</Section>
      <Discret>Cinq situations de terrain. Vos choix sont comparés à ceux du pilote de BFTSim, puis un quiz de 5 questions.</Discret>
      {MISSIONS.map((m) => {
        const r = p.missions[m.id];
        return (
          <Card key={m.id} onPress={() => router.push({ pathname: '/academie/[id]', params: { id: m.id } })} libelle={`Mission ${m.numero} : ${m.titre}`} style={{ gap: 6 }}>
            <View testID={`academie-${m.id}`} style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
              <Text style={[texte.monoMd, { color: c.primary, fontSize: 22, lineHeight: 28 }]}>{m.numero}</Text>
              <Text style={[texte.titleMd, { color: c.onSurface, flex: 1 }]}>{m.titre}</Text>
              {r && r.parties > 0 ? <Badge ton={r.meilleur === 100 ? 'stable' : 'neutre'}>{`${r.meilleur} %`}</Badge> : null}
            </View>
            <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{m.resume}</Text>
            {r?.quiz !== null && r?.quiz !== undefined ? <Discret>{`Quiz : ${r.quiz} sur 5`}</Discret> : null}
          </Card>
        );
      })}

      <Section>Badges</Section>
      <View testID="academie-badges" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {b.map((x) => (
          <View key={x.cle} accessibilityLabel={`${x.titre} : ${x.texte}${x.gagne ? ', gagné' : ', pas encore'}`}
            style={{ paddingHorizontal: 14, paddingVertical: 10, borderRadius: 16, backgroundColor: x.gagne ? c.stableContainer : c.surfaceContainer, opacity: x.gagne ? 1 : 0.7, minWidth: 140, flexGrow: 1, flexBasis: 140 }}>
            <Text style={[texte.labelLg, { color: x.gagne ? c.onStableContainer : c.onSurfaceVariant }]}>{x.gagne ? '✓ ' : ''}{x.titre}</Text>
            <Text style={[texte.bodyMd, { color: x.gagne ? c.onStableContainer : c.onSurfaceVariant }]}>{x.texte}</Text>
          </View>
        ))}
      </View>
      <Discret>La progression reste sur ce téléphone.</Discret>
    </Ecran>
  );
}
