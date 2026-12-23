import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Text, View } from 'react-native';

import { appel, ErreurApi, Recalage, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { notifierMaintenant } from '@/notifications';
import { relireBassin } from '@/requetes';
import { retourOu } from '@/lib/navigation';
import { useSession } from '@/session';
import { police, texte } from '@/theme';
import { BadgeCalage } from '@/ui/badgeCalage';
import { Button, Card, Chargement, Confirmer, Discret, ProgressBar, Tabs, Urgence, Vigilance } from '@/ui/composants';
import { OngletCourbes } from '@/ui/bassin/OngletCourbes';
import { OngletJour } from '@/ui/bassin/OngletJour';
import { OngletPlan } from '@/ui/bassin/OngletPlan';
import { Ecran } from '@/ui/ecran';
import { useGrandePolice } from '@/ui/police';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

type Onglet = 'jour' | 'plan' | 'courbes';

export default function Bassin() {
  // j : jour à ouvrir (lien « Corriger » d'une saisie refusée, F07).
  const { id, j: jLien } = useLocalSearchParams<{ id: string; j?: string }>();
  const c = useCouleurs();
  const grandePolice = useGrandePolice(); // P03 : boutons l'un sous l'autre
  const { cfg, role } = useSession();
  const toast = useToast();
  // B08 : tant que le plan est en calcul, relu toutes les 2 s (avancement en direct) (refetchInterval, plus de setTimeout).
  const lecture = useLecture<ResumeBassin>(`/bassins/${encodeURIComponent(id)}`, {
    refetchInterval: (d) => (d && (!d.plan || d.plan.statut === 'calcul') ? 2000 : false),
  });
  const info = lecture.donnees ?? null;
  const [onglet, setOnglet] = useState<Onglet>('jour');
  const [jChoisi, setJ] = useState<number | null>(jLien !== undefined && /^\d+$/.test(jLien) ? Number(jLien) : null);
  const j = jChoisi ?? (info ? Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1)) : null);
  const [faute, setFaute] = useState<string | null>(null);
  const erreur = faute ?? (lecture.erreur ? (lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ce bassin n’a pas encore été ouvert sur ce téléphone.') : null);

  const p = info?.plan;
  // Quand le calcul se termine, relire aussi le plan, le résultat et la journée (gardés en cache sinon).
  const statut = p?.statut;
  const statutAvant = useRef(statut);
  useEffect(() => {
    if (cfg && statutAvant.current === 'calcul' && statut && statut !== 'calcul') {
      void relireBassin(cfg.serveur, id);
      if (statut === 'pret') {
        toast('Plan du cycle prêt.');
        void notifierMaintenant('Plan prêt', `Le plan de ${info?.nom ?? 'votre bassin'} est calculé.`, `/bassin/${encodeURIComponent(id)}`).catch(() => undefined);
      } else if (statut === 'echec') toast('Le calcul du plan a échoué.', { genre: 'erreur' });
    }
    statutAvant.current = statut;
  }, [statut, cfg, id, toast, info?.nom]);
  // I09 : relancer seulement un plan en échec (un plan prêt est figé : le serveur répond 409), après confirmation.
  const [aConfirmer, setAConfirmer] = useState(false);
  const [relance, setRelance] = useState(false);
  const relancer = async () => {
    if (!cfg) return;
    setRelance(true);
    try {
      await appel(cfg, `/bassins/${encodeURIComponent(id)}/plan`, { method: 'POST' });
      setFaute(null);
      await lecture.rafraichir();
    } catch (e) {
      setFaute(e instanceof ErreurApi ? e.message : 'Pas de réseau : réessayez quand le réseau revient.');
    } finally {
      setRelance(false);
      setAConfirmer(false);
    }
  };

  // R12 : fin du cycle. Le serveur archive (n'efface pas) : le bassin quitte la liste, ses données restent.
  const peutArchiver = role === 'eleveur' || role === 'admin';
  const [aArchiver, setAArchiver] = useState(false);
  const [archivage, setArchivage] = useState(false);
  const archiver = async () => {
    if (!cfg) return;
    setArchivage(true);
    try {
      await appel(cfg, `/bassins/${encodeURIComponent(id)}`, { method: 'DELETE' });
      await relireBassin(cfg.serveur, id);
      toast('Bassin archivé : ses données sont gardées', { genre: 'succes' });
      setAArchiver(false);
      retourOu(router);
    } catch (e) {
      setFaute(e instanceof ErreurApi ? e.message : 'Pas de réseau : archivez quand le réseau revient.');
      setAArchiver(false);
    } finally {
      setArchivage(false);
    }
  };

  // R10 : assez de mesures réelles → proposer le recalage ; le responsable donne son accord, l'administrateur cale.
  const recal = useLecture<Recalage>(peutArchiver ? `/bassins/${encodeURIComponent(id)}/recalage` : null);
  const [demande, setDemande] = useState(false);
  const demanderRecalage = async () => {
    if (!cfg) return;
    setDemande(true);
    try {
      await appel(cfg, `/bassins/${encodeURIComponent(id)}/recalage`, { method: 'POST' });
      await recal.rafraichir();
      toast('Demande envoyée : le conseiller va caler le modèle', { genre: 'succes' });
    } catch (e) {
      toast(e instanceof ErreurApi ? e.message : 'Pas de réseau : réessayez plus tard.', { genre: 'erreur' });
    } finally {
      setDemande(false);
    }
  };
  const r = recal.donnees;

  return (
    <Ecran titre={info?.nom ?? 'Bassin'} retour={() => retourOu(router)} repere={info && j !== null ? `J${j} / ${info.fiche.duree_j}` : undefined}>
      {erreur ? <Urgence titre="Problème">{erreur}</Urgence> : null}
      {!info && !erreur ? <Chargement /> : null}
      {info && (!p || p.statut === 'calcul') ? (
        <Card variante="info">
          <Text style={[texte.labelLg, { fontSize: 16, color: c.onSecondaryContainer }]}>Calcul du plan du cycle en cours</Text>
          <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: 8 }}>
            <Text testID="plan-avancement" style={[texte.monoMd, { fontSize: 28, lineHeight: 34, color: c.onSecondaryContainer }]}>{`${Math.round((p?.progression ?? 0) * 100)} %`}</Text>
            <Discret>{p?.message || 'Simulation du cycle, jour après jour.'}</Discret>
          </View>
          <ProgressBar part={p?.progression ?? 0} libelle="Calcul du plan" />
          <Discret>Un message s’affiche quand le plan est prêt.</Discret>
        </Card>
      ) : null}
      {p?.statut === 'echec' ? (
        <Vigilance titre="Plan en échec">
          {(p.message ?? 'Le calcul du plan a échoué.') + '\n'}
          <Text testID="plan-relancer" onPress={() => setAConfirmer(true)} accessibilityRole="button" style={{ fontFamily: police.sansDemi, textDecorationLine: 'underline' }}>Relancer le calcul</Text>
        </Vigilance>
      ) : null}
      {info ? <BadgeCalage plan={info.plan} testID="detail-calage" /> : null}
      {info ? (
        <Tabs<Onglet> onglets={[['jour', 'Aujourd’hui'], ['plan', 'Plan'], ['courbes', 'Courbes']]} actif={onglet} onChange={setOnglet} />
      ) : null}
      {info && j !== null && onglet === 'jour' ? (
        <View style={{ flexDirection: grandePolice ? 'column' : 'row', gap: 8 }}>
          <Button testID="detail-bilan" genre="secondaire" titre="Bilan" icone={<I.Livre couleur={c.secondary} taille={18} />} style={grandePolice ? null : { flex: 1 }}
            onPress={() => router.push({ pathname: '/bassin/[id]/bilan', params: { id: info.bassin, j: String(j) } })} />
          <Button testID="detail-historique" genre="secondaire" titre="Historique" icone={<I.Horloge couleur={c.secondary} taille={18} />} style={grandePolice ? null : { flex: 1 }}
            onPress={() => router.push({ pathname: '/bassin/[id]/historique', params: { id: info.bassin } })} />
        </View>
      ) : null}
      {info && j !== null && onglet === 'jour' ? <OngletJour key={`${j}-${info.plan?.statut ?? 'aucun'}`} info={info} j={j} setJ={setJ} /> : null}
      {info && onglet === 'plan' ? <OngletPlan bassin={info.bassin} jour={info.jour} /> : null}
      {info && onglet === 'courbes' ? <OngletCourbes bassin={info.bassin} jour={info.jour} /> : null}
      {info && r?.pret && onglet === 'jour' ? (
        <Card variante="info">
          <Text style={[texte.labelLg, { fontSize: 16, color: c.onSecondaryContainer }]}>Caler le modèle sur ce bassin</Text>
          <Discret>{r.texte} Le conseiller fait le calage ; le prochain plan en tiendra compte.</Discret>
          {r.demande_le ? (
            <Discret>Demande envoyée le {new Date(r.demande_le).toLocaleDateString('fr-FR')} : en attente du conseiller.</Discret>
          ) : (
            <Button testID="detail-recalage-demander" titre="Demander le recalage" chargement={demande} onPress={demanderRecalage} />
          )}
        </Card>
      ) : null}
      {info && peutArchiver && onglet === 'jour' ? (
        <Button testID="detail-archiver" genre="tertiaire" titre="Fin du cycle : archiver ce bassin" onPress={() => setAArchiver(true)} />
      ) : null}
      <Confirmer
        visible={aArchiver}
        titre="Archiver ce bassin ?"
        confirmer="Archiver"
        danger
        chargement={archivage}
        onConfirmer={archiver}
        onAnnuler={() => setAArchiver(false)}
        testID="archiver">
        Le bassin quitte la liste et la journée. Rien n’est effacé : plan, mesures et bilans restent sur le serveur et dans « Exporter mes données ». Le même nom pourra servir au prochain cycle.
      </Confirmer>
      <Confirmer
        visible={aConfirmer}
        titre="Relancer le plan ?"
        confirmer="Relancer le calcul"
        danger
        chargement={relance}
        onConfirmer={relancer}
        onAnnuler={() => setAConfirmer(false)}
        testID="relancer">
        Un nouveau calcul du plan de référence démarre, avec la fiche du bassin et le calage actuel de la ferme. Vos mesures sont gardées. Le calcul prend environ une minute.
      </Confirmer>
    </Ecran>
  );
}
