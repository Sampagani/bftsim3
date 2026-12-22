/* Outils (provisoire, étape 4) : calculatrices et académie arrivent à l'étape 14. */
import { AVenir } from '@/ui/aVenir';
import { Discret } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';

export default function Outils() {
  return (
    <Ecran titre="Outils">
      <Discret>Des calculs rapides au bord du bassin, et une académie pour apprendre le biofloc pas à pas.</Discret>
      <AVenir titre="Calculatrices" etape={14} icone={I.Calcul} points={['Ration du jour', 'Mélasse pour le rapport C/N', 'Bicarbonate pour l’alcalinité', 'Densité et biomasse']} />
      <AVenir titre="Académie" etape={14} icone={I.Livre} points={['Missions courtes, en français simple', 'Le floc, l’oxygène, l’azote', 'Quiz et fiches à garder hors ligne']} />
    </Ecran>
  );
}
