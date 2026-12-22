/* Données des fermes (provisoire, étape 4) : données anonymisées et export CSV, étape 12. */
import { AVenir } from '@/ui/aVenir';
import { Discret } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';

export default function Donnees() {
  return (
    <Ecran titre="Données">
      <Discret>Mesures des bassins des fermes consentantes, sans nom ni position précise.</Discret>
      <AVenir titre="Données anonymisées" etape={12} icone={I.Courbe} points={['Mesures par bassin et par jour', 'Prévu par le plan et mesuré, empilés', 'Export CSV']} />
    </Ecran>
  );
}
