/* Simulations du chercheur (X08–X10, X14, X17) : lancer un scénario sur le serveur, suivre les
 * calculs, comparer deux résultats ; accès à la stratégie (coûts par système) et aux références. */
import { router } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { quand } from '@/lib/format';
import { estActive, LIBELLE_STATUT, tempsCalcul, terminees, TON_STATUT, type ResumeSimulation } from '@/lib/simulations';
import { useSimulations } from '@/simulations';
import { texte } from '@/theme';
import { Badge, Button, Card, Discret, ErreurEcran, ProgressBar, Section, Squelette, Vide } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { Puce } from '@/ui/puce';
import { useCouleurs } from '@/ui/theme';

export default function Simulations() {
  const c = useCouleurs();
  const liste = useSimulations();
  const [choix, setChoix] = useState<number[]>([]);
  const [comparer, setComparer] = useState(false);
  const toutes = liste.data ?? [];
  const finies = terminees(toutes);
  const actives = toutes.filter(estActive).length;

  const basculer = (id: number) =>
    setChoix((x) => (x.includes(id) ? x.filter((y) => y !== id) : [...x, id].slice(-2)));

  return (
    <Ecran titre="Simulations" rafraichir={() => void liste.refetch()} enRafraichissement={liste.isRefetching}>
      <Discret>Le moteur BFTSim calcule sur le serveur : lancez un scénario, suivez-le, comparez deux résultats.</Discret>

      <View style={{ gap: 10 }}>
        <Button testID="simulations-nouvelle" titre="Nouvelle simulation" icone={<I.Plus couleur={c.onPrimary} taille={20} />} onPress={() => router.push('/simulation/nouvelle')} desactive={actives >= 3} />
        {actives >= 3 ? <Discret>Trois calculs tournent déjà : attendez qu’un se termine.</Discret> : null}
        {finies.length >= 2 ? (
          <Button
            testID="simulations-comparer"
            titre={comparer ? 'Annuler la comparaison' : 'Comparer deux résultats'}
            genre="secondaire"
            onPress={() => { setComparer(!comparer); setChoix([]); }}
          />
        ) : null}
      </View>

      {comparer ? (
        <Card variante="info" style={{ gap: 10 }}>
          <Text style={[texte.bodyLg, { color: c.onSecondaryContainer }]}>
            Touchez deux simulations terminées ({choix.length} sur 2).
          </Text>
          <Button
            testID="simulations-voir-comparaison"
            titre="Voir la comparaison"
            desactive={choix.length !== 2}
            onPress={() => router.push({ pathname: '/simulation/comparer', params: { a: String(choix[0]), b: String(choix[1]) } })}
          />
        </Card>
      ) : null}

      <Section>Mes simulations</Section>
      {liste.isPending ? (
        <Squelette lignes={3} />
      ) : liste.error ? (
        <ErreurEcran onReessayer={() => void liste.refetch()}>{messageErreur(liste.error)}</ErreurEcran>
      ) : !toutes.length ? (
        <Vide titre="Aucune simulation">Choisissez un scénario d’exemple : un cycle de 30 jours prend quelques secondes.</Vide>
      ) : (
        toutes.map((s) =>
          comparer ? (
            s.statut === 'termine' ? (
              <Puce key={s.id} testID={`simulations-choix-${s.id}`} titre={`${s.titre} (n° ${s.id})`} choisie={choix.includes(s.id)} onPress={() => basculer(s.id)} />
            ) : null
          ) : (
            <LigneSimulation key={s.id} s={s} />
          ),
        )
      )}

      <Section>Pour aller plus loin</Section>
      <Card onPress={() => router.push('/strategie')} libelle="Stratégie : coûts par kilo selon le système" style={{ gap: 4 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
          <I.Courbe couleur={c.secondary} taille={22} />
          <Text style={[texte.titleMd, { color: c.onSurface, flex: 1 }]}>Stratégie</Text>
          <I.Fleche couleur={c.onSurfaceVariant} taille={20} />
        </View>
        <Discret>Coût par kilo selon le système d’élevage, poste par poste.</Discret>
      </Card>
      <Card onPress={() => router.push('/references')} libelle="Références scientifiques du modèle" style={{ gap: 4 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
          <I.Livre couleur={c.secondary} taille={22} />
          <Text style={[texte.titleMd, { color: c.onSurface, flex: 1 }]}>Références</Text>
          <I.Fleche couleur={c.onSurfaceVariant} taille={20} />
        </View>
        <Discret>Les publications d’où viennent les paramètres du modèle.</Discret>
      </Card>
    </Ecran>
  );
}

function LigneSimulation({ s }: { s: ResumeSimulation }) {
  const c = useCouleurs();
  const active = estActive(s);
  return (
    <Card onPress={() => router.push({ pathname: '/simulation/[id]', params: { id: String(s.id) } })} libelle={`${s.titre}, ${LIBELLE_STATUT[s.statut]}`} style={{ gap: 8 }}>
      <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 10 }}>
        <View style={{ flex: 1, gap: 2 }}>
          <Text testID={`simulation-${s.id}`} style={[texte.titleMd, { color: c.onSurface }]}>{s.titre}</Text>
          <Discret>n° {s.id} · {quand(s.cree_le)}</Discret>
        </View>
        <Badge ton={TON_STATUT[s.statut]}>{LIBELLE_STATUT[s.statut]}</Badge>
      </View>
      {active ? (
        <>
          <ProgressBar part={s.progression} libelle="Calcul de la simulation" />
          <Discret>{tempsCalcul(s)}</Discret>
        </>
      ) : s.statut === 'echec' ? <Discret>{tempsCalcul(s)}</Discret> : null}
    </Card>
  );
}
