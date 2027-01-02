/* Barre d'onglets selon le rôle (G02, X01).
 * Éleveur, technicien et connexion par code : Accueil, Bassins, Outils, Profil (pilule foncée). Ma journée
 * s'ouvre depuis l'accueil, sans onglet à elle.
 * Chercheur et administrateur : Projets, Données, Simulations, Profil.
 * Les écrans de pile (bassin, nouveau bassin) s'ouvrent au-dessus, depuis le layout racine (G03). */
import { Tabs } from 'expo-router/js-tabs';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { espaceDuRole } from '@/lib/navigation';
import { usePlanificateurRappels } from '@/rappels';
import { useEnRetard } from '@/retard';
import { useSession } from '@/session';
import { rayon, tapMin, texte } from '@/theme';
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
  usePlanificateurRappels(!chercheur);

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        sceneStyle: { backgroundColor: c.surface },
        tabBarActiveTintColor: chercheur ? c.secondary : c.barre,
        tabBarInactiveTintColor: chercheur ? c.onSurfaceVariant : c.onVoile,
        // Le libellé n'a que la place laissée par l'icône (28) et la marge du bouton (2 × 5) : barre
        // de 72 et ligne de 20, sinon le bas du « j » est coupé (vu en web).
        tabBarLabelStyle: { ...texte.labelMd, lineHeight: 20 },
        // P03 : la barre a une hauteur fixe ; agrandie à 200 %, « Ma journée » devenait « Ma j ». Comme
        // iOS (Large Content Viewer), le libellé garde sa taille ; TalkBack le lit en entier.
        tabBarAllowFontScaling: false,
        // Barre ≥ 56 de haut au-dessus de la zone sûre du bas (prompt 09).
        tabBarStyle: chercheur
          ? { backgroundColor: c.surfaceContainer, borderTopColor: c.outlineVariant, height: tapMin + 24 + bas, paddingTop: 4, paddingBottom: bas + 4 }
          : { backgroundColor: c.barre, borderTopWidth: 0, elevation: 0, height: 64, marginTop: 4, marginBottom: 12 + bas, marginHorizontal: 16, paddingTop: 6, paddingBottom: 6, paddingHorizontal: 6, borderRadius: rayon.radiusFull, overflow: 'hidden' },
        tabBarActiveBackgroundColor: chercheur ? undefined : c.onVoile,
        tabBarItemStyle: chercheur ? undefined : { borderRadius: rayon.radiusFull, overflow: 'hidden' },
        tabBarBadgeStyle: { backgroundColor: c.accent, color: c.onAccent, ...texte.labelSm },
      }}>
      <Tabs.Screen name="index" options={{ href: null }} />
      <Tabs.Protected guard={!chercheur}>
        <Tabs.Screen
          name="accueil"
          options={{
            title: 'Accueil',
            tabBarIcon: icone(I.Maison),
            tabBarAccessibilityLabel: retard ? `Accueil, ${retard} bassin${retard > 1 ? 's' : ''} en retard` : 'Accueil',
            tabBarButtonTestID: 'onglet-accueil',
          }}
        />
        <Tabs.Screen name="journee" options={{ href: null }} />
        <Tabs.Screen name="bassins" options={{ title: 'Bassins', tabBarIcon: icone(I.Cuve), tabBarButtonTestID: 'onglet-bassins' }} />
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
