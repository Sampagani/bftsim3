"""Aliments et programme d'alimentation par tranche de poids (sans Streamlit).

* **Aliment par défaut** : l'aliment du modèle. Sa protéine suit une table selon le poids du
  poisson (44 % au début, 28 % en fin de cycle) et son prix est celui de « Aliment » dans Mes prix.
* **Catalogue** : des aliments d'exemple (composition type, à vérifier avec l'étiquette) et les
  aliments de chaque compte (« Mes aliments »), chacun avec son prix.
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
COMPOSANTS = ("cp", "fat", "ash", "fiber", "moisture")
LIBELLES = {"cp": "Protéine", "fat": "Lipides", "ash": "Cendres", "fiber": "Fibres",
            "moisture": "Humidité", "P": "Phosphore"}

# Compositions types d'aliments tilapia du commerce (ordres de grandeur, pas un fournisseur réel).
EXEMPLES: tuple[dict[str, Any], ...] = (
    {"nom": "Démarrage 40 % (exemple)", "cp": 0.40, "fat": 0.08, "ash": 0.10, "fiber": 0.04,
     "moisture": 0.10, "P": 0.012, "DE": None},
    {"nom": "Croissance 32 % (exemple)", "cp": 0.32, "fat": 0.06, "ash": 0.09, "fiber": 0.05,
     "moisture": 0.10, "P": 0.010, "DE": None},
    {"nom": "Finition 28 % (exemple)", "cp": 0.28, "fat": 0.05, "ash": 0.09, "fiber": 0.06,
     "moisture": 0.10, "P": 0.009, "DE": None},
)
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
            moisture=float(a["moisture"]), price_per_kg=float(a["prix"]), w_max_g=w_max))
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
