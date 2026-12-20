/* Icônes à trait de 2 px, bouts arrondis (référentiel Marée). */
import Svg, { Circle, Path } from 'react-native-svg';

type P = { couleur: string; taille?: number };

function Base({ couleur, taille = 20, children }: P & { children: React.ReactNode }) {
  return (
    <Svg width={taille} height={taille} viewBox="0 0 24 24" fill="none" stroke={couleur} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
      {children}
    </Svg>
  );
}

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
export function G({ taille = 20 }: { taille?: number }) {
  return (
    <Svg width={taille} height={taille} viewBox="0 0 48 48">
      <Path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.6 5.4 2.6 13.2l7.9 6.2C12.4 13.6 17.7 9.5 24 9.5z" />
      <Path fill="#4285F4" d="M46.1 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.4c-.5 2.9-2.2 5.3-4.6 6.9l7.4 5.8c4.3-4 6.9-9.9 6.9-17.2z" />
      <Path fill="#FBBC05" d="M10.5 28.6c-.5-1.4-.8-3-.8-4.6s.3-3.2.8-4.6l-7.9-6.2C.9 16.5 0 20.1 0 24s.9 7.5 2.6 10.8l7.9-6.2z" />
      <Path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.4-5.8c-2.1 1.4-4.8 2.3-8.5 2.3-6.3 0-11.6-4.1-13.5-9.8l-7.9 6.2C6.6 42.6 14.6 48 24 48z" />
    </Svg>
  );
}
