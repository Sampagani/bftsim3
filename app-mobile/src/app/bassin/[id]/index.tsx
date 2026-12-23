import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { appel, ErreurApi, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { retourOu } from '@/lib/navigation';
import { useSession } from '@/session';
import { police, texte } from '@/theme';
import { BadgeCalage } from '@/ui/badgeCalage';
import { Button, Card, Chargement, Confirmer, Discret, ProgressBar, Tabs, Urgence, Vigilance } from '@/ui/composants';
import { OngletCourbes } from '@/ui/bassin/OngletCourbes';
import { OngletJour } from '@/ui/bassin/OngletJour';
import { OngletPlan } from '@/ui/bassin/OngletPlan';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

type Onglet = 'jour' | 'plan' | 'courbes';

export default function Bassin() {
  // j : jour à ouvrir (lien « Corriger » d'une saisie refusée, F07).
  const { id, j: jLien } = useLocalSearchParams<{ id: string; j?: string }>();
  const c = useCouleurs();
  const { cfg } = useSession();
  // B08 : tant que le plan est en calcul, relu toutes les 5 s (refetchInterval, plus de setTimeout).
  const lecture = useLecture<ResumeBassin>(`/bassins/${encodeURIComponent(id)}`, {
    refetchInterval: (d) => (d && (!d.plan || d.plan.statut === 'calcul') ? 5000 : false),
  });
  const info = lecture.donnees ?? null;
  const [onglet, setOnglet] = useState<Onglet>('jour');
  const [jChoisi, setJ] = useState<number | null>(jLien !== undefined && /^\d+$/.test(jLien) ? Number(jLien) : null);
  const j = jChoisi ?? (info ? Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1)) : null);
  const [faute, setFaute] = useState<string | null>(null);
  const erreur = faute ?? (lecture.erreur ? (lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ce bassin n’a pas encore été ouvert sur ce téléphone.') : null);

  const p = info?.plan;
  // I09 : relancer seulement un plan en échec (un plan prêt est figé : le serveur répond 409), après confirmation.
  const [aConfirmer, setAConfirmer] = useState(false);
  const [relance, setRelance] = useState(false);
  const relancer = async () => {
    if (!cfg) return;
    setRelance(true);
    try {
      await appel(cfg, `/bassins/${encodeURIComponent(id)}/plan`, { method: 'POST' });
      setFaute(null);
      await lecture.rafraichir();
    } catch (e) {
      setFaute(e instanceof ErreurApi ? e.message : 'Pas de réseau : réessayez quand le réseau revient.');
    } finally {
      setRelance(false);
      setAConfirmer(false);
    }
  };

  return (
    <Ecran titre={info?.nom ?? 'Bassin'} retour={() => retourOu(router)} repere={info && j !== null ? `J${j} / ${info.fiche.duree_j}` : undefined}>
      {erreur ? <Urgence titre="Problème">{erreur}</Urgence> : null}
      {!info && !erreur ? <Chargement /> : null}
      {info && (!p || p.statut === 'calcul') ? (
        <Card variante="info">
          <Text style={[texte.labelLg, { fontSize: 16, color: c.onSecondaryContainer }]}>Calcul du plan du cycle en cours</Text>
          <Discret>Environ une minute. Cet écran se met à jour tout seul.</Discret>
          <ProgressBar part={p?.progression ?? 0} />
        </Card>
      ) : null}
      {p?.statut === 'echec' ? (
        <Vigilance titre="Plan en échec">
          {(p.message ?? 'Le calcul du plan a échoué.') + '\n'}
          <Text testID="plan-relancer" onPress={() => setAConfirmer(true)} accessibilityRole="button" style={{ fontFamily: police.sansDemi, textDecorationLine: 'underline' }}>Relancer le calcul</Text>
        </Vigilance>
      ) : null}
      {info ? <BadgeCalage plan={info.plan} testID="detail-calage" /> : null}
      {info ? (
        <Tabs<Onglet> onglets={[['jour', 'Aujourd’hui'], ['plan', 'Plan'], ['courbes', 'Courbes']]} actif={onglet} onChange={setOnglet} />
      ) : null}
      {info && j !== null && onglet === 'jour' ? (
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <Button testID="detail-bilan" genre="secondaire" titre="Bilan" icone={<I.Livre couleur={c.secondary} taille={18} />} style={{ flex: 1 }}
            onPress={() => router.push({ pathname: '/bassin/[id]/bilan', params: { id: info.bassin, j: String(j) } })} />
          <Button testID="detail-historique" genre="secondaire" titre="Historique" icone={<I.Horloge couleur={c.secondary} taille={18} />} style={{ flex: 1 }}
            onPress={() => router.push({ pathname: '/bassin/[id]/historique', params: { id: info.bassin } })} />
        </View>
      ) : null}
      {info && j !== null && onglet === 'jour' ? <OngletJour key={`${j}-${info.plan?.statut ?? 'aucun'}`} info={info} j={j} setJ={setJ} /> : null}
      {info && onglet === 'plan' ? <OngletPlan bassin={info.bassin} jour={info.jour} /> : null}
      {info && onglet === 'courbes' ? <OngletCourbes bassin={info.bassin} jour={info.jour} /> : null}
      <Confirmer
        visible={aConfirmer}
        titre="Relancer le plan ?"
        confirmer="Relancer le calcul"
        danger
        chargement={relance}
        onConfirmer={relancer}
        onAnnuler={() => setAConfirmer(false)}
        testID="relancer">
        Un nouveau calcul du plan de référence démarre, avec la fiche du bassin et le calage actuel de la ferme. Vos mesures sont gardées. Le calcul prend environ une minute.
      </Confirmer>
    </Ecran>
  );
}
