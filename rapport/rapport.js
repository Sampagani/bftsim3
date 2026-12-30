"use strict";
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const D = window.D;

/* --- sommaire et suivi de lecture --- */
{
  const nav = $("nav");
  const parts = [["Le moteur", ["haut", "moteur"]], ["Ce qu'il donne", ["resultats", "essais", "sensibilite", "conservation"]],
                 ["Le détail", ["variables", "formules", "parametres"]], ["Les bords", ["limites", "biblio", "refaire"]]];
  const court = { haut: "En un coup d'œil", moteur: "Ce qu'il calcule", resultats: "Le cycle de référence",
    essais: "Sept essais rejoués", sensibilite: "Ce qui pèse le plus", conservation: "Validation interne",
    variables: "Variables d'état", formules: "Formules", parametres: "Paramètres",
    limites: "Ce qu'il ne fait pas", biblio: "Sources", refaire: "Refaire ces chiffres" };
  const titre = (id) => court[id] || $(`#${id} h1, #${id} h2`).textContent;
  nav.innerHTML = parts.map(([t, ids]) =>
    `<b>${esc(t)}</b>` + ids.map((id) => `<a href="#${id}">${esc(titre(id))}</a>`).join("")).join("");
  const liens = $$("nav a");
  const obs = new IntersectionObserver((es) => {
    for (const e of es) if (e.isIntersecting) {
      const id = e.target.id;
      liens.forEach((a) => a.classList.toggle("vu", a.getAttribute("href") === "#" + id));
    }
  }, { rootMargin: "-10% 0px -75% 0px" });
  $$("main section").forEach((s) => obs.observe(s));
}

$("#imp").onclick = () => print();

/* --- formules --- */
const tex = (s, brut) => {
  try { return katex.renderToString(s, { throwOnError: true, strict: false }); }
  catch (e) { return `<span class="f">${brut}</span>`; }
};
const unFo = (f) => `<div class="fo"><span class="n">${f.n}</span> ${f.t}
<div class="m">${f.x ? tex(f.x, f.f) : `<span class="f">${f.f}</span>`}</div>
<div class="v">${f.v} <code>${f.l}</code> · ${esc(f.p)}</div></div>`;

function liste(conf) {
  const { champ, bacs, compte, zone, items, rend, cle, groupes, tout, menu } = conf;
  let g = "";
  const choix = [["", tout]].concat(groupes);
  bacs.innerHTML = menu
    ? `<label class="sr" for="${bacs.id}-s">Partie du moteur</label><select id="${bacs.id}-s">`
      + choix.map(([v, t]) => `<option value="${esc(v)}">${esc(t)}</option>`).join("") + "</select>"
    : choix.map(([v, t]) =>
      `<button type="button" data-v="${esc(v)}" aria-pressed="${v === "" ? "true" : "false"}">${conf.html ? t : esc(t)}</button>`).join("");
  const dessine = () => {
    const q = champ.value.trim().toLowerCase();
    const vus = items.filter((x) => (!g || cle(x) === g)
      && (!q || JSON.stringify(x).toLowerCase().includes(q)));
    zone.innerHTML = vus.slice(0, 400).map(rend).join("") || "<p>Rien ne correspond.</p>";
    compte.textContent = `${vus.length} sur ${items.length}` + (vus.length > 400 ? " — les 400 premiers sont affichés" : "");
  };
  champ.oninput = dessine;
  if (menu) bacs.onchange = (e) => { g = e.target.value; dessine(); };
  else bacs.onclick = (e) => {
    const b = e.target.closest("button"); if (!b) return;
    g = b.dataset.v === g ? "" : b.dataset.v;
    $$("button", bacs).forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.v === g || (!g && !x.dataset.v))));
    dessine();
  };
  dessine();
  return dessine;
}

liste({
  champ: $("#qf"), bacs: $("#gf"), compte: $("#cf"), zone: $("#lf"), items: D.formules,
  rend: unFo, cle: (f) => f.n[0], tout: `Toutes les parties (${D.formules.length})`, menu: true,
  groupes: D.groupes.map(([l, t]) => [l, `${t} (${D.formules.filter((f) => f.n[0] === l).length})`]),
});

/* --- paramètres --- */
const unPa = (p) => `<details><summary>${p.s}<code>${p.n}</code></summary>
<div class="corps">${p.h}</div></details>`;

liste({
  champ: $("#qp"), bacs: $("#gp"), compte: $("#cp"), zone: $("#lp"), items: D.params,
  rend: unPa, cle: (p) => p.e, tout: `Tous (${D.params.length})`, html: true,
  groupes: D.etats.map((e) => [e.s, `${e.i} ${e.t} (${e.n})`]),
});

/* --- recherche générale --- */
{
  const dlg = $("dialog"), q = $("#q"), res = $("#res");
  $("#ch").onclick = () => { dlg.showModal(); q.focus(); };
  $("#ferme").onclick = () => dlg.close();
  q.oninput = () => {
    const t = q.value.trim().toLowerCase();
    if (t.length < 2) { res.innerHTML = ""; return; }
    const fo = D.formules.filter((x) => JSON.stringify(x).toLowerCase().includes(t)).slice(0, 25);
    const pa = D.params.filter((x) => JSON.stringify(x).toLowerCase().includes(t)).slice(0, 25);
    const sec = $$("main section").filter((s) => s.textContent.toLowerCase().includes(t));
    res.innerHTML =
      (sec.length ? `<h3>Dans le rapport</h3>` + sec.map((s) =>
        `<p><a href="#${s.id}">${esc($(`#${s.id} h1, #${s.id} h2`).textContent)}</a></p>`).join("") : "")
      + (fo.length ? `<h3>Formules</h3>` + fo.map(unFo).join("") : "")
      + (pa.length ? `<h3>Paramètres</h3>` + pa.map(unPa).join("") : "")
      || "<p>Rien ne correspond.</p>";
  };
  res.onclick = (e) => { if (e.target.closest("a[href^='#']")) dlg.close(); };
  addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "k") { e.preventDefault(); dlg.showModal(); q.focus(); }
  });
}
