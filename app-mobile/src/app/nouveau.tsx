import { router } from 'expo-router';
import { useMemo, useState } from 'react';
import { View } from 'react-native';

import { appel, ChampFiche, ErreurApi, ResumeBassin } from '@/api';
import { useLecture } from '@/lecture';
import { relireBassin } from '@/requetes';
import { retourOu } from '@/lib/navigation';
import { lireFiche } from '@/lib/validation';
import { useCfg } from '@/session';
import { Button, Card, Chargement, Choix, Field, Info, Interrupteur, Section, Urgence } from '@/ui/composants';
import { Ecran } from '@/ui/ecran';
import { useToast } from '@/ui/toast';

type Valeurs = Record<string, string | boolean>;

export default function Nouveau() {
  const cfg = useCfg();
  const fiche = useLecture<ChampFiche[]>('/fiche');
  const schema = fiche.donnees ?? null;
  // Valeurs proposées par le serveur, puis ce que l'éleveur a changé.
  const [modifs, setModifs] = useState<Valeurs>({});
  const v = useMemo<Valeurs>(() => {
    const init: Valeurs = {};
    for (const ch of schema ?? []) {
      init[ch.cle] = ch.type === 'booleen' ? !!ch.defaut : ch.defaut === null || ch.defaut === undefined ? '' : String(ch.defaut).replace('.', ',');
    }
    return { ...init, ...modifs };
  }, [schema, modifs]);
  const setV = (x: Valeurs) => setModifs(x);
  const [faute, setFaute] = useState<string | null>(null);
  const erreur = faute ?? (fiche.erreur ? (fiche.erreur instanceof ErreurApi ? fiche.erreur.message : 'Pas de réseau : la fiche ne peut pas être chargée.') : null);
  const setErreur = setFaute;
  const [envoi, setEnvoi] = useState(false);
  const toast = useToast();

  const creer = async () => {
    if (!schema) return;
    const { fiche: ficheLue, fautes } = lireFiche(schema, v);
    if (fautes.length) {
      setErreur(fautes.join('\n'));
      return;
    }
    setErreur(null);
    setEnvoi(true);
    try {
      const b = await appel<ResumeBassin>(cfg, '/bassins', { method: 'POST', body: JSON.stringify(ficheLue) });
      relireBassin(cfg.serveur, b.bassin).catch(() => undefined);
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
    <Ecran titre="Nouveau bassin" retour={() => retourOu(router)}>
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
