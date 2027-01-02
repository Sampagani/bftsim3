/* Courbes d'un bassin : une grandeur à la fois, ce que le plan prévoit et ce que le fermier a mesuré. */
import { router } from 'expo-router';
import { useState } from 'react';
import { Text, useWindowDimensions, View } from 'react-native';

import { Comparaison, ErreurApi, RepereSeuil, ResumeBassin } from '@/api';
import { useLecture, useReperes } from '@/lecture';
import { fenetre, Periode } from '@/lib/courbe';
import { avecUnite, dateDuJour, dateLongue, nombre } from '@/lib/format';
import { depassements } from '@/lib/seuils';
import { texte } from '@/theme';
import { Button, Card, Chargement, Choix, Discret, Urgence } from '@/ui/composants';
import { CourbeSuivi } from '@/ui/bassin/CourbeSuivi';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

/** [clé, nom, unité, décimales]. */
const GRANDEURS: [string, string, string, number][] = [
  ['poids_moyen', 'Poids des poissons', 'g', 1], ['aliment_kg', 'Aliment par jour', 'kg', 2],
  ['o2', 'Oxygène', 'mg/L', 1], ['temp', 'Température', '°C', 1], ['ph', 'pH', '', 2],
  ['tan', 'Azote ammoniacal (TAN)', 'mg N/L', 2], ['no2', 'Nitrite', 'mg N/L', 2], ['no3', 'Nitrate', 'mg N/L', 0],
  ['imhoff', 'Cône Imhoff', 'mL/L', 0], ['tss', 'Matières en suspension (MES)', 'mg/L', 0],
  ['alk', 'Alcalinité', 'mg CaCO₃/L', 0], ['po4', 'Phosphate', 'mg P/L', 1],
];
const PERIODES: [Periode, string][] = [['7', '7 jours'], ['30', '30 jours'], ['tout', 'Tout']];

export function Courbes({ info }: { info: ResumeBassin }) {
  const c = useCouleurs();
  const petit = useWindowDimensions().height < 700;
  const lecture = useLecture<Comparaison>(`/bassins/${encodeURIComponent(info.bassin)}/comparaison`);
  const { reperes } = useReperes(); // seuils d'alerte du serveur : zone ombrée sur la courbe
  const [cle, setCle] = useState('poids_moyen');
  const [periode, setPeriode] = useState<Periode>('tout');
  const [touche, setTouche] = useState<number | null>(null);
  const r = lecture.donnees ?? null;
  if (!r)
    return lecture.erreur ? (
      <Urgence titre="Chargement impossible">{lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ces courbes n’ont pas encore été ouvertes sur ce téléphone.'}</Urgence>
    ) : <Chargement />;

  const [, nom, unite, dec] = GRANDEURS.find(([k]) => k === cle) ?? GRANDEURS[0];
  const aujourdhui = Math.max(0, Math.min(info.jour, info.fiche.duree_j - 1));
  const toutes = ([...(r.reel[cle] ?? [])] as [number, number][]).sort((a, b) => a[0] - b[0]);
  const derniere = toutes.at(-1) ?? null;
  const prevuTout = r.prevu?.[cle] ?? null;
  // La période finit aujourd'hui (ou à la dernière mesure si elle est plus tard).
  const { prevu, reel } = fenetre(prevuTout, toutes, periode, Math.max(aujourdhui, derniere?.[0] ?? 0));
  const rien = !reel.length && !prevu?.some((v) => v !== null);
  const rep = r.reperes?.[cle] ?? reperes[cle] ?? null;

  // Jour lu en haut de la carte : celui qu'on touche, sinon la dernière mesure, sinon aujourd'hui.
  const j = touche ?? derniere?.[0] ?? aujourdhui;
  const mesure = toutes.find(([k]) => k === j)?.[1] ?? null;
  const pv = prevuTout?.[j] ?? null;
  const ecart = mesure !== null && pv !== null && Math.abs(pv) > 1e-9 ? mesure - pv : null;
  const alerte = derniere && rep ? depassements({ [cle]: derniere[1] }, { [cle]: rep })[0] : undefined;

  const valeur = (titre: string, x: number | null, marque: 'trait' | 'point') => (
    <View style={{ flex: 1, gap: 2 }} accessible accessibilityLabel={`${titre} : ${x === null ? 'pas de valeur' : avecUnite(x, unite, dec)}`}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        {marque === 'trait' ? <View style={{ width: 18, height: 3, borderRadius: 2, backgroundColor: c.chartPlanned }} /> : <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: c.chartMeasured }} />}
        <Text style={[texte.labelLg, { color: c.onSurfaceVariant }]}>{titre}</Text>
      </View>
      <Text numberOfLines={1} adjustsFontSizeToFit style={[texte.headlineLgMobile, { color: c.onSurface }]}>
        {nombre(x, dec)}
        {x !== null && unite ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{`\u202f${unite}`}</Text> : null}
      </Text>
    </View>
  );

  return (
    <>
      <Choix testID="courbes-grandeur" libelle="Que voulez-vous voir ?" options={GRANDEURS.map(([k, l]) => [k, l] as [string, string])} valeur={cle} onChange={(k) => { setCle(k); setTouche(null); }} />
      {alerte ? <Urgence titre={`Seuil dépassé, jour ${derniere?.[0]}`}>{alerte.texte}</Urgence> : null}
      <Card style={{ gap: 12 }}>
        <View>
          <Text accessibilityRole="header" style={[texte.titleLg, { color: c.onSurface }]}>{touche === null && derniere ? `Dernière mesure : jour ${j}` : j === aujourdhui ? `Aujourd’hui : jour ${j}` : `Jour ${j}`}</Text>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{dateLongue(dateDuJour(info.fiche.mise_en_eau, j))}</Text>
        </View>
        <View testID="courbe-valeur" accessibilityLiveRegion="polite" style={{ flexDirection: 'row', gap: 16 }}>
          {valeur('Mesuré', mesure, 'point')}
          {prevuTout ? valeur('Prévu', pv, 'trait') : null}
        </View>
        {prevuTout ? <Text style={[texte.bodyMd, { color: c.onSurface }]}>{phraseEcart(mesure, ecart, unite, dec)}</Text> : null}
        {rien ? (
          <Discret>{periode === 'tout' ? 'Aucune valeur pour l’instant.' : 'Aucune valeur sur cette période.'}</Discret>
        ) : (
          <CourbeSuivi
            key={`${cle}-${periode}`}
            prevu={prevu}
            reel={reel}
            aujourdhui={aujourdhui}
            choisi={j}
            onChoisir={setTouche}
            unite={unite}
            bande={rep}
            hauteur={petit ? 170 : 220}
            description={`${nom} : prévu et mesuré`}
          />
        )}
        {rep && !rien ? (
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
            <View style={{ width: 18, height: 12, borderWidth: 1, borderStyle: 'dashed', borderColor: c.texteErreur }} />
            <Discret>{texteBande(rep, unite)}</Discret>
          </View>
        ) : null}
        <Choix libelle="Période" options={PERIODES} valeur={periode} onChange={(k) => { setPeriode(k as Periode); setTouche(null); }} testID="courbes-periode" />
      </Card>
      {derniere ? (
        <Discret>Touchez la courbe pour lire un autre jour.</Discret>
      ) : (
        <Card variante="info" style={{ gap: 10 }}>
          <Text style={[texte.bodyLg, { color: c.onSecondaryContainer }]}>Pas encore de mesure ici. Notez-en une pour la comparer au plan.</Text>
          <Button testID="courbes-mesurer" titre="Mesurer" icone={<I.Goutte couleur={c.onAccent} taille={20} />} onPress={() => router.push({ pathname: '/bassin/[id]/mesurer', params: { id: info.bassin } })} />
        </Card>
      )}
    </>
  );
}

/** « 0,3 mg/L de moins que prévu. » L'écart est donné dans l'unité : un pourcentage n'a pas de sens pour le pH ou la température. */
function phraseEcart(mesure: number | null, ecart: number | null, unite: string, dec: number): string {
  if (mesure === null) return 'Pas de mesure ce jour-là.';
  if (ecart === null) return 'Le plan ne prévoit rien ce jour-là.';
  if (Math.abs(ecart) < 0.5 * 10 ** -dec) return 'Comme prévu.';
  return `${avecUnite(Math.abs(ecart), unite, dec)} de ${ecart > 0 ? 'plus' : 'moins'} que prévu.`;
}

/** Légende de la zone d'alerte : « Alerte sous 3 mg/L », « Alerte hors de 6,5 à 8,5 ». */
function texteBande(r: RepereSeuil, unite: string): string {
  const f = (x: number) => avecUnite(x, unite, x < 10 ? 2 : 0);
  const bas = r.bas ?? null, haut = r.haut ?? null;
  if (bas !== null && haut !== null) return `Alerte hors de ${nombre(bas, 2)} à ${f(haut)}`;
  return bas !== null ? `Alerte sous ${f(bas)}` : haut !== null ? `Alerte au-dessus de ${f(haut)}` : 'Alerte';
}
