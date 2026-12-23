/* Résultat d'une simulation (X08–X10, X18) : progression du calcul, indicateurs de fin de cycle,
 * courbes journalières (une à la fois, empilées si plusieurs), traçabilité (empreinte du modèle,
 * version du code, réglages) et export CSV. */
import { useQueryClient } from '@tanstack/react-query';
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { dateLongue, nombre, quand } from '@/lib/format';
import { nomFichier } from '@/lib/recherche';
import {
  estActive, INDICATEURS_CLES, LIBELLE_STATUT, resumeSerie, serieParJour, tempsCalcul, TON_STATUT, uniteMonnaie, valeur,
} from '@/lib/simulations';
import { partagerTexte } from '@/partageFichier';
import { lireCsv } from '@/recherche';
import { useCfg } from '@/session';
import { annulerSimulation, useCatalogue, useSimulation } from '@/simulations';
import { texte } from '@/theme';
import { Badge, Button, Card, Confirmer, Discret, ErreurEcran, Filet, ProgressBar, Section, Squelette, ValueGrid, Vide } from '@/ui/composants';
import { Courbe } from '@/ui/courbe';
import { Ecran } from '@/ui/ecran';
import { Puce } from '@/ui/puce';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

export default function SimulationDetail() {
  const { id: brut } = useLocalSearchParams<{ id: string }>();
  const id = Number(brut);
  const c = useCouleurs();
  const cfg = useCfg();
  const toast = useToast();
  const client = useQueryClient();
  const sim = useSimulation(id);
  const catalogue = useCatalogue();
  const [serie, setSerie] = useState<string | null>(null);
  const [tous, setTous] = useState(false);
  const [annuler, setAnnuler] = useState<'non' | 'demande' | 'envoi'>('non');
  const [exportEnCours, setExport] = useState(false);
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/simulations'));

  if (sim.isPending) return <Ecran titre="Simulation" retour={fermer}><Squelette lignes={5} /></Ecran>;
  if (sim.error) return <Ecran titre="Simulation" retour={fermer}><ErreurEcran onReessayer={() => void sim.refetch()}>{messageErreur(sim.error)}</ErreurEcran></Ecran>;
  const s = sim.data;
  if (!s) return <Ecran titre="Simulation" retour={fermer}><Vide titre="Simulation introuvable">Elle a peut-être été lancée par un autre compte.</Vide></Ecran>;

  const r = s.resultat;
  const libs = catalogue.data?.indicateurs ?? [];
  const seriesLib = (catalogue.data?.series ?? []).filter((x) => r?.series[x.cle]?.length);
  const choisie = seriesLib.find((x) => x.cle === serie) ?? seriesLib[0] ?? null;
  const points = choisie && r ? r.series[choisie.cle] : undefined;
  const res = resumeSerie(points);
  const montres = tous ? libs : libs.filter((l) => (INDICATEURS_CLES as readonly string[]).includes(l.cle));
  const t = s.tracabilite;

  const exporter = async () => {
    if (!cfg) return;
    setExport(true);
    try {
      const csv = await lireCsv(cfg, `/recherche/simulations/${s.id}/csv`);
      await partagerTexte(nomFichier(`bftsim-simulation-${s.id}`, new Date().toISOString().slice(0, 10)), csv, 'text/csv', 'Exporter en CSV');
      toast('Export prêt');
    } catch (e) {
      toast(messageErreur(e), { genre: 'erreur' });
    } finally {
      setExport(false);
    }
  };

  const confirmerAnnulation = async () => {
    if (!cfg) return;
    setAnnuler('envoi');
    try {
      await annulerSimulation(cfg, s.id);
      await Promise.all([sim.refetch(), client.invalidateQueries({ queryKey: ['simulations', 'liste'] })]);
      toast('Calcul annulé');
    } catch (e) {
      toast(messageErreur(e), { genre: 'erreur' });
    } finally {
      setAnnuler('non');
    }
  };

  return (
    <Ecran titre="Simulation" retour={fermer} rafraichir={() => void sim.refetch()} enRafraichissement={sim.isRefetching}>
      <Card style={{ gap: 8 }}>
        <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 10 }}>
          <Text testID="simulation-titre" style={[texte.titleLg, { color: c.onSurface, flex: 1 }]}>{s.titre}</Text>
          <Badge ton={TON_STATUT[s.statut]}>{LIBELLE_STATUT[s.statut]}</Badge>
        </View>
        <Discret>n° {s.id} · lancée {quand(s.cree_le)}</Discret>
        {estActive(s) ? (
          <>
            <ProgressBar part={s.progression} libelle="Calcul de la simulation" />
            <Text testID="simulation-progression" accessibilityLiveRegion="polite" style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{tempsCalcul(s)}</Text>
          </>
        ) : s.statut === 'echec' ? <Text style={[texte.bodyMd, { color: c.texteErreur }]}>{tempsCalcul(s)}</Text> : null}
      </Card>

      {estActive(s) ? (
        <Button testID="simulation-annuler" titre="Annuler le calcul" genre="tertiaire" onPress={() => setAnnuler('demande')} />
      ) : null}

      {r ? (
        <>
          <Section>Fin de cycle</Section>
          <Card style={{ gap: 4 }}>
            <ValueGrid
              lignes={montres.map((l) => [l.libelle, valeur(r.indicateurs[l.cle], l.chiffres, uniteMonnaie(l.unite, r.monnaie))])}
            />
            <Button testID="simulation-tous" titre={tous ? 'Moins d’indicateurs' : `Tous les indicateurs (${libs.length})`} genre="tertiaire" onPress={() => setTous(!tous)} />
          </Card>

          {seriesLib.length ? (
            <>
              <Section>Au fil des jours</Section>
              <View accessibilityRole="radiogroup" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                {seriesLib.map((x) => (
                  <Puce key={x.cle} seule testID={`serie-${x.cle}`} titre={x.libelle} choisie={x.cle === choisie?.cle} onPress={() => setSerie(x.cle)} />
                ))}
              </View>
              {choisie && points ? (
                <Card style={{ gap: 8 }}>
                  <Text style={[texte.titleMd, { color: c.onSurface }]}>{choisie.libelle}{choisie.unite ? ` (${choisie.unite})` : ''}</Text>
                  <Courbe
                    prevu={serieParJour(points)}
                    reel={[]}
                    hauteur={190}
                    unite={choisie.unite}
                    description={`${choisie.libelle} simulé, du jour ${points[0][0]} au jour ${points[points.length - 1][0]}${res ? `, de ${nombre(res.debut, 2)} à ${nombre(res.fin, 2)} ${choisie.unite}` : ''}`}
                  />
                  {res ? (
                    <Discret>
                      Début {nombre(res.debut, 2)} · fin {nombre(res.fin, 2)} · plus bas {nombre(res.min, 2)} · plus haut {nombre(res.max, 2)}
                    </Discret>
                  ) : null}
                </Card>
              ) : null}
            </>
          ) : null}

          <View style={{ gap: 10 }}>
            <Button testID="simulation-export" titre="Exporter en CSV" genre="secondaire" onPress={() => void exporter()} chargement={exportEnCours} />
            <Button testID="simulation-comparer" titre="Comparer avec une autre" genre="secondaire" onPress={() => router.navigate('/simulations')} />
          </View>
        </>
      ) : null}

      <Section>Traçabilité</Section>
      <Card style={{ gap: 4 }}>
        <Discret>De quoi refaire ce calcul à l’identique.</Discret>
        <Filet />
        <ValueGrid
          lignes={[
            ['Scénario', t.scenario],
            ['Durée', `${nombre(t.duree_j, 0)} j`],
            ['Réglages changés', Object.entries(t.reglages).map(([k, v]) => { const rg = catalogue.data?.reglages.find((x) => x.cle === k); return `${rg?.libelle ?? k} ${nombre(v ?? 0, rg && rg.pas < 1 ? 1 : 0)}${rg?.unite ? ' ' + rg.unite : ''}`; }).join(' · ') || 'ceux du scénario'],
            ['Empreinte du modèle', t.empreinte_modele],
            ['Version du code', t.version_code],
            ['Calculé le', t.calcule_le ? dateLongue(t.calcule_le.slice(0, 10)) : '—'],
            ...(r?.duree_calcul_s ? [['Temps de calcul', `${nombre(r.duree_calcul_s, 1)} s`] as [string, string]] : []),
          ]}
        />
        <Button
          testID="simulation-references"
          titre="Publications du modèle"
          genre="tertiaire"
          onPress={() => router.push('/references')}
        />
      </Card>

      <Confirmer
        visible={annuler !== 'non'}
        titre="Annuler ce calcul ?"
        confirmer="Annuler le calcul"
        annuler="Continuer"
        danger
        chargement={annuler === 'envoi'}
        onConfirmer={() => void confirmerAnnulation()}
        onAnnuler={() => setAnnuler('non')}>
        Le serveur arrête la simulation ; vous pourrez la relancer.
      </Confirmer>
    </Ecran>
  );
}
