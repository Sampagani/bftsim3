/* Projets de recherche (provisoire, étape 4) : projets, fermes consentantes, étape 12. */
import { AVenir } from '@/ui/aVenir';
import { Discret } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';

export default function Projets() {
  return (
    <Ecran titre="Projets">
      <Discret>Vos projets de recherche et les fermes qui acceptent d’y participer.</Discret>
      <AVenir titre="Projets et consentements" etape={12} icone={I.Dossier} points={['Créer un projet, inviter des chercheurs', 'Fermes consentantes, accord révocable', 'Journal de qui a consulté quoi']} />
    </Ecran>
  );
}
