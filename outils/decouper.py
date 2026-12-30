# -*- coding: utf-8 -*-
"""Découpe `REFERENTIEL_PARAMETRES.md` en chapitres dans `referentiel/`, derrière un index.

    python outils/decouper.py

Le fichier d'origine devient un index court qui renvoie aux chapitres. Le contenu n'est pas
modifié : il est seulement réparti. `outils/referentiel.py` le relit comme un tout.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "REFERENTIEL_PARAMETRES.md"
DOSSIER = RACINE / "referentiel"


def sans_accent(s: str) -> str:
    plat = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", plat.lower())).strip("-")


def decouper() -> list[tuple[str, str, str]]:
    """(nom de fichier, titre, contenu) pour chaque chapitre."""
    texte = SOURCE.read_text(encoding="utf-8")
    lignes = texte.splitlines()
    # On coupe aux titres de niveau 2, et à ceux de niveau 3 à l'intérieur du chapitre 3,
    # qui est le plus gros : seize sous-chapitres de paramètres.
    coupes: list[int] = []
    dans_trois = False
    for i, li in enumerate(lignes):
        if li.startswith("## "):
            dans_trois = li.startswith("## 3.")
            coupes.append(i)
        elif dans_trois and li.startswith("### "):
            coupes.append(i)
    tete = "\n".join(lignes[:coupes[0]]).strip()
    out = [("00-entete.md", "En-tête", tete)] if tete else []
    for n, debut in enumerate(coupes):
        fin = coupes[n + 1] if n + 1 < len(coupes) else len(lignes)
        bloc = "\n".join(lignes[debut:fin]).rstrip()
        titre = re.sub(r"^#+ ", "", lignes[debut])
        numero = re.match(r"([\d. a-z]*\d|\d+ bis)\.?\s", titre)
        prefixe = (numero.group(1).replace(" ", "").replace(".", "-") if numero else f"x{n}")
        reste = titre[numero.end():] if numero else titre
        out.append((f"{prefixe}-{sans_accent(reste)[:40]}.md", titre, bloc))
    return out


def main() -> None:
    DOSSIER.mkdir(exist_ok=True)
    parts = decouper()
    index = ["# Référentiel des paramètres de BFTSim", "",
             "Le référentiel tenait dans un seul fichier de 5 000 lignes. Il est découpé ici par",
             "chapitre. `outils/referentiel.py` le relit comme un tout, donc les programmes qui",
             "construisent les documents n'ont pas changé de source.", "",
             "| Chapitre | Lignes | Fichier |", "|---|---|---|"]
    for nom, titre, bloc in parts:
        (DOSSIER / nom).write_text(bloc + "\n", encoding="utf-8")
        index.append(f"| {titre} | {len(bloc.splitlines())} | [{nom}]({nom}) |")
    (DOSSIER / "index.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(f"{len(parts)} chapitres écrits dans referentiel/")
    for nom, _, bloc in parts:
        n = len(bloc.splitlines())
        if n > 1000:
            print(f"  attention : {nom} fait {n} lignes")


if __name__ == "__main__":
    main()
