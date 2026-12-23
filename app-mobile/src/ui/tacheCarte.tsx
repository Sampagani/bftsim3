/* Carte d'une tâche du jour (H03–H04, J01–J10). Repas et apports se cochent au doigt (le rond) ;
 * les mesures sont faites quand les valeurs sont saisies (la carte ouvre le bassin au bon jour).
 * Le bouton « … » ouvre les autres réponses : quantité réelle, plus tard, annuler, pourquoi. */
import { Pressable, Text, View } from 'react-native';

import { libelleSuite, type Tache } from '../lib/maJournee';
import { rayon, tapMin, texte } from '../theme';
import { Badge } from './cartes';
import * as I from './icones';
import { useCouleurs } from './theme';

const ICONE = { repas: I.Poisson, mesures: I.Goutte, apport: I.Plus, releve: I.Livre } as const;

export function TacheCarte({ tache, enRetard = false, onCocher, onOuvrir, onActions }: {
  tache: Tache; enRetard?: boolean; onCocher: () => void; onOuvrir: () => void; onActions?: () => void;
}) {
  const c = useCouleurs();
  const Icone = ICONE[tache.genre];
  const quand = tache.heure ? `${tache.heure} · ` : '';
  const fini = tache.faite || tache.etat === 'annule';
  const etat = tache.faite ? 'faite' : tache.etat === 'annule' ? 'annulée' : tache.etat === 'plus_tard' ? 'reportée' : 'à faire';
  const suite = libelleSuite(tache);
  return (
    <View
      testID={`tache-${tache.bassin}-${tache.id}`}
      style={{ flexDirection: 'row', alignItems: 'center', gap: 2, backgroundColor: c.surfaceContainer, borderRadius: rayon.radiusMd, paddingStart: 14, paddingEnd: 2, minHeight: 64 }}>
      <Pressable
        onPress={onOuvrir}
        accessibilityRole="button"
        accessibilityLabel={`${tache.titre}, ${tache.nom}, ${tache.detail}, ${etat}${enRetard ? ', en retard' : ''}. Ouvrir le bassin`}
        style={({ pressed }) => [{ flex: 1, flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 10 }, pressed && { opacity: 0.7 }]}>
        <Icone couleur={fini ? c.onSurfaceVariant : c.secondary} taille={22} />
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={[texte.titleLg, { color: fini ? c.onSurfaceVariant : c.onSurface, textDecorationLine: fini ? 'line-through' : 'none' }]}>
            {tache.titre}
          </Text>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>
            {quand}
            {tache.nom} · {tache.detail}
          </Text>
          {suite ? <Text testID={`suite-${tache.bassin}-${tache.id}`} style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{suite}</Text> : null}
          {enRetard ? <View style={{ flexDirection: 'row', marginTop: 2 }}><Badge ton="vigilance">En retard</Badge></View> : null}
        </View>
      </Pressable>
      {onActions ? (
        <Pressable
          testID={`actions-${tache.bassin}-${tache.id}`}
          onPress={onActions}
          accessibilityRole="button"
          accessibilityLabel={`Autres actions : ${tache.titre}, ${tache.nom}`}
          style={{ width: tapMin, height: tapMin + 8, alignItems: 'center', justifyContent: 'center' }}>
          <I.Points couleur={c.onSurfaceVariant} taille={22} />
        </Pressable>
      ) : null}
      {tache.cochable && tache.etat !== 'annule' ? (
        <Pressable
          testID={`fait-${tache.bassin}-${tache.id}`}
          onPress={onCocher}
          accessibilityRole="checkbox"
          accessibilityState={{ checked: tache.faite }}
          aria-checked={tache.faite}
          accessibilityLabel={tache.faite ? `Défaire : ${tache.titre}, ${tache.nom}` : `Fait : ${tache.titre}, ${tache.nom}`}
          hitSlop={4}
          style={{ width: tapMin + 4, height: tapMin + 8, alignItems: 'center', justifyContent: 'center' }}>
          <View
            style={{
              width: 34, height: 34, borderRadius: 17, alignItems: 'center', justifyContent: 'center',
              backgroundColor: tache.faite ? c.stable : 'transparent', borderWidth: tache.faite ? 0 : 2, borderColor: c.outline,
            }}>
            {tache.faite ? <I.Coche couleur={c.onPrimary} taille={20} /> : null}
          </View>
        </Pressable>
      ) : (
        <View style={{ width: tapMin + 4, alignItems: 'center' }} accessibilityElementsHidden importantForAccessibility="no">
          {tache.faite ? <I.Coche couleur={c.stable} taille={22} /> : tache.etat === 'annule' ? <I.Croix couleur={c.onSurfaceVariant} taille={20} /> : <I.Suivant couleur={c.onSurfaceVariant} taille={20} />}
        </View>
      )}
    </View>
  );
}
