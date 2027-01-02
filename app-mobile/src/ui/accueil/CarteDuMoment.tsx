/* Grande carte de l'accueil : la prochaine tâche avec son bouton orange, ou l'urgence en rouge.
 * En urgence, l'écran ne propose plus de nourrir. */
import { Pressable, StyleSheet, Text, View } from 'react-native';

import type { UrgenceAffichee } from '@/lib/accueil';
import { nombre } from '@/lib/format';
import type { Tache } from '@/lib/maJournee';
import { rayon, tapMin, texte } from '@/theme';
import { Button, Card } from '@/ui/composants';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

/** Nombre en grand, avec son unité en petit. */
function GrandNombre({ valeur, unite, couleur, couleurUnite }: { valeur: string; unite: string; couleur: string; couleurUnite: string }) {
  return (
    <Text numberOfLines={1} style={[texte.bigNumber, { color: couleur }]}>
      {valeur}
      {unite ? <Text style={[texte.message, { color: couleurUnite }]}>{`\u202f${unite}`}</Text> : null}
    </Text>
  );
}

export function CarteTache({ tache, moment, occupe, onFait, onActions }: {
  tache: Tache; moment: string; occupe: boolean; onFait: () => void;
  /** Autres réponses : quantité réelle, plus tard, annuler, pourquoi. */
  onActions: () => void;
}) {
  const c = useCouleurs();
  const bouton = tache.genre === 'repas' ? 'C’est donné' : tache.cochable ? 'C’est fait' : tache.genre === 'releve' ? 'Faire le bilan' : 'Mesurer';
  // Avant l'heure, le bouton reste possible mais ne pousse pas à nourrir en avance.
  const avance = moment === 'Ensuite';
  const Icone = tache.cochable ? I.Coche : tache.genre === 'releve' ? I.Livre : I.Goutte;
  return (
    <Card style={styles.carte}>
      <View testID="accueil-tache" style={styles.ligne}>
        <Text style={[texte.labelMd, { flex: 1, color: moment === 'En retard' ? c.vigilance : c.onSurfaceVariant }]}>{moment}</Text>
        <Pressable testID="accueil-actions" onPress={onActions} accessibilityRole="button" accessibilityLabel={`Autres réponses : ${tache.titre}`} style={({ pressed }) => [styles.points, { opacity: pressed ? 0.6 : 1 }]}>
          <I.Points couleur={c.onSurfaceVariant} taille={22} />
        </Pressable>
      </View>
      <View style={styles.ligne}>
        <View style={{ flex: 1 }}>
          <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface }]}>{tache.titre}</Text>
          <Text style={[texte.bodyLg, { color: c.onSurfaceVariant }]}>{tache.nom}</Text>
        </View>
        {tache.quantite !== null ? <GrandNombre valeur={nombre(tache.quantite, 2)} unite={tache.unite} couleur={c.onSurface} couleurUnite={c.onSurfaceVariant} /> : null}
      </View>
      <Button testID="accueil-fait" genre={avance ? 'secondaire' : 'principal'} titre={bouton} desactive={occupe} icone={<Icone couleur={occupe ? c.onSurfaceVariant : avance ? c.onSecondaryContainer : c.onAccent} />} onPress={onFait} style={styles.bouton} />
    </Card>
  );
}

export function CarteUrgence({ urgence, autres, onVoir, onAlertes }: { urgence: UrgenceAffichee; autres: number; onVoir: () => void; onAlertes: () => void }) {
  const c = useCouleurs();
  const m = urgence.mesure;
  return (
    <Card variante="urgence" style={styles.carte}>
      <View testID="accueil-urgence" accessibilityRole="alert">
        <Text style={[texte.labelSm, { color: c.onUrgence }]}>{`Urgence, ${urgence.nom}`}</Text>
        <View style={[styles.ligne, { marginTop: 4 }]}>
          <Text style={[texte.headlineMd, { flex: 1, color: c.onUrgence }]}>{urgence.titre}</Text>
          {m ? <GrandNombre valeur={nombre(m.valeur, m.dec)} unite={m.unite} couleur={c.onUrgence} couleurUnite={c.onUrgence} /> : null}
        </View>
        <Text style={[texte.bodyLg, { color: c.onUrgence, marginTop: 2 }]}>{urgence.quoiFaire}</Text>
      </View>
      <Pressable testID="accueil-quoi-faire" onPress={onVoir} accessibilityRole="button" style={({ pressed }) => [styles.blanc, { backgroundColor: c.onUrgence, opacity: pressed ? 0.85 : 1 }]}>
        <Text style={[texte.labelLg, { color: c.urgence }]}>Ouvrir le bassin</Text>
      </Pressable>
      {autres > 0 ? (
        <Pressable testID="accueil-alertes" onPress={onAlertes} accessibilityRole="button" style={styles.autres}>
          <Text style={[texte.labelSm, { color: c.onUrgence }]}>{autres === 1 ? 'Voir l’autre alerte' : `Voir les ${autres} autres alertes`}</Text>
        </Pressable>
      ) : null}
    </Card>
  );
}

export function ToutEstFait({ total }: { total: number }) {
  const c = useCouleurs();
  return (
    <Card style={[styles.carte, styles.ligne]}>
      <View style={[styles.rond, { backgroundColor: c.stableContainer }]}><I.Coche couleur={c.stable} taille={24} /></View>
      <View style={{ flex: 1 }}>
        <Text style={[texte.headlineMd, { color: c.onSurface }]}>{total ? 'Rien à faire maintenant' : 'Aucune tâche aujourd’hui'}</Text>
        <Text style={[texte.bodyLg, { color: c.onSurfaceVariant }]}>{total ? 'Vos tâches du jour sont faites ou reportées.' : 'Aucun bassin n’a de tâche dans son plan.'}</Text>
      </View>
    </Card>
  );
}

const styles = StyleSheet.create({
  carte: { paddingTop: 18, paddingBottom: 20 },
  ligne: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  points: { width: tapMin, height: tapMin, marginVertical: -14, marginEnd: -14, alignItems: 'center', justifyContent: 'center' },
  bouton: { marginTop: 14 },
  blanc: { minHeight: 52, marginTop: 14, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
  autres: { minHeight: tapMin, marginBottom: -12, alignItems: 'center', justifyContent: 'center' },
  rond: { width: tapMin, height: tapMin, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
});
