/* M01–M05 : une calculatrice de l'onglet Outils. Tout se calcule sur le téléphone, hors ligne. */
import { router, useLocalSearchParams } from 'expo-router';
import { Text, View } from 'react-native';

import { retourOu } from '@/lib/navigation';
import { outil, valeursDeDepart } from '@/lib/outils';
import { useValeursGardees } from '@/outilsGardes';
import { texte } from '@/theme';
import { Button, Card, Discret, Field, Info, Squelette, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { Puce } from '@/ui/puce';
import { useCouleurs } from '@/ui/theme';

export default function Calculatrice() {
  const { cle } = useLocalSearchParams<{ cle: string }>();
  const o = outil(String(cle));
  const c = useCouleurs();
  const { valeurs, changer, effacer } = useValeursGardees(String(cle), (g) => (o ? valeursDeDepart(o, g) : {}));

  if (!o) return <Ecran titre="Outil" retour={() => retourOu(router, '/outils')}><Vide titre="Outil inconnu" /></Ecran>;
  if (!valeurs) return <Ecran titre={o.titre} retour={() => retourOu(router, '/outils')}><Squelette /></Ecran>;
  const r = o.calculer(valeurs);
  const fond = typeof r === 'string' ? c.surfaceContainer : r.ton === 'attention' ? c.vigilanceContainer : r.ton === 'ok' ? c.stableContainer : c.surfaceContainerHigh;
  const encre = typeof r === 'string' ? c.onSurfaceVariant : r.ton === 'attention' ? c.onVigilanceContainer : r.ton === 'ok' ? c.onStableContainer : c.onSurface;

  return (
    <Ecran titre={o.titre} retour={() => retourOu(router, '/outils')}>
      <Discret>{o.resume}</Discret>

      {/* Résultat en haut : il se met à jour à chaque chiffre tapé. */}
      <View testID="outil-resultat" accessibilityLiveRegion="polite" style={{ backgroundColor: fond, borderRadius: 24, padding: 20, gap: 6 }}>
        {typeof r === 'string' ? (
          <Text style={[texte.bodyLg, { color: encre }]}>{r}</Text>
        ) : (
          <>
            <Text style={{ color: encre }}>
              <Text testID="outil-chiffre" style={[texte.monoMd, { fontSize: 40, lineHeight: 48, color: encre }]}>{r.chiffre}</Text>
              {r.unite ? <Text style={[texte.titleMd, { color: encre }]}>{`  ${r.unite}`}</Text> : null}
            </Text>
            <Text style={[texte.bodyLg, { color: encre }]}>{r.phrase}</Text>
            {r.lignes.map(([k, v]) => (
              <Text key={k} style={[texte.bodyMd, { color: encre }]}>{k} : <Text style={texte.monoMd}>{v}</Text></Text>
            ))}
          </>
        )}
      </View>

      <Card style={{ gap: 14 }}>
        {o.champs.map((ch) => (
          <Field
            key={ch.cle}
            testID={`outil-${ch.cle}`}
            libelle={ch.libelle}
            unite={ch.unite || undefined}
            aide={ch.aide}
            value={valeurs[ch.cle] ?? ''}
            onChangeText={(t) => changer(ch.cle, t)}
            keyboardType="decimal-pad"
            nombreSaisi
            maxLength={10}
          />
        ))}
        {o.choix ? (
          <View style={{ gap: 8 }}>
            <Text style={[texte.labelLg, { color: c.onSurface }]}>{o.choix.libelle}</Text>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
              {o.choix.options.map((op) => (
                <Puce key={op.valeur} testID={`outil-${o.choix!.cle}-${op.valeur}`} titre={op.libelle} choisie={valeurs[o.choix!.cle] === op.valeur} seule onPress={() => changer(o.choix!.cle, op.valeur)} />
              ))}
            </View>
          </View>
        ) : null}
      </Card>

      {typeof r !== 'string' ? <Info>Source : {r.source}</Info> : null}
      <Discret>Les valeurs restent sur ce téléphone pour la prochaine fois.</Discret>
      <Button testID="outil-effacer" titre="Effacer les valeurs" genre="tertiaire" onPress={() => effacer(valeursDeDepart(o, null))} />
    </Ecran>
  );
}
