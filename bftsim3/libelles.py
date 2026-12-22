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
        df["mode"] = df["mode"].map(lambda v: MODES_CARBONE.get(v, v) if isinstance(v, str)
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
