/* M01–M05 : une calculatrice de l'onglet Outils. Tout se calcule sur le téléphone, hors ligne. */
import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import type { ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { nombre } from '@/lib/format';
import { retourOu } from '@/lib/navigation';
import { evaluer, outil, valeursDeDepart, type Outil, type Valeurs } from '@/lib/outils';
import { useValeursGardees } from '@/outilsGardes';
import { rayon, texte } from '@/theme';
import { Button, Card, Field, Squelette, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { Puce } from '@/ui/puce';
import { useCouleurs } from '@/ui/theme';

type Couleurs = ReturnType<typeof useCouleurs>;

/** Couleur de chaque source de carbone : un bouton par produit, plein quand il est choisi. */
function couleurSource(c: Couleurs, valeur: string): { fond: string; encre: string } {
  if (valeur === 'molasses') return { fond: c.braise, encre: c.onAccent };
  if (valeur === 'wheat_flour') return { fond: c.floc, encre: c.abysse };
  if (valeur === 'wheat_bran') return { fond: c.algue, encre: c.onAccent };
  return { fond: c.lagon, encre: c.onAccent };
}

function BoutonsCouleur({ o, valeurs, changer }: { o: Outil; valeurs: Valeurs; changer: (k: string, v: string) => void }) {
  const c = useCouleurs();
  const ch = o.choix!;
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }} accessibilityRole="radiogroup">
      {ch.options.map((op) => {
        const choisi = valeurs[ch.cle] === op.valeur;
        const k = couleurSource(c, op.valeur);
        return (
          <Pressable
            key={op.valeur}
            testID={`outil-${ch.cle}-${op.valeur}`}
            onPress={() => changer(ch.cle, op.valeur)}
            accessibilityRole="radio"
            accessibilityState={{ checked: choisi }}
            accessibilityLabel={op.libelle}
            style={({ pressed }) => ({
              flexGrow: 1, flexBasis: '45%', minHeight: 48, paddingHorizontal: 12, borderRadius: rayon.radiusFull,
              alignItems: 'center', justifyContent: 'center', flexDirection: 'row', gap: 6,
              backgroundColor: choisi ? k.fond : 'transparent', borderWidth: 2, borderColor: k.fond, opacity: pressed ? 0.7 : 1,
            })}>
            {choisi ? <I.Coche couleur={k.encre} taille={16} /> : null}
            <Text style={[texte.labelLg, { color: choisi ? k.encre : c.onSurface }]}>{op.libelle}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

export default function Calculatrice() {
  const { cle } = useLocalSearchParams<{ cle: string }>();
  const o = outil(String(cle));
  const c = useCouleurs();
  const { valeurs, changer, effacer } = useValeursGardees(String(cle), (g) => (o ? valeursDeDepart(o, g) : {}));

  // Volume du bassin : rempli d'office depuis le bassin choisi, modifiable à la main.
  const avecVolume = !!o?.champs.some((ch) => ch.volumeBassin);
  const bassins = (useLecture<ResumeBassin[]>(avecVolume ? '/bassins' : null).donnees ?? [])
    .filter((b) => !b.archive_le && b.fiche.volume_m3 != null && b.fiche.volume_m3 > 0);
  const [bassinChoisi, setBassin] = useState<string | null>(null);
  const bassin = bassins.find((b) => b.bassin === bassinChoisi) ?? bassins[0] ?? null;
  const volumeBassin = bassin?.fiche.volume_m3 != null ? nombre(bassin.fiche.volume_m3, 1).replace(/\s/g, '') : null;
  const champVolume = o?.champs.find((ch) => ch.volumeBassin)?.cle;
  const volumeVide = !!valeurs && !!champVolume && !valeurs[champVolume];
  useEffect(() => {
    if (volumeVide && champVolume && volumeBassin) changer(champVolume, volumeBassin);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- seulement quand le champ est vide
  }, [volumeVide, champVolume, volumeBassin]);

  if (!o) return <Ecran titre="Outil" retour={() => retourOu(router, '/outils')}><Vide titre="Outil inconnu" /></Ecran>;
  if (!valeurs) return <Ecran titre={o.titre} retour={() => retourOu(router, '/outils')}><Squelette /></Ecran>;
  const r = evaluer(o, valeurs);
  const ton = r.ton;
  const fond = ton === 'danger' ? c.urgence : ton === 'attention' ? c.vigilanceContainer : ton === 'ok' ? c.stable : ton === 'info' ? c.secondaryContainer : c.surfaceContainerHigh;
  const encre = ton === 'danger' ? c.onUrgence : ton === 'attention' ? c.onVigilanceContainer : ton === 'ok' ? c.ecume : ton === 'info' ? c.onSecondaryContainer : c.onSurfaceVariant;
  const bord = ton === 'attention' ? c.vigilance : 'transparent';

  return (
    <Ecran titre={o.titre} retour={() => retourOu(router, '/outils')}>
      {o.choix?.enHaut ? <BoutonsCouleur o={o} valeurs={valeurs} changer={changer} /> : null}

      {/* Résultat en haut : il se met à jour à chaque chiffre tapé. */}
      <View testID="outil-resultat" accessibilityLiveRegion="polite" style={{ backgroundColor: fond, borderRadius: 24, padding: 20, gap: 6, borderWidth: 2, borderColor: bord }}>
        {'message' in r ? (
          <Text style={[texte.bodyLg, { color: encre }]}>{r.message}</Text>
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

      {avecVolume && bassins.length > 1 ? (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {bassins.map((b) => (
            <Puce key={b.bassin} titre={b.nom} seule choisie={b.bassin === bassin?.bassin}
              onPress={() => { setBassin(b.bassin); if (champVolume) changer(champVolume, nombre(b.fiche.volume_m3!, 1).replace(/\s/g, '')); }} />
          ))}
        </View>
      ) : null}

      <Card style={{ gap: 14 }}>
        {o.champs.map((ch) => (
          <Field
            key={ch.cle}
            testID={`outil-${ch.cle}`}
            libelle={ch.libelle}
            unite={ch.unite || undefined}
            value={valeurs[ch.cle] ?? ''}
            onChangeText={(t) => changer(ch.cle, t)}
            keyboardType="decimal-pad"
            nombreSaisi
            maxLength={10}
          />
        ))}
        {o.choix && !o.choix.enHaut ? (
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

      <Button
        testID="outil-effacer"
        titre="Effacer les valeurs"
        genre="secondaire"
        icone={<I.Poubelle couleur={c.onSurface} taille={18} />}
        onPress={() => {
          const v = valeursDeDepart(o, null);
          if (champVolume && volumeBassin) v[champVolume] = volumeBassin;
          effacer(v);
        }}
      />
    </Ecran>
  );
}
