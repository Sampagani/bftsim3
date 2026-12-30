"""Relit tout le code Python du moteur et liste ce qu'il contient.

    python outils/inventaire.py            # tableau à l'écran
    python outils/inventaire.py --json     # le même inventaire en JSON

Ne lance aucune simulation : lecture du texte des fichiers seulement (module ``ast``).
Trois choses sont relevées, puis comparées aux référentiels du dépôt :

1. les paramètres : les champs des dataclasses avec une valeur par défaut ;
2. les variables d'état : les membres de l'énumération ``S`` de ``states.py`` ;
3. les nombres écrits en dur dans les calculs : ceux qui ne viennent d'aucun paramètre.

Le troisième point est le plus utile : il montre les valeurs qu'aucun référentiel ne cite.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
MOTEUR = RACINE / "bftsim3"
# Ces fichiers servent l'interface, les comptes ou le réseau : aucun calcul de bassin.
HORS_MOTEUR = {"admin.py", "api.py", "api_dashboard.py", "app.py", "comptes.py", "dashboard_advanced.py",
               "exporter_openapi.py", "jobs.py", "journal_mobile.py", "lancer.py", "libelles.py",
               "modeles_api.py", "reglages_web.py", "store.py", "guide.py"}
# Nombres sans intérêt : indices, conversions évidentes, bornes 0/1.
BANALS = {0, 1, 2, 3, 100, 1000, 10, 0.5, 0.0, 1.0, 2.0, 24, 60, 365, 12, 7}


def fichiers() -> list[Path]:
    return sorted(p for p in MOTEUR.glob("*.py") if p.name not in HORS_MOTEUR and not p.name.startswith("_"))


def valeur(n: ast.expr) -> str:
    try:
        return ast.unparse(n)
    except Exception:  # noqa: BLE001
        return "?"


def inventaire() -> dict[str, object]:
    params, etats, constantes, durs, fonctions = [], [], [], [], []
    for f in fichiers():
        src = f.read_text(encoding="utf-8")
        arbre = ast.parse(src)
        lignes = src.splitlines()
        for noeud in ast.walk(arbre):
            if isinstance(noeud, ast.ClassDef):
                dataclasse = any("dataclass" in valeur(d) for d in noeud.decorator_list)
                for corps in noeud.body:
                    if dataclasse and isinstance(corps, ast.AnnAssign) and corps.value is not None:
                        params.append({"fichier": f.name, "classe": noeud.name, "nom": corps.target.id,
                                       "type": valeur(corps.annotation), "defaut": valeur(corps.value),
                                       "ligne": corps.lineno})
                    if f.name == "states.py" and noeud.name == "S" and isinstance(corps, ast.Assign):
                        etats.append({"nom": corps.targets[0].id, "ordre": valeur(corps.value)})
            elif isinstance(noeud, ast.Assign) and getattr(noeud, "col_offset", 1) == 0:
                for c in noeud.targets:
                    if isinstance(c, ast.Name) and c.id.isupper() and isinstance(noeud.value, ast.Constant):
                        constantes.append({"fichier": f.name, "nom": c.id, "valeur": valeur(noeud.value),
                                           "ligne": noeud.lineno})
            elif isinstance(noeud, (ast.FunctionDef, ast.AsyncFunctionDef)):
                calculs = sum(isinstance(x, ast.BinOp) for x in ast.walk(noeud))
                if calculs:
                    fonctions.append({"fichier": f.name, "nom": noeud.name, "ligne": noeud.lineno,
                                      "operations": calculs,
                                      "doc": (ast.get_docstring(noeud) or "").split("\n")[0][:90]})
        for noeud in ast.walk(arbre):
            if isinstance(noeud, ast.BinOp):
                for cote in (noeud.left, noeud.right):
                    if (isinstance(cote, ast.Constant) and isinstance(cote.value, (int, float))
                            and not isinstance(cote.value, bool) and abs(cote.value) not in BANALS):
                        durs.append({"fichier": f.name, "ligne": cote.lineno, "valeur": cote.value,
                                     "code": lignes[cote.lineno - 1].strip()[:110]})
    vus, uniques = set(), []
    for d in durs:
        cle = (d["fichier"], d["ligne"], d["valeur"])
        if cle not in vus:
            vus.add(cle)
            uniques.append(d)
    return {"fichiers": [f.name for f in fichiers()], "params": params, "etats": etats,
            "constantes": constantes, "durs": uniques, "fonctions": fonctions}


def referenciés() -> tuple[set[str], set[str], int]:
    """Ce que les documents du dépôt décrivent déjà.

    Un paramètre peut y être de deux façons : une **fiche** (``#### `nom` ``, avec plage, source et
    statut) ou une simple **mention en tableau**, qui donne souvent la valeur et la source mais
    jamais le statut de preuve. Les deux sont relevées, car elles ne demandent pas le même travail.
    """
    sys.path[:0] = [str(RACINE)]
    from outils import referentiel
    docs = {p.name: p.read_text(encoding="utf-8") for p in RACINE.glob("*.md")
            if p.name != "REFERENTIEL_PLAN_DE_TRAVAIL.md"}
    docs["REFERENTIEL_PARAMETRES.md"] = referentiel.texte()
    fiches = {m.rsplit(".", 1)[-1]
              for m in re.findall(r"(?m)^#### `([^`]+)`", docs.get("REFERENTIEL_PARAMETRES.md", ""))}
    cites = {n.rsplit(".", 1)[-1] for t in docs.values()
             for n in re.findall(r"`([A-Za-z_][A-Za-z0-9_.]*)`", t)}
    fo = docs.get("REFERENTIEL_FORMULES.md", "")
    return fiches, cites - fiches, len(re.findall(r"(?m)^\| [A-Z]\d+[a-z]? \|", fo))


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--json", action="store_true", help="écrire l'inventaire en JSON")
    args = a.parse_args()
    inv = inventaire()
    if args.json:
        sortie = RACINE / "outils" / "inventaire.json"
        sortie.write_text(json.dumps(inv, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{sortie} : {len(inv['params'])} paramètres, {len(inv['durs'])} nombres en dur")
        return
    fiches, tableaux, n_for = referenciés()
    en_tableau = [p for p in inv["params"] if p["nom"] in tableaux]
    nulle_part = [p for p in inv["params"] if p["nom"] not in fiches and p["nom"] not in tableaux]
    print(f"{len(inv['fichiers'])} fichiers de calcul lus\n")
    print(f"{'Fichier':<22}{'Paramètres':>11}{'Constantes':>11}{'Nombres en dur':>15}{'Fonctions':>10}")
    for f in inv["fichiers"]:
        n = [sum(1 for x in inv[k] if x["fichier"] == f) for k in ("params", "constantes", "durs", "fonctions")]
        if any(n):
            print(f"{f:<22}{n[0]:>11}{n[1]:>11}{n[2]:>15}{n[3]:>10}")
    print(f"\n{'TOTAL':<22}{len(inv['params']):>11}{len(inv['constantes']):>11}"
          f"{len(inv['durs']):>15}{len(inv['fonctions']):>10}")
    print(f"\nVariables d'état : {len(inv['etats'])} (dont N_STATES, qui n'est qu'un compteur)")
    print(f"Champs avec une fiche : {sum(p['nom'] in fiches for p in inv['params'])}")
    print(f"Champs cités seulement en tableau, sans fiche : {len(en_tableau)}")
    for p in en_tableau[:25]:
        print(f"  {p['classe']}.{p['nom']} = {p['defaut'][:40]}  ({p['fichier']}:{p['ligne']})")
    if len(en_tableau) > 25:
        print(f"  … et {len(en_tableau) - 25} autres")
    print(f"Champs nulle part : {len(nulle_part)} "
          f"(boîtes de résultat, champs d'écran et sous-objets : pas des paramètres)")
    print(f"Formules déjà écrites dans le référentiel : {n_for}")


if __name__ == "__main__":
    main()
