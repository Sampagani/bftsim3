"""Aliments et programme d'alimentation par tranche de poids (sans Streamlit).

* **Aliment par défaut** : l'aliment du modèle. Sa protéine suit une table selon le poids du
  poisson (44 % au début, 28 % en fin de cycle) et son prix est celui de « Aliment » dans Mes prix.
* **Catalogue** : quatre aliments par défaut, un par classe de poids FAO (composition type, à
  vérifier avec l'étiquette), et les aliments de chaque compte (« Mes aliments »), chacun avec
  son prix.
* **Programme par défaut du tableau de bord** : ``PROGRAMME_FAO`` (10 g, 25 g, 100 g, fin).
* **Programmes nommés** : ``PROGRAMMES_FOURNIS`` et ceux que chaque compte garde sous un nom.
* **Programme** : une liste de tranches ``{"jusqu_a_g": poids de fin ou None, "aliment": nom}``.
  La dernière tranche reste ouverte (``None``). Un programme d'une seule tranche « Aliment par
  défaut » donne exactement le calcul sans programme.

Les pourcentages sont gardés en fractions (0,32 pour 32 %).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

from bftsim3.fish import FeedSpec, nfe_by_difference

DEFAUT = "Aliment par défaut"
PROGRAMME_DEFAUT: tuple[dict[str, Any], ...] = ({"jusqu_a_g": None, "aliment": DEFAUT},)

# Composition des aliments ; énergie digestible calculée si elle n'est pas donnée.
# Champs du moteur que l'étiquette ne donne pas : valeur du modèle, sauf dans une étude.
HORS_ETIQUETTE = ("ADC_P", "ADC_DM", "ADC_Fat", "ADC_Carb", "f_C")
COMPOSANTS = ("cp", "fat", "ash", "fiber", "moisture")
LIBELLES = {"cp": "Protéine", "fat": "Lipides", "ash": "Cendres", "fiber": "Fibres",
            "moisture": "Humidité", "P": "Phosphore"}

# Aliments par défaut : un aliment par classe de poids de la FAO pour le tilapia du Nil (fiche
# AFFRIS « nutritional requirements » : 0,02-10 g, 10-25 g, plus de 25 g ; puis plus de 100 g
# comme dans les tables d'alimentation en étang de la FAO). Protéine : 35-40 % sous 10 g, moins
# entre 10 et 25 g, 25-30 % au-delà (REFERENCES.md). Le reste de la composition est un ordre de
# grandeur d'aliment du commerce, pas un fournisseur réel : à remplacer par l'étiquette.
EXEMPLES: tuple[dict[str, Any], ...] = (
    {"nom": "Alevin 40 %", "cp": 0.40, "fat": 0.08, "ash": 0.10, "fiber": 0.04,
     "moisture": 0.10, "P": 0.012, "DE": None},
    {"nom": "Juvénile 35 %", "cp": 0.35, "fat": 0.07, "ash": 0.09, "fiber": 0.045,
     "moisture": 0.10, "P": 0.011, "DE": None},
    {"nom": "Grossissement 30 %", "cp": 0.30, "fat": 0.06, "ash": 0.09, "fiber": 0.05,
     "moisture": 0.10, "P": 0.010, "DE": None},
    {"nom": "Finition 28 %", "cp": 0.28, "fat": 0.05, "ash": 0.09, "fiber": 0.06,
     "moisture": 0.10, "P": 0.009, "DE": None},
)
# Programme par défaut du tableau de bord (classes de poids FAO), modifiable par chacun.
PROGRAMME_FAO: tuple[dict[str, Any], ...] = (
    {"jusqu_a_g": 10.0, "aliment": "Alevin 40 %"},
    {"jusqu_a_g": 25.0, "aliment": "Juvénile 35 %"},
    {"jusqu_a_g": 100.0, "aliment": "Grossissement 30 %"},
    {"jusqu_a_g": None, "aliment": "Finition 28 %"},
)
# Programmes toujours proposés, non modifiables ; chaque compte y ajoute les siens (``store``).
PROGRAMMES_FOURNIS: dict[str, tuple[dict[str, Any], ...]] = {
    "FAO (4 tranches)": PROGRAMME_FAO,
    "Aliment du modèle": PROGRAMME_DEFAUT,
}
PERSONNALISE = "Personnalisé"          # programme en cours qui n'a pas de nom
NOM_PROGRAMME_MAX = 60
NOMS_EXEMPLES = frozenset(e["nom"] for e in EXEMPLES)


def exemples(prix_kg: float) -> list[dict[str, Any]]:
    """Les aliments d'exemple, au prix de l'aliment par défaut du compte (à vérifier)."""
    return [{**e, "prix": float(prix_kg), "exemple": True} for e in EXEMPLES]


def est_exemple(a: Mapping[str, Any]) -> bool:
    """Aliment d'exemple non modifié (composition identique)."""
    ref = next((e for e in EXEMPLES if e["nom"] == a.get("nom")), None)
    return ref is not None and all(
        _egal(a.get(k), ref[k]) for k in (*COMPOSANTS, "P", "DE"))


def _egal(x: Any, y: Any) -> bool:
    if x is None or y is None:
        return x is None and y is None
    return abs(float(x) - float(y)) < 1e-9


def compositions_changees(avant: Sequence[Mapping[str, Any]],
                          apres: Sequence[Mapping[str, Any]]) -> list[str]:
    """Noms des aliments gardés sous le même nom avec une autre composition (prix non compté)."""
    def egal(x: Any, y: Any) -> bool:
        return (x is None and y is None) or (
            x is not None and y is not None and abs(float(x) - float(y)) < 1e-4)
    anciens = {a["nom"]: a for a in avant}
    return [a["nom"] for a in apres if a["nom"] in anciens and not all(
        egal(a.get(k), anciens[a["nom"]].get(k)) for k in (*COMPOSANTS, "P", "DE"))]


def energie_digestible(a: Mapping[str, Any]) -> float:
    """Énergie digestible (MJ/kg) : celle donnée, sinon calculée depuis la composition avec les
    digestibilités par défaut du modèle (protéine 0,88, lipides 0,90, glucides 0,73)."""
    de = a.get("DE")
    if de is not None and math.isfinite(float(de)) and float(de) > 0.0:
        return float(de)
    nfe = nfe_by_difference(a["cp"], a["fat"], a["ash"], a["fiber"], a["moisture"])
    return 23.6 * 0.88 * a["cp"] + 39.5 * 0.90 * a["fat"] + 17.2 * 0.73 * nfe


def controler(a: Mapping[str, Any]) -> list[str]:
    """Problèmes d'un aliment (liste vide s'il est correct)."""
    nom = str(a.get("nom") or "").strip()
    out: list[str] = []
    if not nom:
        return ["un aliment sans nom"]
    if nom == DEFAUT:
        out.append(f"« {DEFAUT} » est réservé")
    for k in (*COMPOSANTS, "P"):
        v = a.get(k)
        if v is None or not math.isfinite(float(v)) or not 0.0 <= float(v) <= 1.0:
            out.append(f"{nom} : {LIBELLES[k].lower()} entre 0 et 100 %")
    if not out:
        if not float(a["cp"]) > 0.0:
            out.append(f"{nom} : protéine supérieure à 0 %")
        total = sum(float(a[k]) for k in COMPOSANTS)
        if total > 1.0 + 1e-9:
            out.append(f"{nom} : protéine, lipides, cendres, fibres et humidité dépassent "
                       f"100 % ({100 * total:.0f} %)")
    de = a.get("DE")
    if de is not None and not (math.isfinite(float(de)) and 5.0 <= float(de) <= 25.0):
        out.append(f"{nom} : énergie digestible entre 5 et 25 MJ/kg (ou vide pour la calculer)")
    prix = a.get("prix")
    if prix is None or not math.isfinite(float(prix)) or float(prix) < 0.0:
        out.append(f"{nom} : prix positif ou nul")
    return out


def controler_programme(programme: Sequence[Mapping[str, Any]],
                        noms: Sequence[str]) -> list[str]:
    """Problèmes d'un programme : poids croissants, dernière tranche ouverte, aliments connus."""
    if not programme:
        return ["le programme doit avoir au moins une tranche"]
    out: list[str] = []
    precedent = 0.0
    for i, t in enumerate(programme, start=1):
        nom = t.get("aliment")
        if nom != DEFAUT and nom not in noms:
            out.append(f"tranche {i} : aliment « {nom} » introuvable")
        w = t.get("jusqu_a_g")
        if i == len(programme):
            if w is not None:
                out.append("la dernière tranche doit rester ouverte (jusqu'à la fin du cycle)")
        elif w is None or not math.isfinite(float(w)) or float(w) <= precedent:
            out.append(f"tranche {i} : poids de fin manquant ou pas plus grand que le précédent")
        else:
            precedent = float(w)
    return out


def controler_nom_programme(nom: str) -> list[str]:
    """Problèmes du nom d'un programme à garder (liste vide s'il convient)."""
    if not nom:
        return ["donnez un nom au programme"]
    if len(nom) > NOM_PROGRAMME_MAX:
        return [f"nom du programme : {NOM_PROGRAMME_MAX} caractères au plus"]
    if nom.casefold() in {n.casefold() for n in (*PROGRAMMES_FOURNIS, PERSONNALISE)}:
        return [f"« {nom} » est réservé : choisissez un autre nom"]
    return []


def programmes_proposes(miens: Mapping[str, Sequence[Mapping[str, Any]]]) -> list[dict[str, Any]]:
    """Programmes au choix : ceux fournis, puis ceux du compte."""
    return [{"nom": n, "tranches": [dict(t) for t in p], "a_moi": a_moi}
            for liste, a_moi in ((PROGRAMMES_FOURNIS, False), (miens, True))
            for n, p in liste.items()]


def nom_du_programme(programme: Sequence[Mapping[str, Any]],
                     proposes: Sequence[Mapping[str, Any]], prefere: str | None = None) -> str:
    """Nom du programme en cours : ``prefere`` si ses tranches sont les mêmes, sinon le premier
    programme identique, sinon ``PERSONNALISE``."""
    def cle(p: Sequence[Mapping[str, Any]]) -> list[tuple[Any, Any]]:
        return [(None if t.get("jusqu_a_g") is None else float(t["jusqu_a_g"]), t.get("aliment"))
                for t in p]
    noms = [str(p["nom"]) for p in proposes if cle(p["tranches"]) == cle(programme)]
    return prefere if prefere in noms and prefere else (noms[0] if noms else PERSONNALISE)


def est_defaut(programme: Sequence[Mapping[str, Any]]) -> bool:
    """Programme équivalent à « pas de programme » : une tranche, aliment par défaut."""
    return len(programme) == 1 and programme[0].get("aliment") == DEFAUT


def vers_moteur(programme: Sequence[Mapping[str, Any]], catalogue: Mapping[str, Mapping[str, Any]],
                prix_defaut: float) -> tuple[FeedSpec, ...]:
    """Programme pour le moteur (``fish.feeds``). Vide pour le programme par défaut, afin de
    garder exactement le calcul sans programme."""
    if est_defaut(programme):
        return ()
    specs = []
    for t in programme:
        w = t.get("jusqu_a_g")
        w_max = float("inf") if w is None else float(w)
        nom = str(t["aliment"])
        if nom == DEFAUT:
            specs.append(FeedSpec(name=DEFAUT, cp=0.31, price_per_kg=float(prix_defaut),
                                  w_max_g=w_max, defaut=True))
            continue
        a = catalogue[nom]
        specs.append(FeedSpec(
            name=nom, cp=float(a["cp"]), DE=energie_digestible(a), P=float(a["P"]),
            f_ash=float(a["ash"]), fat=float(a["fat"]), fiber=float(a["fiber"]),
            moisture=float(a["moisture"]), price_per_kg=float(a["prix"]), w_max_g=w_max,
            **{k: float(a[k]) for k in HORS_ETIQUETTE if a.get(k) is not None}))
    return tuple(specs)


def depuis_moteur(feeds: Sequence[FeedSpec]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """(programme, aliments) d'un programme écrit dans le fichier d'un scénario."""
    programme: list[dict[str, Any]] = []
    aliments: list[dict[str, Any]] = []
    for f in feeds:
        programme.append({"jusqu_a_g": None if math.isinf(f.w_max_g) else float(f.w_max_g),
                          "aliment": DEFAUT if f.defaut else f.name})
        if not f.defaut and all(a["nom"] != f.name for a in aliments):
            aliments.append({"nom": f.name, "cp": f.cp, "fat": f.fat, "ash": f.f_ash,
                             "fiber": f.fiber, "moisture": f.moisture, "P": f.P, "DE": f.DE,
                             "prix": f.price_per_kg, "exemple": False, "scenario": True})
    return programme or list(PROGRAMME_DEFAUT), aliments
