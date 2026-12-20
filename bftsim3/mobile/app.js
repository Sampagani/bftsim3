/* BFTSim — app mobile de l'éleveur (PWA, sans dépendance).
 * Écrans : connexion (code d'accès) → bassins → nouveau bassin (fiche) → bassin
 * (Aujourd'hui / Plan / Courbes). Les saisies faites hors réseau attendent dans une file
 * locale et partent dès que le réseau revient. */
"use strict";

const $ = (s) => document.querySelector(s);
const vue = $("#vue");
const CLE_CODE = "bftsim.code";
const CLE_FILE = "bftsim.file";

// ------------------------------------------------------------------ outils
function esc(x) {
  return String(x ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
function nombre(x, nd = 1) {
  if (x === null || x === undefined || Number.isNaN(Number(x))) return "—";
  return Number(x).toLocaleString("fr-FR", { maximumFractionDigits: nd, minimumFractionDigits: 0 });
}
function dateFr(iso) {
  return new Date(iso + "T12:00:00").toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" });
}
function titre(t, retour) {
  $("#titre").textContent = t;
  const b = $("#retour");
  b.hidden = !retour;
  b.onclick = retour ? () => (location.hash = retour) : null;
}
function code() { return localStorage.getItem(CLE_CODE) || ""; }

class ErreurApi extends Error {
  constructor(statut, message) { super(message); this.statut = statut; }
}

async function api(chemin, options = {}) {
  const r = await fetch("/api" + chemin, {
    ...options,
    headers: { "Content-Type": "application/json", Authorization: "Bearer " + code(), ...(options.headers || {}) },
  });
  let corps = null;
  try { corps = await r.json(); } catch (_) { /* corps vide */ }
  if (!r.ok) {
    if (r.status === 401) { localStorage.removeItem(CLE_CODE); location.hash = "#/connexion"; }
    throw new ErreurApi(r.status, (corps && corps.detail) ? (typeof corps.detail === "string" ? corps.detail : JSON.stringify(corps.detail)) : "erreur " + r.status);
  }
  return corps;
}

function erreur(e) {
  const horsLigne = !(e instanceof ErreurApi);
  vue.insertAdjacentHTML("afterbegin", `<div class="carte ${horsLigne ? "attention" : "alerte"}">${horsLigne ? "Pas de réseau : affichage des dernières données connues si elles existent." : esc(e.message)}</div>`);
}

// ------------------------------------------------------------------ file hors ligne
function file() { try { return JSON.parse(localStorage.getItem(CLE_FILE) || "[]"); } catch (_) { return []; } }
function ecrireFile(f) { localStorage.setItem(CLE_FILE, JSON.stringify(f)); afficherFile(); }
function afficherFile() {
  const n = file().length;
  const b = $("#attente");
  b.hidden = n === 0;
  b.textContent = n ? `${n} saisie(s) en attente d'envoi : elles partiront dès que le réseau revient.` : "";
}
async function viderFile() {
  let f = file();
  while (f.length) {
    const s = f[0];
    try {
      await api(`/bassins/${encodeURIComponent(s.bassin)}/jour/${s.j}`, { method: "PUT", body: JSON.stringify(s.corps) });
    } catch (e) {
      if (!(e instanceof ErreurApi)) break;          // toujours hors ligne : on réessaiera
      s.refus = e.message;                           // refus du serveur : on la garde, signalée
      f = file(); f.shift(); f.push(s); ecrireFile(f);
      if (f.every((x) => x.refus)) break;
      continue;
    }
    f = file(); f.shift(); ecrireFile(f);
  }
}
function majReseau() { $("#reseau").hidden = navigator.onLine; if (navigator.onLine) viderFile(); }
window.addEventListener("online", majReseau);
window.addEventListener("offline", majReseau);

// ------------------------------------------------------------------ écrans
async function ecranConnexion() {
  titre("Connexion");
  vue.innerHTML = `
    <div class="carte info">Entrez le code d'accès donné par votre conseiller. Il reste enregistré sur ce téléphone.</div>
    <form id="f">
      <label for="c">Code d'accès</label>
      <input id="c" autocomplete="off" autocapitalize="characters" placeholder="ex. 1A2B3C-4D5E6F-…" required>
      <button class="principal">Se connecter</button>
    </form>`;
  $("#f").onsubmit = async (ev) => {
    ev.preventDefault();
    localStorage.setItem(CLE_CODE, $("#c").value.trim());
    try { await api("/moi"); location.hash = "#/"; }
    catch (e) { localStorage.removeItem(CLE_CODE); vue.querySelector(".alerte")?.remove(); erreur(e); }
  };
}

async function ecranBassins() {
  titre("Mes bassins");
  vue.innerHTML = `<p class="gris">Chargement…</p>`;
  try {
    const [moi, liste] = await Promise.all([api("/moi"), api("/bassins")]);
    titre(moi.ferme);
    vue.innerHTML = liste.length ? "" : `<div class="carte info">Aucun bassin pour l'instant. Créez le premier : le serveur calculera le plan complet du cycle.</div>`;
    for (const b of liste) {
      const st = b.plan ? b.plan.statut : null;
      const etat = st === "pret" ? "" : st === "calcul" ? " · plan en calcul…" : st === "echec" ? " · plan en échec" : "";
      const j = b.jour, d = b.fiche.duree_j;
      const quand = j < 0 ? `démarre dans ${-j} j` : j >= d ? "cycle terminé" : `jour ${j} sur ${d}`;
      vue.insertAdjacentHTML("beforeend", `<div class="carte lien" data-b="${esc(b.bassin)}"><h3>${esc(b.nom)}</h3><div class="gris">${quand}${etat}</div></div>`);
    }
    vue.insertAdjacentHTML("beforeend", `<button class="principal" id="nv">+ Nouveau bassin</button>
      <button class="second" id="dec">Changer de code d'accès</button>`);
    vue.querySelectorAll("[data-b]").forEach((el) => (el.onclick = () => (location.hash = "#/b/" + encodeURIComponent(el.dataset.b))));
    $("#nv").onclick = () => (location.hash = "#/nouveau");
    $("#dec").onclick = async () => {
      localStorage.removeItem(CLE_CODE);
      if (window.caches) for (const k of await caches.keys()) await caches.delete(k);   // données de l'ancienne ferme
      location.hash = "#/connexion";
    };
  } catch (e) { vue.innerHTML = ""; erreur(e); }
}

async function ecranNouveau() {
  titre("Nouveau bassin", "#/");
  vue.innerHTML = `<p class="gris">Chargement…</p>`;
  let schema;
  try { schema = await api("/fiche"); } catch (e) { vue.innerHTML = ""; erreur(e); return; }
  const groupes = [...new Set(schema.map((c) => c.groupe))];
  let h = `<div class="carte info">Les valeurs proposées sont celles par défaut du modèle : changez au moins le bassin et les poissons. Une fois le plan calculé, il est <b>figé</b> : c'est la prévision de référence du cycle.</div><form id="f">`;
  for (const g of groupes) {
    h += `<h2>${esc(g)}</h2><div class="carte">`;
    for (const c of schema.filter((x) => x.groupe === g)) {
      const id = "f_" + c.cle, aide = c.aide ? `<small> — ${esc(c.aide)}</small>` : "";
      const u = c.unite ? ` (${esc(c.unite)})` : "";
      if (c.type === "booleen") {
        h += `<label class="case"><input type="checkbox" id="${id}" ${c.defaut ? "checked" : ""}> ${esc(c.libelle)}</label>`;
      } else if (c.type === "choix") {
        h += `<label for="${id}">${esc(c.libelle)}${aide}</label><select id="${id}">${c.choix.map(([k, l]) => `<option value="${esc(k)}" ${k === c.defaut ? "selected" : ""}>${esc(l)}</option>`).join("")}</select>`;
      } else {
        const type = c.type === "date" ? "date" : c.type === "texte" ? "text" : "number";
        const bornes = type === "number" ? `min="${c.mini}" max="${c.maxi}" step="${c.type === "entier" ? 1 : "any"}" inputmode="${c.type === "entier" ? "numeric" : "decimal"}"` : "";
        h += `<label for="${id}">${esc(c.libelle)}${u}${aide}</label><input id="${id}" type="${type}" ${bornes} value="${esc(c.defaut ?? "")}" ${c.type === "texte" ? 'maxlength="60"' : ""} required>`;
      }
    }
    h += `</div>`;
  }
  h += `<button class="principal" id="ok">Créer le bassin et calculer le plan</button></form>`;
  vue.innerHTML = h;
  $("#f").onsubmit = async (ev) => {
    ev.preventDefault();
    const fiche = {};
    for (const c of schema) {
      const el = $("#f_" + c.cle);
      fiche[c.cle] = c.type === "booleen" ? el.checked : (c.type === "nombre" || c.type === "entier") ? Number(el.value) : el.value;
    }
    $("#ok").disabled = true;
    try {
      const b = await api("/bassins", { method: "POST", body: JSON.stringify(fiche) });
      location.hash = "#/b/" + encodeURIComponent(b.bassin);
    } catch (e) { $("#ok").disabled = false; vue.querySelectorAll(".alerte,.attention").forEach((x) => x.remove()); erreur(e); scrollTo(0, 0); }
  };
}

// ------------------------------------------------------------------ bassin
const etat = { bassin: null, j: null, onglet: "jour", info: null, minuteur: null };

async function ecranBassin(bassin, onglet) {
  clearTimeout(etat.minuteur);
  if (etat.bassin !== bassin) { etat.bassin = bassin; etat.j = null; }
  etat.onglet = onglet || etat.onglet;
  vue.innerHTML = `<p class="gris">Chargement…</p>`;
  try { etat.info = await api(`/bassins/${encodeURIComponent(bassin)}`); }
  catch (e) { vue.innerHTML = ""; erreur(e); return; }
  const b = etat.info;
  titre(b.nom, "#/");
  if (etat.j === null) etat.j = Math.max(0, Math.min(b.jour, b.fiche.duree_j - 1));
  const p = b.plan;
  let h = "";
  if (!p || p.statut === "calcul") {
    const pct = Math.round(100 * ((p && p.progression) || 0));
    h += `<div class="carte info"><b>Calcul du plan du cycle en cours</b> (environ une minute). Cette page se met à jour toute seule.<div class="barre-prog"><span style="width:${Math.max(5, pct)}%"></span></div></div>`;
    etat.minuteur = setTimeout(() => ecranBassin(bassin), 5000);
  } else if (p.statut === "echec") {
    h += `<div class="carte alerte"><b>Le calcul du plan a échoué.</b><br>${esc(p.message)}<button class="principal" id="relance">Relancer le calcul</button></div>`;
  }
  h += `<div class="onglets">${[["jour", "Aujourd'hui"], ["plan", "Plan"], ["courbes", "Courbes"]].map(([k, l]) => `<button data-o="${k}" class="${k === etat.onglet ? "actif" : ""}">${l}</button>`).join("")}</div><div id="contenu"></div>`;
  vue.innerHTML = h;
  vue.querySelectorAll("[data-o]").forEach((el) => (el.onclick = () => ecranBassin(bassin, el.dataset.o)));
  const rl = $("#relance");
  if (rl) rl.onclick = async () => { rl.disabled = true; try { await api(`/bassins/${encodeURIComponent(bassin)}/plan`, { method: "POST" }); ecranBassin(bassin); } catch (e) { erreur(e); } };
  if (etat.onglet === "jour") await ongletJour();
  else if (etat.onglet === "plan") await ongletPlan();
  else await ongletCourbes();
}

const CONSIGNES = [
  ["carbone_kg", "Carbone à ajouter", "kg"], ["purge_m3", "Purge des boues (eau retirée)", "m³"],
  ["echange_m3", "Renouvellement d'eau", "m³"], ["curage_boues_kg", "Curage du fond (matière sèche)", "kg"],
  ["sel_kg", "Sel à ajouter", "kg"], ["phosphore_g", "Phosphore à ajouter", "g P"],
];
const PREVUS = [["poids_moyen", "Poids moyen", "g", 1], ["o2", "Oxygène", "mg/L", 1], ["tan", "TAN", "mg N/L", 2],
  ["no2", "Nitrite", "mg N/L", 2], ["tss", "MES", "mg/L", 0], ["ph", "pH", "", 2], ["temp", "Température", "°C", 1]];

async function ongletJour() {
  const zone = $("#contenu");
  const b = etat.info, bassin = b.bassin;
  let d;
  try { d = await api(`/bassins/${encodeURIComponent(bassin)}/jour/${etat.j}`); }
  catch (e) { erreur(e); return; }
  let h = `<div class="jours"><button id="moins" ${etat.j <= 0 ? "disabled" : ""}>‹</button>
    <div style="text-align:center"><b>Jour ${d.j}</b> sur ${d.duree_d}<br><span class="gris">${esc(dateFr(d.date))}${d.j === b.jour ? " · aujourd'hui" : ""}</span></div>
    <button id="plus" ${etat.j >= d.duree_d - 1 ? "disabled" : ""}>›</button></div>`;

  for (const a of d.actions_alerte) h += `<div class="carte alerte"><b>⚠ ${esc(a)}</b></div>`;
  for (const m of d.messages || []) {
    const quand = new Date(m.cree_le).toLocaleString("fr-FR", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
    h += `<div class="carte message" data-m="${m.id}"><div class="gris">💬 Message de votre conseiller · ${esc(quand)}${m.statut === "lu" ? " · lu" : ""}</div>
      <div class="texte-msg">${esc(m.texte)}</div>
      ${m.reponse ? `<div class="gris">Votre réponse : ${esc(m.reponse)}</div>` : ""}
      <textarea rows="1" maxlength="1000" placeholder="Répondre (facultatif)"></textarea>
      <div class="boutons">${m.statut === "envoye" ? `<button class="second" data-s="lu">Lu</button>` : ""}<button class="principal" data-s="fait">Fait ✓</button></div></div>`;
  }
  if (d.alertes.length) h += `<div class="carte attention">${d.alertes.map(esc).join("<br>")}</div>`;

  if (d.consignes) {
    const c = d.consignes;
    h += `<h2>Ce qu'il faut faire</h2><div class="carte"><div class="gris">Aliment à distribuer</div><div class="grand">${nombre(c.aliment_kg, 2)} kg</div>
      <div class="gris">en ${c.repas} repas de ${nombre(c.aliment_par_repas_kg, 2)} kg (${c.heures_repas.map(esc).join(", ")})</div>`;
    const autres = CONSIGNES.filter(([k]) => c[k]);
    if (autres.length) {
      h += `<div class="grille" style="margin-top:.7rem">` + autres.map(([k, l, u]) => `<span>${l}${k === "carbone_kg" && c.carbone_source ? ` <small class="gris">(${esc(c.carbone_source)})</small>` : ""}</span><span class="v">${nombre(c[k], 2)} ${u}</span>`).join("") + `</div>`;
    }
    h += `<p class="gris" style="margin-bottom:0">Consignes du plan théorique : si une mesure déclenche une alerte, suivez l'alerte d'abord. Notez toujours ce que vous avez réellement fait.</p></div>`;
  } else if (!d.hors_cycle) {
    h += `<div class="carte info">Les consignes apparaîtront quand le plan sera calculé.</div>`;
  }

  if (Object.keys(d.prevu).length) {
    h += `<h2>Ce que le modèle prévoit ce jour</h2><div class="carte grille">` +
      PREVUS.filter(([k]) => d.prevu[k] !== null && d.prevu[k] !== undefined).map(([k, l, u, nd]) => `<span>${l}</span><span class="v">${nombre(d.prevu[k], nd)} ${u}</span>`).join("") + `</div>`;
  }

  if (d.prelevements.length) {
    h += `<h2>À mesurer et à noter</h2><form id="saisie"><div class="carte">`;
    for (const m of d.prelevements) {
      const v = d.saisi[m.cle];
      const prev = m.cle in d.prevu && d.prevu[m.cle] !== null ? `prévu ${nombre(d.prevu[m.cle], 2)} ${esc(m.unite)}` : "";
      h += `<div class="mesure"><label for="m_${m.cle}">${esc(m.libelle)}${m.unite ? ` (${esc(m.unite)})` : ""} <small>— ${esc(m.quand)}</small></label>
        <input id="m_${m.cle}" data-cle="${m.cle}" type="number" inputmode="decimal" step="any" min="${m.mini}" max="${m.maxi}" value="${v ?? ""}">
        ${prev ? `<div class="prevu">${prev}</div>` : ""}</div>`;
    }
    h += `<label for="rem">Remarque <small>— ce que vous avez fait autrement, ce que vous avez vu</small></label><textarea id="rem" rows="2" maxlength="1000"></textarea>
      </div><button class="principal" id="env">Enregistrer</button></form>`;
  }
  zone.innerHTML = h;
  vue.querySelectorAll("[data-m]").forEach((carte) => carte.querySelectorAll("[data-s]").forEach((btn) => (btn.onclick = async () => {
    btn.disabled = true;
    try {
      await api(`/bassins/${encodeURIComponent(bassin)}/messages/${carte.dataset.m}`, { method: "POST", body: JSON.stringify({ statut: btn.dataset.s, reponse: carte.querySelector("textarea").value }) });
      await ecranBassin(bassin);
    } catch (e) {
      btn.disabled = false;
      if (e instanceof ErreurApi) erreur(e);
      else vue.insertAdjacentHTML("afterbegin", `<div class="carte attention">Pas de réseau : réessayez quand le réseau revient.</div>`);
      scrollTo(0, 0);
    }
  })));
  $("#moins").onclick = () => { etat.j--; ecranBassin(bassin); };
  $("#plus").onclick = () => { etat.j++; ecranBassin(bassin); };
  const f = $("#saisie");
  if (f) f.onsubmit = async (ev) => {
    ev.preventDefault();
    const valeurs = {};
    f.querySelectorAll("[data-cle]").forEach((el) => { if (el.value !== "") valeurs[el.dataset.cle] = Number(el.value); });
    const corps = { valeurs, remarque: $("#rem").value };
    $("#env").disabled = true;
    try {
      await api(`/bassins/${encodeURIComponent(bassin)}/jour/${d.j}`, { method: "PUT", body: JSON.stringify(corps) });
      await ecranBassin(bassin);
      vue.insertAdjacentHTML("afterbegin", `<div class="carte ok">Mesures enregistrées.</div>`);
    } catch (e) {
      $("#env").disabled = false;
      if (e instanceof ErreurApi) { erreur(e); scrollTo(0, 0); return; }
      const fl = file(); fl.push({ bassin, j: d.j, corps }); ecrireFile(fl);
      vue.insertAdjacentHTML("afterbegin", `<div class="carte attention">Pas de réseau : la saisie est gardée sur le téléphone et partira toute seule.</div>`);
      scrollTo(0, 0);
    }
  };
}

async function ongletPlan() {
  const zone = $("#contenu");
  let r;
  try { r = await api(`/bassins/${encodeURIComponent(etat.bassin)}/plan`); } catch (e) { erreur(e); return; }
  if (!r.contenu) { zone.innerHTML = `<div class="carte info">Le plan n'est pas encore prêt.</div>`; return; }
  const s = r.contenu.resume, c = r.contenu.consignes;
  let h = `<h2>Prévision de fin de cycle</h2><div class="carte grille">
    <span>Poids moyen final</span><span class="v">${nombre(s.poids_final_g, 0)} g</span>
    <span>Biomasse finale</span><span class="v">${nombre(s.biomasse_finale_kg, 0)} kg</span>
    <span>Survie</span><span class="v">${nombre(s.survie_pct, 1)} %</span>
    <span>Aliment total</span><span class="v">${nombre(s.aliment_total_kg, 0)} kg</span>
    <span>Indice de conversion (FCR)</span><span class="v">${nombre(s.fcr, 2)}</span>
    <span>${esc(s.libelle_marge || "Marge")}</span><span class="v">${nombre(s.marge, 0)}${s.monnaie ? " " + esc(s.monnaie) : ""}</span></div>
    <p class="gris">Plan calculé le ${esc((r.plan.pret_le || "").slice(0, 10))} et figé. Ce sont des valeurs théoriques d'un modèle pas encore validé sur votre ferme : vos mesures servent justement à le vérifier.</p>
    <h2>Semaine par semaine</h2><div class="carte"><table><tr><th>Semaine</th><th>Aliment (kg)</th><th>Carbone (kg)</th><th>Poids fin (g)</th></tr>`;
  for (let w = 0; w * 7 < c.length; w++) {
    const sem = c.slice(w * 7, w * 7 + 7);
    const al = sem.reduce((a, x) => a + (x.aliment_kg || 0), 0), cb = sem.reduce((a, x) => a + (x.carbone_kg || 0), 0);
    const jf = Math.min(r.contenu.series.poids_moyen.length - 1, w * 7 + 7);
    h += `<tr><td>${w + 1}</td><td>${nombre(al, 1)}</td><td>${nombre(cb, 1)}</td><td>${nombre(r.contenu.series.poids_moyen[jf], 0)}</td></tr>`;
  }
  zone.innerHTML = h + `</table></div>`;
}

const COURBES = [["poids_moyen", "Poids moyen (g)"], ["aliment_kg", "Aliment (kg/j)"], ["o2", "Oxygène (mg/L)"], ["tan", "TAN (mg N/L)"],
  ["no2", "Nitrite (mg N/L)"], ["no3", "Nitrate (mg N/L)"], ["tss", "MES (mg/L)"], ["alk", "Alcalinité (mg CaCO₃/L)"], ["ph", "pH"], ["temp", "Température (°C)"]];

async function ongletCourbes() {
  const zone = $("#contenu");
  let r;
  try { r = await api(`/bassins/${encodeURIComponent(etat.bassin)}/comparaison`); } catch (e) { erreur(e); return; }
  const choix = sessionStorage.getItem("bftsim.courbe") || "poids_moyen";
  zone.innerHTML = `<label for="var">Grandeur</label><select id="var">${COURBES.map(([k, l]) => `<option value="${k}" ${k === choix ? "selected" : ""}>${l}</option>`).join("")}</select><div class="carte" id="graphe"></div>`;
  $("#var").onchange = (ev) => { sessionStorage.setItem("bftsim.courbe", ev.target.value); ongletCourbes(); };
  const prevu = r.prevu ? r.prevu[choix] : null, reel = r.reel[choix] || [];
  $("#graphe").innerHTML = graphe(prevu, reel) + `<div class="legende"><span><i></i>prévu (plan du jour 0)</span><span><i class="pt"></i>mesuré</span></div>` + ecart(prevu, reel);
}

function graphe(prevu, reel) {
  const W = 340, H = 200, g = 38, d = 10, hb = 22;
  const xs = [], ys = [];
  (prevu || []).forEach((v, j) => { if (v !== null) { xs.push(j); ys.push(v); } });
  reel.forEach(([j, v]) => { xs.push(j); ys.push(v); });
  if (!ys.length) return `<p class="gris">Rien à afficher pour l'instant.</p>`;
  const x0 = Math.min(0, ...xs), x1 = Math.max(1, ...xs);
  let y0 = Math.min(...ys), y1 = Math.max(...ys);
  if (y1 - y0 < 1e-9) { y0 -= 1; y1 += 1; }
  const m = (y1 - y0) * 0.08; y0 = Math.max(0, y0 - m); y1 += m;
  const X = (j) => g + ((j - x0) / (x1 - x0)) * (W - g - d), Y = (v) => H - hb - ((v - y0) / (y1 - y0)) * (H - hb - d);
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Courbe prévue et mesures">`;
  for (let k = 0; k <= 4; k++) {
    const v = y0 + (k * (y1 - y0)) / 4, y = Y(v);
    s += `<line x1="${g}" x2="${W - d}" y1="${y}" y2="${y}" stroke="#dbe3e5"/><text x="${g - 4}" y="${y + 4}" font-size="10" text-anchor="end" fill="#5d6f74">${nombre(v, v < 10 ? 2 : 0)}</text>`;
  }
  for (let k = 0; k <= 4; k++) {
    const j = x0 + (k * (x1 - x0)) / 4;
    s += `<text x="${X(j)}" y="${H - 6}" font-size="10" text-anchor="middle" fill="#5d6f74">j${Math.round(j)}</text>`;
  }
  if (prevu) {
    const pts = []; prevu.forEach((v, j) => { if (v !== null) pts.push(`${X(j).toFixed(1)},${Y(v).toFixed(1)}`); });
    s += `<polyline fill="none" stroke="#0e5e6f" stroke-width="2" points="${pts.join(" ")}"/>`;
  }
  for (const [j, v] of reel) s += `<circle cx="${X(j)}" cy="${Y(v)}" r="4" fill="#e0782b"/>`;
  return s + `</svg>`;
}

function ecart(prevu, reel) {
  if (!prevu || !reel.length) return "";
  const [j, v] = reel[reel.length - 1];
  const p = prevu[j];
  if (p === null || p === undefined || Math.abs(p) < 1e-9) return "";
  const e = (100 * (v - p)) / p;
  return `<p class="gris">Dernière mesure (jour ${j}) : ${nombre(v, 2)} contre ${nombre(p, 2)} prévu, soit un écart de <b>${e > 0 ? "+" : ""}${nombre(e, 0)} %</b>.</p>`;
}

// ------------------------------------------------------------------ routage
async function route() {
  clearTimeout(etat.minuteur);
  const h = location.hash || "#/";
  const m = h.match(/code=([^&]+)/);
  if (m) { localStorage.setItem(CLE_CODE, decodeURIComponent(m[1])); history.replaceState(null, "", "/#/"); return route(); }
  if (!code() && h !== "#/connexion") { location.hash = "#/connexion"; return; }
  if (h === "#/connexion") return ecranConnexion();
  if (h === "#/nouveau") return ecranNouveau();
  const b = h.match(/^#\/b\/(.+)$/);
  if (b) return ecranBassin(decodeURIComponent(b[1]));
  return ecranBassins();
}
window.addEventListener("hashchange", route);
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
majReseau();
afficherFile();
route();
