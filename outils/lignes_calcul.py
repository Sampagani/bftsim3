# -*- coding: utf-8 -*-
"""Relève les lignes de calcul du code et les compare au référentiel des formules.

Ne lance aucune simulation : le fichier est lu, pas exécuté.

    python outils/lignes_calcul.py            # le compte, et ce qui n'est pas documenté
    python outils/lignes_calcul.py --ecrire   # réécrit REFERENTIEL_FORMULES_LIGNES.md
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PAQUET = RACINE / "bftsim3"
ANNEXE = RACINE / "REFERENTIEL_FORMULES_LIGNES.md"
DOSSIER_LIGNES = RACINE / "referentiel" / "lignes"
FORMULES = RACINE / "REFERENTIEL_FORMULES.md"

# Les fichiers d'interface, de compte et de réseau ne font pas partie du moteur.
HORS_MOTEUR = {
    "admin.py", "api.py", "api_dashboard.py", "app.py", "comptes.py", "dashboard.py",
    "dashboard_advanced.py", "guide.py", "jobs.py", "journal_mobile.py", "libelles.py",
    "limite.py", "reglages_web.py", "store.py", "suivi.py", "recherche.py",
}
# Opérations qui font vraiment un calcul.
ARITH = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow)
FONCTIONS = {"min", "max", "sum", "abs", "round", "pow"}
# Ces fonctions vérifient un nombre, elles n'en calculent pas : un garde-fou n'est pas une formule.
VERIFICATIONS = {"isfinite", "isnan", "isinf", "isclose"}


# Méthodes qui rendent du texte : ce qui les suit est un assemblage de mots, pas un calcul.
METHODES_TEXTE = {"join", "strip", "rstrip", "lstrip", "format", "replace", "upper", "lower",
                  "capitalize", "title", "removeprefix", "removesuffix"}


def _texte_ou_liste(n: ast.AST) -> bool:
    """Un « + » entre deux textes, deux listes ou deux tuples : c'est un assemblage, pas un calcul."""
    if isinstance(n, ast.IfExp):
        return _texte_ou_liste(n.body) or _texte_ou_liste(n.orelse)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
        return n.func.attr in METHODES_TEXTE
    return isinstance(n, (ast.JoinedStr, ast.List, ast.Tuple, ast.ListComp, ast.Dict)) or (
        isinstance(n, ast.Constant) and isinstance(n.value, str))


def _calcule(n: ast.AST) -> bool:
    """Ce nœud fait-il une opération de calcul ?"""
    if isinstance(n, ast.BinOp) and isinstance(n.op, ARITH):
        return not (_texte_ou_liste(n.left) or _texte_ou_liste(n.right))
    if isinstance(n, ast.AugAssign) and isinstance(n.op, ARITH):
        return not _texte_ou_liste(n.value)
    if isinstance(n, ast.Call):
        f = n.func
        if isinstance(f, ast.Name) and f.id in FONCTIONS:
            return True
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "math":
            return f.attr not in VERIFICATIONS
    return False


def lignes_de_calcul(chemin: Path) -> dict[int, str]:
    """Numéro de ligne → code, pour les lignes qui calculent quelque chose.

    Le relevé se fait sur l'arbre du code, pas sur le texte : une addition écrite dans un
    message ou une valeur négative dans une liste de réglages n'est pas un calcul.
    """
    texte = chemin.read_text(encoding="utf-8")
    source = texte.splitlines()
    arbre = ast.parse(texte)
    # Une instruction écrite sur plusieurs lignes reste un seul calcul : on remonte donc du
    # nœud qui calcule à l'instruction qui le contient, et on recolle ses lignes.
    instructions: list[ast.stmt] = [n for n in ast.walk(arbre) if isinstance(n, ast.stmt)]
    out: dict[int, str] = {}
    for st in instructions:
        # Ce qui appartient en propre à l'instruction : son corps, sans les instructions
        # qu'elle contient (sinon un `def` porterait tous les calculs de sa fonction).
        enfants = {id(n) for f in ast.iter_child_nodes(st) if isinstance(f, ast.stmt)
                   for n in ast.walk(f)}
        for champ, valeur in ast.iter_fields(st):
            if isinstance(valeur, list):
                for v in valeur:
                    if isinstance(v, ast.stmt):
                        enfants.update(id(n) for n in ast.walk(v))
        if not any(_calcule(n) for n in ast.walk(st) if id(n) not in enfants):
            continue
        enfant_min = min((f.lineno for f in ast.iter_child_nodes(st) if isinstance(f, ast.stmt)),
                         default=None)
        fin = st.end_lineno or st.lineno
        if enfant_min is not None:
            fin = min(fin, enfant_min - 1)
        morceaux = [source[i - 1].strip() for i in range(st.lineno, min(fin, st.lineno + 12) + 1)]
        out[st.lineno] = "\n".join(morceaux)
    return out


def fonction_de(arbre: ast.AST, ligne: int) -> str:
    """Le nom de la fonction qui contient cette ligne, ou '' si elle est au niveau du module."""
    nom = ""
    for n in ast.walk(arbre):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.end_lineno:
            if n.lineno <= ligne <= n.end_lineno:
                nom = n.name
    return nom


def _annexe_texte() -> str:
    """L'annexe, qu'elle soit d'un seul tenant ou découpée dans `referentiel/lignes/`."""
    morceaux = sorted(DOSSIER_LIGNES.glob("*.md")) if DOSSIER_LIGNES.exists() else []
    if morceaux:
        return "\n".join(p.read_text(encoding="utf-8") for p in morceaux)
    return ANNEXE.read_text(encoding="utf-8") if ANNEXE.exists() else ""


def annexe_actuelle() -> dict[str, dict[str, str]]:
    """Fichier → code de la ligne → numéro de formule, tel qu'écrit aujourd'hui."""
    out: dict[str, dict[str, str]] = {}
    fichier = ""
    for li in _annexe_texte().splitlines():
        m = re.match(r"^#{2,3} \[?`?([\w.]+\.py)", li)
        if m:
            fichier = m.group(1)
            out.setdefault(fichier, {})
            continue
        if li.startswith("| ") and fichier:
            cases = [x.strip() for x in li.strip().strip("|").split(" | ")]
            # Deux formats ont existé : « ligne | n° | code » et « ligne | n° | fonction | code ».
            if len(cases) >= 3 and cases[0].isdigit():
                num = "" if cases[1].startswith("**") else cases[1]
                out[fichier][_cle(cases[-1].strip("`").replace("\\|", "|"))] = num
    return out


def _cle(code: str) -> str:
    """Un code comparable d'une version à l'autre : espaces resserrés, coupure finale enlevée."""
    return re.sub(r"\s+", " ", code.strip().rstrip("…").strip())[:120]


def plages_du_referentiel() -> dict[str, list[tuple[int, int, str]]]:
    """Fichier → (première ligne, dernière ligne, numéro de formule), lu dans le référentiel.

    C'est la source principale : une formule qui dit « lignes 33-37 » couvre ces lignes-là.
    """
    if not FORMULES.exists():
        return {}
    out: dict[str, list[tuple[int, int, str]]] = {}
    fichier = ""
    for li in FORMULES.read_text(encoding="utf-8").splitlines():
        m = re.search(r"Fichiers? `bftsim3/([\w.]+\.py)`", li) or re.search(
            r"^Fichier `([\w.]+\.py)`", li)
        if m:
            fichier = m.group(1)
            continue
        # Une ligne de formule peut nommer un autre fichier que celui du groupe :
        # « | N21 | `croissance.py` 248-279 | … ».
        c = re.match(r"\| ([A-Z]\d+[a-z]?) \| (?:`([\w.]+\.py)` )?(\d+)(?:-(\d+))? \|", li)
        if c and (fichier or c.group(2)):
            deb = int(c.group(3))
            out.setdefault(c.group(2) or fichier, []).append(
                (deb, int(c.group(4) or deb), c.group(1)))
    return out


def releve() -> list[dict[str, object]]:
    deja = annexe_actuelle()
    plages = plages_du_referentiel()
    out = []
    for chemin in sorted(PAQUET.glob("*.py")):
        if chemin.name in HORS_MOTEUR:
            continue
        texte = chemin.read_text(encoding="utf-8")
        arbre = ast.parse(texte)
        connues = deja.get(chemin.name, {})
        for ligne, code in lignes_de_calcul(chemin).items():
            # L'instruction est documentée si l'une de ses lignes, ou l'ensemble, se retrouve
            # dans l'annexe : les retours à la ligne ont pu changer depuis.
            essais = [_cle(code.replace("\n", " "))] + [_cle(x) for x in code.split("\n")]
            # Le texte du code d'abord : il reste bon même si les lignes ont bougé.
            # Les plages du référentiel ensuite, pour les formules écrites depuis.
            num = next((connues[e] for e in essais if e in connues), "")
            if not num:
                num = next((n for d, f, n in plages.get(chemin.name, []) if d <= ligne <= f), "")
            out.append({"fichier": chemin.name, "ligne": ligne,
                        "code": re.sub(r"\s+", " ", code.replace("\n", " "))[:600],
                        "fonction": fonction_de(arbre, ligne), "formule": num})
    return out


def ecrire(lignes: list[dict[str, object]]) -> None:
    """Réécrit l'annexe avec les numéros de ligne d'aujourd'hui."""
    par_fichier: dict[str, list[dict[str, object]]] = {}
    for li in lignes:
        par_fichier.setdefault(str(li["fichier"]), []).append(li)
    sans = sum(1 for li in lignes if not li["formule"])
    out = ["# Lignes de calcul du code, une par une", "",
           "Annexe de `REFERENTIEL_FORMULES.md`. Ce fichier est **écrit par "
           "`outils/lignes_calcul.py`**, qui lit le code sans le lancer.", "",
           f"- {len(lignes)} instructions de calcul dans {len(par_fichier)} fichiers du moteur.",
           f"- {len(lignes) - sans} sont rattachées à une formule du référentiel, {sans} ne le sont "
           "pas encore et portent « à documenter ».",
           "- Est comptée comme instruction de calcul toute instruction qui fait une opération "
           "(+, −, ×, ÷, puissance) ou appelle `min`, `max`, `sum`, `abs`, `round` ou `math`. "
           "Un `math.isfinite` qui vérifie un nombre, un « + » entre deux textes et un assemblage "
           "de listes n'en sont pas.",
           "- Une instruction écrite sur plusieurs lignes compte pour une, au numéro de sa "
           "première ligne.", "",
           "| Fichier | Instructions de calcul | Sans formule |", "|---|---|---|"]
    for f, v in sorted(par_fichier.items()):
        out.append(f"| [`{f}`](referentiel/lignes/{f[:-3]}.md) | {len(v)} | "
                   f"{sum(1 for x in v if not x['formule'])} |")
    DOSSIER_LIGNES.mkdir(parents=True, exist_ok=True)
    for ancien in DOSSIER_LIGNES.glob("*.md"):
        ancien.unlink()
    for f, v in sorted(par_fichier.items()):
        corps = ["", f"## `{f}`", "", "| Ligne | N° | Fonction | Code |", "|---|---|---|---|"]
        for x in sorted(v, key=lambda y: int(str(y["ligne"]))):
            code = str(x["code"]).replace("|", "\\|")
            corps.append(f"| {x['ligne']} | {x['formule'] or '**à documenter**'} | "
                         f"`{x['fonction'] or '(module)'}` | `{code}` |")
        (DOSSIER_LIGNES / f"{f[:-3]}.md").write_text("\n".join(corps).strip() + "\n",
                                                     encoding="utf-8")
    cle = "| Fichier | Instructions de calcul | Sans formule |"
    i = out.index(cle)
    entete = out[:i] + ["Le détail est dans `referentiel/lignes/`, un fichier par fichier de code.",
                        ""] + out[i:]
    ANNEXE.write_text("\n".join(entete) + "\n", encoding="utf-8")
    print(f"{ANNEXE.name} et referentiel/lignes/ réécrits : {len(lignes)} instructions, "
          f"{sans} sans formule")


def main() -> None:
    lignes = releve()
    if "--ecrire" in sys.argv:
        ecrire(lignes)
        return
    sans = [li for li in lignes if not li["formule"]]
    print(f"{len({li['fichier'] for li in lignes})} fichiers, {len(lignes)} lignes de calcul")
    print(f"{len(lignes) - len(sans)} déjà rattachées à une formule, {len(sans)} sans rattachement\n")
    par_fichier: dict[str, list[dict[str, object]]] = {}
    for li in sans:
        par_fichier.setdefault(str(li["fichier"]), []).append(li)
    for f, v in sorted(par_fichier.items(), key=lambda kv: -len(kv[1])):
        fonctions = sorted({str(x["fonction"]) or "(module)" for x in v})
        print(f"{f:<24}{len(v):>4} lignes   {', '.join(fonctions)[:90]}")
    if "--detail" in sys.argv:
        print()
        for li in sans:
            print(f"{li['fichier']}:{li['ligne']}  {li['fonction']}  {li['code'][:100]}")


if __name__ == "__main__":
    main()
