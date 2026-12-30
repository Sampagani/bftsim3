# -*- coding: utf-8 -*-
"""Lecture du référentiel des paramètres, découpé en morceaux dans `referentiel/`.

Le référentiel tenait dans un seul fichier de 5 000 lignes que personne ne lisait. Il est
maintenant découpé par chapitre, derrière `referentiel/index.md`. Ce module le relit comme
s'il était d'un seul tenant, pour que les programmes qui le lisaient ne changent pas.

    from outils import referentiel
    texte = referentiel.texte()          # tout le référentiel, dans l'ordre de l'index
    texte = referentiel.texte("3.7")     # un chapitre seul
"""
from __future__ import annotations

import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIER = RACINE / "referentiel"
INDEX = DOSSIER / "index.md"
ANCIEN = RACINE / "REFERENTIEL_PARAMETRES.md"


def morceaux() -> list[Path]:
    """Les fichiers du référentiel, dans l'ordre où l'index les cite."""
    if not INDEX.exists():
        return []
    vus: list[Path] = []
    for nom in re.findall(r"\]\(([\w.-]+\.md)\)", INDEX.read_text(encoding="utf-8")):
        chemin = DOSSIER / nom
        if chemin.exists() and chemin not in vus:
            vus.append(chemin)
    return vus


def texte(chapitre: str | None = None) -> str:
    """Le référentiel entier, ou le seul chapitre demandé (« 3.7 », « 6 bis », « 10 »)."""
    if not morceaux():                      # tant que le découpage n'a pas eu lieu
        return ANCIEN.read_text(encoding="utf-8") if ANCIEN.exists() else ""
    tout = "\n\n".join(p.read_text(encoding="utf-8").rstrip() for p in morceaux())
    if chapitre is None:
        return tout + "\n"
    debut = re.search(rf"(?m)^#{{2,3}} {re.escape(chapitre)}\.? ", tout)
    if not debut:
        raise KeyError(f"chapitre {chapitre} introuvable")
    suite = re.search(r"(?m)^#{2,3} \d", tout[debut.end():])
    fin = debut.end() + (suite.start() if suite else len(tout))
    return tout[debut.start():fin]


def titres() -> list[tuple[str, str, int]]:
    """(numéro, titre, nombre de lignes) de chaque morceau."""
    out = []
    for p in morceaux():
        t = p.read_text(encoding="utf-8")
        m = re.search(r"(?m)^#{2,3} (.+)$", t)
        out.append((p.name, m.group(1) if m else p.stem, len(t.splitlines())))
    return out


if __name__ == "__main__":
    for nom, titre, n in titres():
        print(f"{nom:<34}{n:>5} lignes   {titre}")
    print(f"\n{len(morceaux())} morceaux, {len(texte().splitlines())} lignes en tout")
