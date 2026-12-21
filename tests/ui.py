"""Gestes communs des tests d'écran."""

from __future__ import annotations


def lancer(at, prix: str = "Lancer avec ces prix") -> None:
    """« Lancer la simulation », puis le bouton choisi dans la fenêtre de vérification des prix."""
    next(b for b in at.sidebar.button if b.label == "Lancer la simulation").click()
    at.run()
    assert not at.exception, at.exception
    next(b for b in at.button if b.label == prix).click()
    at.run()


def regler_prix(at, *, monnaie: str | None = None, garder: bool = True,
                **prix: float) -> None:
    """Fenêtre « Prix et monnaie » : monnaie, prix (par libellé, ex. ``Poisson_vendu=9``,
    les « _ » valant des espaces), case « Garder ces prix comme les miens », puis valider."""
    next(b for b in at.sidebar.button if b.label == "Prix et monnaie").click()
    at.run()
    assert not at.exception, at.exception
    if monnaie is not None:
        next(sb for sb in at.selectbox if sb.label == "Monnaie").set_value(monnaie)
    champs = {n.label.split(" (")[0]: n for n in at.number_input}
    for nom, valeur in prix.items():
        champs[nom.replace("_", " ")].set_value(valeur)
    case = next(c for c in at.checkbox if c.label == "Garder ces prix comme les miens")
    case.check() if garder else case.uncheck()
    next(b for b in at.button if b.label == "Utiliser ces prix").click()
    at.run()
    assert not at.exception, at.exception
