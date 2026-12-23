/* Nouveau projet de recherche (X02) : titre et objet. Supabase donne le code à partager
 * aux éleveurs ; le créateur devient responsable du projet. */
import { useQueryClient } from '@tanstack/react-query';
import { router } from 'expo-router';
import { useState } from 'react';

import { messageErreur } from '@/lib/erreurs';
import { erreurTitre } from '@/lib/recherche';
import { creerProjet } from '@/recherche';
import { Button, Card, Discret, Field, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useToast } from '@/ui/toast';

export default function NouveauProjet() {
  const client = useQueryClient();
  const toast = useToast();
  const [titre, setTitre] = useState('');
  const [objet, setObjet] = useState('');
  const [vu, setVu] = useState(false);
  const [refus, setRefus] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState(false);
  const faute = erreurTitre(titre);
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/projets'));

  const creer = async () => {
    setVu(true);
    if (faute) return;
    setRefus(null);
    setEnvoi(true);
    try {
      const p = await creerProjet(titre, objet);
      await client.invalidateQueries({ queryKey: ['recherche', 'projets'] });
      toast('Projet créé');
      router.replace({ pathname: '/projet/[id]', params: { id: p.id } });
    } catch (e) {
      setRefus(messageErreur(e));
    } finally {
      setEnvoi(false);
    }
  };

  return (
    <Ecran titre="Nouveau projet" retour={fermer}>
      {refus ? <Urgence titre="Projet non créé">{refus}</Urgence> : null}
      <Card style={{ gap: 16 }}>
        <Field testID="projet-titre" libelle="Titre" value={titre} onChangeText={setTitre} placeholder="Ratio C/N et croissance, hiver 2027" maxLength={120} erreur={vu ? faute : null} />
        <Field
          testID="projet-objet"
          libelle="Objet (facultatif)"
          aide="Ce que vous cherchez, en une ou deux phrases. Les éleveurs le liront avant d’accepter."
          value={objet}
          onChangeText={setObjet}
          multiline
          maxLength={2000}
        />
      </Card>
      <Discret>Un code de 8 caractères sera créé. Donnez-le aux éleveurs : rien n’est partagé tant qu’ils n’ont pas accepté.</Discret>
      <Button testID="projet-creer" titre="Créer le projet" onPress={creer} chargement={envoi} />
    </Ecran>
  );
}
