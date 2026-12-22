import { router } from 'expo-router';
import { useEffect, useState } from 'react';
import { View } from 'react-native';

import { appel, ChampFiche, ErreurApi, lireAvecCache, ResumeBassin } from '@/api';
import { lireNombre } from '@/format';
import { useCfg } from '@/session';
import { Button, Card, Chargement, Choix, Field, Info, Interrupteur, Section, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useToast } from '@/ui/toast';

type Valeurs = Record<string, string | boolean>;

export default function Nouveau() {
  const cfg = useCfg();
  const [schema, setSchema] = useState<ChampFiche[] | null>(null);
  const [v, setV] = useState<Valeurs>({});
  const [erreur, setErreur] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState(false);
  const toast = useToast();

  useEffect(() => {
    lireAvecCache<ChampFiche[]>(cfg, '/fiche')
      .then(({ donnees }) => {
        setSchema(donnees);
        const init: Valeurs = {};
        for (const ch of donnees) {
          init[ch.cle] = ch.type === 'booleen' ? !!ch.defaut : ch.defaut === null || ch.defaut === undefined ? '' : String(ch.defaut).replace('.', ',');
        }
        setV(init);
      })
      .catch((e) => setErreur(e instanceof ErreurApi ? e.message : 'Pas de réseau : la fiche ne peut pas être chargée.'));
  }, [cfg]);

  const creer = async () => {
    if (!schema) return;
    const fiche: Record<string, unknown> = {};
    const fautes: string[] = [];
    for (const ch of schema) {
      const x = v[ch.cle];
      if (ch.type === 'booleen') fiche[ch.cle] = !!x;
      else if (ch.type === 'nombre' || ch.type === 'entier') {
        const n = lireNombre(String(x ?? ''));
        if (n === null) fautes.push(`${ch.libelle} : un nombre est attendu.`);
        else if ((ch.mini != null && n < ch.mini) || (ch.maxi != null && n > ch.maxi)) fautes.push(`${ch.libelle} : entre ${ch.mini} et ${ch.maxi}${ch.unite ? ' ' + ch.unite : ''}.`);
        fiche[ch.cle] = ch.type === 'entier' && n !== null ? Math.round(n) : n;
      } else {
        const t = String(x ?? '').trim();
        if (!t) fautes.push(`${ch.libelle} : à remplir.`);
        else if (ch.type === 'date' && !/^\d{4}-\d{2}-\d{2}$/.test(t)) fautes.push(`${ch.libelle} : au format AAAA-MM-JJ.`);
        fiche[ch.cle] = t;
      }
    }
    if (fautes.length) {
      setErreur(fautes.join('\n'));
      return;
    }
    setErreur(null);
    setEnvoi(true);
    try {
      const b = await appel<ResumeBassin>(cfg, '/bassins', { method: 'POST', body: JSON.stringify(fiche) });
      toast(`Bassin « ${b.nom} » créé : le plan est en calcul.`);
      router.replace({ pathname: '/bassin/[id]', params: { id: b.bassin } });
    } catch (e) {
      setErreur(e instanceof ErreurApi ? e.message : 'Pas de réseau : le bassin n’est pas créé. Réessayez quand le réseau revient.');
    } finally {
      setEnvoi(false);
    }
  };

  const groupes = schema ? [...new Set(schema.map((c) => c.groupe))] : [];

  return (
    <Ecran titre="Nouveau bassin" retour={() => router.back()}>
      {erreur && !schema ? <Urgence titre="Fiche indisponible">{erreur}</Urgence> : null}
      {!schema && !erreur ? <Chargement /> : null}
      {schema ? (
        <Info>
          Les valeurs proposées sont celles du modèle : changez au moins le bassin et les poissons. Une fois calculé, le plan est figé : c’est la prévision de référence du cycle.
        </Info>
      ) : null}
      {groupes.map((g) => (
        <View key={g} style={{ gap: 8 }}>
          <Section>{g}</Section>
          <Card style={{ gap: 16 }}>
            {schema!.filter((c) => c.groupe === g).map((ch) => {
              if (ch.type === 'booleen')
                return <Interrupteur key={ch.cle} libelle={ch.libelle} valeur={!!v[ch.cle]} onChange={(x) => setV({ ...v, [ch.cle]: x })} />;
              if (ch.type === 'choix' && ch.choix)
                return <Choix key={ch.cle} libelle={ch.libelle} options={ch.choix} valeur={String(v[ch.cle] ?? '')} onChange={(x) => setV({ ...v, [ch.cle]: x })} />;
              const num = ch.type === 'nombre' || ch.type === 'entier';
              return (
                <Field
                  key={ch.cle}
                  libelle={ch.libelle}
                  aide={ch.aide || (ch.type === 'date' ? 'AAAA-MM-JJ' : undefined)}
                  unite={ch.unite || undefined}
                  nombreSaisi={num}
                  value={String(v[ch.cle] ?? '')}
                  onChangeText={(x) => setV({ ...v, [ch.cle]: x })}
                  keyboardType={num ? (ch.type === 'entier' ? 'number-pad' : 'decimal-pad') : 'default'}
                  inputMode={num ? (ch.type === 'entier' ? 'numeric' : 'decimal') : 'text'}
                  maxLength={ch.type === 'texte' ? 60 : undefined}
                />
              );
            })}
          </Card>
        </View>
      ))}
      {erreur && schema ? <Urgence titre="Fiche à corriger">{erreur}</Urgence> : null}
      {schema ? <Button titre="Créer le bassin et calculer le plan" onPress={creer} chargement={envoi} /> : null}
    </Ecran>
  );
}
