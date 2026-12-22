"""Présentation : ce que le biofloc + probiotique apporte au pays à l'horizon 2030.

Les chiffres viennent du simulateur (scénario par défaut, avec et sans probiotique) et du
module Stratégie (RAS et étangs : indices de conversion publiés). Lancer depuis la racine :

    PYTHONPATH=. python3 etudes/algerie/presentation_gains_2030.py

Écrit ``etudes/algerie/presentation_gains_2030.html`` (fichier local, rien n'est publié).
"""
from __future__ import annotations

import html
import json
from dataclasses import replace
from pathlib import Path

from bftsim3 import strategie as T
from bftsim3.economics import compute_economics, run_from_config
from bftsim3.scenario import ScenarioConfig

ICI = Path(__file__).resolve().parent
AUTRES = ("ras_aere", "ras_non_aere", "etang_aere", "etang_non_aere")
N_ALIMENT = 0.048     # kg N par kg d'aliment (30 % de protéines / 6,25)
N_POISSON = 0.026     # kg N par kg de tilapia entier (~16 % de protéines)
FECES_MS = 0.9 * 0.25  # kg de matière sèche fécale par kg d'aliment (90 % MS, 75 % digéré)


def simuler() -> dict[str, dict[str, float]]:
    out = {}
    for nom, prob in (("sans", False), ("avec", True)):
        cfg = ScenarioConfig()
        if prob:
            cfg = replace(cfg, bio=replace(cfg.bio, probiotic_cfu_ml=cfg.bio.probiotic_full_cfu_ml))
        r = run_from_config(cfg)
        e = compute_economics(r, cfg)
        fs = r.fish_stats
        out[nom] = {"recolte": float(fs["biomass_kg"]), "aliment": float(fs["feed_nominal_kg"]),
                    "n0": float(r.n_ts[0]), "n_fin": float(r.n_ts[-1]),
                    "poids": float(r.w_mean_ts[-1]), "kwh": float(e["inputs"]["electricity_kwh"]),
                    "eau_ajout": float(e["inputs"]["water_m3"]), "bicar": float(e["inputs"]["alk_kg"]),
                    "volume": float(cfg.volume_m3), "duree": float(cfg.duration_d)}
    return out


def calculer() -> dict:
    sim = simuler()
    reg = T.defaut()
    p = reg["parametres"]
    ref0 = T.REF_DEFAUT
    a = sim["avec"]
    ref = replace(ref0, poids_final_g=a["poids"], biomasse_finale_kg=a["recolte"],
                  aliment_kg=a["aliment"], kwh=a["kwh"], eau_m3=a["volume"] + a["eau_ajout"],
                  survie=a["n_fin"] / a["n0"], bicarbonate_kg=a["bicar"])
    u = T.par_kg(ref, reg["indices"])
    c = T.couts_par_kg(u, reg, ref)
    prix_aliment = float(reg["prix_calcules"]["aliment"]["prix"]["biofloc"]) \
        if "aliment" in reg.get("prix_calcules", {}) else 170.0
    sy = {}
    for s in T.SYSTEMES:
        al = u[s]["aliment"]
        sy[s] = {"nom": T.NOMS[s], "aliment": al, "eau": u[s]["eau"] * 1000.0, "kwh": u[s]["kwh"],
                 "survie": 100.0 * u[s]["survie"], "cout": c[s]["total"],
                 "azote": 1000.0 * (al * N_ALIMENT - N_POISSON), "feces": 1000.0 * al * FECES_MS,
                 "kg_m3": u[s]["kg_m3_cycle"]}
    moy = {k: sum(sy[s][k] for s in AUTRES) / len(AUTRES)
           for k in ("aliment", "eau", "kwh", "survie", "cout", "azote", "feces")}
    b = sy["biofloc"]
    t_add = float(p["objectif_long_t"] - p["production_actuelle_t"])
    kg = t_add * 1000.0
    w = ref.poids_final_g / 1000.0
    alev_b = kg / w / (b["survie"] / 100.0)
    alev_m = kg / w / (moy["survie"] / 100.0)
    g = {
        "aliment_t": (moy["aliment"] - b["aliment"]) * t_add,
        "poisson_meme_aliment_t": t_add * moy["aliment"] / b["aliment"] - t_add,
        "eau_mm3": (moy["eau"] - b["eau"]) * kg / 1e9,
        "kwh_gwh_en_plus": (b["kwh"] - moy["kwh"]) * kg / 1e6,
        "alevins_m": (alev_m - alev_b) / 1e6,
        "morts_bio_m": alev_b * (1 - b["survie"] / 100) / 1e6,
        "morts_moy_m": alev_m * (1 - moy["survie"] / 100) / 1e6,
        "poisson_memes_alevins_t": alev_m * (b["survie"] / 100) * w / 1000.0 - t_add,
        "azote_t": (moy["azote"] - b["azote"]) * t_add / 1000.0,
        "azote_bio_t": b["azote"] * t_add / 1000.0, "azote_moy_t": moy["azote"] * t_add / 1000.0,
        "feces_t": (moy["feces"] - b["feces"]) * t_add / 1000.0,
        "cout_mda": (moy["cout"] - b["cout"]) * kg / 1e6,
        "cout_vs_ras_mda": (sy["ras_aere"]["cout"] - b["cout"]) * kg / 1e6,
        "prob_t": 0.18 * kg / b["kg_m3"] / 1000.0,
        "prob_da_kg": c["biofloc"]["postes"].get("Probiotiques", 0.0),
    }
    g["aliment_mda"] = g["aliment_t"] * 1000 * prix_aliment / 1e6
    g["usines"] = g["aliment_t"] / float(p["capacite_usine_t"])
    g["prob_mda"] = g["prob_da_kg"] * kg / 1e6
    s0, s1 = sim["sans"], sim["avec"]
    pr = {"recolte_pct": 100 * (s1["recolte"] / s0["recolte"] - 1),
          "poids_sans": s0["poids"], "poids_avec": s1["poids"],
          "fcr_sans": s0["aliment"] / s0["recolte"], "fcr_avec": s1["aliment"] / s1["recolte"],
          "t_2030": t_add * (s1["recolte"] / s0["recolte"] - 1)}
    return {"t_add": t_add, "objectif": p["objectif_long_t"], "actuel": p["production_actuelle_t"],
            "prix_aliment": prix_aliment, "sy": sy, "moy": moy, "g": g, "prob": pr}


def n(x: float, d: int = 0) -> str:
    s = f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
    return s


def barres(titre: str, cle: str, unite: str, d: dict, dec: int = 2, note: str = "",
           mieux: str = "bas") -> str:
    """Barres horizontales : biofloc en bleu, autres systèmes en gris, moyenne en tirets."""
    sy, moy = d["sy"], d["moy"]
    vmax = max(max(v[cle] for v in sy.values()), moy[cle]) * 1.12
    lignes = []
    for s in T.SYSTEMES:
        v = sy[s][cle]
        cls = "bio" if s == "biofloc" else "aut"
        pct = max(0.6, 100 * v / vmax)
        tip = html.escape(f"{sy[s]['nom']} : {n(v, dec)} {unite}")
        lignes.append(
            f'<div class="ligne" data-tip="{tip}"><span class="lab">{html.escape(sy[s]["nom"])}</span>'
            f'<span class="piste"><span class="barre {cls}" style="width:{pct:.2f}%"></span>'
            f'<span class="val">{n(v, dec)}</span></span></div>')
    xm = 100 * moy[cle] / vmax
    sens = "plus bas = mieux" if mieux == "bas" else "plus haut = mieux"
    return (f'<figure class="graph"><figcaption>{html.escape(titre)} '
            f'<small>({html.escape(unite)} ; {sens})</small></figcaption>'
            f'<div class="barres">{"".join(lignes)}'
            f'<div class="moy" style="left:calc(var(--lab) + (100% - var(--lab)) * {xm / 100:.4f})">'
            f'<span>moyenne des 4 autres : {n(moy[cle], dec)}</span></div></div>'
            f'{f"<p class=note>{note}</p>" if note else ""}</figure>')


def tuile(valeur: str, unite: str, texte: str) -> str:
    return (f'<div class="tuile"><div class="hero">{valeur}<span>{unite}</span></div>'
            f'<p>{texte}</p></div>')


def page(d: dict) -> str:
    g, pr, sy, moy = d["g"], d["prob"], d["sy"], d["moy"]
    b = sy["biofloc"]
    tuiles = "".join([
        tuile(n(g["aliment_t"]), "t", f"d'aliment économisées chaque année, soit {n(g['usines'], 1)} "
              f"usines comme celle d'Aïn Oussara et {n(g['aliment_mda'] / 1000, 1)} milliard(s) de DA"),
        tuile("+" + n(g["poisson_meme_aliment_t"]), "t", "de poisson en plus avec le même aliment que "
              "les autres systèmes"),
        tuile(n(g["eau_mm3"]), "millions de m³", "d'eau épargnés par an"),
        tuile(n(g["alevins_m"], 1), "millions", "d'alevins en moins à produire, grâce à la survie"),
        tuile("−" + n(100 * g["azote_t"] / g["azote_moy_t"]), "%", f"d'azote rejeté "
              f"({n(g['azote_t'])} t de moins par an)"),
        tuile(n(g["cout_mda"] / 1000, 1), "milliards de DA", "de coût de production en moins par an "
              "(face à la moyenne des 4 autres)"),
    ])
    sources = [
        ("Scénario du simulateur", "bassin de 100 m³, 180 jours, carbone au besoin, probiotique entretenu"),
        ("RAS et étangs", "indices de conversion publiés et formules de la page Stratégie (systemes.py)"),
        ("Probiotique", "Zabidi et al. 2021, Animals 11:3514 ; méta-analyse de 67 études, Aquaculture "
         "International 2024 ; Liao et al. 2023, Animal Nutrition 15:375 ; MDPI 2025 ; voir REFERENCES.md"),
        ("Objectif", f"{n(d['objectif'])} t de tilapia en 2030 (ministre, oct. 2024), "
         f"{n(d['actuel'])} t produites en 2023"),
    ]
    src = "".join(f"<li><b>{html.escape(a)}</b> : {html.escape(t)}</li>" for a, t in sources)
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Biofloc + probiotique : ce que le pays gagne en 2030</title>
<style>
:root {{ --surface:#ffffff; --fond:#f4f7f6; --txt:#191919; --txt2:#5c6660; --bio:#257de0;
  --aut:#b5bcb8; --accent:#0b6e4f; --alerte:#b54708; --lab:15rem; }}
* {{ box-sizing:border-box; }}
html {{ scroll-snap-type:y proximity; }}
body {{ margin:0; font:17px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; color:var(--txt);
  background:var(--fond); }}
section {{ min-height:100vh; padding:7vh 7vw; scroll-snap-align:start; display:flex; flex-direction:column;
  justify-content:center; border-bottom:1px solid #dfe5e2; background:var(--surface); }}
section:nth-child(even) {{ background:var(--fond); }}
h1 {{ font-size:clamp(2.2rem,5vw,3.8rem); line-height:1.1; margin:.2em 0; letter-spacing:-.02em; }}
h2 {{ font-size:clamp(1.6rem,3.2vw,2.4rem); margin:0 0 .4em; letter-spacing:-.01em; }}
.sur {{ text-transform:uppercase; letter-spacing:.14em; font-size:.8rem; color:var(--accent); font-weight:700; }}
.couv {{ background:linear-gradient(135deg,#0b3d2e 0%,#0b6e4f 55%,#257de0 130%) !important; color:#fff; }}
.couv .sur {{ color:#bfe8d8; }} .couv p {{ color:#e6f4ee; max-width:46rem; font-size:1.15rem; }}
.couv .cible {{ display:inline-block; margin-top:1.4rem; padding:.6rem 1rem; border:1px solid #ffffff55;
  border-radius:10px; font-size:1.05rem; }}
.lead {{ color:var(--txt2); max-width:52rem; font-size:1.08rem; }}
.tuiles {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(15rem,1fr)); gap:1rem; margin-top:1rem; }}
.tuile {{ background:var(--surface); border:1px solid #dfe5e2; border-radius:14px; padding:1.1rem 1.2rem; }}
section:nth-child(odd) .tuile {{ background:var(--fond); }}
.hero {{ font-size:2.3rem; font-weight:750; color:var(--accent); line-height:1.1; font-variant-numeric:tabular-nums; }}
.hero span {{ font-size:1rem; font-weight:600; margin-left:.35rem; color:var(--txt2); }}
.tuile p {{ margin:.4rem 0 0; color:var(--txt2); }}
.graph {{ margin:1.2rem 0 .6rem; max-width:60rem; }}
figcaption {{ font-weight:650; margin-bottom:.6rem; }} figcaption small {{ font-weight:400; color:var(--txt2); }}
.barres {{ position:relative; padding-bottom:1.8rem; }}
.ligne {{ display:flex; align-items:center; height:2.1rem; cursor:default; }}
.ligne:hover .lab {{ color:var(--txt); font-weight:600; }}
.lab {{ width:var(--lab); flex:none; color:var(--txt2); font-size:.95rem; }}
.piste {{ position:relative; flex:1; height:100%; display:flex; align-items:center; }}
.barre {{ height:.9rem; border-radius:0 4px 4px 0; }}
.barre.bio {{ background:var(--bio); }} .barre.aut {{ background:var(--aut); }}
.val {{ margin-left:.45rem; font-variant-numeric:tabular-nums; font-size:.92rem; }}
.moy {{ position:absolute; top:0; bottom:1.4rem; border-left:2px dashed var(--txt2); }}
.moy span {{ position:absolute; bottom:-1.5rem; left:-.2rem; white-space:nowrap; font-size:.82rem; color:var(--txt2); }}
.note {{ color:var(--txt2); font-size:.88rem; margin:.3rem 0 0; max-width:60rem; }}
.deux {{ max-width:60rem; }}
.carte {{ background:var(--surface); border-left:4px solid var(--accent); border-radius:8px; padding:.8rem 1rem;
  margin:.6rem 0; max-width:60rem; }}
section:nth-child(odd) .carte {{ background:var(--fond); }}
.carte.alerte {{ border-left-color:var(--alerte); }}
.carte b {{ color:var(--txt); }}
table {{ border-collapse:collapse; margin-top:.8rem; max-width:60rem; width:100%; font-variant-numeric:tabular-nums; }}
th,td {{ text-align:left; padding:.45rem .6rem; border-bottom:1px solid #dfe5e2; }}
th {{ color:var(--txt2); font-weight:600; font-size:.9rem; }}
td.n, th.n {{ text-align:right; }}
ul.src li {{ margin:.3rem 0; color:var(--txt2); }}
#tip {{ position:fixed; pointer-events:none; background:#191919; color:#fff; padding:.35rem .6rem; border-radius:6px;
  font-size:.85rem; opacity:0; transition:opacity .1s; z-index:9; }}
@media print {{ section {{ min-height:auto; page-break-after:always; }} #tip {{ display:none; }} }}
</style></head><body>

<section class="couv">
  <div class="sur">Stratégie nationale tilapia · horizon 2030</div>
  <h1>Biofloc + probiotique :<br>ce que le pays gagne</h1>
  <p>Produire les {n(d['t_add'])} tonnes qui manquent pour atteindre {n(d['objectif'])} t en 2030 :
  comparaison du biofloc avec probiotique et de la moyenne des quatre autres systèmes (RAS aéré,
  RAS non aéré, étang aéré, étang non aéré), avec les mêmes poissons et le même poids de vente.</p>
  <div class="cible">{n(d['actuel'])} t en 2023 → {n(d['objectif'])} t en 2030 : <b>+{n(d['t_add'])} t/an</b></div>
</section>

<section>
  <div class="sur">L'essentiel</div>
  <h2>Chaque année, pour {n(d['t_add'])} t de plus</h2>
  <div class="tuiles">{tuiles}</div>
  <p class="note">Gains = moyenne des 4 autres systèmes moins biofloc + probiotique, multipliés par
  {n(d['t_add'])} t. Le biofloc consomme en revanche plus d'électricité (voir « Ce que le biofloc
  demande en plus »).</p>
</section>

<section>
  <div class="sur">1 · Aliment</div>
  <h2>Le même aliment donne {n(100 * (moy['aliment'] / b['aliment'] - 1))} % de poisson en plus</h2>
  <p class="lead">Le poisson broute le floc : une partie de l'azote rejeté redevient protéine. Il faut
  {n(b['aliment'], 2)} kg d'aliment par kg de poisson en biofloc + probiotique, contre {n(moy['aliment'], 2)}
  en moyenne ailleurs.</p>
  {barres("Aliment par kg de poisson vendu", "aliment", "kg", d)}
  <div class="carte">En 2030 : <b>{n(g['aliment_t'])} t d'aliment économisées par an</b>
  ({n(g['usines'], 1)} usines de 6 000 t, {n(g['aliment_mda'] / 1000, 1)} milliard(s) de DA à
  {n(d['prix_aliment'])} DA/kg) — ou <b>{n(g['poisson_meme_aliment_t'])} t de poisson en plus</b> avec
  l'aliment que les autres systèmes auraient consommé.</div>
</section>

<section>
  <div class="sur">2 · Survie</div>
  <h2>Moins de morts = plus de poids sur le marché</h2>
  <p class="lead">Survie du scénario biofloc : {n(b['survie'], 1)} % ; moyenne publiée des autres
  systèmes : {n(moy['survie'], 1)} %.</p>
  {barres("Survie du cycle", "survie", "%", d, dec=1, mieux="haut")}
  <div class="carte">Pour {n(d['t_add'])} t : <b>{n(g['morts_bio_m'], 1)} millions de poissons morts</b>
  en biofloc contre {n(g['morts_moy_m'], 1)} millions en moyenne ailleurs. Soit
  <b>{n(g['alevins_m'], 1)} millions d'alevins en moins</b> à produire, ou, avec les mêmes alevins,
  <b>+{n(g['poisson_memes_alevins_t'])} t vendues</b>.</div>
</section>

<section>
  <div class="sur">3 · Eau</div>
  <h2>{n(b['eau'])} litres par kg, contre {n(moy['eau'])} en moyenne</h2>
  <p class="lead">Le biofloc ne renouvelle presque pas son eau : il la traite sur place. Les étangs
  perdent par évaporation et infiltration ; le RAS rejette une part de son volume chaque jour.</p>
  {barres("Eau consommée par kg de poisson", "eau", "litres", d, dec=0)}
  <div class="carte">En 2030 : <b>{n(g['eau_mm3'])} millions de m³ d'eau épargnés par an</b>, dans un
  pays où l'eau est la première contrainte.</div>
</section>

<section>
  <div class="sur">4 · Rejets et déjections</div>
  <h2>{n(g['azote_t'])} t d'azote de moins dans l'environnement</h2>
  <p class="lead">Moins d'aliment par kg, donc moins d'azote et de fèces. En biofloc, l'azote restant
  est capté par les bactéries, et les boues récupérées peuvent fertiliser les cultures.</p>
  {barres("Azote rejeté par kg de poisson", "azote", "g N", d, dec=0,
          note="Estimation : aliment à 30 % de protéines (4,8 % d'azote), tilapia entier à 2,6 % d'azote. "
               "Fèces : 25 % de la matière sèche de l'aliment non digérée.")}
  <table><tr><th>Par an, pour {n(d['t_add'])} t</th><th class="n">Biofloc + probiotique</th>
  <th class="n">Moyenne des autres</th><th class="n">Gain</th></tr>
  <tr><td>Azote rejeté</td><td class="n">{n(g['azote_bio_t'])} t</td><td class="n">{n(g['azote_moy_t'])} t</td>
  <td class="n">−{n(g['azote_t'])} t</td></tr>
  <tr><td>Fèces (matière sèche)</td><td class="n">{n(b['feces'] * d['t_add'] / 1000)} t</td>
  <td class="n">{n(moy['feces'] * d['t_add'] / 1000)} t</td><td class="n">−{n(g['feces_t'])} t</td></tr></table>
</section>

<section>
  <div class="sur">5 · Probiotique</div>
  <h2>Ce que le probiotique ajoute au biofloc</h2>
  <div class="carte"><b>Digestion</b> : enzymes digestives plus actives, meilleure efficacité de
  l'aliment (Bacillus subtilis chez l'alevin, PMC12071117). Indice de conversion 0,92 → 0,76 en biofloc
  avec probiotique (Zabidi et al. 2021). Méta-analyse de 67 études : indice nettement plus bas.</div>
  <div class="carte"><b>Qualité de l'eau</b> : ammonium 2,97 → 2,60 mg/L et nitrite 1,45 → 0,84 mg/L
  (Zabidi et al. 2021) ; nitrite d'environ 12,8 à 6,3 mg/L (MDPI 2025).</div>
  <div class="carte"><b>Stress et mortalité</b> : cortisol plus bas après un stress de transport
  (PMC11018433) ; mortalité au choc d'ammoniac de 25 % à 8,75 % (Liao et al. 2023) ; survie après
  streptococcose 40 % sans protection → 83 % en biofloc + probiotique (Zabidi et al. 2021).</div>
  <div class="carte alerte"><b>Prudence</b> : hors maladie, la survie n'augmente pas nettement
  (méta-analyse 2024) ; un essai à forte densité en biofloc n'a pas trouvé de gain de croissance
  (Oliveira et al. 2025). Le simulateur garde donc des effets prudents : digestion +4 %, stress −30 %,
  mortalité due au NH₃ −65 %.</div>
  <table><tr><th>Simulateur, bassin de 100 m³, 180 j</th><th class="n">Biofloc seul</th>
  <th class="n">+ probiotique</th></tr>
  <tr><td>Poids final</td><td class="n">{n(pr['poids_sans'])} g</td><td class="n">{n(pr['poids_avec'])} g</td></tr>
  <tr><td>Aliment par kg récolté</td><td class="n">{n(pr['fcr_sans'], 2)}</td><td class="n">{n(pr['fcr_avec'], 2)}</td></tr>
  <tr><td>Récolte</td><td class="n">référence</td><td class="n">+{n(pr['recolte_pct'], 1)} %</td></tr></table>
  <p class="note">À l'échelle de 2030 : +{n(pr['t_2030'])} t avec les mêmes bassins. Coût du produit :
  {n(g['prob_t'])} t/an, {n(g['prob_mda'])} millions de DA (hypothèse 1 500 DA/kg, soit
  {n(g['prob_da_kg'], 1)} DA par kg de poisson). Dans ce scénario calme, le gain de poids paie à peine le produit :
  le probiotique est surtout une <b>assurance</b> contre le stress et les maladies.</p>
</section>

<section>
  <div class="sur">6 · Médicaments</div>
  <h2>Moins de maladies, moins d'antibiotiques</h2>
  <p class="lead">Les probiotiques sont présentés comme une alternative aux antibiotiques (Zabidi et al.
  2021). Dans leur essai, 83 % des poissons survivent à une streptococcose en biofloc + probiotique,
  contre 40 % sans protection, avec moins de lésions des branchies, du foie et des reins.</p>
  <div class="carte alerte">Aucune source trouvée ne chiffre les médicaments économisés par kg de
  poisson. Ce gain n'est donc pas mis en dinars ici : il faudrait les relevés vétérinaires des fermes
  algériennes (traitements, pertes lors des épisodes de maladie).</div>
</section>

<section>
  <div class="sur">7 · Coût</div>
  <h2>{n(b['cout'])} DA/kg, contre {n(moy['cout'])} DA/kg en moyenne</h2>
  {barres("Coût de production par kg (page Stratégie, prix par défaut)", "cout", "DA/kg", d, dec=0,
          note="Comprend aliment, électricité, alevins, bicarbonate, probiotique, remboursement de "
               "l'investissement, entretien et main-d'œuvre.")}
  <div class="carte">En 2030 : <b>{n(g['cout_mda'] / 1000, 1)} milliards de DA par an</b> face à la
  moyenne des 4 autres ; <b>{n(g['cout_vs_ras_mda'] / 1000, 1)} milliard(s)</b> face au meilleur d'entre
  eux (RAS aéré).</div>
</section>

<section>
  <div class="sur">8 · Ce que le biofloc demande en plus</div>
  <h2>Plus d'électricité, plus de savoir-faire</h2>
  {barres("Électricité par kg de poisson", "kwh", "kWh", d)}
  <div class="carte alerte"><b>+{n(g['kwh_gwh_en_plus'])} GWh par an</b> en 2030 par rapport à la moyenne
  des autres systèmes : l'aération tourne jour et nuit. Il faut un réseau fiable et un groupe électrogène :
  une panne d'aération de quelques heures peut tuer le bassin.</div>
  <div class="carte alerte"><b>Savoir-faire</b> : suivre l'oxygène, le TAN, le nitrite, le volume de
  floc et le pH chaque jour ; ajouter bicarbonate et carbone au besoin. Former des techniciens fait partie
  du plan.</div>
</section>

<section>
  <div class="sur">Sources et limites</div>
  <h2>D'où viennent ces chiffres</h2>
  <ul class="src">{src}</ul>
  <div class="carte alerte">Le biofloc est un scénario simulé (un bassin de 100 m³, sans incident) ; les
  autres systèmes reposent sur des valeurs publiées centrales. La moyenne des 4 autres pèse autant
  l'étang non aéré que le RAS aéré. Médicaments et maladies ne sont pas chiffrés. Le prix du
  probiotique est une hypothèse. À confirmer par un pilote en Algérie avant de généraliser.</div>
</section>

<div id="tip"></div>
<script>
const tip = document.getElementById('tip');
document.querySelectorAll('[data-tip]').forEach(el => {{
  el.addEventListener('mousemove', e => {{ tip.textContent = el.dataset.tip; tip.style.opacity = 1;
    tip.style.left = (e.clientX + 14) + 'px'; tip.style.top = (e.clientY + 14) + 'px'; }});
  el.addEventListener('mouseleave', () => tip.style.opacity = 0);
}});
</script>
</body></html>
"""


def main() -> None:
    d = calculer()
    (ICI / "presentation_gains_2030.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
    (ICI / "presentation_gains_2030.html").write_text(page(d), encoding="utf-8")
    print("écrit :", ICI / "presentation_gains_2030.html")


if __name__ == "__main__":
    main()
