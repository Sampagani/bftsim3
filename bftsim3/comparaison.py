"""Comparaison de scénarios : indicateurs, écarts de réglages et courbes superposées.

Fonctions pures (sans Streamlit) appelées par la page « Comparer » du tableau de bord. Elles
prennent le dictionnaire ``data`` et la configuration ``cfgp`` que renvoie
``dashboard_advanced._simulate``.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import pandas as pd
from bftsim3 import eaux, libelles

# (clé, libellé, unité, chiffres, sens : +1 = plus haut est mieux, -1 = plus bas, 0 = neutre)
INDICATEURS: tuple[tuple[str, str, str, int, int], ...] = (
    ("w_final", "Poids final", "g", 0, +1),
    ("biomasse", "Biomasse finale", "kg", 0, +1),
    ("fcr_dist", "FCR (aliment distribué)", "", 3, -1),
    ("fcr", "FCR ingéré", "", 3, -1),
    ("survie", "Survie", "%", 1, +1),
    ("aliment", "Aliment distribué", "kg", 0, 0),
    ("marge", "Marge", "¤", 0, +1),
    ("cout_kg", "Coût par kg de poisson", "¤/kg", 2, -1),
    ("kwh_kg", "Électricité par kg", "kWh/kg", 2, -1),
    ("o2_min", "O₂ minimum", "mg/L", 2, +1),
    ("nh3_max", "NH₃ libre maximum", "mg N/L", 3, -1),
    ("no2_max", "Nitrite maximum", "mg N/L", 2, -1),
    ("no3_final", "Nitrate final", "mg N/L", 0, -1),
    ("tss_moy", "MES moyennes", "mg/L", 0, 0),
    ("alk_min", "Alcalinité titrée minimum", "mg CaCO₃/L", 0, +1),
    ("carbone", "Carbone ajouté (produit)", "kg", 0, -1),
    ("bicarbonate", "Bicarbonate ajouté", "kg", 1, -1),
    ("sel", "Sel ajouté", "kg", 1, -1),
    ("eau", "Eau ajoutée pendant le cycle", "m³", 1, -1),
    ("purges", "Nombre de purges", "", 0, 0),
)
LIBELLES = {k: lab for k, lab, *_ in INDICATEURS}
# Indicateurs exprimés dans une monnaie : « ¤ » dans l'unité est remplacé par le code de monnaie.
MONETAIRES = tuple(k for k, _, unite, *_ in INDICATEURS if "¤" in unite)


def monnaie_de(data: Mapping[str, Any]) -> str:
    """Code de monnaie d'un résultat ("" pour un résultat d'avant le choix de la monnaie)."""
    return str((data.get("meta") or {}).get("monnaie") or "")


def monnaie_commune(codes: Sequence[str]) -> str | None:
    """Le code si tous les résultats ont la même monnaie précisée, sinon None."""
    uniques = set(codes)
    return uniques.pop() if len(uniques) == 1 and "" not in uniques else None


def unite(unite_brute: str, monnaie: str | None) -> str:
    """Unité affichée : « ¤ » remplacé par la monnaie (ou par « monnaie » si elle varie)."""
    return unite_brute.replace("¤", monnaie or "monnaie")

# Courbes proposées : colonne de data["frame"] -> libellé avec unité
COURBES: dict[str, str] = {
    "w": "Poids moyen (g)", "biomass": "Biomasse (kg)", "fcr_dist": "FCR cumulé (distribué)",
    "fcr": "FCR cumulé (ingéré)",
    "surv": "Survie (%)", "density": "Densité (kg/m³)", "o2": "O₂ (mg/L)",
    "tan": "TAN (mg N/L)", "nh3": "NH₃ libre (mg N/L)", "no2": "Nitrite (mg N/L)",
    "no3": "Nitrate (mg N/L)", "ph": "pH", "alk_caco3": "Alcalinité titrée (mg CaCO₃/L)",
    "tss": "MES (mg/L)", "po4": "Phosphate (mg P/L)", "temp": "Température (°C)",
}

# Réglages qu'on peut changer pour créer une variante sans enregistrer de scénario.
# clé du tableau de bord -> (libellé, minimum, maximum, pas)
VARIABLES_VARIANTE: dict[str, tuple[str, float, float, float]] = {
    "ration": ("Ration nominale", 0.75, 1.00, 0.01),
    "n_fish": ("Nombre de poissons", 100.0, 20000.0, 100.0),
    "do": ("Consigne O₂ (mg/L)", 3.0, 7.0, 0.25),
    "tss": ("MES cible de purge (mg/L)", 250.0, 650.0, 10.0),
    "t_c": ("Température (°C)", 23.0, 32.0, 0.5),
    "ratio_cn": ("Ratio C:N du dosage", 8.0, 25.0, 0.1),
    "cp_scale": ("Échelle protéines aliment", 0.85, 1.15, 0.01),
    # Plage publiée ; 0 signifierait « sans plafond » dans le modèle (fish.py), pas « sans floc ».
    "floc_cap": ("Floc mangé au maximum (% ration complète)", 15.0, 60.0, 1.0),
    "floc_prot": ("Protéines du floc (% matière sèche)", 22.0, 34.0, 1.0),
    "kla": ("Transfert d'oxygène, k_La à 20 °C (1/h)", 1.0, 15.0, 0.5),
    "w0": ("Poids initial (g)", 1.0, 200.0, 1.0),
    "volume": ("Volume (m³)", 1.0, 2000.0, 1.0),
}


def _f(x: Any) -> float:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return float("nan")
    return v if math.isfinite(v) else float("nan")


def _max(frame: pd.DataFrame, col: str) -> float:
    return _f(frame[col].max()) if col in frame else float("nan")


def _min(frame: pd.DataFrame, col: str) -> float:
    return _f(frame[col].min()) if col in frame else float("nan")


def indicateurs(data: Mapping[str, Any], cfgp: Mapping[str, Any]) -> dict[str, float]:
    """Indicateurs de fin de cycle d'un run du tableau de bord."""
    s, eco, frame, u = data["stats"], data["eco"], data["frame"], data["inputs"]
    c_per_eq = _f(((cfgp.get("bio") or {}).get("C_per_eq")))
    kg_par_eq = 0.084007 if (c_per_eq > 0.0) else 0.037046   # NaHCO3 ou Ca(OH)2, cf. economics
    return {
        "w_final": _f(s.get("w_mean_g")),
        "biomasse": _f(s.get("biomass_kg")),
        "fcr_dist": _f(s.get("fcr_nominal")),
        "fcr": _f(s.get("fcr_eaten")),
        "survie": _f(s.get("survival_pct")),
        # Distribué (ration), pas mangé ; anciens résultats sans ce total : l'aliment mangé.
        "aliment": _f(s.get("feed_nominal_kg", s.get("feed_kg"))),
        "marge": _f(eco.get("net_margin")),
        "cout_kg": _f(eco.get("cost_per_kg_fish")),
        "kwh_kg": _f(eco.get("kwh_per_kg_fish")),
        "o2_min": _min(frame, "o2"),
        "nh3_max": _max(frame, "nh3"),
        "no2_max": _max(frame, "no2"),
        "no3_final": _f(frame["no3"].iloc[-1]) if "no3" in frame else float("nan"),
        "tss_moy": _f(frame["tss"].mean()) if "tss" in frame else float("nan"),
        "alk_min": _min(frame, "alk_caco3"),
        "carbone": _f(u.get("carbon_product_g", 0.0)) / 1000.0,
        "bicarbonate": _f(u.get("alk_eq", 0.0)) * kg_par_eq,
        "sel": _f(u.get("salt_added_kg", 0.0)),
        # Total du moteur : évaporation, purge, renouvellement et curage déjà compris.
        "eau": _f(u.get("water_m3", 0.0)),
        "purges": _f(data["meta"].get("purges")),
    }


def tableau_indicateurs(resultats: Sequence[tuple[str, Mapping[str, float]]],
                        monnaie: str | None = None) -> pd.DataFrame:
    """Une ligne par indicateur, une colonne par scénario, puis l'écart (%) de chaque scénario
    au premier, qui sert de référence. ``monnaie`` : code commun aux résultats, ou None."""
    noms = [n for n, _ in resultats]
    lignes = []
    for cle, lab, brute, _, _ in INDICATEURS:
        u = unite(brute, monnaie)
        ligne: dict[str, Any] = {"indicateur": f"{lab} ({u})" if u else lab}
        ref = resultats[0][1].get(cle, float("nan"))
        for nom, ind in resultats:
            ligne[nom] = ind.get(cle, float("nan"))
        for nom, ind in resultats[1:]:
            v = ind.get(cle, float("nan"))
            ligne[f"écart {nom} (%)"] = (100.0 * (v - ref) / abs(ref)
                                         if math.isfinite(v) and math.isfinite(ref)
                                         and abs(ref) > 1e-12 else float("nan"))
        lignes.append(ligne)
    df = pd.DataFrame(lignes)
    return df[["indicateur"] + noms + [c for c in df.columns if c.startswith("écart ")]]


ECART_MIN_PCT = 2.0      # sous cet écart, deux résultats sont dits équivalents : pas de gagnant


def meilleur(resultats: Sequence[tuple[str, Mapping[str, float]]],
             ignorer: Sequence[str] = ()) -> dict[str, str]:
    """Pour chaque indicateur orienté, le nom du scénario le meilleur ; aucun si l'écart avec
    le deuxième est sous ``ECART_MIN_PCT`` : le modèle n'est pas précis à ce point.
    ``ignorer`` : indicateurs sans gagnant (montants dans des monnaies différentes)."""
    out: dict[str, str] = {}
    for cle, _, _, chiffres, sens in INDICATEURS:
        if sens == 0 or cle in ignorer:
            continue
        vals = [(round(ind.get(cle, float("nan")), chiffres), nom) for nom, ind in resultats]
        vals = [(v, n) for v, n in vals if math.isfinite(v)]
        if len(vals) < 2:
            continue
        best = max(v for v, _ in vals) if sens > 0 else min(v for v, _ in vals)
        gagnants = [n for v, n in vals if v == best]
        if len(gagnants) != 1:
            continue
        ecart = min(abs(best - v) for v, n in vals if n != gagnants[0])
        if ecart > ECART_MIN_PCT / 100.0 * max(abs(v) for v, _ in vals):
            out[cle] = gagnants[0]
    return out


def _aplatir(d: Mapping[str, Any], prefixe: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in d.items():
        cle = f"{prefixe}{k}"
        if isinstance(v, Mapping):
            out.update(_aplatir(v, cle + "."))
        elif isinstance(v, (list, tuple)):
            out[cle] = repr([list(x) if isinstance(x, (list, tuple)) else x for x in v])
        else:
            out[cle] = v
    return out


# Noms lisibles des entrées les plus courantes (clé aplatie -> libellé). Les autres gardent
# leur nom technique, préfixé de leur groupe.
LIBELLES_ENTREES: dict[str, str] = {
    "top.duration_d": "Durée du cycle (j)",
    "top.volume_m3": "Volume du bassin (m³)",
    "top.depth_m": "Profondeur (m)",
    "top.t_c": "Température de l'eau (°C)",
    "top.n_fish": "Nombre de poissons",
    "top.w0_g": "Poids initial (g)",
    "top.purge_tss_cible": "Purge : MES cible (g/m³)",
    "top.purge_interval_d": "Purge : intervalle (j)",
    "top.purge_c_conc": "Purge : facteur de concentration",
    "top.exchange_no3_cible": "Renouvellement : nitrate cible (mg N/L)",
    "top.exchange_interval_d": "Renouvellement : intervalle (j)",
    "top.sludge_target_ms_gMS_m2": "Curage : boue cible (g MS/m²)",
    "top.sludge_target_gCOD_m2": "Curage : boue organique cible (g DCO/m²)",
    "top.sludge_interval_d": "Curage : intervalle (j)",
    "top.dt_max_min": "Précision : pas de calcul (min)",
    "top.record_min": "Précision : pas d'enregistrement (min)",
    "top.solver_rtol": "Précision : tolérance du solveur",
    "top.outages": "Pannes d'aération (début, fin, puissance)",
    "engine_opts.carbon_mode": "Carbone : mode d'apport",
    "engine_opts.carbon_heure_h": "Carbone : heure de l'apport (h)",
    "engine_opts.carbon_tan_seuil": "Carbone : seuil de TAN (mg N/L)",
    "engine_opts.carbon_interval_d": "Carbone : intervalle (j)",
    "engine_opts.temp_amp_c": "Amplitude jour/nuit de la température (°C)",
    "sections.pilot.enabled": "Pilote adaptatif activé",
    "sections.pilot.feed_frac_base": "Ration (part de la table)",
    "sections.pilot.feed_frac_min": "Ration plancher",
    "sections.pilot.fcr_target_max": "FCR cible max",
    "sections.pilot.tss_cible": "Pilote : MES cible (g/m³)",
    "sections.pilot.o2_hypoxia": "Pilote : seuil d'hypoxie (mg/L)",
    "sections.pilot.uia_alert": "Pilote : alerte NH₃ (mg N/L)",
    "sections.pilot.target_do": "Pilote : O₂ visé (mg/L)",
    "sections.bio.carbon_source": "Carbone : source",
    "sections.bio.carbon_ratio": "Carbone : rapport C/N",
    "sections.bio.DO_cible": "O₂ visé par l'aération (mg/L)",
    "sections.bio.k_La_20": "Transfert d'oxygène k_La à 20 °C (1/h)",
    "sections.fish.feed_frac": "Ration (part de la table)",
    "sections.fish.cp_scale": "Protéine de l'aliment (facteur)",
    "sections.fish.f_floc_diet_max": "Part maximale de floc dans le régime",
    "sections.fish.prot_floc_max": "Protéines du floc, au maximum (g/g de matière sèche)",
    "sections.fish.meals_per_day": "Repas par jour",
    "sections.fish.probiotic_cfu_ml": "Probiotique : dose (UFC/mL)",
    "sections.fish.probiotic_interval_d": "Probiotique : intervalle (j)",
    "sections.eco.fish_per_kg": "Prix de vente du poisson (/kg)",
    "sections.eco.feed_per_kg": "Prix de l'aliment (/kg)",
    "sections.eco.molasses_per_kg": "Prix de la mélasse (/kg)",
    "sections.eco.kwh": "Prix du kWh",
    "sections.eco.water_per_m3": "Prix de l'eau (/m³)",
    "sections.eco.alk_per_kg": "Prix du bicarbonate (/kg)",
    "monnaie": "Monnaie",
}
_ENTREES_IGNOREES = ("yaml",)
# Un seul réglage du formulaire, écrit à deux endroits du modèle : copie -> original.
_COPIES = {"sections.pilot.feed_frac_base": "sections.fish.feed_frac",
           "sections.pilot.target_do": "sections.bio.DO_cible"}


def _valeur_lisible(v: Any) -> str:
    if isinstance(v, bool):
        return "oui" if v else "non"
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "—"
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v)


_COMPOSITION = (("cp", "protéine", 100.0, "%"), ("fat", "lipides", 100.0, "%"),
                ("fiber", "fibres", 100.0, "%"), ("ash", "cendres", 100.0, "%"),
                ("moisture", "humidité", 100.0, "%"), ("P", "phosphore", 100.0, "%"),
                ("prix", "prix", 1.0, ""))


def _programme_lisible(al: Mapping[str, Any] | None) -> str:
    """« Alevin 40 % jusqu'à 10 g → … → Finition 28 % » ; sans programme : aliment unique."""
    prog = (al or {}).get("programme") or []
    if not prog:
        return "aliment par défaut du modèle (un seul)"
    morceaux = []
    for t in prog:
        jusqua = t.get("jusqu_a_g")
        morceaux.append(f"{t.get('aliment')}" + (f" jusqu'à {jusqua:g} g"
                                                  if isinstance(jusqua, (int, float)) else ""))
    return " → ".join(morceaux)


def _composition_lisible(a: Mapping[str, Any]) -> str:
    parts = []
    for cle, lib, facteur, u in _COMPOSITION:
        v = a.get(cle)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            parts.append(f"{lib} {v * facteur:.3g}{' ' + u if u else ''}")
    return ", ".join(parts) or "—"


def _lignes_aliments(params: Sequence[tuple[str, Mapping[str, Any]]]) -> list[dict[str, str]]:
    """Programme d'aliments en une ligne lisible ; composition d'un aliment seulement si elle
    diffère entre les scénarios qui l'utilisent (« non utilisé » pour les autres)."""
    noms = [n for n, _ in params]
    progs = {n: _programme_lisible(p.get("aliments")) for n, p in params}
    lignes = []
    if len(set(progs.values())) > 1:
        lignes.append({"entrée": "Programme d'aliments", **progs})
    cats = {n: dict((p.get("aliments") or {}).get("catalogue") or {}) for n, p in params}
    for aliment in sorted(set().union(*(set(c) for c in cats.values()))):
        compo = {n: _composition_lisible(c[aliment]) for n, c in cats.items() if aliment in c}
        if len(set(compo.values())) > 1:
            lignes.append({"entrée": f"Composition « {aliment} »",
                           **{n: compo.get(n, "non utilisé") for n in noms}})
    return lignes


_AUTRES_LIBELLES = {
    "sections.bio.alpha_aer": "Transfert d'oxygène en eau sale (facteur alpha)",
    "sections.bio.alpha_tss_k": "Baisse du transfert d'oxygène avec les MES",
    "sections.bio.probiotic_interval_d": "Probiotique : intervalle entre doses (j)",
    "sections.bio.probiotic_cfu_ml": "Probiotique : dose (UFC/mL)",
    "sections.fish.ne_on": "Besoin énergétique détaillé (énergie nette)",
    "sections.fish.ed_inc_const": "Énergie digestible : valeur fixe (kJ/g)",
    "sections.fish.ration_ft_on": "Ration corrigée par la température",
    "sections.fish.ration_appetit_on": "Ration limitée à l'appétit",
    "sections.fish.probiotic_uia_protection": "Probiotique : protection contre l'ammoniac",
    "sections.fish.probiotic_adc_gain": "Probiotique : gain de digestibilité",
    "sections.fish.probiotic_stress_protection": "Probiotique : protection contre le stress",
    "sections.eco.sae_kgO2_kWh": "Rendement de l'aérateur (kg O₂/kWh)",
    "sections.eco.salt_per_kg": "Prix du sel (/kg)",
    "sections.eco.phosphorus_per_kg": "Prix du phosphore (/kg de P)",
    "sections.eco.probiotic_per_kg": "Prix du probiotique (/kg)",
    "sections.eco.probiotic_g_m3": "Dose de probiotique (g/m³ par apport)",
    "sections.eco.probiotic_interval_j": "Probiotique : jours entre deux apports",
    "engine_opts.solver_rtol": "Solveur : tolérance relative",
    "engine_opts.solver_atol": "Solveur : tolérance absolue",
    "engine_opts.salt_no2_cible_ratio": "Sel : rapport chlorure / nitrite visé",
    "engine_opts.po4_min_cible": "Phosphore : minimum visé (mg P/L)",
    "engine_opts.alk_min_cible": "Alcalinité minimum (mg CaCO₃/L)",
    "eco_opts.fingerling_price": "Prix d'un alevin",
    "eco_opts.fixed_cost_per_d": "Frais fixes par jour",
    "eco_opts.premier_remplissage": "Eau du premier remplissage comptée",
}


def libelle_entree(cle: str) -> str:
    """Nom français d'un réglage (clé du format de paramètres du tableau de bord)."""
    from bftsim3 import catalogue as cat
    if cle in LIBELLES_ENTREES:
        return LIBELLES_ENTREES[cle]
    if cle in _AUTRES_LIBELLES:
        return _AUTRES_LIBELLES[cle]
    court = cle.removeprefix("sections.")
    return cat.DESCRIPTIONS.get(court) or court


def entrees_modifiees(params: Sequence[tuple[str, Mapping[str, Any]]]) -> pd.DataFrame:
    """Entrées qui changent d'un scénario à l'autre, avec un nom lisible et des valeurs en
    texte : une ligne par entrée, une colonne par scénario. Un réglage que le modèle garde à
    deux endroits n'est compté qu'une fois, tant que ses deux valeurs sont égales."""
    noms = [n for n, _ in params]
    lignes = _lignes_aliments(params)
    eaux_claires = {n: eaux.resume(p.get("eau")) for n, p in params}
    if len(set(eaux_claires.values())) > 1:
        lignes.append({"entrée": "Eau claire (analyse)", **eaux_claires})
    df = ecarts_reglages([(n, {k: v for k, v in p.items() if k not in ("aliments", "eau")})
                          for n, p in params])
    df = df[~df["réglage"].isin(_ENTREES_IGNOREES)]
    textes = {str(r["réglage"]): [_valeur_lisible(r[n]) for n in noms] for _, r in df.iterrows()}
    for _, ligne in df.iterrows():
        cle = str(ligne["réglage"])
        if cle in _COPIES and textes[cle] == textes.get(_COPIES[cle]):
            continue
        lib = libelle_entree(cle)
        trad = _VALEURS_LISIBLES.get(cle, {})
        absent = _SI_ABSENT.get(cle, "—")
        lignes.append({"entrée": lib, **{
            n: absent if (x := _valeur_lisible(ligne[n])) == "—" else trad.get(ligne[n], x)
            for n in noms}})
    return pd.DataFrame(lignes, columns=["entrée"] + noms)


_SOURCES_CARBONE = libelles.SOURCES_CARBONE
_VALEURS_LISIBLES: dict[str, dict[Any, str]] = {
    "sections.bio.carbon_source": _SOURCES_CARBONE,
    "engine_opts.carbon_mode": libelles.MODES_CARBONE,
    "sections.fish.meals_per_day": {0: "selon le poids"},
}
# Réglage écrit seulement s'il a été choisi : sans lui, la valeur par défaut du modèle s'applique.
_SI_ABSENT = {"sections.fish.meals_per_day": "réglage par défaut"}


def ecarts_reglages(params: Sequence[tuple[str, Mapping[str, Any]]]) -> pd.DataFrame:
    """Réglages qui diffèrent entre scénarios (format de paramètres du tableau de bord).

    Sert à vérifier qu'une comparaison est « toutes choses égales par ailleurs »."""
    plats = [(nom, _aplatir(p)) for nom, p in params]
    cles = sorted(set().union(*(set(p) for _, p in plats)))
    lignes = []
    for cle in cles:
        vals = [p.get(cle) for _, p in plats]
        if len({repr(v) for v in vals}) > 1:
            lignes.append({"réglage": cle, **{nom: p.get(cle) for nom, p in plats}})
    return pd.DataFrame(lignes, columns=["réglage"] + [n for n, _ in params])


# Quatre teintes nettement distinctes (aussi pour les daltonismes courants).
PALETTE = ("#257de0", "#f47230", "#00b894", "#6a4ce2")   # même ordre que les graphiques


def moyenne_journaliere(t: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Moyenne par jour entier (efface le cycle jour/nuit) ; t = milieu du jour.

    Les jours incomplets sont retirés."""
    t, y = np.asarray(t, dtype=float), np.asarray(y, dtype=float)
    g = pd.DataFrame({"j": np.floor(t + 1e-9), "y": y}).groupby("j")["y"].agg(["mean", "size"])
    # Un jour avec moins de la moitié des points habituels (dernier instant isolé) n'a pas de
    # moyenne journalière : il est retiré.
    g = g[g["size"] >= 0.5 * g["size"].median()]
    return g.index.to_numpy() + 0.5, g["mean"].to_numpy()


def spec_superposee(series: Sequence[tuple[str, np.ndarray, np.ndarray]], titre_y: str,
                    *, points_max: int = 600, journalier: bool = False) -> dict[str, Any]:
    """Graphique ECharts : une courbe par scénario, axe x en jours (grilles de temps libres)."""
    traces = []
    for nom, t, y in series:
        t, y = np.asarray(t, dtype=float), np.asarray(y, dtype=float)
        if journalier:
            t, y = moyenne_journaliere(t, y)
        pas = max(1, len(t) // points_max)
        data = [[round(float(a), 4), None if not math.isfinite(b) else round(float(b), 6)]
                for a, b in zip(t[::pas], y[::pas])]
        traces.append({"name": nom, "type": "line", "showSymbol": False, "data": data,
                       "connectNulls": True, "lineStyle": {"width": 1.8}})
    return {
        "animation": False,
        "color": list(PALETTE),
        "tooltip": {"trigger": "axis", "valueFormatter": "%,.3g"},
        "legend": {"top": 0, "type": "scroll", "itemWidth": 14, "itemHeight": 8},
        "grid": {"left": 12, "right": 18, "top": 36, "bottom": 28, "containLabel": True},
        "xAxis": {"type": "value", "name": "jours", "nameLocation": "end", "min": 0},
        "yAxis": {"type": "value", "name": titre_y, "nameLocation": "end", "nameGap": 10,
                  "scale": True},
        "series": traces,
    }
