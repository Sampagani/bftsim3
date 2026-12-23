/* Barre d'onglets selon le rôle (G02, X01).
 * Éleveur, technicien et connexion par code : Ma journée, Bassins, Outils, Profil.
 * Chercheur et administrateur : Projets, Données, Simulations, Profil.
 * Les écrans de pile (bassin, nouveau bassin) s'ouvrent au-dessus, depuis le layout racine (G03). */
import { Tabs } from 'expo-router/js-tabs';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { espaceDuRole } from '@/lib/navigation';
import { texteBadge } from '@/lib/retard';
import { usePlanificateurRappels } from '@/rappels';
import { useEnRetard } from '@/retard';
import { useSession } from '@/session';
import { tapMin, texte } from '@/theme';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

type Icone = (p: { couleur: string; taille?: number }) => React.JSX.Element;
const icone = (Ic: Icone) => function IconeOnglet({ color }: { color: unknown }) {
  return <Ic couleur={String(color)} taille={24} />;
};

export default function Onglets() {
  const c = useCouleurs();
  const bas = useSafeAreaInsets().bottom;
  const { role } = useSession();
  const chercheur = espaceDuRole(role) === 'chercheur';
  const retard = useEnRetard(!chercheur).length;
  const badge = texteBadge(retard);
  usePlanificateurRappels(!chercheur);

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        sceneStyle: { backgroundColor: c.surface },
        tabBarActiveTintColor: c.secondary,
        tabBarInactiveTintColor: c.onSurfaceVariant,
        // Le libellé n'a que la place laissée par l'icône (28) et la marge du bouton (2 × 5) : barre
        // de 72 et ligne de 20, sinon le bas du « j » est coupé (vu en web).
        tabBarLabelStyle: { ...texte.labelMd, lineHeight: 20 },
        // P03 : la barre a une hauteur fixe ; agrandie à 200 %, « Ma journée » devenait « Ma j ». Comme
        // iOS (Large Content Viewer), le libellé garde sa taille ; TalkBack le lit en entier.
        tabBarAllowFontScaling: false,
        // Barre ≥ 56 de haut au-dessus de la zone sûre du bas (prompt 09).
        tabBarStyle: { backgroundColor: c.surfaceContainer, borderTopColor: c.outlineVariant, height: tapMin + 24 + bas, paddingTop: 4, paddingBottom: bas + 4 },
        tabBarBadgeStyle: { backgroundColor: c.accent, color: c.onAccent, ...texte.labelSm },
      }}>
      <Tabs.Screen name="index" options={{ href: null }} />
      <Tabs.Protected guard={!chercheur}>
        <Tabs.Screen
          name="journee"
          options={{
            title: 'Ma journée',
            tabBarIcon: icone(I.Soleil),
            tabBarBadge: badge,
            tabBarAccessibilityLabel: badge ? `Ma journée, ${retard} bassin${retard > 1 ? 's' : ''} en retard` : 'Ma journée',
            tabBarButtonTestID: 'onglet-journee',
          }}
        />
        <Tabs.Screen name="bassins" options={{ title: 'Bassins', tabBarIcon: icone(I.Goutte), tabBarButtonTestID: 'onglet-bassins' }} />
        <Tabs.Screen name="outils" options={{ title: 'Outils', tabBarIcon: icone(I.Calcul), tabBarButtonTestID: 'onglet-outils' }} />
      </Tabs.Protected>
      <Tabs.Protected guard={chercheur}>
        <Tabs.Screen name="projets" options={{ title: 'Projets', tabBarIcon: icone(I.Dossier), tabBarButtonTestID: 'onglet-projets' }} />
        <Tabs.Screen name="donnees" options={{ title: 'Données', tabBarIcon: icone(I.Courbe), tabBarButtonTestID: 'onglet-donnees' }} />
        <Tabs.Screen name="simulations" options={{ title: 'Simulations', tabBarIcon: icone(I.Lecture), tabBarButtonTestID: 'onglet-simulations' }} />
      </Tabs.Protected>
      <Tabs.Screen name="profil" options={{ title: 'Profil', tabBarIcon: icone(I.Personne), tabBarButtonTestID: 'onglet-profil' }} />
    </Tabs>
  );
}
