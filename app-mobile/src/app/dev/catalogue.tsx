/* Catalogue des composants Marée (C03) : chaque composant, avec des données d'exemple.
 * Seulement en développement ; sert de banc aux captures clair / sombre. */
import { Redirect, router } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { texte } from '@/theme';
import {
  Badge,
  BoutonGoogle,
  Button,
  Card,
  Chargement,
  Choix,
  Confirmer,
  DayNav,
  Discret,
  ErreurEcran,
  EtatTache,
  FeuilleBas,
  Field,
  Filet,
  Info,
  Interrupteur,
  MessageCard,
  Ou,
  ProgressBar,
  Section,
  Squelette,
  StatusChip,
  T,
  TacheCarte,
  Tabs,
  Toast,
  Urgence,
  ValueGrid,
  Vide,
  Vigilance,
} from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

const ICONES: [string, (p: { couleur: string; taille?: number }) => React.JSX.Element][] = [
  ['Retour', I.Retour], ['Suivant', I.Suivant], ['Coche', I.Coche], ['Bulle', I.Bulle], ['HorsReseau', I.HorsReseau],
  ['Fleche', I.Fleche], ['Calcul', I.Calcul], ['Cle', I.Cle], ['Plus', I.Plus], ['Bas', I.Bas], ['Cloche', I.Cloche],
  ['Horloge', I.Horloge], ['Croix', I.Croix], ['Poisson', I.Poisson], ['Goutte', I.Goutte], ['Livre', I.Livre], ['Photo', I.Photo],
];

export default function Catalogue() {
  const c = useCouleurs();
  const toast = useToast();
  const [onglet, setOnglet] = useState<'a' | 'b' | 'c'>('a');
  const [choix, setChoix] = useState('melasse');
  const [inter, setInter] = useState(true);
  const [taches, setTaches] = useState<EtatTache[]>(['a_faire', 'plus_tard', 'fait']);
  const [confirmer, setConfirmer] = useState(false);
  const [feuille, setFeuille] = useState(false);
  if (!__DEV__) return <Redirect href="/" />;
  const etat = (i: number, e: EtatTache) => setTaches((t) => t.map((x, k) => (k === i ? e : x)));

  return (
    <Ecran titre="Catalogue" retour={() => router.back()} repere="DEV">
      <Section>Textes</Section>
      <T>Texte courant (T) : consignes et explications.</T>
      <Discret>Texte discret : précisions, dates.</Discret>

      <Section>Alertes</Section>
      <Urgence titre="Urgence">Oxygène bas : renforcez l’aération tout de suite.</Urgence>
      <Vigilance titre="Vigilance">Nitrite en hausse depuis 2 jours.</Vigilance>
      <Info>Les consignes apparaîtront quand le plan sera calculé.</Info>
      <Toast>Mesure enregistrée</Toast>

      <Section>États et étiquettes</Section>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        <StatusChip etat="stable">plan prêt</StatusChip>
        <StatusChip etat="vigilance">plan en calcul</StatusChip>
        <StatusChip etat="urgence">alerte</StatusChip>
      </View>
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <Badge ton="stable">calé</Badge>
        <Badge ton="vigilance">non calé</Badge>
        <Badge>brouillon</Badge>
      </View>

      <Section>Tâches du jour</Section>
      <TacheCarte titre="Distribuer l’aliment" quantite="1,79 kg" moment="08:00 · repas 1 sur 3" etat={taches[0]}
        pourquoi="Ration du plan pour le jour 27 : 3 repas de 1,79 kg. Si une alerte oxygène est active, sautez ce repas."
        onFait={() => etat(0, 'fait')} onPlusTard={() => etat(0, 'plus_tard')} onAnnuler={() => etat(0, 'annule')} />
      <TacheCarte titre="Ajouter la mélasse" quantite="0,96 kg" moment="après le repas de midi" etat={taches[1]}
        onFait={() => etat(1, 'fait')} onPlusTard={() => etat(1, 'plus_tard')} onAnnuler={() => etat(1, 'annule')} />
      <TacheCarte titre="Mesurer l’oxygène" moment="06:30" etat={taches[2]}
        onFait={() => etat(2, 'fait')} onPlusTard={() => etat(2, 'plus_tard')} onAnnuler={() => etat(2, 'annule')} />

      <Section>Boutons</Section>
      <Button titre="Principal" onPress={() => toast('Bouton principal')} icone={<I.Fleche couleur={c.onAccent} taille={18} />} />
      <Button titre="Foncé" genre="fonce" onPress={() => {}} />
      <Button titre="Secondaire" genre="secondaire" onPress={() => {}} />
      <Button titre="Tertiaire" genre="tertiaire" onPress={() => {}} />
      <Button titre="Désactivé" onPress={() => {}} desactive />
      <Button titre="En cours" genre="fonce" onPress={() => {}} chargement />
      <Ou />
      <BoutonGoogle onPress={() => {}} />

      <Section>Toasts, dialogues</Section>
      <Button titre="Deux toasts à la suite" genre="secondaire" onPress={() => { toast('Mesure enregistrée'); toast('Envoyée au serveur', { genre: 'info' }); }} />
      <Button titre="Toast d’erreur" genre="secondaire" onPress={() => toast('Envoi impossible', { genre: 'erreur' })} />
      <Button titre="Confirmer…" genre="secondaire" onPress={() => setConfirmer(true)} />
      <Button titre="Feuille du bas…" genre="secondaire" onPress={() => setFeuille(true)} />

      <Section>Saisie</Section>
      <Field libelle="Oxygène dissous" aide="le matin, avant le premier repas" unite="mg/L" nombreSaisi placeholder="5,2" keyboardType="decimal-pad" />
      <Interrupteur libelle="Renouvellement d’eau" valeur={inter} onChange={setInter} />
      <Choix libelle="Source de carbone" options={[['melasse', 'Mélasse'], ['sucre', 'Sucre'], ['amidon', 'Amidon']]} valeur={choix} onChange={setChoix} />

      <Section>Navigation</Section>
      <Tabs onglets={[['a', 'Aujourd’hui'], ['b', 'Plan'], ['c', 'Courbes']]} actif={onglet} onChange={setOnglet} />
      <DayNav j={27} duree={180} date="mardi 22 décembre" aujourdhui precedent={() => {}} suivant={() => {}} />

      <Section>Cartes et valeurs</Section>
      <Card>
        <Text style={[texte.labelMd, { color: c.onSurfaceVariant }]}>Aliment à distribuer</Text>
        <ValueGrid lignes={[['Poids moyen', '86 g'], ['Oxygène', '5,4 mg/L'], ['TAN', '0,42 mg N/L']]} />
        <Filet />
        <ProgressBar part={0.4} />
      </Card>
      <MessageCard quand="22 déc., 08:10" texteMessage="Pensez à vérifier l’aérateur 2 ce matin." lu={false} onSuite={async () => {}} />

      <Section>Chargement, vide, erreur</Section>
      <Chargement />
      <Squelette />
      <Card><Vide titre="Aucun bassin">Ajoutez votre premier bassin pour recevoir son plan.</Vide></Card>
      <Card><ErreurEcran onReessayer={() => toast('Nouvel essai', { genre: 'info' })}>Le serveur ne répond pas. Vos saisies sont gardées.</ErreurEcran></Card>

      <Section>Icônes</Section>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 16 }}>
        {ICONES.map(([nom, Icone]) => (
          <View key={nom} style={{ alignItems: 'center', width: 64, gap: 4 }}>
            <Icone couleur={c.onSurface} taille={24} />
            <Text style={[texte.labelSm, { color: c.onSurfaceVariant }]}>{nom}</Text>
          </View>
        ))}
      </View>

      <Confirmer visible={confirmer} titre="Se déconnecter ?" confirmer="Se déconnecter" danger
        onConfirmer={() => { setConfirmer(false); toast('Déconnecté (exemple)'); }} onAnnuler={() => setConfirmer(false)}>
        Les saisies pas encore envoyées seront perdues.
      </Confirmer>
      <FeuilleBas visible={feuille} titre="Noter une mesure" onFermer={() => setFeuille(false)}>
        <Field libelle="Température" unite="°C" nombreSaisi placeholder="28,0" />
        <Button titre="Enregistrer" onPress={() => { setFeuille(false); toast('Mesure enregistrée'); }} style={{ marginTop: 12 }} />
      </FeuilleBas>
    </Ecran>
  );
}
