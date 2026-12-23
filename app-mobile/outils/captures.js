// Captures web de chaque écran (tâche A09), 360 × 800, clair et sombre.
// Usage : node outils/captures.js <dossier> <code d'accès>   (lancé par outils/banc.sh)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [, , sortie, code] = process.argv;
const CODE = code;
const BASE = 'http://localhost:8081';
const SERVEUR = 'http://localhost:8000';
// CAPTURES_FILTRE=20- npm run captures -- essai : seulement les écrans dont le nom contient ce texte.
const FILTRE = process.env.CAPTURES_FILTRE || '';

// [fichier, route, connecté ?, hauteur (défaut 800), texte à toucher avant la capture, rôle forcé (dev)]
// connecté : true (code d'accès), false, ou une adresse de serveur déjà réglée sans session.
const ECRANS = [
  ['115-a-propos', '/a-propos', true, 1400],
  ['116-bassin-fin', '/bassin/F1-BASSIN-NORD', true, 1100, '#fin-de-page'],
  ['117-bassin-archiver', '/bassin/F1-BASSIN-NORD', true, 800, 'Fin du cycle : archiver ce bassin'],
  ['110-soleil-profil', '/profil', true, 1500, '#soleil'],
  ['111-police-200-journee', '/', true, 1600, '#police-200'],
  ['112-police-200-connexion', '/connexion', false, 1400, '#police-200'],
  ['113-police-200-bassin', '/bassin/F1-BASSIN-NORD', true, 2000, '#police-200'],
  ['114-police-200-historique', '/bassin/F1-BASSIN-NORD/historique', true, 1800, '#police-200'],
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
  // Étape 12 : recherche (CAPTURES_SUPABASE=1, faux Supabase ci-dessous). « google » : session Google imitée.
  ['70-projets', '/projets', true, 800, null, 'chercheur'],
  ['71-projets-vide', '/projets', true, 800, '#projets-vide', 'chercheur'],
  ['72-projet-nouveau', '/projet/nouveau', true, 800, '#projet-titre-court', 'chercheur'],
  ['73-projet', '/projet/11111111-1111-4111-8111-111111111111', true, 2000, null, 'chercheur'],
  ['74-projet-clore', '/projet/11111111-1111-4111-8111-111111111111', true, 800, '#projet-clore', 'chercheur'],
  ['75-donnees-ouvrir', '/donnees', true, 800, null, 'chercheur'],
  ['76-donnees', '/donnees', true, 2400, 'Ouvrir les données', 'chercheur'],
  ['77-donnees-o2', '/donnees', true, 2400, '#donnees-o2', 'chercheur'],
  ['78-partage', '/partage', 'google', 2600],
  ['79-partage-code', '/partage', true, 1400],
  // Étape 13 : simulations (vrai serveur de banc), stratégie, références, essais (faux Supabase).
  // Un nom qui finit par « -large » est pris en 1280 × 800 (X20, tablette et web).
  ['80-simulations-vide', '/simulations', true, 800, '#sim-vide', 'chercheur'],
  ['81-sim-nouvelle', '/simulation/nouvelle', true, 1500, '#sim-regler', 'chercheur'],
  ['82-sim-en-cours', '/simulation/nouvelle', true, 800, '#sim-lancer', 'chercheur'],
  ['83-sim-resultat', '/simulation/nouvelle', true, 2100, '#sim-resultat', 'chercheur'],
  ['84-simulations', '/simulations', true, 1300, null, 'chercheur'],
  ['85-comparer', '/simulations', true, 2600, '#sim-comparer', 'chercheur'],
  ['86-comparer-large', '/simulations', true, 1100, '#sim-comparer', 'chercheur'],
  ['87-strategie', '/strategie', true, 2300, '#strategie-postes', 'chercheur'],
  ['88-references', '/references', true, 2400, null, 'chercheur'],
  ['89-essai-nouveau', '/essai/nouveau?projet=' + '11111111-1111-4111-8111-111111111111', true, 1900, '#essai-remplir', 'chercheur'],
  ['90-essai', '/essai/eeeeeeee-0000-4000-8000-000000000001', true, 1700, '#essai-analyser', 'chercheur'],
  ['91-projet-essais', '/projet/11111111-1111-4111-8111-111111111111', true, 2400, null, 'chercheur'],
  // Étape 14 : calculatrices hors ligne et académie (rien du serveur).
  ['92-outils', '/outils', true, 1200],
  ['93-outil-nh3', '/outil/nh3', true, 900, '#outil-nh3'],
  ['94-outil-ration', '/outil/ration', true, 900, '#outil-ration'],
  ['95-outil-carbone', '/outil/carbone', true, 900, '#outil-carbone'],
  ['96-outil-sel', '/outil/sel', true, 900, '#outil-sel'],
  ['97-outil-mes', '/outil/mes', true, 900, '#outil-mes'],
  ['98-mission', '/academie/o2-matin', true, 900, '#mission-etape'],
  ['99-mission-retour', '/academie/o2-matin', true, 900, '#mission-retour'],
  ['100-mission-debrief', '/academie/o2-matin', true, 900, '#mission-debrief'],
  ['101-mission-quiz', '/academie/o2-matin', true, 900, '#mission-quiz'],
  ['102-outils-progression', '/academie/o2-matin', true, 1200, '#outils-progression'],
];

// Faux Supabase des captures de recherche (adresse réglée par banc.sh si CAPTURES_SUPABASE=1).
const SB = 'http://localhost:54399';
const P1 = '11111111-1111-4111-8111-111111111111';
const FAUX = {
  projets: [
    { id: P1, titre: 'Ratio C/N et croissance, hiver 2027', objet: 'Comparer la croissance des tilapias selon le ratio C/N tenu en hiver, dans des fermes du Sahel tunisien et de l’Est algérien.', code: '3F2A9C1B', cree_le: '2026-12-02T09:12:00Z', clos_le: null },
    { id: '22222222-2222-4222-8222-222222222222', titre: 'Probiotique et nitrites', objet: '', code: '7C0D4E2A', cree_le: '2026-10-11T14:30:00Z', clos_le: null },
    { id: '33333333-3333-4333-8333-333333333333', titre: 'Essai aération 2026', objet: 'Débit d’air et oxygène de fin de nuit.', code: 'A1B2C3D4', cree_le: '2026-03-01T08:00:00Z', clos_le: '2026-09-30T18:00:00Z' },
  ],
  fermes_du_projet: [
    { alias: 'F-3A2B', accorde: true, rejoint_le: '2026-12-03T10:00:00Z', decide_le: '2026-12-03T10:05:00Z' },
    { alias: 'F-91C0', accorde: true, rejoint_le: '2026-12-05T16:20:00Z', decide_le: '2026-12-06T07:40:00Z' },
    { alias: 'F-0E7D', accorde: false, rejoint_le: '2026-12-10T11:00:00Z', decide_le: null },
    { alias: 'F-B55A', accorde: false, rejoint_le: '2026-12-04T09:00:00Z', decide_le: '2026-12-15T19:30:00Z' },
  ],
  membres_du_projet: [
    { nom: 'Dr Amel K.', role: 'responsable', ajoute_le: '2026-12-02T09:12:00Z', moi: true },
    { nom: 'Youssef B.', role: 'chercheur', ajoute_le: '2026-12-04T13:00:00Z', moi: false },
  ],
  acces_du_projet: [
    { le: '2026-12-22T15:02:00Z', qui: 'Dr Amel K.', action: 'exporter', quoi: 'les mesures, tâches et fiches (CSV)', alias: 'F-3A2B' },
    { le: '2026-12-22T15:01:00Z', qui: 'Dr Amel K.', action: 'consulter', quoi: 'les mesures, tâches et fiches', alias: 'F-91C0' },
    { le: '2026-12-20T09:30:00Z', qui: 'Youssef B.', action: 'consulter', quoi: 'les mesures, tâches et fiches', alias: 'F-3A2B' },
  ],
  mes_participations: [
    { projet_id: P1, titre: 'Ratio C/N et croissance, hiver 2027', objet: 'Comparer la croissance des tilapias selon le ratio C/N tenu en hiver.', responsable: 'Dr Amel K.', ferme_id: 'f1', ferme: 'Ferme Salah', accorde: true, rejoint_le: '2026-12-03T10:00:00Z', decide_le: '2026-12-03T10:05:00Z', clos: false },
    { projet_id: '22222222-2222-4222-8222-222222222222', titre: 'Probiotique et nitrites', objet: '', responsable: 'Pr Karim H.', ferme_id: 'f1', ferme: 'Ferme Salah', accorde: false, rejoint_le: '2026-12-20T08:00:00Z', decide_le: null, clos: false },
  ],
  essais: [
    { id: 'eeeeeeee-0000-4000-8000-000000000001', projet_id: P1, titre: 'Probiotique dans l’eau, lot de mars', traitement: 'Bacillus 2 g/m³ chaque semaine, dès le jour 0', variable: 'o2',
      temoins: ['F-3A2B/B1', 'F-91C0/B1'], traites: ['F-3A2B/B2', 'F-91C0/B2'], j_debut: 0, j_fin: 30, mesures_prevues: 'O₂ matin et soir, TAN deux fois par semaine', cree_le: '2026-12-21T10:00:00Z' },
  ],
  journal_acces_donnees: [
    { id: 3, projet_titre: 'Ratio C/N et croissance, hiver 2027', qui: 'Dr Amel K.', action: 'exporter', quoi: 'les mesures, tâches et fiches (CSV)', le: '2026-12-22T15:02:00Z' },
    { id: 2, projet_titre: 'Ratio C/N et croissance, hiver 2027', qui: 'Youssef B.', action: 'consulter', quoi: 'les mesures, tâches et fiches', le: '2026-12-20T09:30:00Z' },
  ],
};
const ANALYSE = {
  variable: 'o2', j_debut: 0, j_fin: 30,
  bassins: { 'F-3A2B/B1': 5.62, 'F-91C0/B1': 5.31, 'F-3A2B/B2': 6.08, 'F-91C0/B2': 6.21 },
  temoin: { n: 2, moyenne: 5.465, ecart_type: 0.219 }, traite: { n: 2, moyenne: 6.145, ecart_type: 0.092 },
  difference: 0.68, difference_pct: 12.44, ic95: [0.07, 1.29], p: 0.041, ddl: 1.35,
};
async function fauxSupabase(ctx, code, surcharge = {}) {
  const donnees = { ...FAUX, ...surcharge };
  await ctx.route(SB + '/**', (r) => {
    const u = new URL(r.request().url());
    const nom = u.pathname.split('/').pop();
    const objet = (r.request().headers()['accept'] || '').includes('vnd.pgrst.object');
    if (u.pathname.startsWith('/auth/')) return r.fulfill({ status: 401, json: { message: 'pas de session (banc)' } });
    if (nom === 'profils') return r.fulfill({ json: objet ? { id: 'u1', nom: 'Salah B.', role: 'eleveur', telephone: null, avatar_chemin: null } : [] });
    if (nom === 'fermes') return r.fulfill({ json: objet ? { id: 'f1', nom: 'Ferme Salah', lat: null, lng: null, adresse: null, photo_chemin: null } : [] });
    if (nom in donnees) return r.fulfill({ json: objet ? (Array.isArray(donnees[nom]) ? donnees[nom][0] ?? null : donnees[nom]) : donnees[nom] });
    return r.fulfill({ json: objet ? null : [] });
  });
  // Le serveur d'essai (BFTSIM_RECHERCHE_ESSAI=1) reconnaît le code d'accès, pas un jeton Google.
  await ctx.route(SERVEUR + '/api/**', async (r) => {
    const headers = { ...r.request().headers(), authorization: 'Bearer ' + code };
    // Analyse d'essai : les bassins de l'essai factice sont des copies (ci-dessous) que le serveur
    // ne connaît pas ; réponse figée au format du serveur (le calcul est testé par pytest).
    if (r.request().url().includes('/api/recherche/essais/analyse')) return r.fulfill({ json: ANALYSE });
    if (!r.request().url().includes('/api/recherche/donnees?')) return r.continue({ headers });
    // La ferme d'exemple n'a qu'un bassin mesuré : pour la comparaison (X07), deux fermes de plus,
    // copies décalées du bassin réel (données de banc, jamais montrées hors captures).
    const rep = await r.fetch({ headers });
    const d = await rep.json();
    const modele = d.fermes.flatMap((f) => f.bassins).find((b) => b.jours.some((j) => Object.keys(j.mesures).length));
    if (modele) {
      const copie = (alias, k) => ({ ...modele, alias, jours: modele.jours.map((j) => ({ ...j, mesures: Object.fromEntries(Object.entries(j.mesures).map(([n, v]) => [n, Math.round(v * k * 100) / 100])) })) });
      d.fermes.push({ alias: 'F-91C0', bassins: [copie('F-91C0/B1', 0.92), copie('F-91C0/B2', 1.06)] });
    }
    return r.fulfill({ response: rep, json: d });
  });
}

const attendre = (page, ms) => page.waitForTimeout(ms);
async function remplir(page, champs) {
  for (const [k, v] of Object.entries(champs)) await page.getByTestId(`outil-${k}`).fill(v);
  await attendre(page, 400);
}
// Joue la mission en prenant à chaque étape le premier choix non retenu par le pilote quand il existe.
async function jouerMission(page) {
  await page.getByTestId('mission-commencer').click(); await attendre(page, 300);
  for (let i = 0; i < 6; i++) {
    const choix = page.locator('[data-testid^="mission-choix-"]');
    if (!(await choix.count())) break;
    await choix.nth(i % 2 === 0 ? 1 : 0).click(); await attendre(page, 250);
    await page.getByTestId('mission-suite').click(); await attendre(page, 300);
  }
  await attendre(page, 400);
}
async function saisir(page) {
  await page.locator('[data-testid^="mesure-"]').first().fill('6');
  await page.getByTestId('jour-enregistrer').click();
  await attendre(page, 2500);
}
// « #nom » : scénario joué avant la capture (coupure réseau, refus du serveur…).
let historiqueRempli = false;
/** P03 : police système à 200 % (Android, « Taille de police » au maximum). En web, RN fixe les tailles
 * en px : on double chaque taille et interligne calculés, ce que fait le téléphone avec fontScale = 2. */
async function police200(page) {
  await page.evaluate(() => {
    for (const el of document.querySelectorAll('div[dir], span, input, textarea')) {
      const st = getComputedStyle(el);
      if (el.closest('[role="tablist"]')) continue; // barre d'onglets : allowFontScaling false
      if (!el.childNodes.length || ![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
      el.style.fontSize = `${parseFloat(st.fontSize) * 2}px`;
      if (st.lineHeight !== 'normal') el.style.lineHeight = `${parseFloat(st.lineHeight) * 2}px`;
    }
  });
  await page.waitForTimeout(500);
}

const SCENARIOS = {
  // Bas d'un écran long (carte de recalage, archivage) : défile jusqu'au dernier élément.
  'fin-de-page': async (page) => {
    await page.getByText('Fin du cycle : archiver ce bassin', { exact: true }).scrollIntoViewIfNeeded();
    await page.waitForTimeout(600);
  },
  'police-200': police200,
  soleil: async (page) => { await page.getByText('Mode plein soleil', { exact: true }).click(); await page.waitForTimeout(600); await page.evaluate(() => window.scrollTo(0, 0)); },
  'projets-vide': async (page, ctx) => { await ctx.unrouteAll(); await fauxSupabase(ctx, CODE, { projets: [] }); await page.reload({ waitUntil: 'networkidle' }); await attendre(page, 2500); },
  'projet-titre-court': async (page) => { await page.getByTestId('projet-titre').fill('Ab'); await page.getByTestId('projet-creer').click(); await attendre(page, 500); },
  'projet-clore': async (page) => { await page.getByTestId('projet-clore').click(); await attendre(page, 600); },
  'donnees-o2': async (page) => { await page.getByText('Ouvrir les données', { exact: true }).click(); await attendre(page, 3000); await page.locator('[data-testid^="donnees-variable-o2"]').first().click(); await attendre(page, 800); },
  // Étape 13.
  'sim-vide': async (page) => {
    await page.route(SERVEUR + '/api/recherche/simulations', (r) => r.request().method() === 'GET' ? r.fulfill({ json: [] }) : r.continue());
    await page.reload({ waitUntil: 'networkidle' }); await attendre(page, 2000);
  },
  // Cycle de référence ramené à 60 j (calcul de quelques secondes), 29 °C.
  'sim-regler': async (page) => {
    await page.getByTestId('scenario-operateur-1').click(); await attendre(page, 300);
    for (let i = 0; i < 12; i++) await page.getByTestId('reglage-duration-moins').click();
    for (let i = 0; i < 2; i++) await page.getByTestId('reglage-t_c-plus').click();
    await attendre(page, 300);
  },
  // Variante plus dense (× 1,5) : la comparaison montre de vrais écarts.
  'sim-lancer': async (page) => {
    await SCENARIOS['sim-regler'](page);
    for (let i = 0; i < 5; i++) await page.getByTestId('reglage-densite-plus').click();
    await page.getByTestId('simulation-lancer').click(); await attendre(page, 1200);
  },
  'sim-resultat': async (page) => {
    await SCENARIOS['sim-regler'](page); await page.getByTestId('simulation-lancer').click();
    await page.getByTestId('simulation-export').waitFor({ timeout: 90000 });
    await page.getByTestId('serie-o2_min').click().catch(() => {});
    await attendre(page, 800);
  },
  'sim-comparer': async (page) => {
    await page.getByTestId('simulations-comparer').click(); await attendre(page, 300);
    const choix = page.locator('[data-testid^="simulations-choix-"]');
    await choix.nth(0).click(); await choix.nth(1).click();
    await page.getByTestId('simulations-voir-comparaison').click();
    await attendre(page, 3500);
  },
  'strategie-postes': async (page) => { await page.locator('[data-testid^="strategie-postes-"]').first().click(); await attendre(page, 500); },
  'essai-remplir': async (page) => {
    await page.getByTestId('essai-titre').fill('Probiotique dans l’eau, lot de mars');
    await page.getByTestId('essai-ouvrir').click(); await attendre(page, 3500);
    await page.getByTestId('essai-temoin-F-91C0/B1').click().catch(() => {});
    await page.getByTestId('essai-traite-F-91C0/B2').click().catch(() => {});
    await page.getByTestId('essai-fin').fill('30');
    await attendre(page, 400);
  },
  'outil-nh3': async (page) => { await remplir(page, { tan: '2', ph: '8,2', temp: '30' }); },
  'outil-ration': async (page) => { await remplir(page, { nombre: '2000', poids: '120' }); await page.getByTestId('outil-repas-4').click(); await attendre(page, 300); },
  'outil-carbone': async (page) => { await remplir(page, { aliment: '6', o2: '4,5' }); },
  'outil-sel': async (page) => { await remplir(page, { volume: '30', no2: '3' }); },
  'outil-mes': async (page) => { await remplir(page, { volume: '30', mes: '800', imhoff: '55' }); },
  'mission-etape': async (page) => { await page.getByTestId('mission-commencer').click(); await attendre(page, 400); },
  'mission-retour': async (page) => {
    await page.getByTestId('mission-commencer').click(); await attendre(page, 300);
    await page.getByTestId('mission-choix-nourrir').click(); await attendre(page, 400);
  },
  'mission-debrief': async (page) => { await jouerMission(page); },
  'mission-quiz': async (page) => {
    await jouerMission(page);
    await page.getByTestId('mission-quiz').click(); await attendre(page, 300);
    for (let i = 0; i < 5; i++) await page.getByTestId(`quiz-${i}-${i % 2}`).click();
    await page.getByTestId('quiz-valider').click(); await attendre(page, 500);
  },
  'outils-progression': async (page) => {
    await SCENARIOS['mission-quiz'](page);
    await page.getByTestId('quiz-fin').click(); await attendre(page, 800);
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.getByTestId('academie-badges').scrollIntoViewIfNeeded(); await attendre(page, 300);
  },
  'essai-analyser': async (page) => { await page.getByTestId('essai-analyser').click(); await attendre(page, 1500); },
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
  // P01 : CAPTURES_AXE=1 passe axe-core (règles WCAG A et AA) sur chaque écran capturé, thème clair.
  const AXE = process.env.CAPTURES_AXE === '1' ? fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8') : null;
  const audit = [];
  for (const theme of ['clair', 'sombre']) {
    for (const [nom, route, connecte, hauteur = 800, toucher, role] of ECRANS.filter(([n]) => FILTRE.split(',').some((f) => n.includes(f)))) {
      const ctx = await navigateur.newContext({
        viewport: { width: nom.endsWith('-large') ? 1280 : 360, height: hauteur }, deviceScaleFactor: nom.endsWith('-large') ? 1 : 2,
        colorScheme: theme === 'sombre' ? 'dark' : 'light', locale: 'fr-FR',
      });
      await ctx.addInitScript(([connecte, serveur, code, role, police200]) => {
        // Une seule fois par onglet : un rechargement garde le cache et le journal (scénarios hors ligne).
        if (sessionStorage.getItem('banc')) return;
        sessionStorage.setItem('banc', '1');
        localStorage.clear();
        if (role) localStorage.setItem('bftsim.dev.role', role);
        if (police200) localStorage.setItem('bftsim.dev.police', '2');
        localStorage.setItem('bftsim.accueil', '1');
        if (connecte === 'google') {
          localStorage.setItem('bftsim.serveur', serveur);
          localStorage.setItem('bftsim.mode', 'google');
        } else if (typeof connecte === 'string') localStorage.setItem('bftsim.serveur', connecte);
        else if (connecte) {
          localStorage.setItem('bftsim.serveur', serveur);
          localStorage.setItem('bftsim.code', code);
          localStorage.setItem('bftsim.mode', 'code');
        }
      }, [connecte, SERVEUR, code, role, toucher === '#police-200']);
      if (process.env.CAPTURES_SUPABASE === '1') await fauxSupabase(ctx, code);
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
      if (AXE && theme === 'clair') {
        await page.addScriptTag({ content: AXE });
        const r = await page.evaluate(async () => {
          const res = await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa'] } });
          return res.violations.map((v) => `${v.id} (${v.impact}) ×${v.nodes.length} : ${v.help} — ${v.nodes.slice(0, 3).map((n) => n.target.join(' ')).join(' | ')}`);
        });
        audit.push(`## ${nom} (${route})`, ...(r.length ? r.map((x) => `- ${x}`) : ['- aucune violation']), '');
      }
      console.log(`${fichier}  (url finale ${new URL(page.url()).pathname})`);
      await ctx.close();
    }
  }
  await navigateur.close();
  if (AXE) fs.writeFileSync(path.join(sortie, 'axe.md'), `# Audit axe-core (WCAG A/AA, version web)\n\n${audit.join('\n')}\n`);
  fs.writeFileSync(path.join(sortie, 'erreurs.txt'), erreurs.join('\n') + '\n');
  console.log(`${erreurs.length} erreur(s) console → erreurs.txt`);
})();
