/* Saisie d'un code reçu par SMS (6 chiffres avec Supabase) : une case par chiffre, un seul champ caché (le clavier du téléphone
 * peut proposer le code reçu par SMS : oneTimeCode sur iOS, sms-otp sur Android). */
import { ComponentRef, useRef, useState } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';

import { police, rayon } from '../theme';
import { useCouleurs } from './theme';

export function CodeSms({ valeur, onChange, erreur, desactive, longueur = 6, testID = 'code-sms' }: {
  longueur?: number;
  testID?: string;
  valeur: string;
  onChange: (v: string) => void;
  erreur?: boolean;
  desactive?: boolean;
}) {
  const c = useCouleurs();
  const champ = useRef<ComponentRef<typeof TextInput>>(null);
  const [focus, setFocus] = useState(false);
  return (
    <Pressable onPress={() => champ.current?.focus()} accessibilityRole="button" accessibilityHint="Ouvre le clavier pour saisir le code" accessibilityLabel={`Code à ${longueur} chiffres, ${valeur.length} saisi${valeur.length > 1 ? 's' : ''}`}>
      <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 8 }}>
        {Array.from({ length: longueur }, (_, i) => {
          const actif = focus && (i === valeur.length || (i === longueur - 1 && valeur.length === longueur));
          return (
            <View
              key={i}
              style={{
                flex: 1,
                maxWidth: 52,
                height: 60,
                borderRadius: rayon.radiusMd,
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: c.surfaceField,
                borderWidth: actif || erreur ? 2 : 1,
                borderColor: erreur ? c.urgence : actif ? c.secondary : c.outline,
              }}>
              <Text style={{ fontFamily: police.monoMoyen, fontSize: 26, color: c.onSurface }}>{valeur[i] ?? ''}</Text>
            </View>
          );
        })}
      </View>
      <TextInput
        ref={champ}
        testID={testID}
        value={valeur}
        onChangeText={(t) => onChange(t.replace(/\D/g, '').slice(0, longueur))}
        onFocus={() => setFocus(true)}
        onBlur={() => setFocus(false)}
        editable={!desactive}
        keyboardType="number-pad"
        inputMode="numeric"
        textContentType="oneTimeCode"
        autoComplete="sms-otp"
        maxLength={longueur}
        autoFocus
        caretHidden
        style={{ position: 'absolute', opacity: 0, width: 1, height: 1 }}
        accessibilityLabel="Code reçu par SMS"
      />
    </Pressable>
  );
}
