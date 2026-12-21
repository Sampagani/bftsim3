"""Gestes communs des tests d'écran."""

from __future__ import annotations


def lancer(at, prix: str = "Lancer avec ces prix", bouton: str = "Lancer la simulation") -> None:
    """« Lancer la simulation » (ou « Enregistrer et lancer »), puis le bouton choisi dans la
    fenêtre de vérification des prix."""
    next(b for b in at.sidebar.button if b.label == bouton).click()
    at.run()
    assert not at.exception, at.exception
    next(b for b in at.button if b.label == prix).click()
    at.run()
    if at.session_state["_calcul_differe"] if "_calcul_differe" in at.session_state else False:
        at.run()                 # « Enregistrer et lancer » : le calcul suit l'affichage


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


def scenario_court(at, nom: str = "Essai court", duree: int = 10, **engine_opts) -> None:
    """Enregistre un scénario « Défaut » raccourci (et options moteur), puis le choisit dans la
    barre latérale : un scénario non enregistré ne se lance pas."""
    from bftsim3 import aliments, store
    from bftsim3 import dashboard_advanced as d

    base = d._base_config(d.DEFAULT_YAML)
    dv = d._widget_defaults(base, None)
    dv.update(duration=duree, monnaie="", programme=[dict(t) for t in aliments.PROGRAMME_DEFAUT],
              catalogue={})
    params = d._build_params(dv, d.DEFAULT_YAML, base)
    params["engine_opts"].update(engine_opts)
    d.save_scenario(nom, params, folder=store.dossier_scenarios())
    at.run()
    next(sb for sb in at.sidebar.selectbox if sb.label == "Scénario").set_value(nom)
    at.run()
    assert not at.exception, at.exception
