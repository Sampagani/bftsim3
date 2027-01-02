/* Icônes à trait de 2 px, bouts arrondis (référentiel Marée). */
import Svg, { Circle, Path } from 'react-native-svg';
import { google } from '../theme';

type P = { couleur: string; taille?: number };

function Base({ couleur, taille = 20, children }: P & { children: React.ReactNode }) {
  return (
    <Svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke={couleur} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
      {children}
    </Svg>
  );
}

export const Maison = (p: P) => <Base {...p}><Path d="M4 11l8-7 8 7v8.5a1 1 0 0 1-1 1h-4.500v-6h-5v6H5a1 1 0 0 1-1-1z" /></Base>;
export const Cuve = (p: P) => <Base {...p}><Path d="M3 8c0-1.900 4-3.500 9-3.500s9 1.600 9 3.500-4 3.500-9 3.500S3 9.900 3 8z" /><Path d="M3 8v7.500c0 2 4 3.500 9 3.500s9-1.500 9-3.500V8" /></Base>;
export const Taches = (p: P) => <Base {...p}><Path d="M4 6.5l1.5 1.5L8 5M4 16.5l1.5 1.5L8 15M12 7h8M12 17h8" /></Base>;
export const Retour = (p: P) => <Base {...p}><Path d="M15 5l-7 7 7 7" /></Base>;
export const Suivant = (p: P) => <Base {...p}><Path d="M9 5l7 7-7 7" /></Base>;
export const Coche = (p: P) => <Base {...p}><Path d="M5 12.5l4.5 4.5L19 7.5" /></Base>;
export const Bulle = (p: P) => <Base {...p}><Path d="M4 5h16v11H9l-5 4V5z" /></Base>;
export const HorsReseau = (p: P) => (
  <Base {...p}>
    <Path d="M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 9.5 4.3 4.3 0 0 0 7 18z" />
    <Path d="M4 4l16 16" />
  </Base>
);
export const Fleche = (p: P) => <Base {...p}><Path d="M5 12h14M13 6l6 6-6 6" /></Base>;
export const Calcul = (p: P) => (
  <Base {...p}>
    <Path d="M6 3h12a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z" />
    <Path d="M8 7h8M8.5 12h.01M12 12h.01M15.5 12h.01M8.5 16h.01M12 16h.01M15.5 16h.01" />
  </Base>
);
export const Cle = (p: P) => (
  <Base {...p}>
    <Circle cx="8" cy="15" r="4" />
    <Path d="M10.8 12.2L20 3M16 7l3 3M14 9l2 2" />
  </Base>
);
export const Plus = (p: P) => <Base {...p}><Path d="M12 6v12M6 12h12" /></Base>;
export const Points = (p: P) => <Base {...p}><Circle cx="6" cy="12" r="1.3" /><Circle cx="12" cy="12" r="1.3" /><Circle cx="18" cy="12" r="1.3" /></Base>;
export const Bas = (p: P) => <Base {...p}><Path d="M6 9l6 6 6-6" /></Base>;
export const Sortie = (p: P) => (
  <Base {...p}>
    <Path d="M14 4h4a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-4" />
    <Path d="M10 16l-4-4 4-4M6 12h10" />
  </Base>
);
export const Loupe = (p: P) => (
  <Base {...p}>
    <Circle cx={11} cy={11} r={6.5} />
    <Path d="M16 16l4 4" />
  </Base>
);
export const Personne = (p: P) => (
  <Base {...p}>
    <Circle cx={12} cy={8} r={4} />
    <Path d="M4 20c1.5-4 4.5-6 8-6s6.5 2 8 6" />
  </Base>
);
export const Repere = (p: P) => (
  <Base {...p}>
    <Path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z" />
    <Circle cx={12} cy={9.5} r={2.5} />
  </Base>
);
export const Cible = (p: P) => (
  <Base {...p}>
    <Circle cx={12} cy={12} r={7} />
    <Circle cx={12} cy={12} r={2} />
    <Path d="M12 2v3M12 19v3M2 12h3M19 12h3" />
  </Base>
);
export const Appareil = (p: P) => (
  <Base {...p}>
    <Path d="M4 8h3l2-3h6l2 3h3v11H4z" />
    <Circle cx={12} cy={13} r={3.5} />
  </Base>
);
export const Poubelle = (p: P) => (
  <Base {...p}>
    <Path d="M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13" />
  </Base>
);

/** Le « G » de Google, en couleurs (bouton « Continuer avec Google »). */
export const Cloche = (p: P) => (
  <Base {...p}>
    <Path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15L6 16z" />
    <Path d="M10 20.5a2 2 0 0 0 4 0" />
  </Base>
);
export const Horloge = (p: P) => (
  <Base {...p}>
    <Circle cx="12" cy="12" r="8.5" />
    <Path d="M12 7.5V12l3 2" />
  </Base>
);
export const Croix = (p: P) => <Base {...p}><Path d="M6.5 6.5l11 11M17.5 6.5l-11 11" /></Base>;
export const Poisson = (p: P) => (
  <Base {...p}>
    <Path d="M3 12c2.5-4 6-6 10-6 3.5 0 6 2.5 8 6-2 3.5-4.5 6-8 6-4 0-7.5-2-10-6z" />
    <Path d="M3 12l-1-3M3 12l-1 3" />
    <Circle cx="16" cy="11" r="0.8" />
  </Base>
);
export const Goutte = (p: P) => <Base {...p}><Path d="M12 3.5c3 4 6 7.3 6 10.5a6 6 0 0 1-12 0c0-3.2 3-6.5 6-10.5z" /></Base>;
export const Livre = (p: P) => (
  <Base {...p}>
    <Path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5v-15z" />
    <Path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5" />
  </Base>
);
export const Photo = (p: P) => (
  <Base {...p}>
    <Path d="M4 8h3l2-3h6l2 3h3v11H4V8z" />
    <Circle cx="12" cy="13" r="3.5" />
  </Base>
);

export function G({ taille = 20 }: { taille?: number }) {
  return (
    <Svg width={taille} height={taille} viewBox="0 0 48 48">
      <Path fill={google.rouge} d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.6 5.4 2.6 13.2l7.9 6.2C12.4 13.6 17.7 9.5 24 9.5z" />
      <Path fill={google.bleu} d="M46.1 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.4c-.5 2.9-2.2 5.3-4.6 6.9l7.4 5.8c4.3-4 6.9-9.9 6.9-17.2z" />
      <Path fill={google.jaune} d="M10.5 28.6c-.5-1.4-.8-3-.8-4.6s.3-3.2.8-4.6l-7.9-6.2C.9 16.5 0 20.1 0 24s.9 7.5 2.6 10.8l7.9-6.2z" />
      <Path fill={google.vert} d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.4-5.8c-2.1 1.4-4.8 2.3-8.5 2.3-6.3 0-11.6-4.1-13.5-9.8l-7.9 6.2C6.6 42.6 14.6 48 24 48z" />
    </Svg>
  );
}
export const Soleil = (p: P) => (
  <Base {...p}>
    <Circle cx="12" cy="12" r="4" />
    <Path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4" />
  </Base>
);
export const Dossier = (p: P) => <Base {...p}><Path d="M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2.5h8.5A1.5 1.5 0 0 1 21 9v9.5a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5v-12z" /></Base>;
export const Courbe = (p: P) => <Base {...p}><Path d="M4 4v16h16" /><Path d="M7 15l4-5 3 3 5-7" /></Base>;
export const Lecture = (p: P) => <Base {...p}><Circle cx="12" cy="12" r="9" /><Path d="M10 8.5v7l5.5-3.5L10 8.5z" /></Base>;
/** Réglages : roue dentée (trait de 2 px, comme les autres). */
export const Reglages = (p: P) => (
  <Base {...p}>
    <Circle cx="12" cy="12" r="3" />
    <Path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z" />
  </Base>
);
export const Moins = (p: P) => <Base {...p}><Path d="M6 12h12" /></Base>;
