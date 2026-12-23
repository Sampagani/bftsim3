/* Nouvel essai contrôlé (X12) : bassins témoins et traités (alias du projet), traitement, grandeur
 * suivie, fenêtre en jours du cycle, mesures prévues. Le protocole est gardé dans Supabase (table
 * essais) ; il ne contient aucune donnée de ferme. Pour choisir les bassins, il faut ouvrir les
 * données du projet (accès noté au journal des fermes). */
import { useQueryClient } from '@tanstack/react-query';
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { lireNombre } from '@/lib/format';
import { variablesMesurees } from '@/lib/recherche';
import { erreurEssai } from '@/lib/simulations';
import { useDictionnaire, useDonnees } from '@/recherche';
import { creerEssai } from '@/simulations';
import { Button, Card, Discret, ErreurEcran, Field, Section, Squelette, T, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { Puce } from '@/ui/puce';
import { useToast } from '@/ui/toast';

export default function NouvelEssai() {
  const { projet } = useLocalSearchParams<{ projet: string }>();
  const toast = useToast();
  const client = useQueryClient();
  const [lire, setLire] = useState(false);
  const donnees = useDonnees(lire ? projet : null);
  const dico = useDictionnaire();
  const [titre, setTitre] = useState('');
  const [traitement, setTraitement] = useState('');
  const [variable, setVariable] = useState<string | null>(null);
  const [temoins, setTemoins] = useState<string[]>([]);
  const [traites, setTraites] = useState<string[]>([]);
  const [debut, setDebut] = useState('0');
  const [fin, setFin] = useState('');
  const [prevues, setPrevues] = useState('');
  const [vu, setVu] = useState(false);
  const [envoi, setEnvoi] = useState(false);
  const [faute, setFaute] = useState<string | null>(null);
  const fermer = () => (router.canGoBack() ? router.back() : router.replace({ pathname: '/projet/[id]', params: { id: projet } }));

  const d = donnees.data;
  const bassins = d ? d.fermes.flatMap((f) => f.bassins.map((b) => b.alias)) : [];
  const mesurees = d && dico.data ? variablesMesurees(d, dico.data) : [];
  const v = variable ?? mesurees[0]?.variable.variable ?? null;
  const jd = lireNombre(debut), jf = lireNombre(fin);
  const erreur = erreurEssai({ titre, temoins, traites, j_debut: jd, j_fin: jf }) ?? (v ? null : 'Choisissez la grandeur suivie.');

  const basculer = (liste: string[], autre: string[], set: (x: string[]) => void, setAutre: (x: string[]) => void, b: string) => {
    if (liste.includes(b)) set(liste.filter((x) => x !== b));
    else { set([...liste, b]); setAutre(autre.filter((x) => x !== b)); }
  };

  const enregistrer = async () => {
    setVu(true);
    setFaute(null);
    if (erreur || !v || jd === null || jf === null) return;
    setEnvoi(true);
    try {
      const e = await creerEssai({
        projet_id: projet, titre, traitement: traitement.trim(), variable: v, temoins, traites,
        j_debut: Math.round(jd), j_fin: Math.round(jf), mesures_prevues: prevues.trim(),
      });
      await client.invalidateQueries({ queryKey: ['recherche', 'essais', projet] });
      toast('Essai enregistré');
      router.replace({ pathname: '/essai/[id]', params: { id: e.id } });
    } catch (x) {
      setFaute(messageErreur(x));
    } finally {
      setEnvoi(false);
    }
  };

  return (
    <Ecran titre="Nouvel essai" retour={fermer}>
      <Discret>Comparez des bassins traités à des bassins témoins, sur une même fenêtre de jours.</Discret>
      <Field testID="essai-titre" libelle="Titre" value={titre} onChangeText={setTitre} placeholder="Probiotique dans l’eau, lot de mars" maxLength={120} erreur={vu && titre.trim().length < 3 ? 'Au moins 3 caractères.' : null} />
      <Field testID="essai-traitement" libelle="Traitement" value={traitement} onChangeText={setTraitement} placeholder="Bacillus 2 g/m³ chaque semaine" maxLength={500} multiline />

      <Section>Bassins</Section>
      {!lire ? (
        <Card style={{ gap: 10 }}>
          <T>Pour choisir les bassins, ouvrez les données du projet : l’accès sera noté au journal de chaque ferme.</T>
          <Button testID="essai-ouvrir" titre="Ouvrir les données" genre="secondaire" onPress={() => setLire(true)} />
        </Card>
      ) : donnees.isPending ? (
        <Squelette lignes={2} />
      ) : donnees.error ? (
        <ErreurEcran onReessayer={() => void donnees.refetch()}>{messageErreur(donnees.error)}</ErreurEcran>
      ) : !bassins.length ? (
        <Discret>Aucune ferme ne partage ses données dans ce projet : pas de bassin à choisir.</Discret>
      ) : (
        <>
          <Discret>Témoins (sans traitement)</Discret>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            {bassins.map((b) => <Puce key={b} testID={`essai-temoin-${b}`} titre={b} choisie={temoins.includes(b)} onPress={() => basculer(temoins, traites, setTemoins, setTraites, b)} />)}
          </View>
          <Discret>Traités</Discret>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            {bassins.map((b) => <Puce key={b} testID={`essai-traite-${b}`} titre={b} choisie={traites.includes(b)} onPress={() => basculer(traites, temoins, setTraites, setTemoins, b)} />)}
          </View>
          <Discret>Un bassin choisi d’un côté quitte l’autre. Deux bassins ou plus par groupe permettent de dire si l’écart est net.</Discret>

          <Section>Grandeur suivie</Section>
          <View accessibilityRole="radiogroup" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            {mesurees.map(({ variable: x }) => <Puce key={x.variable} seule testID={`essai-variable-${x.variable}`} titre={x.libelle} choisie={x.variable === v} onPress={() => setVariable(x.variable)} />)}
          </View>
        </>
      )}

      <Section>Fenêtre et mesures</Section>
      <View style={{ flexDirection: 'row', gap: 12 }}>
        <View style={{ flex: 1 }}><Field testID="essai-debut" libelle="Du jour" value={debut} onChangeText={setDebut} keyboardType="number-pad" nombreSaisi /></View>
        <View style={{ flex: 1 }}><Field testID="essai-fin" libelle="Au jour" value={fin} onChangeText={setFin} keyboardType="number-pad" nombreSaisi placeholder="30" /></View>
      </View>
      <Field testID="essai-mesures" libelle="Mesures prévues" value={prevues} onChangeText={setPrevues} placeholder="O₂ matin et soir, TAN deux fois par semaine" maxLength={1000} multiline />

      {vu && erreur ? <Urgence titre="À corriger">{erreur}</Urgence> : null}
      {faute ? <Urgence titre="Non enregistré">{faute}</Urgence> : null}
      <Button testID="essai-enregistrer" titre="Enregistrer l’essai" onPress={() => void enregistrer()} chargement={envoi} />
    </Ecran>
  );
}
