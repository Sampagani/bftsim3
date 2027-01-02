/* Courbes d'un bassin : une page par grandeur, deux loupes pour la période, ce que le plan prévoit et ce que le fermier a mesuré. */
import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, Text, useWindowDimensions, View } from 'react-native';

import { Comparaison, ErreurApi, RepereSeuil, ResumeBassin } from '@/api';
import { useLecture, useReperes } from '@/lecture';
import { fenetre, Periode } from '@/lib/courbe';
import { avecUnite, dateDuJour, dateLongue, nombre } from '@/lib/format';
import { depassements } from '@/lib/seuils';
import { retourOu } from '@/lib/navigation';
import { Couleurs, rayon, tapMin, texte } from '@/theme';
import { Button, Card, Chargement, Discret, Urgence } from '@/ui/composants';
import { CourbeSuivi } from '@/ui/bassin/CourbeSuivi';
import { Ecran } from '@/ui/ecran';
import { EnteteFixe } from '@/ui/enteteFixe';
import * as I from '@/ui/icones';
import { useCouleurs } from '@/ui/theme';

type Grandeur = { cle: string; nom: string; unite: string; dec: number; couleur: keyof Couleurs };
/** Une page par grandeur, dans cet ordre. */
const GRANDEURS: Grandeur[] = [
  { cle: 'poids_moyen', nom: 'Poids des poissons', unite: 'g', dec: 1, couleur: 'chartPlanned' },
  { cle: 'aliment_kg', nom: 'Aliment par jour', unite: 'kg', dec: 2, couleur: 'courbeAmbre' },
  { cle: 'o2', nom: 'Oxygène', unite: 'mg/L', dec: 1, couleur: 'courbeBleu' },
  { cle: 'temp', nom: 'Température', unite: '°C', dec: 1, couleur: 'courbeRose' },
  { cle: 'ph', nom: 'pH', unite: '', dec: 2, couleur: 'courbeViolet' },
  { cle: 'tan', nom: 'Azote ammoniacal (TAN)', unite: 'mg N/L', dec: 2, couleur: 'courbeAmbre' },
  { cle: 'no2', nom: 'Nitrite', unite: 'mg N/L', dec: 2, couleur: 'courbeRose' },
  { cle: 'no3', nom: 'Nitrate', unite: 'mg N/L', dec: 0, couleur: 'courbeViolet' },
  { cle: 'imhoff', nom: 'Cône Imhoff', unite: 'mL/L', dec: 0, couleur: 'courbeOlive' },
  { cle: 'tss', nom: 'Matières en suspension (MES)', unite: 'mg/L', dec: 0, couleur: 'courbeAmbre' },
  { cle: 'alk', nom: 'Alcalinité', unite: 'mg CaCO₃/L', dec: 0, couleur: 'courbeBleu' },
  { cle: 'po4', nom: 'Phosphate', unite: 'mg P/L', dec: 1, couleur: 'chartPlanned' },
];
/** Du plus près au plus loin : les loupes passent de l'une à l'autre. */
const PERIODES: [Periode, string][] = [['7', '7 jours'], ['15', '15 jours'], ['30', '30 jours'], ['tout', 'Tout le cycle']];

export function Courbes({ info }: { info: ResumeBassin }) {
  const c = useCouleurs();
  const petit = useWindowDimensions().height < 700;
  const lecture = useLecture<Comparaison>(`/bassins/${encodeURIComponent(info.bassin)}/comparaison`);
  const { reperes } = useReperes(); // seuils d'alerte du serveur : zone ombrée sur la courbe
  const [page, setPage] = useState(0);
  const [periode, setPeriode] = useState<Periode>('tout');
  const [touche, setTouche] = useState<number | null>(null);
  const r = lecture.donnees ?? null;
  const entete = <EnteteFixe titre="Courbes" repere={info.nom} retour={() => retourOu(router)} />;
  if (!r)
    return (
      <Ecran titre="Courbes" entete={entete}>
        {lecture.erreur ? (
          <Urgence titre="Chargement impossible">{lecture.erreur instanceof ErreurApi ? lecture.erreur.message : 'Pas de réseau, et ces courbes n’ont pas encore été ouvertes sur ce téléphone.'}</Urgence>
        ) : <Chargement />}
      </Ecran>
    );

  const { cle, nom, unite, dec, couleur } = GRANDEURS[page];
  const teinte = c[couleur];
  const allerA = (i: number) => { setPage(i); setTouche(null); };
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
        {marque === 'trait' ? <View style={{ width: 18, height: 3, borderRadius: 2, backgroundColor: teinte }} /> : <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: c.chartMeasured }} />}
        <Text style={[texte.labelLg, { color: c.onSurfaceVariant }]}>{titre}</Text>
      </View>
      <Text numberOfLines={1} adjustsFontSizeToFit style={[texte.headlineLgMobile, { color: c.onSurface }]}>
        {nombre(x, dec)}
        {x !== null && unite ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{`\u202f${unite}`}</Text> : null}
      </Text>
    </View>
  );

  return (
    <Ecran
      titre="Courbes"
      page={cle}
      entete={entete}
      pied={
        <>
          {page > 0 ? <Button testID="courbes-precedent" genre="secondaire" titre="Précédent" onPress={() => allerA(page - 1)} style={{ flex: 1 }} /> : null}
          {page < GRANDEURS.length - 1 ? <Button testID="courbes-suivant" titre="Suivant" onPress={() => allerA(page + 1)} style={{ flex: 1.3 }} /> : null}
        </>
      }>
      {alerte ? <Urgence titre={`Seuil dépassé, jour ${derniere?.[0]}`}>{alerte.texte}</Urgence> : null}
      <Card style={{ gap: 12 }}>
        <View>
          <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: 12 }}>
            <Text testID="courbes-titre" accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface, flex: 1 }]}>{nom}</Text>
            <Text accessibilityLabel={`Courbe ${page + 1} sur ${GRANDEURS.length}`} style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{`${page + 1} sur ${GRANDEURS.length}`}</Text>
          </View>
          <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{`${touche === null && derniere ? 'Dernière mesure : jour' : j === aujourdhui ? 'Aujourd’hui : jour' : 'Jour'} ${j}, ${dateLongue(dateDuJour(info.fiche.mise_en_eau, j)).replace(/^\S+ /, '')}`}</Text>
        </View>
        <View testID="courbe-valeur" accessibilityLiveRegion="polite" style={{ flexDirection: 'row', gap: 16 }}>
          {valeur('Mesuré', mesure, 'point')}
          {prevuTout ? valeur('Prévu', pv, 'trait') : null}
        </View>
        {prevuTout ? <Text style={[texte.bodyMd, { color: c.onSurface }]}>{phraseEcart(mesure, ecart, unite, dec)}</Text> : null}
        <Zoom valeur={periode} onChange={(p) => { setPeriode(p); setTouche(null); }} />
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
            couleur={teinte}
            nom={cle}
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
      </Card>
      {derniere ? (
        <Discret>Touchez la courbe pour lire un autre jour.</Discret>
      ) : (
        <Card variante="info" style={{ gap: 10 }}>
          <Text style={[texte.bodyLg, { color: c.onSecondaryContainer }]}>Pas encore de mesure ici. Notez-en une pour la comparer au plan.</Text>
          <Button testID="courbes-mesurer" genre="fonce" titre="Mesurer" icone={<I.Goutte couleur={c.onAccent} taille={20} />} onPress={() => router.push({ pathname: '/bassin/[id]/mesurer', params: { id: info.bassin } })} />
        </Card>
      )}
    </Ecran>
  );
}

/** Période affichée, avec deux loupes : + rapproche (30, 15, 7 jours), − éloigne (jusqu'au cycle entier). */
function Zoom({ valeur, onChange }: { valeur: Periode; onChange: (p: Periode) => void }) {
  const c = useCouleurs();
  const i = PERIODES.findIndex(([k]) => k === valeur);
  const loupe = (sens: -1 | 1, Icone: typeof I.ZoomPlus, nom: string, testID: string) => {
    const cible = PERIODES[i + sens];
    return (
      <Pressable
        testID={testID}
        disabled={!cible}
        onPress={() => cible && onChange(cible[0])}
        accessibilityRole="button"
        accessibilityLabel={cible ? `${nom} : ${cible[1]}` : nom}
        accessibilityState={{ disabled: !cible }}
        style={({ pressed }) => ({ width: tapMin, height: tapMin, alignItems: 'center', justifyContent: 'center', borderRadius: rayon.radiusFull, backgroundColor: pressed ? c.secondaryContainer : 'transparent', opacity: cible ? 1 : 0.3 })}>
        <Icone couleur={c.onSurface} taille={26} />
      </Pressable>
    );
  };
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', marginVertical: -8, marginEnd: -8 }}>
      <Text testID="courbes-periode" accessibilityLiveRegion="polite" style={[texte.labelLg, { color: c.onSurface, flex: 1 }]}>{PERIODES[i][1]}</Text>
      {loupe(1, I.ZoomMoins, 'Éloigner', 'courbes-zoom-moins')}
      {loupe(-1, I.ZoomPlus, 'Rapprocher', 'courbes-zoom-plus')}
    </View>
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
