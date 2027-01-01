"""Construit le rapport technique du moteur Python.

    python rapport/construire.py

Lit les référentiels du dépôt et les chiffres déjà mesurés (SCENARIOS_EXEMPLES.md,
REFERENTIEL_PARAMETRES.md), puis écrit ``rapport/RAPPORT_BFTSIM.html`` : un seul fichier,
polices comprises, lisible sans réseau. Ne lance aucune simulation.

Ce rapport ne parle que du moteur Python : ni app mobile, ni site web, ni API.
"""
from __future__ import annotations

import base64
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
sys.path[:0] = [str(RACINE), str(RACINE / "guide")]

import construire as g  # noqa: E402  (guide/construire.py : lecture des référentiels)

from bftsim3 import limites  # noqa: E402

MOIS = g.MOIS


# Les pastilles d'état, dessinées plutôt qu'en émojis : même trait que le reste du document.
TRAIT = ('<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">')
ICONES = {
    "✅": TRAIT + '<circle cx="8" cy="8" r="6.4"/><path d="M5.2 8.3 7.2 10.4 10.9 5.9"/></svg>',
    "🟡": TRAIT + '<circle cx="8" cy="8" r="6.4"/><path d="M8 1.6a6.4 6.4 0 0 1 0 12.8z" fill="currentColor" stroke="none"/></svg>',
    "❌": TRAIT + '<circle cx="8" cy="8" r="6.4"/><path d="m5.6 5.6 4.8 4.8M10.4 5.6l-4.8 4.8"/></svg>',
    "⬜": TRAIT + '<circle cx="8" cy="8" r="6.4" stroke-dasharray="2 2.6"/></svg>',
    "⚙️": TRAIT + '<path d="M2.6 5.2h10.8M2.6 10.8h10.8"/><circle cx="6" cy="5.2" r="1.7" fill="var(--canvas)"/>'
          '<circle cx="10.4" cy="10.8" r="1.7" fill="var(--canvas)"/></svg>',
    "📐": TRAIT + '<rect x="3.2" y="7.1" width="9.6" height="6.4" rx="1.4"/><path d="M5.7 7.1V5.3a2.3 2.3 0 0 1 4.6 0v1.8"/></svg>',
}


def pastille(signe: str, classe: str = "") -> str:
    """Le symbole d'état d'un paramètre ou d'une formule, en icône."""
    return f'<span class="pu {classe}">{ICONES.get(signe, signe)}</span>'


SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻¹²³", "0123456789-123")
SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
SIGNES = {"·": r"\cdot ", "×": r"\times ", "±": r"\pm ", "≤": r"\le ", "≥": r"\ge ",
          "≠": r"\ne ", "≈": r"\approx ", "→": r"\to ", "…": r"\ldots ", "%": r"\%",
          "°": r"^\circ ", "π": r"\pi ", "τ": r"\tau ", "Σ": r"\Sigma ", "Δ": r"\Delta ",
          "α": r"\alpha ", "β": r"\beta ", "μ": r"\mu ", "ρ": r"\rho ", "σ": r"\sigma ",
          "«": '\\text{"}', "»": '\\text{"}' , "−": "-", "–": "-", "³": "^{3}", "²": "^{2}"}
FONCTIONS = {"min", "max", "ln", "log", "exp", "sin", "cos", "tan", "abs", "sqrt", "mod"}
MATHS = set("=+-*/()[]<>;:,.^_ ")


def mot(m: str) -> str:
    """Un nom dans une formule : fonction, variable d'une lettre, sigle ou mot français."""
    if m in FONCTIONS:
        return "\\operatorname{" + m + "}"
    if len(m) == 1:
        return m if m.isascii() else "\\text{" + m + "}"
    if m.isascii() and " " not in m and "’" not in m and "'" not in m:
        return "\\mathrm{" + m + "}"
    return "\\text{" + m + "}"


def accolades(s: str) -> str:
    """``^(a + b)`` → ``^{a + b}`` : sans cela l'exposant ne tient que sur la parenthèse."""
    out, i = [], 0
    while i < len(s):
        if s[i] in "^_" and i + 1 < len(s) and s[i + 1] == "(":
            k, prof = i + 2, 1
            while k < len(s) and prof:
                prof += (s[k] == "(") - (s[k] == ")")
                k += 1
            out.append(s[i] + "{" + accolades(s[i + 2:k - 1]) + "}")
            i = k
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def latex(s: str) -> str:
    """La formule du référentiel en LaTeX. Chaîne vide si ce n'est pas une formule."""
    s = s.replace("`", "").replace("**", "").replace("\\sqrt", "√").strip()
    # Une formule porte un signe de calcul, ou commence par une fonction : « max(0 ; N) ».
    appel = re.match(r"(max|min|exp|ln|log|abs|somme)\s*\(", s)
    if (not any(c in s for c in "=+·/^") and not appel) or s.startswith("voir "):
        return ""
    s = re.sub(r"[₀-₉]+", lambda m: "_{" + m[0].translate(SUB) + "}", s)
    s = re.sub(r"[⁰-⁹⁻¹²³]+", lambda m: "^{" + m[0].translate(SUP) + "}", s)
    s = re.sub(r"√\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)", lambda m: "\\sqrt{" + m[1] + "}", s)
    s = re.sub(r"(\d),(\d)", r"\1{,}\2", s)
    s = accolades(s)
    out: list[str] = []

    def pose(bloc: str) -> None:
        """Après ^ ou _, ce qui suit doit tenir dans des accolades."""
        if bloc in "{}" or not (out and out[-1] in ("^", "_")):
            out.append(bloc)
        else:
            out.append("{" + bloc + "}")

    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":  # une commande déjà écrite, comme \sqrt : la laisser passer entière
            j = i + 1
            while j < len(s) and s[j].isalpha():
                j += 1
            pose(s[i:j])
            i = j
        elif c in SIGNES and not c.isdigit():
            pose(SIGNES[c])
            i += 1
        elif c.isalpha():
            j = i
            while j < len(s) and (s[j].isalpha() and s[j] not in SIGNES or s[j] in "’'"
                                  or (s[j] == " " and j + 1 < len(s) and s[j + 1].isalpha()
                                      and s[j + 1] not in SIGNES)):
                j += 1
            pose(mot(s[i:j]))
            i = j
        elif c.isdigit():
            j = i
            while j < len(s) and (s[j].isdigit() or s[j:j + 3] == "{,}"):
                j += 3 if s[j] == "{" else 1
            pose(s[i:j])
            i = j
        elif c == " ":
            suite = s[i + 1] if i + 1 < len(s) else ""
            avant = out[-1] if out else ""
            colle = (avant.endswith("}") or avant[-1:].isalnum()) and (suite.isalnum() or suite == "\\")
            out.append("\\ " if colle else " ")
            i += 1
        else:
            pose(c if c in MATHS or c in "{}" else "\\text{" + c + "}")
            i += 1
    tex = re.sub(r"\\?\s*;\s*", r"\\;;\\;", "".join(out)).strip()
    # « K_O₂ » ou « k_H_XF » donnent deux indices de suite : les réunir en un seul.
    groupe = r"((?:[^{}]|\{[^{}]*\})*)"
    for _ in range(3):
        tex = re.sub("_\\{" + groupe + "\\}_\\{" + groupe + "\\}", r"_{\1\\,\2}", tex)
    return tex


# Les formules de l'interface Streamlit (R), de l'app mobile et des sites web (S, V) sont
# laissées de côté : ce rapport ne traite que le moteur de calcul.
HORS_MOTEUR = ("R", "S", "V")


def formules_py() -> tuple[list[dict[str, str]], list[list[str]]]:
    t = g.lire("REFERENTIEL_FORMULES.md")
    t = t[t.index("## 3. Les formules"):t.index("## 5. Équations")]
    out, groupes, lettre, titre, fichier, tete = [], [], "", "", "", []
    for li in t.splitlines():
        if m := re.match(r"### ([A-Z])\. (.+)", li):
            lettre, titre = m[1], re.sub(r" \(.*\)$", "", m[2])
            if lettre not in HORS_MOTEUR:
                groupes.append([lettre, titre])
        elif m := re.match(r"Fichiers? `([^`]+)`", li):
            fichier = m[1].rsplit("/", 1)[-1]
        elif li.startswith("| N° |"):
            tete = g.cellules(li)
        elif re.match(r"\| [A-Z]\d+[a-z]? \|", li) and lettre not in HORS_MOTEUR:
            c = dict(zip(tete, g.cellules(li)))
            out.append({"n": c["N°"], "t": g.md(c["Ce qui est calculé"]), "f": g.md(c["Formule"]),
                        "x": latex(c["Formule"]),
                        "v": pastille(c["Verdict"]), "l": f'{fichier} {c.get("Lignes", "")}'.strip(), "p": titre})
    return out, groupes


def scenarios() -> list[list[str]]:
    t = g.lire("SCENARIOS_EXEMPLES.md")
    t = t[t.index("## Résultats attendus"):]
    out = []
    for li in t.splitlines():
        if li.startswith("| ") and not li.startswith("| Scénario") and "---" not in li:
            c = g.cellules(li)
            if len(c) == 7:
                out.append([g.md(x) for x in c])
    return out


def essais() -> list[list[str]]:
    d = json.loads((RACINE / "guide" / "donnees.json").read_text(encoding="utf-8"))
    out = []
    for e in d["essais"]:
        ecart = 100 * (e["c"] - e["m"]) / e["m"]
        out.append([f'<a href="{e["l"]}">{g.md(e["s"])}</a>', g.md(e["d"]),
                    f'{e["m"]:.1f} g'.replace(".", ","), f'{e["c"]:.1f} g'.replace(".", ","),
                    f'{ecart:+.0f} %'.replace(".", ",")])
    return out


def manques() -> list[list[str]]:
    """Les paramètres de systemes.py qu'aucune fiche ne décrit, relevés par outils/inventaire.py."""
    import ast
    src = (RACINE / "bftsim3" / "systemes.py").read_text(encoding="utf-8")
    deja = {m.rsplit(".", 1)[-1] for m in re.findall(r"(?m)^#### `([^`]+)`",
                                                     g.referentiel())}
    out = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.ClassDef) and n.name == "Hypotheses":
            for c in n.body:
                if isinstance(c, ast.AnnAssign) and c.value is not None and c.target.id not in deja:
                    v = ast.literal_eval(c.value) if isinstance(c.value, ast.Tuple) else (ast.unparse(c.value),)
                    out.append([f"<code>{c.target.id}</code>",
                                " / ".join(str(x).replace(".", ",") for x in v),
                                f"systemes.py {c.lineno}"])
    return out


def fiche(p: dict[str, str]) -> str:
    li = [f'<p class="r">{p["r"]}</p>', f'<p><b>Valeur</b> {p["v"]}</p>']
    if p["pl"]:
        li.append(f'<p><b>Plage publiée</b> {p["pl"]}</p>')
    if p["ref"]:
        li.append(f'<p><b>Référence</b> {p["ref"]}</p>')
    if p["av"]:
        li.append(f'<p class="sv">{p["av"]}</p>')
    return "".join(li)


def main() -> None:
    fo, gr = formules_py()
    pa = g.parametres()
    var = g.variables()
    lus, web, n_web = g.biblio()
    sens = g.sensibilite()
    etats = {"✅": ("Dans la plage publiée", "ok"), "🟡": ("Proche, ou preuve partielle", "part"),
             "❌": ("Hors de la plage publiée", "hors"), "⬜": ("Aucune valeur publiée trouvée", "sans"),
             "⚙️": ("Réglage ou saisie", "reg"), "📐": ("Constante", "cst")}
    compte = {s: sum(p["s"] == s for p in pa) for s in etats}
    commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "bftsim3"], cwd=RACINE,
                            capture_output=True, text=True).stdout.strip() or "inconnue"
    j = date.today()
    points = [x for x in limites.LIMITES if x[0] != "Pas encore vérifié sur un vrai bassin"]
    mq = manques()
    sources = ([{"t": re.sub(r"<[^>]+>", "", x)[:90], "h": x, "o": "lu en entier"}
                for x in re.findall(r"<li[^>]*>(.*?)</li>", lus, re.S)]
               + [{"t": re.sub(r"<[^>]+>", "", x)[:90], "h": x, "o": "vu en résumé"}
                  for x in re.findall(r"<li[^>]*>(.*?)</li>", web, re.S)])
    d = {
        "formules": fo, "groupes": gr,
        "params": [{"n": p["n"], "s": pastille(p["s"], etats[p["s"]][1]), "c": etats[p["s"]][1],
                    "h": fiche(p), "e": p["s"]} for p in pa],
        "etats": [{"s": s, "i": pastille(s, c), "t": t, "c": c, "n": compte[s]} for s, (t, c) in etats.items()],
        "vars": [{"n": v[0], "h": f'<p><b>Unité</b> {v[1]}</p><p>{v[2]}</p>'
                       f'<p><b>Au départ</b> {v[3]}</p>'} for v in var],
        "sources": sources,
        "html": {
            "resultats": g.table(["Scénario", "Poids final", "Survie", "FCR distribué", "O₂ min",
                                  "MES max", "Marge"], scenarios(), droite=(1, 2, 3, 4, 5, 6))
                         + "<p>Mesuré le 1er janvier 2027 avec <code>outils/mesurer_chiffres.py</code>, "
                           "programme d’aliments FAO. Avec l’aliment du modèle : 448 g et 1 473 de marge.</p>",
            "essais": g.table(["Essai publié", "Conditions", "Mesuré", "Calculé", "Écart"], essais(),
                              droite=(2, 3, 4))
                      + "<p>Chaque essai reçoit la quantité d’aliment donnée par ses auteurs. "
                        "Commande : <code>python outils/controle_croissance.py</code>.</p>",
            "limites": "".join(f"<h3>{t}</h3><p>{x}</p>" for t, x in points),
            "manques": g.table(["Paramètre", "Bas / moyen / haut", "Où"], mq)
                       + "<p>Ces valeurs décident de la comparaison entre biofloc, RAS et étang. "
                         "Elles ont leurs sources dans <code>REFERENTIEL_RAS_ETANG.md</code>, mais pas "
                         "de fiche : elles échappent au compte des paramètres et à l’échelle de preuve.</p>",
            "sensibilite": g.table(["Paramètre", "Au bas de sa plage", "En haut"],
                                   [[x["t"], f'{x["a"]:.0f} g', f'{x["b"]:.0f} g'] for x in sens[:12]],
                                   droite=(1, 2)),
        },
    }
    n_src = len(sources)
    rempl = {
        "VERSION": commit, "DATE": f"{j.day} {MOIS[j.month - 1]} {j.year}",
        "N_FOR": str(len(fo)), "N_PAR": str(len(pa)), "N_VAR": str(len(var)),
        "N_LIM": str(len(points)), "N_SRC": str(n_src),
        "N_OK": str(compte["✅"]), "N_PART": str(compte["🟡"]), "N_SANS": str(compte["⬜"]),
        "P_OK": f'{100 * compte["✅"] / len(pa):.0f}', "P_PART": f'{100 * compte["🟡"] / len(pa):.0f}',
        "P_SANS": f'{100 * compte["⬜"] / len(pa):.0f}',
    }
    corps = (ICI / "contenu.html").read_text(encoding="utf-8")
    corps = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: rempl[m[1]], corps)
    corps = g.insecables(corps)
    pol = RACINE / "guide" / "polices"
    polices = "".join(
        f'@font-face{{font-family:"{nom}";src:url({g.b64(pol / f, "font/woff2")}) format("woff2");'
        f"font-weight:200 900;font-display:swap}}"
        for nom, f in (("Source Serif 4", "source-serif-4-latin-wght-normal.woff2"),
                       ("Hanken Grotesk", "hanken-grotesk-latin-wght-normal.woff2")))
    kt = ICI / "katex"
    kcss = re.sub(r"@font-face\{[^}]*\}", "", kt.joinpath("katex.min.css").read_text(encoding="utf-8"))
    kcss = "".join(
        f'@font-face{{font-family:"{f.stem.split("-")[0]}";'
        f'src:url({g.b64(f, "font/woff2")}) format("woff2");'
        f'font-weight:{700 if "Bold" in f.stem else 400};'
        f'font-style:{"italic" if "Italic" in f.stem else "normal"};font-display:swap}}'
        for f in sorted(kt.glob("fonts/*.woff2"))) + kcss
    kjs = kt.joinpath("katex.min.js").read_text(encoding="utf-8")
    js = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Référentiel BFTSim</title>
<style>{polices}{kcss}{(ICI / 'style.css').read_text(encoding='utf-8')}</style></head><body>
<header><span class="marque">BFTSim <span>référentiel du moteur</span></span>
<nav class="modes" role="tablist" aria-label="Mode de lecture">
<button role="tab" data-mode="ensemble" aria-selected="true">Vue d’ensemble</button>
<button role="tab" data-mode="detail" aria-selected="false">Détail</button>
<button role="tab" data-mode="presentation" aria-selected="false">Présentation</button></nav>
<button class="bt" id="imp">Imprimer</button></header>
<main>{corps}</main>
<script>{kjs}</script><script>window.D={js}</script>
<script>{(ICI / 'rapport.js').read_text(encoding='utf-8')}</script></body></html>"""
    sortie = ICI / "RAPPORT_BFTSIM.html"
    sortie.write_text(page, encoding="utf-8")
    print(f"{sortie.name} : {sortie.stat().st_size / 1e6:.1f} Mo, {len(fo)} formules, "
          f"{len(pa)} paramètres, {len(var)} variables, {len(mq)} manques")


if __name__ == "__main__":
    main()
