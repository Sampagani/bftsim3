/* M01–M05 : une calculatrice de l'onglet Outils. Tout se calcule sur le téléphone, hors ligne. */
import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useState } from 'react';
import { Text, View } from 'react-native';

import type { ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { nombre } from '@/lib/format';
import { retourOu } from '@/lib/navigation';
import { evaluer, outil, valeursDeDepart, type Outil, type Valeurs } from '@/lib/outils';
import { useValeursGardees } from '@/outilsGardes';
import { texte } from '@/theme';
import { Button, Card, Choix, Field, Squelette, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

function ChoixOutil({ o, valeurs, changer }: { o: Outil; valeurs: Valeurs; changer: (k: string, v: string) => void }) {
  const ch = o.choix!;
  return (
    <Choix
      testID={`outil-${ch.cle}`}
      libelle={ch.libelle}
      options={ch.options.map((op): [string, string] => [op.valeur, op.libelle])}
      valeur={valeurs[ch.cle]}
      onChange={(k) => changer(ch.cle, k)}
    />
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
      {o.choix?.enHaut ? <ChoixOutil o={o} valeurs={valeurs} changer={changer} /> : null}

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
        <Choix
          libelle="Bassin"
          options={bassins.map((b): [string, string] => [b.bassin, b.nom])}
          valeur={bassin?.bassin ?? ''}
          onChange={(k) => {
            setBassin(k);
            const b = bassins.find((x) => x.bassin === k);
            if (b && champVolume) changer(champVolume, nombre(b.fiche.volume_m3!, 1).replace(/\s/g, ''));
          }}
        />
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
        {o.choix && !o.choix.enHaut ? <ChoixOutil o={o} valeurs={valeurs} changer={changer} /> : null}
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
