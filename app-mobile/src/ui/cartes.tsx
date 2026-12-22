/* Composants Marée : cartes. */
import { ReactNode, useState } from 'react';
import { Pressable, StyleProp, Text, TextInput, View, ViewStyle } from 'react-native';

import { galet, police, texte } from '../theme';
import { Button } from './boutons';
import * as I from './icones';
import { s } from './styles';
import { useCouleurs, useSombre } from './theme';

type Variante = 'galet' | 'urgence' | 'vigilance' | 'accent' | 'info';

export function Card({ variante = 'galet', children, style, onPress, libelle }: {
  variante?: Variante; children: ReactNode; style?: StyleProp<ViewStyle>; onPress?: () => void; libelle?: string;
}) {
  const c = useCouleurs();
  const sombre = useSombre();
  const fond = { galet: c.surfaceContainer, urgence: c.urgence, vigilance: c.vigilanceContainer, accent: c.primary, info: c.secondaryContainer }[variante];
  const ombre = variante === 'galet' && !sombre ? s.ombre : null;
  const corps = [s.carte, galet, { backgroundColor: fond }, ombre, style];
  if (onPress)
    return (
      <Pressable onPress={onPress} accessibilityRole="button" accessibilityLabel={libelle} style={({ pressed }) => [...corps, pressed && { opacity: 0.85 }]}>
        {children}
      </Pressable>
    );
  return <View style={corps}>{children}</View>;
}

export function Surtitre({ symbole, children, couleur, couleurSymbole }: { symbole: string; children: ReactNode; couleur: string; couleurSymbole?: string }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
      <Text style={[texte.labelSm, { color: couleurSymbole ?? couleur }]} accessibilityElementsHidden importantForAccessibility="no">{symbole}</Text>
      <Text style={[texte.labelSm, { color: couleur, textTransform: 'uppercase' }]}>{children}</Text>
    </View>
  );
}

export function Urgence({ titre, children }: { titre: string; children: ReactNode }) {
  const c = useCouleurs();
  return (
    <Card variante="urgence" style={{ paddingVertical: 16 }}>
      <View accessibilityRole="alert">
        <Surtitre symbole="■" couleur={c.onUrgence}>{titre}</Surtitre>
        <Text style={[texte.titleLg, { color: c.onUrgence, marginTop: 6 }]}>{children}</Text>
      </View>
    </Card>
  );
}

export function Vigilance({ titre, children }: { titre: string; children: ReactNode }) {
  const c = useCouleurs();
  return (
    <Card variante="vigilance">
      <Surtitre symbole="▲" couleur={c.onVigilanceContainer} couleurSymbole={c.vigilance}>{titre}</Surtitre>
      <Text style={[texte.bodyMd, { fontSize: 15, color: c.onVigilanceContainer, marginTop: 6 }]}>{children}</Text>
    </Card>
  );
}

export function Info({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  return (
    <Card variante="info">
      <Text style={[texte.bodyLg, { color: c.onSecondaryContainer }]}>{children}</Text>
    </Card>
  );
}

export function StatusChip({ etat, children }: { etat: 'stable' | 'vigilance' | 'urgence'; children: ReactNode }) {
  const c = useCouleurs();
  const v = {
    stable: { fond: c.stableContainer, texte: c.onStableContainer, sym: '•', symC: c.stable },
    vigilance: { fond: c.vigilanceContainer, texte: c.onVigilanceContainer, sym: '▲', symC: c.onVigilanceContainer },
    urgence: { fond: c.urgence, texte: c.onUrgence, sym: '■', symC: c.onUrgence },
  }[etat];
  return (
    <View style={[s.chip, { backgroundColor: v.fond }]}>
      <Text style={[texte.labelMd, { color: v.symC }]}>{v.sym}</Text>
      <Text style={[texte.labelMd, { color: v.texte }]}>{children}</Text>
    </View>
  );
}

export function ValueGrid({ lignes }: { lignes: [ReactNode, string][] }) {
  const c = useCouleurs();
  return (
    <View style={{ gap: 8 }}>
      {lignes.map(([l, v], i) => (
        <View key={i} style={s.ligne}>
          <Text style={[texte.bodyLg, { fontSize: 15, lineHeight: 21, color: c.onSurface, flex: 1 }]}>{l}</Text>
          <Text style={[texte.monoMd, { fontSize: 15, fontFamily: police.monoMoyen, color: c.onSurface }]}>{v}</Text>
        </View>
      ))}
    </View>
  );
}

export function Filet() {
  const c = useCouleurs();
  return <View style={{ height: 1, backgroundColor: c.surfaceContainerHigh, marginVertical: 14 }} />;
}

export function MessageCard({ quand, texteMessage, lu, reponseDeja, onSuite }: {
  quand: string; texteMessage: string; lu: boolean; reponseDeja?: string | null; onSuite: (statut: 'lu' | 'fait', reponse: string) => Promise<void>;
}) {
  const c = useCouleurs();
  const [reponse, setReponse] = useState('');
  const [envoi, setEnvoi] = useState<'lu' | 'fait' | null>(null);
  const agir = async (st: 'lu' | 'fait') => {
    setEnvoi(st);
    try {
      await onSuite(st, reponse);
    } finally {
      setEnvoi(null);
    }
  };
  return (
    <Card variante="accent">
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <I.Bulle couleur={c.onPrimaryVariant} taille={16} />
        <Text style={[texte.labelMd, { color: c.onPrimaryVariant }]}>Votre conseiller · {quand}{lu ? ' · lu' : ''}</Text>
      </View>
      <Text style={[texte.message, { color: c.onPrimary, marginTop: 8, marginBottom: 14 }]}>{texteMessage}</Text>
      {reponseDeja ? <Text style={[texte.labelMd, { color: c.onPrimaryVariant, marginBottom: 10 }]}>Votre réponse : {reponseDeja}</Text> : null}
      <TextInput
        value={reponse}
        onChangeText={setReponse}
        placeholder="Répondre (facultatif)"
        placeholderTextColor={c.onPrimaryVariant}
        multiline
        maxLength={1000}
        accessibilityLabel="Réponse au conseiller"
        style={[texte.bodyLg, s.reponse, { borderColor: c.onPrimaryVariant, color: c.onPrimary }]}
      />
      <View style={{ flexDirection: 'row', gap: 8 }}>
        {!lu ? <Button genre="surAccentContour" titre="Lu" onPress={() => agir('lu')} chargement={envoi === 'lu'} desactive={!!envoi} style={{ flex: 1 }} /> : null}
        <Button genre="surAccentClair" titre="Fait" icone={<I.Coche couleur={c.primary} taille={18} />} onPress={() => agir('fait')} chargement={envoi === 'fait'} desactive={!!envoi} style={{ flex: 1 }} />
      </View>
    </Card>
  );
}

/** Petite étiquette d'état (ex. « calé » / « non calé »). */
export function Badge({ ton = 'neutre', children }: { ton?: 'stable' | 'vigilance' | 'neutre'; children: ReactNode }) {
  const c = useCouleurs();
  const v = {
    stable: { fond: c.stableContainer, texte: c.onStableContainer },
    vigilance: { fond: c.vigilanceContainer, texte: c.onVigilanceContainer },
    neutre: { fond: c.surfaceContainerHigh, texte: c.onSurface },
  }[ton];
  return (
    <View style={[s.badge, { backgroundColor: v.fond }]}>
      <Text style={[texte.labelSm, { color: v.texte, textTransform: 'uppercase' }]}>{children}</Text>
    </View>
  );
}

export type EtatTache = 'a_faire' | 'fait' | 'plus_tard' | 'annule';

/** Une tâche du jour : quoi, combien, quand, pourquoi (repliable), et les trois réponses possibles. */
export function TacheCarte({ titre, quantite, moment, pourquoi, etat = 'a_faire', onFait, onPlusTard, onAnnuler }: {
  titre: string; quantite?: string; moment?: string; pourquoi?: string; etat?: EtatTache;
  onFait: () => void; onPlusTard: () => void; onAnnuler: () => void;
}) {
  const c = useCouleurs();
  const [ouvert, setOuvert] = useState(false);
  const fini = etat === 'fait' || etat === 'annule';
  const libelleEtat = { a_faire: '', fait: 'Fait', plus_tard: 'Plus tard', annule: 'Annulé' }[etat];
  return (
    <Card style={fini ? { opacity: 0.7 } : undefined}>
      <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 12 }}>
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={[texte.titleLg, { color: c.onSurface, textDecorationLine: etat === 'annule' ? 'line-through' : 'none' }]}>{titre}</Text>
          {moment ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
              <I.Horloge couleur={c.onSurfaceVariant} taille={14} />
              <Text style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{moment}</Text>
            </View>
          ) : null}
        </View>
        {quantite ? <Text style={[texte.headlineMd, { color: c.onSurface, fontFamily: police.monoMoyen }]}>{quantite}</Text> : null}
      </View>
      {libelleEtat ? <View style={{ marginTop: 10 }}><Badge ton={etat === 'fait' ? 'stable' : etat === 'plus_tard' ? 'vigilance' : 'neutre'}>{libelleEtat}</Badge></View> : null}
      {pourquoi ? (
        <>
          <Pressable onPress={() => setOuvert(!ouvert)} accessibilityRole="button" accessibilityState={{ expanded: ouvert }} style={s.pourquoi}>
            <Text style={[texte.labelLg, { color: c.secondary }]}>Pourquoi ?</Text>
            <View style={{ transform: [{ rotate: ouvert ? '180deg' : '0deg' }] }}><I.Bas couleur={c.secondary} taille={18} /></View>
          </Pressable>
          {ouvert ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{pourquoi}</Text> : null}
        </>
      ) : null}
      {!fini ? (
        <View style={{ flexDirection: 'row', gap: 8, marginTop: 14, flexWrap: 'wrap' }}>
          <Button titre="Fait" genre="fonce" icone={<I.Coche couleur={c.onPrimary} taille={18} />} onPress={onFait} style={{ flexGrow: 1 }} />
          {etat !== 'plus_tard' ? <Button titre="Plus tard" genre="secondaire" onPress={onPlusTard} style={{ flexGrow: 1 }} /> : null}
          <Button titre="Annuler" genre="tertiaire" onPress={onAnnuler} />
        </View>
      ) : null}
    </Card>
  );
}
