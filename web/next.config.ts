import type { NextConfig } from 'next';

// Site statique (dossier out/) : tout calcul et tout contrôle d'accès restent sur le serveur Python.
const config: NextConfig = {
  output: 'export',
  turbopack: { root: __dirname },
};

export default config;
