"""Libellés français des codes internes affichés à l'écran ou exportés (journal des actions,
sources de carbone, modes…). Les codes restent en anglais dans le moteur et les fichiers YAML."""

from __future__ import annotations

from typing import Any

import pandas as pd

from bftsim3.biology import CARBON_SOURCES

ACTIONS = {
    "floc_seed": "Ensemencement en floc", "carbon": "Carbone", "purge": "Purge des boues",
    "exchange": "Échange d'eau", "sludge_drain": "Curage du sédiment", "salt": "Salage",
    "po4_dose": "Apport de phosphore", "probiotic": "Probiotique",
    "outage": "Panne d'aération", "bicarbonate": "Bicarbonate",
}

SOURCES_CARBONE = {k: s.label for k, s in CARBON_SOURCES.items()}

MODES_CARBONE = {"continu": "continu (pilote)", "quotidien": "une fois par jour",
                 "tan": "seulement si le TAN dépasse le seuil"}
MODES_BICARBONATE = {"ph": "un peu chaque jour, pour le pH", "alk_min": "alcalinité sous le minimum"}

# Colonnes du journal des actions, dans l'ordre d'affichage.
COLONNES_ACTIONS = {
    "t_d": "jour", "action": "action", "source": "produit",
    "amount_product_g": "produit (g)", "amount_gCOD": "carbone apporté (g DCO)",
    "amount_kg": "quantité (kg)", "amount_m3": "eau (m³)", "amount_kg_ms": "boues retirées (kg MS)",
    "amount_ms": "floc ajouté (kg MS)", "floc_ms_before": "floc avant (g MS/m³)",
    "amount_gP": "phosphore (g P)", "amount_cfu_ml": "probiotique (UFC/mL)",
    "end_d": "fin (jour)", "aer_mult": "aération restante (part)",
    "mode": "mode de dosage", "tan_mg_l": "TAN mesuré (mg N/L)", "rejeu": "noté par la ferme",
}


def nom_action(code: Any) -> str:
    return ACTIONS.get(str(code), str(code))


def actions_fr(actions: list[dict[str, Any]] | pd.DataFrame) -> pd.DataFrame:
    """Journal des actions entièrement en français : colonnes, types d'action et valeurs."""
    df = pd.DataFrame(actions).copy()
    if df.empty:
        return df
    df = df.sort_values("t_d", kind="stable")
    df.insert(1, "action", df["kind"].map(nom_action))
    df = df.drop(columns=["kind"])
    if "source" in df:
        df["source"] = df["source"].map(lambda v: SOURCES_CARBONE.get(v, v) if isinstance(v, str)
                                        else v)
    if "mode" in df:
        df["mode"] = df["mode"].map(lambda v: {**MODES_CARBONE, **MODES_BICARBONATE}.get(v, v) if isinstance(v, str)
                                    else v)
    if "rejeu" in df:
        df["rejeu"] = df["rejeu"].map(lambda v: "oui" if v == 1.0 else "")
    ordre = [c for c in COLONNES_ACTIONS if c in df] + [c for c in df if c not in COLONNES_ACTIONS]
    return df[ordre].rename(columns=COLONNES_ACTIONS)


# Variables d'état du moteur (export CSV) : nom français et unité.
ETATS = {
    "TAN": "Azote ammoniacal TAN (g N/m³)", "NO2": "Nitrite NO2 (g N/m³)",
    "NO3": "Nitrate NO3 (g N/m³)", "O2": "Oxygène dissous (g/m³)",
    "ALK": "Alcalinité (eq/m³)", "DIC": "Carbone inorganique dissous (g C/m³)",
    "SS": "Matière organique soluble (g DCO/m³)", "SMEL": "Mélasse dissoute (g DCO/m³)",
    "XH": "Bactéries hétérotrophes (g DCO/m³)", "XS": "Matière organique lente (g DCO/m³)",
    "XALG": "Algues (g DCO/m³)", "XAOB": "Bactéries ammoniac → nitrite (g DCO/m³)",
    "XNOB": "Bactéries nitrite → nitrate (g DCO/m³)", "XI": "Matière inerte (g DCO/m³)",
    "N2": "Azote gazeux dissous (g N/m³)", "UREA": "Urée (g N/m³)",
    "PO4": "Phosphate PO4 (g P/m³)", "SAL": "Salinité (g/m³)", "CL": "Chlorure (g/m³)",
    "XMIN": "Matière minérale en suspension (g/m³)", "DEPTH": "Profondeur (m)",
    "HOUR": "Heure du jour", "TEMP": "Température (°C)", "PAR": "Lumière (PAR)",
    "XSED": "Boue organique au fond (g DCO/m²)", "XSED_MIN": "Boue minérale au fond (g/m²)",
    "SO4": "Sulfate (g S/m³)", "H2S": "Sulfure H2S (g S/m³)", "XEPS": "EPS du floc (g DCO/m³)",
    "DFLOC": "Diamètre du floc (réservé)", "CXH": "Décanteur : bactéries (g DCO/m³)",
    "CXS": "Décanteur : matière lente (g DCO/m³)", "CXALG": "Décanteur : algues (g DCO/m³)",
    "CXI": "Décanteur : matière inerte (g DCO/m³)", "CXMIN": "Décanteur : minéraux (g/m³)",
    "TAIR": "Température de l'air (réservé)", "SOLAR": "Rayonnement solaire (réservé)",
    "WIND": "Vent (réservé)", "AER_MULT": "Aération disponible (part)",
    "XF": "Fibres et fèces non digestibles (g DCO/m³)",
}


# Qui a décidé chaque action, et pourquoi elle a lieu (vue de détail).
ORIGINES = ("noté par la ferme", "pilote (dosage continu)", "règle automatique du scénario",
            "démarrage du cycle", "événement programmé (test)")

POURQUOI = {
    "carbon": "Nourrir les bactéries du floc pour qu'elles transforment l'ammoniac des "
              "poissons en floc. Continu : un peu en permanence, freiné par le pilote quand "
              "l'oxygène baisse ou que les MES sont trop hautes. Une fois par jour : dose "
              "calculée sur l'ammoniac de la veille. Seuil TAN : seulement si le TAN dépasse "
              "le seuil choisi.",
    "purge": "Retirer du floc en suspension quand les MES dépassent la cible : trop de floc "
             "bouche les branchies et consomme l'oxygène.",
    "sludge_drain": "Vider la boue tombée au fond quand elle dépasse le seuil : sinon elle "
                    "pourrit, consomme l'oxygène et peut produire du H2S. Le curage sort aussi "
                    "de l'eau (boue liquide).",
    "exchange": "Remplacer une partie de l'eau quand le nitrate (NO3) dépasse le seuil.",
    "salt": "Ajouter du sel quand le nitrite (NO2) monte : le chlorure protège les poissons "
            "de la toxicité du nitrite.",
    "po4_dose": "Ajouter du phosphore quand le phosphate (PO4) descend sous le minimum : les "
                "bactéries en ont besoin pour pousser.",
    "bicarbonate": "Remonter l'alcalinité et le pH : la nitrification les fait baisser. Un peu "
                   "chaque jour quand le pH passe sous le pH visé (total du jour), et une dose "
                   "quand l'alcalinité passe sous le minimum choisi.",
    "probiotic": "Dose de probiotique programmée tous les X jours.",
    "floc_seed": "Ensemencer le bassin en floc au démarrage pour que les bactéries "
                 "s'installent plus vite.",
    "outage": "Panne d'aération simulée pour tester la résistance du bassin.",
}


CODE_ACTION = {v: k for k, v in ACTIONS.items()}


def origine(a: dict[str, Any]) -> str:
    """Qui a décidé l'action : la ferme (rejeu), le pilote, une règle du scénario…"""
    kind = a.get("kind")
    if a.get("rejeu") == 1.0:
        return ORIGINES[0]
    if kind == "carbon":
        return ORIGINES[1] if a.get("mode") in (None, "continu") or pd.isna(a.get("mode")) \
            else ORIGINES[2]
    if kind == "floc_seed":
        return ORIGINES[3]
    if kind == "outage":
        return ORIGINES[4]
    return ORIGINES[2]


_SOMMES = ("produit (g)", "carbone apporté (g DCO)", "quantité (kg)", "eau (m³)",
           "boues retirées (kg MS)", "floc ajouté (kg MS)", "phosphore (g P)")


def actions_detaillees(actions: list[dict[str, Any]]) -> pd.DataFrame:
    """Journal complet en français, avec la colonne « décidé par »."""
    df = actions_fr(actions)
    if df.empty:
        return df
    df.insert(2, "décidé par", [origine(a) for a in sorted(
        (dict(x) for x in actions), key=lambda x: x["t_d"])])
    return df.drop(columns=["noté par la ferme"], errors="ignore")


def actions_par_jour(detail: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par jour, par action et par origine : nombre et quantités du jour."""
    if detail.empty:
        return detail
    df = detail.assign(jour=detail["jour"].astype(float).floordiv(1).astype(int))
    cles = ["jour", "action", "décidé par"]
    if "produit" in df:
        df["produit"] = df["produit"].fillna("")
        cles.append("produit")
    sommes = [c for c in _SOMMES if c in df]
    out = (df.groupby(cles, sort=True)
           .agg(**{"fois dans la journée": ("action", "size")},
                **{c: (c, lambda s: s.sum(min_count=1)) for c in sommes})
           .reset_index())
    return out.dropna(axis=1, how="all")
