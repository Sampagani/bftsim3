/* Le plan : ce que le modèle prévoit aujourd'hui, à la fin du cycle et semaine par semaine. */
import { View } from 'react-native';

import { Journee, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { avecUnite } from '@/lib/format';
import { BadgeCalage } from '@/ui/badgeCalage';
import { OngletPlan } from '@/ui/bassin/OngletPlan';
import { PageBassin } from '@/ui/bassin/PageBassin';
import { Card, Section, ValueGrid } from '@/ui/composants';

const PREVUS: [string, string, string, number][] = [
  ['poids_moyen', 'Poids moyen', 'g', 1], ['o2', 'Oxygène', 'mg/L', 1], ['tan', 'TAN', 'mg N/L', 2],
  ['no2', 'Nitrite', 'mg N/L', 2], ['tss', 'MES', 'mg/L', 0], ['ph', 'pH', '', 2], ['temp', 'Température', '°C', 1],
];

function PrevuAujourdhui({ info }: { info: ResumeBassin }) {
  const j = Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1));
  const d = useLecture<Journee>(`/bassins/${encodeURIComponent(info.bassin)}/jour/${j}`).donnees;
  const prevus = PREVUS.filter(([k]) => d && d.prevu[k] !== null && d.prevu[k] !== undefined);
  if (!d || !prevus.length) return null;
  return (
    <View style={{ gap: 8 }}>
      <Section>{`Prévu pour le jour ${j}`}</Section>
      <Card><ValueGrid lignes={prevus.map(([k, l, u, nd]) => [l, avecUnite(d.prevu[k], u, nd)])} /></Card>
    </View>
  );
}

export default function PlanBassin() {
  return (
    <PageBassin titre="Le plan">
      {(info) => (
        <>
          <BadgeCalage plan={info.plan} testID="detail-calage" />
          <PrevuAujourdhui info={info} />
          <OngletPlan bassin={info.bassin} jour={info.jour} />
        </>
      )}
    </PageBassin>
  );
}
