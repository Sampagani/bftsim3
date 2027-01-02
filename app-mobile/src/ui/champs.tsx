/* Composants Marée : champs. */
import { useState } from 'react';
import { Platform, Pressable, Switch, Text, TextInput, TextInputProps, TextStyle, View } from 'react-native';

import { police, texte } from '../theme';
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

/** Choix parmi une liste fermée, en puces (FilterChips) : tout est visible d'un coup d'œil. */
/** testID : chaque puce reçoit « <testID>-<clé> ». */
export function Choix({ libelle, options, valeur, onChange, testID }: { libelle: string; options: [string, string][]; valeur: string; onChange: (k: string) => void; testID?: string }) {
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
