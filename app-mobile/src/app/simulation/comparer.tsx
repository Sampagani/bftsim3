/* Comparer deux simulations (X10, X20) : écart de B à A pour chaque indicateur, le meilleur mis en
 * avant (règles du serveur), puis une grandeur au fil des jours : courbe A puis courbe B, empilées,
 * à la même échelle (jamais deux graphiques côte à côte sur téléphone). En large (≥ 900), le
 * tableau et les courbes se rangent en deux colonnes. */
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Text, useWindowDimensions, View } from 'react-native';

import { messageErreur } from '@/lib/erreurs';
import { nombre } from '@/lib/format';
import { bornesSeries, deuxColonnes, ecartLisible, serieParJour, uniteMonnaie, valeur, type LigneComparaison } from '@/lib/simulations';
import { useCatalogue, useComparaison, useSimulation } from '@/simulations';
import { espace, police, texte } from '@/theme';
import { Card, Discret, ErreurEcran, Info, Section, Squelette } from '@/ui/composants';
import { Courbe } from '@/ui/courbe';
import { Ecran } from '@/ui/ecran';
import { Puce } from '@/ui/puce';
import { useCouleurs } from '@/ui/theme';

export default function Comparer() {
  const p = useLocalSearchParams<{ a: string; b: string }>();
  const a = Number(p.a), b = Number(p.b);
  const c = useCouleurs();
  const large = deuxColonnes(useWindowDimensions().width);
  const cmp = useComparaison(a, b);
  const simA = useSimulation(a);
  const simB = useSimulation(b);
  const catalogue = useCatalogue();
  const [serie, setSerie] = useState<string | null>(null);
  const fermer = () => (router.canGoBack() ? router.back() : router.replace('/simulations'));

  if (cmp.isPending) return <Ecran titre="Comparaison" retour={fermer}><Squelette lignes={6} /></Ecran>;
  if (cmp.error) return <Ecran titre="Comparaison" retour={fermer}><ErreurEcran onReessayer={() => void cmp.refetch()}>{messageErreur(cmp.error)}</ErreurEcran></Ecran>;
  const d = cmp.data;
  const ra = simA.data?.resultat, rb = simB.data?.resultat;
  const seriesLib = (catalogue.data?.series ?? []).filter((x) => ra?.series[x.cle]?.length && rb?.series[x.cle]?.length);
  const choisie = seriesLib.find((x) => x.cle === serie) ?? seriesLib[0] ?? null;
  const pa = choisie ? ra?.series[choisie.cle] : undefined;
  const pb = choisie ? rb?.series[choisie.cle] : undefined;
  const bornes = bornesSeries([pa, pb]);
  const gagnes = { a: d.lignes.filter((l) => l.meilleur === 'a').length, b: d.lignes.filter((l) => l.meilleur === 'b').length };

  const tableau = (
    <View style={{ gap: espace.gutterSm, flex: large ? 1 : undefined }}>
      <Card style={{ gap: 6 }}>
        <Legende lettre="A" titre={d.titre_a} n={d.a} gagnes={gagnes.a} />
        <Legende lettre="B" titre={d.titre_b} n={d.b} gagnes={gagnes.b} />
      </Card>
      {ra && rb && (ra.monnaie || '') !== (rb.monnaie || '') ? <Info>Les deux calculs n’ont pas la même monnaie : marge et coûts ne sont pas comparés.</Info> : null}
      <Card style={{ gap: 0, paddingVertical: 6 }}>
        <View style={{ flexDirection: 'row', paddingVertical: 8, gap: 8 }}>
          {large ? <Text style={[texte.labelMd, { color: c.onSurfaceVariant, flex: 1.4 }]}>Indicateur</Text> : null}
          <Text style={[texte.labelMd, { color: c.onSurfaceVariant, flex: 1, textAlign: 'right' }]}>A</Text>
          <Text style={[texte.labelMd, { color: c.onSurfaceVariant, flex: 1, textAlign: 'right' }]}>B</Text>
          <Text style={[texte.labelMd, { color: c.onSurfaceVariant, width: 60, textAlign: 'right' }]}>B / A</Text>
        </View>
        {d.lignes.map((l) => <Ligne key={l.cle} l={l} monnaie={d.monnaie || ra?.monnaie || ''} large={large} />)}
      </Card>
      <Discret>Sur fond vert et marqué ✓ : le meilleur des deux quand l’indicateur a un sens (plus haut ou plus bas est mieux).</Discret>
    </View>
  );

  const courbes = choisie && pa && pb ? (
    <View style={{ gap: espace.gutterSm, flex: large ? 1 : undefined }}>
      <View accessibilityRole="radiogroup" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {seriesLib.map((x) => (
          <Puce key={x.cle} seule testID={`comparer-serie-${x.cle}`} titre={x.libelle} choisie={x.cle === choisie.cle} onPress={() => setSerie(x.cle)} />
        ))}
      </View>
      {([['A', d.titre_a, pa], ['B', d.titre_b, pb]] as const).map(([lettre, titre, pts]) => (
        <Card key={lettre} style={{ gap: 6 }}>
          <Text style={[texte.titleMd, { color: c.onSurface }]}>{lettre} · {titre}</Text>
          <Discret>{choisie.libelle}{choisie.unite ? ` (${choisie.unite})` : ''} · fin {nombre(pts[pts.length - 1][1], 2)}</Discret>
          <Courbe
            prevu={serieParJour(pts)}
            reel={[]}
            bornes={bornes}
            hauteur={160}
            unite={choisie.unite}
            description={`${choisie.libelle}, simulation ${lettre}, du jour ${pts[0][0]} au jour ${pts[pts.length - 1][0]}, valeur finale ${nombre(pts[pts.length - 1][1], 2)}`}
          />
        </Card>
      ))}
      <Discret>Même échelle pour A et B : les hauteurs se comparent directement.</Discret>
    </View>
  ) : simA.isPending || simB.isPending ? <Squelette lignes={3} /> : null;

  return (
    <Ecran titre="Comparaison" retour={fermer} large>
      {large ? (
        <View style={{ flexDirection: 'row', gap: espace.gutterLg, alignItems: 'flex-start' }}>
          {tableau}
          <View style={{ flex: 1, gap: espace.gutterSm }}>
            <Section>Au fil des jours</Section>
            {courbes}
          </View>
        </View>
      ) : (
        <>
          {tableau}
          <Section>Au fil des jours</Section>
          {courbes}
        </>
      )}
    </Ecran>
  );
}

function Legende({ lettre, titre, n, gagnes }: { lettre: string; titre: string; n: number; gagnes: number }) {
  const c = useCouleurs();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
      <Text style={[texte.titleLg, { color: c.secondary, width: 22 }]}>{lettre}</Text>
      <View style={{ flex: 1 }}>
        <Text style={[texte.titleMd, { color: c.onSurface }]}>{titre}</Text>
        <Discret>n° {n} · mieux sur {gagnes} indicateur{gagnes > 1 ? 's' : ''}</Discret>
      </View>
    </View>
  );
}

function Ligne({ l, monnaie, large }: { l: LigneComparaison; monnaie: string; large: boolean }) {
  const c = useCouleurs();
  const u = uniteMonnaie(l.unite, monnaie);
  const cellule = (cote: 'a' | 'b') => {
    const mieux = l.meilleur === cote;
    return (
      <View style={{ flex: 1, alignItems: 'flex-end' }}>
        <Text
          style={[texte.monoMd, {
            color: mieux ? c.onStableContainer : c.onSurface, fontFamily: mieux ? police.monoMoyen : police.mono,
            backgroundColor: mieux ? c.stableContainer : 'transparent', borderRadius: 6, paddingHorizontal: mieux ? 6 : 0, paddingVertical: 2,
          }]}
          accessibilityLabel={`${cote.toUpperCase()} : ${valeur(l[cote], l.chiffres, u)}${mieux ? ', mieux' : ''}`}>
          {valeur(l[cote], l.chiffres, '')}{mieux ? ' ✓' : ''}
        </Text>
      </View>
    );
  };
  const titre = (
    <Text style={[texte.bodyMd, { color: c.onSurface }]}>
      {l.libelle}{u ? <Text style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{`  ${u}`}</Text> : null}
    </Text>
  );
  const chiffres = (
    <>
      {cellule('a')}
      {cellule('b')}
      <Text style={[texte.monoMd, { width: 60, textAlign: 'right', color: c.onSurfaceVariant }]}>{ecartLisible(l.ecart_pct)}</Text>
    </>
  );
  // Téléphone : libellé sur sa ligne, chiffres dessous (les colonnes restent alignées).
  return large ? (
    <View testID={`comparer-ligne-${l.cle}`} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, gap: 8, borderTopWidth: 1, borderTopColor: c.surfaceContainerHigh }}>
      <View style={{ flex: 1.4 }}>{titre}</View>
      {chiffres}
    </View>
  ) : (
    <View testID={`comparer-ligne-${l.cle}`} style={{ paddingVertical: 8, gap: 4, borderTopWidth: 1, borderTopColor: c.surfaceContainerHigh }}>
      {titre}
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>{chiffres}</View>
    </View>
  );
}
