/* Bouton « Comment mesurer ? » et sa feuille : une fiche à la fois (src/contenu/mesures.ts), avec les
 * flèches rondes sur les côtés quand la page demande plusieurs mesures. */
import { useState } from 'react';
import { ScrollView, StyleSheet, Text, useWindowDimensions, View } from 'react-native';

import { FICHES_MESURES } from '@/contenu/mesures';
import { police, rayon, texte } from '@/theme';
import { BoutonAide } from '@/ui/boutonAide';
import { Button } from '@/ui/composants';
import { FeuilleBas } from '@/ui/dialogues';
import { Fleches } from '@/ui/fleches';
import { useCouleurs } from '@/ui/theme';

/** `cles` : mesures affichées sur la page, dans l'ordre. Rien à montrer : pas de bouton. */
export function CommentMesurer({ cles }: { cles: readonly string[] }) {
  const c = useCouleurs();
  const hauteur = useWindowDimensions().height;
  const [ouverte, setOuverte] = useState(false);
  const [choisie, setChoisie] = useState(0);
  const fiches = cles.flatMap((k) => FICHES_MESURES.find((f) => f.cle === k) ?? []);
  const i = Math.min(choisie, fiches.length - 1);
  const fiche = fiches[i];
  if (!fiche) return null;

  const plusieurs = fiches.length > 1;
  const avant = fiches[i - 1], apres = fiches[i + 1];
  return (
    <>
      <BoutonAide testID="mesurer-comment" titre="Comment mesurer ?" onPress={() => { setChoisie(0); setOuverte(true); }} />

      <FeuilleBas visible={ouverte} titre={fiche.nom} onFermer={() => setOuverte(false)}>
        {/* Hauteur fixe : les flèches ne bougent pas d'une fiche à l'autre. */}
        <View style={[styles.cadre, { height: Math.min(hauteur * 0.58, 440) }]}>
          <ScrollView key={fiche.cle} contentContainerStyle={[styles.contenu, plusieurs && styles.entreFleches]}>
            {plusieurs ? <Text testID="comment-page" style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{`Fiche ${i + 1} sur ${fiches.length}`}</Text> : null}
            <Text style={[texte.bodyMd, { color: c.onSurface }]}>{fiche.pourquoi}</Text>
            {fiche.materiel.length ? (
              <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>
                <Text style={{ fontFamily: police.sansDemi, color: c.onSurface }}>Il vous faut : </Text>
                {fiche.materiel.map((m) => m[0].toLowerCase() + m.slice(1)).join(', ')}.
              </Text>
            ) : null}
            {fiche.gestes.map((geste, n) => (
              <View key={geste} accessible accessibilityLabel={`${n + 1}. ${geste}`} style={styles.geste}>
                <View style={[styles.numero, { backgroundColor: c.secondaryContainer }]}>
                  <Text style={[texte.labelMd, { color: c.onSecondaryContainer }]}>{n + 1}</Text>
                </View>
                <Text style={[texte.bodyLg, { flex: 1, color: c.onSurface }]}>{geste}</Text>
              </View>
            ))}
            {fiche.mot ? (
              <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>
                <Text style={{ fontFamily: police.sansDemi, color: c.onSurface }}>{`${fiche.mot.mot} : `}</Text>
                {fiche.mot.sens}
              </Text>
            ) : null}
          </ScrollView>
          <Fleches
            precedent={avant ? { testID: 'comment-precedent', libelle: `Fiche précédente : ${avant.nom}`, onPress: () => setChoisie(i - 1) } : null}
            suivant={apres ? { testID: 'comment-suivant', libelle: `Fiche suivante : ${apres.nom}`, onPress: () => setChoisie(i + 1) } : null}
          />
        </View>
        <Button testID="comment-fermer" genre="fonce" titre="J’ai compris" onPress={() => setOuverte(false)} />
      </FeuilleBas>
    </>
  );
}

const styles = StyleSheet.create({
  cadre: { marginHorizontal: -20, marginBottom: 12 },
  contenu: { paddingHorizontal: 20, paddingBottom: 12, gap: 14 },
  entreFleches: { paddingHorizontal: 46 },
  geste: { flexDirection: 'row', gap: 12 },
  numero: { width: 28, height: 28, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
});
