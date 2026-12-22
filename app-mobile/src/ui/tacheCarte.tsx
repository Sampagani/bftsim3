/* Carte d'une tâche du jour (H03–H04). Repas et apports se cochent au doigt ; les mesures sont
 * faites quand les valeurs sont saisies (la carte ouvre le bassin au bon jour). Les actions
 * « Plus tard » et « Annuler » arrivent avec le prompt 12 (étape 9). */
import { Pressable, Text, View } from 'react-native';

import type { Tache } from '../lib/maJournee';
import { rayon, tapMin, texte } from '../theme';
import * as I from './icones';
import { useCouleurs } from './theme';

const ICONE = { repas: I.Poisson, mesures: I.Goutte, apport: I.Plus, releve: I.Livre } as const;

export function TacheCarte({ tache, onCocher, onOuvrir }: { tache: Tache; onCocher: () => void; onOuvrir: () => void }) {
  const c = useCouleurs();
  const Icone = ICONE[tache.genre];
  const quand = tache.heure ? `${tache.heure} · ` : '';
  const etat = tache.faite ? 'faite' : 'à faire';
  return (
    <View
      testID={`tache-${tache.bassin}-${tache.id}`}
      style={{ flexDirection: 'row', alignItems: 'center', gap: 4, backgroundColor: c.surfaceContainer, borderRadius: rayon.radiusMd, paddingStart: 14, paddingEnd: 4, minHeight: 64 }}>
      <Pressable
        onPress={onOuvrir}
        accessibilityRole="button"
        accessibilityLabel={`${tache.titre}, ${tache.nom}, ${tache.detail}, ${etat}. Ouvrir le bassin`}
        style={({ pressed }) => [{ flex: 1, flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 10 }, pressed && { opacity: 0.7 }]}>
        <Icone couleur={tache.faite ? c.onSurfaceVariant : c.secondary} taille={22} />
        <View style={{ flex: 1 }}>
          <Text style={[texte.titleLg, { color: tache.faite ? c.onSurfaceVariant : c.onSurface, textDecorationLine: tache.faite ? 'line-through' : 'none' }]}>
            {tache.titre}
          </Text>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>
            {quand}
            {tache.nom} · {tache.detail}
          </Text>
        </View>
      </Pressable>
      {tache.cochable ? (
        <Pressable
          testID={`fait-${tache.bassin}-${tache.id}`}
          onPress={onCocher}
          accessibilityRole="checkbox"
          accessibilityState={{ checked: tache.faite }}
          accessibilityLabel={tache.faite ? `Défaire : ${tache.titre}, ${tache.nom}` : `Fait : ${tache.titre}, ${tache.nom}`}
          hitSlop={4}
          style={{ width: tapMin + 8, height: tapMin + 8, alignItems: 'center', justifyContent: 'center' }}>
          <View
            style={{
              width: 34, height: 34, borderRadius: 17, alignItems: 'center', justifyContent: 'center',
              backgroundColor: tache.faite ? c.stable : 'transparent', borderWidth: tache.faite ? 0 : 2, borderColor: c.outline,
            }}>
            {tache.faite ? <I.Coche couleur={c.onPrimary} taille={20} /> : null}
          </View>
        </Pressable>
      ) : (
        <View style={{ width: tapMin + 8, alignItems: 'center' }} accessibilityElementsHidden importantForAccessibility="no">
          {tache.faite ? <I.Coche couleur={c.stable} taille={22} /> : <I.Suivant couleur={c.onSurfaceVariant} taille={20} />}
        </View>
      )}
    </View>
  );
}
