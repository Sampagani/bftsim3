/* Composants du référentiel « BFTSim » (style Marée), en React Native.
 * Mêmes noms que dans le référentiel : AppBar, Banner, Card, StatusChip, Button, Field,
 * MeasureInput, Tabs, DayNav, ValueGrid, ConsigneCard, ProgressBar, MessageCard, Toast. */
import { ReactNode, useState } from 'react';
import {
  ActivityIndicator,
  Pressable,
  StyleProp,
  StyleSheet,
  Switch,
  Text,
  TextInput,
  TextInputProps,
  TextStyle,
  View,
  ViewStyle,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { espace, galet, police, rayon, tapMin, texte } from '../theme';
import * as I from './icones';
import { useCouleurs, useSombre } from './theme';

// ------------------------------------------------------------------ texte
type TP = { children: ReactNode; style?: StyleProp<TextStyle>; couleur?: string; lignes?: number };

export function T({ children, style, couleur, lignes }: TP) {
  const c = useCouleurs();
  return (
    <Text numberOfLines={lignes} style={[texte.bodyLg, { color: couleur ?? c.onSurface }, style]}>
      {children}
    </Text>
  );
}

export function Discret({ children, style }: TP) {
  const c = useCouleurs();
  return <Text style={[texte.labelMd, { color: c.onSurfaceVariant }, style]}>{children}</Text>;
}

export function Section({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  return <Text accessibilityRole="header" style={[texte.headlineMd, { color: c.onSurface, marginTop: espace.gutterSm }]}>{children}</Text>;
}

// ------------------------------------------------------------------ AppBar
export function AppBar({ titre, retour, repere, droite }: { titre: string; retour?: () => void; repere?: string; droite?: ReactNode }) {
  const c = useCouleurs();
  const haut = useSafeAreaInsets().top;
  return (
    <View style={[s.appbar, { paddingTop: haut, backgroundColor: c.surface }]}>
      {retour ? (
        <Pressable onPress={retour} accessibilityRole="button" accessibilityLabel="Retour" style={[s.rond, { backgroundColor: c.surfaceContainer }]}>
          <I.Retour couleur={c.onSurface} />
        </Pressable>
      ) : null}
      <Text accessibilityRole="header" numberOfLines={1} style={[texte.headlineLgMobile, { color: c.onSurface, flex: 1, marginLeft: retour ? 8 : 12 }]}>
        {titre}
      </Text>
      {repere ? <Text style={[texte.labelSm, { color: c.onSurfaceVariant, marginRight: 4 }]}>{repere}</Text> : null}
      {droite}
    </View>
  );
}

// ------------------------------------------------------------------ Banner
export function Banner({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  return (
    <View accessibilityRole="alert" style={[s.banner, { backgroundColor: c.vigilanceContainer }]}>
      <I.HorsReseau couleur={c.vigilance} taille={18} />
      <Text style={[texte.bodyMd, { color: c.onVigilanceContainer, flex: 1 }]}>{children}</Text>
    </View>
  );
}

// ------------------------------------------------------------------ Card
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

export function Toast({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  return (
    <View accessibilityRole="alert" style={[s.toast, { backgroundColor: c.stableContainer }]}>
      <I.Coche couleur={c.stable} />
      <Text style={[texte.labelLg, { color: c.onStableContainer, flex: 1 }]}>{children}</Text>
    </View>
  );
}

// ------------------------------------------------------------------ StatusChip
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

// ------------------------------------------------------------------ Button
type Genre = 'principal' | 'fonce' | 'secondaire' | 'tertiaire' | 'surAccentClair' | 'surAccentContour';

export function Button({ titre, onPress, genre = 'principal', desactive, chargement, icone, style }: {
  titre: string; onPress: () => void; genre?: Genre; desactive?: boolean; chargement?: boolean; icone?: ReactNode; style?: StyleProp<ViewStyle>;
}) {
  const c = useCouleurs();
  const v = {
    principal: { fond: c.accent, texte: c.onAccent, bord: 'transparent' },
    fonce: { fond: c.primary, texte: c.onPrimary, bord: 'transparent' },
    secondaire: { fond: 'transparent', texte: c.onSurface, bord: c.onSurface },
    tertiaire: { fond: 'transparent', texte: c.secondary, bord: 'transparent' },
    surAccentClair: { fond: c.onPrimary, texte: c.primary, bord: 'transparent' },
    surAccentContour: { fond: 'transparent', texte: c.onPrimary, bord: c.onPrimary },
  }[genre];
  const off = desactive || chargement;
  return (
    <Pressable
      onPress={onPress}
      disabled={off}
      accessibilityRole="button"
      accessibilityState={{ disabled: !!off, busy: !!chargement }}
      style={({ pressed }) => [
        s.bouton,
        { backgroundColor: v.fond, borderColor: v.bord, borderWidth: v.bord === 'transparent' ? 0 : 1.5 },
        genre === 'tertiaire' && { paddingHorizontal: 8 },
        off && { opacity: 0.45 },
        pressed && { transform: [{ scale: 0.98 }] },
        style,
      ]}>
      {chargement ? <ActivityIndicator color={v.texte} /> : null}
      <Text style={[texte.labelLg, { color: v.texte }]}>{titre}</Text>
      {icone}
    </Pressable>
  );
}

/** Bouton « Se connecter avec Google » : fond blanc et « G » en couleurs, comme le demande
 * Google, dans la forme pilule du référentiel. */
export function BoutonGoogle({ onPress, chargement, desactive }: { onPress: () => void; chargement?: boolean; desactive?: boolean }) {
  const c = useCouleurs();
  const off = desactive || chargement;
  return (
    <Pressable
      onPress={onPress}
      disabled={off}
      accessibilityRole="button"
      accessibilityState={{ disabled: !!off, busy: !!chargement }}
      style={({ pressed }) => [s.bouton, { backgroundColor: '#FFFFFF', borderColor: c.outline, borderWidth: 1, gap: 10 }, off && { opacity: 0.45 }, pressed && { transform: [{ scale: 0.98 }] }]}>
      {chargement ? <ActivityIndicator color="#1F1F1F" /> : <I.G taille={20} />}
      <Text style={[texte.labelLg, { color: '#1F1F1F' }]}>Se connecter avec Google</Text>
    </Pressable>
  );
}

/** Séparateur « ou » entre deux façons de faire. */
export function Ou({ children = 'ou' }: { children?: ReactNode }) {
  const c = useCouleurs();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }} accessibilityRole="text">
      <View style={{ flex: 1, height: 1, backgroundColor: c.outlineVariant }} />
      <Text style={[texte.labelMd, { color: c.onSurfaceVariant }]}>{children}</Text>
      <View style={{ flex: 1, height: 1, backgroundColor: c.outlineVariant }} />
    </View>
  );
}

// ------------------------------------------------------------------ Field
export function Field({ libelle, aide, unite, nombreSaisi, ...props }: TextInputProps & { libelle: string; aide?: string; unite?: string; nombreSaisi?: boolean }) {
  const c = useCouleurs();
  const [focus, setFocus] = useState(false);
  return (
    <View style={{ gap: 6 }}>
      <Text style={[texte.labelLg, { color: c.onSurface }]}>
        {libelle}
        {aide ? <Text style={[texte.bodyMd, { fontSize: 15, color: c.onSurfaceVariant }]}>{' · ' + aide}</Text> : null}
      </Text>
      <View style={[s.champ, { borderColor: focus ? c.secondary : c.outline, borderWidth: focus ? 2 : 1, backgroundColor: c.surfaceField }]}>
        <TextInput
          {...props}
          accessibilityLabel={libelle + (unite ? ` (${unite})` : '')}
          placeholderTextColor={c.outline}
          onFocus={(e) => { setFocus(true); props.onFocus?.(e); }}
          onBlur={(e) => { setFocus(false); props.onBlur?.(e); }}
          style={[nombreSaisi ? texte.monoInput : texte.bodyLg, { flex: 1, color: c.onSurface, paddingVertical: 10 }, { outlineStyle: 'none' } as any]}
        />
        {unite ? <Text style={[texte.monoMd, { color: c.onSurfaceVariant }]}>{unite}</Text> : null}
      </View>
    </View>
  );
}

export function Interrupteur({ libelle, valeur, onChange }: { libelle: string; valeur: boolean; onChange: (v: boolean) => void }) {
  const c = useCouleurs();
  return (
    <Pressable onPress={() => onChange(!valeur)} accessibilityRole="switch" accessibilityState={{ checked: valeur }} style={s.interrupteur}>
      <Text style={[texte.labelLg, { color: c.onSurface, flex: 1 }]}>{libelle}</Text>
      <Switch
        value={valeur}
        onValueChange={onChange}
        trackColor={{ false: c.surfaceContainerHigh, true: c.secondary }}
        thumbColor={valeur ? c.onAccent : c.outline}
        accessibilityElementsHidden
        importantForAccessibility="no"
      />
    </Pressable>
  );
}

/** Choix parmi une liste fermée, en puces (FilterChips) : tout est visible d'un coup d'œil. */
export function Choix({ libelle, options, valeur, onChange }: { libelle: string; options: [string, string][]; valeur: string; onChange: (k: string) => void }) {
  const c = useCouleurs();
  return (
    <View style={{ gap: 6 }}>
      <Text style={[texte.labelLg, { color: c.onSurface }]}>{libelle}</Text>
      <View accessibilityRole="radiogroup" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {options.map(([k, l]) => {
          const on = k === valeur;
          return (
            <Pressable
              key={k}
              onPress={() => onChange(k)}
              accessibilityRole="radio"
              accessibilityState={{ checked: on }}
              hitSlop={6}
              style={[s.filtre, { borderColor: on ? c.primary : c.outline, backgroundColor: on ? c.primary : 'transparent' }]}>
              <Text style={[texte.labelMd, { fontFamily: police.sansDemi, color: on ? c.onPrimary : c.onSurface }]}>{l}</Text>
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}

// ------------------------------------------------------------------ Tabs
export function Tabs<K extends string>({ onglets, actif, onChange }: { onglets: [K, string][]; actif: K; onChange: (k: K) => void }) {
  const c = useCouleurs();
  return (
    <View accessibilityRole="tablist" style={[s.onglets, { backgroundColor: c.surfaceContainerHigh }]}>
      {onglets.map(([k, l]) => {
        const on = k === actif;
        return (
          <Pressable key={k} onPress={() => onChange(k)} accessibilityRole="tab" accessibilityState={{ selected: on }} style={[s.onglet, on && { backgroundColor: c.primary }]}>
            <Text style={[texte.labelLg, { color: on ? c.onPrimary : c.onSurface }]}>{l}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

// ------------------------------------------------------------------ DayNav
export function DayNav({ j, duree, date, aujourdhui, precedent, suivant }: {
  j: number; duree: number; date: string; aujourdhui: boolean; precedent?: () => void; suivant?: () => void;
}) {
  const c = useCouleurs();
  const bouton = (sens: 'p' | 's', f?: () => void) => (
    <Pressable
      onPress={f}
      disabled={!f}
      accessibilityRole="button"
      accessibilityLabel={sens === 'p' ? 'Jour précédent' : 'Jour suivant'}
      style={[s.rond, { borderWidth: 1, borderColor: c.outline, backgroundColor: c.surfaceContainer }, !f && { opacity: 0.4 }]}>
      {sens === 'p' ? <I.Retour couleur={c.onSurface} /> : <I.Suivant couleur={c.onSurface} />}
    </Pressable>
  );
  return (
    <View style={s.daynav}>
      {bouton('p', precedent)}
      <View style={{ alignItems: 'center', flex: 1 }} accessibilityLiveRegion="polite">
        <Text style={[texte.headlineMd, { color: c.onSurface }]}>
          Jour {j} <Text style={[texte.bodyMd, { fontSize: 15, color: c.onSurfaceVariant }]}>sur {duree}</Text>
        </Text>
        <Text style={[texte.labelMd, { color: c.onSurfaceVariant }]}>
          {date}
          {aujourdhui ? ' · aujourd’hui' : ''}
        </Text>
      </View>
      {bouton('s', suivant)}
    </View>
  );
}

// ------------------------------------------------------------------ ValueGrid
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

// ------------------------------------------------------------------ ProgressBar
export function ProgressBar({ part }: { part: number }) {
  const c = useCouleurs();
  const p = Math.max(0.05, Math.min(1, part));
  return (
    <View accessibilityRole="progressbar" accessibilityValue={{ min: 0, max: 100, now: Math.round(p * 100) }} style={[s.rail, { backgroundColor: c.surfaceContainerHigh }]}>
      <View style={{ width: `${p * 100}%`, height: '100%', borderRadius: rayon.radiusSm, backgroundColor: c.secondary }} />
    </View>
  );
}

// ------------------------------------------------------------------ MessageCard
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

// ------------------------------------------------------------------ chargement
export function Chargement() {
  const c = useCouleurs();
  return (
    <View style={{ paddingVertical: 40, alignItems: 'center', gap: 12 }}>
      <ActivityIndicator color={c.secondary} />
      <Discret>Chargement…</Discret>
    </View>
  );
}

const s = StyleSheet.create({
  appbar: { flexDirection: 'row', alignItems: 'center', gap: 4, minHeight: 64, paddingHorizontal: 12, paddingBottom: 4 },
  rond: { width: tapMin, height: tapMin, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
  banner: { flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: espace.pageMargin, paddingVertical: 10 },
  carte: { paddingVertical: 18, paddingHorizontal: 20 },
  ombre: { shadowColor: '#0b2b2e', shadowOpacity: 0.08, shadowRadius: 12, shadowOffset: { width: 0, height: 8 }, elevation: 2 },
  toast: { flexDirection: 'row', alignItems: 'center', gap: 8, paddingVertical: 12, paddingHorizontal: 18, borderRadius: rayon.radiusFull },
  chip: { flexDirection: 'row', alignItems: 'center', gap: 6, paddingHorizontal: 12, paddingVertical: 4, minHeight: 28, borderRadius: rayon.radiusFull, alignSelf: 'flex-start' },
  bouton: { minHeight: tapMin, borderRadius: rayon.radiusFull, paddingHorizontal: 20, paddingVertical: 12, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 6 },
  champ: { flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: tapMin, paddingHorizontal: 14, borderRadius: rayon.radiusMd },
  interrupteur: { flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: tapMin },
  filtre: { minHeight: 36, paddingHorizontal: 14, justifyContent: 'center', borderRadius: rayon.radiusFull, borderWidth: 1 },
  onglets: { flexDirection: 'row', gap: 4, padding: 4, borderRadius: rayon.radiusFull },
  onglet: { flex: 1, minHeight: 40, borderRadius: rayon.radiusFull, alignItems: 'center', justifyContent: 'center' },
  daynav: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  ligne: { flexDirection: 'row', alignItems: 'baseline', gap: 12 },
  rail: { height: 6, borderRadius: rayon.radiusSm, overflow: 'hidden', marginTop: 12 },
  reponse: { minHeight: tapMin, borderWidth: 1, borderRadius: rayon.radiusMd, paddingHorizontal: 14, paddingVertical: 10, marginBottom: 12 },
});
