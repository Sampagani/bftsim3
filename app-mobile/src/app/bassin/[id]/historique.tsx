/* Historique d'un bassin (J08, J09, J12) : tout ce que les téléphones de la ferme ont noté (tâches,
 * mesures, bilans, réponses au conseiller), avec qui l'a fait, filtrable par jour et par type, et le
 * résumé des 7 derniers jours. Hors ligne : dernier historique connu + saisies de ce téléphone. */
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { ScrollView, Text, View } from 'react-native';

import { EntreeRecue, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { quandHeure } from '@/lib/format';
import { filtrer, FILTRES_TYPE, fusionner, Ligne, resumeSemaine, TypeLigne } from '@/lib/historique';
import { retourOu } from '@/lib/navigation';
import { useSession } from '@/session';
import { texte } from '@/theme';
import { Badge, Button, Card, Chargement, Discret, Section, Vide, Vigilance } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { Puce } from '@/ui/puce';
import { useCouleurs } from '@/ui/theme';

/** Q02 : lignes montrées à la fois (un cycle complet dépasse 2 000 lignes). */
const PAR_PAGE = 50;
const STATUT: Record<Ligne['statut'], string | null> = { serveur: null, envoyee: null, attente: 'En attente', refusee: 'Refusée' };

export default function Historique() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const c = useCouleurs();
  const { journal } = useSession();
  const chemin = `/bassins/${encodeURIComponent(id)}`;
  const info = useLecture<ResumeBassin>(chemin).donnees ?? null;
  const hist = useLecture<EntreeRecue[]>(`${chemin}/journal`);
  const [type, setType] = useState<TypeLigne | 'tout'>('tout');
  const [jour, setJour] = useState<number | null>(null);
  const [montrees, setMontrees] = useState(PAR_PAGE);

  const lignes = fusionner(hist.donnees ?? [], journal, id);
  const jours = [...new Set(lignes.map((l) => l.jour))].sort((a, b) => b - a);
  const toutes = filtrer(lignes, type, jour);
  const vues = toutes.slice(0, montrees);
  const r = info ? resumeSemaine(lignes, info.jour) : null;

  return (
    <Ecran titre="Historique" retour={() => retourOu(router)} repere={info?.nom} rafraichir={hist.rafraichir} enRafraichissement={hist.enRafraichissement}>
      {r ? (
        <Card variante="info" style={{ gap: 4 }}>
          <Text testID="historique-resume" style={[texte.titleLg, { color: c.onSecondaryContainer }]}>Les 7 derniers jours</Text>
          <Text style={[texte.bodyLg, { color: c.onSecondaryContainer }]}>
            {r.faites} tâche{r.faites > 1 ? 's' : ''} faite{r.faites > 1 ? 's' : ''}{r.annulees ? `, ${r.annulees} annulée${r.annulees > 1 ? 's' : ''}` : ''}.
          </Text>
          <Text style={[texte.bodyLg, { color: c.onSecondaryContainer }]}>
            Mesures notées {r.joursMesures} jour{r.joursMesures > 1 ? 's' : ''} sur 7 · {r.bilans} bilan{r.bilans > 1 ? 's' : ''} du soir · {r.morts} mort{r.morts > 1 ? 's' : ''}.
          </Text>
        </Card>
      ) : null}

      <View style={{ gap: 8 }}>
        <Section>Type</Section>
        <View accessibilityRole="radiogroup" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {FILTRES_TYPE.map(([k, t]) => <Puce key={k} seule testID={`historique-type-${k}`} titre={t} choisie={type === k} onPress={() => { setType(k); setMontrees(PAR_PAGE); }} />)}
        </View>
      </View>
      {jours.length > 1 ? (
        <View style={{ gap: 8 }}>
          <Section>Jour</Section>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
            <Puce seule testID="historique-jour-tous" titre="Tous" choisie={jour === null} onPress={() => { setJour(null); setMontrees(PAR_PAGE); }} />
            {jours.map((j) => <Puce key={j} seule testID={`historique-jour-${j}`} titre={`J${j}`} choisie={jour === j} onPress={() => { setJour(j); setMontrees(PAR_PAGE); }} />)}
          </ScrollView>
        </View>
      ) : null}

      {hist.erreur && !hist.donnees ? <Vigilance titre="Historique du serveur indisponible">Voici les saisies de ce téléphone seulement.</Vigilance> : null}
      {hist.chargement && !hist.donnees ? <Chargement /> : null}
      {!hist.chargement && !vues.length ? <Vide titre="Rien à montrer">Aucune entrée pour ce choix.</Vide> : null}
      <View style={{ gap: 8 }}>
        {vues.map((l) => (
          <View key={l.uuid} testID={`historique-${l.uuid}`} style={{ backgroundColor: c.surfaceContainer, borderRadius: 16, padding: 14, gap: 2 }}>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', gap: 8 }}>
              <Text style={[texte.titleLg, { color: c.onSurface, flex: 1 }]}>{l.titre}</Text>
              <Text style={[texte.monoMd, { color: c.onSurfaceVariant }]}>J{l.jour}{l.quand ? ` · ${quandHeure(l.quand)}` : ''}</Text>
            </View>
            <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{l.detail}</Text>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
              {l.par ? <Discret>par {l.par}</Discret> : <Discret>ce téléphone</Discret>}
              {STATUT[l.statut] ? <Badge ton={l.statut === 'refusee' ? 'vigilance' : 'neutre'}>{STATUT[l.statut]}</Badge> : null}
            </View>
          </View>
        ))}
      </View>
      {toutes.length > vues.length ? (
        <Button
          testID="historique-plus"
          genre="secondaire"
          titre={`Voir ${Math.min(PAR_PAGE, toutes.length - vues.length)} de plus (${toutes.length - vues.length} restantes)`}
          onPress={() => setMontrees((n) => n + PAR_PAGE)}
        />
      ) : null}
    </Ecran>
  );
}
