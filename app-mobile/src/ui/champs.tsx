/* Composants Marée : champs. */
import { useState } from 'react';
import { Platform, Pressable, ScrollView, Switch, Text, TextInput, TextInputProps, TextStyle, View } from 'react-native';

import { police, texte } from '../theme';
import { FeuilleBas } from './dialogues';
import * as I from './icones';
import { s } from './styles';
import { useCouleurs } from './theme';

/* Web : Chrome dessine son anneau de focus (« outline-style: auto », qui ignore outline-width) sur
 * une zone de texte multiligne ; le cadre du champ montre déjà le focus. RN ne type pas « none ». */
const SANS_ANNEAU = Platform.OS === 'web' ? ({ outlineStyle: 'none' } as unknown as TextStyle) : null;

/** `erreur` : faute affichée sous le champ (contrôle local ou refus 422 du serveur, I04). */
export function Field({ libelle, aide, unite, nombreSaisi, erreur, ...props }: TextInputProps & { libelle: string; aide?: string; unite?: string; nombreSaisi?: boolean; erreur?: string | null }) {
  const c = useCouleurs();
  const [focus, setFocus] = useState(false);
  return (
    <View style={{ gap: 6 }}>
      <Text style={[texte.labelLg, { color: c.onSurface }]}>
        {libelle}
        {aide ? <Text style={[texte.bodyMd, { color: c.onSurfaceVariant }]}>{' · ' + aide}</Text> : null}
      </Text>
      <View style={[s.champ, { borderColor: erreur ? c.texteErreur : focus ? c.secondary : c.outline, borderWidth: focus || erreur ? 2 : 1, backgroundColor: c.surfaceField }]}>
        <TextInput
          {...props}
          accessibilityLabel={libelle + (unite ? ` (${unite})` : '') + (erreur ? `. ${erreur}` : '')}
          placeholderTextColor={c.outline}
          onFocus={(e) => { setFocus(true); props.onFocus?.(e); }}
          onBlur={(e) => { setFocus(false); props.onBlur?.(e); }}
          style={[nombreSaisi ? texte.monoInput : texte.bodyLg, { flex: 1, minWidth: 0, color: c.onSurface, paddingVertical: 10 }, props.multiline && { minHeight: 88, textAlignVertical: 'top' }, { outlineWidth: 0, borderWidth: 0 }, SANS_ANNEAU]}
        />
        {unite ? <Text style={[texte.monoMd, { color: c.onSurfaceVariant, flexShrink: 0, marginStart: 8 }]}>{unite}</Text> : null}
      </View>
      {erreur ? (
        <Text accessibilityRole="alert" style={[texte.bodyMd, { color: c.texteErreur }]}>
          {erreur}
        </Text>
      ) : null}
    </View>
  );
}

export function Interrupteur({ libelle, valeur, onChange }: { libelle: string; valeur: boolean; onChange: (v: boolean) => void }) {
  const c = useCouleurs();
  return (
    // P01 : le libellé touche aussi l'interrupteur, mais c'est le Switch seul que TalkBack et le clavier
    // trouvent (avant : un bouton « switch » contenant un second interrupteur sans nom).
    <Pressable onPress={() => onChange(!valeur)} accessible={false} style={s.interrupteur}>
      <Text style={[texte.labelLg, { color: c.onSurface, flex: 1 }]}>{libelle}</Text>
      <Switch
        value={valeur}
        onValueChange={onChange}
        trackColor={{ false: c.surfaceContainerHigh, true: c.secondary }}
        thumbColor={valeur ? c.onAccent : c.outline}
        accessibilityLabel={libelle}
      />
    </Pressable>
  );
}

type PropsChoix = { libelle: string; options: readonly [string, string][]; valeur: string; onChange: (k: string) => void; testID?: string };

/** Au-delà, les puces prennent trop de place : le choix devient une liste déroulante. */
const MAX_PUCES = 3;

/** Liste déroulante : un champ fermé qui montre le choix, et une feuille du bas avec les options.
 * testID : le champ porte « <testID> », chaque option « <testID>-<clé> ». */
function ListeDeroulante({ libelle, options, valeur, onChange, testID }: PropsChoix) {
  const c = useCouleurs();
  const [ouverte, setOuverte] = useState(false);
  const choisi = options.find(([k]) => k === valeur)?.[1] ?? 'Choisir';
  return (
    <View style={{ gap: 6 }}>
      <Text style={[texte.labelLg, { color: c.onSurface }]}>{libelle}</Text>
      <Pressable
        testID={testID}
        onPress={() => setOuverte(true)}
        accessibilityRole="button"
        accessibilityLabel={`${libelle} : ${choisi}`}
        accessibilityHint="Ouvre la liste des choix"
        accessibilityState={{ expanded: ouverte }}
        style={({ pressed }) => [s.champ, { borderWidth: 1, borderColor: ouverte ? c.secondary : c.outline, backgroundColor: pressed ? c.secondaryContainer : c.surfaceField }]}>
        <Text style={[texte.bodyLg, { color: c.onSurface, flex: 1, paddingVertical: 10 }]}>{choisi}</Text>
        <I.Bas couleur={c.secondary} />
      </Pressable>
      <FeuilleBas visible={ouverte} titre={libelle} onFermer={() => setOuverte(false)}>
        <ScrollView accessibilityRole="radiogroup" style={{ maxHeight: 400 }}>
          {options.map(([k, l]) => {
            const on = k === valeur;
            return (
              <Pressable
                key={k}
                testID={testID ? `${testID}-${k}` : undefined}
                onPress={() => { onChange(k); setOuverte(false); }}
                accessibilityRole="radio"
                accessibilityState={{ checked: on }}
                aria-checked={on}
                style={({ pressed }) => [s.option, { backgroundColor: on || pressed ? c.secondaryContainer : 'transparent' }]}>
                <Text style={[on ? texte.titleMd : texte.bodyLg, { color: on ? c.onSecondaryContainer : c.onSurface, flex: 1 }]}>{l}</Text>
                {on ? <I.Coche couleur={c.secondary} /> : null}
              </Pressable>
            );
          })}
        </ScrollView>
      </FeuilleBas>
    </View>
  );
}

/** Choix parmi une liste fermée : en puces jusqu'à trois options, en liste déroulante au-delà.
 * testID : chaque option reçoit « <testID>-<clé> ». */
export function Choix(props: PropsChoix) {
  return props.options.length > MAX_PUCES ? <ListeDeroulante {...props} /> : <Puces {...props} />;
}

function Puces({ libelle, options, valeur, onChange, testID }: PropsChoix) {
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
              testID={testID ? `${testID}-${k}` : undefined}
              onPress={() => onChange(k)}
              accessibilityRole="radio"
              accessibilityState={{ checked: on }}
              aria-checked={on}
              hitSlop={6}
              style={[s.filtre, { maxWidth: '100%', borderColor: on ? c.primary : c.outline, backgroundColor: on ? c.primary : 'transparent' }]}>
              <Text style={[texte.labelMd, { fontFamily: police.sansDemi, color: on ? c.onPrimary : c.onSurface }]}>{l}</Text>
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}
