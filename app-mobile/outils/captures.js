// Captures web de chaque écran (tâche A09), 360 × 800, clair et sombre.
// Usage : node outils/captures.js <dossier> <code d'accès>   (lancé par outils/banc.sh)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [, , sortie, code] = process.argv;
const BASE = 'http://localhost:8081';
const SERVEUR = 'http://localhost:8000';
// CAPTURES_FILTRE=20- npm run captures -- essai : seulement les écrans dont le nom contient ce texte.
const FILTRE = process.env.CAPTURES_FILTRE || '';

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
  ['05b-bassin-plan', '/bassin/F1-BASSIN-NORD', true, 1400, 'Plan'],
  ['05c-bassin-courbes', '/bassin/F1-BASSIN-NORD', true, 800, 'Courbes'],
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
  // Étape 5 (hors ligne) : scénarios, voir SCENARIOS plus bas.
  ['20-hors-ligne-saisie', '/bassin/F1-BASSIN-NORD', true, 800, '#hors-ligne'],
  ['21-retour-reseau', '/bassin/F1-BASSIN-NORD', true, 800, '#retour-reseau'],
  ['22-refus', '/bassin/F1-BASSIN-NORD?j=40', true, 800, '#refus'],
  ['23-refus-bassins', '/bassin/F1-BASSIN-NORD?j=40', true, 800, '#refus-puis-liste'],
  ['24-cache-sans-serveur', '/bassins', true, 800, '#cache'],
  // Étape 6 (Ma journée).
  ['25-journee-complete', '/', true, 2600],
  ['26-journee-fait', '/', true, 2600, '#cocher'],
  ['27-journee-soir', '/journee?heure=18', true],
  ['28-journee-vide', '/journee?apercu=vide', true],
  ['29-journee-erreur', '/journee?apercu=erreur', true],
  ['30-journee-hors-ligne', '/', true, 800, '#cache-vieux'],
  ['31-journee-urgence', '/bassin/F1-BASSIN-NORD', true, 800, '#urgence-o2'],
  // Étape 7 (bassins et plan).
  ['32-bassins-badge', '/bassins', true],
  ['34-bassins-vide', '/bassins', true, 800, '#sans-bassin'],
  ['35-nouveau-etape-1', '/nouveau', true],
  ['36-nouveau-faute', '/nouveau', true, 800, '#faute-locale'],
  ['37-nouveau-brouillon', '/nouveau', true, 800, '#brouillon'],
  ['38-nouveau-refus-422', '/nouveau', true, 800, '#refus-422'],
  ['39-detail-calage', '/bassin/F1-BASSIN-NORD', true, 800, '#calage-detail'],
  ['40-mesures-groupes', '/bassin/F1-BASSIN-NORD', true, 2600],
  ['41-alerte-seuil', '/bassin/F1-BASSIN-NORD', true, 800, '#alerte-seuil'],
  ['42-relancer-confirmer', '/bassin/F1-BASSIN-NORD', true, 800, '#relancer'],
  ['43-relancer-annule', '/bassin/F1-BASSIN-NORD', true, 800, '#relancer-annule'],
  ['44-plan-tableau', '/bassin/F1-BASSIN-NORD', true, 800, '#plan-tableau'],
  ['45-resultat', '/bassin/F1-BASSIN-NORD/resultat', true, 1500],
  ['46-courbes-point', '/bassin/F1-BASSIN-NORD', true, 1000, '#courbes-o2'],
  ['47-courbes-7j', '/bassin/F1-BASSIN-NORD', true, 1000, '#courbes-7j'],
  // Étape 9 : réponses aux tâches, bilan du soir, historique.
  ['48-tache-feuille', '/', true, 800, '#tache-feuille'],
  ['49-tache-annuler-motif', '/', true, 800, '#tache-motif'],
  ['50-taches-suites', '/', true, 1600, '#taches-suites'],
  ['51-bilan', '/bassin/F1-BASSIN-NORD/bilan', true, 1100, '#bilan-rempli'],
  ['52-bilan-deja', '/bassin/F1-BASSIN-NORD/bilan', true, 800, '#bilan-envoye'],
  ['53-historique', '/bassin/F1-BASSIN-NORD/historique', true, 1400, '#historique'],
  ['54-bassin-jour-boutons', '/bassin/F1-BASSIN-NORD', true, 2200],
  // Étape 10 : alertes et rappels.
  ['55-rappels', '/rappels', true, 2000],
  ['56-rappels-repas-coupes', '/rappels', true, 2000, '#rappels-coupes'],
  ['57-plus-tard-rappel', '/', true, 800, '#plus-tard'],
  ['58-chute-floc', '/bassin/F1-BASSIN-NORD?j=24', true, 800, '#chute-floc'],
  ['59-profil-rappels', '/profil', true],
  // Étape 11 : synchro (F09–F12).
  ['60-journee-locale', '/', true, 800, '#journee-locale'],
  ['61-bandeau-voir', '/bassin/F1-BASSIN-NORD', true, 800, '#attente-bandeau'],
  ['62-donnees-attente', '/bassin/F1-BASSIN-NORD', true, 800, '#attente-ecran'],
  ['63-donnees-attente-vide', '/attente', true],
];

const attendre = (page, ms) => page.waitForTimeout(ms);
async function saisir(page) {
  await page.locator('[data-testid^="mesure-"]').first().fill('6');
  await page.getByTestId('jour-enregistrer').click();
  await attendre(page, 2500);
}
// « #nom » : scénario joué avant la capture (coupure réseau, refus du serveur…).
let historiqueRempli = false;
const SCENARIOS = {
  // Mode avion : la saisie entre au journal, le bandeau compte 1 saisie en attente.
  'hors-ligne': async (page, ctx) => { await ctx.setOffline(true); await saisir(page); },
  // Puis le réseau revient : envoi tout seul, plus rien en attente.
  'retour-reseau': async (page, ctx) => { await ctx.setOffline(true); await saisir(page); await ctx.setOffline(false); await attendre(page, 5000); },
  // Jour futur : le serveur refuse (422), le refus reste dans le bandeau avec ses deux actions.
  'refus': async (page) => { await saisir(page); },
  'refus-puis-liste': async (page) => { await saisir(page); await page.goto(BASE + '/bassins', { waitUntil: 'networkidle' }); await attendre(page, 2500); },
  // Cache plus vieux que staleTime (30 s) : le téléphone essaie le serveur, échoue, montre ce qu'il garde.
  'cache-vieux': async (page) => {
    await attendre(page, 32000);
    await page.route('http://localhost:8000/**', (r) => r.abort());
    await page.reload({ waitUntil: 'networkidle' });
    await attendre(page, 7000);
  },
  'calage': async (page) => { await page.locator('[data-testid^="calage-"]').first().click(); await attendre(page, 800); },
  // Ferme sans bassin : la liste renvoie [] (réponse simulée).
  'sans-bassin': async (page) => {
    await page.route(SERVEUR + '/api/bassins', (r) => r.request().method() === 'GET' ? r.fulfill({ json: [] }) : r.continue());
    await page.reload({ waitUntil: 'networkidle' });
    await attendre(page, 2500);
  },
  'calage-detail': async (page) => { await page.getByTestId('detail-calage').click(); await attendre(page, 800); },
  // I07, I08 : valeurs tapées, pas encore envoyées : NH₃ libre calculé et carte d'urgence.
  'alerte-seuil': async (page) => {
    for (const [cle, v] of [['temp', '30'], ['o2', '2,5'], ['ph', '8,2'], ['tan', '2,5']]) {
      const champ = page.getByTestId('mesure-' + cle);
      if (await champ.count()) await champ.fill(v);
    }
    await attendre(page, 400);
    await page.getByTestId('jour-alerte-seuil').scrollIntoViewIfNeeded();
    await attendre(page, 400);
  },
  // Plan en échec (réponse simulée) : « Relancer le calcul » demande confirmation.
  'relancer': async (page) => {
    await page.route(SERVEUR + '/api/bassins/F1-BASSIN-NORD', async (r) => {
      if (r.request().method() !== 'GET') return r.continue();
      const rep = await r.fetch();
      const b = await rep.json();
      b.plan = { id: b.plan?.id ?? 1, statut: 'echec', message: 'Le calcul du plan a échoué (essai simulé).' };
      await r.fulfill({ response: rep, json: b });
    });
    // Cache persistant vidé : sinon la relecture (moins de 30 s) ne repasse pas par le serveur.
    await page.evaluate(() => localStorage.removeItem('bftsim.requetes'));
    await page.reload({ waitUntil: 'networkidle' });
    await attendre(page, 2500);
    await page.getByTestId('plan-relancer').click();
    await attendre(page, 600);
  },
  // J03–J07 : la feuille « Autres actions » d'un repas (pourquoi, quantité réelle, plus tard, annuler).
  'tache-feuille': async (page) => {
    await page.locator('[data-testid^="actions-"][data-testid*="-repas-"]').first().click();
    await attendre(page, 800);
  },
  'tache-motif': async (page) => {
    await SCENARIOS['tache-feuille'](page);
    await page.getByTestId('feuille-annuler').click();
    await page.getByTestId('motif-Panne').click();
    await attendre(page, 400);
  },
  // Fait avec une quantité réelle, un repas annulé (panne), un apport reporté : chaque carte montre sa suite.
  'taches-suites': async (page) => {
    const N = 'F1-BASSIN-NORD';
    await page.getByTestId(`actions-${N}-repas-08:00`).click();
    await attendre(page, 600);
    await page.getByTestId('feuille-quantite').fill('1,5');
    await page.getByTestId('feuille-fait').click();
    await attendre(page, 1200);
    await page.getByTestId(`actions-${N}-repas-12:30`).click();
    await attendre(page, 600);
    await page.getByTestId('feuille-annuler').click();
    await page.getByTestId('motif-Panne').click();
    await page.getByTestId('feuille-annuler-confirmer').click();
    await attendre(page, 1200);
    await page.getByTestId(`actions-${N}-repas-17:00`).click();
    await attendre(page, 600);
    await page.getByTestId('feuille-plus-tard-1h').click();
    await attendre(page, 3500);
  },
  'bilan-rempli': async (page) => {
    await page.getByTestId('bilan-morts').fill('2');
    await page.getByTestId('bilan-comportement-Calmes').click();
    await page.getByTestId('bilan-comportement-Mangent peu').click();
    await page.getByTestId('bilan-eau-Marron').click();
    await page.getByTestId('bilan-note').fill('Mousse en surface le soir.');
    await attendre(page, 500);
  },
  // L05 : envoyé (POST /api/journal), puis l'écran rouvert dit qu'un bilan est déjà noté.
  'bilan-envoye': async (page) => {
    await SCENARIOS['bilan-rempli'](page);
    await page.getByTestId('bilan-envoyer').click();
    await attendre(page, 2500);
    await page.goto(BASE + '/bassin/F1-BASSIN-NORD/bilan', { waitUntil: 'networkidle' });
    await attendre(page, 2000);
  },
  // J08 : après des réponses aux tâches et un bilan, l'historique du bassin (serveur + téléphone).
  'historique': async (page) => {
    // Le serveur garde les entrées entre le passage clair et le passage sombre : une seule série d'actions.
    if (historiqueRempli) return;
    historiqueRempli = true;
    await page.goto(BASE + '/', { waitUntil: 'networkidle' });
    await attendre(page, 2500);
    await SCENARIOS['taches-suites'](page);
    await page.goto(BASE + '/bassin/F1-BASSIN-NORD/bilan', { waitUntil: 'networkidle' });
    await attendre(page, 2000);
    await SCENARIOS['bilan-rempli'](page);
    await page.getByTestId('bilan-envoyer').click();
    await attendre(page, 2500);
    await page.goto(BASE + '/bassin/F1-BASSIN-NORD/historique', { waitUntil: 'networkidle' });
    await attendre(page, 3000);
  },
  // I09 : « Annuler » ne lance aucun calcul (aucun POST …/plan).
  'relancer-annule': async (page) => {
    let lances = 0;
    page.on('request', (r) => { if (r.method() === 'POST' && r.url().endsWith('/plan')) lances++; });
    await SCENARIOS.relancer(page);
    await page.getByTestId('relancer-annuler').click();
    await attendre(page, 1500);
    if (lances) throw new Error(`Annuler a lancé ${lances} calcul(s)`);
    console.log('relancer-annule : aucun POST /plan');
  },
  'plan-tableau': async (page) => {
    await page.getByText('Plan', { exact: true }).click();
    await attendre(page, 1500);
    await page.getByTestId('plan-semaine-en-cours').scrollIntoViewIfNeeded();
    await attendre(page, 400);
  },
  // I10 : toucher le dernier point d'O₂ affiche sa valeur.
  'courbes-o2': async (page) => {
    await page.getByText('Courbes', { exact: true }).click();
    await attendre(page, 1200);
    await page.getByText('O₂', { exact: true }).click();
    await attendre(page, 800);
    const cibles = page.locator('[data-testid^="courbe-point-"]');
    if (await cibles.count()) await cibles.last().click();
    await attendre(page, 500);
  },
  'courbes-7j': async (page) => {
    await SCENARIOS['courbes-o2'](page);
    await page.getByTestId('courbes-periode-7').click();
    await attendre(page, 600);
  },
  'faute-locale': async (page) => {
    await page.getByTestId('fiche-nom').fill('');
    await page.getByTestId('fiche-volume_m3').fill('0');
    await page.getByTestId('nouveau-suivant').click();
    await attendre(page, 500);
  },
  // Quitter puis revenir : le brouillon est repris à la même étape.
  'brouillon': async (page) => {
    await page.getByTestId('fiche-nom').fill('Bassin Est');
    await page.getByTestId('nouveau-suivant').click();
    await page.getByTestId('fiche-n_poissons').fill('1500');
    await attendre(page, 500);
    await page.goto(BASE + '/bassins', { waitUntil: 'networkidle' });
    await attendre(page, 1500);
    await page.goto(BASE + '/nouveau', { waitUntil: 'networkidle' });
    await attendre(page, 2500);
  },
  // Refus 422 simulé du serveur : la faute va sous son champ, à la bonne étape.
  'refus-422': async (page) => {
    const detail = 'Nombre de poissons mis en charge = 5600 poissons : hors de [10 ; 5000]';
    await page.route(SERVEUR + '/api/bassins', (r) => r.request().method() === 'POST' ? r.fulfill({ status: 422, json: { detail } }) : r.continue());
    await page.getByTestId('fiche-nom').fill('Bassin Est');
    for (let i = 0; i < 12 && (await page.getByTestId('nouveau-suivant').count()); i++) {
      await page.getByTestId('nouveau-suivant').click();
      await attendre(page, 300);
    }
    await page.getByTestId('nouveau-creer').click();
    await attendre(page, 1500);
  },
  // Ma journée : cocher le premier repas, la progression bouge tout de suite.
  'cocher': async (page) => { await page.locator('[data-testid^="fait-"]').first().click(); await attendre(page, 800); },
  // Oxygène bas saisi au bassin Nord : l'urgence passe en tête de Ma journée.
  'urgence-o2': async (page) => {
    await page.getByTestId('mesure-o2').fill('2');
    await page.getByTestId('jour-enregistrer').click();
    await attendre(page, 2500);
    await page.goto(BASE + '/', { waitUntil: 'networkidle' });
    await attendre(page, 3000);
  },
  // Serveur injoignable après une première visite : la liste vient du cache gardé (F02).
  // K07 : couper les rappels des repas : toast, et l'aperçu du jour n'en montre plus.
  'rappels-coupes': async (page) => {
    await page.getByTestId('rappels-type-repas').getByRole('switch').first().click();
    await attendre(page, 500);
  },
  // J04 : « Plus tard » → le toast dit l'heure du rappel.
  'plus-tard': async (page) => {
    await page.locator('[data-testid^="actions-"][data-testid*="-repas-"]').last().click();
    await attendre(page, 600);
    await page.getByTestId('feuille-plus-tard-1h').click();
    await attendre(page, 700);
  },
  // K10 : Imhoff 32 mL/L il y a 3 jours, 9 aujourd'hui (pas encore envoyé) → carte « Floc ».
  'chute-floc': async (page) => {
    await page.getByTestId('mesure-imhoff').fill('9');
    await attendre(page, 400);
    await page.getByTestId('jour-chute-floc').scrollIntoViewIfNeeded();
    await attendre(page, 400);
  },
  // F10 : le plan est gardé, la journée d'aujourd'hui n'est pas en cache, plus de réseau :
  // la journée est construite sur le téléphone depuis le plan.
  'journee-locale': async (page) => {
    await attendre(page, 2000); // plan gardé + cache écrit
    await page.evaluate(() => {
      const cle = 'bftsim.requetes';
      const c = JSON.parse(localStorage.getItem(cle) ?? '{}');
      if (c.clientState) c.clientState.queries = c.clientState.queries.filter((q) => !JSON.stringify(q.queryKey).includes('/aujourdhui'));
      localStorage.setItem(cle, JSON.stringify(c));
    });
    await page.route('http://localhost:8000/**', (r) => r.abort());
    await page.reload({ waitUntil: 'networkidle' });
    await attendre(page, 7000);
  },
  // F12 : hors ligne, une mesure et deux tâches attendent ; le bandeau propose « Voir ».
  'attente-bandeau': async (page, ctx) => {
    await ctx.setOffline(true);
    await saisir(page);
    await page.locator('[data-testid^="tache-"]').first().click().catch(() => {});
    await attendre(page, 800);
  },
  'attente-ecran': async (page, ctx) => {
    await SCENARIOS['attente-bandeau'](page, ctx);
    await page.getByTestId('journal-details').click();
    await attendre(page, 1200);
  },
  'cache': async (page) => {
    await attendre(page, 1500); // laisse le cache s'écrire (AsyncStorage, 1 s)
    await page.route('http://localhost:8000/**', (r) => r.abort());
    await page.reload({ waitUntil: 'networkidle' });
    await attendre(page, 7000);
  },
};

(async () => {
  const navigateur = await chromium.launch();
  const erreurs = [];
  for (const theme of ['clair', 'sombre']) {
    for (const [nom, route, connecte, hauteur = 800, toucher, role] of ECRANS.filter(([n]) => FILTRE.split(',').some((f) => n.includes(f)))) {
      const ctx = await navigateur.newContext({
        viewport: { width: 360, height: hauteur }, deviceScaleFactor: 2,
        colorScheme: theme === 'sombre' ? 'dark' : 'light', locale: 'fr-FR',
      });
      await ctx.addInitScript(([connecte, serveur, code, role]) => {
        // Une seule fois par onglet : un rechargement garde le cache et le journal (scénarios hors ligne).
        if (sessionStorage.getItem('banc')) return;
        sessionStorage.setItem('banc', '1');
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
        if (toucher.startsWith('#')) await SCENARIOS[toucher.slice(1)](page, ctx);
        else if (toucher.startsWith('@')) await page.getByLabel(toucher.slice(1), { exact: true }).first().click();
        else await page.getByText(toucher, { exact: true }).click();
        await page.waitForTimeout(toucher.startsWith('Se connecter') ? 9500 : toucher.startsWith('@') ? 2500 : toucher.startsWith('#') ? 300 : 900);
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
