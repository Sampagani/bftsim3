"""Gestes communs des tests d'écran."""

from __future__ import annotations


def lancer(at, prix: str = "Lancer avec ces prix") -> None:
    """« Lancer la simulation », puis le bouton choisi dans la fenêtre de vérification des prix."""
    next(b for b in at.sidebar.button if b.label == "Lancer la simulation").click()
    at.run()
    assert not at.exception, at.exception
    next(b for b in at.button if b.label == prix).click()
    at.run()
