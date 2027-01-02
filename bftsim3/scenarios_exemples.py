"""Scénarios d'exemple pour l'opérateur, le chercheur et l'administrateur.

Chaque scénario part des valeurs par défaut du tableau de bord et ne change que ce qui sert
à sa question. Il est écrit au format du tableau de bord (dossier des scénarios), avec un
texte « quoi / pourquoi » affiché sous la liste « Scénario » de la barre latérale.

    python -m bftsim3.scenarios_exemples            # écrit les scénarios absents
    python -m bftsim3.scenarios_exemples --remplacer
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from bftsim3 import aliments


@dataclass(frozen=True)
class Exemple:
    nom: str
    role: str          # operateur | chercheur | admin
    quoi: str
    pourquoi: str
    regarder: str      # où lire la réponse dans les résultats
    curseurs: dict[str, Any] = field(default_factory=dict)


EXEMPLES: tuple[Exemple, ...] = (
    # ------------------------------------------------------------------ opérateur
    Exemple(
        "Opérateur 1 - Cycle de référence", "operateur",
        "Le cycle normal : 180 jours, réglages par défaut, pilote, purge et curage actifs.",
        "Sert de point de comparaison : chaque autre scénario se lit par rapport à celui-ci.",
        "Vue d'ensemble : poids final, survie, FCR, marge."),
    Exemple(
        "Opérateur 2 - Panne aération", "operateur",
        "Deux coupures complètes d'aération de 6 heures, aux jours 100 et 140 "
        "(gros poissons, forte demande en oxygène).",
        "Montre en combien de temps l'O₂ chute et ce que coûte une coupure : c'est l'argument "
        "pour un groupe électrogène ou un aérateur de secours.",
        "Oxygène (minimum), survie, onglet Actions (le pilote coupe la ration).",
        {"outages": [(100.0, 100.25, 0.0), (140.0, 140.25, 0.0)]}),
    Exemple(
        "Opérateur 3 - Forte densité", "operateur",
        "50 % de poissons en plus dans le même bassin.",
        "Avant d'empoissonner plus, voir si l'oxygène, l'ammoniac et les boues suivent, et si "
        "la marge monte vraiment.",
        "O₂ minimum, NH₃ maximum, MES, marge par kg.",
        {"n_fish": 1.5}),
    Exemple(
        "Opérateur 4 - Été chaud", "operateur",
        "Eau à 31 °C, avec 3 °C d'écart entre le jour et la nuit.",
        "L'eau chaude garde moins d'oxygène et rend l'ammoniac plus toxique : ce scénario "
        "montre le risque d'un été sans ombrage.",
        "O₂ minimum (la nuit), NH₃, FCR.",
        {"t_c": 31.0, "temp_amp": 3.0}),
    # ------------------------------------------------------------------ chercheur
    Exemple(
        "Chercheur 1 - Témoin sans pilote", "chercheur",
        "Même cycle que la référence, pilote coupé : ration fixe, carbone sans frein.",
        "Mesure ce que le pilote apporte (sécurité de l'O₂, marge) ou coûte.",
        "Comparer avec « Opérateur 1 » : poids, O₂ minimum, marge.",
        {"pilot_on": False}),
    Exemple(
        "Chercheur 2 - Carbone une fois par jour", "chercheur",
        "Carbone apporté en une seule fois par jour (méthode d'Avnimelech), à 8 h.",
        "Méthode des fermes réelles : voir si elle tient l'ammoniac aussi bien que l'apport "
        "continu idéal du modèle.",
        "TAN et NH₃ (pics après l'apport), carbone consommé, floc.",
        {"carbon_mode": "quotidien", "carbon_heure": 8}),
    Exemple(
        "Chercheur 3 - Carbone sur seuil de TAN", "chercheur",
        "Carbone apporté seulement quand le TAN dépasse 2 mg/L.",
        "Économise le carbone : vérifier si l'ammoniac reste sous contrôle et ce que ça change "
        "au floc.",
        "TAN, carbone consommé, MES, marge.",
        {"carbon_mode": "tan", "carbon_seuil": 2.0}),
    Exemple(
        "Chercheur 4 - Probiotique", "chercheur",
        "Probiotique entretenu tout le cycle (digestion, stress, qualité de l'eau).",
        "Chiffrer le gain du probiotique face à son coût, avant un essai en bassin.",
        "Poids, FCR, survie ; panneau Probiotique.",
        {"probiotic": True}),
    Exemple(
        "Chercheur 5 - Sans curage", "chercheur",
        "Le sédiment du fond n'est jamais vidangé (la purge des MES reste active).",
        "Montre l'accumulation des boues au fond et son effet sur l'O₂ et la croissance.",
        "Charge sédimentaire surfacique (monte tout le cycle), O₂, poids.",
        {"drain_on": False}),
    Exemple(
        "Chercheur 6 - Sans purge", "chercheur",
        "Aucune purge des matières en suspension (le curage du fond reste actif).",
        "Montre jusqu'où montent les MES sans purge et quand le pilote doit couper la ration.",
        "MES, onglet Actions (ration), O₂.",
        {"purge_on": False}),
    Exemple(
        "Chercheur 7 - Biofloc et probiotique pour un FCR bas", "chercheur",
        "Aliments du commerce : 40 % de protéines jusqu'à 10 g, 35 % jusqu'à 100 g, 30 % "
        "ensuite (jamais 28 %). Ration 0,82, probiotique tout le cycle, mélasse une fois par "
        "jour (C:N 10).",
        "Chercher un FCR entre 1,1 et 1,2. Ce n'est pas prouvé en bassin : dans 3 essais publiés "
        "en biofloc, menés jusqu'à 250-315 g, l'app donne un poids final trop haut de 11 à 21 %. "
        "Attendre plutôt environ 1,25 à 300 g et 1,35 en fin de cycle (estimation à la main).",
        "FCR selon le poids : une récolte à 200-300 g donne un FCR plus bas. Comparer avec "
        "« Opérateur 1 » et « Chercheur 4 ». Mettre le vrai prix de chaque aliment avant de "
        "lire la marge.",
        {"probiotic": True, "ration": 0.82, "carbon_mode": "quotidien", "ratio_cn": 10.0,
         "programme": [{"jusqu_a_g": 10.0, "aliment": "Alevin 40 %"},
                       {"jusqu_a_g": 100.0, "aliment": "Juvénile 35 %"},
                       {"jusqu_a_g": None, "aliment": "Grossissement 30 %"}]}),
    # ------------------------------------------------------------------ admin
    Exemple(
        "Admin 1 - Test rapide 30 jours", "admin",
        "Cycle court de 30 jours, précision « Rapide ».",
        "Vérifier en moins d'une minute que l'application calcule après une installation ou "
        "une mise à jour.",
        "Le calcul se termine sans erreur et les onglets s'affichent.",
        {"duration": 30, "precision": "Rapide"}),
    Exemple(
        "Admin 2 - Contrôle de précision", "admin",
        "Le cycle de référence calculé en précision « Référence » (solveur plus fin).",
        "Comparer avec « Opérateur 1 » : les résultats doivent être presque identiques. Un "
        "gros écart signale un problème de calcul.",
        "Écart de poids final et de marge avec « Opérateur 1 » (quelques pour mille au plus).",
        {"precision": "Référence"}),
)


def _curseurs(base_v: dict[str, Any], modifs: dict[str, Any]) -> dict[str, Any]:
    v = dict(base_v)
    for cle, val in modifs.items():
        if cle == "n_fish":
            v["n_fish"] = float(base_v["n_fish"]) * float(val)
        elif cle == "outages":
            v["outages"] = pd.DataFrame(val, columns=["debut_j", "fin_j", "aer_mult"], dtype=float)
        else:
            v[cle] = val
    if "programme" in modifs and not v.get("catalogue"):      # composition des aliments d'exemple
        v["catalogue"] = {a["nom"]: a for a in aliments.exemples(float(v["fee_price"]))}
    return v


def description(ex: Exemple) -> str:
    return f"Quoi : {ex.quoi}\nPourquoi : {ex.pourquoi}\nOù regarder : {ex.regarder}"


def ecrire(dossier: Path | None = None, remplacer: bool = False) -> list[Path]:
    """Écrit les scénarios d'exemple ; garde ceux qui existent sauf si ``remplacer``."""
    import yaml

    from bftsim3 import dashboard_advanced as dash

    dossier = dossier or dash.SCENARIO_DIR
    base = dash._base_config(dash.DEFAULT_YAML)
    v0 = dash._widget_defaults(base, None)
    ecrits = []
    for ex in EXEMPLES:
        chemin = dossier / f"{dash._slug(ex.nom)}.yaml"
        if chemin.exists() and not remplacer:
            continue
        # Pas de YAML de base introuvable enregistré : il afficherait un avertissement.
        yaml_base = dash.DEFAULT_YAML if dash._resolve_yaml(dash.DEFAULT_YAML) else ""
        params = dash._build_params(_curseurs(v0, ex.curseurs), yaml_base, base)
        chemin = dash.save_scenario(ex.nom, params, dossier)
        corps = yaml.safe_load(chemin.read_text(encoding="utf-8"))
        corps["role"] = ex.role
        corps["description"] = description(ex)
        chemin.write_text(yaml.safe_dump(corps, allow_unicode=True, sort_keys=False),
                          encoding="utf-8")
        ecrits.append(chemin)
    return ecrits


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dossier", type=Path, default=None)
    ap.add_argument("--remplacer", action="store_true")
    a = ap.parse_args()
    for p in ecrire(a.dossier, a.remplacer):
        print(p)
