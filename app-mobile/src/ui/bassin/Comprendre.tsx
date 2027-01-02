/* Bouton « Comprendre » de l'écran Courbes et sa feuille : la fiche de la courbe affichée
 * (src/contenu/courbes.ts), puis le mode d'emploi commun, avec les flèches rondes sur les côtés. */
import { ReactNode, useState } from 'react';
import { ScrollView, StyleSheet, Text, useWindowDimensions, View } from 'react-native';

import { FICHES_COURBES, LIRE_UNE_COURBE } from '@/contenu/courbes';
import type { CoteCourbe } from '@/types/contenu';
import { police, rayon, texte } from '@/theme';
import { BoutonAide } from '@/ui/boutonAide';
import { Button } from '@/ui/composants';
import { FeuilleBas } from '@/ui/dialogues';
import { Fleches } from '@/ui/fleches';
import { useCouleurs } from '@/ui/theme';

export function Comprendre({ cle }: { cle: string }) {
  const c = useCouleurs();
  const hauteur = useWindowDimensions().height;
  const [ouverte, setOuverte] = useState(false);
  const [modeDemploi, setModeDemploi] = useState(false);
  const fiche = FICHES_COURBES.find((f) => f.cle === cle);
  if (!fiche) return null;

  return (
    <>
      <BoutonAide testID="courbes-comprendre" titre="Comprendre" onPress={() => { setModeDemploi(false); setOuverte(true); }} />
      <FeuilleBas visible={ouverte} titre={modeDemploi ? 'Lire une courbe' : fiche.nom} onFermer={() => setOuverte(false)}>
        {/* Hauteur fixe : les flèches ne bougent pas d'une page à l'autre. */}
        <View style={[styles.cadre, { height: Math.min(hauteur * 0.58, 440) }]}>
          <ScrollView key={modeDemploi ? 'lire' : fiche.cle} contentContainerStyle={styles.contenu}>
            {modeDemploi ? (
              LIRE_UNE_COURBE.map((t) => <Point key={t}>{t}</Point>)
            ) : (
              <>
                <Text style={[texte.bodyMd, { color: c.onSurface }]}>{fiche.montre}</Text>
                <Cote titre="Au-dessus du plan" cote={fiche.auDessus} />
                <Cote titre="En dessous du plan" cote={fiche.enDessous} />
                {fiche.regarderAussi ? (
                  <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>
                    <Text style={{ fontFamily: police.sansDemi, color: c.onSurface }}>Regardez aussi : </Text>
                    {fiche.regarderAussi[0].toLowerCase() + fiche.regarderAussi.slice(1)}
                  </Text>
                ) : null}
              </>
            )}
          </ScrollView>
          <Fleches
            precedent={modeDemploi ? { testID: 'comprendre-precedent', libelle: `Page précédente : ${fiche.nom}`, onPress: () => setModeDemploi(false) } : null}
            suivant={modeDemploi ? null : { testID: 'comprendre-suivant', libelle: 'Page suivante : lire une courbe', onPress: () => setModeDemploi(true) }}
          />
        </View>
        <Button testID="comprendre-fermer" genre="fonce" titre="J’ai compris" onPress={() => setOuverte(false)} />
      </FeuilleBas>
    </>
  );
}

function Cote({ titre, cote }: { titre: string; cote: CoteCourbe }) {
  const c = useCouleurs();
  return (
    <View style={{ gap: 6 }}>
      <Text style={[texte.labelLg, { color: c.onSurface }]}>{titre}</Text>
      <Text style={[texte.bodyMd, { color: c.onSurface }]}>{cote.sens}</Text>
      {cote.faire ? (
        <View style={[styles.alerte, { borderColor: c.texteErreur }]}>
          <Text style={[texte.labelMd, { color: c.texteErreur }]}>Dans la zone rouge</Text>
          {cote.faire.map((t) => <Point key={t}>{t}</Point>)}
        </View>
      ) : null}
    </View>
  );
}

function Point({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  return (
    <View style={styles.ligne}>
      <View style={[styles.puce, { backgroundColor: c.secondary }]} />
      <Text style={[texte.bodyMd, { flex: 1, color: c.onSurface }]}>{children}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  cadre: { marginHorizontal: -20, marginBottom: 12 },
  contenu: { paddingHorizontal: 46, paddingBottom: 12, gap: 14 },
  alerte: { gap: 6, padding: 12, borderWidth: 1, borderStyle: 'dashed', borderRadius: rayon.radiusMd },
  ligne: { flexDirection: 'row', gap: 10 },
  puce: { width: 6, height: 6, borderRadius: rayon.radiusFull, marginTop: 9 },
});
