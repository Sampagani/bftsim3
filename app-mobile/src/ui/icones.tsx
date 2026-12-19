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
