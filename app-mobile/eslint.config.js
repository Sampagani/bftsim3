// https://docs.expo.dev/guides/using-eslint/
const { defineConfig } = require('eslint/config');
const expoConfig = require('eslint-config-expo/flat');

// Couleurs : seulement dans src/theme.ts (A02). Les couleurs de la marque Google sont permises
// ligne par ligne avec un commentaire `eslint-disable-next-line no-restricted-syntax`.
const COULEUR = '/^(#[0-9a-fA-F]{3,8}|rgba?\\(.*)$/';

module.exports = defineConfig([
  expoConfig,
  { ignores: ['dist/*', 'outils/*'] },
  {
    files: ['src/**/*.{ts,tsx}'],
    ignores: ['src/theme.ts', 'src/__tests__/contraste.test.ts'],
    rules: {
      'no-restricted-syntax': ['error', {
        selector: `Literal[value=${COULEUR}]`,
        message: 'Couleur en dur : ajouter un jeton dans src/theme.ts et passer par useCouleurs().',
      }],
      '@typescript-eslint/no-explicit-any': 'error',
    },
  },
]);
