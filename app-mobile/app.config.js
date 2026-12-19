// Ajoute à app.json la clé Google Maps, lue dans le fichier .env (jamais écrite dans le dépôt).
// Sans clé, la carte reste vide sur Android dans une app construite ; Expo Go fournit la sienne.
module.exports = ({ config }) => {
  const cle = process.env.GOOGLE_MAPS_API_KEY;
  if (!cle) return config;
  return {
    ...config,
    plugins: [...(config.plugins ?? []), ['react-native-maps', { androidGoogleMapsApiKey: cle, iosGoogleMapsApiKey: cle }]],
  };
};
