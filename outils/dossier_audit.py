"""Dossier d'audit : rassemble le code essentiel (science et économie) pour un auditeur externe.

Lancer depuis la racine du dépôt :

    python3 outils/dossier_audit.py                # crée audit/ (résumé + archive .zip)
    python3 outils/dossier_audit.py --tests        # lance aussi les tests de ces modules

Produit :
- ``audit/RESUME_AUDIT.md`` : pour chaque fichier, son rôle, son nombre de lignes, son empreinte
  SHA-256 (pour vérifier que l'auditeur a bien reçu la même version) et la liste de ses classes
  et fonctions avec leur première ligne de description ;
- ``audit/bftsim3_audit_<commit>.zip`` : les mêmes fichiers, plus le résumé, prêts à envoyer.

Ce qui n'est PAS inclus, car sans calcul scientifique ou économique : interface Streamlit,
comptes et rôles, API, application mobile, déploiement. Aucun fichier de données ni secret.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]

# (groupe, fichier, ce que l'auditeur doit y vérifier)
FICHIERS: list[tuple[str, str, str]] = [
    ("1. Modèle scientifique du bassin", "bftsim3/states.py",
     "Liste des 40 variables d'état ; contrôle de conservation de la matière (6 éléments)"),
    ("1. Modèle scientifique du bassin", "bftsim3/chemistry.py",
     "Chimie des carbonates, pH, équilibres acido-basiques, saturation O₂ et CO₂"),
    ("1. Modèle scientifique du bassin", "bftsim3/biology.py",
     "Bactéries hétérotrophes et nitrifiantes, floc, sources de carbone, cinétiques"),
    ("1. Modèle scientifique du bassin", "bftsim3/fish.py",
     "Croissance, ration, excrétion, mortalité et stress des poissons"),
    ("1. Modèle scientifique du bassin", "bftsim3/env.py",
     "Sédimentation, boues, H₂S, décanteur, évaporation"),
    ("1. Modèle scientifique du bassin", "bftsim3/solver.py",
     "Intégration numérique (Runge-Kutta 2 adaptatif) et garde-fous de positivité"),
    ("1. Modèle scientifique du bassin", "bftsim3/engine.py",
     "Assemblage jour par jour ; compteurs exacts d'aliment, kWh, eau ; bilans"),
    ("1. Modèle scientifique du bassin", "bftsim3/scenario.py",
     "Lecture et validation des réglages d'un scénario"),
    ("2. Pilote et calage", "bftsim3/advisor.py",
     "Règles de conduite du pilote et diagnostic"),
    ("2. Pilote et calage", "bftsim3/calage.py",
     "Ajustement du modèle sur les mesures de terrain ; expériences jumelles"),
    ("2. Pilote et calage", "bftsim3/calib.py",
     "Algorithme de recherche Hooke-Jeeves"),
    ("3. Économie", "bftsim3/economics.py",
     "Coût par kg : aliment, électricité, intrants, marge"),
    ("4. Comparaison RAS et étang", "bftsim3/systemes.py",
     "Indices de conversion publiés (sources), formules SRAC et FAO, densités"),
    ("5. Stratégie nationale", "bftsim3/strategie.py",
     "Passage du bassin au pays : aliment, usines, alevins, GWh, eau, DA"),
    ("5. Stratégie nationale", "etudes/algerie/calcul.py",
     "Script autonome qui reproduit les tableaux de la feuille de route"),
    ("6. Références", "REFERENTIEL_RAS_ETANG.md", "Valeurs publiées et sources (RAS, étang)"),
    ("6. Références", "REFERENCES.md", "Références du modèle biofloc"),
    ("6. Références", "CALCULS_ET_ANALYSES.md", "Explication des calculs et analyses"),
    ("6. Références", "etudes/algerie/FEUILLE_DE_ROUTE_ALGERIE.md", "Étude Algérie et sources"),
    ("7. Tests", "tests/test_corrections.py", "Tests de corrections du modèle"),
    ("7. Tests", "tests/test_calage.py", "Tests du calage"),
    ("7. Tests", "tests/test_carbone_modes.py", "Tests des modes de dosage du carbone"),
    ("7. Tests", "tests/test_scenarios_exemples.py", "Scénarios d'exemple"),
    ("7. Tests", "tests/test_verification_prix.py", "Vérification des prix"),
    ("7. Tests", "tests/test_systemes.py", "Comparaison RAS et étang"),
    ("7. Tests", "tests/test_strategie.py", "Stratégie nationale"),
    ("7. Tests", "tests/conftest.py", "Réglages communs des tests"),
]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def premiere_ligne(noeud: ast.AST) -> str:
    doc = ast.get_docstring(noeud) or ""
    return doc.strip().splitlines()[0] if doc.strip() else ""


def contenu_python(p: Path) -> list[str]:
    """Classes et fonctions publiques de premier niveau, avec leur première ligne de description."""
    arbre = ast.parse(p.read_text(encoding="utf-8"))
    lignes = []
    for n in arbre.body:
        if isinstance(n, ast.ClassDef):
            lignes.append(f"  - classe `{n.name}` (l. {n.lineno}) : {premiere_ligne(n)}")
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and not m.name.startswith("_"):
                    lignes.append(f"    - `{n.name}.{m.name}()` (l. {m.lineno}) : {premiere_ligne(m)}")
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_"):
            lignes.append(f"  - `{n.name}()` (l. {n.lineno}) : {premiere_ligne(n)}")
    return lignes


def commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=RACINE,
                                       text=True).strip()
    except Exception:
        return "sans-git"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tests", action="store_true", help="lancer aussi les tests listés")
    ap.add_argument("--sortie", default="audit", help="dossier de sortie (défaut : audit)")
    a = ap.parse_args()

    sortie = RACINE / a.sortie
    sortie.mkdir(parents=True, exist_ok=True)
    c = commit()
    total, manquants = 0, []
    md = [f"# Dossier d'audit BFTSim : code scientifique et économique",
          "",
          f"- Version du code (commit) : `{c}`",
          f"- Créé le : {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC",
          f"- Python : {sys.version.split()[0]}",
          "",
          "L'empreinte SHA-256 permet de vérifier que chaque fichier reçu est identique à celui-ci.",
          "Hors audit (pas de calcul) : interface, comptes, API, application mobile, déploiement.",
          ""]
    groupe = None
    for g, f, role in FICHIERS:
        p = RACINE / f
        if g != groupe:
            md += ["", f"## {g}", ""]
            groupe = g
        if not p.exists():
            manquants.append(f)
            md.append(f"- **{f}** : MANQUANT")
            continue
        n = len(p.read_text(encoding="utf-8").splitlines())
        total += n
        md.append(f"- **{f}** · {n} lignes · `sha256 {sha256(p)[:16]}…`")
        md.append(f"  - À vérifier : {role}")
        if p.suffix == ".py" and not f.startswith("tests/"):
            md += contenu_python(p)
    md += ["", f"**Total : {len(FICHIERS) - len(manquants)} fichiers, {total} lignes.**", "",
           "## Comment reproduire", "",
           "```bash", "pip install -r requirements.txt",
           "python3 -m pytest -q " + " ".join(f for _, f, _ in FICHIERS
                                               if f.startswith("tests/test_")),
           "python3 etudes/algerie/calcul.py", "```"]

    if a.tests:
        tests = [f for _, f, _ in FICHIERS if f.startswith("tests/test_")]
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", *tests], cwd=RACINE,
                           capture_output=True, text=True)
        derniere = (r.stdout.strip().splitlines() or ["(aucune sortie)"])[-1]
        md += ["", "## Résultat des tests", "", f"`{derniere}`"]
        print("Tests :", derniere)

    resume = sortie / "RESUME_AUDIT.md"
    resume.write_text("\n".join(md) + "\n", encoding="utf-8")
    archive = sortie / f"bftsim3_audit_{c}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for _, f, _ in FICHIERS:
            if (RACINE / f).exists():
                z.write(RACINE / f, f)
        z.write(resume, "RESUME_AUDIT.md")
        if (RACINE / "requirements.txt").exists():
            z.write(RACINE / "requirements.txt", "requirements.txt")
    print(f"{len(FICHIERS) - len(manquants)} fichiers, {total} lignes")
    print("Résumé  :", resume.relative_to(RACINE))
    print("Archive :", archive.relative_to(RACINE))
    if manquants:
        print("Manquants :", ", ".join(manquants))
    return 1 if manquants else 0


if __name__ == "__main__":
    sys.exit(main())
