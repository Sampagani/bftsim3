// Captures web de chaque écran (tâche A09), 360 × 800, clair et sombre.
// Usage : node outils/captures.js <dossier> <code d'accès>   (lancé par outils/banc.sh)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [, , sortie, code] = process.argv;
const BASE = 'http://localhost:8081';
const SERVEUR = 'http://localhost:8000';

// [fichier, route, connecté ?, hauteur (défaut 800), texte à toucher avant la capture, rôle forcé (dev)]
// connecté : true (code d'accès), false, ou une adresse de serveur déjà réglée sans session.
const ECRANS = [
  ['01-bienvenue', '/bienvenue', false],
  ['02-connexion', '/connexion', false],
  ['03-journee', '/', true],
  ['03b-bassins', '/bassins', true],
  ['03c-outils', '/outils', true],
  ['03d-profil-code', '/profil', true],
  ['03e-projets', '/', true, 800, null, 'chercheur'],
  ['03f-donnees', '/donnees', true, 800, null, 'chercheur'],
  ['03g-simulations', '/simulations', true, 800, null, 'chercheur'],
  ['03h-lien-bassin', '/bassin/F1-BASSIN-NORD', true, 800, '@Retour'],
  ['04-bassin-nord', '/bassin/F1-BASSIN-NORD', true],
  ['05-bassin-1', '/bassin/F1-BASSIN-1', true],
  ['06-nouveau', '/nouveau', true],
  // Profil, Relier et Compléter demandent une session Google (garde de routes) : aperçu dans /dev/comptes.
  ['10-erreur', '/dev/erreur', true],
  ['11-catalogue', '/dev/catalogue', true, 5600],
  ['12-toasts', '/dev/catalogue', true, 800, 'Deux toasts à la suite'],
  ['13-confirmer', '/dev/catalogue', true, 800, 'Confirmer…'],
  ['14-feuille', '/dev/catalogue', true, 800, 'Feuille du bas…'],
  ['15-comptes', '/dev/comptes', true, 1500],
  ['16-sortie-attente', '/dev/comptes', true, 800, 'Se déconnecter'],
  ['17-suppression', '/dev/comptes', true, 800, 'Supprimer mon compte'],
  ['18-lien-autre-serveur', '/connexion?serveur=autre.exemple.dz&code=ABC123', 'http://localhost:8000'],
  ['19-serveur-injoignable', '/connexion?code=ABC123', 'http://localhost:9', 800, 'Se connecter avec le code'],
];

(async () => {
  const navigateur = await chromium.launch();
  const erreurs = [];
  for (const theme of ['clair', 'sombre']) {
    for (const [nom, route, connecte, hauteur = 800, toucher, role] of ECRANS) {
      const ctx = await navigateur.newContext({
        viewport: { width: 360, height: hauteur }, deviceScaleFactor: 2,
        colorScheme: theme === 'sombre' ? 'dark' : 'light', locale: 'fr-FR',
      });
      await ctx.addInitScript(([connecte, serveur, code, role]) => {
        localStorage.clear();
        if (role) localStorage.setItem('bftsim.dev.role', role);
        localStorage.setItem('bftsim.accueil', '1');
        if (typeof connecte === 'string') localStorage.setItem('bftsim.serveur', connecte);
        else if (connecte) {
          localStorage.setItem('bftsim.serveur', serveur);
          localStorage.setItem('bftsim.code', code);
          localStorage.setItem('bftsim.mode', 'code');
        }
      }, [connecte, SERVEUR, code, role]);
      const page = await ctx.newPage();
      page.on('console', (m) => { if (m.type() === 'error' && !route.startsWith('/dev/erreur')) erreurs.push(`${theme}/${nom} : ${m.text().slice(0, 200)}`); });
      page.on('pageerror', (e) => route.startsWith('/dev/erreur') || erreurs.push(`${theme}/${nom} : ${e.message.slice(0, 200)}`));
      await page.goto(BASE + route, { waitUntil: 'networkidle', timeout: 180000 });
      await page.waitForTimeout(2500);
      if (toucher) {
        // « @Libellé » : bouton sans texte, trouvé par son libellé d'accessibilité.
        if (toucher.startsWith('@')) await page.getByLabel(toucher.slice(1), { exact: true }).first().click();
        else await page.getByText(toucher, { exact: true }).click();
        await page.waitForTimeout(toucher.startsWith('Se connecter') ? 9500 : toucher.startsWith('@') ? 2500 : 900);
      }
      const fichier = path.join(sortie, `${nom}-${theme}.png`);
      await page.screenshot({ path: fichier, fullPage: true });
      console.log(`${fichier}  (url finale ${new URL(page.url()).pathname})`);
      await ctx.close();
    }
  }
  await navigateur.close();
  fs.writeFileSync(path.join(sortie, 'erreurs.txt'), erreurs.join('\n') + '\n');
  console.log(`${erreurs.length} erreur(s) console → erreurs.txt`);
})();
