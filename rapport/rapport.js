"use strict";
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const D = window.D;

/* ---------- les trois modes ---------- */
const vue = (nom) => {
  $$(".vue").forEach((v) => v.classList.toggle("on", v.id === nom));
  $$(".modes button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.mode === nom)));
  if (nom === "presentation") montre(n);
};
$$(".modes button").forEach((b) => (b.onclick = () => vue(b.dataset.mode)));
vue("ensemble");
$("#imp").onclick = () => print();

/* ---------- la fiche, selon ce que l'on regarde ---------- */
const tex = (s, brut) => {
  try { return katex.renderToString(s, { throwOnError: true, strict: false }); }
  catch (e) { return `<span class="brut">${brut}</span>`; }
};
const ligne = (t, v) => (v ? `<div class="ligne"><b>${t}</b><span>${v}</span></div>` : "");

const CATS = {
  formules: {
    titre: "Formules", items: () => D.formules,
    etiquette: (f) => `<span class="n">${f.n}</span><span>${esc(f.t.replace(/<[^>]+>/g, ""))}</span>`,
    sous: { type: "select", options: () => D.groupes.map(([l, t]) => [l, t]), cle: (f) => f.n[0] },
    fiche: (f) => `<p class="cle">${f.n} · ${esc(f.p)}</p><h2>${f.t}</h2>
      <div class="m">${f.x ? tex(f.x, f.f) : `<span class="brut">${f.f}</span>`}</div>
      ${ligne("Verdict", f.v)}${ligne("Dans le code", `<code>${f.l}</code>`)}
      ${f.x ? "" : '<div class="ligne vide"><b></b><span>Cette ligne décrit un enchaînement, pas une équation.</span></div>'}`,
  },
  params: {
    titre: "Paramètres", items: () => D.params,
    etiquette: (p) => `${p.s}<code>${p.n}</code>`,
    sous: { type: "chips", options: () => D.etats.map((e) => [e.s, `${e.i} ${e.n}`, e.t]), cle: (p) => p.e },
    fiche: (p) => `<p class="cle">paramètre</p><h2>${p.s} <code>${p.n}</code></h2>${p.h}`,
  },
  vars: {
    titre: "Variables d’état", items: () => D.vars,
    etiquette: (v) => `<code>${v.n}</code>`,
    fiche: (v) => `<p class="cle">variable d’état</p><h2>${v.n}</h2>${v.h}`,
  },
  sources: {
    titre: "Sources", items: () => D.sources,
    etiquette: (s) => `<span>${esc(s.t)}</span>`,
    sous: { type: "chips", options: () => [["lu en entier", "lus"], ["vu en résumé", "résumés"]], cle: (s) => s.o },
    fiche: (s) => `<p class="cle">${s.o}</p><div class="src">${s.h}</div>`,
  },
};

let cat = "params", filtre = "", choisi = 0;

$("#cat").innerHTML = Object.entries(CATS)
  .map(([k, c]) => `<option value="${k}">${c.titre} (${c.items().length})</option>`).join("");

function sousFiltres() {
  const c = CATS[cat], z = $("#filtres");
  if (!c.sous) { z.innerHTML = ""; return; }
  const opts = c.sous.options();
  z.innerHTML = c.sous.type === "select"
    ? `<label class="sr" for="sf">Partie</label><select id="sf"><option value="">Toutes les parties</option>`
      + opts.map(([v, t]) => `<option value="${esc(v)}">${esc(t)}</option>`).join("") + "</select>"
    : `<button type="button" data-v="" aria-pressed="true">Tous</button>`
      + opts.map(([v, t, titre]) => `<button type="button" data-v="${esc(v)}" aria-pressed="false"`
        + `${titre ? ` title="${esc(titre)}"` : ""}>${t}</button>`).join("");
}

function vus() {
  const c = CATS[cat], q = $("#q").value.trim().toLowerCase();
  return c.items().filter((x) => (!filtre || c.sous.cle(x) === filtre)
    && (!q || JSON.stringify(x).toLowerCase().includes(q)));
}

function dessine(garde) {
  const c = CATS[cat], l = vus();
  if (!garde) choisi = 0;
  $("#compte").textContent = `${l.length} sur ${c.items().length}`;
  $("#liste").innerHTML = l.slice(0, 600).map((x, i) =>
    `<button type="button" data-i="${i}" aria-current="${i === choisi}">${c.etiquette(x)}</button>`).join("")
    || "<p class='compte'>Rien ne correspond.</p>";
  $("#fiche").innerHTML = l.length
    ? c.fiche(l[Math.min(choisi, l.length - 1)])
    : "<p class='compte'>Choisissez autre chose à gauche.</p>";
}

$("#cat").onchange = (e) => { cat = e.target.value; filtre = ""; sousFiltres(); dessine(); };
$("#q").oninput = () => dessine();
$("#filtres").onclick = (e) => {
  const b = e.target.closest("button"); if (!b) return;
  filtre = b.dataset.v === filtre ? "" : b.dataset.v;
  $$("#filtres button").forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.v === filtre)));
  dessine();
};
$("#filtres").onchange = (e) => { if (e.target.id === "sf") { filtre = e.target.value; dessine(); } };
$("#liste").onclick = (e) => {
  const b = e.target.closest("button[data-i]"); if (!b) return;
  choisi = +b.dataset.i;
  $("#detail").classList.add("fiche-ouverte");
  dessine(true);
  $(".droite").scrollTop = 0;
};
sousFiltres();
dessine();

/* ---------- les tuiles ouvrent un tiroir ---------- */
const TIROIRS = {
  formules: ["Les formules du moteur", () => D.html.sensibilite
    && `<p>${D.formules.length} formules relevées dans le code, avec leur fichier et leurs lignes.</p>`
    + apercu(D.formules.slice(0, 12).map((f) => `${f.n} — ${f.t.replace(/<[^>]+>/g, "")}`))],
  params: ["Les paramètres", () => `<p>${D.params.length} valeurs, chacune avec son statut de preuve.</p>`
    + D.etats.map((e) => `<div class="ligne"><b>${e.i} ${e.t}</b><span>${e.n}</span></div>`).join("")],
  vars: ["Les variables d’état", () => `<p>Les grandeurs mises à jour à chaque pas de calcul.</p>`
    + apercu(D.vars.map((v) => v.n))],
  manques: ["Ce qui manque au référentiel", () => D.html.manques],
  resultats: ["Le cycle de référence et les scénarios", () => D.html.resultats + D.html.sensibilite],
  essais: ["Sept essais publiés, rejoués", () => D.html.essais],
  limites: ["Ce que le moteur ne fait pas", () => D.html.limites],
  sources: ["Les sources", () => `<p>${D.sources.length} entrées, les doublons retirés.</p>`
    + apercu(D.sources.slice(0, 15).map((s) => s.t))],
};
const apercu = (l) => `<ul class="apercu">${l.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>`;
const CIBLE = { manques: null, resultats: null, essais: null, limites: null };

let ouvert = null;
$$(".t[data-liste]").forEach((t) => (t.onclick = () => {
  const k = t.dataset.liste, [titre, corps] = TIROIRS[k];
  ouvert = { k, f: t.dataset.filtre || "" };
  $("#tiroir-t").textContent = titre;
  $("#tiroir-c").innerHTML = corps();
  $("#tiroir-c").scrollTop = 0;
  $("#tiroir-v").hidden = !(k in CATS);
  $("#tiroir").hidden = false;
}));
$("#tiroir-x").onclick = () => { $("#tiroir").hidden = true; };
$("#tiroir-v").onclick = () => {
  if (!ouvert || !(ouvert.k in CATS)) return;
  cat = ouvert.k; filtre = ouvert.f; $("#cat").value = cat; sousFiltres();
  if (filtre) $$("#filtres button").forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.v === filtre)));
  dessine();
  $("#tiroir").hidden = true;
  vue("detail");
};

/* ---------- la présentation ---------- */
const dias = $$(".dia");
let n = 0;
function montre(i) {
  n = (i + dias.length) % dias.length;
  dias.forEach((d, k) => d.classList.toggle("on", k === n));
  $("#pos").textContent = `${n + 1} / ${dias.length}`;
}
$("#prec").onclick = () => montre(n - 1);
$("#suiv").onclick = () => montre(n + 1);
montre(0);

addEventListener("keydown", (e) => {
  if (!$("#tiroir").hidden && e.key === "Escape") { $("#tiroir").hidden = true; return; }
  if ($("#presentation").classList.contains("on")) {
    if (e.key === "ArrowRight" || e.key === " ") { e.preventDefault(); montre(n + 1); }
    if (e.key === "ArrowLeft") { e.preventDefault(); montre(n - 1); }
  }
  if (e.key === "Escape" && $("#detail").classList.contains("on")) $("#detail").classList.remove("fiche-ouverte");
});
