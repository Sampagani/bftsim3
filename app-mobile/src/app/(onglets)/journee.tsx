/* Ma journée (provisoire, étape 4) : le retard d'hier, bassin par bassin. Les tâches du jour de
 * tous les bassins, urgences en tête, arrivent à l'étape 6 (prompt 10). */
import { router } from 'expo-router';

import { useEnRetard } from '@/retard';
import { texte } from '@/theme';
import { Button, Card, Discret, Section, T, Vigilance } from '@/ui/composants';
import { AVenir } from '@/ui/aVenir';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';

export default function Journee() {
  const retard = useEnRetard(true);
  return (
    <Ecran titre="Ma journée">
      {retard.length ? (
        <>
          <Vigilance titre={`${retard.length} bassin${retard.length > 1 ? 's' : ''} en retard`}>
            Le relevé d’hier n’est pas complet. Saisissez ce qui a été mesuré, même en retard.
          </Vigilance>
          {retard.map((r) => (
            <Card key={r.bassin} onPress={() => router.push({ pathname: '/bassin/[id]', params: { id: r.bassin } })} libelle={`Ouvrir ${r.nom}`}>
              <T style={texte.titleLg}>{r.nom}</T>
              <Discret>Manque : {r.manquants.join(', ')}</Discret>
            </Card>
          ))}
        </>
      ) : (
        <Card>
          <T>Aucun relevé en retard.</T>
          <Discret>Les relevés d’hier sont complets pour tous les bassins.</Discret>
        </Card>
      )}
      <Section>Bientôt ici</Section>
      <AVenir
        titre="Les tâches du jour"
        etape={6}
        icone={I.Soleil}
        points={['Tâches de tous les bassins, urgences en tête', 'Repas, mesures et prélèvements à l’heure', 'Bilan du soir']}
      />
      <Button genre="secondaire" titre="Voir mes bassins" onPress={() => router.navigate('/bassins')} />
    </Ecran>
  );
}
