/* Ce que les chiffres du plan ne disent pas seuls : coupure de courant, eau neuve, coûts oubliés… (textes du serveur). */
import { router } from 'expo-router';
import { Text, View } from 'react-native';

import { Plan } from '@/api';
import { texte } from '@/theme';
import { Button, Card, Discret, Section, Vigilance } from '@/ui/composants';
import { useCouleurs } from '@/ui/theme';

export function AvertissementsPlan({ contenu, seulementImportants }: { contenu: NonNullable<Plan['contenu']>; seulementImportants?: boolean }) {
  const c = useCouleurs();
  const tous = contenu.avertissements ?? [];
  const importants = tous.filter((a) => a.niveau === 'important');
  const autres = seulementImportants ? [] : tous.filter((a) => a.niveau !== 'important');
  if (seulementImportants && !importants.length) return null;
  return (
    <View style={{ gap: 8 }} testID="plan-avertissements">
      <Section>À savoir avant de suivre ce plan</Section>
      {importants.map((a) => <Vigilance key={a.cle} titre={a.titre}>{a.texte}</Vigilance>)}
      {autres.length ? (
        <Card style={{ gap: 12 }}>
          {autres.map((a) => (
            <View key={a.cle} style={{ gap: 2 }}>
              <Text style={[texte.labelLg, { color: c.onSurface }]}>{a.titre}</Text>
              <Discret>{a.texte}</Discret>
            </View>
          ))}
        </Card>
      ) : null}
      {seulementImportants ? null : <Button genre="tertiaire" titre="Ce que le modèle ne sait pas" testID="resultat-limites" onPress={() => router.push('/limites')} />}
    </View>
  );
}
