"""Construit le guide interactif pour les centres de recherche.

    python guide/construire.py

Lit les référentiels du dépôt et les listes du code (limites, repères, protocoles), puis écrit
``guide/GUIDE_BFTSIM.html`` : un seul fichier, images et polices comprises, lisible sans réseau.
Le relancer après chaque changement des référentiels. Ne lance aucune simulation.
"""
from __future__ import annotations

import base64
import html
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
sys.path[:0] = [str(RACINE), str(ICI)]

from scipy.stats import t as student  # noqa: E402

import fiches  # noqa: E402
from bftsim3 import calage, limites, strategie, terrain  # noqa: E402

MOIS = ("janvier février mars avril mai juin juillet août septembre octobre novembre décembre").split()


def referentiel() -> str:
    """Le référentiel des paramètres, relu depuis ses chapitres (`referentiel/`)."""
    sys.path[:0] = [str(RACINE)]
    from outils import referentiel as r
    return r.texte()


def lire(nom: str) -> str:
    return (RACINE / nom).read_text(encoding="utf-8")


def md(s: str) -> str:
    """Markdown en ligne → HTML : code, gras, liens."""
    s = html.escape(s.strip(), quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://(?:[^()\s]|\([^()\s]*\))+)\)", r'<a href="\2">\1</a>', s)
    return re.sub(r'(?<!["\'>])(https?://[^\s<)]+)', r'<a href="\1">\1</a>', s)


def insecables(s: str) -> str:
    """Espace insécable devant « : ; ? ! % » et dans les guillemets, hors des balises."""
    def texte(t: str) -> str:
        t = re.sub(r" (?=[:;?!%»](?:\s|$|[.,)<]))", "\u00a0", t)
        return t.replace("« ", "«\u00a0")
    return "".join(x if x.startswith("<") else texte(x) for x in re.split(r"(<[^>]+>)", s))


def cellules(ligne: str) -> list[str]:
    return [c.strip() for c in ligne.strip().strip("|").split(" | ")]


def table(entetes: list[str], lignes: list[list[str]], droite: tuple[int, ...] = ()) -> str:
    def cl(i: int) -> str:
        return ' class="c"' if i in droite else ""
    th = "".join(f"<th{cl(i)}>{e}</th>" for i, e in enumerate(entetes))
    tr = "".join("<tr>" + "".join(f"<td{cl(i)}>{c}</td>" for i, c in enumerate(li)) + "</tr>" for li in lignes)
    return f'<div class="tab"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def _latex(formule: str) -> str:
    """La formule en LaTeX, par la même mise en forme que le rapport."""
    import importlib.util
    chemin = RACINE / "rapport" / "construire.py"
    if not hasattr(_latex, "_f"):
        sp = importlib.util.spec_from_file_location("_rap", chemin)
        mod = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(mod)
        _latex._f = mod.latex
    try:
        return _latex._f(formule)
    except Exception:
        return ""


def formules() -> tuple[list[dict[str, str]], list[list[str]]]:
    t = lire("REFERENTIEL_FORMULES.md")
    t = t[t.index("## 3. Les formules"):t.index("## 5. Équations")]
    out, groupes, titre, tete = [], [], "", []
    for li in t.splitlines():
        if m := re.match(r"### ([A-Z])\. (.+)", li):
            titre = m[2]
            groupes.append([m[1], re.sub(r" \(.*\)$", "", titre).replace("`", "")])
        elif li.startswith("| N° |"):
            tete = cellules(li)
        elif re.match(r"\| [A-Z]\d+[a-z]? \|", li):
            c = dict(zip(tete, cellules(li)))
            assert len(cellules(li)) == len(tete), li
            code = c.get("Lignes") or c.get("Fichier", "")
            out.append({"n": c["N°"], "t": md(c["Ce qui est calculé"]), "f": md(c["Formule"]),
                        "x": _latex(c["Formule"]),
                        "v": md(c["Verdict"]) + ".", "l": md(code), "p": titre})
    return out, groupes


def parametres() -> list[dict[str, str]]:
    t = referentiel()
    t = t[t.index("## 3. Fiches"):t.index("## 7. Page Stratégie")]
    out = []
    for f in re.split(r"(?m)^#### ", t)[1:]:
        m = re.match(r"`([^`]+)` (\S+)", f)
        champ = dict(re.findall(r"(?m)^- \*\*([^*]+?)\s?:\*\* (.+)$", f))
        out.append({"n": m[1], "s": m[2], "r": md(champ["À quoi il sert"]), "v": md(champ["Valeur dans l'app"]),
                    "pl": md(champ.get("Plage publiée", "")), "ref": md(champ.get("Référence", "")),
                    "av": md(champ.get("À savoir", ""))})
    return out


def variables() -> list[list[str]]:
    t = referentiel()
    t = t[t.index("## 4. Variables"):t.index("## 5. Constantes")]
    return [[md(c) for c in cellules(li)[:4]] for li in t.splitlines() if li.startswith("| `")]


def sensibilite() -> list[dict[str, object]]:
    noms = {"b_e": "Entretien selon le poids", "b_p": "Perte de protéines selon le poids", "b_F": "Ingestion selon le poids",
            "DE_pellet_sp": "Énergie digestible de l’aliment", "k_p": "Protéine gardée", "k_g": "Rendement de croissance",
            "PD_fish": "Protéines du corps", "a_F": "Ingestion maximale", "feed_frac": "Ration (part de la table)",
            "t_c": "Température", "ADC_DM_feed": "Digestibilité de l’aliment", "cp_scale": "Protéines de l’aliment",
            "Y_H": "Rendement des bactéries", "a_E": "Énergie d’entretien", "volume_m3": "Volume du bassin",
            "f_prot_floc": "Protéine utile du floc", "DENS_50": "Effet de la densité", "a_P": "Perte de protéines",
            "k_La_20": "Puissance d’aération", "w0_g": "Poids de départ", "day_length_h": "Durée du jour"}
    t = referentiel()
    t = t[t.index("### 2.5"):t.index("### 2.6")]
    out = []
    for li in t.splitlines():
        m = re.match(r"\| `(\w+)\.(\w+)` \| .*?→ ([\d,]+) g \| .*?→ ([\d,]+) g \| (.*) \|", li)
        if m and m[2] in noms and m[1] != "pilot":
            a, b = (float(x.replace(",", ".")) for x in (m[3], m[4]))
            out.append({"t": noms[m[2]], "a": a, "b": b, "r": "⚙️" in m[5]})
    return sorted(out, key=lambda x: -abs(x["a"] - x["b"]))


def biblio() -> tuple[str, str, int]:
    t = referentiel()
    t = t[t.index("### 10.1"):]
    lus, web = t.split("### 10.2 Recherche web")
    n_lus = sorted(re.findall(r"(?m)^(\d+)\. (.+)$", lus), key=lambda x: int(x[0]))
    n_web = re.findall(r"(?m)^(\d+)\. (.+)$", web.split("\n#")[0])
    return ("<ol>" + "".join(f'<li value="{n}">{md(x)}</li>' for n, x in n_lus) + "</ol>",
            "<ol>" + "".join(f"<li>{md(x)}</li>" for _, x in n_web) + "</ol>", len(n_web))


def mesures() -> str:
    p = calage.PROTOCOLES
    sem = {1: "1 fois par semaine", 2: "2 fois par semaine", 3: "3 fois par semaine", 7: "chaque jour"}
    lignes = [["Température, O₂, pH", "chaque jour", "chaque jour", "chaque jour",
               "Sonde étalonnée. Le matin, avant l’aération renforcée : c’est l’oxygène le plus bas."],
              ["Aliment distribué, morts", "chaque jour", "chaque jour", "chaque jour",
               "Peser l’aliment réellement donné. Retirer les morts tout de suite."]]
    for cle, nom, com in (("tan", "TAN et nitrite", "En azote (N). Un kit en ion entier se convertit, voir l’annexe D."),
                          ("no3", "Nitrate et phosphate", "En azote et en phosphore."),
                          ("alk", "Alcalinité", "Titrage au point de virage, vers pH 4,5. En mg CaCO₃/L."),
                          ("tss", "MES et cône Imhoff", "MES : filtration, séchage à 105 °C, pesée. Le cône seul ne suffit pas.")):
        lignes.append([nom, *(sem[len(p[k][cle])] for k in ("allege", "standard", "intensif")), com])
    lignes.append(["Pesée", *(f"tous les {p[k]['pesee_j']} jours" for k in ("allege", "standard", "intensif")),
                   "30 poissons ou plus par bac."])
    lignes += [["Aérateur (k_La)", "avant l’essai"] + ["avant l’essai"] * 2 + ["Une mesure en eau claire, puis une en biofloc si possible."],
               ["Composition de l’aliment, du floc et du poisson", *["début et fin"] * 3,
                "Protéines, lipides, cendres. C’est la clé pour connaître la part du floc."],
               ["Électricité et eau ajoutée", *["chaque semaine"] * 3, "Un compteur par bac, ou par traitement."]]
    return table(["Mesure", "Allégé", "Standard", "Intensif", "Méthode"], lignes)


def reperes() -> str:
    r = terrain.reperes()
    out = []
    for cle in ("o2", "nh3_libre", "no2", "no3", "ph", "temp", "alk", "tss", "co2"):
        x = r[cle]
        def f(v: float) -> str:
            return f"{v:.3g}".replace(".", ",")
        s = (f"hors de {f(x['bas'])} à {f(x['haut'])}" if x["bas"] is not None and x["haut"] is not None
             else f"sous {f(x['bas'])}" if x["bas"] is not None else f"au-dessus de {f(x['haut'])}")
        out.append([x["libelle"], f"{s} {x['unite']}".strip(), x["source"][0].upper() + x["source"][1:]])
    return table(["Grandeur", "Alerte", "D’où vient ce repère"], out)


def donnees() -> dict[str, object]:
    fo, gr = formules()
    pa = parametres()
    d = json.loads((ICI / "donnees.json").read_text(encoding="utf-8"))
    sens = {"✅": ("Dans la plage publiée", "#788C5D"), "🟡": ("Proche, ou preuve partielle", "#C9A24B"),
            "❌": ("Hors de la plage publiée", "#A8472A"), "⬜": ("Aucune valeur publiée trouvée", "#D97757"),
            "⚙️": ("Réglage ou saisie", "#6A9BCC"), "📐": ("Constante", "#8C8A80")}
    d["preuve"] = [{"s": s, "t": t, "c": c, "n": sum(p["s"] == s for p in pa)} for s, (t, c) in sens.items()]
    assert sum(x["n"] for x in d["preuve"]) == len(pa)
    reg = strategie.defaut()
    unites = strategie.par_kg(strategie.REF_DEFAUT, reg["indices"])
    # Besoins pour 1 000 t de chaque répartition : ils sont proportionnels aux tonnes.
    d["national"] = [{"t": re.sub(r"^[A-Z]\. ", "", nom), "mix": {strategie.NOMS[k]: v for k, v in mix.items() if v},
                      **{k: b[k] for k in ("aliment_t", "usines", "alevins_m", "gwh", "eau_mm3", "volume_m3",
                                           "surface_ha", "cout_kg")}}
                     for nom, mix in reg["mixes"].items()
                     for b in [strategie.besoins(1000.0, mix, unites, reg, strategie.REF_DEFAUT)]]
    d["fiches"] = fiches.apercu()
    d.update(formules=fo, groupes=gr, params=pa, sens=sensibilite(),
             protocoles={k: {a: b for a, b in x.items() if a != "libelle"} for k, x in calage.PROTOCOLES.items()},
             t=[round(float(student.ppf(.975, n) + student.ppf(.8, n)), 4) for n in range(1, 61)])
    return d


def b64(p: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def main() -> None:
    d = donnees()
    lus, web, n_web = biblio()
    commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "bftsim3"], cwd=RACINE,
                            capture_output=True, text=True).stdout.strip() or "inconnue"
    j = date.today()
    ras = [["RAS aéré", "32 à 46 kg/m³", "0,89 à 0,96", "1,27 à 2,35", "Gullian-Klanian 2013 ; Kim et al. 2020"],
           ["Étang aéré", "9,6 à 20 t/ha", "0,91 à 0,97", "1,1 à 1,76", "Sultana 2017 ; Roy 2026 ; El-Sayed 2013"],
           ["Étang non aéré", "5,8 à 10,2 t/ha", "0,87 à 0,98", "0,6 à 1,94",
            "Salger 2020 ; Bahnasawy 2003 ; Roy 2026. Les valeurs sous 1 viennent d’étangs fertilisés, où le poisson mange aussi la nourriture naturelle."]]
    var = variables()
    xlsx = fiches.classeur()
    (ICI / "FICHES_BFTSIM.xlsx").write_bytes(xlsx)
    # Le premier point des limites décrit l'étape du projet : le chapitre 5 la traite en entier.
    points = [x for x in limites.LIMITES if x[0] != "Pas encore vérifié sur un vrai bassin"]
    rempl = {
        "VERSION": commit, "DATE": f"{j.day} {MOIS[j.month - 1]} {j.year}", "N_FOR": str(len(d["formules"])),
        "N_PAR": str(len(d["params"])), "N_VAR": str(len(var)), "N_LIM": str(len(points)), "N_WEB": str(n_web),
        "LIMITES": "".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in points),
        "MESURES": mesures(), "REPERES": reperes(), "BIB_LUS": lus, "BIB_WEB": web,
        "VARIABLES": table(["Variable", "Unité", "Sens", "Départ"], var),
        "RAS": table(["Système", "Récolte", "Survie", "Indice de conversion", "Sources"], ras),
        "ALGERIE": (ICI / "algerie.html").read_text(encoding="utf-8"),
        "CALENDRIER": table(["Phase", "Quand", "Actions", "Ce que l’on suit"],
                            [[re.sub(r"^\d\. ", "", x["phase"]), x["quand"],
                              x["actions"].replace("Choisir A, B ou C selon", "Choisir la répartition des systèmes selon"),
                              x["indicateur"]]
                             for x in strategie.defaut()["feuille"]]),
        "MECA": "".join(f"<div><b>{x['t']}</b><p>{x['d']}</p></div>" for x in d["meca"]),
        "N_FICHES": str(len(fiches.FICHES)),
        "XLSX": "data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,"
                + base64.b64encode(xlsx).decode(),
        "SVG_CHAINE": (ICI / "chaine.svg").read_text(encoding="utf-8"),
        "SVG_BASSIN": (ICI / "bassin.svg").read_text(encoding="utf-8"),
        "SVG_COUV": (ICI / "couverture.svg").read_text(encoding="utf-8"),
    }
    corps = (ICI / "contenu.html").read_text(encoding="utf-8")
    corps = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: rempl[m[1]], corps)
    corps = insecables(corps)
    corps = re.sub(r"\{\{img:([\w-]+)\}\}", lambda m: b64(ICI / f"images/{m[1]}.webp", "image/webp"), corps)
    kt = RACINE / "rapport" / "katex"
    kcss = re.sub(r"@font-face\{[^}]*\}", "", kt.joinpath("katex.min.css").read_text(encoding="utf-8"))
    kcss = "".join(
        f'@font-face{{font-family:"{f.stem.split("-")[0]}";'
        f'src:url({b64(f, "font/woff2")}) format("woff2");'
        f'font-weight:{700 if "Bold" in f.stem else 400};'
        f'font-style:{"italic" if "Italic" in f.stem else "normal"};font-display:swap}}'
        for f in sorted(kt.glob("fonts/*.woff2"))) + kcss
    kjs = kt.joinpath("katex.min.js").read_text(encoding="utf-8")
    polices = "".join(
        f'@font-face{{font-family:"{nom}";src:url({b64(ICI / "polices" / f, "font/woff2")}) format("woff2");'
        f"font-weight:200 900;font-display:swap}}"
        for nom, f in (("Source Serif 4", "source-serif-4-latin-wght-normal.woff2"),
                       ("Hanken Grotesk", "hanken-grotesk-latin-wght-normal.woff2")))
    logo = b64(ICI / "images/logo.webp", "image/webp")
    d = json.loads(json.dumps(d), object_hook=lambda o: {k: insecables(x) if isinstance(x, str) and k not in "lns"
                                                         else x for k, x in o.items()})
    js = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Guide BFTSim</title><link rel="icon" href="{logo}">
<style>{polices}{kcss}{(ICI / 'style.css').read_text(encoding='utf-8')}</style></head><body>
<header class="haut"><button class="bt" id="menu" aria-expanded="false">Sommaire</button>
<a class="marque" href="#accueil"><img src="{logo}" alt=""><span>BFTSim</span></a><span class="esp"></span>
<button class="bt" id="ch">Rechercher</button><button class="bt imp">Imprimer</button><div class="avance"></div></header>
<div class="page"><nav class="som" aria-label="Sommaire"></nav><main>{corps}</main></div>
<footer><p>Les photos sont des illustrations. Elles ne montrent pas une ferme partenaire.</p>
<p>Construit depuis la version {commit} du code. Guide indépendant, sans lien avec Anthropic.</p></footer>
<dialog aria-label="Rechercher dans le guide"><form><label class="sr" for="q">Mot à chercher</label>
<input type="search" id="q" placeholder="Un mot, une formule, un paramètre"><button type="button" class="bt" id="ferme">Fermer</button></form>
<div id="res"></div></dialog>
<script>{kjs}</script><script>window.DONNEES={js}</script><script>{(ICI / 'guide.js').read_text(encoding='utf-8')}</script></body></html>"""
    sortie = ICI / "GUIDE_BFTSIM.html"
    sortie.write_text(page, encoding="utf-8")
    print(f"{sortie.name} : {sortie.stat().st_size / 1e6:.1f} Mo, {len(d['formules'])} formules, "
          f"{len(d['params'])} paramètres, {len(var)} variables")


if __name__ == "__main__":
    main()
