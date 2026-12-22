/* Simulations (provisoire, étape 4) : scénarios, comparaison, calage et essais, étape 13. */
import { AVenir } from '@/ui/aVenir';
import { Discret } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';

export default function Simulations() {
  return (
    <Ecran titre="Simulations">
      <Discret>Le moteur BFTSim sur le serveur : lancer, comparer, caler sur le terrain.</Discret>
      <AVenir titre="Scénarios et calage" etape={13} icone={I.Lecture} points={['Scénarios d’exemple et les vôtres', 'Comparaison de scénarios', 'Calage du modèle sur les mesures', 'Essais témoin / traité']} />
    </Ecran>
  );
}
