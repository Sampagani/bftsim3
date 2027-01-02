/* Page d'un bassin : alertes, messages du conseiller et consignes d'un jour. */
import { Image } from 'expo-image';
import { useState } from 'react';
import { Text, useWindowDimensions, View } from 'react-native';

import { Comparaison, ConsigneQuantite, ErreurApi, Journee } from '@/api';
import { photosBassin } from '@/images';
import { useLecture } from '@/lecture';
import { avecUnite, nombre, quand } from '@/lib/format';
import { reponsesLocales } from '@/lib/journal';
import { chuteDuFloc, flocParJour } from '@/lib/seuils';
import { useSession } from '@/session';
import { rayon, texte } from '@/theme';
import { Card, Chargement, Info, MessageCard, Urgence, ValueGrid, Vigilance } from '@/ui/composants';
import { useCouleurs } from '@/ui/theme';

const CONSIGNES: [ConsigneQuantite, string, string][] = [
  ['carbone_kg', 'Carbone', 'kg'], ['bicarbonate_kg', 'Bicarbonate', 'kg'],
  ['purge_m3', 'Purge des boues', 'm³'],
  ['echange_m3', 'Renouvellement d’eau', 'm³'], ['curage_m3', 'Curage du fond', 'm³'],
  ['sel_kg', 'Sel', 'kg'], ['phosphore_g', 'Phosphore', 'g P'],
];

export function AFaire({ bassin, j, aujourdhui, planPret }: { bassin: string; j: number; aujourdhui: boolean; planPret: boolean }) {
  const c = useCouleurs();
  const petit = useWindowDimensions().height < 700;
  const { journal, repondreMessage } = useSession();
  const lecture = useLecture<Journee>(`/bassins/${encodeURIComponent(bassin)}/jour/${j}`);
  const reel = useLecture<Comparaison>(`/bassins/${encodeURIComponent(bassin)}/comparaison`).donnees?.reel;
  const [faute, setFaute] = useState<string | null>(null);
  const d = lecture.donnees ?? null;
  if (!d) {
    if (!lecture.erreur) return <Chargement />;
    return <Urgence titre="Chargement impossible">{lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ce jour n’a pas encore été ouvert sur ce téléphone.'}</Urgence>;
  }

  // J11 : la réponse au conseiller passe par le journal (marche hors ligne, part avec le réseau).
  const suiteMessage = async (mid: number, statut: 'lu' | 'fait', reponse: string) => {
    try {
      setFaute(null);
      await repondreMessage(bassin, j, { message: mid, statut, reponse });
      await lecture.rafraichir().catch(() => undefined);
    } catch (e) {
      setFaute(e instanceof Error ? e.message : String(e));
    }
  };
  const repondus = reponsesLocales(journal, bassin);

  const ch = d.consignes;
  const autres = ch ? CONSIGNES.filter(([k]) => ch[k]) : [];
  // K10 : chute du floc d'après la semaine passée ; pas en double si le serveur l'a déjà dite.
  const chute = reel ? chuteDuFloc(flocParJour(reel, d.j, {}), d.j) : null;
  const dejaDite = [...d.actions_alerte, ...(d.rappels ?? []), ...d.alertes].some((t) => t.includes('floc s’effondre') || t.includes("floc s'effondre"));
  const urgences = [...d.actions_alerte, ...(chute && !dejaDite ? [chute] : [])];
  const aSurveiller = [...d.alertes, ...(d.rappels ?? [])];

  return (
    <>
      {faute ? <Urgence titre="À corriger">{faute}</Urgence> : null}
      {urgences.length ? <Urgence titre="Urgence">{urgences.join('\n')}</Urgence> : null}
      {lecture.ancien ? <Vigilance titre="Données du téléphone">Pas de réseau : voici les dernières consignes connues pour ce jour.</Vigilance> : null}
      {(d.messages ?? []).map((m) => (
        <MessageCard key={m.id} quand={quand(m.cree_le)} texteMessage={m.texte} lu={m.statut === 'lu' || repondus.has(m.id)} reponseDeja={m.reponse ?? repondus.get(m.id) ?? null} onSuite={(st, rep) => suiteMessage(m.id, st, rep)} />
      ))}
      {aSurveiller.length ? <Vigilance titre="À surveiller">{aSurveiller.join('\n')}</Vigilance> : null}

      {ch ? (
        <Card style={{ gap: 10, paddingTop: urgences.length || petit ? 16 : 10, paddingBottom: 14 }}>
          {/* Urgence : ni photo d'aliment ni heures de repas, l'écran ne pousse plus à nourrir. Petit téléphone : pas la place. */}
          {urgences.length || petit ? null : (
            <Image source={photosBassin.aliment} style={{ height: 92, marginHorizontal: -10, borderRadius: rayon.radiusMd }} contentFit="cover" contentPosition="bottom" transition={200} accessible={false} />
          )}
          <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface }]}>{aujourdhui ? 'À faire aujourd’hui' : `Consignes du jour ${d.j}`}</Text>
          {urgences.length ? <Text style={[texte.titleMd, { color: c.texteErreur }]}>Suivez d’abord l’alerte, avant de nourrir.</Text> : null}
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
            <View style={{ flex: 1 }}>
              <Text style={[texte.titleMd, { color: c.onSurface }]}>Aliment à donner</Text>
              <Text style={[texte.bodyLg, { color: c.onSurfaceVariant }]}>{ch.repas} repas de {avecUnite(ch.aliment_par_repas_kg, 'kg', 2)}</Text>
            </View>
            <Text testID="bassin-aliment" style={[texte.bigNumber, { color: c.onSurface }]}>
              {nombre(ch.aliment_kg, 1)}<Text style={[texte.titleLg, { color: c.onSurfaceVariant }]}> kg</Text>
            </Text>
          </View>
          {urgences.length ? null : <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }} accessible accessibilityLabel={`Heures des repas : ${ch.heures_repas.join(', ')}`}>
            {ch.heures_repas.map((h) => (
              <View key={h} style={{ paddingHorizontal: 12, paddingVertical: 5, borderRadius: rayon.radiusFull, backgroundColor: c.secondaryContainer }}>
                <Text style={[texte.labelMd, { color: c.onSecondaryContainer }]}>{h}</Text>
              </View>
            ))}
          </View>}
          {autres.length ? (
            <View style={{ borderTopWidth: 1, borderTopColor: c.surfaceContainerHigh, paddingTop: 10 }}>
              <ValueGrid lignes={autres.map(([k, l, u]) => [k === 'carbone_kg' && ch.carbone_source ? `${l} (${ch.carbone_source})` : l, avecUnite(ch[k], u, 2)])} />
            </View>
          ) : null}
        </Card>
      ) : d.hors_cycle ? (
        <Info>Ce jour est en dehors du cycle prévu : il n’a pas de consigne.</Info>
      ) : planPret ? (
        <Info>Pas de consigne pour ce jour.</Info>
      ) : null}
    </>
  );
}
