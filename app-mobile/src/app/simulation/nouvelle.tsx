/* Nouvelle simulation (X08, X09) : un scénario d'exemple, trois réglages à pas fixe (durée,
 * température, densité), puis le calcul part sur le serveur. Le téléphone ne simule pas. */
import { useQueryClient } from '@tanstack/react-query';
import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { nombre } from '@/lib/format';
import { ajuster, reglagesModifies, type Reglage, type ReglagesSimulation, type Scenario } from '@/lib/simulations';
import { useCfg } from '@/session';
import { lancerSimulation, useCatalogue } from '@/simulations';
import { rayon, tapMin, texte } from '@/theme';
import { Button, Card, Discret, ErreurEcran, Section, Squelette, T } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';
import { useToast } from '@/ui/toast';

type Cle = 'duration' | 't_c' | 'densite';

export default function NouvelleSimulation() {
  const c = useCouleurs();
  const cfg = useCfg();
  const toast = useToast();
  const client = useQueryClient();
  const catalogue = useCatalogue();
  const [scenarioId, setScenarioId] = useState<string | null>(null);
  const [regl, setRegl] = useState<ReglagesSimulation | null>(null);
  const [envoi, setEnvoi] = useState(false);
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/simulations'));

  const scenarios = catalogue.data?.scenarios ?? [];
  const sc = scenarios.find((s) => s.id === scenarioId) ?? null;
  const valeurs = regl ?? sc?.reglages ?? null;

  const choisir = (s: Scenario) => { setScenarioId(s.id); setRegl({ ...s.reglages }); };

  const lancer = async () => {
    if (!cfg || !sc || !valeurs) return;
    setEnvoi(true);
    try {
      const r = await lancerSimulation(cfg, sc.id, reglagesModifies(sc.reglages, valeurs));
      await client.invalidateQueries({ queryKey: ['simulations', 'liste'] });
      toast('Calcul lancé sur le serveur');
      router.replace({ pathname: '/simulation/[id]', params: { id: String(r.id) } });
    } catch (e) {
      toast(messageErreur(e), { genre: 'erreur' });
    } finally {
      setEnvoi(false);
    }
  };

  return (
    <Ecran titre="Nouvelle simulation" retour={fermer}>
      {catalogue.isPending ? (
        <Squelette lignes={4} />
      ) : catalogue.error ? (
        <ErreurEcran onReessayer={() => void catalogue.refetch()}>{messageErreur(catalogue.error)}</ErreurEcran>
      ) : (
        <>
          <Section>1. Scénario</Section>
          <View accessibilityRole="radiogroup" style={{ gap: 10 }}>
            {scenarios.map((s) => {
              const choisi = s.id === scenarioId;
              return (
                <Pressable
                  key={s.id}
                  testID={`scenario-${s.id}`}
                  onPress={() => choisir(s)}
                  accessibilityRole="radio"
                  accessibilityState={{ checked: choisi }}
                  aria-checked={choisi}
                  accessibilityLabel={`${s.nom}. ${s.quoi}`}
                  style={({ pressed }) => [{
                    borderRadius: rayon.radiusLg, padding: 14, gap: 4,
                    backgroundColor: choisi ? c.secondaryContainer : c.surfaceContainer,
                    borderWidth: choisi ? 2 : 1, borderColor: choisi ? c.secondary : c.outlineVariant,
                  }, pressed && { opacity: 0.8 }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                    {choisi ? <I.Coche couleur={c.onSecondaryContainer} taille={18} /> : null}
                    <Text style={[texte.titleMd, { color: choisi ? c.onSecondaryContainer : c.onSurface, flex: 1 }]}>{s.nom}</Text>
                    <Discret>{s.reglages.duration} j</Discret>
                  </View>
                  <Text style={[texte.bodyMd, { color: choisi ? c.onSecondaryContainer : c.onSurfaceVariant }]}>{s.quoi}</Text>
                  {choisi && s.regarder ? (
                    <Text style={[texte.bodyMd, { color: c.onSecondaryContainer }]}>À regarder : {s.regarder}</Text>
                  ) : null}
                </Pressable>
              );
            })}
          </View>

          {sc && valeurs ? (
            <>
              <Section>2. Réglages</Section>
              <Discret>Les valeurs du scénario sont proposées ; changez-les d’un pas avec − et +.</Discret>
              <Card style={{ gap: 14 }}>
                {(catalogue.data?.reglages ?? []).map((r) => (
                  <Curseur
                    key={r.cle}
                    r={r}
                    v={valeurs[r.cle as Cle] ?? r.mini}
                    change={(x) => setRegl({ ...valeurs, [r.cle]: x })}
                    modifie={Math.abs((valeurs[r.cle as Cle] ?? 0) - (sc.reglages[r.cle as Cle] ?? 0)) > 1e-9}
                  />
                ))}
              </Card>
              <T>Le calcul se fait sur le serveur ; vous pouvez quitter l’écran, il continue.</T>
              <Button testID="simulation-lancer" titre="Lancer le calcul" onPress={() => void lancer()} chargement={envoi} />
            </>
          ) : null}
        </>
      )}
    </Ecran>
  );
}

function Curseur({ r, v, change, modifie }: { r: Reglage; v: number; change: (v: number) => void; modifie: boolean }) {
  const c = useCouleurs();
  const chiffres = r.pas < 1 ? 1 : 0;
  const bouton = (sens: 1 | -1) => {
    const off = sens < 0 ? v <= r.mini : v >= r.maxi;
    return (
      <Pressable
        testID={`reglage-${r.cle}-${sens > 0 ? 'plus' : 'moins'}`}
        onPress={() => change(ajuster(v, r, sens))}
        disabled={off}
        accessibilityRole="button"
        accessibilityLabel={`${sens > 0 ? 'Augmenter' : 'Diminuer'} ${r.libelle.toLowerCase()}`}
        accessibilityState={{ disabled: off }}
        style={({ pressed }) => [{
          width: tapMin, height: tapMin, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center',
          backgroundColor: c.surfaceContainerHigh, opacity: off ? 0.4 : 1,
        }, pressed && { opacity: 0.7 }]}>
        <Text style={[texte.titleLg, { color: c.onSurface }]}>{sens > 0 ? '+' : '−'}</Text>
      </Pressable>
    );
  };
  return (
    <View style={{ gap: 8 }}>
      <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: 8, flexWrap: 'wrap' }}>
        <Text style={[texte.labelLg, { color: c.onSurface, flexShrink: 1 }]}>{r.libelle}</Text>
        {modifie ? <Text style={[texte.labelMd, { color: c.secondary }]}>modifié</Text> : null}
      </View>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
        {bouton(-1)}
        <Text
          testID={`reglage-${r.cle}`}
          accessibilityLiveRegion="polite"
          style={[texte.monoMd, { color: c.onSurface, fontSize: 22, lineHeight: 28, flex: 1, textAlign: 'center' }]}>
          {nombre(v, chiffres)}{r.unite ? ` ${r.unite}` : ''}
        </Text>
        {bouton(1)}
      </View>
      <Discret>de {nombre(r.mini, chiffres)} à {nombre(r.maxi, chiffres)} {r.unite}</Discret>
    </View>
  );
}
