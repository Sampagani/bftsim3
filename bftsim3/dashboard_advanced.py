r"""Tableau de bord BFTSim v2 : conduite, bilans exacts, diagnostic terrain et export.

Lancement (depuis la racine du dépôt) :
    .\.venv\Scripts\streamlit.exe run bftsim3\dashboard_advanced.py

Auto-vérification hors Streamlit :
    python -m bftsim3.dashboard_advanced --selftest
"""

from __future__ import annotations

import copy
import hashlib
import html as _h
import inspect
import json
import math
import os
import re
import sys
from datetime import date, datetime, timedelta
from dataclasses import fields, is_dataclass, replace
from pathlib import Path
from typing import Any, Sequence

# `streamlit run bftsim3/...` n'ajoute que le dossier du script au sys.path :
# la racine du dépôt doit l'être pour importer le paquet bftsim3.
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import numpy as np
import pandas as pd
import streamlit as st
import yaml

from bftsim3.advisor import FarmCheckInput, PilotConfig, audit_farm_observations
from bftsim3 import catalogue as cat
from bftsim3 import comparaison as cmp
from bftsim3 import admin, aliments, calage, comptes, croissance, eaux, etudes, ferme, fiches, jobs, journal_eco, libelles
from bftsim3 import guide, limites, reglages_web, sondes, strategie, suivi, systemes
from bftsim3 import resultats as sims
from bftsim3 import store
from bftsim3 import terrain
from bftsim3.biology import CARBON_SOURCES, BioParams
from bftsim3.chemistry import MOLAR_MASS_P, co2_sat_weiss, o2_sat_bk, pka_h2s, pka_nh4, speciate_newton
from bftsim3.economics import MONNAIES, compute_economics, libelle_monnaie, run_from_config
from bftsim3.engine import _HEURE_DEPART
from bftsim3.scenario import EcoParams, ScenarioConfig, load_scenario_v2
from bftsim3.states import PARTICULATE_COD, S, tss_gMS_m3

# Nom attendu du YAML de base ; l'ancien nom « (2) » reste reconnu (voir _find_default_yaml).
_DEFAULT_YAML_NAMES = ("scenario_bftsim.yaml", "scenario_bftsim (2).yaml")
# Tolérance du solveur -> (rtol, atol, secondes de calcul par jour simulé, mesurées sur 2 cœurs).
PRECISIONS: dict[str, tuple[float, float, float]] = {
    "Rapide": (1e-3, 1e-6, 0.07),
    "Standard": (1e-4, 1e-7, 0.15),
    "Référence": (1e-5, 1e-8, 0.40),
}


# --------------------------------------------------------------------------- scénarios enregistrés
SCENARIO_DIR = store.dossier_scenarios()   # BFTSIM_SCENARIOS, sinon <dépôt>/scenarios
SCENARIO_SCHEMA = "bftsim3-dashboard/1"
DRAIN_MODES = ["Total MS (g MS/m²)", "Organique seul (g COD/m²)"]


def _resolve_yaml(path: str) -> Path | None:
    """Fichier YAML existant : chemin tel quel, puis relatif à la racine du projet, puis à scenarios/."""
    if not str(path).strip():
        return None
    p = Path(path)
    for cand in ((p,) if p.is_absolute() else (p, _ROOT / p, SCENARIO_DIR / p)):
        if cand.is_file():
            return cand.resolve()
    return None


def _find_default_yaml() -> str:
    """Premier YAML de base trouvé (scenarios/, racine, dossier courant) ; sinon le nom attendu."""
    for name in _DEFAULT_YAML_NAMES:
        for base in (SCENARIO_DIR, _ROOT, Path.cwd()):
            if (base / name).is_file():
                return str((base / name).resolve())
    return _DEFAULT_YAML_NAMES[0]


def _yaml_signature(path: str) -> str:
    """Empreinte du contenu du YAML : le cache disque se renouvelle quand le fichier change."""
    p = _resolve_yaml(path)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p is not None else ""


DEFAULT_YAML = _find_default_yaml()


def _slug(name: str) -> str:
    """Nom de fichier sûr : lettres (accents compris), chiffres, espace, - et _."""
    clean = "".join(c if (c.isalnum() or c in " -_") else "_" for c in name.strip())
    clean = " ".join(clean.split())[:80].strip(" ._")
    if not clean:
        raise ValueError("Nom de scénario vide")
    return clean


def list_scenarios(folder: Path = SCENARIO_DIR) -> list[str]:
    """Noms des scénarios enregistrés (fichiers YAML au format du tableau de bord)."""
    if not folder.is_dir():
        return []
    names = []
    for f in sorted(folder.glob("*.yaml"), key=lambda x: x.stem.lower()):
        try:
            raw = yaml.safe_load(f.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            continue
        if isinstance(raw, dict) and raw.get("schema") == SCENARIO_SCHEMA:
            names.append(f.stem)
    return names


def _scenario_existant(name: str) -> str | None:
    """Scénario enregistré qu'un enregistrement sous ce nom remplacerait (majuscules ignorées :
    Windows les confond dans les noms de fichier)."""
    try:
        cherche = _slug(name).casefold()
    except ValueError:
        return None
    return next((n for n in list_scenarios() if n.casefold() == cherche), None)


def _scenarios_avec_aliment(noms: Sequence[str]) -> list[str]:
    """Scénarios enregistrés dont le programme utilise l'un de ces aliments."""
    out = []
    for n in list_scenarios():
        try:
            prog = (load_scenario(n).get("aliments") or {}).get("programme") or []
        except Exception:                                  # fichier illisible : signalé ailleurs
            continue
        if any(t.get("aliment") in noms for t in prog):
            out.append(n)
    return out


def save_scenario(name: str, params: dict[str, Any], folder: Path = SCENARIO_DIR) -> Path:
    """Écrit tous les réglages du tableau de bord ; renvoie le chemin du fichier."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{_slug(name)}.yaml"
    body = {"schema": SCENARIO_SCHEMA, "name": name.strip(),
            "saved_at": datetime.now().isoformat(timespec="seconds"),
            "params": _plain(params)}
    path.write_text(yaml.safe_dump(body, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return path


def scenario_description(name: str, folder: Path = SCENARIO_DIR) -> str:
    """Texte « quoi / pourquoi » d'un scénario (exemples de scenarios_exemples.py) ; sinon ""."""
    try:
        raw = yaml.safe_load((folder / f"{_slug(name)}.yaml").read_text(encoding="utf-8"))
    except (OSError, ValueError, yaml.YAMLError):
        return ""
    return str(raw.get("description") or "") if isinstance(raw, dict) else ""


def load_scenario(name: str, folder: Path = SCENARIO_DIR) -> dict[str, Any]:
    """Relit un scénario enregistré et rétablit les types attendus par le moteur."""
    raw = yaml.safe_load((folder / f"{_slug(name)}.yaml").read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or raw.get("schema") != SCENARIO_SCHEMA:
        raise ValueError(f"{name} : ce n'est pas un scénario du tableau de bord")
    params = dict(raw["params"])
    for key in ("top", "sections", "engine_opts", "eco_opts"):
        params[key] = dict(params.get(key) or {})
    params["sections"] = {k: dict(v or {}) for k, v in params["sections"].items()}
    params["top"]["outages"] = tuple(tuple(float(x) for x in o)
                                     for o in params["top"].get("outages") or ())
    params["yaml"] = str(params.get("yaml") or "")
    return params


# --------------------------------------------------------------------------- config
def _base_config(path: str) -> ScenarioConfig:
    p = _resolve_yaml(path)
    if p is not None:
        return load_scenario_v2(p, force_smart_pilot=True)
    cfg = ScenarioConfig()
    if str(path).strip():
        cfg.warnings.append(
            f"Scénario YAML « {path} » introuvable (dossier courant, racine du projet, "
            f"{SCENARIO_DIR.name}/) : valeurs par défaut du moteur utilisées."
        )
    return cfg


def _apply(cfg: ScenarioConfig, params: dict[str, Any]) -> ScenarioConfig:
    """Applique {top: {...}, sections: {nom: {...}}} sans code par champ."""
    top = dict(params.get("top") or {})
    for sec, vals in (params.get("sections") or {}).items():
        top[sec] = replace(getattr(cfg, sec), **vals)
    for nom in ("init", "makeup"):               # eau de départ, eau neuve : états nommés (JSON)
        if top.get(nom):
            top[nom] = {S[k] if isinstance(k, str) else S(k): float(x)
                        for k, x in top[nom].items()}
    cfg = replace(cfg, **top)
    al = params.get("aliments")
    if al:
        # Programme d'aliments de l'écran : il remplace celui du fichier du scénario.
        feeds = aliments.vers_moteur(al["programme"], al.get("catalogue") or {},
                                     cfg.eco.feed_per_kg)
        cfg = replace(cfg, fish=replace(cfg.fish, feeds=feeds))
    if params.get("eau"):
        # Analyse de l'eau claire : l'eau ajoutée au bassin, et ses sels dès le premier jour.
        claire = {S[k]: x for k, x in eaux.vers_moteur(params["eau"]).items()}
        cfg = replace(cfg, makeup=claire, init={
            **cfg.init, **{S[k]: claire[S[k]] for k in eaux.IONS_DU_DEPART if S[k] in claire}})
    return cfg


def _plain(o: Any) -> Any:
    if is_dataclass(o):
        return {f.name: _plain(getattr(o, f.name)) for f in fields(o)}
    if isinstance(o, dict):
        return {str(k): _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o


def _clamp(val: float, lo: float, hi: float) -> float:
    return float(min(hi, max(lo, float(val))))


# --------------------------------------------------------------------------- moteur
def _simulate(params: dict[str, Any], yaml_path: str,
              yaml_sig: str = "") -> tuple[dict[str, Any], dict[str, Any]]:
    """Run complet, séries dérivées et tableau d'affichage. Sans appel Streamlit.

    yaml_sig ne sert qu'à la clé du cache (contenu du YAML, voir _yaml_signature).
    """
    cfg = _apply(_base_config(yaml_path), params)
    engine_opts = dict(params.get("engine_opts") or {})
    eco_opts = dict(params.get("eco_opts") or {})
    res = run_from_config(cfg, **engine_opts)
    eco = compute_economics(res, cfg, **eco_opts)
    bio = cfg.bio

    t = np.asarray(res.t, dtype=float)
    y = np.asarray(res.y, dtype=float)
    states = {S(i).name: y[:, i].copy() for i in range(S.N_STATES)}
    tss = np.array([tss_gMS_m3(row, bio.conv_COD_VSS, bio.conv_COD_MS, bio.xmin_on)
                    for row in y], dtype=float)
    sal = y[:, int(S.SAL)] * 1e-3
    temp = y[:, int(S.TEMP)]
    pka = np.array([pka_nh4(tc, s) for tc, s in zip(temp, sal)])
    uia = states["TAN"] / (1.0 + 10.0 ** (pka - res.ph))
    pka_s = np.array([pka_h2s(tc, s) for tc, s in zip(temp, sal)])
    h2s_free = states["H2S"] / (1.0 + 10.0 ** (res.ph - pka_s))
    o2sat = np.array([o2_sat_bk(tc, s, bio.P_atm_kPa) for tc, s in zip(temp, sal)])
    co2sat = np.array([co2_sat_weiss(tc, s, bio.P_atm_kPa, bio.co2_ppm)
                       for tc, s in zip(temp, sal)])
    co2free = np.array([
        speciate_newton(a, d, tc, s, po4_gP_m3=p, borate=True).co2_free_gC_m3
        for a, d, tc, s, p in zip(states["ALK"], states["DIC"], temp, sal, states["PO4"])
    ])
    # Azote qui nourrit ou pollue : sans le diazote dissous (N2), un gaz inerte venu de l'air.
    tn = states["TAN"] + states["NO2"] + states["NO3"] + states["UREA"]
    conv_org = bio.conv_COD_VSS if bio.xmin_on else bio.conv_COD_MS
    xsed_ms_m2 = (conv_org * states["XSED"] + states["XSED_MIN"]) * y[:, int(S.DEPTH)]

    w = np.asarray(res.w_mean_ts, dtype=float) if res.w_mean_ts is not None else None
    n = np.asarray(res.n_ts, dtype=float) if res.n_ts is not None else None
    feed_cum = np.asarray(res.feed_ts, dtype=float) / 1000.0 if res.feed_ts is not None else None
    ration_cum = (np.asarray(res.ration_ts, dtype=float) / 1000.0
                  if res.ration_ts is not None else None)      # aliment distribué, perdu compris
    biomass = fcr = fcr_dist = feed_rate = density = survival = None
    if w is not None and n is not None and feed_cum is not None:
        biomass = n * w / 1000.0
        gain = biomass - biomass[0]
        fcr = np.full_like(gain, np.nan)
        np.divide(feed_cum, gain, out=fcr, where=gain > 1e-6)
        if ration_cum is not None:
            fcr_dist = np.full_like(gain, np.nan)
            np.divide(ration_cum, gain, out=fcr_dist, where=gain > 1e-6)
        dt = np.diff(t, prepend=t[0] - (t[1] - t[0] if len(t) > 1 else 1.0))
        feed_rate = np.diff(feed_cum, prepend=feed_cum[0]) / np.maximum(dt, 1e-9)
        density = biomass / max(1e-9, cfg.volume_m3)
        survival = 100.0 * n / max(1e-9, n[0])

    frame = pd.DataFrame({
        "t": t, "ph": np.asarray(res.ph, dtype=float),
        "temp": temp, "o2": states["O2"], "o2sat": o2sat,
        "tan": states["TAN"], "no2": states["NO2"],
        "no3": states["NO3"], "nh3": uia, "tn": tn,
        "alk": states["ALK"], "dic": states["DIC"],
        # Alcalinité titrée (comparable au terrain) : ALK modèle - P total
        "alk_titree": states["ALK"] - states["PO4"] / MOLAR_MASS_P,
        "alk_caco3": 50.04 * (states["ALK"] - states["PO4"] / MOLAR_MASS_P),
        "co2": co2free, "co2sat": co2sat, "po4": states["PO4"],
        "sal": sal, "cl": states["CL"], "tss": tss,
        "h2s_free": h2s_free, "xsed_ms_m2": xsed_ms_m2,
    })
    frame["o2pct"] = 100.0 * frame["o2"] / np.maximum(1e-9, o2sat)
    for key in ("XH", "XS", "XALG", "XEPS", "XI"):
        frame[key.lower()] = states[key]
    frame["xmin"] = states["XMIN"]
    frame["h2s"] = states["H2S"]
    frame["so4"] = states["SO4"]
    frame["xsed"] = states["XSED"]
    frame["xsedmin"] = states["XSED_MIN"]
    prob = (np.asarray(res.probiotic_ts, dtype=float)
            if getattr(res, "probiotic_ts", None) is not None else np.full(len(t), np.nan))
    frame["probiotic"] = prob
    for key, arr in (("w", w), ("biomass", biomass), ("n", n), ("density", density),
                     ("feed", feed_cum), ("fcr", fcr), ("feed_rate", feed_rate),
                     ("ration", ration_cum), ("fcr_dist", fcr_dist),
                     ("surv", survival)):
        if arr is not None:
            frame[key] = arr

    data = {
        "t": t, "frame": frame, "ph": frame["ph"], "w": w, "n": n,
        "biomass": biomass, "feed_kg": feed_cum, "fcr": fcr, "feed_rate": feed_rate,
        "ration_kg": ration_cum, "fcr_dist": fcr_dist,
        "density": density, "tss": tss, "uia": uia, "h2s_free": h2s_free,
        "xsed_ms_m2": xsed_ms_m2, "o2sat": o2sat, "co2sat": co2sat,
        "co2free": co2free, "tn": tn, "states": states,
        "stats": dict(res.fish_stats), "eco": eco, "inputs": dict(res.inputs_used),
        "diag": None if res.diagnostic is None else {
            "dominant": res.diagnostic.dominant_limit,
            "shares": dict(res.diagnostic.limit_shares_pct),
            "min_o2": res.diagnostic.min_o2_mg_L,
            "max_uia": res.diagnostic.max_uia_mgN_L,
            "max_no2": res.diagnostic.max_no2_mgN_L,
            "max_h2s": res.diagnostic.max_h2s_mgS_L,
            "max_h2s_free": res.diagnostic.max_h2s_free_mgS_L,
            "recs": list(res.diagnostic.recommendations),
        },
        "drift": dict(res.drift_max), "closure": dict(res.closure_residual),
        "clipped_fish_flux": dict(res.clipped_fish_flux),
        "solver": dict(res.solver_stats),
        "gas": {} if res.gas_flux is None else {k: np.asarray(v, dtype=float)
                                                for k, v in res.gas_flux.items()},
        "actions": [dict(a) for a in res.action_log],
        "pilot": ({} if res.pilot_ts is None else
                  {k: np.asarray(v, dtype=float) for k, v in res.pilot_ts.items()}),
        "probiotic": prob,
        "outages": [(float(s), float(min(e, cfg.duration_d)), float(m)) for s, e, m in cfg.outages
                    if s < cfg.duration_d],
        "meta": {"elapsed_s": float(res.elapsed_s), "purges": int(res.n_purges),
                 "exchanges": int(res.n_exchanges), "drains": int(res.n_drains),
                 "nan": int(res.nan_count), "n_ts": int(len(t)),
                 "duration_d": float(cfg.duration_d),
                 "monnaie": str(params.get("monnaie") or ""),
                 "tranches": [(f.name, float(f.w_max_g)) for f in cfg.fish.feeds]},
        "warnings": list(cfg.warnings),
    }
    return data, _plain(cfg)


def _signature_code() -> str:
    """Empreinte du code du modèle. Le cache de Streamlit ne regarde que le code de la
    fonction mise en cache, pas celui du moteur qu'elle appelle : sans cette empreinte, un
    résultat calculé avant une mise à jour du moteur resterait servi après."""
    h = hashlib.sha256()
    for f in sorted(Path(__file__).parent.glob("*.py")):
        if f.name not in ("dashboard_advanced.py", "api.py", "app.py"):
            h.update(f.name.encode())
            h.update(f.read_bytes())
    # Ce fichier n'entre pas en entier (modifier une page ne doit pas vider le cache), mais
    # _simulate et ses aides calculent les séries dérivées (MES, boue, H2S, alcalinité…) :
    # leur code fait partie du modèle servi depuis le cache.
    for fn in (_simulate, _apply, _base_config, _plain, _clamp):
        h.update(inspect.getsource(fn).encode())
    return h.hexdigest()[:16]


CODE_SIGNATURE = _signature_code()


def _simulate_versionne(params: dict[str, Any], yaml_path: str, yaml_sig: str = "",
                        code_sig: str = "") -> tuple[dict[str, Any], dict[str, Any]]:
    """_simulate, avec l'empreinte du code dans la clé du cache."""
    return _simulate(params, yaml_path, yaml_sig)


_cache_simulation = st.cache_data(
    show_spinner="Simulation en cours…", max_entries=40, persist="disk"
)(_simulate_versionne)


def _cached_simulate(params: dict[str, Any], yaml_path: str,
                     yaml_sig: str = "") -> tuple[dict[str, Any], dict[str, Any]]:
    return _cache_simulation(params, yaml_path, yaml_sig, CODE_SIGNATURE)


_cached_simulate.clear = _cache_simulation.clear  # type: ignore[attr-defined]


def _bilans(d: dict[str, Any], cfgp: dict[str, Any]) -> dict[str, float | None]:
    """Bilans matière et intrants exacts du cycle (kg, kWh)."""
    s, ins = d["stats"], d["inputs"]
    vol = float(cfgp.get("volume_m3") or 0.0)
    gain = None
    if d["biomass"] is not None and len(d["biomass"]):
        gain = float(d["biomass"][-1] - d["biomass"][0])
    bio = cfgp.get("bio") or {}
    conv = (bio.get("conv_COD_VSS", 1.0 / 1.42) if bio.get("xmin_on", True)
            else bio.get("conv_COD_MS", 0.873))
    st_ = d["states"]

    def org(i: int) -> float:
        return conv * sum(float(st_[s.name][i]) for s in PARTICULATE_COD)

    floc_net = (org(-1) - org(0)) * vol / 1000.0
    purged = float(ins.get("purged_ms_kg", 0.0))
    purged_m3 = float(ins.get("purged_water_m3", 0.0))
    n_purges = sum(1 for a in d.get("actions") or () if a.get("kind") == "purge")
    drained = float(ins.get("drained_ms_kg", 0.0))
    drained_m3 = sum(float(a.get("amount_m3") or 0.0) for a in d.get("actions") or ()
                     if a.get("kind") == "sludge_drain")
    grazed = s.get("grazed_ms_kg")
    de_p, de_f = s.get("de_pellet_mj"), s.get("de_floc_mj")
    share = None
    if de_p is not None and de_f is not None and (de_p + de_f) > 1e-9:
        share = de_f / (de_p + de_f)
    return {
        "Aliment distribué (kg)": s.get("feed_nominal_kg"),
        "Aliment ingéré (kg)": s.get("feed_kg"),
        # Le floc qui sédimente puis part au curage a aussi été produit : sans lui, le floc
        # produit pouvait sortir plus petit que le floc brouté.
        "Floc produit (kg MS, approx.)": (None if grazed is None
                                          else grazed + floc_net + purged + drained),
        "Floc ingéré (kg MS)": grazed,
        "Floc purgé (kg MS)": purged,
        "Boues curées (kg MS)": drained,
        "Variation du stock de floc (kg MS)": floc_net,
        "Croissance attribuée au floc (kg)": (None if gain is None or share is None
                                             else gain * share),
        "Part du floc dans l'énergie digestible (%)": (None if share is None
                                                       else 100.0 * share),
        "Source carbonée — produit (kg)": ins.get("carbon_product_g", 0.0) / 1000.0,
        "Source carbonée — COD (kg)": ins.get("smel_g", 0.0) / 1000.0,
        "Bicarbonate ajouté (kg)": (d.get("eco") or {}).get("inputs", {}).get("alk_kg"),
        "Sel NaCl ajouté (kg)": ins.get("salt_added_kg", 0.0),
        "Énergie d'aération (kWh)": ins.get("kwh_aer"),
        "Eau purgée, remplacée par de l'eau claire (m³)": purged_m3,
        "Purges (nombre)": float(n_purges),
        "Eau renouvelée (m³)": ins.get("exchanged_water_m3", 0.0),
        "Eau sortie avec les boues curées (m³)": drained_m3,
        "Eau claire ajoutée au total (m³)": ins.get("water_m3"),
    }


# --------------------------------------------------------------------------- rendu
def _fmt(v: Any, unit: str = "", digits: int = 1) -> str:
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return "—"
    if not np.isfinite(fv):
        return "—"
    return f"{fv:,.{digits}f}{unit}".replace(",", " ")


# Couleurs des séries (ordre fixe, palette vérifiée pour le daltonisme).
COULEURS = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2",
            "#ec4647")
# Au-delà de ce nombre de barres, plus de chiffres au-dessus : la couleur suit la quantité.
BARRES_MAX_ETIQUETTES = 15
NOMS_TOUS_ECRITS_MAX = 6       # barres verticales : au-delà, ECharts choisit les noms affichés
# Échelle de chaleur (faible → élevé), lisible sur fond clair et sombre.
CHALEUR = ("#2c7bb6", "#00a6ca", "#00ccbc", "#90eb9d", "#ffff8c", "#f9d057", "#f29e2e",
           "#e76818", "#d7191c")
# Graphiques fixes : pas d'animation à l'ouverture ni à la mise à jour.
ANIMATION: dict[str, Any] = {"animation": False}


def _couleurs(series: Sequence[tuple[str, str]]) -> list[str]:
    """Une seule courbe : couleur fixée par la grandeur (l'O₂ garde la sienne d'un graphique
    à l'autre) ; plusieurs : ordre fixe de la palette."""
    if len(series) == 1:
        cle = series[0][1]
        i = int(hashlib.sha256(cle.encode("utf-8")).hexdigest(), 16) % len(COULEURS)
        return [COULEURS[i], *COULEURS[:i], *COULEURS[i + 1:]]
    return list(COULEURS)


def _degrade(couleur: str, haut: float = 0.35) -> dict[str, Any]:
    """Remplissage sous la courbe : la couleur de la série qui s'efface vers le bas."""
    r, g, b = (int(couleur[i:i + 2], 16) for i in (1, 3, 5))
    return {"type": "linear", "x": 0, "y": 0, "x2": 0, "y2": 1,
            "colorStops": [{"offset": 0, "color": f"rgba({r},{g},{b},{haut})"},
                           {"offset": 1, "color": f"rgba({r},{g},{b},0.02)"}]}


def _line(df: pd.DataFrame, series: Sequence[tuple[str, str]], *, ylabel: str,
          ylabel2: str = "", axis2: Sequence[str] = (), area: bool = False,
          stack: bool = False, log: bool = False, thresholds: Sequence[tuple[float, str]] = (),
          bands: Sequence[tuple[float, float, str]] = (),
          windows: Sequence[tuple[float, float, str]] = (), zoom: bool = True,
          fmt: str = "%,.2f") -> dict[str, Any]:
    traces: list[dict[str, Any]] = []
    palette = _couleurs(series)
    for k, (label, col) in enumerate(series):
        trace: dict[str, Any] = {
            "name": label, "type": "line", "showSymbol": False, "connectNulls": True,
            "encode": {"x": "t", "y": col},
            "lineStyle": {"width": 2.0 if len(series) == 1 else 1.5},
        }
        if stack:
            trace["areaStyle"] = {"opacity": 0.6}
        elif area or len(series) == 1:
            trace["areaStyle"] = {"color": _degrade(palette[k % len(palette)],
                                                    0.35 if area else 0.18)}
        if stack:
            trace["stack"] = "total"
        if label in axis2:
            trace["yAxisIndex"] = 1
        traces.append(trace)

    if thresholds:
        traces[0]["markLine"] = {
            "symbol": "none", "silent": True,
            "lineStyle": {"type": "dashed", "width": 1, "color": "#DC2626"},
            "data": [{"yAxis": value,
                      "label": {"formatter": text, "position": "insideEndTop", "fontSize": 11}}
                     for value, text in thresholds],
        }
    areas = [[{"yAxis": y0, "itemStyle": {"color": "rgba(21,128,61,0.10)"},
               "label": {"formatter": text, "position": "insideTopLeft", "fontSize": 11}},
              {"yAxis": y1}] for y0, y1, text in bands]
    areas += [[{"xAxis": x0, "itemStyle": {"color": "rgba(100,116,139,0.18)"},
                "label": {"formatter": text, "position": "insideTop", "fontSize": 11}},
               {"xAxis": x1}] for x0, x1, text in windows]
    if areas:
        traces[0]["markArea"] = {"silent": True, "data": areas}

    yaxis: list[dict[str, Any]] = [{"type": "log" if log else "value", "name": ylabel,
                                    "nameLocation": "end", "nameGap": 10, "scale": True}]
    if axis2:
        yaxis.append({"type": "value", "name": ylabel2, "nameLocation": "end",
                      "nameGap": 10, "scale": True, "splitLine": {"show": False}})
    spec: dict[str, Any] = {
        **ANIMATION,
        "color": palette,
        "dataset": {"source": df},
        "tooltip": {"trigger": "axis", "valueFormatter": fmt,
                    "axisPointer": {"type": "line"}},
        "legend": {"top": 0, "type": "scroll", "itemWidth": 14, "itemHeight": 8},
        "grid": {"left": 12, "right": 18, "top": 36,
                 "bottom": 52 if zoom else 28, "containLabel": True},
        "xAxis": {"type": "value", "name": "jours", "nameLocation": "end", "min": 0},
        "yAxis": yaxis if axis2 else yaxis[0],
        "series": traces,
    }
    if zoom:
        spec["dataZoom"] = [{"type": "inside"},
                            {"type": "slider", "height": 16, "bottom": 6,
                             "borderColor": "transparent"}]
    return spec


def _bars(df: pd.DataFrame, cat: str, val: str, *, horizontal: bool = False,
          log: bool = False, fmt: str = "%,.2f") -> dict[str, Any]:
    category = {"type": "category", "data": df[cat].tolist(), "inverse": True,
                "axisLabel": {"width": 190, "overflow": "truncate"}}
    if not horizontal and 0 < len(df) <= NOMS_TOUS_ECRITS_MAX:
        # Un nom sous chaque barre, sur plusieurs lignes : sinon ECharts cache ceux qui se
        # toucheraient. 300 px partagés : assez étroit pour un téléphone.
        category["axisLabel"] = {"interval": 0, "fontSize": 11, "width": 300 // len(df),
                                 "overflow": "break"}
    # Les barres partent de 0 : sinon leurs longueurs exagèrent les écarts.
    value = {"type": "log" if log else "value", "scale": False}
    axis = {"xAxis": value, "yAxis": category} if horizontal else \
           {"xAxis": {**category, "inverse": False}, "yAxis": value}
    serie: dict[str, Any] = {
        "type": "bar", "encode": {"x": val, "y": cat} if horizontal else {"x": cat, "y": val},
        "itemStyle": {"borderRadius": [0, 4, 4, 0] if horizontal else [4, 4, 0, 0]},
    }
    option: dict[str, Any] = {
        **ANIMATION,
        "color": list(COULEURS),
        "dataset": {"source": df},
        "tooltip": {"trigger": "axis", "valueFormatter": fmt},
        "grid": {"left": 12, "right": 24, "top": 16, "bottom": 8, "containLabel": True},
        "series": [serie],
        **axis,
    }
    vals = pd.to_numeric(df[val], errors="coerce") if len(df) else pd.Series(dtype=float)
    if len(df) > BARRES_MAX_ETIQUETTES and vals.notna().any():
        # Beaucoup de barres : pas de chiffres au-dessus (illisibles) ; la couleur suit la
        # quantité, comme une carte de chaleur, avec l'échelle des couleurs à droite.
        bas, haut = float(vals.min()), float(vals.max())
        option["visualMap"] = {
            "type": "continuous", "min": bas, "max": haut if haut > bas else bas + 1,
            "dimension": val, "calculable": True, "orient": "vertical", "right": 0, "top": "middle",
            "itemHeight": 120, "text": ["élevé", "faible"], "textStyle": {"fontSize": 11},
            "inRange": {"color": list(CHALEUR)}, "seriesIndex": 0,
        }
        option["grid"] = {**option["grid"], "right": 70}
        serie["barCategoryGap"] = "15%"
    else:
        # Peu de barres : une couleur par barre (ordre fixe) et la valeur écrite au bout.
        serie["colorBy"] = "data"
        serie["label"] = {"show": True, "formatter": fmt, "fontSize": 11,
                          "position": "right" if horizontal else "top"}
    return option


def _panel(title: str, caption: str | None = None):
    box = st.container(border=True)
    with box:
        st.markdown(f"**{title}**")
        if caption:
            st.caption(caption)
    return box


def _chart(df: pd.DataFrame, series: Sequence[tuple[str, str]], title: str, *,
           caption: str | None = None, height: int = 300, alt: str | None = None,
           **kwargs: Any) -> None:
    with _panel(title, caption):
        st.echarts_chart(_line(df, series, **kwargs), height=height,
                         alt=alt or title)


def _bar_chart(df: pd.DataFrame, cat: str, val: str, title: str, *,
               caption: str | None = None, height: int = 300,
               alt: str | None = None, **kwargs: Any) -> None:
    with _panel(title, caption):
        st.echarts_chart(_bars(df, cat, val, **kwargs), height=height,
                         alt=alt or title)


def _spark(arr: Any, points: int = 90) -> Any:
    a = np.asarray(arr, dtype=float)
    a = a[np.isfinite(a)]
    if a.size == 0:
        return None
    if a.size <= points:
        return a
    return a[:: max(1, a.size // points)]


def _metric(label: str, value: str, *, help: str | None = None, spark: Any = None) -> None:
    st.metric(label, value, help=help, border=True,
              chart_data=spark, chart_type="line")


# --------------------------------------------------------------------------- contrôles
DEFAULT_SCENARIO = "Défaut"


def _is_default_name(name: str) -> bool:
    try:
        return _slug(name).casefold() in {"défaut", "defaut", "default"}
    except ValueError:
        return False


def _widget_defaults(base: ScenarioConfig, saved: dict[str, Any] | None) -> dict[str, Any]:
    """Valeurs initiales de chaque curseur (mêmes types que ce que renvoient les widgets)."""
    eng = (saved or {}).get("engine_opts") or {}
    eco_o = (saved or {}).get("eco_opts") or {}
    dur_choices = [10, 30, 60, 90, 120, 150, 180]
    src_list = list(CARBON_SOURCES)
    drain_cod_only = (base.sludge_target_gCOD_m2 is not None
                      and base.sludge_target_ms_gMS_m2 is None)
    return {
        "duration": min(dur_choices, key=lambda x: abs(x - base.duration_d)),
        "n_fish": _clamp(base.n_fish, 100.0, 20000.0),
        "w0": _clamp(base.w0_g, 1.0, 200.0),
        "volume": _clamp(base.volume_m3, 1.0, 2000.0),
        "depth": _clamp(base.depth_m, 0.3, 4.0),
        "t_c": _clamp(base.t_c, 23.0, 32.0),
        "temp_amp": _clamp(eng.get("temp_amp_c") or 0.0, 0.0, 6.0),
        "ration": round(_clamp(base.pilot.feed_frac_base if base.pilot.enabled
                               else base.fish.feed_frac, 0.75, 1.00), 2),
        "do": _clamp(base.pilot.target_do, 3.0, 7.0),
        "purge_on": base.purge_tss_cible is not None,
        "tss": int(_clamp(base.purge_tss_cible or base.pilot.tss_cible, 250.0, 650.0) // 10 * 10),
        "c_conc": _clamp(base.purge_c_conc, 1.0, 20.0),
        "interval": _clamp(base.purge_interval_d, 1.0, 7.0),
        "carbon": base.bio.carbon_source if base.bio.carbon_source in src_list else src_list[0],
        "ratio_cn": _clamp(base.bio.carbon_ratio, 8.0, 25.0),
        "carbon_mode": (eng.get("carbon_mode") or base.carbon_mode)
        if (eng.get("carbon_mode") or base.carbon_mode) in MODES_CARBONE else "continu",
        "carbon_heure": int(_clamp(float(eng.get("carbon_heure_h", base.carbon_heure_h)), 0.0, 23.0)),
        "carbon_seuil": _clamp(float(eng.get("carbon_tan_seuil", base.carbon_tan_seuil)), 0.5, 5.0),
        "kla": _clamp(base.bio.k_La_20, 1.0, 15.0),
        "sae": _clamp(base.eco.sae_kgO2_kWh, 0.5, 4.0),
        "alpha": _clamp(base.bio.alpha_aer, 0.3, 1.0),
        "alpha_tss": _clamp(base.bio.alpha_tss_k, 0.0, 5e-4),
        "cp_scale": _clamp(base.fish.cp_scale, 0.85, 1.15),
        "floc_cap": int(round(100.0 * _clamp(base.fish.f_floc_diet_max, 0.0, 1.0))),
        "floc_prot": int(round(100.0 * _clamp(base.fish.prot_floc_max, 0.0, 1.0))),
        "ration_ft": bool(base.fish.ration_ft_on),
        "ration_app": bool(base.fish.ration_appetit_on),
        "ne_on": bool(base.fish.ne_on),
        "ed_inc": (0.0 if base.fish.ed_inc_const <= 0.0
                   else round(_clamp(base.fish.ed_inc_const, 6.0, 6.8), 1)),
        "f_price": float(base.eco.fish_per_kg),
        "fee_price": float(base.eco.feed_per_kg),
        "kwh_price": float(base.eco.kwh),
        "water_price": float(base.eco.water_per_m3),
        "molasses_price": float(base.eco.molasses_per_kg),
        "wheat_flour_price": float(base.eco.wheat_flour_per_kg),
        "wheat_bran_price": float(base.eco.wheat_bran_per_kg),
        "rice_bran_price": float(base.eco.rice_bran_per_kg),
        "alk_price": float(base.eco.alk_per_kg),
        "salt_price": float(base.eco.salt_per_kg),
        "phos_price": float(base.eco.phosphorus_per_kg),
        "prob_price": float(base.eco.probiotic_per_kg),
        "prob_g_m3": float(base.eco.probiotic_g_m3),
        "prob_int_j": float(base.eco.probiotic_interval_j),
        "fing_price": _clamp(eco_o.get("fingerling_price") or 0.0, 0.0, 1000.0),
        "fixed_day": _clamp(eco_o.get("fixed_cost_per_d") or 0.0, 0.0, 1.0e7),
        "exch_on": base.exchange_no3_cible is not None,
        "exch_no3": int(_clamp(base.exchange_no3_cible or 150, 50, 250)),
        "exch_int": _clamp(base.exchange_interval_d, 1.0, 14.0),
        "salt_on": eng.get("salt_no2_cible_ratio") is not None,
        "salt_ratio": _clamp(eng.get("salt_no2_cible_ratio") or 8.0, 4.0, 12.0),
        "po4_on": eng.get("po4_min_cible") is not None,
        "po4_min": _clamp(eng.get("po4_min_cible") or 0.05, 0.02, 0.20),
        "alk_on": eng.get("alk_min_cible") is not None,
        "alk_min": _clamp(eng.get("alk_min_cible") or 100.0, 40.0, 200.0),
        "drain_on": (base.sludge_target_gCOD_m2 is not None
                     or base.sludge_target_ms_gMS_m2 is not None),
        "drain_mode": DRAIN_MODES[1] if drain_cod_only else DRAIN_MODES[0],
        "drain_load_ms": None if drain_cod_only
        else int(_clamp(base.sludge_target_ms_gMS_m2 or 200, 50, 400)),
        "drain_load_cod": int(_clamp(base.sludge_target_gCOD_m2 or 60, 20, 150))
        if drain_cod_only else None,
        "drain_load_ms_def": int(_clamp(base.sludge_target_ms_gMS_m2 or 200, 50, 400)),
        "drain_load_cod_def": int(_clamp(base.sludge_target_gCOD_m2 or 60, 20, 150)),
        "drain_int": _clamp(base.sludge_interval_d, 1.0, 14.0),
        "outages": pd.DataFrame(list(base.outages),
                                columns=["debut_j", "fin_j", "aer_mult"], dtype=float),
        # Probiotique entretenu : niveau au-dessus du fond, gardé tout le cycle.
        "probiotic": (base.bio.probiotic_interval_d > 0.0
                      or base.bio.probiotic_cfu_ml > base.bio.probiotic_ref_cfu),
        "prob_prot": int(round(100.0 * base.fish.probiotic_uia_protection)),
        "prob_dig": int(round(100.0 * base.fish.probiotic_adc_gain)),
        "prob_stress": int(round(100.0 * base.fish.probiotic_stress_protection)),
        "precision": next((k for k, v in PRECISIONS.items()
                           if v[0] == eng.get("solver_rtol")), "Standard"),
        "dt_max": int(base.dt_max_min) if base.dt_max_min in (5, 15, 30) else 15,
        "record": int(base.record_min) if base.record_min in (30, 60, 120) else 60,
        "pilot_on": bool(base.pilot.enabled),
        "ff_min": _clamp(base.pilot.feed_frac_min, 0.40, 0.80),
        "hypoxia": _clamp(base.pilot.o2_hypoxia, 1.5, 5.0),
        "uia_alert": _clamp(base.pilot.uia_alert, 0.02, 0.30),
        "fcr_max": _clamp(base.pilot.fcr_target_max, 1.10, 1.60),
        "eau": (saved or {}).get("eau") or None,         # analyse de l'eau claire
    }


def _alerte_ration(v: dict[str, Any]) -> str:
    """Texte si le pilote remonte la ration demandée à la ration plancher ; sinon ""."""
    if not v["pilot_on"] or v["ration"] >= v["ff_min"]:
        return ""
    return (f"Ration {v['ration']:.2f} : le pilote la remonte à {v['ff_min']:.2f} "
            "(« Ration plancher », section Expert). Pour donner moins, baissez aussi ce plancher."
            ).replace("0.", "0,").replace("1.00", "1,00")


def _pannes_a_corriger(pannes: pd.DataFrame) -> list[str]:
    """Lignes de pannes que le calcul ne peut pas prendre : incomplètes, ou finies avant de
    commencer. Une ligne entièrement vide ne compte pas."""
    out = []
    for i, r in enumerate(pannes.itertuples(), start=1):
        vides = [pd.isna(r.debut_j), pd.isna(r.fin_j)]
        if all(vides) and (pd.isna(r.aer_mult) or float(r.aer_mult) == 0.0):
            continue
        if any(vides):
            out.append(f"panne {i} : début et fin à remplir")
        elif float(r.fin_j) <= max(0.0, float(r.debut_j)):
            out.append(f"panne {i} : la fin doit venir après le début")
    return out


def _alerte_pannes(v: dict[str, Any]) -> str:
    """Texte si une panne commence après la fin du cycle : elle n'aura pas lieu."""
    tard = [f"jour {float(x):g}".replace(".", ",") for x in v["outages"]["debut_j"].dropna()
            if float(x) >= float(v["duration"])]
    if not tard:
        return ""
    return (f"Panne prévue après la fin du cycle ({', '.join(tard)}, cycle de "
            f"{v['duration']} j) : elle n'aura pas lieu.")


def _build_params(v: dict[str, Any], yaml_path: str, base: ScenarioConfig) -> dict[str, Any]:
    """Paramètres de simulation (format enregistré) : valeurs des curseurs, et valeurs exactes du
    scénario enregistré que les curseurs arrondissent ou ne montrent pas (calage, optimum)."""
    params = _params_curseurs(v, yaml_path, base)
    for chemin, x in _valeurs_exactes(v, yaml_path, base).items():
        noeud = params
        *parents, feuille = chemin.split(".")
        for k in parents:
            noeud = noeud.setdefault(k, {})
        noeud[feuille] = x
    return params


# Champs racine sans valeur exacte à garder : réglages de calcul, et ceux de ``engine_opts``.
_RACINE_SANS_EXACT = frozenset({
    "duration_d", "dt_max_min", "record_min", "temp_amp_c", "carbon_mode", "carbon_heure_h",
    "carbon_tan_seuil", "salt_no2_cible_ratio", "po4_min_cible", "alk_min_cible"})


def _valeurs_exactes(v: dict[str, Any], yaml_path: str,
                     base: ScenarioConfig) -> dict[str, float]:
    """Nombres du scénario enregistré à garder tels quels : ``{"sections.fish.x": valeur}``.

    Un calage ou un optimum donne des valeurs hors des crans des curseurs (0,473 affiché 47 %) ou
    sans curseur (vitesses de nitrification). Elles sont gardées tant que le curseur n'a pas
    bougé. ``v["_choisis"]`` : curseurs réglés exprès, même si leur valeur est celle affichée."""
    origine = _base_config(yaml_path)

    def differe(a: Any, b: Any) -> bool:                   # nombre propre au scénario enregistré
        return (isinstance(a, (int, float)) and not isinstance(a, bool)
                and math.isfinite(a) and a != b)

    def plat(p: dict[str, Any]) -> dict[str, Any]:
        return {f"top.{k}": x for k, x in p["top"].items()} | {
            f"sections.{s}.{k}": x for s, d in p["sections"].items() for k, x in d.items()}

    groupes = [("top.", base, origine)] + [
        (f"sections.{s}.", getattr(base, s), getattr(origine, s))
        for s in ("bio", "env", "fish", "pilot", "eco")]
    propres = {prefixe + f.name: getattr(a, f.name)
               for prefixe, a, b in groupes for f in fields(a)
               if differe(getattr(a, f.name), getattr(b, f.name))
               and not (prefixe == "top." and f.name in _RACINE_SANS_EXACT)}
    if not propres:
        return {}
    lus = plat(_params_curseurs(v, yaml_path, base))
    initiaux = plat(_params_curseurs(_widget_defaults(base, None), yaml_path, base))
    bouges = {c for c, x in lus.items() if x != initiaux.get(c)}
    for cle in v.get("_choisis", ()):
        _, bas, haut, _ = cmp.VARIABLES_VARIANTE[cle]
        autre = plat(_params_curseurs({**v, cle: bas if v[cle] != bas else haut}, yaml_path, base))
        bouges |= {c for c, x in lus.items() if x != autre.get(c)}
    for couple in etudes.COUPLAGES.values():               # ration, O₂ et MES : écrits deux fois
        if bouges & set(couple):
            bouges |= set(couple)
    return {c: x for c, x in propres.items() if c not in bouges and x != lus.get(c)}


def _params_curseurs(v: dict[str, Any], yaml_path: str, base: ScenarioConfig) -> dict[str, Any]:
    """Traduit les valeurs des curseurs en paramètres, sans les valeurs exactes du scénario."""
    # Entretenu = l'effet est maintenu tout le cycle (niveau constant, pleine efficacité) ;
    # l'éleveur n'a ni dose ni calendrier à saisir.
    prob = {"probiotic_interval_d": 0.0,
            "probiotic_cfu_ml": float(base.bio.probiotic_full_cfu_ml if v["probiotic"]
                                      else base.bio.probiotic_ref_cfu)}
    drain_ms = v["drain_load_ms"] if v["drain_mode"] == DRAIN_MODES[0] else None
    drain_cod = v["drain_load_cod"] if v["drain_mode"] == DRAIN_MODES[1] else None
    return {
        "yaml": yaml_path,
        "top": {
            "duration_d": float(v["duration"]), "n_fish": float(v["n_fish"]),
            "w0_g": float(v["w0"]), "volume_m3": float(v["volume"]),
            "depth_m": float(v["depth"]), "t_c": float(v["t_c"]),
            "purge_tss_cible": float(v["tss"]) if v["purge_on"] else None,
            "purge_c_conc": float(v["c_conc"]), "purge_interval_d": float(v["interval"]),
            "exchange_no3_cible": float(v["exch_no3"]) if v["exch_on"] else None,
            "exchange_interval_d": float(v["exch_int"]),
            "sludge_target_gCOD_m2": float(drain_cod) if (v["drain_on"] and drain_cod is not None) else None,
            "sludge_target_ms_gMS_m2": float(drain_ms) if (v["drain_on"] and drain_ms is not None) else None,
            "sludge_interval_d": float(v["drain_int"]),
            "dt_max_min": float(v["dt_max"]),
            "record_min": float(max(v["record"], v["dt_max"])),
            "outages": tuple(
                (max(0.0, float(r.debut_j)), float(r.fin_j),
                 _clamp(float(r.aer_mult), 0.0, 1.0))
                for r in v["outages"].copy()
                .assign(aer_mult=lambda df: df["aer_mult"].fillna(0.0))
                .dropna(subset=["debut_j", "fin_j"]).itertuples()
                if float(r.fin_j) > max(0.0, float(r.debut_j))
            ),
        },
        "sections": {
            "bio": {"DO_cible": float(v["do"]), "k_La_20": float(v["kla"]),
                    "alpha_aer": float(v["alpha"]), "alpha_tss_k": float(v["alpha_tss"]),
                    "carbon_source": v["carbon"], "carbon_ratio": float(v["ratio_cn"]),
                    **prob},
            "fish": {"feed_frac": float(v["ration"]), "cp_scale": float(v["cp_scale"]),
                     "ne_on": bool(v["ne_on"]),
                     "ed_inc_const": float(v["ed_inc"]),
                     "ration_ft_on": bool(v["ration_ft"]),
                     "ration_appetit_on": bool(v["ration_app"]),
                     "f_floc_diet_max": float(v["floc_cap"]) / 100.0,
                     "prot_floc_max": float(v["floc_prot"]) / 100.0,
                     # Sans probiotique, le niveau reste au fond (efficacité 0) : sans effet.
                     "probiotic_uia_protection": float(v["prob_prot"]) / 100.0,
                     "probiotic_adc_gain": float(v["prob_dig"]) / 100.0,
                     "probiotic_stress_protection": float(v["prob_stress"]) / 100.0},
            "pilot": {"enabled": bool(v["pilot_on"]), "target_do": float(v["do"]),
                      "tss_cible": float(v["tss"]), "feed_frac_base": float(v["ration"]),
                      "feed_frac_min": float(v["ff_min"]), "o2_hypoxia": float(v["hypoxia"]),
                      "uia_alert": float(v["uia_alert"]), "fcr_target_max": float(v["fcr_max"])},
            "eco": {"fish_per_kg": float(v["f_price"]), "feed_per_kg": float(v["fee_price"]),
                    "kwh": float(v["kwh_price"]), "water_per_m3": float(v["water_price"]),
                    "molasses_per_kg": float(v["molasses_price"]),
                    "wheat_flour_per_kg": float(v["wheat_flour_price"]),
                    "wheat_bran_per_kg": float(v["wheat_bran_price"]),
                    "rice_bran_per_kg": float(v["rice_bran_price"]),
                    "alk_per_kg": float(v["alk_price"]), "salt_per_kg": float(v["salt_price"]),
                    "phosphorus_per_kg": float(v["phos_price"]),
                    "sae_kgO2_kWh": float(v["sae"]),
                    "probiotic_per_kg": float(v["prob_price"]),
                    "probiotic_g_m3": float(v["prob_g_m3"]),
                    "probiotic_interval_j": float(v["prob_int_j"])},
        },
        "engine_opts": {
            "solver_rtol": PRECISIONS[v["precision"]][0],
            "solver_atol": PRECISIONS[v["precision"]][1],
            "temp_amp_c": float(v["temp_amp"]),
            "carbon_mode": str(v["carbon_mode"]),
            "carbon_heure_h": float(v["carbon_heure"]),
            "carbon_tan_seuil": float(v["carbon_seuil"]),
            "salt_no2_cible_ratio": float(v["salt_ratio"]) if v["salt_on"] else None,
            "po4_min_cible": float(v["po4_min"]) if v["po4_on"] else None,
            "alk_min_cible": float(v["alk_min"]) if v["alk_on"] else None,
        },
        "eco_opts": {
            "fingerling_price": float(v["fing_price"]),
            "fixed_cost_per_d": float(v["fixed_day"]),
        },
        # Monnaie des prix ci-dessus (choix du compte) : affichée avec chaque montant.
        "monnaie": str(v.get("monnaie") or ""),
        **_params_aliments(v, base),
        **({"eau": eaux.nettoyer(v["eau"])} if v.get("eau") else {}),
    }


def _params_aliments(v: dict[str, Any], base: ScenarioConfig) -> dict[str, Any]:
    """Programme d'aliments à enregistrer avec les paramètres : seulement s'il diffère du
    calcul sans programme (ou s'il remplace celui du fichier du scénario)."""
    prog = v.get("programme")
    if prog is None or (aliments.est_defaut(prog) and not base.fish.feeds):
        return {}
    cat_al = v.get("catalogue") or {}
    utilises = {t["aliment"] for t in prog if t["aliment"] != aliments.DEFAUT}
    return {"aliments": {"programme": [dict(t) for t in prog],
                         "catalogue": {n: dict(cat_al[n]) for n in sorted(utilises) if n in cat_al}}}


# Réglages réservés aux rôles « chercheur » et « admin » (sections Système, Eau, Expert).
_CLES_EXPERTES = (
    "kla", "sae", "alpha", "alpha_tss", "cp_scale", "floc_cap", "floc_prot", "ration_ft", "ration_app", "ne_on", "ed_inc", "exch_on", "exch_no3",
    "exch_int", "salt_on", "salt_ratio", "alk_on", "alk_min", "po4_on", "po4_min", "drain_on", "drain_mode",
    "drain_load_ms", "drain_load_cod", "drain_int", "outages", "probiotic", "prob_prot", "prob_dig", "prob_stress", "prob_g_m3", "prob_int_j",
    "precision", "dt_max", "record", "pilot_on", "ff_min", "hypoxia", "uia_alert", "fcr_max",
)


# Prix des intrants : chaque compte saisit les siens (tous les rôles), gardés d'une simulation
# à l'autre. (clé du formulaire, libellé, unité, maximum, pas)
PRIX: tuple[tuple[str, str, str, float, float], ...] = (
    # Plafonds larges : ils doivent convenir au dinar algérien comme à l'euro (≈ 1 : 150).
    ("f_price", "Poisson vendu", "par kg", 10000.0, 0.05),
    ("fee_price", "Aliment", "par kg", 5000.0, 0.05),
    ("fing_price", "Alevin", "par poisson", 1000.0, 0.01),
    ("molasses_price", "Mélasse", "par kg", 2000.0, 0.01),
    ("wheat_flour_price", "Farine de blé", "par kg", 2000.0, 0.01),
    ("wheat_bran_price", "Son de blé", "par kg", 2000.0, 0.01),
    ("rice_bran_price", "Son de riz", "par kg", 2000.0, 0.01),
    ("alk_price", "Bicarbonate", "par kg", 2000.0, 0.01),
    ("salt_price", "Sel", "par kg", 2000.0, 0.01),
    ("phos_price", "Phosphore pur (P)", "par kg", 20000.0, 0.01),
    ("prob_price", "Probiotique", "par kg", 1.0e5, 0.01),
    ("kwh_price", "Électricité", "par kWh", 500.0, 0.01),
    ("water_price", "Eau", "par m³", 2000.0, 0.05),
    ("fixed_day", "Charges fixes et main-d'œuvre", "par jour", 1.0e7, 1.0),
)
CLES_PRIX = tuple(k for k, *_ in PRIX)


def _mes_prix(email: str) -> dict[str, float]:
    """Prix gardés pour ce compte, limités aux bornes du formulaire."""
    try:
        gardes = store.prix_de(email)
    except Exception:
        return {}
    return {k: _clamp(float(gardes[k]), 0.0, maxi) for k, _, _, maxi, _ in PRIX if k in gardes}


def _ma_monnaie(email: str) -> str:
    try:
        code = store.monnaie_de(email)
    except Exception:
        return ""
    return code if code in MONNAIES else ""


def _m(d: dict[str, Any], suffixe: str = "") -> str:
    """« 12 DZD » : monnaie d'un résultat, à mettre après un montant."""
    code = str(d.get("meta", {}).get("monnaie") or "")
    return f" {code}{suffixe}" if code in MONNAIES else ""


# Colonnes du tableau « Mes aliments » : clé, libellé, pourcentage ?
_COL_ALIMENTS = (("nom", "Nom", False), ("cp", "Protéine (%)", True),
                 ("fat", "Lipides (%)", True), ("ash", "Cendres (%)", True),
                 ("fiber", "Fibres (%)", True), ("moisture", "Humidité (%)", True),
                 ("P", "Phosphore (%)", True), ("DE", "Énergie digestible (MJ/kg)", False),
                 ("prix", "Prix (par kg)", False))


def _mes_aliments(email: str, prix_defaut: float) -> list[dict[str, Any]]:
    """Aliments du compte ; les exemples tant qu'il n'en a gardé aucun."""
    try:
        gardes = store.aliments_de(email)["aliments"]
    except Exception:
        gardes = []
    return gardes or aliments.exemples(prix_defaut)


def _catalogue_aliments(base: ScenarioConfig, email: str | None,
                        prix_defaut: float) -> dict[str, dict[str, Any]]:
    """Aliments utilisables avec un scénario : ceux du compte, puis ceux que le scénario garde
    et que le compte n'a pas."""
    miens = _mes_aliments(email, prix_defaut) if email else []
    noms = {a["nom"] for a in miens}
    return {a["nom"]: a for a in
            miens + [a for a in aliments.depuis_moteur(base.fish.feeds)[1] if a["nom"] not in noms]}


def _aliments_vers_tableau(liste: list[dict[str, Any]]) -> pd.DataFrame:
    lignes = []
    for a in liste:
        ligne = {}
        for cle, lib, pct in _COL_ALIMENTS:
            x = a.get(cle)
            ligne[lib] = (None if x is None else round(100.0 * float(x), 3)) if pct else x
        if a.get("DE") is None:                        # montrer l'énergie calculée, pas « None »
            ligne["Énergie digestible (MJ/kg)"] = _energie_calculee(a)
        lignes.append(ligne)
    return pd.DataFrame(lignes, columns=[lib for _, lib, _ in _COL_ALIMENTS])


def _energie_calculee(a: dict[str, Any]) -> float | None:
    try:
        return round(aliments.energie_digestible({**a, "DE": None}), 2)
    except (KeyError, TypeError, ValueError):
        return None


def _egal_2(x: float, y: float | None) -> bool:
    return y is not None and abs(float(x) - y) < 0.006


def _tableau_vers_aliments(df: pd.DataFrame) -> list[dict[str, Any]]:
    out = []
    for _, r in df.iterrows():
        if all(pd.isna(r.get(lib)) or r.get(lib) == "" for _, lib, _ in _COL_ALIMENTS):
            continue                                       # ligne vide ajoutée par erreur
        a: dict[str, Any] = {}
        for cle, lib, pct in _COL_ALIMENTS:
            x = r.get(lib)
            if cle == "nom":
                a[cle] = " ".join(str(x or "").split())
            elif x is None or pd.isna(x):
                a[cle] = None
            else:
                a[cle] = float(x) / 100.0 if pct else float(x)
        if a["DE"] is not None and _egal_2(a["DE"], _energie_calculee(a)):
            a["DE"] = None                                 # énergie laissée calculée
        a["exemple"] = aliments.est_exemple(a)
        out.append(a)
    return out


@st.dialog("Mes aliments", width="large")
def _dialogue_aliments(email: str, mes_aliments: list[dict[str, Any]]) -> None:
    st.caption("Vos aliments, avec la composition de l'étiquette du fournisseur et leur prix "
               "(par kg, dans votre monnaie). L'énergie digestible est calculée depuis la "
               "composition, sauf si vous mettez celle de l'étiquette. Ajoutez une ligne pour un nouvel aliment."
               + (" Les aliments par défaut (un par classe de poids FAO) ont une composition "
                  "type : remplacez-la par celle de votre étiquette." if any(a.get("exemple") for a in mes_aliments)
                  else ""))
    tab = st.data_editor(
        _aliments_vers_tableau(mes_aliments), num_rows="dynamic", hide_index=True,
        key=f"mes_aliments::{email}", width="stretch",
        column_config={**{lib: (st.column_config.TextColumn(lib, required=True, width="medium")
                                if cle == "nom" else
                                st.column_config.NumberColumn(lib, min_value=0.0, format="%.2f"))
                          for cle, lib, _ in _COL_ALIMENTS},
                       "Énergie digestible (MJ/kg)": st.column_config.NumberColumn(
                           "Énergie digestible (MJ/kg)", min_value=0.0, format="%.2f",
                           help="Calculée depuis la composition ; remplacez-la par celle de "
                                "l'étiquette si elle est donnée. Videz-la pour revenir au calcul.")})
    changes = aliments.compositions_changees(mes_aliments, _tableau_vers_aliments(tab))
    touches = _scenarios_avec_aliment(changes) if changes else []
    if touches:
        st.warning("Vous changez la composition de " + ", ".join(f"« {n} »" for n in changes)
                   + ". Ces scénarios l'utilisent et donneront d'autres chiffres à leur prochain "
                     "calcul : " + ", ".join(touches) + ". Pour un essai, ajoutez plutôt une "
                     "ligne avec un nouveau nom.", icon=":material/warning:")
    if st.button("Garder mes aliments", icon=":material/save:", type="primary"):
        nouveaux = _tableau_vers_aliments(tab)
        noms = [a["nom"] for a in nouveaux]
        erreurs = [e for a in nouveaux for e in aliments.controler(a)]
        erreurs += [f"« {n} » apparaît deux fois" for n in sorted(set(noms))
                    if noms.count(n) > 1]
        if not nouveaux:
            erreurs.append("gardez au moins un aliment")
        if erreurs:
            st.error("Aliments non gardés : " + " ; ".join(erreurs) + ".",
                     icon=":material/error:")
        else:
            store.enregistrer_aliments(email, aliments=nouveaux)
            st.session_state["_toast"] = f"{len(nouveaux)} aliment(s) gardé(s)"
            st.rerun()


_FIN = "fin du cycle"


def _mes_programmes(email: str) -> dict[str, list[dict[str, Any]]]:
    """Programmes d'aliments nommés du compte ; aucun si la base ne répond pas."""
    try:
        return store.programmes_de(email)
    except Exception:
        return {}


def _choisir_programme(cle: str, cle_choix: str, proposes: list[dict[str, Any]]) -> None:
    """Le programme choisi dans la liste devient celui du scénario affiché. Il n'est retenu pour
    le compte qu'au lancement d'un calcul."""
    p = next((p for p in proposes if p["nom"] == st.session_state.get(cle_choix)), None)
    if p is not None:
        st.session_state[cle] = [dict(t) for t in p["tranches"]]
        st.session_state[f"nom::{cle}"] = p["nom"]


def _liste_programmes(cle: str, programme: list[dict[str, Any]], proposes: list[dict[str, Any]],
                      noms: list[str]) -> str:
    """Liste « Programme » de la barre latérale ; rend le nom du programme en cours."""
    fautes = {p["nom"]: aliments.controler_programme(p["tranches"], noms) for p in proposes}
    actuel = aliments.nom_du_programme(programme, proposes, st.session_state.get(f"nom::{cle}"))
    options = [n for n, f in fautes.items() if not f or n == actuel]
    if actuel not in options:
        options.insert(0, actuel)
    cle_choix = f"choix::{cle}"
    st.session_state[cle_choix] = actuel
    st.selectbox("Programme", options, key=cle_choix, on_change=_choisir_programme,
                 args=(cle, cle_choix, proposes),
                 help="Aliments donnés selon le poids des poissons. « Modifier ou créer » permet "
                      "de garder vos propres programmes sous un nom.")
    for n, f in fautes.items():
        if f and n != actuel:
            st.caption(f"« {n} » n'est pas proposé : {' ; '.join(f)}.")
    return actuel


@st.dialog("Programme d'aliments", width="large")
def _dialogue_programme(email: str, cle: str, programme: list[dict[str, Any]],
                        noms: list[str], actuel: str) -> None:
    st.caption("Une ligne par tranche de poids moyen. Pour chacune, gardez l'aliment par défaut "
               "(protéine selon le poids, prix « Aliment » de Mes prix) ou choisissez un de vos "
               f"aliments. La dernière tranche (« {_FIN} ») va jusqu'à la vente.")
    ed = st.data_editor(
        pd.DataFrame([{"Jusqu'à (g)": _FIN if t["jusqu_a_g"] is None else f"{t['jusqu_a_g']:g}",
                       "Aliment": t["aliment"]}
                      for t in programme], columns=["Jusqu'à (g)", "Aliment"]),
        num_rows="dynamic", hide_index=True, width="stretch", key=f"ed::{cle}",
        column_config={
            "Jusqu'à (g)": st.column_config.TextColumn(
                "Jusqu'à (g)", default=_FIN,
                help=f"Poids moyen de fin de tranche, en grammes ; « {_FIN} » pour la dernière."),
            "Aliment": st.column_config.SelectboxColumn(
                "Aliment", options=[aliments.DEFAUT] + noms, required=True,
                default=aliments.DEFAUT, width="large")})
    miens = _mes_programmes(email)
    a_moi = actuel in miens
    nom = " ".join(st.text_input(
        "Nom du programme", actuel if a_moi else "", max_chars=aliments.NOM_PROGRAMME_MAX,
        placeholder="ex. Mon fournisseur 32 %",
        help="Nécessaire seulement pour garder ce programme dans votre liste. Un autre nom crée "
             "une copie.").split())
    pris = next((n for n in miens if n.casefold() == nom.casefold() and n != actuel), None)
    remplacer = st.checkbox(f"Remplacer « {pris} », qui existe déjà", False) if pris else True
    c1, c2 = st.columns(2)
    garder = c1.button("Garder ce programme", icon=":material/save:", type="primary",
                       width="stretch", help="L'ajoute à votre liste et l'utilise tout de suite")
    utiliser = c2.button("Utiliser ces tranches", icon=":material/check:", width="stretch",
                         help="Pour ce scénario, sans l'ajouter à votre liste")
    if garder or utiliser:
        nouveau, erreurs = [], []
        for _, r in ed.iterrows():
            brut = "" if pd.isna(r["Jusqu'à (g)"]) else str(r["Jusqu'à (g)"]).strip()
            try:
                poids = None if brut in ("", _FIN) else float(brut.replace(",", "."))
            except ValueError:
                erreurs.append(f"poids « {brut} » illisible (un nombre de grammes, ou « {_FIN} »)")
                continue
            nouveau.append({"jusqu_a_g": poids, "aliment": aliments.DEFAUT
                            if pd.isna(r["Aliment"]) else str(r["Aliment"])})
        erreurs += aliments.controler_programme(nouveau, noms)
        if garder:
            erreurs += aliments.controler_nom_programme(nom)
            if not remplacer:
                erreurs.append(f"« {pris} » existe déjà : changez le nom ou cochez « Remplacer »")
        if erreurs:
            st.error("À corriger : " + " ; ".join(erreurs) + ".", icon=":material/error:")
        else:
            try:
                if garder:
                    store.enregistrer_programme(email, nom, nouveau)
                    st.session_state["_toast"] = f"Programme « {nom} » gardé"
                store.enregistrer_aliments(email, programme=nouveau)
            except Exception as exc:
                if garder:                       # rien n'est gardé : la fenêtre reste ouverte
                    st.session_state.pop("_toast", None)
                    st.error(f"Programme non gardé : {exc}", icon=":material/error:")
                    return
                st.toast(f"Programme non gardé : {exc}", icon=":material/warning:")
            st.session_state[cle] = nouveau
            st.session_state[f"nom::{cle}"] = nom if garder else actuel
            st.rerun()
    if a_moi:
        st.divider()
        st.caption(f"Supprimer « {actuel} » l'enlève de votre liste. Les scénarios déjà enregistrés "
                   "gardent leurs tranches.")
        if st.button(f"Supprimer « {actuel} »", icon=":material/delete:"):
            try:
                store.supprimer_programme(email, actuel)
            except Exception as exc:
                st.error(f"Programme non supprimé : {exc}", icon=":material/error:")
            else:
                st.session_state["_toast"] = f"Programme « {actuel} » supprimé"
                st.rerun()


def _mes_eaux(email: str) -> dict[str, dict[str, Any]]:
    """Analyses d'eau claire du compte ; aucune si la base ne répond pas."""
    try:
        return store.eaux_de(email)
    except Exception:
        return {}


def _choisir_eau(cle: str, cle_choix: str, proposees: dict[str, dict[str, Any] | None]) -> None:
    """L'eau choisie dans la liste devient celle du scénario affiché (None : non analysée)."""
    nom = st.session_state.get(cle_choix)
    if nom in proposees:
        st.session_state[cle] = proposees[nom]


def _bloc_eau(email: str, cle: str, eau: dict[str, Any] | None, yaml_path: str) -> None:
    """« Mon eau » de la barre latérale : liste des analyses, valeurs, bouton de saisie."""
    miennes = _mes_eaux(email)
    proposees = eaux.proposees(miennes, eau)
    cle_choix = f"choix::{cle}"
    st.session_state[cle_choix] = eaux.nom_affiche(miennes, eau)
    st.selectbox("Eau claire", list(proposees), key=cle_choix, on_change=_choisir_eau,
                 args=(cle, cle_choix, proposees),
                 help="L'eau du puits, du forage ou du réseau. Elle remplit le bassin, puis "
                      "remplace l'eau purgée, renouvelée ou évaporée.")
    if eau:
        st.markdown("\n".join(["| Mesure | Valeur |", "|:--|--:|"]
                              + [f"| {lib} | {x} |" for lib, x in eaux.lignes(eau)]))
        st.caption("Ce qui n'est pas dans ce tableau garde la valeur du modèle.")
        for texte in eaux.avertissements(eau):
            st.warning(texte, icon=":material/warning:")
    elif _base_config(yaml_path).makeup:
        st.caption("Eau non analysée : la composition vient du fichier YAML de base.")
    else:
        st.caption("Eau non analysée : le modèle suppose 100 mg CaCO₃/L d'alcalinité, "
                   "0,5 mg N/L de nitrate et pas de sel.")
    if st.button("Mes analyses d'eau", icon=":material/water_drop:", width="stretch",
                 help="Saisir ou modifier l'analyse de votre eau"):
        _dialogue_eau(email, cle, eau)


@st.dialog("Analyse de l'eau claire", width="large")
def _dialogue_eau(email: str, cle: str, eau: dict[str, Any] | None) -> None:
    st.caption("Recopiez le bulletin du laboratoire, dans l'unité écrite à côté de chaque case. "
               "Laissez vide ce qui n'a pas été mesuré, sans écrire 0. Seul le nom est obligatoire.")
    miennes = _mes_eaux(email)
    avant = eau or {}
    actuel = str(avant.get("nom") or "")
    base_cle = f"eau_saisie::{cle}::{actuel}"
    saisie: dict[str, Any] = {"nom": st.text_input(
        "Nom de cette eau", actuel, max_chars=eaux.NOM_MAX, key=f"{base_cle}::nom",
        placeholder="ex. Forage, analyse de mars 2027",
        help="Un autre nom crée une nouvelle analyse sans toucher à l'ancienne.")}

    def cases(champs: list[eaux.Champ], cols: Any, debut: int = 0) -> None:
        for i, c in enumerate(champs, debut):
            x = avant.get(c.cle)
            saisie[c.cle] = cols[i % 3].number_input(
                f"{c.libelle} ({c.unite})" if c.unite else c.libelle, min_value=c.mini,
                max_value=c.maxi, value=None if x is None else float(x), step=c.pas,
                format="%.2f" if c.pas < 1.0 else "%.1f", placeholder="non mesuré", help=c.aide,
                key=f"{base_cle}::{c.cle}")

    st.markdown("**Utilisé par le calcul**")
    cols = st.columns(3)
    # L'unité est à part : la changer garde le nombre déjà écrit.
    alc = eaux.PAR_CLE["alcalinite"]
    x = avant.get(alc.cle)
    lue = cols[0].number_input(
        alc.libelle, min_value=0.0, max_value=1300.0, value=None if x is None else float(x),
        step=alc.pas, format="%.2f", placeholder="non mesuré", help=alc.aide,
        key=f"{base_cle}::{alc.cle}")
    unite = cols[1].selectbox("Unité de l'alcalinité", list(eaux.UNITES_ALCALINITE),
                              key=f"{base_cle}::unite",
                              help="L'app convertit seule en mg CaCO₃/L. Le bicarbonate remplace le "
                                   "TAC si le pH est inférieur à 8,3 environ.")
    saisie[alc.cle] = eaux.alcalinite_mg_caco3(lue, unite)
    cases([c for c in eaux.CHAMPS if c.utilise and c is not alc], cols, 2)
    if lue is not None and eaux.UNITES_ALCALINITE[unite] != 1.0:
        st.caption(f"Alcalinité gardée : **{saisie[alc.cle]:g} mg CaCO₃/L**".replace(".", ","))
    infos = [c for c in eaux.CHAMPS if not c.utilise]
    with st.expander("Pour information, sans effet sur le calcul",
                     expanded=any(avant.get(c.cle) is not None for c in infos)):
        st.caption("Avec le calcium, le magnésium, le sodium, l'alcalinité, le chlorure et le "
                   "sulfate, l'app vérifie que le bulletin est équilibré.")
        cases(infos, st.columns(3))
    saisie = eaux.nettoyer(saisie)
    for texte in eaux.avertissements(saisie):
        st.warning(texte, icon=":material/warning:")
    zero_confirme = saisie[alc.cle] != 0.0 or st.checkbox(
        "Le laboratoire a bien mesuré une alcalinité de 0", False, key=f"{base_cle}::zero",
        help="0 veut dire une eau sans aucune réserve contre l'acidité. Si elle n'a pas été "
             "mesurée, videz la case.")
    # Modifier sa propre analyse ne demande rien ; écraser une autre analyse, si.
    a_moi = actuel in miennes and eaux.memes_valeurs(miennes[actuel], eau)
    pris = next((n for n in miennes if n.casefold() == saisie["nom"].casefold()
                 and not (a_moi and n == actuel)), None)
    remplacer = (st.checkbox(f"Remplacer « {pris} », qui existe déjà", False) if pris else True)
    if st.button("Garder cette eau", icon=":material/save:", type="primary",
                 help="L'ajoute à votre liste et l'utilise pour le scénario affiché"):
        erreurs = eaux.controler(saisie)
        if not zero_confirme:
            erreurs.append("alcalinité à 0 : videz la case si elle n'a pas été mesurée, ou cochez "
                           "la confirmation")
        if not remplacer:
            erreurs.append(f"« {pris} » existe déjà : changez le nom ou cochez « Remplacer »")
        if erreurs:
            st.error("À corriger : " + " ; ".join(erreurs) + ".", icon=":material/error:")
        else:
            try:
                store.enregistrer_eau(email, saisie)
            except Exception as exc:                 # rien n'est gardé : la fenêtre reste ouverte
                st.error(f"Eau non gardée : {exc}", icon=":material/error:")
                return
            st.session_state[cle] = saisie
            st.session_state["_toast"] = f"Eau « {saisie['nom']} » gardée"
            st.rerun()
    if a_moi:
        st.divider()
        st.caption(f"Supprimer « {actuel} » l'enlève de votre liste. Les scénarios et les bassins "
                   "déjà enregistrés gardent leur analyse.")
        if st.button(f"Supprimer « {actuel} »", icon=":material/delete:"):
            try:
                store.supprimer_eau(email, actuel)
            except Exception as exc:
                st.error(f"Eau non supprimée : {exc}", icon=":material/error:")
            else:
                st.session_state["_toast"] = f"Eau « {actuel} » supprimée"
                st.rerun()


_PRIX_RESUME = ("f_price", "fee_price", "fing_price", "kwh_price")


def _tableau_prix(dv: dict[str, Any]) -> str:
    """Résumé des prix : monnaie, puis les quatre prix principaux."""
    code = dv.get("monnaie") or ""
    lignes = [f"Monnaie : **{MONNAIES.get(code, 'à choisir')}**", "",
              f"| Intrant | Prix{' (' + code + ')' if code else ''} |", "|:--|--:|"]
    for cle, lib, unite, _, _ in PRIX:
        if cle in _PRIX_RESUME:
            lignes.append(f"| {lib} | {_prix_lisible(dv[cle])}\u00a0/\u00a0"
                          f"{unite.removeprefix('par ')} |")
    lignes.append(f"| *+ {len(PRIX) - len(_PRIX_RESUME)} autres* | |")
    return "\n".join(lignes)


@st.dialog("Prix et monnaie", width="large")
def _dialogue_mes_prix(email: str, dv: dict[str, Any], gardes: bool) -> None:
    codes = list(MONNAIES)
    monnaie = st.selectbox(
        "Monnaie", codes, index=codes.index(dv["monnaie"]) if dv["monnaie"] in codes else None,
        format_func=MONNAIES.get, placeholder="Choisissez votre monnaie",
        help="Les prix sont ceux que vous saisissez : changer de monnaie ne les convertit pas.")
    if not monnaie:
        st.warning("Choisissez votre monnaie : sans elle, les montants s'affichent sans unité.",
                   icon=":material/payments:")
    elif dv["monnaie"] and monnaie != dv["monnaie"]:
        st.info("Les prix ne sont pas convertis : vérifiez-les dans la nouvelle monnaie.",
                icon=":material/currency_exchange:")
    st.caption("Vos propres coûts. Chaque compte a les siens."
               + ("" if gardes else " Valeurs d'exemple tant que vous n'avez rien enregistré : "
                  "remplacez-les par vos prix."))
    prix: dict[str, float] = {}
    cols = st.columns(3)
    for i, (cle, lib, unite, maxi, pas) in enumerate(PRIX):
        prix[cle] = cols[i % 3].number_input(
            f"{lib} ({unite})", 0.0, maxi, float(min(dv[cle], maxi)), pas,
            format="%.2f" if pas < 1 else "%.0f")
    garder = st.checkbox(
        "Garder ces prix comme les miens", True,
        help="Décochez pour tester un prix (« et si l'aliment montait ? ») sans remplacer vos "
             "prix habituels. Le résultat garde les prix testés.")
    if st.button("Utiliser ces prix", type="primary", icon=":material/check:"):
        cle_essai = f"prix_essai::{email}"
        if garder:
            st.session_state.pop(cle_essai, None)
            try:
                store.enregistrer_prix(email, prix, monnaie or "")
            except Exception as exc:
                st.toast(f"Prix non gardés : {exc}", icon=":material/warning:")
        else:
            st.session_state[cle_essai] = {"prix": prix, "monnaie": monnaie or ""}
        st.rerun()


def _tableau_programme(programme: list[dict[str, Any]], catalogue: dict[str, Any],
                       prix_defaut: float, monnaie: str) -> str:
    """Le programme en petit tableau (étroit, pour la barre latérale) : tranche de poids et
    aliment avec sa protéine ; le prix seulement s'il diffère du prix « Aliment »."""
    nb = "\u00a0"                                     # espace insécable : « 10 g » sur une ligne
    lignes = ["| Poids | Aliment |", "|:--|:--|"]
    debut = 0.0
    for t in programme:
        a = catalogue.get(t["aliment"])
        fin = t["jusqu_a_g"]
        if fin is None:
            poids = f">{nb}{debut:g}{nb}g" if debut > 0 else "tout"
        else:
            poids = f"≤{nb}{fin:g}{nb}g" if debut == 0 else f"{debut:g}\u2060–\u2060{fin:g}{nb}g"
        if a is None:                                      # aliment du modèle (table de protéine)
            texte = "Aliment du modèle (44→28 %)"
        else:
            texte = t["aliment"].replace(" %", nb + "%")
            if t["aliment"] not in aliments.NOMS_EXEMPLES and abs(a["prix"] - prix_defaut) > 1e-9:
                texte += f" · {_prix_lisible(a['prix'])}{nb + monnaie if monnaie else ''}/kg"
        lignes.append(f"| {poids} | {texte} |")
        debut = fin if fin is not None else debut
    return "\n".join(lignes)


def _programme_initial(base: ScenarioConfig, email: str,
                       noms: list[str]) -> list[dict[str, Any]]:
    """Programme du scénario s'il en a un, sinon le dernier programme du compte (s'il est
    encore valable), sinon le programme FAO (si ses aliments sont au catalogue), sinon
    l'aliment par défaut du modèle."""
    if base.fish.feeds:
        return aliments.depuis_moteur(base.fish.feeds)[0]
    try:
        dernier = store.aliments_de(email)["programme"]
    except Exception:
        dernier = []
    if dernier and not aliments.controler_programme(dernier, noms):
        return dernier
    if not aliments.controler_programme(list(aliments.PROGRAMME_FAO), noms):
        return [dict(t) for t in aliments.PROGRAMME_FAO]       # classes de poids FAO
    return [dict(t) for t in aliments.PROGRAMME_DEFAUT]


def _journaliser(email: str, action: str, detail: str = "") -> None:
    """Le journal ne doit jamais bloquer une simulation : une erreur d'écriture est signalée."""
    try:
        store.journaliser(email, action, detail)
    except Exception as exc:  # disque plein, fichier en lecture seule...
        st.toast(f"Journal non écrit : {exc}", icon=":material/warning:")


def _sidebar(*, expert: bool = True, peut_enregistrer: bool = True,
             email: str = "local") -> dict[str, Any] | None:
    """Barre latérale du scénario. ``expert`` = False : seuls la durée et la conduite sont
    modifiables, le reste vient du scénario choisi (rôle opérateur)."""
    with st.sidebar:
        st.header("Scénario", icon=":material/tune:")
        toast = st.session_state.pop("_toast", None)
        if toast:
            st.toast(toast, icon=":material/save:")
        if "_pending_choice" in st.session_state:
            st.session_state["scen_choice"] = st.session_state.pop("_pending_choice")
        saved_names = [n for n in list_scenarios() if not _is_default_name(n)]
        choice = st.selectbox("Scénario", [DEFAULT_SCENARIO] + saved_names, key="scen_choice",
                              help="« Défaut » = valeurs du moteur, toujours disponible et "
                                   f"jamais modifié. Les autres sont dans {SCENARIO_DIR}.")
        saved: dict[str, Any] | None = None
        if choice != DEFAULT_SCENARIO:
            try:
                saved = load_scenario(choice)
            except Exception as exc:  # fichier modifié à la main, YAML cassé...
                st.error(f"Impossible de lire « {choice} » : {exc}", icon=":material/error:")
            texte = scenario_description(choice)
            if texte:   # replié : la barre latérale reste courte
                with st.expander("À quoi sert ce scénario ?", icon=":material/lightbulb:"):
                    st.caption(texte.replace("\n", "  \n"))
        if saved is not None:
            yaml_path = saved["yaml"]
        elif not expert:
            yaml_path = DEFAULT_YAML
        else:
            with st.expander("YAML de base (avancé)", icon=":material/description:"):
                yaml_path = st.text_input("Fichier (vide = valeurs du moteur)", DEFAULT_YAML,
                                          key="yaml_default")
        if yaml_path.strip() and yaml_path != DEFAULT_YAML and _resolve_yaml(yaml_path) is None:
            st.caption(f"`{yaml_path}` introuvable : valeurs par défaut du moteur.")
        base = _base_config(yaml_path)
        if saved is not None:
            try:
                base = _apply(base, saved)
            except Exception as exc:
                st.error(f"Réglages incompatibles dans « {choice} » : {exc}",
                         icon=":material/error:")
        dv = _widget_defaults(base, saved)
        mes_prix = _mes_prix(email)
        dv.update(mes_prix)
        dv["monnaie"] = _ma_monnaie(email)
        essai = st.session_state.get(f"prix_essai::{email}")
        if essai:                                       # prix « pour voir », non gardés
            dv.update(essai["prix"])
            dv["monnaie"] = essai["monnaie"]
            dv["_garder_prix"] = False
        catalogue = _catalogue_aliments(base, email, dv["fee_price"])
        dv["catalogue"] = catalogue
        cle_prog = f"programme::{choice}"
        prog_session = st.session_state.get(cle_prog)
        dv["programme"] = (prog_session if prog_session and not aliments.controler_programme(
            prog_session, list(catalogue)) else _programme_initial(base, email, list(catalogue)))
        reference = _build_params(dv, yaml_path, base)
        cle_eau = f"eau::{choice}"
        if cle_eau in st.session_state:          # eau choisie, pas encore enregistrée
            dv["eau"] = st.session_state[cle_eau]
        exactes = {cmp.libelle_entree(c): x
                   for c, x in _valeurs_exactes(dv, yaml_path, base).items()}
        if exactes:
            st.info("Valeurs gardées telles quelles (calage ou optimum), même si le curseur "
                    "affiche un arrondi. Bouger le curseur remplace la valeur.\n\n"
                    + "\n".join(f"- {lib} : **{f'{x:.4g}'.replace('.', ',')}**"
                                for lib, x in exactes.items()), icon=":material/target:")

        if _alerte_ration(dv):
            st.warning(_alerte_ration(dv), icon=":material/info:")

        with st.container(border=True):
            st.markdown("**Aliments par tranche de poids**")
            actuel = _liste_programmes(cle_prog, dv["programme"], aliments.programmes_proposes(
                _mes_programmes(email)), list(catalogue))
            st.markdown(_tableau_programme(dv["programme"], catalogue, dv["fee_price"],
                                           dv["monnaie"]))
            if all(t["aliment"] in aliments.NOMS_EXEMPLES or t["aliment"] == aliments.DEFAUT
                   for t in dv["programme"]):
                st.caption("Par défaut : classes de poids et protéines repères de la FAO, "
                           "composition type. Modifiez-les avec vos aliments.")
            if st.button("Modifier ou créer", icon=":material/scale:", width="stretch",
                         help="Choisir l'aliment de chaque tranche de poids et garder le programme "
                              "sous un nom"):
                _dialogue_programme(email, cle_prog, dv["programme"], list(catalogue), actuel)
            if st.button("Mes aliments", icon=":material/set_meal:", width="stretch",
                         help="Composition et prix de vos aliments"):
                _dialogue_aliments(email, _mes_aliments(email, dv["fee_price"]))

        with st.container(border=True):
            st.markdown("**Mon eau**")
            _bloc_eau(email, cle_eau, dv["eau"], yaml_path)

        with st.container(border=True):
            st.markdown("**Mes prix**")
            st.markdown(_tableau_prix(dv))
            if (not any(t["aliment"] == aliments.DEFAUT for t in dv["programme"])
                    and any(abs(float(catalogue[t["aliment"]]["prix"]) - dv["fee_price"]) > 1e-9
                            for t in dv["programme"] if t["aliment"] in catalogue)):
                st.caption("Le prix « Aliment » ne sert pas à tout ce programme : vos aliments ont "
                           "leur propre prix, à changer dans « Mes aliments ».")
            if essai:
                st.caption("Prix pour voir : utilisés pour les calculs, pas gardés.")
            elif not mes_prix:
                st.caption("Prix d'exemple : remplacez-les par les vôtres.")
            if st.button("Prix et monnaie", icon=":material/payments:", width="stretch",
                         help="Votre monnaie et vos prix (poisson, aliment, alevin, carbone, "
                              "bicarbonate, sel, électricité, eau, charges fixes)"):
                _dialogue_mes_prix(email, dv, bool(mes_prix))


        v: dict[str, Any] = {}
        with st.form(f"scenario::{choice}", border=False):
            v["duration"] = st.select_slider("Durée (jours)", [10, 30, 60, 90, 120, 150, 180],
                                             dv["duration"],
                help="Nombre de jours d'élevage simulés, de la mise en charge à la récolte.")

            with st.expander("Conduite", expanded=True, icon=":material/water:"):
                c1, c2 = st.columns(2)
                v["n_fish"] = c1.number_input("Poissons", 100.0, 20000.0, dv["n_fish"], 100.0,
                    help="Nombre d'alevins mis dans le bassin au départ.")
                v["w0"] = c2.number_input("Poids initial (g)", 1.0, 200.0, dv["w0"], 1.0,
                    help="Poids moyen d'un alevin le jour de la mise en charge.")
                v["volume"] = c1.number_input("Volume (m³)", 1.0, 2000.0, dv["volume"], 1.0,
                    help="Volume d'eau du bassin.")
                v["depth"] = c2.number_input("Profondeur (m)", 0.3, 4.0, dv["depth"], 0.1,
                    help="Hauteur d'eau. Elle sert à calculer la surface du fond, où la boue "
                         'se dépose.')
                v["t_c"] = st.slider("Température (°C)", 23.0, 32.0, dv["t_c"], 0.5,
                    help="Température moyenne de l'eau. Le tilapia grandit le mieux vers 28-30"
                         ' °C.')
                v["temp_amp"] = st.slider("Amplitude thermique diurne (°C)", 0.0, 6.0,
                                          dv["temp_amp"], 0.5,
                                          help='Écart de température entre le jour et la nuit.'
                                               ' 0 = eau à température fixe (bassin chauffé ou'
                                               ' couvert) ; 2 à 4 °C = serre ou plein air.')
                v["ration"] = st.slider("Ration nominale (pilote)", 0.75, 1.00, dv["ration"], 0.01,
                                        disabled=not expert,
                                        help="Quantité d'aliment donnée, en part de la table "
                                             "d'alimentation (1,00 = toute la table, 0,82 = 82"
                                             ' %). Le pilote ne donne jamais plus ; il donne '
                                             "moins seulement quand l'eau devient dangereuse "
                                             'ou que le floc nourrit déjà les poissons. '
                                             'Plage publiée en biofloc : réduire de 0 à 25 % '
                                             '(1,00 à 0,75) ; au-delà, la croissance baisse. '
                                             'Choix du chercheur ou de l\'administrateur.')
                reelle = base.pilot.feed_frac_base if base.pilot.enabled else base.fish.feed_frac
                if reelle < 0.75 - 1e-9:
                    st.caption(f"Ce scénario garde sa ration de {100 * reelle:.0f} %, sous la plage "
                               "publiée, tant que ce curseur ne bouge pas.")
                if expert:
                    v["floc_cap"] = st.select_slider(
                        "Floc mangé au maximum (% ration complète)",
                        sorted({*reglages_web.PLAFONDS_FLOC, dv["floc_cap"]}), dv["floc_cap"],
                        format_func=lambda x: "sans plafond" if x == 0 else f"{x} %",
                        help=reglages_web.AIDE_PLAFOND_FLOC)
                    v["floc_prot"] = st.select_slider(
                        "Protéines du floc (% matière sèche)",
                        sorted({*reglages_web.PROTEINES_FLOC, dv["floc_prot"]}), dv["floc_prot"],
                        format_func=lambda x: "sans limite" if x == 0 else f"{x} %",
                        help=reglages_web.AIDE_PROTEINE_FLOC)
                chaude = limites.texte_eau_chaude(float(v["t_c"]), float(v["ration"]))
                if chaude:
                    st.warning(chaude, icon=":material/thermostat:")
                v["do"] = st.slider("Consigne O₂ (mg/L)", 3.0, 7.0, dv["do"], 0.25,
                    help="En dessous de cette valeur, l'aération est renforcée. Ce n'est ni l'O₂ "
                         "réel de l'eau ni un minimum garanti : l'aération de base (k_La) tourne "
                         "toujours, même au-dessus. Plus haut = plus de sécurité, mais plus "
                         "d'électricité. 5 mg/L est un bon repère.")
                v["purge_on"] = st.checkbox(
                    "Purge active", dv["purge_on"],
                    help="Purge selon les MES (TSS) : à chaque intervalle de purge, si les "
                         "matières en suspension (floc + matière minérale) dépassent la cible, "
                         "on retire juste assez d'eau chargée de floc pour revenir à la cible. "
                         "Le même volume d'eau claire est remis aussitôt. Le volume purgé est "
                         "donné dans la Synthèse et dans l'onglet Actions.")
                v["tss"] = st.slider("TSS cible de purge (g MS/m³)", 250, 650, dv["tss"], 10,
                                     help='Quantité de floc en suspension (MES) au-delà de '
                                          'laquelle on purge le décanteur. Trop de floc gêne '
                                          "les branchies et consomme l'oxygène. 450 g/m³ ≈ 45 "
                                          'mL/L au cône Imhoff.')
                v["c_conc"] = st.slider("Concentration du floc purgé (×)", 1.0, 20.0, dv["c_conc"], 0.5,
                    help="Combien de fois l'eau purgée est plus chargée que l'eau du bassin "
                         "(le floc décanté sort épais). Plus c'est haut, moins on jette d'eau "
                         'pour sortir le même floc.')
                v["interval"] = st.slider("Intervalle de purge (j)", 1.0, 7.0, dv["interval"], 1.0,
                    help='Tous les combien de jours on vérifie les MES et on purge si besoin.')
                src_list = list(CARBON_SOURCES)
                v["carbon"] = st.selectbox("Source de carbone", src_list,
                                           index=src_list.index(dv["carbon"]),
                                           format_func=lambda k: CARBON_SOURCES[k].label,
                    help='Produit sucré ou amylacé ajouté pour nourrir les bactéries du floc, '
                         "qui transforment l'ammoniac en floc (mélasse, farine, son…).")
                v["ratio_cn"] = st.slider("Ratio C:N du dosage (g COD/g N)", 8.0, 25.0,
                                          dv["ratio_cn"], 0.1,
                    help="Quantité de carbone donnée pour chaque gramme d'ammoniac à traiter. "
                         '15 à 20 est la valeur classique du biofloc ; plus haut = plus de '
                         'floc et plus de besoin en oxygène.')
                modes = list(MODES_CARBONE)
                v["carbon_mode"] = st.radio(
                    "Apport du carbone", modes, index=modes.index(dv["carbon_mode"]),
                    format_func=MODES_CARBONE.get,
                    help="Continu : un peu de carbone en permanence, selon l'ammoniac rejeté par "
                         "les poissons ; le pilote le réduit quand l'oxygène baisse. "
                         "Une fois par jour : méthode classique d'Avnimelech, un apport à l'heure "
                         "choisie, dosé sur l'ammoniac rejeté depuis la veille. "
                         "Quand le TAN dépasse le seuil : le TAN est contrôlé chaque jour à "
                         "l'heure choisie ; au-dessus du seuil, un apport dosé sur le TAN "
                         "présent dans l'eau, sinon rien.")
                c1, c2 = st.columns(2)
                v["carbon_heure"] = c1.number_input(
                    "Heure de l'apport (h)", 0, 23, dv["carbon_heure"], 1,
                    help="Modes « une fois par jour » et « quand le TAN dépasse le seuil » : "
                         "heure de l'apport, ou du contrôle du TAN. Sans effet en continu.")
                v["carbon_seuil"] = c2.number_input(
                    "Seuil de TAN (mg N/L)", 0.5, 5.0, float(dv["carbon_seuil"]), 0.1,
                    help="Mode « quand le TAN dépasse le seuil » seulement.")

            # Prix et monnaie : réglés dans la fenêtre « Prix et monnaie » (hors formulaire).
            for cle in CLES_PRIX:
                v[cle] = dv[cle]
            v["monnaie"] = dv["monnaie"]
            v["_garder_prix"] = dv.get("_garder_prix", True)

            v["programme"] = dv["programme"]
            v["catalogue"] = catalogue
            v["eau"] = dv["eau"]

            if expert:
                with st.expander("Système, aliment, économie", icon=":material/eco:"):
                    v["kla"] = st.slider("k_La à 20 °C (1/h)", 1.0, 15.0, dv["kla"], 0.5,
                        help="Vitesse à laquelle l'oxygène de l'air passe dans l'eau propre à 20 "
                             "°C. Ce n'est pas une puissance : elle dépend de l'aérateur, du "
                             "volume et du brassage. Puissance de base (kW) = k_La × 9,09 × "
                             "volume (m³) ÷ 1000 ÷ rendement de l'aérateur. L'onglet Oxygène du "
                             "résultat donne le besoin du bassin.")
                    v["sae"] = st.slider("Rendement de l'aérateur (kg O₂/kWh)", 0.5, 4.0, dv["sae"], 0.1,
                        help="Oxygène transféré dans l'eau propre pour 1 kWh (SAE, sur la fiche "
                             "du fabricant). Il change l'électricité et son coût, pas l'oxygène "
                             "de l'eau ni les poissons. 1,6 est une hypothèse : un aérateur "
                             "ancien peut être sous 1, un très bon vers 2.")
                    v["alpha"] = st.slider("α eau chargée / eau propre", 0.3, 1.0, dv["alpha"], 0.01,
                        help="Perte d'efficacité de l'aération en eau chargée de floc par "
                             "rapport à l'eau propre (1 = aucune perte, 0,6 = 40 % de perte).")
                    v["alpha_tss"] = st.number_input("α — atténuation par TSS (m³/g MS)",
                                                     0.0, 5e-4, dv["alpha_tss"], 1e-5, format="%.5f",
                        help="Combien l'aération perd d'efficacité pour chaque gramme de floc "
                             'en plus. Réglage de spécialiste : laisser la valeur par défaut.')
                    v["cp_scale"] = st.slider("Échelle protéines aliment (table FAO)",
                                              0.85, 1.15, dv["cp_scale"], 0.01,
                        help='Multiplie la protéine de tous les aliments : ceux du programme par '
                             'tranche et la table FAO. 1,0 = aliment tel quel ; 0,85 = 15 % de '
                             'protéine en moins (28 % devient 23,8 %). Le prix ne change pas.')
                    v["ration_ft"] = st.checkbox("Ration modulée par T° (ration_ft_on)", dv["ration_ft"],
                        help="Coché : les poissons mangent moins quand l'eau est froide ou "
                             'trop chaude. Décoché : la table est suivie quelle que soit la '
                             'température.')
                    v["ration_app"] = st.checkbox("Arrêter de nourrir quand ils ne mangent plus "
                                                  "(ration_appetit_on)", dv["ration_app"],
                        help="Coché : la ration ne dépasse pas ce que les poissons peuvent manger "
                             "(eau froide, trop chaude, ou bassin très chargé) : moins d'aliment "
                             "perdu, eau plus propre, mais croissance plus lente, car l'aliment "
                             "perdu nourrit aussi le floc. Décoché : la table est donnée en entier.")
                    v["ed_inc"] = st.select_slider(
                        "Énergie du gain (kJ/g)", [0.0] + [round(6.0 + 0.1 * i, 1) for i in range(9)],
                        dv["ed_inc"],
                        format_func=lambda x: "ancienne droite (sans source)" if x == 0 else f"{x:.1f}",
                        help='Énergie stockée par gramme de poisson gagné (ed_inc_const). '
                             'Plage de la '
                             "littérature : 6,0 (Xie et al. 1997) à 6,8 (Lupatsch et al. 2010) ; "
                             "défaut 6,3. Le contrôle interne du modèle (composition corporelle) "
                             "attend 6,31. « Ancienne droite » = a_ED + 2·b_ED·W, sans source, qui "
                             "monte à 10,6 kJ/g en fin de cycle.")
                    v["ne_on"] = st.checkbox("Énergie nette (NE)", dv["ne_on"],
                                             help="À utiliser avec une énergie du gain fixe : avec "
                                                  "l'ancienne droite, NE seule donne FCR 1,339.")

                with st.expander("Eau, sel, alcalinité, PO₄, sédiment, pannes", icon=":material/valve:"):
                    v["exch_on"] = st.checkbox("Échange d'eau sur NO₃", dv["exch_on"],
                        help="Remplace une partie de l'eau par de l'eau claire quand les "
                             'nitrates (NO₃) dépassent la cible.')
                    v["exch_no3"] = st.slider("NO₃ cible (g N/m³)", 50, 250, dv["exch_no3"], 10,
                        help="Niveau de nitrates au-delà duquel on change de l'eau.")
                    v["exch_int"] = st.slider("Intervalle d'échange (j)", 1.0, 14.0, dv["exch_int"], 1.0,
                        help='Tous les combien de jours on vérifie les nitrates.')
                    v["salt_on"] = st.checkbox("Protection sel auto sur NO₂ (Cl⁻/NO₂⁻)", dv["salt_on"],
                        help='Ajoute du sel quand le nitrite (NO₂) monte : le chlorure du sel '
                             "empêche le nitrite d'entrer dans le sang des poissons.")
                    v["salt_ratio"] = st.slider("Ratio Cl⁻ / NO₂⁻ cible", 4.0, 12.0, dv["salt_ratio"], 0.5,
                        help='Quantité de chlorure visée pour chaque gramme de nitrite. 6 et '
                             'plus protège bien les poissons.')
                    v["alk_on"] = st.checkbox("Alcalinité minimum (bicarbonate auto)", dv["alk_on"],
                        help="Ajoute du bicarbonate dès que l'alcalinité passe sous le minimum. "
                             "Le produit est compté dans les coûts et dans l'onglet Actions. "
                             'Décoché : le bicarbonate suit seulement le pH, et '
                             "l'alcalinité peut rester basse.")
                    v["alk_min"] = st.slider("Alcalinité minimum (mg CaCO₃/L)", 40.0, 200.0,
                                             dv["alk_min"], 10.0, format="%.0f",
                        help="Compte seulement si la case au-dessus est cochée. Chaque dose "
                             'remonte 20 mg/L au-dessus du minimum. Repère courant en biofloc : '
                             '100 mg/L ou plus.')
                    v["po4_on"] = st.checkbox("Maintien plancher PO₄ (mg P/L)", dv["po4_on"],
                        help="Ajoute du phosphore si l'eau en manque : sans phosphore, les "
                             'bactéries du floc poussent mal.')
                    v["po4_min"] = st.slider("Seuil déclenchement PO₄ (mg P/L)", 0.02, 0.20,
                                             dv["po4_min"], 0.01,
                        help='Niveau de phosphate en dessous duquel on en ajoute.')
                    v["drain_on"] = st.checkbox("Curage du sédiment", dv["drain_on"],
                        help='Retire la boue déposée au fond (vanne ou pompe du fond). La '
                             'purge ne retire que le floc en suspension : sans curage, la boue'
                             " s'accumule, pourrit et gâte l'eau.")
                    v["drain_mode"] = st.radio("Critère de curage", DRAIN_MODES,
                                               index=DRAIN_MODES.index(dv["drain_mode"]),
                                               horizontal=True,
                        help='Mesure de la boue qui déclenche le curage : toute la boue '
                             '(organique + minérale) ou seulement la partie organique. Seule '
                             'la charge du critère choisi compte.')
                    # Les deux charges restent visibles : dans un formulaire, l'écran ne change
                    # pas au clic sur le critère.
                    v["drain_load_ms"] = st.slider(
                        "Critère « Total MS » : charge totale cible (g MS/m²)", 50, 400,
                        dv["drain_load_ms_def"], 10,
                        help='Quantité de boue au fond (en grammes sec par m² de fond) '
                             'au-delà de laquelle on cure. 200 g/m² est une couche mince.')
                    v["drain_load_cod"] = st.slider(
                        "Critère « Organique seul » : charge organique cible (g COD/m²)", 20, 150,
                        dv["drain_load_cod_def"], 5,
                        help='Quantité de boue organique au fond au-delà de laquelle on cure.')
                    v["drain_int"] = st.slider("Intervalle de curage (j)", 1.0, 14.0, dv["drain_int"], 1.0,
                        help='Tous les combien de jours on vérifie la boue et on cure si '
                             'besoin. 1 = chaque jour, comme une vidange quotidienne du cône '
                             'central.')
                    v["outages"] = st.data_editor(
                        dv["outages"], num_rows="dynamic", key=f"outages::{choice}",
                        column_config={
                            "debut_j": st.column_config.NumberColumn(
                                "Début (j)", min_value=0.0, format="%.2f"),
                            "fin_j": st.column_config.NumberColumn(
                                "Fin (j)", min_value=0.0, format="%.2f"),
                            "aer_mult": st.column_config.NumberColumn(
                                "Facteur air", min_value=0.0, max_value=1.0,
                                default=0.0, format="%.2f"),
                        },
                    )

                with st.expander("Probiotique", icon=":material/biotech:"):
                    v["probiotic"] = st.checkbox(
                        "Probiotique entretenu", dv["probiotic"],
                        help="L'effet du probiotique est maintenu tout le cycle, comme le fait "
                             "l'éleveur avec son produit habituel : pas de dose à saisir. Effets "
                             "modélisés : meilleure digestion de l'aliment, moins de stress "
                             "(appétit et survie quand l'O₂ baisse ou que NH₃ et NO₂ montent), "
                             "eau meilleure (bactéries hétérotrophes +24 %, nitrification +20 %). "
                             "Pas d'effet sur la mortalité de fond. Les trois curseurs ci-dessous "
                             "règlent l'ampleur ; voir REFERENCES.md.")
                    c1, c2 = st.columns(2)
                    v["prob_dig"] = c1.slider(
                        "Digestion améliorée (%)", 0, 15, dv["prob_dig"], 1,
                        help="Gain de digestibilité de l'aliment (protéine, lipides, glucides, "
                             "énergie). Les essais Bacillus chez le tilapia trouvent des enzymes "
                             "plus actives et un FCR plus bas ; en biofloc l'effet est plus faible. "
                             "4 % par défaut, prudent.")
                    v["prob_stress"] = c2.slider(
                        "Protection contre le stress (%)", 0, 100, dv["prob_stress"], 5,
                        help="Part de la perte d'appétit (O₂ bas, NH₃, NO₂) et de la mortalité due "
                             "à l'O₂ bas et au NO₂ évitée par le probiotique. 30 % par défaut.")
                    c1, c2 = st.columns(2)
                    v["prob_g_m3"] = c1.number_input(
                        "Dose de produit (g/m³)", 0.0, 100.0, float(dv["prob_g_m3"]), 0.1,
                        help="Grammes de produit commercial par m³ d'eau à chaque apport. 3 g/m³ "
                             "pour un produit à ~1e9 UFC/g (dose du fabricant dans un essai en "
                             "bassins de 50 m³, 2025) ; 0,1 g/m³ pour un produit à 2,5e10 UFC/g "
                             "(MDPI 2025). Sert au coût ; le prix au kg est avec les autres prix.")
                    v["prob_int_j"] = c2.number_input(
                        "Tous les (jours)", 1.0, 30.0, float(dv["prob_int_j"]), 1.0,
                        help="Intervalle entre deux apports de produit. Coût = dose × volume × "
                             "nombre d'apports × prix au kg, compté seulement si le probiotique "
                             "est coché.")
                    v["prob_prot"] = st.slider(
                        "Protection NH₃ du probiotique (%)", 0, 100, dv["prob_prot"], 5,
                        help='Baisse de la mortalité due au NH₃ libre, à pleine dose. 65 % = '
                             'Liao et '
                             "al. 2023 (mortalité au challenge NH₃ aigu 25 % → 8,75 %). Ne joue que si "
                             "le NH₃ libre dépasse le seuil de mortalité (0,15 mg N/L).")

                with st.expander("Expert", icon=":material/science:"):
                    v["precision"] = st.select_slider(
                        "Précision du solveur", list(PRECISIONS), dv["precision"],
                        help="Rapide ≈ 5× plus vite que Référence, écart < 0,01 % sur poids, FCR, "
                             "O₂ min et NO₃ (validé sur 180 j). Référence = ancien réglage.")
                    v["dt_max"] = st.select_slider("Pas macro (min)", [5, 15, 30], dv["dt_max"],
                        help='Pas de calcul. Plus petit = plus précis mais plus lent. Laisser '
                             '15 min.')
                    v["record"] = st.select_slider("Pas d'enregistrement (min)", [30, 60, 120], dv["record"],
                        help='Tous les combien de minutes les valeurs sont gardées pour les '
                             'graphiques.')
                    v["pilot_on"] = st.checkbox("Pilote adaptatif", dv["pilot_on"],
                        help="Un « éleveur automatique » qui surveille l'eau pendant le cycle "
                             ": il baisse la ration quand l'O₂, l'ammoniac, le nitrite, le H₂S"
                             ' ou les MES (au-delà de 500) deviennent dangereux, freine le '
                             'carbone quand la purge ne suffit plus à tenir la MES visée et '
                             "augmente l'O₂ visé quand la biomasse grossit. Décoché : ration fixe, carbone sans frein. "
                             "Comparez les deux dans l'onglet Actions (« Calculer sans le pilote »).")
                    v["ff_min"] = st.slider("Ration plancher", 0.40, 0.80, dv["ff_min"], 0.01,
                        help='Ration de base la plus basse que le pilote accepte : si votre '
                             'ration est plus basse, il la remonte à ce niveau. En cas de '
                             'danger (O₂ très bas, ammoniac…), il peut couper en dessous.')
                    v["hypoxia"] = st.slider("Seuil hypoxie (mg/L)", 1.5, 5.0, dv["hypoxia"], 0.1,
                        help='Oxygène en dessous duquel le pilote réduit la ration : un '
                             "poisson qui manque d'air digère mal et l'aliment pollue l'eau.")
                    v["uia_alert"] = st.slider("Seuil NH₃ libre du pilote (mg N/L)", 0.02, 0.30,
                                               dv["uia_alert"], 0.01,
                        help='Ammoniac toxique (NH₃) au-dessus duquel le pilote réduit la '
                             'ration.')
                    v["fcr_max"] = st.slider("FCR cible max", 1.10, 1.60, dv["fcr_max"], 0.01,
                        help="Indice de consommation à ne pas dépasser (kg d'aliment pour 1 kg"
                             " de poisson gagné). Il ne change pas le calcul : s'il est "
                             'dépassé à la fin, une recommandation « revoir la ration » '
                             "s'affiche.")
            else:
                # Opérateur : ces réglages restent ceux du scénario choisi.
                v.update({k: dv[k] for k in _CLES_EXPERTES})

            submitted = st.form_submit_button("Lancer la simulation", type="primary",
                                              icon=":material/play_arrow:", width="stretch")
            save_name, save_clicked, remplacer = "", False, False
            if peut_enregistrer:
                st.divider()
                save_name = st.text_input(
                    "Nom du nouveau scénario" if saved is None else "Nom du scénario",
                    "" if saved is None else choice,
                    placeholder="ex. Bassin 2 été 2027",
                    help="« Défaut » ne peut pas être remplacé. Garder le nom d'un scénario "
                         "enregistré le met à jour ; un autre nom crée une copie.")
                remplacer = st.checkbox(
                    "Remplacer un autre scénario du même nom", False,
                    help="À cocher seulement si le nom ci-dessus est celui d'un autre scénario "
                         "que vous voulez écraser.")
                save_clicked = st.form_submit_button("Enregistrer et lancer",
                                                     icon=":material/save:", width="stretch")
        st.caption(f"≈ {v['duration'] * PRECISIONS[v['precision']][2]:.0f} s estimées pour "
                   f"{v['duration']} j (précision {v['precision'].lower()}).")

    if save_clicked and not save_name.strip():
        st.sidebar.error("Donne un nom au scénario avant d'enregistrer.", icon=":material/error:")
        save_clicked = False
    if save_clicked and _is_default_name(save_name):
        st.sidebar.error("« Défaut » est protégé : choisis un autre nom.", icon=":material/lock:")
        save_clicked = False
    pris = _scenario_existant(save_name) if save_clicked else None
    if pris is not None and pris != choice and not remplacer:
        st.sidebar.error(f"« {pris} » existe déjà : choisissez un autre nom, ou cochez "
                         "« Remplacer un autre scénario du même nom ».", icon=":material/error:")
        save_clicked = False
    elif pris is not None:
        save_name = pris
    if submitted and not save_clicked and _build_params(v, yaml_path, base) != reference:
        # Jamais de calcul sur des réglages non enregistrés : on ne pourrait pas le retrouver.
        st.sidebar.error(
            "**Réglages modifiés, non enregistrés** : un scénario non enregistré ne se lance "
            "pas. " + ("Donnez-lui un nom ci-dessus puis « Enregistrer et lancer »."
                       if peut_enregistrer else
                       "Un opérateur lance les scénarios enregistrés tels quels : rechargez la "
                       "page pour revenir aux valeurs du scénario, ou demandez à un chercheur "
                       "d'enregistrer ces réglages."), icon=":material/save:")
        submitted = False
    if submitted or save_clicked:
        erreurs = aliments.controler_programme(v["programme"], list(catalogue))
        if erreurs:
            st.sidebar.error("Programme d'aliments à corriger : " + " ; ".join(erreurs) + ".",
                             icon=":material/error:")
            return st.session_state.get("params")
        trop = eaux.controler_nitrate_vise(v["eau"], v["exch_no3"] if v["exch_on"] else None)
        fautes_eau = (eaux.controler(v["eau"]) if v["eau"] else []) + ([trop] if trop else [])
        if fautes_eau:
            st.sidebar.error("Eau claire à corriger : " + " ; ".join(fautes_eau),
                             icon=":material/error:")
            return st.session_state.get("params")
        pannes = _pannes_a_corriger(v["outages"])
        if pannes:
            st.sidebar.error("Pannes à corriger : " + " ; ".join(pannes) + ".",
                             icon=":material/error:")
            return st.session_state.get("params")
        lancement = {"email": email, "v": v, "dv": {k: dv[k] for k in (*CLES_PRIX, "monnaie")},
                     "catalogue": catalogue, "yaml_path": yaml_path, "base": base,
                     "reference": reference, "choice": choice,
                     "save_clicked": save_clicked, "save_name": save_name}
        lancement["recap"] = _recap_prix(lancement)
        if (st.session_state.get(f"sans_confirmation::{choice}")
                and not lancement["recap"]["exemples"]):
            _executer_lancement(lancement)                 # prix déjà vérifiés pour ce scénario
        else:
            _dialogue_prix(lancement)                      # aucun calcul sans cette fenêtre
    return st.session_state.get("params")


def _recap_prix(p: dict[str, Any]) -> dict[str, Any]:
    """Ce que la fenêtre de vérification montre : monnaie, prix, aliments par tranche, et les
    prix d'exemple (jamais gardés par le compte)."""
    v, dv, email, catalogue = p["v"], p["dv"], p["email"], p["catalogue"]
    try:
        gardes, mes_aliments = store.prix_de(email), store.aliments_de(email)["aliments"]
    except Exception:
        gardes, mes_aliments = {}, []
    noms_gardes = {a.get("nom") for a in mes_aliments}
    prix = [{"Intrant": lib, "Prix": float(v[k]), "Unité": unite,
             "exemple": k not in gardes and float(v[k]) == float(dv[k])}
            for k, lib, unite, _, _ in PRIX]
    tranches = []
    for t in v["programme"]:
        a = catalogue.get(t["aliment"])
        tranches.append({
            "Tranche": ("jusqu'à la fin" if t["jusqu_a_g"] is None
                        else f"jusqu'à {t['jusqu_a_g']:g} g"),
            "Aliment": t["aliment"],
            "Prix (par kg)": float(v["fee_price"]) if a is None else float(a["prix"]),
            # Aliment par défaut (modèle ou classes FAO) pas encore à soi : son prix est celui
            # de « Aliment » dans Mes prix, vérifié avec lui.
            "exemple": (prix[1]["exemple"]
                        if a is None or (t["aliment"] in aliments.NOMS_EXEMPLES
                                         and t["aliment"] not in noms_gardes)
                        else t["aliment"] not in noms_gardes)})
    exemples = ([x["Intrant"] for x in prix if x["exemple"]]
                + sorted({x["Aliment"] for x in tranches
                          if x["exemple"] and x["Aliment"] != aliments.DEFAUT}))
    return {"monnaie": v["monnaie"] or "", "prix": prix, "tranches": tranches,
            "exemples": exemples}


def _prix_lisible(x: float) -> str:
    """0,004 comme 1 500 000 : assez de chiffres pour reconnaître le prix saisi."""
    x = float(x)
    if abs(x) >= 1000:
        return f"{x:,.0f}".replace(",", " ")
    if abs(x) >= 0.01 or x == 0:
        return f"{x:.2f}"
    return f"{x:.3g}"


@st.dialog("Vérifier les prix avant le calcul", width="large")
def _dialogue_prix(p: dict[str, Any]) -> None:
    r = p["recap"]
    st.markdown(f"**Monnaie** : {libelle_monnaie(r['monnaie'])}  \n"
                f"**Eau claire** : {eaux.resume(p['v'].get('eau'))}")
    if not r["monnaie"]:
        st.warning("Aucune monnaie choisie : les montants s'afficheront sans unité.",
                   icon=":material/currency_exchange:")
    if r["exemples"]:
        st.warning("Prix d'exemple, jamais vérifiés pour votre compte : "
                   + ", ".join(r["exemples"]) + ". Comparez-les à vos factures.",
                   icon=":material/fact_check:")

    def _tableau(lignes: list[dict[str, Any]], col: str) -> pd.DataFrame:
        df = pd.DataFrame(lignes)
        df[col] = df[col].map(_prix_lisible)
        df["Origine"] = df.pop("exemple").map({True: "exemple", False: "les vôtres"})
        return df

    for alerte in filter(None, (_alerte_ration(p["v"]), _alerte_pannes(p["v"]))):
        st.warning(alerte, icon=":material/info:")
    c1, c2 = st.columns([3, 2])
    c1.dataframe(_tableau(r["prix"], "Prix"), hide_index=True, width="stretch",
                 height=35 * (len(r["prix"]) + 1) + 3)
    c2.markdown("**Aliment par tranche de poids**")
    c2.dataframe(_tableau(r["tranches"], "Prix (par kg)"), hide_index=True, width="stretch")
    plus = st.checkbox(
        "Ne plus me demander pour ce scénario", disabled=bool(r["exemples"]),
        help="Possible quand aucun prix n'est un prix d'exemple. Valable pour cette session.")
    b1, b2 = st.columns(2)
    if b1.button("Lancer avec ces prix", type="primary", icon=":material/play_arrow:",
                 width="stretch"):
        if plus:
            st.session_state[f"sans_confirmation::{p['choice']}"] = True
        _executer_lancement(p)
    if b2.button("Modifier", icon=":material/edit:", width="stretch",
                 help="Fermer sans calculer : changez les prix avec « Prix et monnaie » ou "
                      "« Mes aliments », puis relancez."):
        st.rerun()


def _executer_lancement(p: dict[str, Any]) -> None:
    """Garde programme et prix, puis lance (et enregistre) le calcul vérifié dans la fenêtre."""
    email, v, dv = p["email"], p["v"], p["dv"]
    yaml_path, base, reference, choice = p["yaml_path"], p["base"], p["reference"], p["choice"]
    save_clicked, save_name = p["save_clicked"], p["save_name"]
    try:
        store.enregistrer_aliments(email, programme=v["programme"])
    except Exception as exc:
        st.toast(f"Programme non gardé : {exc}", icon=":material/warning:")
    nouveaux = {k: float(v[k]) for k in CLES_PRIX}
    change = (nouveaux != {k: float(dv[k]) for k in CLES_PRIX}
              or (v["monnaie"] or "") != dv["monnaie"])
    # Prix vus et confirmés dans la fenêtre : gardés, même ceux d'exemple (ils sont vérifiés).
    if (change or p["recap"]["exemples"]) and v.get("_garder_prix", True):
        try:
            store.enregistrer_prix(email, nouveaux, v["monnaie"] or "")
        except Exception as exc:
            st.toast(f"Prix non gardés : {exc}", icon=":material/warning:")
    params = _build_params(v, yaml_path, base)
    st.session_state["params"] = params
    st.session_state["_lancement_n"] = st.session_state.get("_lancement_n", 0) + 1
    _journaliser(email, "simulation",
                 f"scénario « {choice} », {v['duration']} j, {v['n_fish']:.0f} poissons, "
                 f"ration {v['ration']:.2f}"
                 + ("" if params == reference else ", réglages modifiés"))
    if save_clicked:
        existed = (SCENARIO_DIR / f"{_slug(save_name)}.yaml").is_file()
        path = save_scenario(save_name, params)
        _journaliser(email, "scénario mis à jour" if existed else "scénario enregistré",
                     path.stem)
        st.session_state["_toast"] = f"Scénario {'mis à jour' if existed else 'enregistré'} : {path.stem}"
        if path.stem != choice:
            st.session_state["_pending_choice"] = path.stem
        # La barre latérale change (scénario choisi, nom, bannière) : le calcul attend que la
        # page soit redessinée en entier, sinon l'ancienne barre reste affichée, figée, sous la
        # nouvelle pendant tout le calcul.
        st.session_state["_calcul_differe"] = 1
        st.rerun()  # rafraîchit aussi la bannière « modifié » (même nom écrasé)
    else:
        st.rerun()  # rafraîchit le bandeau « modifié » de la barre latérale


# --------------------------------------------------------------------------- vues
def _kpis(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    s, eco = d["stats"], d["eco"]
    frame = d["frame"]
    cols = st.columns(4)
    with cols[0]:
        _metric("Poids final", _fmt(s.get("w_mean_g"), " g"),
                help="Moyenne de cohorte à la fin du cycle",
                spark=_spark(frame.get("w")))
    with cols[1]:
        _metric("Biomasse", _fmt(s.get("biomass_kg"), " kg"),
                help="Effectif × poids moyen", spark=_spark(frame.get("biomass")))
    with cols[2]:
        _metric("FCR", _fmt(s.get("fcr_nominal"), "", 3),
                help="Aliment distribué (perte comprise) / gain de biomasse. Sur le seul aliment "
                     f"mangé : {_fmt(s.get('fcr_eaten'), '', 3)}.",
                spark=_spark(frame.get("fcr_dist", frame.get("fcr"))))
    with cols[3]:
        _metric("Survie", _fmt(s.get("survival_pct"), " %"),
                help="Effectif final / effectif initial", spark=_spark(frame.get("surv")))

    m = d["meta"]
    st.caption(f"{m['duration_d']:.0f} j simulés · {m['n_ts']} points · "
               f"{m['elapsed_s']:.2f} s de calcul · {m['purges']} purges · "
               f"{m['exchanges']} échanges · {m['drains']} curages · "
               f"{eco.get('margin_label', 'marge').lower()} {_fmt(eco.get('net_margin'), '', 0)}"
               f"{_m(d)}")
    if m["nan"]:
        st.error(f"Simulation interrompue sur {m['nan']} valeur(s) non finie(s) : "
                 "résultats tronqués, ne pas conclure.")
    if d["solver"].get("fallback", 0):
        st.warning(f"{d['solver']['fallback']} repli(s) du solveur "
                   f"({d['solver'].get('fallback_lost_d', 0.0):.3f} j de temps perdu) : "
                   "dynamique localement dégradée.")
    for warning in d["warnings"]:
        st.warning(warning)


def _overview(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    _croissance_trop_belle(d)
    frame = d["frame"]
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        if d["w"] is not None:
            _chart(frame, [("Poids moyen (g)", "w")], "Croissance et biomasse",
                   ylabel="g / poisson", height=320,
                   alt="Poids moyen par poisson, croissant sur le cycle")
        else:
            _chart(frame, [("TSS (g MS/m³)", "tss")], "Solides en suspension",
                   ylabel="g MS/m³", height=320)
    with zone:
        diag = d["diag"]
        pilot_on = bool((cfgp.get("pilot") or {}).get("enabled", False))
        if diag and diag["shares"] and pilot_on:
            shares = pd.DataFrame({"Facteur": list(diag["shares"]),
                                   "Part": list(diag["shares"].values())})
            _bar_chart(shares, "Facteur", "Part", "Limite dominante",
                       caption=f"Facteur dominant : {diag['dominant']}",
                       horizontal=True, height=320,
                       alt=f"Temps passé sous chaque facteur limitant, dominant : "
                           f"{diag['dominant']}")
        else:
            with _panel("Limite dominante"):
                st.caption("Pilote adaptatif désactivé : diagnostic de limitation non affiché.")

    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        if d["feed_kg"] is not None:
            _chart(frame, _series_presentes(frame, ("Distribué cumulé (kg)", "ration"),
                                            ("Ingéré cumulé (kg)", "feed")),
                   "Aliment distribué et ingéré", ylabel="kg cumulés", height=300,
                   caption="L'écart entre les deux courbes est l'aliment perdu.",
                   alt="Aliment distribué et aliment ingéré cumulés sur le cycle")
    with zone:
        if d["fcr"] is not None:
            cible = float((cfgp.get("pilot") or {}).get("fcr_target_max", 1.30))
            _chart(frame, _series_presentes(frame, ("FCR distribué", "fcr_dist"),
                                            ("FCR ingéré", "fcr")), "Évolution du FCR",
                   caption="Aliment cumulé / gain de biomasse depuis le début. La cible est celle "
                           "du pilote, sur l'aliment ingéré.",
                   ylabel="kg aliment / kg gain",
                   thresholds=((cible, f"cible {cible:.2f}"),), height=300,
                   alt=f"FCR cumulé, comparé à la cible de {cible:.2f}")
    _bilans_block(d, cfgp)


def _series_presentes(frame: pd.DataFrame, *series: tuple[str, str]) -> list[tuple[str, str]]:
    """Séries dont la colonne existe (un ancien résultat enregistré n'a pas l'aliment distribué)."""
    return [(lab, col) for lab, col in series if col in frame]


def _bilans_block(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    b = _bilans(d, cfgp)
    with st.container(border=True):
        st.markdown("**Bilans matière et intrants**")
        rows = [
            ("Aliment distribué", _fmt(b["Aliment distribué (kg)"], " kg"),
             "Ration offerte sur le cycle"),
            ("Aliment ingéré", _fmt(b["Aliment ingéré (kg)"], " kg"),
             "Réellement consommé"),
            ("Floc produit (approx.)", _fmt(b["Floc produit (kg MS, approx.)"], " kg MS"),
             "Floc brouté + variation du floc en suspension + MS purgée + MS curée au fond "
             "(minéral compris)"),
            ("Floc purgé", _fmt(b["Floc purgé (kg MS)"], " kg MS"),
             "Masse sèche exportée par les purges TSS"),
            ("Boues curées", _fmt(b["Boues curées (kg MS)"], " kg MS"),
             "Masse sèche retirée du fond par les curages"),
            ("Énergie d'aération", _fmt(b["Énergie d'aération (kWh)"], " kWh"),
             "Cumul soufflante sur le cycle"),
        ]
        for start in (0, 3):
            for col, (label, value, tip) in zip(st.columns(3), rows[start:start + 3]):
                with col:
                    _metric(label, value, help=tip)

        if not b["Source carbonée — COD (kg)"]:
            st.warning("Aucun apport de carbone pendant ce cycle. En mode « seulement quand le "
                       "TAN dépasse le seuil », c'est normal si le TAN reste sous le seuil : les "
                       "bactéries nitrifiantes du modèle le gardent bas. Le floc ne vit alors que "
                       "de l'aliment (moins de floc, pas de purge, plus de bicarbonate). Baissez "
                       "le seuil ou choisissez un autre mode d'apport.",
                       icon=":material/science:")
        vol = float(cfgp.get("volume_m3") or 0.0)
        purge_m3 = b["Eau purgée, remplacée par de l'eau claire (m³)"] or 0.0
        n_p = int(b["Purges (nombre)"] or 0)
        part = f" · {100.0 * purge_m3 / vol:.0f} % du bassin" if vol > 0 else ""
        for col, (label, value, tip) in zip(st.columns(4), [
            ("Eau purgée", _fmt(purge_m3, " m³", 1),
             f"{n_p} purge(s){part}. Eau chargée de floc retirée quand les MES dépassent la "
             "cible ; le même volume d'eau claire est remis aussitôt dans le bassin."),
            ("Eau renouvelée", _fmt(b["Eau renouvelée (m³)"], " m³", 1),
             "Renouvellements d'eau (contre le nitrate), remplacés par de l'eau claire"),
            ("Eau sortie au curage", _fmt(b["Eau sortie avec les boues curées (m³)"], " m³", 1),
             "La boue aspirée au fond est liquide (environ 20 kg de MS par m³) : chaque "
             "curage retire aussi de l'eau, remplacée par de l'eau claire"),
            ("Eau claire ajoutée au total", _fmt(b["Eau claire ajoutée au total (m³)"], " m³", 1),
             "Purges + renouvellements + eau sortie au curage + évaporation compensée : c'est "
             "l'eau payée "
             "au prix de l'eau"),
        ]):
            with col:
                _metric(label, value, help=tip)

        eco = d["eco"]
        _apports_block(d, b)
        for col, (label, value, tip) in zip(st.columns(4), [
            (eco.get("margin_label", "Marge"), _fmt(eco.get("net_margin"), "", 0) + _m(d),
             "Revenu poisson − coûts" + ("" if eco.get("costs_complete") else
                                         " (sans alevins ni frais fixes)")),
            ("Coût / kg", _fmt(eco.get("cost_per_kg_fish"), "", 2) + _m(d, "/kg"),
             "Coût total / biomasse"),
            ("kWh / kg", _fmt(eco.get("kwh_per_kg_fish"), "", 2), "Énergie / biomasse"),
            ("Part du floc", _fmt(b["Part du floc dans l'énergie digestible (%)"], " %"),
             "Part de l'énergie digestible d'origine floc"),
        ]):
            with col:
                _metric(label, value, help=tip)

        with st.expander("Détail et définitions", icon=":material/menu_book:"):
            st.dataframe(pd.DataFrame({"Grandeur": list(b),
                                       "Valeur": [_fmt(v, "", 3) for v in b.values()]}),
                         hide_index=True, width="stretch",
                         alt="Bilans matière et intrants du cycle")
            st.caption(
                "**Distribué** = ration offerte, **ingéré** = réellement consommé. "
                "**Floc produit (approx.)** = floc consommé + variation du stock organique "
                "(PARTICULATE_COD) + masse sèche purgée (minéral compris). "
                "**Boues curées** = sédiment organique + minéral évacué du fond. "
                "**Croissance via le floc** = gain × (DE floc / DE total) : une estimation, pas une mesure.")


def _apports_block(d: dict[str, Any], b: dict[str, Any]) -> None:
    """Produits ajoutés à l'eau pendant le cycle : quantité, et coût compté dans la marge."""
    eco = d["eco"]
    ins, couts = eco.get("inputs") or {}, eco.get("costs") or {}

    def cout(poste: str) -> str:
        return f" Coût compté dans la marge : {_fmt(couts.get(poste, 0.0), '', 0)}{_m(d)}."

    sel_kg = float(b["Sel NaCl ajouté (kg)"] or 0.0)
    for col, (label, value, tip) in zip(st.columns(4), [
        ("Carbone ajouté", _fmt(ins.get("carbon_kg"), " kg"),
         "Produit carboné (mélasse, farine ou son)." + cout("carbon")),
        ("Bicarbonate ajouté", _fmt(b["Bicarbonate ajouté (kg)"], " kg"),
         "Pour tenir le pH visé et, si elle est cochée, l'alcalinité minimum." + cout("alk")),
        ("Sel ajouté", _fmt(sel_kg, " kg"),
         ("Contre le nitrite." if sel_kg > 0 else
          "Aucun sel : la protection sel est décochée, ou le nitrite est resté sous 1 mg N/L.")
         + cout("salt")),
        ("Phosphore ajouté", _fmt(1000.0 * float(ins.get("phosphorus_kg") or 0.0), " g P", 0),
         "Seulement si le maintien du phosphate est coché." + cout("phosphorus")),
    ]):
        with col:
            _metric(label, value, help=tip)


    seme = float((d.get("inputs") or {}).get("floc_added_ms_kg") or 0.0)
    if seme > 0.5:
        st.caption(f"Le calcul verse aussi {_fmt(seme, ' kg', 0)} de floc (matière sèche) au "
                   "démarrage. Ce floc n'est pas payé dans la marge : comptez-le si vous l'achetez.")


def _croissance_trop_belle(d: dict[str, Any], nom: str = "") -> None:
    c = ferme.controle_croissance(d["t"], d["w"] if d.get("w") is not None else [])
    if c and c["trop"]:
        st.warning((f"« {nom} » : " if nom else "") + ferme.texte_croissance(c),
                   icon=":material/trending_up:")


def _production(d: dict[str, Any]) -> None:
    _croissance_trop_belle(d)
    frame, s = d["frame"], d["stats"]
    if d["w"] is None:
        st.caption("Run sans poisson : pas de série de production.")
        return
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        _chart(frame, [("Poids moyen (g)", "w")], "Poids moyen par poisson",
               ylabel="g", height=300)
    with zone:
        _chart(frame, [("Effectif", "n"), ("Densité (kg/m³)", "density")],
               "Effectif et densité", ylabel="poissons / kg/m³",
               axis2=["Densité (kg/m³)"], ylabel2="kg/m³", height=300)
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        _chart(frame, [("Ingéré (kg/j)", "feed_rate")], "Ingéré journalier",
               ylabel="kg/j", area=True, height=300, fmt="%,.3f")
    with zone:
        _chart(frame, _series_presentes(frame, ("FCR distribué", "fcr_dist"),
                                        ("FCR ingéré", "fcr")), "FCR cumulé", ylabel="kg/kg",
               thresholds=((s.get("fcr_nominal", float("nan")), "FCR distribué final"),),
               height=300)

    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        cp = pd.DataFrame({"Origine": ["Plateau (besoin)", "CP servi (cycle)"],
                           "CP (%)": [s.get("cp_plateau_pct", np.nan),
                                      s.get("cp_feed_mean_pct", np.nan)]})
        _bar_chart(cp, "Origine", "CP (%)", "Protéines : besoin vs servi",
                   height=300, alt="Besoin protéique du plateau comparé au CP servi")
    with zone:
        rows = {"Poids final (g)": s.get("w_mean_g"), "Biomasse (kg)": s.get("biomass_kg"),
                "Aliment distribué (kg)": s.get("feed_nominal_kg"),
                "Aliment ingéré (kg)": s.get("feed_kg"),
                "Brouté (kg MS)": s.get("grazed_ms_kg"), "Morts (kg)": s.get("dead_kg"),
                "FCR bio": s.get("fcr_bio"), "FCR ingéré": s.get("fcr_eaten"),
                "FCR distribué": s.get("fcr_nominal")}
        with _panel("Indicateurs de production"):
            st.dataframe(pd.DataFrame({"Indicateur": list(rows),
                                       "Valeur": [_fmt(v, "", 3) for v in rows.values()]}),
                         hide_index=True, width="stretch",
                         alt="Indicateurs de production du cycle")
    gap = s.get("plateau_gap_pct")
    if gap is not None and np.isfinite(gap):
        verdict = ("protéine limitante sur ce cycle." if gap > 0
                   else "excès protéique : azote et coût sans gain.")
        st.caption(f"Écart plateau − servi : **{gap:+.1f} pt** — {verdict}")


_O2_SAT_STANDARD = 9.09     # mg/L : eau propre à 20 °C, base du SOTR des fabricants


def _besoin_oxygene(d: dict[str, Any], cfgp: dict[str, Any], o2_garde: float) -> dict[str, float] | None:
    """Besoin en oxygène du bassin et aérateur (SOTR, kW) qui le couvre en gardant ``o2_garde``.

    À chaque point : ce que l'air doit apporter (consommé − produit par les algues), ramené aux
    conditions standard (température, eau chargée, oxygène déjà dissous) comme dans le moteur.
    ``None`` si le résultat n'a pas les flux, ou si l'eau ne peut pas tenir ``o2_garde``."""
    g, frame, bio = d.get("gas") or {}, d["frame"], cfgp.get("bio") or {}
    if "o2_cons" not in g or not len(g["o2_cons"]):
        return None
    vol, ref = float(cfgp["volume_m3"]), BioParams()

    def b(nom: str) -> float:
        x = bio.get(nom)
        return float(getattr(ref, nom) if x is None else x)

    conso = np.asarray(g["o2_cons"], dtype=float) * vol / 24000.0          # kg O2/h, bassin
    prod = np.asarray(g["o2_prod"], dtype=float) * vol / 24000.0
    temp = np.asarray(frame["temp"], dtype=float)
    marge = np.asarray(frame["o2sat"], dtype=float) - o2_garde
    if float(marge.min()) <= 0.0:
        return None
    part = (b("alpha_aer") * np.exp(-b("alpha_tss_k") * np.asarray(frame["tss"], dtype=float))
            * b("theta_aer") ** (temp - 20.0) * marge / _O2_SAT_STANDARD)
    sotr = np.maximum(0.0, conso - prod) / part
    i, k = int(np.argmax(conso)), int(np.argmax(sotr))
    sae = float((cfgp.get("eco") or {}).get("sae_kgO2_kWh") or EcoParams().sae_kgO2_kWh)
    base = b("k_La_20") * _O2_SAT_STANDARD * vol / 1000.0
    return {"conso_max": float(conso[i]), "jour": float(d["t"][i]), "conso_moy": float(conso.mean()),
            "sotr": float(sotr[k]), "kw": float(sotr[k]) / sae, "sae": sae,
            "k_la": float(sotr[k]) * 1000.0 / (_O2_SAT_STANDARD * vol),
            "sotr_base": base, "kw_base": base / sae}


def _panneau_besoin_oxygene(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    def n(x: float, dec: int = 1) -> str:
        return f"{x:.{dec}f}".replace(".", ",")

    with _panel("Besoin du bassin en oxygène"):
        garde = st.number_input(
            "O₂ à garder au moment le plus chargé (mg/L)", 2.0, 6.0, 4.0, 0.5, key="besoin_o2_garde",
            help="Plus vous voulez garder d'oxygène dans l'eau, plus l'aérateur doit être fort. "
                 "Ce choix ne relance pas la simulation.")
        r = _besoin_oxygene(d, cfgp, garde)
        if r is None:
            st.caption("Besoin non calculable : flux d'oxygène absents de ce résultat, ou eau trop "
                       "chaude pour garder cet oxygène.")
            return
        cols = st.columns(4)
        with cols[0]:
            _metric("Besoin maximum", n(r["conso_max"]) + " kg O₂/h",
                    help=f"Ce que consomment poissons, floc et bactéries, au jour {r['jour']:.0f}. "
                         f"Moyenne du cycle : {n(r['conso_moy'])} kg O₂/h.")
        with cols[1]:
            _metric("Aérateur nécessaire", n(r["sotr"]) + " kg O₂/h",
                    help="SOTR à chercher sur la fiche du fabricant : transfert en eau propre à "
                         "20 °C. Il dépasse le besoin, car l'eau chaude, chargée et déjà oxygénée "
                         f"prend moins bien l'oxygène. Équivaut à un k_La de {n(r['k_la'])} par heure.")
        with cols[2]:
            _metric("Puissance nécessaire", n(r["kw"]) + " kW",
                    help=f"Avec un rendement de {n(r['sae'])} kg O₂/kWh (réglage « Rendement de "
                         "l'aérateur »).")
        with cols[3]:
            _metric("Aération de base", n(r["kw_base"]) + " kW",
                    help=f"Celle du scénario : {n(r['sotr_base'])} kg O₂/h en continu. Le modèle la "
                         "renforce quand l'O₂ passe sous la consigne.")
        st.caption("Besoin simulé, sans réserve : ajoutez une marge et un aérateur de secours, et "
                   "vérifiez avec un oxymètre, après les repas et en fin de nuit.")


def _oxygen(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    frame, diag = d["frame"], d["diag"]
    _chart(frame, [("O₂ dissous (mg/L)", "o2"), ("Saturation (%)", "o2pct")],
           "Oxygène dissous et saturation", ylabel="mg/L",
           axis2=["Saturation (%)"], ylabel2="%", height=340,
           thresholds=((3.0, "hypoxie 3,0"), (1.2, "anoxie 1,2")),
           windows=[(o[0], o[1], "panne") for o in d["outages"]],
           alt="Oxygène dissous et taux de saturation, seuils d'hypoxie et d'anoxie")
    _panneau_besoin_oxygene(d, cfgp)
    g = d["gas"]
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        if g:
            with _panel("Flux d'oxygène"):
                flux = pd.DataFrame({"t": d["t"],
                                     "Produit": g.get("o2_prod"),
                                     "Consommé": g.get("o2_cons"),
                                     "Apporté": g.get("o2_aer")})
                st.echarts_chart(_line(flux, [("Produit", "Produit"),
                                              ("Consommé", "Consommé"),
                                              ("Apporté", "Apporté")],
                                       ylabel="g O₂/m³/j", zoom=False),
                                 height=300, alt="Flux d'oxygène produits et consommés")
        else:
            with _panel("Flux d'oxygène"):
                st.caption("Flux gazeux indisponibles.")
    with zone:
        if g:
            with _panel("Carbone inorganique dissous"):
                dic = pd.DataFrame({"t": d["t"], "Produit": g.get("dic_prod"),
                                    "Consommé": g.get("dic_cons"),
                                    "Dégazé": g.get("dic_gas")})
                st.echarts_chart(_line(dic, [("Produit", "Produit"),
                                             ("Consommé", "Consommé"),
                                             ("Dégazé", "Dégazé")],
                                       ylabel="g C/m³/j", zoom=False),
                                 height=300, alt="Flux de carbone inorganique dissous")

    cols = st.columns(4)
    eco = d["eco"]
    with cols[0]:
        _metric("Énergie aération", _fmt(d["inputs"].get("kwh_aer"), " kWh"))
    with cols[1]:
        _metric("kWh / kg poisson", _fmt(eco.get("kwh_per_kg_fish"), "", 2))
    with cols[2]:
        _metric("O₂ minimum", _fmt(diag["min_o2"] if diag else None, "", 2))
    with cols[3]:
        _metric("O₂ moyen", _fmt(float(np.mean(frame["o2"])), "", 2))
    st.caption("L'énergie est une estimation (k_La, volume, renfort, rendement de l'aérateur), pas "
               "une mesure. Pompes et autres appareils non comptés.")


def _water(d: dict[str, Any]) -> None:
    frame = d["frame"]
    _chart(frame, [("TAN (mg N/L)", "tan"), ("NO₂ (mg N/L)", "no2"),
                   ("NH₃ libre (mg N/L)", "nh3")],
           "Azote ammoniacal et nitrite", ylabel="mg N/L (échelle log)", log=True,
           thresholds=((0.08, "alerte 0,08"), (0.15, "mortalité 0,15")), height=340,
           alt="TAN, nitrite et ammoniac libre en échelle logarithmique, seuils de toxicité")
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        _chart(frame, [("NO₃ (g N/m³)", "no3"), ("N dissous sans N₂ (g N/m³)", "tn")],
               "Nitrate et azote dissous", ylabel="g N/m³",
               axis2=["N dissous sans N₂ (g N/m³)"], ylabel2="g N/m³", height=300)
    with zone:
        _chart(frame, [("pH", "ph"), ("Température (°C)", "temp")], "pH et température",
               ylabel="pH", axis2=["Température (°C)"], ylabel2="°C",
               bands=((6.5, 9.0, "fenêtre nitrification"),), height=300)
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        # Repère d'alerte en mg CO2/L, ramené à l'unité de la courbe : × 12/44 (C dans CO2).
        co2_alerte = PilotConfig.co2_free_alert_mg_l * 12.011 / 44.009
        _chart(frame, [("CO₂ libre (g C/m³)", "co2"), ("CO₂ saturé (g C/m³)", "co2sat")],
               "CO₂ dissous", ylabel="g C/m³",
               thresholds=((co2_alerte, f"alerte {PilotConfig.co2_free_alert_mg_l:.0f} mg CO₂/L"
                                        f" ≈ {co2_alerte:.1f} g C/m³".replace(".", ",")),),
               height=300, alt="CO₂ libre et saturé, avec le repère d'alerte")
    with zone:
        po4_bas = PilotConfig.po4_min_alert          # mg P/L = g P/m³
        _chart(frame, [("Phosphate (g P/m³)", "po4"), ("Chlorures (g Cl/m³)", "cl")],
               "Phosphate et chlorures", ylabel="g P/m³",
               axis2=["Chlorures (g Cl/m³)"], ylabel2="g Cl/m³",
               thresholds=((po4_bas, f"minimum {po4_bas:g} mg P/L".replace(".", ",")),),
               height=300, alt="Phosphate et chlorures, avec le minimum de phosphate")
    _chart(frame, [("Alcalinité titrée (mg CaCO3/L)", "alk_caco3")],
           "Alcalinité titrée (comparable à une mesure de terrain)", ylabel="mg CaCO3/L",
           thresholds=((80.0, "alerte 80"),), height=280,
           alt="Alcalinité titrée du bassin, hors phosphate, avec le seuil d'alerte")


def _floc(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    frame = d["frame"]
    cible = cfgp.get("purge_tss_cible")
    _chart(frame, [("TSS (g MS/m³)", "tss")], "Solides en suspension",
           ylabel="g MS/m³",
           thresholds=tuple([(float(cible), f"cible {float(cible):.0f}")] if cible else [])
           + ((500.0, "branchies 500"),), height=320,
           alt="TSS du bassin, cible de purge et seuil de colmatage")
    _chart(frame, [("Hétérotrophes", "xh"), ("Substrat", "xs"), ("Algues", "xalg"),
                   ("EPS", "xeps"), ("Inertes", "xi")],
           "Composition particulaire (COD)", ylabel="g COD/m³", stack=True,
           area=True, height=320,
           alt="Composition du floc : hétérotrophes, substrat, algues, EPS et inertes")
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        _chart(frame, [("Minéraux (g/m³)", "xmin")], "Fraction minérale",
               ylabel="g/m³", height=280)
    with zone:
        _chart(frame, [("H₂S total (g S/m³)", "h2s"), ("H₂S libre (mg S/L)", "h2s_free"),
                       ("Sulfate (g S/m³)", "so4")],
               "Soufre et H₂S libre", ylabel="g S/m³",
               axis2=["Sulfate (g S/m³)"], ylabel2="g S/m³", height=280)
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        _chart(frame, [("Sédiment organique", "xsed"), ("Sédiment minéral", "xsedmin")],
               "Sédiment du fond (concentrations)", ylabel="g/m³", height=280)
    with zone:
        cible_ms = cfgp.get("sludge_target_ms_gMS_m2")
        _chart(frame, [("Charge totale fond (g MS/m²)", "xsed_ms_m2")],
               "Charge sédimentaire surfacique", ylabel="g MS/m²",
               thresholds=((float(cible_ms), f"cible {float(cible_ms):.0f} g MS/m²"),) if cible_ms else (),
               height=280)


MODES_CARBONE = {
    "continu": "Continu, réglé par le pilote",
    "quotidien": "Une fois par jour (méthode classique d'Avnimelech)",
    "tan": "Seulement quand le TAN dépasse le seuil",
}

_ACTION_LABELS = libelles.ACTIONS


def _journal_actions(detail: pd.DataFrame) -> None:
    """Résumé par type, journal allégé (une ligne par jour) ou complet, et détail d'une action."""
    quantites = [c for c in ("eau (m³)", "boues retirées (kg MS)", "produit (g)",
                             "quantité (kg)", "phosphore (g P)", "floc ajouté (kg MS)")
                 if c in detail]
    resume = (detail.groupby("action")
              .agg(**{"nombre": ("jour", "size"), "premier jour": ("jour", "min"),
                      "dernier jour": ("jour", "max"),
                      "décidé par": ("décidé par", lambda s: ", ".join(sorted(set(s))))},
                   **{f"total {c}": (c, lambda s: s.sum(min_count=1)) for c in quantites})
              .reset_index().dropna(axis=1, how="all"))
    with _panel("Résumé des actions", "Une ligne par type d'action : combien de fois, quand, "
                "qui l'a décidée et les quantités totales du cycle."):
        st.dataframe(resume, hide_index=True, width="stretch",
                     column_config={c: st.column_config.NumberColumn(format="%.4g")
                                    for c in resume.columns if c.startswith(("total", "premier",
                                                                             "dernier"))})

    types = sorted(detail["action"].unique())
    c1, c2 = st.columns([3, 2])
    choix = c1.multiselect("Actions à voir", types, default=types, key="act_types",
                           help="Choisissez seulement les actions qui vous intéressent.")
    vue_jour = c2.segmented_control(
        "Présentation", ["Une ligne par jour", "Toutes les lignes"],
        default="Une ligne par jour", key="act_vue",
        help="« Une ligne par jour » additionne ce qui s'est passé dans la journée (le carbone "
             "continu est noté plusieurs fois par jour). « Toutes les lignes » montre chaque "
             "apport avec son heure.") != "Toutes les lignes"
    sel = detail[detail["action"].isin(choix)]
    vue = (libelles.actions_par_jour(sel) if vue_jour else sel).dropna(axis=1, how="all")
    with _panel("Journal des actions", f"{len(vue)} ligne(s), dans l'ordre du temps. Jour 0 = "
                "mise en eau ; « décidé par » dit qui a pris la décision."):
        st.dataframe(vue, hide_index=True, width="stretch", height=360,
                     column_config={"jour": st.column_config.NumberColumn(
                         format="%d" if vue_jour else "%.2f")})
        st.download_button("Télécharger ce journal (CSV)", _csv(vue), "journal_actions.csv",
                           "text/csv", icon=":material/download:", key="act_csv")

    st.markdown("**Détail d'une action**")
    act = st.selectbox("Action à détailler", types, index=None, key="act_detail",
                       placeholder="Choisir une action pour voir tout son détail")
    if act is None:
        return
    lignes = detail[detail["action"] == act].dropna(axis=1, how="all")
    code = libelles.CODE_ACTION.get(act, "")
    st.info(f"**Pourquoi ?** {libelles.POURQUOI.get(code, 'Action du moteur.')}",
            icon=":material/lightbulb:")
    with st.container(horizontal=True):
        st.metric("Nombre de fois", len(lignes), border=True)
        st.metric("Premier jour", f"{lignes['jour'].min():.1f}", border=True)
        st.metric("Dernier jour", f"{lignes['jour'].max():.1f}", border=True)
        st.metric("Décidé par", ", ".join(sorted(set(lignes["décidé par"]))), border=True)
    qte = next((c for c in quantites if c in lignes), None)
    if qte is not None:
        par_jour = (lignes.assign(j=lignes["jour"].astype(float).floordiv(1).astype(int))
                    .groupby("j")[qte].sum().reset_index())
        _bar_chart(par_jour.rename(columns={"j": "jour"}), "jour", qte,
                   f"{act} : {qte} par jour", height=260, fmt="%,.3g")
    with _panel(f"Toutes les lignes « {act} »", f"{len(lignes)} ligne(s)."):
        st.dataframe(lignes, hide_index=True, width="stretch", height=300)


def _actions(d: dict[str, Any]) -> None:
    """Toutes les actions datées du cycle et les décisions continues du pilote."""
    detail = libelles.actions_detaillees(d["actions"])
    if detail.empty:
        st.info("Aucune action pendant ce cycle.", icon=":material/info:")
    else:
        _journal_actions(detail)
    pil = d.get("pilot") or {}
    if pil and len(pil.get("feed_frac", [])) == len(d["t"]):
        dfp = pd.DataFrame({"t": d["t"], "ration": pil["feed_frac"], "o2": pil["do_cible"],
                            "carbone": 100.0 * pil["carbon_scale"]})
        zone = st.container()     # un graphique par ligne, pleine largeur
        with zone:
            _chart(dfp, [("Ration appliquée (part de la table)", "ration")],
                   "Décision du pilote : ration", ylabel="part de la table", height=280,
                   alt="Ration appliquée par le pilote au cours du cycle")
        with zone:
            _chart(dfp, [("O₂ visé (mg/L)", "o2"), ("Carbone autorisé (%)", "carbone")],
                   "Décisions du pilote : O₂ visé et carbone", ylabel="mg/L",
                   axis2=["Carbone autorisé (%)"], ylabel2="%", height=280,
                   alt="Consigne d'oxygène et part du carbone autorisée par le pilote")


def _sans_pilote(d: dict[str, Any], params: dict[str, Any]) -> None:
    """Même scénario, pilote coupé : ce qui se passe si le pilote ne fonctionne pas."""
    pil = (params.get("sections") or {}).get("pilot") or {}
    if not pil.get("enabled", False):
        st.caption("Pilote coupé dans ce scénario (Expert › Pilote adaptatif) : la ration reste "
                   "celle choisie tout le cycle.")
        return
    ration = float(pil.get("feed_frac_base", 0.0))
    with _panel("Et si le pilote ne fonctionne pas ?",
                f"Votre ration ({ration:.2f} de la table) est la ration de base du pilote : il "
                "ne la dépasse jamais ; il la baisse seulement quand l'O₂, le NH₃, le NO₂, le "
                "H₂S ou les MES deviennent dangereux. Sans pilote, la ration reste fixe, le "
                "carbone n'est plus freiné quand la MES dépasse la cible et l'O₂ visé ne s'ajuste plus à la biomasse."):
        cle = f"sans_pilote::{st.session_state.get('_lancement_n', 0)}"
        if not st.session_state.get(cle):
            if st.button("Calculer sans le pilote", icon=":material/compare_arrows:",
                         help="Relance le même scénario, pilote coupé (même durée de calcul)."):
                st.session_state[cle] = True
                st.rerun()
            return
        p2 = copy.deepcopy(params)
        p2["sections"]["pilot"]["enabled"] = False
        try:
            d2, _ = _cached_simulate(p2, p2["yaml"], _yaml_signature(p2["yaml"]))
        except Exception as exc:
            st.error(f"Calcul sans pilote impossible : {type(exc).__name__}: {exc}",
                     icon=":material/error:")
            return
        s1, s2 = d["stats"], d2["stats"]
        lignes = [
            ("Poids final (g)", s1.get("w_mean_g"), s2.get("w_mean_g"), 1),
            ("Survie (%)", s1.get("survival_pct"), s2.get("survival_pct"), 1),
            ("FCR distribué", s1.get("fcr_nominal"), s2.get("fcr_nominal"), 3),
            ("FCR ingéré", s1.get("fcr_eaten"), s2.get("fcr_eaten"), 3),
            ("Aliment ingéré (kg)", s1.get("feed_kg"), s2.get("feed_kg"), 0),
            ("O₂ minimum (mg/L)", (d.get("diag") or {}).get("min_o2"),
             (d2.get("diag") or {}).get("min_o2"), 2),
            ("NH₃ libre maximum (mg N/L)", (d.get("diag") or {}).get("max_uia"),
             (d2.get("diag") or {}).get("max_uia"), 3),
            ("MES maximum (g/m³)", float(np.nanmax(d["tss"])), float(np.nanmax(d2["tss"])), 0),
            ((d["eco"].get("margin_label") or "Marge").capitalize(),
             d["eco"].get("net_margin"), d2["eco"].get("net_margin"), 0),
        ]
        st.dataframe(pd.DataFrame(
            [{"": nom, "Avec pilote": _fmt(a, "", n), "Sans pilote": _fmt(b, "", n)}
             for nom, a, b, n in lignes]), hide_index=True, width="stretch")
        f1, f2 = d["frame"], d2["frame"]
        if "w" in f1 and "w" in f2:
            dfw = pd.concat([f1[["t", "w"]].rename(columns={"w": "avec"}),
                             f2[["t", "w"]].rename(columns={"w": "sans"})]).sort_values("t")
            _chart(dfw, [("Avec pilote", "avec"), ("Sans pilote", "sans")],
                   "Poids moyen avec et sans pilote", ylabel="g", height=280,
                   alt="Poids moyen au cours du cycle, avec et sans pilote")
        st.caption("Les deux calculs partent des mêmes réglages ; seul le pilote change. "
                   "Un écart faible veut dire que le pilote a peu agi dans ce scénario.")


def _audit(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    s = d["stats"]
    coupes = {k: abs(float(x)) for k, x in (d.get("clipped_fish_flux") or {}).items()
              if abs(float(x)) > 1e-3}
    if coupes:
        st.warning("Des concentrations négatives ont été ramenées à zéro pendant le calcul ("
                   + ", ".join(f"{k} : {x:.3g} g" for k, x in coupes.items())
                   + "). C'est normal quand l'oxygène est épuisé ; sinon, prenez la précision "
                   "« Fine ».", icon=":material/rule:")
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        energy = pd.DataFrame({"Énergie": ["GE", "DE calculée", "DE utilisée", "NE"],
                               "MJ/kg": [s.get("ge_mj_kg"), s.get("de_calc_mj_kg"),
                                         s.get("de_mj_kg"), s.get("ne_mj_kg")]})
        _bar_chart(energy, "Énergie", "MJ/kg", "Énergie de l'aliment", height=280,
                   alt="Énergie brute, digestible et nette de l'aliment")
    with zone:
        dpde = pd.DataFrame({"Indicateur": ["DP/DE"], "g/MJ": [s.get("dp_de_g_mj")]})
        _bar_chart(dpde, "Indicateur", "g/MJ", "Protéines digestibles par MJ",
                   caption="Repères 17 et 22 g/MJ", height=280,
                   alt="Protéines digestibles par mégajoule d'énergie digestible")
    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        ne_on = bool(s.get("ne_on"))
        maint_val = s.get("maint_real_kj_kg08_d")
        if maint_val is None:
            maint_val = s.get("fhp_kj_kg08_d") if ne_on else s.get("maint_kj_kg08_d")
        maint = pd.DataFrame({"Indicateur": ["Entretien réel"],
                              "kJ/kg⁰·⁸/j": [maint_val]})
        _bar_chart(maint, "Indicateur", "kJ/kg⁰·⁸/j", "Entretien énergétique",
                   caption="Repères NE 25 et 60 (à 28 °C)" if ne_on else "Repères DE 56 et 89 (à 28 °C)",
                   height=260)
    with zone:
        gain = pd.DataFrame({"Origine": ["ed_inc", "gain attendu"],
                             "kJ/g": [s.get("ed_inc_kj_g"), s.get("ed_gain_expected_kj_g")]})
        _bar_chart(gain, "Origine", "kJ/g", "Énergie du gain", height=260)

    cols = st.columns(5)
    for col, (label, value, tip) in zip(cols, [
        ("NE active", "oui" if s.get("ne_on") else "non", "Énergie nette du modèle"),
        ("Écart ed_inc", _fmt(s.get("ed_inc_gap_pct"), " %"), "vs composition corporelle"),
        ("Azote excrété", _fmt(s.get("n_excr_mg_kg08_d"), "", 1), "mg N/kg⁰·⁸/j"),
        ("CP ingéré", _fmt(s.get("cp_feed_mean_pct"), " %"), "Moyenne du cycle"),
        ("Plateau CP", _fmt(s.get("cp_plateau_pct"), " %"), "Besoin protéique"),
    ]):
        with col:
            _metric(label, value, help=tip)

    zone = st.container()     # un graphique par ligne, pleine largeur
    with zone:
        drift = pd.DataFrame({"Élément": list(d["drift"]),
                              "Drift": [max(float(v), 1e-18) for v in d["drift"].values()]})
        _bar_chart(drift, "Élément", "Drift", "Bilan élémentaire (drift)",
                   caption="Comptabilité interne, pas une preuve physique. ≤ 1e-11 attendu.",
                   log=True, height=280, fmt="scientific")
    with zone:
        if d["actions"]:
            counts = (libelles.actions_fr(d["actions"]).groupby("action").size()
                      .reset_index(name="nombre").rename(columns={"action": "Action"}))
            _bar_chart(counts, "Action", "nombre", "Actions du moteur",
                       horizontal=True, height=280, fmt="%,d")
        else:
            with _panel("Actions du moteur"):
                st.caption("Aucune action journalisée.")

    with st.container(border=True):
        st.markdown("**Solveur et résidus**")
        c1, c2 = st.columns(2)
        with c1:
            st.dataframe(pd.DataFrame({"Indicateur": list(d["solver"]),
                                       "Valeur": list(d["solver"].values())}),
                         hide_index=True, width="stretch",
                         alt="Statistiques du solveur")
        with c2:
            st.dataframe(pd.DataFrame({"Élément": list(d["closure"]),
                                       "Résidu final": [f"{v:.2e}"
                                                        for v in d["closure"].values()]}),
                         hide_index=True, width="stretch",
                         alt="Résidus de fermeture élémentaire")

    _probiotic_panel(d)

    if d["diag"] and d["diag"]["recs"]:
        with _panel("Recommandations du pilote"):
            for rec in d["diag"]["recs"]:
                st.markdown(f"- {rec}")

    eco = d["eco"]
    tous = eco.get("costs", {})
    par_aliment = {f"Aliment : {k[5:]}": v for k, v in tous.items() if k.startswith("feed:")}
    costs = {k: v for k, v in tous.items() if not k.startswith("feed:")}
    if par_aliment:                       # programme d'aliments : un poste par produit
        costs.pop("feed", None)
        costs = {**par_aliment, **costs}
    if costs:
        table = pd.DataFrame({"Poste": [journal_eco.POSTES.get(k, k) for k in costs], "Coût": list(costs.values())})
        _bar_chart(table, "Poste", "Coût", f"Postes de coût ({libelle_monnaie(d['meta'].get('monnaie'))})",
                   horizontal=True,
                   height=60 + 30 * len(costs), fmt="%,.0f",
                   alt="Coût du cycle par poste")
    ins = eco.get("inputs", {})
    if float(ins.get("probiotic_unit_price") or 0.0) > 0.0 and not ins.get("probiotic_used"):
        st.caption("Le prix du probiotique est saisi, mais ce scénario n'utilise pas de probiotique : "
                   "son coût n'est donc pas compté. Cochez « Probiotique entretenu » dans les réglages "
                   "(section Probiotique, rôles chercheur et admin) puis relancez la simulation.")


def _probiotic_panel(d: dict[str, Any]) -> None:
    s = d["stats"]
    doses = [a for a in d["actions"] if a.get("kind") == "probiotic"]
    with st.container(border=True):
        st.markdown("**Probiotique**")
        niveaux = np.asarray(d["probiotic"], dtype=float)
        entretenu = (not doses and len(niveaux) > 0 and np.isfinite(niveaux[0])
                     and niveaux[0] > BioParams().probiotic_ref_cfu * 1.0001
                     and float(np.nanmin(niveaux)) == float(np.nanmax(niveaux)))
        if not doses and not entretenu:
            st.caption("Pas de probiotique dans ce scénario.")
            return
        if entretenu:
            c1, c2, c3 = st.columns(3)
            with c1:
                _metric("Mode", "Entretenu", help="Effet maintenu tout le cycle")
            with c2:
                _metric("Protection NH₃", _fmt(100.0 * float(s.get("probiotic_uia_protection") or 0.0), " %", 0),
                        help="Baisse de la mortalité due au NH₃ libre")
            with c3:
                _metric("Poissons épargnés", _fmt(s.get("probiotic_saved_fish"), "", 0),
                        help="Mortalité due au NH₃ évitée grâce à la protection")
            st.caption("D'après la littérature (Liao 2023, Zabidi 2021, Oliveira 2025, Maas 2021) : "
                       "pas d'effet significatif sur la survie ni la croissance en biofloc stable, "
                       "mais une meilleure résistance aux crises (NH₃, pathogènes). Si « Poissons "
                       "épargnés » vaut 0, le NH₃ n'a jamais atteint le seuil de mortalité : c'est "
                       "attendu dans un bassin bien conduit.")
            return
        zone = st.container()     # un graphique par ligne, pleine largeur
        with zone:
            st.echarts_chart(_line(d["frame"], [("Probiotique (UFC/mL)", "probiotic")],
                                   ylabel="UFC/mL (échelle log)", log=True, zoom=False,
                                   fmt="%.2e"),
                             height=240, alt="Niveau de probiotique dans l'eau au cours du cycle")
        with zone:
            c1, c2 = st.columns(2)
            with c1:
                _metric("Doses", f"{len(doses)}",
                        help="Doses programmées dans le fichier de scénario")
                _metric("Poissons épargnés", _fmt(s.get("probiotic_saved_fish"), "", 0),
                        help="Mortalité due au NH₃ évitée grâce à la protection")
            with c2:
                _metric("Protection NH₃", _fmt(100.0 * float(s.get("probiotic_uia_protection") or 0.0), " %", 0),
                        help="À pleine dose ; baisse avec le niveau dans l'eau")
                _metric("Bactéries", "+24 % max", help="Vitesse de croissance des hétérotrophes à 10⁸ UFC/mL")
        st.caption("D'après la littérature (Liao 2023, Zabidi 2021, Oliveira 2025, Maas 2021) : pas d'effet "
                   "significatif sur la survie ni la croissance en biofloc stable, mais une meilleure "
                   "résistance aux crises (NH₃, pathogènes). Si « Poissons épargnés » vaut 0, le NH₃ "
                   "n'a jamais atteint le seuil de mortalité : c'est attendu dans un bassin bien conduit.")


def _field_checklist() -> None:
    """Onglet Check-list Terrain : relie les observations opérateur à advisor.py."""
    st.markdown("**Audit des observations terrain (hors capteurs du simulateur)**")
    st.caption("Pendant la tournée du bassin, cochez ce que vous constatez : les actions à "
               "faire tout de suite s'affichent en bas de la page. Cette liste n'est liée à "
               "aucun bassin et rien n'y est enregistré ; pour garder une trace, notez les "
               "mesures dans la page Saisie terrain.")

    with st.container(border=True):     # une catégorie sous l'autre
        st.markdown("**1. Matériel et eau brute**")
        blower_hi = st.checkbox("Pression soufflante haute / colmatage")
        dead_zones = st.checkbox("Zones mortes visibles dans le bassin")
        gen_ok = st.checkbox("Groupe électrogène & ATS OK", True)
        o2_ok = st.checkbox("O₂ de secours disponible", True)
        probes_ok = st.checkbox("Sondes pH / O₂ étalonnées", True)
        cl_raw = st.number_input("Chlore eau brute (mg/L)", 0.0, 5.0, 0.0, 0.05)
        leak = st.checkbox("Fuite géomembrane suspectée")
    with st.container(border=True):     # une catégorie sous l'autre
        st.markdown("**2. Floc et microscopie**")
        imhoff = st.number_input("Cône d'Imhoff (mL/L)", 0.0, 120.0, 25.0, 1.0)
        floc_col = st.selectbox("Couleur du floc", ["brown", "green", "dark_grey"],
                                format_func=lambda x: {"brown": "Brun/doré (sain)",
                                                       "green": "Vert (algues)",
                                                       "dark_grey": "Gris/noir (anoxie)"}[x])
        odor_h2s = st.checkbox("Odeur d'œuf pourri (H₂S)")
        foam = st.checkbox("Mousse blanche épaisse tenace")
        bulking = st.checkbox("Bulking filamenteux au microscope")
    with st.container(border=True):     # une catégorie sous l'autre
        st.markdown("**3. Santé et biosécurité**")
        mort_pct = st.number_input("Mortalité du jour (%)", 0.0, 20.0, 0.0, 0.1)
        piping = st.checkbox("Pipage en surface / nage erratique")
        exopht = st.checkbox("Exophtalmie / ulcères cutanés")
        gills = st.checkbox("Branchies pâles ou brunes")
        parasites = st.checkbox("Parasites au frottis (Trichodina...)")
        biosec = st.checkbox("Écart biosécurité (pédiluve/matériel)")
    with st.container(border=True):     # une catégorie sous l'autre
        st.markdown("**4. Aliment et récolte**")
        refusal = st.checkbox("Refus alimentaires observés")
        mold = st.checkbox("Aliment moisi ou rance")
        cv_pct = st.number_input("CV des tailles (%)", 0.0, 80.0, 15.0, 1.0)
        geosmin = st.checkbox("Goût de vase (géosmine) pré-récolte")

    obs = FarmCheckInput(
        blower_pressure_high=blower_hi, dead_zones_observed=dead_zones,
        generator_ats_ok=gen_ok, backup_o2_ok=o2_ok, probes_calibrated_ok=probes_ok,
        raw_water_chlorine_mg_l=cl_raw, liner_leak_suspected=leak,
        imhoff_ml_l=imhoff, floc_color=floc_col, rotten_egg_odor=odor_h2s,
        heavy_white_foam=foam, filamentous_bulking=bulking,
        daily_mortality_pct=mort_pct, abnormal_swimming_or_piping=piping,
        exophthalmia_or_ulcers=exopht, pale_or_brown_gills=gills,
        parasites_on_smear=parasites, biosecurity_breach=biosec,
        feed_refusal_observed=refusal, feed_mold_or_rancid=mold,
        size_cv_pct=cv_pct, off_flavor_geosmin=geosmin,
    )
    alerts = audit_farm_observations(obs)
    if alerts:
        for al in alerts:
            st.error(al, icon=":material/warning:")
    else:
        st.success("Contrôles terrain conformes : aucune anomalie signalée.", icon=":material/check_circle:")


def _export(d: dict[str, Any], cfgp: dict[str, Any], cfg_hash: str,
            params: dict[str, Any]) -> None:
    csv_b = _csv_bytes(d)
    json_b = _json_bytes(d, cfgp)
    yaml_txt = yaml.safe_dump(cfgp, allow_unicode=True, sort_keys=False)
    md_txt = _md_bytes(d, cfgp)

    left, right = st.columns(2)
    with left:
        st.download_button("Séries temporelles (CSV)", csv_b,
                           f"bftsim3_series_{cfg_hash}.csv", "text/csv",
                           icon=":material/table_view:", width="stretch")
        st.download_button("Rapport complet (JSON)", json_b,
                           f"bftsim3_rapport_{cfg_hash}.json", "application/json",
                           icon=":material/data_object:", width="stretch")
    with right:
        st.download_button("Scénario rechargeable (YAML)",
                           yaml.safe_dump({"schema": SCENARIO_SCHEMA, "name": f"export {cfg_hash}",
                                           "params": _plain(params)},
                                          allow_unicode=True, sort_keys=False).encode("utf-8"),
                           f"scenario_{cfg_hash}.yaml", "text/yaml",
                           icon=":material/save:", width="stretch",
                           help='À copier dans le dossier « scenarios » pour le retrouver dans'
                                ' la liste.')
        st.download_button("Configuration complète (lecture seule)",
                           yaml_txt.encode("utf-8"),
                           f"bftsim3_config_{cfg_hash}.yaml", "text/yaml",
                           icon=":material/settings:", width="stretch",
                           help="Tous les paramètres du moteur, pour archive. Pas rechargeable.")
        st.download_button("Synthèse (Markdown)", md_txt.encode("utf-8"),
                           f"bftsim3_synthese_{cfg_hash}.md", "text/markdown",
                           icon=":material/description:", width="stretch")

    st.caption("Le CSV contient les 40 états, les dérivés (TSS, NH₃ libre, H₂S libre, "
               "charge sédimentaire, saturation) et les séries de production.")
    with st.expander("Aperçu du CSV", icon=":material/table_view:"):
        st.dataframe(pd.DataFrame(_csv_columns(d)).head(8), width="stretch",
                     alt="Aperçu des huit premières lignes du CSV")
    with st.expander("Configuration complète (lecture seule)", icon=":material/settings:"):
        st.code(yaml_txt, language="yaml")


# --------------------------------------------------------------------------- exports
def _csv_columns(d: dict[str, Any]) -> dict[str, Any]:
    cols: dict[str, Any] = {"Jour": d["t"], "pH": d["ph"]}
    cols.update({libelles.ETATS.get(k, k): v for k, v in d["states"].items()})
    cols.update({"MES (g MS/m³)": d["tss"], "Ammoniac libre NH3 (mg N/L)": d["uia"],
                 "H2S libre (mg S/L)": d["h2s_free"],
                 "Boue au fond (g MS/m²)": d["xsed_ms_m2"],
                 "O2 à saturation (mg/L)": d["o2sat"], "CO2 libre (g C/m³)": d["co2free"],
                 "CO2 à saturation (g C/m³)": d["co2sat"], "Azote dissous sans N2 (g N/m³)": d["tn"]})
    for key, name in (("w", "Poids moyen (g)"), ("biomass", "Biomasse (kg)"),
                      ("n", "Nombre de poissons"), ("feed_kg", "Aliment ingéré cumulé (kg)"),
                      ("fcr", "FCR cumulé"), ("feed_rate", "Aliment ingéré (kg/j)"),
                      ("ration_kg", "Aliment distribué cumulé (kg)"),
                      ("fcr_dist", "FCR distribué cumulé"),
                      ("density", "Densité (kg/m³)")):
        if d.get(key) is not None:          # absent d'un ancien résultat enregistré
            cols[name] = d[key]
    if d.get("probiotic") is not None:
        cols["Probiotique (UFC/mL)"] = d["probiotic"]
    tranches = d.get("meta", {}).get("tranches") or []
    if tranches and d["w"] is not None:                    # aliment donné à chaque instant
        cols["Aliment"] = [next((nom for nom, w_max in tranches if w <= w_max), tranches[-1][0])
                           for w in np.asarray(d["w"], dtype=float)]
    return cols


def _csv_bytes(d: dict[str, Any]) -> bytes:
    return pd.DataFrame(_csv_columns(d)).to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")


def _json_bytes(d: dict[str, Any], cfgp: dict[str, Any]) -> bytes:
    payload = {
        "meta": d["meta"], "fish_stats": d["stats"], "economics": d["eco"],
        "inputs": d["inputs"], "diagnostic": d["diag"], "solver": d["solver"],
        "drift": d["drift"], "closure": d["closure"], "warnings": d["warnings"],
        "clipped_fish_flux": d.get("clipped_fish_flux", {}),
        "actions": libelles.actions_fr(d["actions"]).to_dict("records"),
        "outages": d["outages"], "bilans": _bilans(d, cfgp),
        "config": cfgp,
    }
    return json.dumps(_plain(payload), ensure_ascii=False, indent=2).encode("utf-8")


def _md_bytes(d: dict[str, Any], cfgp: dict[str, Any]) -> str:
    s, eco, diag = d["stats"], d["eco"], d["diag"]
    lines = ["# BFTSim v2 — synthèse de run", "",
             f"- Durée : {d['meta']['duration_d']:.0f} j "
             f"({d['meta']['n_ts']} points, {d['meta']['elapsed_s']:.2f} s de calcul)",
             f"- Config : volume {cfgp.get('volume_m3')} m³, "
             f"{cfgp.get('n_fish'):.0f} poissons, poids initial {cfgp.get('w0_g')} g, "
             f"{cfgp.get('t_c')} °C",
             f"- Purge TSS : {cfgp.get('purge_tss_cible')} g MS/m³ "
             f"tous les {cfgp.get('purge_interval_d')} j",
             f"- Curage sédiment : COD={cfgp.get('sludge_target_gCOD_m2')} g COD/m², "
             f"MS={cfgp.get('sludge_target_ms_gMS_m2')} g MS/m² "
             f"tous les {cfgp.get('sludge_interval_d')} j", "",
             "## Production", "",
             "| Indicateur | Valeur |", "|---|---:|",
             f"| Poids final | {_fmt(s.get('w_mean_g'), ' g')} |",
             f"| Biomasse | {_fmt(s.get('biomass_kg'), ' kg')} |",
             f"| Survie | {_fmt(s.get('survival_pct'), ' %')} |",
             f"| FCR distribué | {_fmt(s.get('fcr_nominal'), '', 3)} |",
             f"| FCR ingéré | {_fmt(s.get('fcr_eaten'), '', 3)} |",
             f"| CP servi / plateau | {_fmt(s.get('cp_feed_mean_pct'), ' %')} / "
             f"{_fmt(s.get('cp_plateau_pct'), ' %')} |", "",
             "## Eau", "",
             "| Indicateur | Valeur |", "|---|---:|",
             f"| O₂ min | {_fmt(diag['min_o2'] if diag else None, '', 2)} mg/L |",
             f"| NH₃ libre max | {_fmt(diag['max_uia'] if diag else None, '', 3)} mg N/L |",
             f"| NO₂ max | {_fmt(diag['max_no2'] if diag else None, '', 2)} mg N/L |",
             f"| H₂S total max | {_fmt(diag['max_h2s'] if diag else None, '', 3)} mg S/L |",
             f"| H₂S libre max | {_fmt(diag.get('max_h2s_free') if diag else None, '', 3)} mg S/L |",
             f"| TSS max | {_fmt(np.nanmax(d['tss']), '', 0)} g MS/m³ |", "",
             "## Bilans matière et intrants", "",
             "| Grandeur | Valeur |", "|---|---:|",
             *[f"| {k} | {_fmt(v, '', 3)} |" for k, v in _bilans(d, cfgp).items()], "",
             "La croissance attribuée au floc est une estimation (part de l'énergie "
             "digestible), pas une mesure.", "",
             "## Économie", "",
             f"- Monnaie : {libelle_monnaie(d['meta'].get('monnaie'))}",
             f"- Chiffre d'affaires : {_fmt(eco.get('revenue'), '', 0)}{_m(d)}",
             f"- Coût total : {_fmt(eco.get('total_cost'), '', 0)}{_m(d)}",
             f"- {eco.get('margin_label', 'Marge')} : {_fmt(eco.get('net_margin'), '', 0)}{_m(d)}",
             *[f"- Coût {k[5:]} : {_fmt(v, '', 0)}{_m(d)}"
               for k, v in (eco.get("costs") or {}).items() if k.startswith("feed:")],
             f"- kWh/kg : {_fmt(eco.get('kwh_per_kg_fish'), '', 2)}", "",
             "## Réserves", "",
             "Simulation, pas une mesure : une cohorte agrégée, oxygène dissous résultat "
             "et non consigne. Le drift est une comptabilité interne."]
    if d["warnings"]:
        lines += ["", "## Avertissements", ""] + [f"- {w}" for w in d["warnings"]]
    if diag and diag["recs"]:
        lines += ["", "## Recommandations du pilote", ""] + \
                 [f"- {r}" for r in diag["recs"]]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------- page
def _carbone_jamais_donne(d: dict[str, Any], params: dict[str, Any]) -> str:
    """Texte si le carbone « quand le TAN dépasse le seuil » n'a jamais été apporté."""
    eng = params.get("engine_opts") or {}
    if (eng.get("carbon_mode") != "tan" or eng.get("carbone_impose_kg_j") is not None
            or float((d.get("inputs") or {}).get("carbon_product_g") or 0.0) > 0.0):
        return ""
    seuil = f"{float(eng.get('carbon_tan_seuil') or ScenarioConfig().carbon_tan_seuil):g}"
    return (f"Aucun carbone ajouté pendant ce cycle : aux contrôles du jour, le TAN n'a jamais "
            f"dépassé {seuil.replace('.', ',')} mg N/L, ou le pilote a coupé le carbone. La "
            "source de carbone, son prix et le ratio C:N n'ont donc rien changé. Pour en donner "
            "régulièrement, choisissez l'apport continu ou une fois par jour.")


def _dashboard(d: dict[str, Any], cfgp: dict[str, Any], params: dict[str, Any]) -> None:
    _kpis(d, cfgp)
    if _carbone_jamais_donne(d, params):
        st.info(_carbone_jamais_donne(d, params), icon=":material/info:")
    tabs = st.tabs(["Synthèse", "Production", "Oxygène", "Eau & azote",
                    "Floc & solides", "Actions", "Audit", "Terrain", "Export"],
                   key="vues", on_change="rerun")
    flags = [t.open for t in tabs]
    if all(f is None for f in flags):
        flags = [i == 0 for i in range(len(tabs))]
    for tab, is_open in zip(tabs, flags):
        if not is_open:
            continue
        with tab:
            if tab is tabs[0]:
                _overview(d, cfgp)
            elif tab is tabs[1]:
                _production(d)
            elif tab is tabs[2]:
                _oxygen(d, cfgp)
            elif tab is tabs[3]:
                _water(d)
            elif tab is tabs[4]:
                _floc(d, cfgp)
            elif tab is tabs[5]:
                _actions(d)
                _sans_pilote(d, params)
            elif tab is tabs[6]:
                _audit(d, cfgp)
            elif tab is tabs[7]:
                _field_checklist()
            else:
                digest = hashlib.sha256(
                    json.dumps(_plain(params), sort_keys=True,
                               ensure_ascii=False).encode("utf-8")).hexdigest()[:10]
                _export(d, cfgp, digest, params)


@st.cache_data(show_spinner=False)
def _catalogue_tables() -> dict[str, pd.DataFrame]:
    return {k: pd.DataFrame(v) for k, v in cat.toutes_les_tables().items()}


def _csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False, sep=";").encode("utf-8-sig")


_COLONNES_FR = {
    "cle_yaml": "Clé YAML", "parametre": "Paramètre", "section": "Section", "defaut": "Défaut",
    "defaut_initial": "Valeur initiale", "plage_min": "Min", "plage_max": "Max",
    "source_plage": "Origine de la plage", "role": "Rôle", "effet_mesure": "Effet mesuré",
    "description": "Description", "utilise": "Lu par le modèle", "type": "Type",
    "ecart_g": "Écart de poids (g)", "poids_bas_g": "Poids au bas de la plage (g)",
    "poids_haut_g": "Poids au haut de la plage (g)", "remarque": "Remarque",
    "kind": "Code de l'action", "unite": "Unité", "groupe": "Groupe",
}


def _colonnes_fr(df: pd.DataFrame) -> pd.DataFrame:
    """Noms de colonnes en français pour l'affichage et les exports."""
    return df.rename(columns=_COLONNES_FR)


def _guide_page() -> None:
    """Référence en mots simples : rôles, pages, actions, pilote, bonnes pratiques, lexique."""
    st.title("Guide d'utilisation", icon=":material/help:", anchor=False)
    st.caption("Tout ce qu'il faut pour utiliser l'application, en mots simples. Ouvrez une "
               "partie, ou cherchez un mot. Le même guide se télécharge en page HTML pour le "
               "lire hors ligne ou l'imprimer.")
    parties = guide.sections()
    c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
    mot = c1.text_input("Chercher dans le guide", placeholder="Ex. purge, FCR, calage, pilote…",
                        key="guide_mot").strip().lower()
    c2.download_button("Télécharger (HTML)", guide.en_html(), "guide_bftsim.html",
                       "text/html", icon=":material/download:", width="stretch")
    if mot:
        trouve = False
        for titre, corps in parties:
            blocs = [b for b in re.split(r"\n(?=### )|\n\n", corps) if mot in b.lower()]
            if blocs:
                trouve = True
                with st.container(border=True):
                    st.markdown(f"**{titre}**")
                    st.markdown("\n\n".join(blocs))
        if not trouve:
            st.info(f"« {mot} » n'apparaît pas dans le guide.", icon=":material/search_off:")
        return
    for k, (titre, corps) in enumerate(parties):
        with st.expander(titre, expanded=k == 0):
            st.markdown(corps)


def _limites_page() -> None:
    """Ce que le modèle ne sait pas : même liste que l'app mobile."""
    st.title("Ce que le modèle ne sait pas", icon=":material/report:", anchor=False)
    st.caption("À lire avant de décider avec un chiffre de cette application.")
    for titre, texte in limites.LIMITES:
        with st.container(border=True):
            st.markdown(f"**{titre}**")
            st.markdown(texte)


def _catalogue_page() -> None:
    """Tout ce qui est réglable, activable, enregistré ou produit par le simulateur."""
    st.title("Catalogue du simulateur", anchor=False)
    st.caption("Lu directement dans le code : il reste complet quand le modèle change. "
               "Les plages « exploratoires » ne sont PAS validées ; seules celles du tableau "
               "de bord et de l'étude de sensibilité ont été choisies ou testées.")
    t = _catalogue_tables()
    par = t["parametres"]
    with st.container(horizontal=True):
        st.metric("Paramètres", len(par), border=True)
        st.metric("Interrupteurs on/off", int((par["type"] == "on/off").sum()), border=True)
        st.metric("Dispositifs activables", len(t["dispositifs"]), border=True)
        st.metric("Types d'action", len(t["actions"]), border=True)
        st.metric("Effets mesurés", int((par["effet_mesure"] != "").sum()), border=True)
    onglets = st.tabs(["Paramètres", "Interrupteurs et dispositifs", "Actions",
                       "Entrées (état initial)", "Sorties", "Effets mesurés"])
    with onglets[0]:
        with st.container(horizontal=True):
            texte = st.text_input("Rechercher", placeholder="nom ou description, ex. O2, ration…")
            sections = st.multiselect("Sections", sorted(par["section"].unique()))
            roles = st.multiselect("Rôle", sorted(par["role"].unique()))
            types = st.multiselect("Type", sorted(par["type"].unique()))
        seul_effet = st.toggle("Seulement les paramètres dont l'effet a été mesuré")
        vue = par
        if texte:
            m = (vue["parametre"].str.contains(texte, case=False, regex=False)
                 | vue["description"].str.contains(texte, case=False, regex=False))
            vue = vue[m]
        if sections:
            vue = vue[vue["section"].isin(sections)]
        if roles:
            vue = vue[vue["role"].isin(roles)]
        if types:
            vue = vue[vue["type"].isin(types)]
        if seul_effet:
            vue = vue[vue["effet_mesure"] != ""]
        st.caption(f"{len(vue)} paramètre(s) sur {len(par)}.")
        st.dataframe(
            vue.drop(columns=["groupe"]), hide_index=True, width="stretch", height=520,
            column_config={
                "cle_yaml": st.column_config.TextColumn("Clé YAML", pinned=True),
                "parametre": None, "section": st.column_config.TextColumn("Section"),
                "defaut": "Défaut", "plage_min": "Min", "plage_max": "Max",
                "source_plage": "Origine de la plage", "role": "Rôle",
                "effet_mesure": st.column_config.TextColumn("Effet mesuré (180 j)", width="large"),
                "description": st.column_config.TextColumn("Description", width="large"),
                "utilise": "Lu par le modèle",
            })
        st.download_button("Télécharger (CSV)", _csv(vue), "catalogue_parametres.csv",
                           "text/csv", icon=":material/download:")
    with onglets[1]:
        st.markdown("**Dispositifs à activer dans le scénario YAML**")
        st.dataframe(_colonnes_fr(t["dispositifs"]), hide_index=True, width="stretch",
                     column_config={"yaml": st.column_config.TextColumn("Écriture YAML", width="large")})
        st.markdown("**Tous les interrupteurs on/off des classes de paramètres**")
        st.dataframe(_colonnes_fr(par[par["type"] == "on/off"][["cle_yaml", "defaut", "role",
                                                                 "description"]]),
                     hide_index=True, width="stretch")
    with onglets[2]:
        st.caption("Chaque action du moteur est notée avec son jour dans le journal des "
                   "actions (onglet Actions d'une simulation). Les décisions continues du "
                   "pilote sont tracées dans le même onglet.")
        st.dataframe(_colonnes_fr(t["actions"]), hide_index=True, width="stretch")
    with onglets[3]:
        st.caption("Clés de la section `init:` du YAML ; une valeur absente prend le défaut.")
        st.dataframe(_colonnes_fr(t["entrees"]), hide_index=True, width="stretch", height=520)
    with onglets[4]:
        st.dataframe(_colonnes_fr(t["sorties"]), hide_index=True, width="stretch", height=520)
    with onglets[5]:
        eff = pd.DataFrame([
            {"parametre": k, "bas": v[0], "haut": v[1], "poids_bas_g": v[2], "poids_haut_g": v[3],
             "ecart_g": abs(v[3] - v[2]), "remarque": v[4]}
            for k, v in cat.SENSIBILITE.items()]).sort_values("ecart_g", ascending=False)
        st.caption("Étude de sensibilité, un paramètre à la fois, 180 j, programme d'aliments FAO, "
                   f"référence {cat.SENSIBILITE_REF['poids_g']:.0f} g. "
                   "Les paramètres « à caler » pèsent autant que les choix de conduite.")
        _bar_chart(eff, "parametre", "ecart_g", "Écart de poids final entre bas et haut (g)",
                   horizontal=True, height=420, fmt="%,.0f")
        st.dataframe(_colonnes_fr(eff), hide_index=True, width="stretch")
    st.divider()
    with st.container(horizontal=True):
        for nom, df in t.items():
            st.download_button(f"{nom} (CSV)", _csv(_colonnes_fr(df)), f"catalogue_{nom}.csv",
                               "text/csv",
                               icon=":material/download:")


# --------------------------------------------------------------------------- accès
def _auth_configuree() -> bool:
    """Vrai si ``.streamlit/secrets.toml`` contient une section ``[auth]`` (connexion OIDC)."""
    try:
        return "auth" in st.secrets
    except Exception:  # pas de fichier de secrets
        return False


def _fournisseurs() -> list[str]:
    """Fournisseurs nommés ([auth.google], [auth.microsoft]…) ; vide = un seul, sans nom."""
    try:
        return [k for k, v in st.secrets["auth"].items() if hasattr(v, "keys")]
    except Exception:
        return []


def _role_local() -> str:
    role = os.environ.get("BFTSIM_ROLE_LOCAL", "admin").strip().lower()
    return role if role in store.ROLES else "admin"


def _identite() -> tuple[str, str] | None:
    """(email, rôle) de la personne connectée, ou None après avoir affiché l'écran d'accès.

    Sans section ``[auth]`` dans les secrets, l'application est en **mode local** : pas de
    connexion, rôle donné par ``BFTSIM_ROLE_LOCAL`` (admin par défaut). Ce mode est fait pour un
    poste personnel ; il ne protège rien s'il est exposé sur un réseau.
    """
    if not _auth_configuree():
        if os.environ.get("BFTSIM_EXIGER_CONNEXION", "0").strip() == "1":
            st.title("BFTSim", icon=":material/water_drop:", anchor=False)
            st.error("**Connexion non configurée.** Ce serveur exige une connexion "
                     "(`BFTSIM_EXIGER_CONNEXION=1`) mais `.streamlit/secrets.toml` n'a pas de "
                     "section `[auth]`. L'administrateur doit la remplir (voir "
                     "MISE_EN_SERVICE.md), ou mettre `BFTSIM_EXIGER_CONNEXION=0` pour un essai "
                     "sur un poste isolé.", icon=":material/lock:")
            return None
        return "local", _role_local()
    if not st.user.get("is_logged_in", False):
        st.title("BFTSim", icon=":material/water_drop:", anchor=False)
        st.write("Connectez-vous pour accéder au simulateur.")
        noms = _fournisseurs()
        for nom in noms or [""]:
            st.button(f"Se connecter avec {nom.capitalize()}" if nom else "Se connecter",
                      on_click=st.login, args=(nom,) if nom else (), type="primary",
                      icon=":material/login:", key=f"login::{nom}")
        return None
    email = str(st.user.get("email") or "")
    role = store.role_de(email) if email else None
    if role is None:
        st.title("BFTSim", icon=":material/water_drop:", anchor=False)
        st.error(f"Le compte **{email or 'sans adresse'}** n'a pas accès au simulateur. "
                 "Demandez à un administrateur de l'ajouter.", icon=":material/lock:")
        st.button("Se déconnecter", on_click=st.logout, icon=":material/logout:")
        return None
    if not st.session_state.get("_connexion_journalisee"):
        st.session_state["_connexion_journalisee"] = True
        _journaliser(email, "connexion", store.LIBELLE_ROLE[role])
    return email, role


def _bloc_utilisateur(email: str, role: str) -> str:
    """Encadré de la barre latérale ; en mode local, un admin peut voir l'app comme un autre rôle."""
    with st.sidebar:
        if _auth_configuree():
            st.caption(f"{email} · **{store.LIBELLE_ROLE[role]}**")
            st.button("Se déconnecter", on_click=st.logout, icon=":material/logout:",
                      width="stretch")
            return role
        if role == "admin":
            role = st.selectbox("Mode local : voir comme", store.ROLES, index=2,
                                format_func=store.LIBELLE_ROLE.get, key="_voir_comme",
                                help="Sans connexion configurée, ce choix sert à vérifier ce "
                                     "que voit chaque rôle. Il ne protège rien.")
        else:
            st.caption(f"Mode local · **{store.LIBELLE_ROLE[role]}**")
    return role


def _pages_cibles() -> dict[str, Any]:
    """Pages cibles de « Voir le résultat », propres à la session (refaites à chaque passage de
    main() selon les droits du compte : un dict global serait partagé entre les comptes)."""
    return st.session_state.get("_pages_cibles", {})


@st.cache_resource
def _travailleur() -> Any:
    """Un seul travailleur de calculs par serveur (BFTSIM_TRAVAILLEUR=0 : aucun, par exemple
    quand ``python -m bftsim3.jobs travailleur`` tourne à part)."""
    if os.environ.get("BFTSIM_TRAVAILLEUR", "1").strip() == "0":
        return None
    return jobs.demarrer_en_fond(int(os.environ.get("BFTSIM_PARALLELES", "1")))


def main() -> None:
    st.set_page_config(page_title="BFTSim — tableau de bord",
                       page_icon=":material/water_drop:", layout="wide",
                       initial_sidebar_state="auto")
    ident = _identite()
    if ident is None:
        return
    email, role = ident
    _travailleur()
    role = _bloc_utilisateur(email, role)
    st.session_state["_acces"] = (email, role)
    droits = store.DROITS[role]

    cibles: dict[str, Any] = {}
    pages: dict[str, list[Any]] = {
        "Bassin": [
            st.Page(_simulation_page, title="Simulation", icon=":material/water_drop:",
                    default=True),
            st.Page(_saisie_page, title="Saisie terrain", icon=":material/edit_note:"),
            st.Page(_resultats_page, title="Résultats enregistrés", icon=":material/folder_open:"),
            st.Page(_journal_eco_page, title="Journal économique", icon=":material/receipt_long:"),
            st.Page(_mesures_page, title="Mesures", icon=":material/monitoring:"),
            st.Page(_terrain_page, title="Check-list terrain", icon=":material/checklist:"),
        ],
        "Recherche": ([
            st.Page(_comparer_page, title="Comparer des scénarios", icon=":material/compare:"),
        ] if "comparer" in droits else []) + ([
            st.Page(_croissance_page, title="Croissance", icon=":material/set_meal:"),
        ] if "reglages_experts" in droits else []) + ([
            st.Page(_sensibilite_page, title="Sensibilité", icon=":material/tune:"),
            st.Page(_optimisation_page, title="Optimisation", icon=":material/trending_up:"),
            st.Page(_calage_page, title="Calage", icon=":material/model_training:"),
            st.Page(_calculs_page, title="Calculs", icon=":material/pending_actions:"),
        ] if "calculs_longs" in droits else []),
        "Fermes": ([
            st.Page(_suivi_page, title="Suivi des bassins", icon=":material/monitor_heart:"),
        ] if "comparer" in droits else []),
        "Documentation": [
            st.Page(_guide_page, title="Guide d'utilisation", icon=":material/help:"),
            st.Page(_limites_page, title="Ce que le modèle ne sait pas", icon=":material/report:"),
            st.Page(_catalogue_page, title="Catalogue", icon=":material/menu_book:"),
        ],
    }
    if "administrer" in droits:
        pages["Administration"] = [
            st.Page(_comptes_page, title="Comptes et rôles", icon=":material/group:"),
            st.Page(_journal_page, title="Journal d'activité", icon=":material/history:"),
            st.Page(_fermes_page, title="Fermes et app mobile", icon=":material/agriculture:"),
            st.Page(_maintenance_page, title="Maintenance", icon=":material/build:"),
            st.Page(_systemes_page, title="Comparer les systèmes d'élevage",
                    icon=":material/compare:"),
            st.Page(_strategie_page, title="Stratégie nationale", icon=":material/flag:"),
        ]
        cibles["systemes"] = pages["Administration"][4]
        cibles["strategie"] = pages["Administration"][5]
    cibles["resultats"] = next(p for p in pages["Bassin"] if p.title == "Résultats enregistrés")
    if pages["Fermes"]:                     # le détail d'un plan est dans Suivi des bassins
        cibles["plan"] = pages["Fermes"][0]
    for p in pages.get("Recherche", []):
        if p.title == "Sensibilité":
            cibles["sensibilite"] = p
        elif p.title == "Optimisation":
            cibles["optimisation"] = p
        elif p.title == "Calage":
            cibles["calage"] = p
            cibles["validation"] = p
    st.session_state["_pages_cibles"] = cibles
    st.navigation({k: v for k, v in pages.items() if v}, expanded=True).run()


def _acces() -> tuple[str, frozenset[str]]:
    email, role = st.session_state.get("_acces", ("local", "operateur"))
    return email, store.DROITS[role]


def _simulation_page() -> None:
    email, droits = _acces()
    expert = "reglages_experts" in droits
    with st.container(horizontal=True, vertical_alignment="center"):
        st.title("BFTSim v2", icon=":material/water_drop:", anchor=False)
        st.badge("bassin à floc", icon=":material/science:", color="blue")
        st.badge("résultats simulés", icon=":material/query_stats:", color="gray")
    st.caption("Une cohorte agrégée, oxygène dissous en résultat : "
               "toutes les valeurs sortent du modèle, aucune n'est mesurée.")
    if not expert:
        st.caption("Rôle opérateur : vous réglez la durée et la conduite ; le reste vient du "
                   "scénario choisi, préparé par un chercheur.")

    params = _sidebar(expert=expert, peut_enregistrer="enregistrer_scenario" in droits,
                      email=email)
    params = _choix_fiche(params, expert)
    slot = st.container()
    if params is None:
        with slot:
            st.info("Choisis un scénario dans la barre latérale, puis "
                    "**Lancer la simulation**.", icon=":material/tune:")
        return
    if st.session_state.get("_calcul_differe"):
        with slot:
            st.info("Scénario enregistré : le calcul démarre…", icon=":material/save:")
        _calcul_apres_affichage()
        return

    try:
        with slot:
            with st.skeleton(height=420):
                data, cfgp = _cached_simulate(params, params["yaml"],
                                              _yaml_signature(params["yaml"]))
                _resultat_enregistre(data, cfgp, params, email)
                _dashboard(data, cfgp, params)
    except Exception as exc:
        st.error(f"Échec de la simulation : {type(exc).__name__}: {exc}",
                 icon=":material/error:")
    st.caption("Modèle BFTSim v2 · une simulation n'est pas une mesure : "
               "valider sur pilote avant décision d'investissement.")


@st.fragment(run_every=0.3)
def _calcul_apres_affichage() -> None:
    """Relance la page pour calculer, une fois celle-ci entièrement affichée.

    Le premier passage (pendant l'affichage) ne fait que marquer l'attente ; le suivant, déclenché
    par la minuterie après la fin de l'affichage, relance toute la page, qui calcule."""
    if st.session_state.get("_calcul_differe") == 1:
        st.session_state["_calcul_differe"] = 2
        return
    st.session_state.pop("_calcul_differe", None)
    st.rerun(scope="app")


def _resultat_enregistre(data: dict[str, Any], cfgp: dict[str, Any], params: dict[str, Any],
                         email: str) -> None:
    """Enregistre la simulation affichée (une seule fois) et propose de la renommer."""
    if data["meta"].get("nan"):
        return                                   # run interrompu : rien à garder
    try:
        nom = f"{st.session_state.get('scen_choice', DEFAULT_SCENARIO)} · " \
              f"{data['meta']['duration_d']:g} j"
        sid, nouvelle = sims.enregistrer(data, cfgp, params, nom=nom, par=email)
    except Exception as exc:                     # disque plein… : l'affichage continue
        st.warning(f"Résultat non enregistré : {exc}", icon=":material/warning:")
        return
    n = st.session_state.get("_lancement_n")
    if n is not None and st.session_state.get("_lancement_journalise") != n:
        try:                                     # une ligne par calcul lancé, pas par affichage
            journal_eco.ajouter(email, "simulation", nom, data, cfgp, params)
            st.session_state["_lancement_journalise"] = n
        except Exception as exc:
            st.warning(f"Journal économique non complété : {exc}", icon=":material/warning:")
    if nouvelle:
        _journaliser(email, "résultat enregistré", f"n° {sid}")
    if "administrer" in _acces()[1] and "systemes" in _pages_cibles():
        with st.sidebar:
            if st.button("Comparer avec RAS et étang", icon=":material/compare:",
                         width="stretch", key="vers_systemes",
                         help="Réservé à l'administrateur : ce résultat biofloc à côté d'un RAS "
                              "et d'un étang, aérés ou non, chacun à sa densité permise."):
                st.session_state["sys_sid"] = sid
                st.switch_page(_pages_cibles()["systemes"])
    info = sims.lire(sid) or {}
    with st.container(horizontal=True, vertical_alignment="center"):
        st.caption(f":material/save: Résultat enregistré : **n° {sid} · {info.get('nom', '')}** "
                   "— à rouvrir ou comparer depuis la page Résultats enregistrés.")
        with st.popover("Renommer", icon=":material/edit:"):
            with st.form(f"renommer_{sid}", border=False):
                nv = st.text_input("Nom", info.get("nom", ""), max_chars=120)
                note = st.text_area("Note", info.get("note", ""), max_chars=2000)
                if st.form_submit_button("Enregistrer le nom", type="primary"):
                    sims.renommer(sid, nv, note)
                    st.rerun()


def _journal_eco_page() -> None:
    email, droits = _acces()
    tous = "administrer" in droits
    st.title("Journal économique", icon=":material/receipt_long:", anchor=False)
    st.caption("Une ligne par calcul : la simulation lancée ou le plan de bassin calculé, avec "
               "la monnaie, tous les prix, les aliments par tranche et les résultats. Le journal "
               "ne s'efface pas depuis l'écran ; il est compris dans les sauvegardes. "
               + ("Vous voyez les calculs de tous les comptes." if tous
                  else "Vous voyez vos propres calculs."))
    lignes = journal_eco.lire(None if tous else email)
    if not lignes:
        st.info("Aucun calcul pour l'instant : lancez une simulation.", icon=":material/info:")
        return
    dates = sorted(str(r["horodatage"])[:10] for r in lignes)
    with st.container(horizontal=True, vertical_alignment="bottom"):
        periode = st.date_input("Période", (date.fromisoformat(dates[0]),
                                            date.fromisoformat(dates[-1])), format="DD/MM/YYYY")
        noms = st.multiselect("Scénario ou bassin", sorted({r["nom"] for r in lignes}),
                              placeholder="Tous")
        monnaies = st.multiselect("Monnaie", sorted({r["monnaie"] or "" for r in lignes}),
                                  format_func=lambda c: c or "non précisée", placeholder="Toutes")
        comptes_ = (st.multiselect("Compte", sorted({r["email"] for r in lignes}),
                                   placeholder="Tous") if tous else [])
    debut, fin = (periode if isinstance(periode, tuple) and len(periode) == 2
                  else (periode[0], periode[0]) if isinstance(periode, tuple) and periode
                  else (None, None))
    choisies = [r for r in lignes
                if (debut is None or debut.isoformat() <= str(r["horodatage"])[:10]
                    <= fin.isoformat())
                and (not noms or r["nom"] in noms)
                and (not monnaies or (r["monnaie"] or "") in monnaies)
                and (not comptes_ or r["email"] in comptes_)]
    df = pd.DataFrame(journal_eco.tableau(choisies))
    if df.empty:
        st.info("Aucun calcul pour ces filtres.", icon=":material/filter_alt_off:")
        return
    if len({r["monnaie"] or "" for r in choisies}) > 1:
        st.warning("Ces calculs ne sont pas tous dans la même monnaie : ne comparez les montants "
                   "qu'entre calculs de même monnaie.", icon=":material/currency_exchange:")
    montants = {c: st.column_config.NumberColumn(format="%.2f") for c in df.columns
                if c.startswith(("Prix ", "Coût ")) or c in (
                    "Chiffre d'affaires", "Coût total", "Marge", "Coût par kg")}
    st.dataframe(df, hide_index=True, width="stretch", column_config={
        **montants, "Biomasse (kg)": st.column_config.NumberColumn(format="%.0f"),
        "Durée (j)": st.column_config.NumberColumn(format="%.0f")})
    st.download_button("Exporter en CSV", df.to_csv(index=False, sep=";").encode("utf-8-sig"),
                       "journal_economique.csv", "text/csv", icon=":material/download:")


def _auteur_lisible(auteur: str) -> str:
    return "App (bassin)" if auteur.startswith(ferme.AUTEUR_BASSIN) else auteur


def _resultats_visibles(email: str, droits: frozenset[str]) -> list[dict[str, Any]]:
    """Résultats de ce compte (tous pour l'administrateur) et ceux des bassins de ses fermes."""
    if "toutes_fermes" in droits:
        return sims.lister()
    permis = _bassins_permis(email, droits)
    n = len(ferme.AUTEUR_BASSIN)
    return [r for r in sims.lister() if r["cree_par"] == email or (
        r["cree_par"].startswith(ferme.AUTEUR_BASSIN)
        and (permis is None or r["cree_par"][n:] in permis))]


def _bassins_calcules(email: str, droits: frozenset[str]) -> dict[str, str]:
    """« Bassin · Ferme · Nom » → identifiant, pour les bassins de l'app dont le plan est prêt."""
    permis = _bassins_permis(email, droits)
    return {f"Bassin · {b['ferme']} · {b['nom']}": b["bassin"] for b in ferme.tous_les_bassins()
            if (permis is None or b["bassin"] in permis) and not b.get("archive_le")
            and (ferme.plan_reference(b["bassin"]) or {}).get("statut") == "pret"}


def _calculer_bassins(bassins: dict[str, str]) -> bool:
    """Calcul complet des bassins donnés ; faux si l'un d'eux échoue (message affiché)."""
    with st.status("Calcul…", expanded=False) as statut:
        for i, (nom, b) in enumerate(bassins.items(), 1):
            statut.update(label=f"{i}/{len(bassins)} : {nom}")
            try:
                ferme.calculer_resultat(b)
            except Exception as exc:
                statut.update(label=f"Échec sur « {nom} »", state="error")
                st.error(f"« {nom} » : {type(exc).__name__}: {exc}", icon=":material/error:")
                return False
        statut.update(label="Terminé", state="complete")
    return True


def _resultats_page() -> None:
    email, droits = _acces()
    st.title("Résultats enregistrés", icon=":material/folder_open:", anchor=False)
    tous = "toutes_fermes" in droits                  # l'administrateur voit tout
    liste = _resultats_visibles(email, droits)
    st.caption("Chaque simulation lancée depuis la page Simulation est enregistrée avec tous ses "
               "résultats (une seule fois si les réglages sont identiques). Cochez un résultat "
               "pour le rouvrir sans recalcul, ou 2 à 4 pour les comparer."
               + (f" {len(liste)} résultat(s), {sims.taille_totale() / 1e6:.1f} Mo." if tous
                  else " Vous voyez vos propres résultats et ceux des bassins de vos fermes.")
               + " Les bassins créés dans l'app y sont aussi, dès que leur plan est calculé.")
    faits = {r["cree_par"] for r in liste}
    restants = {n: b for n, b in _bassins_calcules(email, droits).items()
                if ferme.AUTEUR_BASSIN + b not in faits}
    if restants:
        st.info("Bassins de l'app dont le résultat complet n'est pas encore ici : "
                + ", ".join(n.removeprefix("Bassin · ") for n in restants) + ".",
                icon=":material/agriculture:")
        if st.button(f"Ajouter ces bassins ({len(restants)})", icon=":material/add:",
                     help="Refait le calcul du plan avec les mêmes réglages. Le plan affiché dans "
                          "l'app ne change pas.") and _calculer_bassins(restants):
            st.rerun()
    if not liste:
        st.info("Aucun résultat pour l'instant : lancez une simulation.", icon=":material/info:")
        return
    actuelle = fiches.empreinte_modele()
    df = pd.DataFrame([{
        "n°": r["id"], "Nom": r["nom"], "Date (UTC)": r["cree_le"][:16].replace("T", " "),
        "Auteur": _auteur_lisible(r["cree_par"]), "Durée (j)": r["duree_d"],
        "Poids final (g)": r["indicateurs"].get("w_final"), "FCR distribué": r["indicateurs"].get("fcr_dist"),
        "Survie (%)": r["indicateurs"].get("survie"), "Marge": r["indicateurs"].get("marge"),
        "Monnaie": r.get("monnaie") or "—",
        "O₂ min (mg/L)": r["indicateurs"].get("o2_min"),
        "Modèle": "actuel" if r["empreinte_modele"] == actuelle else "ancien",
        "Note": r["note"]} for r in liste])
    choix = st.dataframe(df, hide_index=True, width="stretch", on_select="rerun",
                         selection_mode="multi-row", key="res_table", column_config={
                             "Poids final (g)": st.column_config.NumberColumn(format="%.1f"),
                             "FCR distribué": st.column_config.NumberColumn(format="%.3f"),
                             "Survie (%)": st.column_config.NumberColumn(format="%.1f"),
                             "Marge": st.column_config.NumberColumn(format="%.0f"),
                             "O₂ min (mg/L)": st.column_config.NumberColumn(format="%.2f")})
    ids = [int(df.iloc[i]["n°"]) for i in choix.selection.rows]
    if ids:
        st.session_state.pop("res_ouvrir", None)
    elif st.session_state.get("res_ouvrir") in set(df["n°"]):      # venu de Suivi des bassins
        ids = [int(st.session_state["res_ouvrir"])]
    if not ids:
        return
    if len(ids) > 4:
        st.warning("Choisissez au plus 4 résultats à comparer.", icon=":material/warning:")
        return
    charges = []
    for sid in ids:
        c = sims.charger(sid)
        if c is None:
            st.error(f"Résultat n° {sid} introuvable.", icon=":material/error:")
            return
        charges.append((sid, *c))
    anciens = [f"n° {sid}" for sid, _, _, f in charges if f["empreinte_modele"] != actuelle]
    if anciens:
        st.warning(f"{', '.join(anciens)} : calculé(s) avec une ancienne version du modèle. Les "
                   "résultats sont affichés tels qu'ils ont été calculés ; relancer le scénario "
                   "donnerait d'autres chiffres.", icon=":material/history:")

    if len(charges) == 1:
        sid, data, cfgp, f = charges[0]
        with st.container(horizontal=True, vertical_alignment="center"):
            st.subheader(f"n° {sid} · {f['nom']}", anchor=False)
            peut = f["cree_par"] == email or "administrer" in droits
            with st.popover("Renommer", icon=":material/edit:", disabled=not peut):
                with st.form(f"res_ren_{sid}", border=False):
                    st.caption("Renomme ce résultat seulement, pas le scénario.")
                    nv = st.text_input("Nom", f["nom"], max_chars=120)
                    note = st.text_area("Note", f["note"], max_chars=2000)
                    if st.form_submit_button("Enregistrer", type="primary"):
                        sims.renommer(sid, nv, note)
                        st.rerun()
            with st.popover("Supprimer", icon=":material/delete:", disabled=not peut):
                st.write("Supprimer définitivement ce résultat ?")
                st.caption("Le scénario qui a servi à le calculer reste enregistré : il est "
                           "toujours proposé dans « Comparer des scénarios ». Pour l'enlever "
                           "aussi, supprimez-le dans la page Simulation.")
                if st.button("Oui, supprimer", type="primary", key=f"res_sup_{sid}"):
                    sims.supprimer(sid)
                    _journaliser(email, "résultat supprimé", f"n° {sid}")
                    st.rerun()
        st.caption(f"Calculé le {f['cree_le'][:16].replace('T', ' ')} (UTC) par "
                   f"{_auteur_lisible(f['cree_par'])} · code {f['version_code']} · modèle {f['empreinte_modele']}"
                   + (f" · {f['note']}" if f["note"] else ""))
        if f["cree_par"].startswith(ferme.AUTEUR_BASSIN):
            b = ferme.bassin_de_ferme(f["cree_par"].removeprefix(ferme.AUTEUR_BASSIN), None)
            if b:
                _fiche_bassin(b["fiche"])
        _dashboard(data, cfgp, f["params"])
        return

    st.subheader(f"Comparaison de {len(charges)} résultats", anchor=False)
    noms = [f"n°{sid} {f['nom']}" for sid, _, _, f in charges]
    _afficher_comparaison([(n, data, cfgp) for n, (_, data, cfgp, _) in zip(noms, charges)],
                          [(n, f["params"]) for n, (_, _, _, f) in zip(noms, charges)],
                          cle="res")


def _terrain_page() -> None:
    st.title("Check-list terrain", icon=":material/checklist:", anchor=False)
    _field_checklist()


# --------------------------------------------------------------------------- comparer
_MAX_COMPARES = 4


def _reglages_scenario(nom: str) -> tuple[dict[str, Any], str, ScenarioConfig]:
    """Valeurs des curseurs d'un scénario enregistré (ou « Défaut »), comme la barre latérale."""
    if nom == DEFAULT_SCENARIO:
        yaml_path, saved = DEFAULT_YAML, None
        base = _base_config(yaml_path)
    else:
        saved = load_scenario(nom)
        yaml_path = saved["yaml"]
        base = _apply(_base_config(yaml_path), saved)
    return _widget_defaults(base, saved), yaml_path, base


def _reglages_params(params: dict[str, Any]) -> tuple[dict[str, Any], ScenarioConfig]:
    """Curseurs qui correspondent à des paramètres complets (plan d'un bassin de l'app)."""
    base = _apply(_base_config(params["yaml"]), params)
    dv = _widget_defaults(base, params)
    dv["monnaie"] = params.get("monnaie") or ""
    return dv, base


def _variante_de_params(params: dict[str, Any], cle: str, valeur: float) -> dict[str, Any]:
    """Mêmes paramètres, un seul réglage changé. Ce que les curseurs ne montrent pas (eau neuve,
    altitude, aération sans renfort…) reste celui du bassin."""
    dv, base = _reglages_params(params)
    _, bas, haut, _ = cmp.VARIABLES_VARIANTE[cle]
    voulu = _params_curseurs({**dv, cle: valeur}, params["yaml"], base)
    autre = _params_curseurs({**dv, cle: bas if valeur != bas else haut}, params["yaml"], base)
    out = {**params, "top": dict(params["top"]),
           "sections": {k: dict(x) for k, x in params["sections"].items()}}
    for k, x in voulu["top"].items():
        if x != autre["top"][k]:
            out["top"][k] = x
    for s, d in voulu["sections"].items():
        for k, x in d.items():
            if x != autre["sections"][s][k]:
                out["sections"].setdefault(s, {})[k] = x
    return out


def _params_compares(choix: list[str], variantes: list[dict[str, Any]],
                     duree: int | None, precision: str | None,
                     email: str | None = None) -> list[tuple[str, dict[str, Any]]]:
    """Paramètres de chaque scénario ou variante. Avec ``email`` : prix et monnaie du compte
    (Mes prix) à la place de ceux du scénario, comme sur la page Simulation."""
    prix = _mes_prix(email) if email else {}
    monnaie = _ma_monnaie(email) if email else ""
    out = []
    demandes = [(n, n, None, None) for n in choix] + [
        (v["nom"], v["base"], v["cle"], v["valeur"]) for v in variantes]
    for nom, base_nom, cle, valeur in demandes:
        dv, yaml_path, base = _reglages_scenario(base_nom)
        if cle is not None:
            dv[cle] = valeur
            dv["_choisis"] = (cle,)
        if duree is not None:
            dv["duration"] = duree
        if precision is not None:
            dv["precision"] = precision
        dv.update(prix)
        dv["monnaie"] = monnaie
        if email or base.fish.feeds:
            # Même programme d'aliments que la page Simulation : celui du scénario s'il en garde
            # un (sinon il serait calculé avec l'aliment du modèle), ou le dernier du compte.
            dv["catalogue"] = _catalogue_aliments(base, email, dv["fee_price"])
            dv["programme"] = _programme_initial(base, email or "", list(dv["catalogue"]))
        out.append((nom, _build_params(dv, yaml_path, base)))
    return out


def _comparer_page() -> None:
    email, droits = _acces()
    if "comparer" not in droits:
        st.error("Page réservée aux chercheurs et administrateurs.", icon=":material/lock:")
        return
    st.title("Comparer des scénarios", icon=":material/compare:", anchor=False)
    st.caption("La comparaison lit les résultats enregistrés, sans rien recalculer. S'il en "
               "manque un, la page le dit et ne le calcule que si vous le demandez. Pour "
               "comparer d'anciens résultats tels quels, passez par la page Résultats "
               "enregistrés.")
    st.caption("Jusqu'à 4 scénarios côte à côte. Le modèle n'est pas encore calé sur vos "
               "mesures : fiez-vous aux **écarts entre scénarios** plutôt qu'aux valeurs "
               "absolues. Le modèle est déterministe : un seul run par scénario suffit.")

    bassins = _bassins_calcules(email, droits)
    noms = ([DEFAULT_SCENARIO] + [n for n in list_scenarios() if not _is_default_name(n)]
            + list(bassins))
    variantes: list[dict[str, Any]] = st.session_state.setdefault("variantes", [])
    variantes[:] = [v for v in variantes if v["base"] in noms]     # bassin archivé entre-temps

    with st.container(border=True):
        st.markdown("**1. Scénarios enregistrés et bassins de l'app**")
        choix = st.multiselect("Scénarios", noms, default=[DEFAULT_SCENARIO],
                               max_selections=_MAX_COMPARES, key="cmp_choix",
                               label_visibility="collapsed")

        st.markdown("**2. Variantes** : un scénario dont on change une seule valeur, "
                    "sans l'enregistrer")
        c1, c2, c3 = st.columns([2, 2, 1], vertical_alignment="bottom")
        base_nom = c1.selectbox("Partir de", noms, key="var_base")
        cle = c2.selectbox("Changer", list(cmp.VARIABLES_VARIANTE),
                           format_func=lambda k: cmp.VARIABLES_VARIANTE[k][0], key="var_cle")
        lab, lo, hi, pas = cmp.VARIABLES_VARIANTE[cle]
        valeur = c3.number_input("Nouvelle valeur", lo, hi, None, pas, key=f"var_val::{cle}",
                                 placeholder=f"{lo:g}–{hi:g}")
        if st.button("Ajouter la variante", icon=":material/add:"):
            if valeur is None:
                st.warning("Indiquez la nouvelle valeur.", icon=":material/info:")
            elif len(choix) + len(variantes) >= _MAX_COMPARES:
                st.warning(f"{_MAX_COMPARES} scénarios au plus : retirez-en un.",
                           icon=":material/info:")
            else:
                dv = (_reglages_params(ferme.plan_calcule(bassins[base_nom])["params"])[0]
                      if base_nom in bassins else _reglages_scenario(base_nom)[0])
                nom = f"{base_nom} · {lab.split(' (')[0].lower()} {valeur:g}"
                if any(v["nom"] == nom for v in variantes):
                    st.warning("Cette variante existe déjà.", icon=":material/info:")
                else:
                    variantes.append({"nom": nom, "base": base_nom, "cle": cle,
                                      "valeur": float(valeur), "avant": dv[cle],
                                      "alerte": _alerte_ration({**dv, cle: valeur})})
                    st.rerun()
        for i, v in enumerate(list(variantes)):
            with st.container(horizontal=True, vertical_alignment="center"):
                st.markdown(f"- **{v['nom']}** (au lieu de {v['avant']:g})"
                            + (f"  \n:orange[{v['alerte']}]" if v.get("alerte") else ""))
                if st.button("Retirer", key=f"retirer::{i}", icon=":material/close:",
                             type="tertiary"):
                    variantes.pop(i)
                    st.rerun()

        st.markdown("**3. Conditions communes**")
        c1, c2 = st.columns(2)
        meme_duree = c1.toggle("Même durée pour tous", False,
                               help="Désactivé : chaque scénario garde sa propre durée, et ses chiffres sont ceux de la page Simulation.")
        duree = c1.select_slider("Durée (jours)", [10, 30, 60, 90, 120, 150, 180], 180,
                                 disabled=not meme_duree,
            help="Nombre de jours d'élevage simulés, de la mise en charge à la récolte.")
        meme_prec = c2.toggle("Même précision du solveur", False,
                              help="Désactivé : chaque scénario garde sa propre précision, comme sur la page Simulation.")
        precision = c2.select_slider("Précision", list(PRECISIONS), "Standard",
                                     disabled=not meme_prec)
        if (meme_duree or meme_prec) and any(
                n in bassins for n in [*choix, *(v["base"] for v in variantes)]):
            st.caption("Un bassin de l'app garde la durée, la précision et les prix de sa fiche.")
        total = len(choix) + len(variantes)
        lancer = st.button(f"Comparer ({total} scénario{'s' if total > 1 else ''})",
                           type="primary", icon=":material/play_arrow:",
                           disabled=total < 2 or total > _MAX_COMPARES)
        if total < 2:
            st.caption("Choisissez au moins deux scénarios ou variantes.")
        elif total > _MAX_COMPARES:
            st.caption(f"{total} sélectionnés : {_MAX_COMPARES} au plus.")

    if lancer:
        st.session_state["cmp_calculer"] = False       # comparer ne lance jamais un calcul
        calcules = dict(_params_compares(
            [n for n in choix if n not in bassins],
            [v for v in variantes if v["base"] not in bassins],
            duree if meme_duree else None, precision if meme_prec else None, email))
        de_bassins: dict[str, str] = {}                # nom affiché -> bassin de l'app
        for nom, base_, cle_, val in [(n, n, None, None) for n in choix] + [
                (v["nom"], v["base"], v["cle"], v["valeur"]) for v in variantes]:
            if base_ in bassins:
                de_bassins[nom] = bassins[base_]
                p = ferme.plan_calcule(bassins[base_])["params"]
                calcules[nom] = p if cle_ is None else _variante_de_params(p, cle_, val)
        st.session_state["cmp_bassins"] = de_bassins
        st.session_state["cmp_demande"] = [
            (n, calcules[n]) for n in [*choix, *(v["nom"] for v in variantes)]]
        # Variantes figées au clic : une variante retirée ensuite reste une variante (sinon
        # elle serait cherchée comme un scénario enregistré).
        st.session_state["cmp_variantes"] = [v["nom"] for v in variantes]
        _journaliser(email, "comparaison",
                     " | ".join(n for n, _ in st.session_state["cmp_demande"]))
    demande: list[tuple[str, dict[str, Any]]] | None = st.session_state.get("cmp_demande")
    if not demande:
        return

    resultats: list[tuple[str, dict[str, Any], dict[str, Any]]] = []
    origines: list[str] = []
    variantes_ = set(st.session_state.get("cmp_variantes", []))
    de_bassins = st.session_state.get("cmp_bassins", {})
    gardes = {nom: None if nom in variantes_ else _resultat_garde(
        params, ferme.AUTEUR_BASSIN + de_bassins[nom] if nom in de_bassins else email,
        "toutes_fermes" in droits and nom not in de_bassins)
              for nom, params in demande}
    manquants = [(nom, params) for nom, params in demande if gardes[nom] is None]
    if manquants and not st.session_state.get("cmp_calculer"):
        st.warning("Pas de résultat enregistré avec ces réglages, ces prix et cette version du "
                   "modèle : " + ", ".join(f"« {nom} »" for nom, _ in manquants)
                   + ". Rien n'a été calculé.", icon=":material/info:")
        secondes = sum(float(p["top"]["duration_d"]) for _, p in manquants) * PRECISIONS[
            precision if meme_prec else "Standard"][2]
        a_garder = {n: de_bassins[n] for n, _ in manquants
                    if n in de_bassins and n not in variantes_}
        if st.button(f"Calculer ce qui manque ({len(manquants)})", icon=":material/play_arrow:",
                     help="Calcul pour cette comparaison seulement : rien n'est ajouté à vos "
                          "résultats enregistrés, sauf un bassin de l'app, gardé une fois."):
            if a_garder and not _calculer_bassins(a_garder):
                return
            st.session_state["cmp_calculer"] = True
            st.rerun()
        st.caption(f"≈ {secondes:.0f} s de calcul.")
        return
    with st.status("Lecture des résultats…", expanded=False) as statut:
        for i, (nom, params) in enumerate(demande, 1):
            statut.update(label=f"{i}/{len(demande)} : {nom}")
            try:
                data, cfgp, origine = gardes[nom] or _calculer_compare(
                    params, variante=nom in variantes_)
                if nom in variantes_ and nom in de_bassins:        # même calcul de marge que le plan
                    data = {**data, "eco": ferme.eco_avec_probiotique(
                        data, ferme.plan_calcule(de_bassins[nom])["fiche"],
                        float(data["meta"]["duration_d"]), float(cfgp["volume_m3"]))}
            except Exception as exc:
                statut.update(label=f"Échec sur « {nom} »", state="error")
                st.error(f"« {nom} » : {type(exc).__name__}: {exc}", icon=":material/error:")
                return
            resultats.append((nom, data, cfgp))
            origines.append(f"« {nom} » : {origine}")
        statut.update(label=f"{len(resultats)} résultats prêts", state="complete")
    st.caption(" · ".join(origines))

    _afficher_comparaison(resultats, demande)


def _resultat_garde(params: dict[str, Any], email: str, tous: bool = False
                    ) -> tuple[dict[str, Any], dict[str, Any], str] | None:
    """Résultat déjà enregistré pour ces réglages exacts (même version du modèle) : mêmes
    chiffres que la page Simulation, sans recalcul. None s'il n'y en a pas. ``tous`` : aussi
    parmi ceux des autres comptes (administrateur)."""
    try:
        sid = sims.chercher(params, par=email, tous=tous)
        charge = sims.charger(sid) if sid is not None else None
    except Exception:
        return None
    return None if charge is None else (charge[0], charge[1],
                                        f"résultat enregistré n° {sid}, sans recalcul")


def _calculer_compare(params: dict[str, Any], variante: bool = False
                      ) -> tuple[dict[str, Any], dict[str, Any], str]:
    """Calcul demandé depuis la comparaison, pour l'affichage seulement : comparer n'ajoute jamais
    de résultat enregistré, seule la page Simulation (ou le site) le fait."""
    data, cfgp = _cached_simulate(params, params["yaml"], _yaml_signature(params["yaml"]))
    return data, cfgp, "variante calculée" if variante else "calculé ici, non enregistré"


def _afficher_comparaison(resultats: list[tuple[str, dict[str, Any], dict[str, Any]]],
                          demande: list[tuple[str, dict[str, Any]]], cle: str = "cmp") -> None:
    """Indicateurs, courbes superposées et réglages qui diffèrent entre plusieurs résultats."""
    for nom, data, _ in resultats:
        if data["meta"]["nan"]:
            st.error(f"« {nom} » : simulation interrompue (valeurs non finies), ne pas conclure.",
                     icon=":material/error:")
        else:
            _croissance_trop_belle(data, nom)
    inds = [(nom, cmp.indicateurs(data, cfgp)) for nom, data, cfgp in resultats]
    monnaies = [cmp.monnaie_de(data) for _, data, _ in resultats]
    monnaie = cmp.monnaie_commune(monnaies)
    if monnaie is None:
        detail = ", ".join(f"« {nom} » : {libelle_monnaie(c)}"
                           for (nom, _, _), c in zip(resultats, monnaies))
        st.warning("Ces résultats ne sont pas tous dans la même monnaie précisée ("
                   f"{detail}). La marge et le coût par kg ne sont pas comparables : aucun "
                   "« meilleur » n'est désigné pour eux. Les indicateurs techniques restent "
                   "comparables.", icon=":material/currency_exchange:")

    durees = [float(data["t"][-1]) for _, data, _ in resultats]
    if max(durees) - min(durees) > 0.5:
        st.warning("Ces cycles n'ont pas la même durée ("
                   + ", ".join(f"« {nom} » : {x:.0f} j" for (nom, _, _), x in zip(resultats, durees))
                   + ") : le poids, l'aliment et la marge totale ne se comparent pas directement.",
                   icon=":material/schedule:")
    prix = [{k: x for k, x in (c.get("eco") or {}).items() if k.endswith(("_per_kg", "_per_m3", "kwh"))}
            for _, _, c in resultats]
    if any(p != prix[0] for p in prix[1:]):
        st.warning("Les prix ne sont pas les mêmes d'un résultat à l'autre : l'écart de marge vient "
                   "en partie de là.", icon=":material/payments:")

    st.subheader("Entrées qui changent d'un scénario à l'autre", anchor=False)
    entrees = cmp.entrees_modifiees([(nom, params) for nom, params in demande])
    if entrees.empty:
        st.info("Toutes les entrées sont identiques.", icon=":material/info:")
    else:
        st.caption("Seules les entrées qui diffèrent sont listées. Si plusieurs changent à la "
                   "fois, l'écart des résultats mélange leurs effets.")
        st.dataframe(entrees, hide_index=True, width="stretch",
                     column_config={"entrée": st.column_config.TextColumn("Entrée", pinned=True)},
                     height=36 * (len(entrees) + 1) + 4)

    st.subheader("Résultats", anchor=False)
    st.caption(f"Écarts en % par rapport au premier scénario, « {inds[0][0]} ». "
               "La colonne « Meilleur » ne tient compte que de cet indicateur.")
    df = cmp.tableau_indicateurs(inds, monnaie)
    best = cmp.meilleur(inds, ignorer=() if monnaie else cmp.MONETAIRES)
    st.caption(f"Un « meilleur » n'est marqué que si l'écart dépasse {cmp.ECART_MIN_PCT:g} % : en "
               "dessous, les résultats se valent, vu la précision du modèle.")
    df["Meilleur"] = [best.get(k, "") for k, *_ in cmp.INDICATEURS]
    config: dict[str, Any] = {"indicateur": st.column_config.TextColumn("Indicateur", pinned=True)}
    for nom, _ in inds:
        config[nom] = st.column_config.NumberColumn(nom, format="%.4g")
    for c in df.columns:
        if c.startswith("écart "):
            config[c] = st.column_config.NumberColumn(c, format="%+.1f %%")
    st.dataframe(df, hide_index=True, width="stretch", column_config=config,
                 height=36 * (len(df) + 1) + 4)
    st.download_button("Télécharger le tableau (CSV)", _csv(df), "comparaison.csv",
                       "text/csv", icon=":material/download:")

    st.subheader("Courbes", anchor=False)
    dispo = [c for c in cmp.COURBES if all(c in d["frame"] for _, d, _ in resultats)]
    courbes = st.multiselect("Grandeurs", dispo, default=[c for c in ("w", "o2", "no2", "tss")
                                                          if c in dispo],
                             format_func=cmp.COURBES.get, key=f"{cle}_courbes")
    journalier = st.toggle("Moyenne par jour", True, key=f"{cle}_jour",
                           help="Efface le cycle jour/nuit (O₂, pH, nitrite oscillent chaque "
                                "jour) pour lire la tendance. Désactivez pour voir les minima.")
    cols = [st.container()] * 2          # un graphique par ligne, pleine largeur
    for i, col in enumerate(courbes):
        spec = cmp.spec_superposee([(nom, d["frame"]["t"].to_numpy(), d["frame"][col].to_numpy())
                                    for nom, d, _ in resultats], "", journalier=journalier)
        with cols[i % 2]:
            with _panel(cmp.COURBES[col]):
                st.echarts_chart(spec, height=280, alt=cmp.COURBES[col])



# --------------------------------------------------------------------------- calculs longs
_LIB_IND = {k: f"{lab} ({cmp.unite(u, None)})" if u else lab
            for k, lab, u, *_ in cmp.INDICATEURS}


def _droit_calculs() -> tuple[str, frozenset[str]] | None:
    email, droits = _acces()
    if "calculs_longs" not in droits:
        st.error("Page réservée aux chercheurs et administrateurs.", icon=":material/lock:")
        return None
    return email, droits


def _scenario_et_conditions(prefixe: str, precision_def: str = "Standard"
                            ) -> tuple[str, dict[str, Any], int, str]:
    noms = [DEFAULT_SCENARIO] + [n for n in list_scenarios() if not _is_default_name(n)]
    c1, c2, c3 = st.columns([2, 2, 1])
    scen = c1.selectbox("Scénario de départ", noms, key=f"{prefixe}_scen")
    duree = c2.select_slider("Durée (jours)", [10, 30, 60, 90, 120, 150, 180], 180,
                             key=f"{prefixe}_duree",
        help="Nombre de jours d'élevage simulés, de la mise en charge à la récolte.")
    precision = c3.selectbox("Précision", list(PRECISIONS),
                             index=list(PRECISIONS).index(precision_def), key=f"{prefixe}_prec",
                             help="« Rapide » : écart < 0,01 % sur poids, FCR, O₂ min et NO₃ "
                                  "par rapport à « Référence » (validé sur 180 j), ≈ 5× plus vite.")
    params = _params_compares([scen], [], duree, precision, _acces()[0])[0][1]
    return scen, params, duree, precision


def _duree_txt(secondes: float) -> str:
    if secondes < 90:
        return f"{secondes:.0f} s"
    if secondes < 5400:
        return f"{secondes / 60:.0f} min"
    return f"{secondes / 3600:.1f} h"


def _mes_calculs(type_: str, email: str, droits: frozenset[str]) -> list[dict[str, Any]]:
    par = None if "administrer" in droits else email
    return jobs.lister(par=par, type_=type_)


def _suivi(ids: list[int]) -> None:
    """Barres de progression des calculs actifs, rafraîchies toutes les 2 s."""
    actifs = [j for j in (jobs.lire(i) for i in ids) if j and j["statut"] in jobs.STATUTS_ACTIFS]
    if not actifs:
        return

    @st.fragment(run_every=2)
    def _barres() -> None:
        encore = False
        for i in ids:
            j = jobs.lire(i)
            if j is None:
                continue
            if j["statut"] in jobs.STATUTS_ACTIFS:
                encore = True
                st.progress(j["progression"], text=f"n° {i} · {jobs.LIBELLE_STATUT[j['statut']]}"
                                                   f" · {j['message']}")
        if not encore:
            st.rerun()          # rafraîchit toute la page : les résultats apparaissent
    _barres()


def _choisir_resultat(type_: str, email: str, droits: frozenset[str], cle: str
                      ) -> dict[str, Any] | None:
    tous = _mes_calculs(type_, email, droits)
    _suivi([j["id"] for j in tous if j["statut"] in jobs.STATUTS_ACTIFS])
    finis = [j for j in tous if j["statut"] == "termine"]
    if not finis:
        st.info("Aucun résultat pour l'instant. Lancez une étude dans l'onglet précédent ; "
                "vous pouvez fermer la page pendant le calcul.", icon=":material/hourglass:")
        return None
    voulu = st.session_state.pop(f"{cle}_voir", None)
    ids = [j["id"] for j in finis]
    idx = ids.index(voulu) if voulu in ids else 0
    jid = st.selectbox("Résultat", ids, index=idx, key=f"{cle}_res",
                       format_func=lambda i: next(f"n° {j['id']} · {j['titre']} · "
                                                  f"{(j['fin'] or '')[:16].replace('T', ' ')} UTC"
                                                  for j in finis if j["id"] == i))
    return jobs.lire(int(jid))


def _soumis(id_: int) -> None:
    st.success(f"Calcul n° {id_} lancé. Vous pouvez fermer la page : le résultat sera dans "
               "l'onglet « Résultats » et dans la page « Calculs ».", icon=":material/rocket_launch:")


# ----------------------------------------------------------------- sensibilité
def _nombre_fr(var: croissance.Variable, x: float) -> str:
    if x in dict(var.choix):
        return dict(var.choix)[x]
    return "pas de réglage" if not math.isfinite(x) else (var.format % x).replace(".", ",")


def _variable_croissance(var: croissance.Variable, actuelle: float, scen: str) -> float:
    """Une variable : curseur borné à la plage publiée, valeur du scénario et références."""
    c1, c2, c3 = st.columns([5, 3, 2], vertical_alignment="center")
    entier = var.format == "%d"
    nb = int if entier else float
    if var.choix:
        x = c1.select_slider(var.libelle, [v for v, _ in var.choix], nb(var.conseille),
                             format_func=dict(var.choix).__getitem__,
                             key=f"crois::{scen}::{var.cle}", help=var.pourquoi)
    else:
        x = c1.slider(var.libelle, nb(var.bas), nb(var.haut), nb(var.conseille), nb(var.pas),
                      format=var.format, key=f"crois::{scen}::{var.cle}", help=var.pourquoi)
    hors = math.isfinite(actuelle) and not var.bas - 1e-9 <= actuelle <= var.haut + 1e-9
    c2.caption(f"Conseillé **{_nombre_fr(var, var.conseille)}** · scénario "
               f"**{_nombre_fr(var, actuelle)}**" + (" (hors plage publiée)" if hors else ""))
    with c3.popover("Références", icon=":material/menu_book:"):
        st.markdown(f"**Plage publiée** : {var.plage}")
        st.markdown(f"**Valeur conseillée** : {var.pourquoi}")
        for src in var.sources:
            st.markdown(f"- {f'[{src.titre}]({src.url})' if src.url else src.titre} "
                        f"({src.lecture})")
    return float(x)


def _croissance_page() -> None:
    """Variables du grossissement, à leur valeur conseillée, réglables dans la plage publiée."""
    email, droits = _acces()
    if "reglages_experts" not in droits:
        st.error("Page réservée aux chercheurs et administrateurs.", icon=":material/lock:")
        return
    st.title("Croissance", icon=":material/set_meal:", anchor=False)
    st.caption("Les variables qui font grossir le poisson. Chacune part de sa valeur conseillée et "
               "ne se règle que dans la plage publiée. Votre scénario n'est pas modifié : vous "
               "enregistrez le résultat sous un autre nom.")

    noms = [DEFAULT_SCENARIO] + [n for n in list_scenarios() if not _is_default_name(n)]
    c1, c2 = st.columns([3, 2], vertical_alignment="bottom")
    scen = c1.selectbox("Scénario", noms, key="crois_scen")
    prefixe = f"crois::{scen}::"

    def _remettre() -> None:
        for k in [k for k in st.session_state if str(k).startswith(prefixe)]:
            del st.session_state[k]

    c2.button("Remettre les valeurs conseillées", icon=":material/restart_alt:",
              on_click=_remettre)
    params = _params_compares([scen], [], None, None, email)[0][1]
    volume = etudes.valeur_base(params, "racine.volume_m3")
    st.caption(f"Gardés du scénario : durée {params['top']['duration_d']:.0f} jours, volume "
               f"{volume:g} m³, poids de départ {params['top']['w0_g']:g} g et programme "
               "d'aliments.")

    aides = {
        "conduite": "",
        "bassin": "Votre eau et votre nombre de poissons viennent du bassin réel. Laissez éteint "
                  "pour les garder, allumez pour les régler.",
        "poisson": "Ces valeurs décrivent le tilapia, pas votre conduite : il n'y a pas "
                   "d'« optimum » à chercher, seulement une valeur de référence. Laissez éteint "
                   "pour garder celles du scénario, par exemple après un calage.",
    }
    valeurs: dict[str, float] = {}
    for groupe, titre in croissance.GROUPES.items():
        with st.container(border=True):
            st.markdown(f"**{titre}**")
            if aides[groupe]:
                st.caption(aides[groupe])
                if not st.toggle(f"Régler : {titre.lower()}", key=f"crois_{groupe}"):
                    continue
            for var in croissance.VARIABLES:
                if var.groupe == groupe:
                    valeurs[var.cle] = _variable_croissance(
                        var, croissance.valeur_scenario(params, var), scen)
            if croissance.DENSITE in valeurs and groupe == "bassin":
                st.caption(f"Soit {valeurs[croissance.DENSITE] * volume:,.0f} poissons dans "
                           f"{volume:g} m³.".replace(",", " "))
    with st.expander("Variables sans plage publiée, non réglables ici",
                     icon=":material/help_center:"):
        for cle, texte in croissance.SANS_PLAGE.items():
            st.markdown(f"- {texte} Scénario : "
                        f"{etudes.valeur_base(params, cle):g}".replace(".", ",")
                        + f" (`{cle}`)")

    if not math.isfinite(etudes.valeur_base(params, "racine.purge_tss_cible")):
        st.info("Ce scénario n'a pas de purge des MES. Le nouveau scénario en aura une.",
                icon=":material/info:")
    chaude = limites.texte_eau_chaude(
        valeurs.get("racine.t_c", etudes.valeur_base(params, "racine.t_c")),
        valeurs.get("pilot.feed_frac_base", etudes.valeur_base(params, "pilot.feed_frac_base")))
    if chaude:
        st.warning(chaude, icon=":material/thermostat:")
    modifies = croissance.changements(params, valeurs)
    if not modifies:
        st.success("Ce scénario a déjà ces valeurs : il n'y a rien à calculer ni à enregistrer.",
                   icon=":material/check:")
        return
    nouveaux = etudes.appliquer(params, modifies)

    st.markdown(f"**{len(modifies)} valeur(s) différente(s) du scénario « {scen} »**")
    demande = [(scen, params), ("Réglages de cette page", nouveaux)]
    signature = json.dumps(_plain(demande), sort_keys=True, default=str)
    if st.button("Calculer et comparer au scénario", type="primary", icon=":material/play_arrow:"):
        st.session_state["crois_calcule"] = signature
    if st.session_state.get("crois_calcule") == signature:
        try:
            with st.spinner("Calcul des deux cycles…"):
                resultats = [(nom, *_calculer_compare(p)[:2]) for nom, p in demande]
        except Exception as exc:
            st.error(f"Calcul impossible : {type(exc).__name__}: {exc}", icon=":material/error:")
        else:
            _afficher_comparaison(resultats, demande, cle="crois")

    if "enregistrer_scenario" in droits:
        with st.container(horizontal=True, vertical_alignment="bottom"):
            nom = st.text_input("Enregistrer comme nouveau scénario",
                                placeholder="ex. Biskra croissance", key="crois_nom")
            if st.button("Enregistrer", icon=":material/save:", key="crois_save",
                         disabled=not nom.strip() or not _remplacement_accepte(nom, "crois")):
                if _is_default_name(nom):
                    st.error("« Défaut » est protégé.", icon=":material/lock:")
                else:
                    path = save_scenario(nom, nouveaux)
                    _journaliser(email, "scénario enregistré",
                                 f"{path.stem} (croissance, depuis « {scen} »)")
                    st.success(f"Scénario « {path.stem} » enregistré : il apparaît dans "
                               "Simulation et Comparer.", icon=":material/check:")


def _sensibilite_page() -> None:
    acces = _droit_calculs()
    if acces is None:
        return
    email, droits = acces
    st.title("Sensibilité", icon=":material/tune:", anchor=False)
    st.caption("Chaque paramètre est placé au bas puis au haut de sa plage, tous les autres "
               "restant ceux du scénario. Le graphique classe les paramètres du plus influent au "
               "moins influent sur l'indicateur choisi.")
    nouveau, resultats = st.tabs(["Nouvelle étude", "Résultats"])

    with nouveau:
        scen, params, duree, precision = _scenario_et_conditions("sens")
        candidats = {c["cle"]: c for c in etudes.candidats()}
        choisis: list[str] = st.session_state.setdefault(
            "sens_vars", [k for k in cat.SENSIBILITE
                          if k in candidats and k not in ("fish.V_filt_max", "bio.mu_max_H")])
        lignes = []
        for k in choisis:
            c = candidats[k]
            # Les plages testées dans l'étude de sensibilité (plausibles) passent avant celles
            # des curseurs, souvent plus larges que ce qui a un sens biologique.
            bas, haut, src = ((cat.SENSIBILITE[k][0], cat.SENSIBILITE[k][1], "étude de sensibilité")
                              if k in cat.SENSIBILITE else (c["bas"], c["haut"], c["source"]))
            lignes.append({"inclure": True, "paramètre": k, "section": c["section"],
                           "scénario": etudes.valeur_base(params, k), "bas": float(bas),
                           "haut": float(haut), "origine de la plage": src})
        ignores = etudes.sans_effet(params) & set(choisis)
        if ignores:
            st.warning("Sans effet avec ce scénario : "
                       + ", ".join(candidats[k]["description"] or k for k in sorted(ignores))
                       + ". Ses aliments ont leur propre composition : changez-la dans "
                         "« Mes aliments ».", icon=":material/info:")
        st.markdown("**Paramètres étudiés** : modifiez les bornes si besoin, décochez pour exclure.")
        table = st.data_editor(
            pd.DataFrame(lignes), hide_index=True, width="stretch", num_rows="fixed",
            key=f"sens_table::{scen}::{len(choisis)}",
            disabled=["paramètre", "section", "scénario", "origine de la plage"],
            column_config={"inclure": st.column_config.CheckboxColumn("Inclure", width="small"),
                           "scénario": st.column_config.NumberColumn("Valeur du scénario",
                                                                     format="%.4g"),
                           "bas": st.column_config.NumberColumn("Bas", format="%.4g"),
                           "haut": st.column_config.NumberColumn("Haut", format="%.4g")})
        with st.container(horizontal=True, vertical_alignment="bottom"):
            ajout = st.selectbox(f"Ajouter un paramètre ({len(candidats)} disponibles)",
                                 [k for k in candidats if k not in choisis], index=None,
                                 placeholder="Chercher : aération, ration, nitrification…",
                                 format_func=lambda k: f"{candidats[k]['description'] or k} "
                                                       f"({candidats[k]['section']} · {k})")
            if st.button("Ajouter", icon=":material/add:", disabled=ajout is None):
                choisis.append(str(ajout))
                st.rerun()

        retenus = table[table["inclure"]]
        erreurs = [f"{r['paramètre']} : bas ≥ haut" for _, r in retenus.iterrows()
                   if not r["bas"] < r["haut"]]
        n_runs = 1 + 2 * len(retenus)
        estim = n_runs * duree * PRECISIONS[precision][2]
        for e in erreurs:
            st.error(e, icon=":material/error:")
        st.caption(f"{len(retenus)} paramètre(s) → {n_runs} simulations de {duree} j, "
                   f"≈ {_duree_txt(estim)} de calcul.")
        if st.button("Lancer l'étude", type="primary", icon=":material/play_arrow:",
                     disabled=bool(erreurs) or retenus.empty):
            vars_ = [{"cle": r["paramètre"], "bas": float(r["bas"]), "haut": float(r["haut"])}
                     for _, r in retenus.iterrows()]
            jid = jobs.soumettre("sensibilite",
                                 f"Sensibilité · {scen} · {len(vars_)} paramètres · {duree} j",
                                 {"params": params, "variables": vars_}, par=email)
            _journaliser(email, "calcul lancé", f"n° {jid} sensibilité, {scen}, {n_runs} runs")
            st.session_state["sens_voir"] = jid
            _soumis(jid)

    with resultats:
        job = _choisir_resultat("sensibilite", email, droits, "sens")
        if job is None:
            return
        r = job["resultat"]
        ind = st.selectbox("Indicateur", list(_LIB_IND), format_func=_LIB_IND.get, key="sens_ind")
        lignes = etudes.tornade(r, ind)
        ref = r["base"].get(ind)
        st.caption(f"Référence (scénario) : **{_fmt(ref, '', 4)}** {_LIB_IND[ind]} · "
                   f"{r['duree_j']:.0f} j simulés.")
        echecs = [x["cle"] for x in lignes if x["echec"]]
        if echecs:
            st.warning("Simulation en échec à une borne pour : " + ", ".join(echecs)
                       + ". Réduisez la plage de ces paramètres.", icon=":material/warning:")
        noms = [f"{x['cle']} ({x['bas']:g} → {x['haut']:g})" for x in lignes][::-1]
        spec = {
            **ANIMATION, "color": [cmp.PALETTE[0], cmp.PALETTE[1]],
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"},
                        "valueFormatter": "%+,.3g"},
            "legend": {"top": 0},
            "grid": {"left": 12, "right": 24, "top": 30, "bottom": 10, "containLabel": True},
            "xAxis": {"type": "value", "name": "écart à la référence", "nameLocation": "middle",
                      "nameGap": 26},
            "yAxis": {"type": "category", "data": noms, "axisLabel": {"fontSize": 11}},
            "series": [
                {"name": "paramètre au bas", "type": "bar", "barGap": "10%", "barWidth": "38%",
                 "data": [None if not math.isfinite(x["delta_bas"]) else round(x["delta_bas"], 6)
                          for x in lignes][::-1]},
                {"name": "paramètre au haut", "type": "bar", "barWidth": "38%",
                 "data": [None if not math.isfinite(x["delta_haut"]) else round(x["delta_haut"], 6)
                          for x in lignes][::-1]},
            ],
        }
        with _panel(f"Effet sur : {_LIB_IND[ind]}"):
            st.echarts_chart(spec, height=max(260, 34 * len(lignes) + 80),
                             alt=f"Tornade de sensibilité sur {_LIB_IND[ind]}")
        df = pd.DataFrame(lignes).drop(columns=["echec"])
        st.dataframe(df, hide_index=True, width="stretch", column_config={
            "cle": "Paramètre", "bas": "Bas", "haut": "Haut", "defaut": "Valeur du scénario",
            "valeur_bas": st.column_config.NumberColumn("Indicateur au bas", format="%.4g"),
            "valeur_haut": st.column_config.NumberColumn("Indicateur au haut", format="%.4g"),
            "delta_bas": st.column_config.NumberColumn("Écart au bas", format="%+.4g"),
            "delta_haut": st.column_config.NumberColumn("Écart au haut", format="%+.4g"),
            "amplitude": st.column_config.NumberColumn("Écart max", format="%.4g")})
        st.download_button("Télécharger (CSV)", _csv(df), f"sensibilite_{job['id']}_{ind}.csv",
                           "text/csv", icon=":material/download:")
        st.caption("Un paramètre « à caler » aussi influent qu'un choix de conduite signifie que "
                   "le modèle doit être calé sur vos mesures avant de conclure sur ce choix.")


# ----------------------------------------------------------------- optimisation
def _limites_proches(r: dict[str, Any]) -> list[str]:
    """Limites sanitaires que l'optimum touche à moins de 5 % près."""
    lim, ind = r.get("contraintes") or {}, r["ind_opt"]
    return [f"{nom} {ind[k]:.2f} pour une limite de {lim[c]:g}"
            for nom, k, c, sens in (("O₂ minimum", "o2_min", "min_o2_limit", 1),
                                    ("NH₃ libre", "nh3_max", "max_uia_limit", -1),
                                    ("nitrite", "no2_max", "max_no2_limit", -1))
            if lim.get(c) and ind.get(k) is not None and sens * (ind[k] - lim[c]) > -0.05 * lim[c]
            and abs(ind[k] - lim[c]) < 0.05 * lim[c]]


def _optimisation_page() -> None:
    acces = _droit_calculs()
    if acces is None:
        return
    email, droits = acces
    st.title("Optimisation de la conduite", icon=":material/trending_up:", anchor=False)
    st.caption("Cherche la ration, l'O₂ visé et la MES cible qui donnent la meilleure marge "
               "sans dépasser les limites sanitaires (méthode de Hooke-Jeeves, recherche locale). "
               "Le modèle n'est pas calé : l'optimum est une piste à tester, pas une consigne.")
    nouveau, resultats = st.tabs(["Nouvelle optimisation", "Résultats"])

    with nouveau:
        scen, params, duree, precision = _scenario_et_conditions("opt", "Rapide")
        b = etudes.BORNES_OPT
        st.caption(f"Plages explorées : ration {b['feed_frac'][0]}–{b['feed_frac'][1]}, "
                   f"O₂ visé {b['target_do'][0]}–{b['target_do'][1]} mg/L, MES cible "
                   f"{b['tss_cible'][0]:.0f}–{b['tss_cible'][1]:.0f} mg/L. Le pilote est activé "
                   "pendant la recherche.")
        c1, c2 = st.columns(2)
        max_eval = c1.slider("Évaluations par départ", 10, 80, 30, 5,
                             help="Au-delà de 40, la recherche a en général convergé.")
        n_dep = c2.slider("Points de départ", 1, 4, 3,
                          help="Le premier est le réglage du scénario ; les autres sont répartis "
                               "dans les plages. Plusieurs départs limitent le risque d'optimum "
                               "local.")
        st.markdown("**Limites sanitaires** (un réglage qui les dépasse est pénalisé)")
        c1, c2, c3, c4 = st.columns(4)
        contraintes = {
            "min_o2_limit": c1.number_input("O₂ minimum (mg/L)", 1.0, 8.0, 3.5, 0.1),
            "max_uia_limit": c2.number_input("NH₃ libre max (mg N/L)", 0.01, 0.5, 0.08, 0.01),
            "max_no2_limit": c3.number_input("Nitrite max (mg N/L)", 0.1, 20.0, 2.0, 0.1),
            "max_density_kg_m3": c4.number_input("Densité max (kg/m³)", 5.0, 100.0, 35.0, 1.0),
        }
        estim = (max_eval * n_dep + 2) * duree * PRECISIONS[precision][2]
        st.caption(f"Au plus {max_eval * n_dep + 2} simulations de {duree} j, "
                   f"≈ {_duree_txt(estim)} au maximum (moins si la recherche converge avant).")
        if st.button("Lancer l'optimisation", type="primary", icon=":material/play_arrow:"):
            jid = jobs.soumettre("optimisation",
                                 f"Optimisation · {scen} · {n_dep} départ(s) × {max_eval} · {duree} j",
                                 {"params": params, "max_eval": max_eval, "n_departs": n_dep,
                                  "contraintes": contraintes}, par=email)
            _journaliser(email, "calcul lancé", f"n° {jid} optimisation, {scen}")
            st.session_state["opt_voir"] = jid
            _soumis(jid)

    with resultats:
        job = _choisir_resultat("optimisation", email, droits, "opt")
        if job is None:
            return
        r = job["resultat"]
        code = str(((job.get("params") or {}).get("params") or {}).get("monnaie") or "")
        code = code if code in MONNAIES else None
        best = r["departs"][r["meilleur"]]
        dep0 = r["departs"][0]["x0"]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Ration", f"{best['feed_frac']:.3f}", f"{best['feed_frac'] - dep0[0]:+.3f}",
                  delta_color="off")
        c2.metric("O₂ visé (mg/L)", f"{best['target_do']:.2f}",
                  f"{best['target_do'] - dep0[1]:+.2f}", delta_color="off")
        c3.metric("MES cible (mg/L)", f"{best['tss_cible']:.0f}",
                  f"{best['tss_cible'] - dep0[2]:+.0f}", delta_color="off")
        gain = r["ind_opt"]["marge"] - r["ind_base"]["marge"]
        c4.metric("Marge" + (f" ({code})" if code else ""), _fmt(r["ind_opt"]["marge"], "", 0),
                  f"{gain:+.0f}")
        if best["penalty"] and best["penalty"] > 0:
            st.error("Même le meilleur réglage dépasse une limite sanitaire : assouplissez les "
                     "limites ou changez le scénario.", icon=":material/error:")
        non_conv = [i + 1 for i, d in enumerate(r["departs"]) if d["n_eval"] >= d["max_eval"]]
        if non_conv:
            st.warning(f"Départ(s) {', '.join(map(str, non_conv))} arrêté(s) au nombre maximal "
                       "d'évaluations : la recherche n'avait peut-être pas fini. Relancez avec "
                       "plus d'évaluations.", icon=":material/warning:")
        noms_b = {"feed_frac": "la ration", "target_do": "l'O₂ visé", "tss_cible": "la MES cible"}
        en_borne = [f"{noms_b[k]} ({best[k]:g}, borne {'basse' if abs(best[k] - lo) < 1e-6 else 'haute'})"
                    for k, (lo, hi) in etudes.BORNES_OPT.items()
                    if abs(best[k] - lo) < 1e-6 or abs(best[k] - hi) < 1e-6]
        if en_borne:
            st.warning("Optimum au bord de la plage explorée pour " + ", ".join(en_borne)
                       + " : le meilleur réglage est peut-être au-delà, hors de ce que "
                       "l'optimiseur a le droit d'essayer.", icon=":material/warning:")
        proches = _limites_proches(r)
        if proches:
            st.warning("Le meilleur réglage est collé à une limite sanitaire (" + " ; ".join(proches)
                       + ") : il ne reste aucune marge de sécurité. Dans un vrai bassin, prenez un "
                       "réglage plus prudent.", icon=":material/health_and_safety:")
        if r.get("pilote_force"):
            st.info("Le scénario avait le pilote coupé ; l'optimum suppose le pilote activé.",
                    icon=":material/info:")

        st.subheader("Scénario contre optimum", anchor=False)
        df = cmp.tableau_indicateurs([("Scénario", r["ind_base"]), ("Optimum", r["ind_opt"])],
                                     code)
        st.dataframe(df, hide_index=True, width="stretch", column_config={
            "Scénario": st.column_config.NumberColumn(format="%.4g"),
            "Optimum": st.column_config.NumberColumn(format="%.4g"),
            "écart Optimum (%)": st.column_config.NumberColumn(format="%+.1f %%")})

        st.subheader("Points de départ", anchor=False)
        dep = pd.DataFrame([{"départ": i + 1, "ration départ": d["x0"][0],
                             "O₂ départ": d["x0"][1], "MES départ": d["x0"][2],
                             "ration trouvée": d["feed_frac"], "O₂ trouvé": d["target_do"],
                             "MES trouvée": d["tss_cible"], "marge": d["net_margin"],
                             "limites respectées": not (d["penalty"] and d["penalty"] > 0),
                             "évaluations": d["n_eval"]} for i, d in enumerate(r["departs"])])
        st.dataframe(dep, hide_index=True, width="stretch",
                     column_config={c: st.column_config.NumberColumn(format="%.3g")
                                    for c in dep.columns if c not in ("départ", "évaluations",
                                                                      "limites respectées")})
        marges = [d["net_margin"] for d in r["departs"]]
        if len(marges) > 1 and max(marges) - min(marges) > 0.02 * abs(max(marges)):
            st.caption("Les départs aboutissent à des marges différentes : il existe plusieurs "
                       "optimums locaux. Le meilleur est retenu.")

        series = []
        for i, d in enumerate(r["departs"]):
            series.append({"name": f"départ {i + 1}", "type": "line", "showSymbol": True,
                           "symbolSize": 5, "data": [[k + 1, round(h["net_margin"], 2)]
                                                     for k, h in enumerate(d["history"])]})
        with _panel("Marge à chaque évaluation", "Les points pénalisés (limites dépassées) "
                    "restent tracés avec leur marge brute."):
            st.echarts_chart({**ANIMATION, "color": list(cmp.PALETTE),
                              "tooltip": {"trigger": "axis"}, "legend": {"top": 0},
                              "grid": {"left": 12, "right": 18, "top": 30, "bottom": 24,
                                       "containLabel": True},
                              "xAxis": {"type": "value", "name": "évaluation", "min": 1},
                              "yAxis": {"type": "value", "name": "marge", "scale": True},
                              "series": series}, height=280, alt="Marge par évaluation")

        if "enregistrer_scenario" in droits:
            with st.container(horizontal=True, vertical_alignment="bottom"):
                nom = st.text_input("Enregistrer l'optimum comme scénario",
                                    placeholder="ex. Optimum ration été", key="opt_nom")
                if st.button("Enregistrer", icon=":material/save:", disabled=not nom.strip()
                             or not _remplacement_accepte(nom, "opt")):
                    if _is_default_name(nom):
                        st.error("« Défaut » est protégé.", icon=":material/lock:")
                    else:
                        path = save_scenario(nom, r["params_opt"])
                        _journaliser(email, "scénario enregistré", f"{path.stem} (optimum n° "
                                                                   f"{job['id']})")
                        st.success(f"Scénario « {path.stem} » enregistré : il apparaît dans "
                                   "Simulation et Comparer.", icon=":material/check:")


def _remplacement_accepte(nom: str, cle: str) -> bool:
    """Case à cocher si ce nom est déjà celui d'un scénario ; vrai si l'on peut enregistrer."""
    pris = _scenario_existant(nom)
    return pris is None or st.checkbox(f"Remplacer « {pris} », qui existe déjà",
                                       key=f"{cle}_remplacer::{pris}")


# ----------------------------------------------------------------- calage
_VRAIS_DEFAUT = {"fish.f_floc_diet_max": 0.5, "bio.mu_max_AOB": 0.75,
                 "bio.mu_max_NOB": 0.9, "bio.k_H_XF": 3.0}


def _params_calage(prefixe: str) -> tuple[str, dict[str, Any], str]:
    noms = [DEFAULT_SCENARIO] + [n for n in list_scenarios() if not _is_default_name(n)]
    c1, c2 = st.columns([3, 1])
    scen = c1.selectbox("Paramètres de départ (scénario)", noms, key=f"{prefixe}_scen",
                        help="Le calage part des valeurs de ce scénario. Durée, volume, nombre "
                             "de poissons, aliment et température viennent du bassin.")
    precision = c2.selectbox("Précision", list(PRECISIONS), index=list(PRECISIONS).index("Rapide"),
                             key=f"{prefixe}_prec",
                             help="Finesse du calcul de chaque simulation. « Rapide » suffit "
                                  "pour caler ; plus précis = beaucoup plus long.")
    return scen, _params_compares([scen], [], None, precision, _acces()[0])[0][1], precision


def _choix_blocs(prefixe: str) -> tuple[list[str], int]:
    blocs = st.multiselect("Blocs à caler (dans cet ordre)", list(calage.BLOCS),
                           default=["croissance"], key=f"{prefixe}_blocs",
                           format_func=lambda b: calage.BLOCS[b]["libelle"],
                           help="Un bloc = un groupe de mesures et le ou les réglages qu'elles "
                                "permettent d'ajuster. Gardez l'ordre : croissance, puis "
                                "nitrification, puis solides.")
    for b in blocs:
        info = calage.BLOCS[b]
        lignes = " ; ".join(f"`{c}` = {calage.PARAM_SENS.get(c, c)} (cherché entre {lo:g} "
                            f"et {hi:g})" for c in info["params"] for lo, hi in [calage.bornes(c)])
        st.caption(f"**{info['libelle']}** — réglage(s) ajusté(s) : {lignes}. {info['conseil']}")
    max_eval = st.slider("Simulations par bloc (au plus)", 10, 80, 30, 5, key=f"{prefixe}_eval",
                         help="Le calage essaie des valeurs l'une après l'autre ; chaque essai "
                              "est une simulation complète du cycle. Plus d'essais = résultat "
                              "plus fin, mais plus long.")
    return blocs, max_eval


def _estimation(duree_d: float, blocs: list[str], max_eval: int, precision: str) -> str:
    n = 2 + len(blocs) * (max_eval + 2)
    return (f"≈ {n} simulations de {duree_d:.0f} j, "
            f"{_duree_txt(n * duree_d * PRECISIONS[precision][2])} de calcul au plus")


_AIDE_CALAGE = """
**C'est quoi ?** Le modèle contient des réglages qu'on ne connaît pas bien pour *votre*
ferme : par exemple la part du repas que le poisson tire du floc, ou la vitesse des bactéries
qui éliminent l'ammoniac. Le calage cherche les valeurs de ces réglages qui font coller la
simulation à **ce qui a vraiment été mesuré** dans un bassin.

**Pourquoi ?** Tant que le modèle n'est pas calé, ses chiffres (poids final, TAN, marge…) sont
des ordres de grandeur. Calé sur votre bassin, il prévoit mieux le cycle suivant et ses
conseils deviennent plus fiables.

**Qui ?** Les chercheurs et les administrateurs lancent le calage. Le nom de la personne qui
l'a lancé est gardé avec le calcul (onglet Résultats) et dans le journal. Les mesures, elles,
sont notées par n'importe qui dans la page **Saisie terrain**.

**Pour quel bassin, avec quelles mesures ?** Le bassin choisi dans le premier onglet. On
utilise tout ce qui a été noté pour lui dans Saisie terrain :

1. **Ce que la ferme a fait**, rejoué tel quel : aliment distribué chaque jour, température,
   puis carbone, bicarbonate, purge, eau changée, sel, phosphore s'ils sont notés ;
2. **Ce qu'on a mesuré**, qui sert de cible : pesées (poids moyen), TAN, NO2, NO3, MES
   (ou cône Imhoff converti), etc.

Les données sont copiées au lancement : le calage reste rejouable même si on corrige les
mesures ensuite.

**Comment ça se passe ?**

1. Choisissez le bassin et le **scénario de départ** (les valeurs de départ des réglages).
2. Choisissez les **blocs**, toujours dans cet ordre : *Croissance* (avec les pesées), puis
   *Nitrification* (TAN, NO2, NO3), puis *Solides* (MES). Chaque bloc ne touche qu'à 1 ou 2
   réglages : en changer trop à la fois donnerait des valeurs au hasard.
3. Cliquez **Lancer le calage**. Le calcul tourne en arrière-plan (plusieurs dizaines de
   simulations) ; vous pouvez fermer la page.
4. Dans **Résultats**, vérifiez que l'erreur a baissé, que les courbes passent près des points
   mesurés et qu'aucun réglage n'est « à la borne ».
5. Si c'est bon, créez une **fiche de calage** : elle fige les valeurs trouvées. Elle ne passe
   « validée » qu'après avoir bien prévu un **autre** cycle sans être recalée.

**Les 4 onglets**

- **Caler sur un bassin** : le vrai calage, sur vos mesures.
- **Expérience jumelle** : un *test de l'outil*, pas de votre bassin. Le modèle fabrique de
  fausses mesures à partir de valeurs « cachées » que vous choisissez, puis on vérifie que le
  calage les retrouve. Sert à savoir si un protocole de mesures (combien de pesées, d'analyses)
  suffit **avant** de le faire sur le terrain.
- **Résultats** : les calages terminés, avec avant / après.
- **Fiches** : les valeurs calées gardées, avec leur version et leur statut.

**Ce qu'il faut pour un bon calage** : l'aliment noté presque tous les jours, au moins 4
pesées sur le cycle, TAN et NO2 3 fois par semaine, une MES pesée par semaine.
"""


def _calage_page() -> None:
    acces = _droit_calculs()
    if acces is None:
        return
    email, droits = acces
    st.title("Calage", icon=":material/model_training:", anchor=False)
    st.caption("Faire coller le modèle à un vrai bassin : il rejoue ce que la ferme a fait, "
               "compare aux mesures, puis ajuste quelques réglages mal connus.")
    with st.expander("Comprendre le calage (à lire d'abord)", icon=":material/help:"):
        st.markdown(_AIDE_CALAGE)
    permis = _bassins_permis(email, droits)
    demandes = [d for d in ferme.demandes_recalage() if permis is None or d["bassin"] in permis]
    if demandes:  # R10 : accord donné par le responsable dans l'app mobile
        st.info("Recalage demandé par la ferme (assez de mesures réelles) : "
                + " ; ".join(f"**{d['ferme']} · {d['nom']}** (`{d['bassin']}`, le {d['demande_le'][:10]})"
                             for d in demandes)
                + ". Calez dans l'onglet « Caler sur un bassin », puis validez une fiche.",
                icon=":material/notifications:")
    nouveau, jum, resultats, onglet_fiches = st.tabs(
        ["Caler sur un bassin", "Expérience jumelle", "Résultats", "Fiches"])

    with nouveau:
        liste = _bassins_visibles()
        if not liste:
            st.info("Aucun bassin. Saisissez des mesures (page Saisie terrain) ou créez une "
                    "expérience jumelle dans l'onglet suivant.", icon=":material/info:")
        else:
            st.caption("Calage sur les mesures réelles d'un bassin, notées dans Saisie terrain.")
            bassin = st.selectbox("Bassin", liste, key="cal_bassin", format_func=_nom_bassin,
                                  help="Les bassins qui ont des données dans Saisie terrain.")
            try:
                don = calage.donnees_bassin(bassin)
            except ValueError as exc:
                st.error(str(exc), icon=":material/error:")
                don = None
            if don is not None:
                n_mes = sum(len(o) - 1 for o in don["observations"])
                n_pes = sum(1 for o in don["observations"] if "w_mean_g" in o)
                c = st.columns(4)
                c[0].metric("Durée couverte", f"{don['duree_d']} j",
                            help="Du premier au dernier jour noté pour ce bassin.")
                c[1].metric("Mesures utilisables", n_mes,
                            help="Nombre de valeurs mesurées (pesées, TAN, NO2, MES…) qui "
                                 "servent de cible.")
                c[2].metric("Pesées", n_pes, help="Jours avec un poids moyen mesuré. Il en faut "
                                                  "au moins 4 pour caler la croissance.")
                c[3].metric("Jours avec aliment noté", f"{don['jours_aliment']} / {don['duree_d']}",
                            help="Les jours sans aliment noté, le modèle met sa propre ration : "
                                 "le calage de la croissance devient moins sûr.")
                if calage.est_jumeau(bassin):
                    st.info("Bassin d'expérience jumelle : ses mesures sont fabriquées par le "
                            "modèle. Lancez plutôt le calage depuis l'onglet « Expérience "
                            "jumelle » pour comparer aux valeurs cachées.", icon=":material/science:")
                if don["jours_aliment"] < 0.8 * don["duree_d"]:
                    st.warning("L'aliment n'est noté que pour une partie des jours : les autres "
                               "jours, le modèle reprend sa propre ration. Le calage de la "
                               "croissance sera peu fiable.", icon=":material/warning:")
                rejoues = [terrain.PAR_CLE[k].libelle for k in terrain.REJEU_ACTIONS
                            if k in don["actions"]]
                auto = [terrain.PAR_CLE[k].libelle for k in terrain.REJEU_ACTIONS
                        if k not in don["actions"]]
                if rejoues:
                    st.info("**Apports rejoués tels que notés** : " + ", ".join(rejoues)
                            + ". Pour ceux-là, le modèle ne décide plus rien : un jour sans "
                              "valeur compte comme « rien fait » (ou aucun mort).",
                            icon=":material/replay:")
                if auto:
                    st.caption("Décidés par le modèle (jamais notés pour ce bassin) : "
                               + ", ".join(auto) + ". Si c'était différent dans la ferme, le "
                               "calage en sera faussé : notez-les.")
                imh = don.get("imhoff") or {}
                if imh.get("jours_convertis"):
                    st.info(f"**Cône Imhoff converti en MES** pour {imh['jours_convertis']} jour(s) "
                            f"sans MES pesée : MES ≈ {imh['rapport']:.1f} × Imhoff, rapport "
                            f"estimé sur {imh['paires']} jours où les deux ont été mesurés "
                            f"(variation {imh['cv']:.0%}). Ces valeurs sont moins sûres qu'une "
                            "pesée : gardez au moins une MES pesée par semaine.",
                            icon=":material/science:")
                elif imh.get("paires") is not None and not imh.get("utilisable"):
                    st.caption(f"Imhoff non utilisé pour le calage : {imh['raison']}.")
                if n_pes < 4:
                    st.warning("Moins de 4 pesées : la croissance ne peut pas être calée "
                               "sérieusement.", icon=":material/warning:")
                if not don["n_poissons"] or not don["volume_m3"]:
                    st.warning("Nombre de poissons ou volume non renseignés (page Mesures) : "
                               "ceux du scénario sont utilisés.", icon=":material/warning:")
                scen, params, precision = _params_calage("cal")
                blocs, max_eval = _choix_blocs("cal")
                st.caption(_estimation(don["duree_d"], blocs, max_eval, precision) + ".")
                if st.button("Lancer le calage", type="primary", icon=":material/play_arrow:",
                             disabled=not blocs or not n_mes, key="cal_go"):
                    jid = jobs.soumettre(
                        "calage", f"Calage · {bassin} · {', '.join(blocs)} · départ {scen}",
                        {"params": params, "donnees": don, "blocs": blocs, "max_eval": max_eval},
                        par=email)
                    _journaliser(email, "calcul lancé", f"n° {jid} calage, {bassin}")
                    st.session_state["cal_voir"] = jid
                    _soumis(jid)

    with jum:
        st.caption("On choisit des valeurs « vraies » cachées, le modèle fabrique les mesures "
                   "d'un cycle selon un protocole de prélèvement, avec le bruit des appareils, "
                   "puis on cale en partant des valeurs par défaut. Si les valeurs cachées sont "
                   "retrouvées, l'outil et le protocole conviennent. Cela teste l'outil, pas "
                   "la justesse du modèle.")
        scen, params, precision = _params_calage("jum")
        c1, c2, c3, c4 = st.columns(4)
        duree = c1.select_slider("Durée du cycle (jours)", [28, 42, 56, 84, 112, 140, 180], 84,
                                 key="jum_duree", help="Durée du faux cycle dont on fabrique les "
                                                       "mesures.")
        proto = c2.selectbox("Protocole de mesures", list(calage.PROTOCOLES), index=1,
                             format_func=lambda k: calage.PROTOCOLES[k]["libelle"], key="jum_proto",
                             help="À quelle fréquence on pèse et on analyse l'eau. On teste ici "
                                  "si ce rythme suffit pour retrouver les réglages.")
        err = c3.slider("Erreur sur l'aliment noté (%)", -20, 20, 0, 5, key="jum_err",
                        help="Simule une balance fausse ou des sacs mal comptés.")
        graine = c4.number_input("Tirage du bruit", 0, 999, 1, key="jum_graine",
                                 help="Changer le tirage pour vérifier que le résultat ne tient "
                                      "pas au hasard.")
        pr = calage.PROTOCOLES[proto]
        st.caption(f"Protocole « {pr['libelle']} » : pesée tous les {pr['pesee_j']} j, "
                   f"TAN et NO2 {len(pr['tan'])}×/semaine, NO3 et PO4 {len(pr['no3'])}×/semaine, "
                   f"MES {len(pr['tss'])}×/semaine, alcalinité {len(pr['alk'])}×/semaine ; "
                   "température, O2 et pH chaque jour.")
        st.caption("Cochez « Modifier » pour les réglages à cacher et donnez leur valeur "
                   "« vraie ». Les autres restent aux valeurs du scénario.")
        lignes = [{"cacher": k == "fish.f_floc_diet_max", "paramètre": k,
                   "signification": calage.PARAM_SENS.get(k, ""),
                   "défaut": etudes.valeur_base(params, k), "valeur cachée": v,
                   "plage": "{:g} – {:g}".format(*calage.bornes(k))}
                  for k, v in _VRAIS_DEFAUT.items()]
        table = st.data_editor(pd.DataFrame(lignes), hide_index=True, width="stretch",
                               num_rows="fixed", key="jum_vrais",
                               disabled=["paramètre", "signification", "défaut", "plage"],
                               column_config={"cacher": st.column_config.CheckboxColumn(
                                   "Modifier", width="small",
                                   help="Coché : ce réglage prend la valeur cachée pour fabriquer "
                                        "les mesures, et le calage doit la retrouver."),
                                   "défaut": st.column_config.NumberColumn(
                                       format="%.4g", help="Valeur du scénario : le calage part "
                                                           "de là."),
                                   "plage": st.column_config.TextColumn(
                                       help="Le calage ne cherche qu'entre ces deux valeurs."),
                                   "valeur cachée": st.column_config.NumberColumn(
                                       format="%.4g", help="La « vraie » valeur, que le calage "
                                                           "ne connaît pas.")})
        vrais = {r["paramètre"]: float(r["valeur cachée"]) for _, r in table.iterrows()
                 if r["cacher"]}
        hors = [k for k, v in vrais.items()
                if not calage.bornes(k)[0] <= v <= calage.bornes(k)[1]]
        for k in hors:
            st.error(f"{k} : la valeur cachée sort de la plage de calage.", icon=":material/error:")
        blocs, max_eval = _choix_blocs("jum")
        st.caption(_estimation(duree, blocs, max_eval, precision)
                   + ", plus une simulation pour fabriquer les mesures.")
        sans_ferme = (_bassins_permis(email, droits) is not None
                      and not ferme.fermes_utilisateur(email))
        if sans_ferme:              # le bassin jumeau serait rangé nulle part, donc invisible
            st.warning(_SANS_FERME, icon=":material/lock:")
        peut = "saisie_terrain" in droits and not sans_ferme
        if st.button("Fabriquer les mesures et lancer le calage", type="primary",
                     icon=":material/science:", disabled=bool(hors) or not blocs or not peut,
                     key="jum_go"):
            with st.spinner("Simulation aux valeurs cachées…"):
                jm = calage.jumeau(params, vrais, duree_d=int(duree), protocole=proto,
                                   graine=int(graine), erreur_aliment=err / 100.0)
                nom = f"{datetime.now():%m%d-%H%M%S}"
                bassin = calage.enregistrer_jumeau(nom, jm, par=email)
                if _bassins_permis(email, droits) is not None:      # rangé dans sa ferme
                    _rattacher_nouveaux([bassin], ferme.fermes_utilisateur(email)[0], email)
                don = calage.donnees_bassin(bassin)
            # Le calage part du scénario, pas des valeurs cachées.
            jid = jobs.soumettre(
                "calage", f"Jumeau · {bassin} · {pr['libelle']} · {', '.join(blocs)}",
                {"params": params, "donnees": don, "blocs": blocs, "max_eval": max_eval,
                 "vrais": vrais}, par=email)
            _journaliser(email, "calcul lancé", f"n° {jid} expérience jumelle {bassin}")
            st.session_state["cal_voir"] = jid
            st.caption(f"Mesures fabriquées sous le bassin « {bassin} » (visible dans Mesures).")
            _soumis(jid)

    with resultats:
        job = _choisir_resultat("calage", email, droits, "cal")
        if job is not None:
            _resultat_calage(job, email, droits)
    with onglet_fiches:
        _fiches_onglet(email, droits)


def _resultat_calage(job: dict[str, Any], email: str, droits: frozenset[str]) -> None:
    r = job["resultat"]
    st.caption(f"Lancé par **{job.get('cree_par') or '?'}** le "
               f"{(job.get('cree_le') or '')[:16].replace('T', ' ')} UTC · calcul n° {job['id']}")
    st.caption("À lire dans l'ordre : l'erreur a-t-elle baissé ? les courbes passent-elles "
               "près des points mesurés ? un réglage est-il collé à une borne ?")
    st.caption(f"Bassin **{r['bassin']}** · {r['duree_d']} j · {r['n_mesures']} mesures · "
               f"aliment noté {r['jours_aliment']} j · apports rejoués : "
               f"{', '.join(terrain.PAR_CLE[k].libelle.lower() for k in r.get('actions_rejouees', [])) or 'aucun'}"
               f" · empreinte des données `{r['empreinte']}`")
    if r.get("retrouves"):
        ok = sum(1 for x in r["retrouves"] if x["retrouve"])
        n = len(r["retrouves"])
        (st.success if ok == n else st.warning)(
            f"Expérience jumelle : {ok} paramètre(s) sur {n} retrouvé(s) à 10 % de leur plage "
            "près.", icon=":material/science:")
        st.dataframe(pd.DataFrame([{
            "paramètre": x["cle"], "valeur cachée": x["vrai"], "valeur calée": x["cale"],
            "écart (% de la plage)": 100.0 * x["ecart_plage"], "retrouvé": x["retrouve"]}
            for x in r["retrouves"]]), hide_index=True, width="stretch",
            column_config={c: st.column_config.NumberColumn(format="%.3g")
                           for c in ("valeur cachée", "valeur calée", "écart (% de la plage)")})
        st.caption("Un paramètre non retrouvé alors que l'erreur baisse est mal identifiable "
                   "avec ce protocole : d'autres valeurs expliquent aussi bien les mesures.")
    else:
        st.warning("Calage sur un seul jeu de données : ce n'est pas une validation. Il faut "
                   "ensuite prédire un autre cycle sans recaler et mesurer l'erreur.",
                   icon=":material/warning:")

    lignes = []
    for e in r["etapes"]:
        if e["ignore"]:
            st.caption(f"Bloc {calage.BLOCS[e['bloc']]['libelle']} ignoré : {e['raison']}.")
            continue
        for q in e["params"]:
            lignes.append({"bloc": calage.BLOCS[e["bloc"]]["libelle"], "paramètre": q["cle"],
                           "signification": calage.PARAM_SENS.get(q["cle"], ""),
                           "départ": q["avant"], "calé": q["apres"],
                           "plage": f"{q['bas']:g} – {q['haut']:g}",
                           "à la borne": q["a_la_borne"], "simulations": e["n_eval"]})
    if lignes:
        with _panel("Paramètres calés"):
            st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch",
                         column_config={c: st.column_config.NumberColumn(format="%.4g")
                                        for c in ("départ", "calé")})
        if any(x["à la borne"] for x in lignes):
            st.warning("Un paramètre est à une borne de sa plage : la vraie valeur est peut-être "
                       "au-delà, ou un autre mécanisme manque au modèle. Ne pas l'utiliser tel "
                       "quel.", icon=":material/warning:")

    av, ap = r["rmse_avant"], r["rmse_apres"]
    err = pd.DataFrame([{"mesure": calage.OBS_LIBELLES.get(k, k), "erreur avant": av.get(k),
                         "erreur après": ap.get(k),
                         "variation (%)": (100.0 * (ap[k] - av[k]) / av[k]
                                           if k in ap and av.get(k) else None)}
                        for k in sorted(av)])
    with _panel("Erreur moyenne (RMSE) sur toutes les mesures",
                "Écart moyen entre le modèle et les mesures, dans l'unité de chaque mesure : "
                "plus c'est petit, mieux le modèle colle. Une mesure qui n'était pas visée "
                "par les blocs choisis peut se dégrader."):
        st.dataframe(err, hide_index=True, width="stretch",
                     column_config={c: st.column_config.NumberColumn(format="%.3g")
                                    for c in ("erreur avant", "erreur après", "variation (%)")})

    cales = [o for e in r["etapes"] if not e["ignore"] for o in calage.BLOCS[e["bloc"]]["obs"]]
    cles = sorted((k for k in r["courbes_apres"] if k != "jours"),
                  key=lambda c: (c not in cales, cales.index(c) if c in cales else 0, c))
    if cles:
        k = st.selectbox("Courbe", cles, format_func=lambda c: calage.OBS_LIBELLES.get(c, c),
                         key=f"cal_courbe_{job['id']}")
        jours = r["courbes_apres"]["jours"]
        mes = [[o["t_d"], o[k]] for o in r["observations"] if k in o]
        series = [
            {"name": "modèle avant", "type": "line", "showSymbol": False,
             "lineStyle": {"type": "dashed"},
             "data": [[j, round(v, 4)] for j, v in zip(jours, r["courbes_avant"][k])]},
            {"name": "modèle calé", "type": "line", "showSymbol": False,
             "data": [[j, round(v, 4)] for j, v in zip(jours, r["courbes_apres"][k])]},
            {"name": "mesures", "type": "scatter", "symbolSize": 7, "data": mes},
        ]
        st.echarts_chart({**ANIMATION, "color": list(cmp.PALETTE),
                          "tooltip": {"trigger": "axis"}, "legend": {"top": 0},
                          "grid": {"left": 12, "right": 18, "top": 30, "bottom": 24,
                                   "containLabel": True},
                          "xAxis": {"type": "value", "name": "jour"},
                          "yAxis": {"type": "value", "scale": True,
                                    "name": calage.OBS_LIBELLES.get(k, k)},
                          "series": series}, height=320, alt="Modèle et mesures")

    if r["valeurs"] and not r.get("vrais"):
        with _panel("Créer une fiche de calage", "La fiche fige ces valeurs avec une copie des "
                    "données. Même nom = version suivante. Elle sert ensuite dans Simulation."):
            with st.container(horizontal=True, vertical_alignment="bottom"):
                nom_f = st.text_input("Nom", placeholder="ex. Ferme A — croissance",
                                      key=f"fic_nom_{job['id']}")
                note_f = st.text_input("Note", placeholder="ex. cycle printemps, balance neuve",
                                       key=f"fic_note_{job['id']}")
                if st.button("Créer la fiche", icon=":material/note_add:",
                             disabled=not nom_f.strip(), key=f"fic_creer_{job['id']}"):
                    fid = fiches.creer(nom_f, job, par=email, note=note_f)
                    f = fiches.lire(fid)
                    _journaliser(email, "fiche créée", f"{f['nom']} v{f['version']}")
                    st.success(f"Fiche « {f['nom']} » version {f['version']} créée "
                               "(brouillon). Voir l'onglet Fiches.", icon=":material/check:")

    if "enregistrer_scenario" in droits and r["valeurs"] and not r.get("retrouves"):
        with st.container(horizontal=True, vertical_alignment="bottom"):
            nom = st.text_input("Enregistrer les valeurs calées comme scénario",
                                placeholder="ex. Ferme A calé 2027", key=f"cal_nom_{job['id']}")
            if st.button("Enregistrer", icon=":material/save:", disabled=not nom.strip()
                         or not _remplacement_accepte(nom, f"cal_{job['id']}"),
                         key=f"cal_save_{job['id']}"):
                if _is_default_name(nom):
                    st.error("« Défaut » est protégé.", icon=":material/lock:")
                else:
                    path = save_scenario(nom, etudes.appliquer(job["params"]["params"],
                                                               r["valeurs"]))
                    _journaliser(email, "scénario enregistré",
                                 f"{path.stem} (calage n° {job['id']}, {r['bassin']})")
                    st.success(f"Scénario « {path.stem} » enregistré.", icon=":material/check:")


def _fiches_onglet(email: str, droits: frozenset[str]) -> None:
    st.caption("Une fiche fige les valeurs d'un calage, avec une copie de ses données. Elle "
               "n'est jamais modifiée : de nouvelles données donnent une nouvelle version. "
               "Elle ne passe « validée » qu'après avoir prédit un autre jeu de données mieux "
               "que les paramètres par défaut, sans être recalée.")
    liste = [f for f in fiches.lister()
             if "toutes_fermes" in droits or f["cree_par"] == email]
    if not liste:
        st.info("Aucune fiche. Créez-en une depuis un résultat de calage (onglet Résultats).",
                icon=":material/info:")
        return
    st.dataframe(pd.DataFrame([{
        "nom": f["nom"], "version": f["version"], "statut": fiches.LIBELLE_STATUT[f["statut"]],
        "bassin": f["bassin"],
        "valeurs": ", ".join(f"{k.split('.', 1)[1]} = {v:.3g}" for k, v in f["valeurs"].items()),
        "modèle": fiches.etat_modele(f)["texte"], "créée le": f["cree_le"][:10],
        "par": f["cree_par"]} for f in liste]), hide_index=True, width="stretch")

    voulu = None
    jid = st.session_state.pop("fic_voir", None)
    if jid is not None:
        j = jobs.lire(int(jid))
        voulu = (j or {}).get("params", {}).get("fiche_id")
    ids = [f["id"] for f in liste]
    fid = st.selectbox("Fiche", ids, index=ids.index(voulu) if voulu in ids else 0,
                       format_func=lambda i: fiches.resume(next(f for f in liste if f["id"] == i)),
                       key="fic_choix")
    f = fiches.lire(int(fid))
    etat = fiches.etat_modele(f)
    with st.container(horizontal=True):
        st.badge(fiches.LIBELLE_STATUT[f["statut"]],
                 color={"brouillon": "gray", "valide": "green", "retire": "orange"}[f["statut"]])
        st.badge(etat["texte"], color="green" if etat["a_jour"] else "red")
    st.caption(f"Calcul n° {f['calcul_id']} · données `{f['empreinte_donnees']}` · modèle "
               f"`{f['empreinte_modele']}` · {f['details']['duree_d']} j · "
               f"{f['details']['n_mesures']} mesures" + (f" · {f['note']}" if f["note"] else ""))
    av, ap = f["details"]["rmse_avant"], f["details"]["rmse_apres"]
    cles = [o for e in f["details"]["etapes"] if not e["ignore"]
            for o in calage.BLOCS[e["bloc"]]["obs"]]
    st.dataframe(pd.DataFrame([{"mesure": calage.OBS_LIBELLES.get(k, k),
                                "erreur avant calage": av.get(k), "erreur après calage": ap.get(k)}
                               for k in cles]), hide_index=True, width="stretch",
                 column_config={c: st.column_config.NumberColumn(format="%.3g")
                                for c in ("erreur avant calage", "erreur après calage")})

    vals = fiches.validations(f["id"])
    with _panel("Validations et contrôles",
                "Validation : autres données, la fiche doit faire au moins aussi bien que les "
                "paramètres par défaut sur les mesures calées. Contrôle : ses propres données "
                f"rejouées avec le modèle actuel, dégradation tolérée {fiches.TOLERANCE_CONTROLE:.0%}."):
        if not vals:
            st.caption("Aucune pour l'instant.")
        else:
            st.dataframe(pd.DataFrame([{
                "date": v["cree_le"][:16].replace("T", " "),
                "type": "validation" if v["type"] == "validation" else "contrôle",
                "bassin": v["bassin"], "réussi": v["reussi"],
                **{f"{calage.OBS_LIBELLES.get(k, k)} défaut": v["rmse_defaut"].get(k) for k in cles},
                **{f"{calage.OBS_LIBELLES.get(k, k)} fiche": v["rmse_fiche"].get(k) for k in cles},
                "modèle": "actuel" if v["empreinte_modele"] == fiches.empreinte_modele()
                          else "ancien"} for v in vals]), hide_index=True, width="stretch")

    st.download_button("Télécharger le YAML", fiches.exporter_yaml(f).encode(),
                       file_name=f"fiche_{f['nom']}_v{f['version']}.yaml".replace(" ", "_"),
                       mime="text/yaml", icon=":material/download:")
    if f["statut"] == "retire" or "calculs_longs" not in droits:
        return

    autres = [b for b in _bassins_visibles() if b != f["bassin"]]
    with st.container(horizontal=True, vertical_alignment="bottom"):
        cible = st.selectbox("Valider sur", autres, index=None, key="fic_cible",
                             placeholder="Autre bassin ou autre cycle…")
        if st.button("Lancer la validation", icon=":material/fact_check:",
                     disabled=cible is None, key="fic_valider"):
            try:
                don = calage.donnees_bassin(str(cible))
                if calage.empreinte(don) == f["empreinte_donnees"]:
                    raise ValueError("mêmes données que le calage")
            except ValueError as exc:
                st.error(str(exc), icon=":material/error:")
            else:
                jid = jobs.soumettre("validation", f"Validation · {f['nom']} v{f['version']} · "
                                     f"{cible}", {"fiche_id": f["id"], "donnees": don,
                                                  "type": "validation"}, par=email)
                _journaliser(email, "calcul lancé", f"n° {jid} validation fiche {f['id']}")
                _soumis(jid)
    if calage.est_jumeau(str(cible or "")):
        st.caption("Ce bassin est une expérience jumelle : la validation ne prouve rien sur le "
                   "terrain.")
    with st.container(horizontal=True):
        if st.button("Recontrôler sur ses données", icon=":material/replay:", key="fic_ctrl",
                     help="Rejoue le calage avec le modèle actuel ; utile après un changement "
                          "du code du modèle."):
            jid = jobs.soumettre("validation", f"Contrôle · {f['nom']} v{f['version']}",
                                 {"fiche_id": f["id"], "type": "controle"}, par=email)
            _journaliser(email, "calcul lancé", f"n° {jid} contrôle fiche {f['id']}")
            _soumis(jid)
        ok, raison = fiches.peut_valider(f["id"])
        if f["statut"] == "brouillon":
            if st.button("Marquer validée", icon=":material/verified:", disabled=not ok,
                         key="fic_ok", help=raison or None):
                fiches.changer_statut(f["id"], "valide", par=email)
                _journaliser(email, "fiche validée", f"{f['nom']} v{f['version']}")
                st.rerun()
        if st.button("Retirer", icon=":material/block:", key="fic_retirer",
                     help="Ne plus proposer cette fiche. Elle reste consultable."):
            fiches.changer_statut(f["id"], "retire", par=email)
            _journaliser(email, "fiche retirée", f"{f['nom']} v{f['version']}")
            st.rerun()
    if f["statut"] == "brouillon" and not ok:
        st.caption(f"Pour la marquer validée : {raison}.")


def _choix_fiche(params: dict[str, Any] | None, expert: bool) -> dict[str, Any] | None:
    """Sélecteur du jeu de paramètres calé et bandeau « calé / non calé » de la page Simulation."""
    email, droits = _acces()
    dispo = [f for f in fiches.lister(avec_retirees=False)
             if f["statut"] == "valide" or (expert and ("toutes_fermes" in droits
                                                        or f["cree_par"] == email))]
    fid = None
    if dispo:
        fid = st.selectbox("Jeu de paramètres calé", [None] + [f["id"] for f in dispo],
                           format_func=lambda i: "Aucun : paramètres par défaut (non calés)"
                           if i is None else fiches.resume(next(f for f in dispo if f["id"] == i)),
                           key="sim_fiche")
    if fid is None:
        st.warning("**Non calé** : les paramètres n'ont jamais été comparés à des mesures de vos "
                   "bassins. Fiez-vous aux écarts entre scénarios plutôt qu'aux valeurs.",
                   icon=":material/info:")
        return params
    f = fiches.lire(int(fid))
    etat = fiches.etat_modele(f)
    err = f["details"]["rmse_apres"].get("w_mean_g")
    txt = (f"**Calé** : fiche {fiches.resume(f)}" + (f" · erreur sur le poids au calage "
                                                    f"{err:.1f} g" if err is not None else ""))
    if f["statut"] != "valide":
        txt += " · pas encore validée sur un autre cycle"
    if not etat["a_jour"]:
        txt += f" · {etat['texte']}"
    (st.success if f["statut"] == "valide" and etat["a_jour"] else st.info)(
        txt + ". Ces valeurs remplacent celles du scénario (et du curseur correspondant).",
        icon=":material/verified:")
    return None if params is None else fiches.appliquer(params, f)


# ----------------------------------------------------------------- suivi
def _calculs_page() -> None:
    acces = _droit_calculs()
    if acces is None:
        return
    email, droits = acces
    admin = "administrer" in droits
    st.title("Calculs", icon=":material/pending_actions:", anchor=False)
    st.caption(("Tous les calculs" if admin else "Vos calculs")
               + " : un à la fois, dans l'ordre d'arrivée"
               + (f" ({os.environ.get('BFTSIM_PARALLELES', '1')} en parallèle)."
                  if os.environ.get("BFTSIM_PARALLELES", "1") != "1" else ".")
               + " Fermer la page n'arrête pas un calcul.")
    if _travailleur() is None:
        st.warning("Aucun travailleur dans ce serveur (BFTSIM_TRAVAILLEUR=0) : les calculs "
                   "attendent qu'un `python -m bftsim3.jobs travailleur` tourne.",
                   icon=":material/warning:")

    def _liste() -> None:
        liste = jobs.lister(par=None if admin else email)
        if not liste:
            st.info("Aucun calcul.", icon=":material/hourglass:")
            return
        couleurs = {"en_attente": "gray", "en_cours": "blue", "termine": "green",
                    "echec": "red", "annule": "orange"}
        for j in liste:
            with st.container(border=True):
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.markdown(f"**n° {j['id']}** · {j['titre']}")
                    st.badge(jobs.LIBELLE_STATUT[j["statut"]], color=couleurs[j["statut"]])
                    if j["statut"] in jobs.STATUTS_ACTIFS and (admin or j["cree_par"] == email):
                        if st.button("Annuler", key=f"annuler::{j['id']}",
                                     icon=":material/cancel:", type="tertiary"):
                            jobs.annuler(j["id"])
                            _journaliser(email, "calcul annulé", f"n° {j['id']}")
                            st.rerun()
                    if j["statut"] == "termine":
                        page = {"sensibilite": "sens", "optimisation": "opt", "calage": "cal",
                                "validation": "fic"}.get(j["type"], "")
                        if j["type"] in _pages_cibles() and st.button("Voir le résultat", key=f"voir::{j['id']}",
                                     icon=":material/visibility:", type="tertiary"):
                            if j["type"] == "plan":         # Suivi des bassins, bassin ouvert
                                st.session_state["suivi_bassin"] = ferme.bassin_du_calcul(j["id"])
                            else:
                                st.session_state[f"{page}_voir"] = j["id"]
                            st.switch_page(_pages_cibles()[j["type"]])
                if j["statut"] == "en_cours":
                    st.progress(j["progression"], text=j["message"])
                debut = (j["debut"] or j["cree_le"])[:19].replace("T", " ")
                fin = j["fin"]
                duree = ""
                if j["debut"] and fin:
                    try:
                        s = (datetime.fromisoformat(fin)
                             - datetime.fromisoformat(j["debut"])).total_seconds()
                        duree = f" · durée {_duree_txt(max(0.0, s))}"
                    except (TypeError, ValueError):
                        duree = ""
                st.caption(f"{j['cree_par']} · lancé {debut} UTC{duree}"
                           + (f" · {j['message']}" if j["statut"] in ("echec", "en_attente")
                              and j["message"] else ""))
                if j["statut"] == "echec":
                    trace = (jobs.lire(j["id"]) or {}).get("resultat") or {}
                    if trace.get("trace"):
                        with st.expander("Détail de l'erreur"):
                            st.code(trace["trace"], language=None)

    actif = any(j["statut"] in jobs.STATUTS_ACTIFS
                for j in jobs.lister(par=None if admin else email, limite=50))
    st.fragment(run_every=2 if actif else None)(_liste)()


# --------------------------------------------------------------------------- terrain
_NOUVEAU_BASSIN = "Nouveau bassin…"


def _libelle(m: terrain.Mesure) -> str:
    return f"{m.libelle} ({m.unite})" if m.unite else m.libelle


def _nom_bassin(bassin: str) -> str:
    """« Ferme · Bassin » pour un bassin créé depuis l'app mobile, sinon l'identifiant."""
    noms = {b["bassin"]: f"{b['ferme']} · {b['nom']}" for b in ferme.tous_les_bassins()}
    return f"{noms[bassin]} ({bassin})" if bassin in noms else bassin


# --------------------------------------------------------------------------- bassins par ferme
# L'administrateur voit tout. Chercheur et opérateur ne voient que les bassins des fermes de leur
# compte (Administration → Comptes et rôles). Sans connexion configurée (mode local, un seul
# poste), il n'y a pas de cloisonnement.
_SANS_FERME = ("Votre compte n'est rattaché à aucune ferme : demandez à l'administrateur de "
               "vous ajouter à votre ferme (Administration → Comptes et rôles).")


def _bassins_permis(email: str, droits: frozenset[str]) -> set[str] | None:
    """Bassins que ce compte peut voir ; ``None`` : tous."""
    if "toutes_fermes" in droits or not _auth_configuree():
        return None
    return ferme.bassins_des_fermes(ferme.fermes_utilisateur(email))


def _bassins_visibles() -> list[str]:
    email, droits = _acces()
    permis = _bassins_permis(email, droits)
    return [str(b["bassin"]) for b in terrain.bassins() if permis is None or b["bassin"] in permis]


def _ferme_nouveaux(key: str, libelle: str) -> int | None:
    """Ferme où ranger un bassin nouveau créé ici (``None`` : pas de rattachement à faire)."""
    email, droits = _acces()
    if _bassins_permis(email, droits) is None:
        return None
    ids = ferme.fermes_utilisateur(email)
    if len(ids) <= 1:
        return ids[0] if ids else None
    noms = {f["id"]: f["nom"] for f in ferme.fermes()}
    return st.selectbox(libelle, ids, format_func=lambda i: noms.get(i, str(i)), key=key)


def _controle_ecriture(bassins: set[str], ferme_id: int | None) -> tuple[str | None, list[str]]:
    """Refuse d'écrire dans un bassin hors des fermes du compte ; renvoie les bassins nouveaux."""
    email, droits = _acces()
    permis = _bassins_permis(email, droits)
    if permis is None:
        return None, []
    existants = ({str(b["bassin"]) for b in terrain.bassins()}
                 | {str(b["bassin"]) for b in ferme.tous_les_bassins()})
    nouveaux = []
    for b in sorted(bassins):
        if b in permis:
            continue
        if b in existants or ferme.ferme_du_bassin(b) is not None or re.match(r"F\d+-", b):
            return f"Le nom « {b} » est déjà pris par un bassin hors de vos fermes : choisissez-en un autre.", []
        nouveaux.append(b)
    if nouveaux and ferme_id is None:
        return _SANS_FERME, []
    return None, nouveaux


def _rattacher_nouveaux(nouveaux: list[str], ferme_id: int | None, email: str) -> None:
    if ferme_id is None:
        return
    for b in nouveaux:
        ferme.rattacher_bassin_terrain(b, ferme_id, par=email)


def _choix_bassin(key: str, *, nouveau: bool) -> str:
    email, droits = _acces()
    if _bassins_permis(email, droits) is not None and not ferme.fermes_utilisateur(email):
        st.warning(_SANS_FERME, icon=":material/lock:")
        return ""
    noms = _bassins_visibles()
    options = noms + ([_NOUVEAU_BASSIN] if nouveau else [])
    if not options:
        return ""
    choix = st.selectbox("Bassin", options, key=key, format_func=_nom_bassin)
    if choix == _NOUVEAU_BASSIN:
        _ferme_nouveaux(f"{key}::ferme", "Ferme du nouveau bassin")
        return st.text_input("Nom du nouveau bassin", key=f"{key}::nom",
                             placeholder="ex. Bassin 1").strip()
    return str(choix)


def _saisie_page() -> None:
    email, droits = _acces()
    if "saisie_terrain" not in droits:
        st.error("Saisie non autorisée pour ce rôle.", icon=":material/lock:")
        return
    st.title("Saisie terrain", icon=":material/edit_note:", anchor=False)
    st.caption("Remplissez seulement ce qui a été mesuré : une case vide n'est pas enregistrée. "
               "Ressaisir une grandeur le même jour remplace l'ancienne valeur.")
    jour_tab, import_tab, sonde_tab = st.tabs(["Mesures du jour", "Import CSV / Excel",
                                               "Fichier de sonde"])
    with sonde_tab:
        _import_sonde(email)

    with jour_tab:
        c1, c2 = st.columns(2)
        with c1:
            bassin = _choix_bassin("saisie_bassin", nouveau=True)
        jour = c2.date_input("Date", value=date.today(), max_value=date.today(),
                             format="DD/MM/YYYY", key="saisie_jour")
        if not bassin:
            st.info("Donnez un nom au bassin pour commencer.", icon=":material/water:")
        else:
            deja = terrain.tableau(bassin)
            deja = deja[deja["jour"] == jour] if not deja.empty else deja
            avant = deja.iloc[0].to_dict() if len(deja) else {}
            urgences, rappels = ferme.rappels_du_jour(bassin, jour)
            for texte_u in urgences:
                st.error(texte_u, icon=":material/warning:")
            for texte_r in rappels:
                st.info(texte_r, icon=":material/biotech:")
            if avant:
                st.info("Des mesures existent déjà pour ce jour : elles sont pré-remplies et "
                        "seront remplacées par vos modifications.", icon=":material/history:")
            with st.form(f"saisie::{bassin}::{jour}"):
                valeurs: dict[str, float | None] = {}
                for groupe in terrain.GROUPES:
                    st.markdown(f"**{groupe}**")
                    if groupe == "Conduite":
                        st.caption("Notez chaque apport et chaque retrait d'eau **le jour même**, "
                                   "même petit : le calage les rejoue, et une case vide compte "
                                   "comme « rien fait ». Mettez 0 si rien n'a été fait.")
                    mesures = [m for m in terrain.MESURES if m.groupe == groupe]
                    cols = st.columns(2)
                    for i, m in enumerate(mesures):
                        v0 = avant.get(m.cle)
                        valeurs[m.cle] = cols[i % 2].number_input(
                            _libelle(m), min_value=m.mini, max_value=m.maxi, step=m.pas,
                            value=None if v0 is None or pd.isna(v0) else float(v0),
                            format="%.2f" if m.pas < 0.1 else ("%.1f" if m.pas < 1 else "%.0f"),
                            help=m.aide or None)
                rem0 = avant.get("remarque")
                remarque = st.text_area("Remarque (observation, incident, traitement…)",
                                        "" if rem0 is None or pd.isna(rem0) else str(rem0))
                ok = st.form_submit_button("Enregistrer", type="primary",
                                           icon=":material/save:", width="stretch")
            if ok:
                try:
                    propres, msgs = terrain.controler(valeurs)
                    ids_fermes = ferme.fermes_utilisateur(email)
                    ferme_id = (st.session_state.get("saisie_bassin::ferme")
                                or (ids_fermes[0] if len(ids_fermes) == 1 else None))
                    refus, nouveaux = _controle_ecriture({bassin}, ferme_id)
                    if refus:
                        st.error(refus, icon=":material/lock:")
                    elif not propres and not remarque.strip():
                        st.warning("Aucune valeur saisie.", icon=":material/info:")
                    else:
                        n = terrain.enregistrer(bassin, jour, propres, par=email,
                                                remarque=remarque)
                        _rattacher_nouveaux(nouveaux, ferme_id, email)
                        _journaliser(email, "mesures saisies",
                                     f"{bassin}, {jour:%d/%m/%Y} : {n} valeur(s)")
                        st.success(f"{n} valeur(s) enregistrée(s) pour {bassin} le "
                                   f"{jour:%d/%m/%Y}.", icon=":material/check:")
                        deja = {int((r["jour"] - jour).days): {
                                    m.cle: float(r[m.cle]) for m in terrain.MESURES
                                    if m.cle in r and r[m.cle] == r[m.cle]}
                                for _, r in terrain.tableau(bassin).iterrows()}
                        for x in terrain.sauts(propres, deja, 0):
                            x = re.sub(r" au jour (-?\d+)$", lambda k: " le " + (
                                jour + timedelta(days=int(k[1]))).strftime("%d/%m"), x)
                            st.warning(f"Êtes-vous sûr ? {x}. Si c'est une faute, corrigez la valeur "
                                       "et enregistrez de nouveau.", icon=":material/help:")
                        for msg in msgs:
                            st.warning(msg, icon=":material/warning:")
                        for texte_u in ferme.rappels_du_jour(bassin, jour)[0]:
                            st.error(texte_u, icon=":material/warning:")
                except ValueError as exc:
                    st.error(str(exc), icon=":material/error:")

    with import_tab:
        _import_fichier(email, droits)


def _import_fichier(email: str, droits: frozenset[str]) -> None:
    """Onglet « Import CSV / Excel » de la Saisie terrain."""
    st.write("Une ligne par jour et par bassin, une colonne par grandeur. Les noms de "
             "colonnes du modèle ci-dessous sont reconnus, ainsi que les libellés usuels "
             "(oxygène, nitrite, alcalinité, MES…). Séparateur `;` ou `,`, dates "
             "`2027-03-01` ou `01/03/2027`.")
    st.download_button("Télécharger le modèle (CSV)", terrain.modele_import(),
                       "modele_mesures_bftsim.csv", "text/csv",
                       icon=":material/download:")
    with st.expander("Colonnes et unités attendues", icon=":material/table_view:"):
        st.dataframe(pd.DataFrame([{"colonne": m.cle, "grandeur": m.libelle,
                                    "unité": m.unite, "minimum": m.mini, "maximum": m.maxi}
                                   for m in terrain.MESURES]),
                     hide_index=True, width="stretch")
    if _bassins_permis(email, droits) is not None and not ferme.fermes_utilisateur(email):
        st.warning(_SANS_FERME, icon=":material/lock:")
        return
    noms = _bassins_visibles()
    ferme_import = _ferme_nouveaux("import_ferme", "Ferme des nouveaux bassins du fichier")
    defaut = st.selectbox("Bassin si le fichier n'a pas de colonne « bassin »",
                          [""] + noms, key="import_bassin",
                          format_func=lambda b: _nom_bassin(b) if b else "") or st.text_input(
        "… ou nom d'un nouveau bassin", key="import_bassin_nouveau")
    fichier = st.file_uploader("Fichier de mesures", type=["csv", "xlsx", "xls"])
    if fichier is not None:
        try:
            df, ignorees = terrain.lire_fichier(fichier.name, fichier.getvalue(),
                                                str(defaut))
        except Exception as exc:
            st.error(f"Lecture impossible : {exc}", icon=":material/error:")
            return
        if ignorees:
            st.warning("Colonnes ignorées (non reconnues) : " + ", ".join(ignorees),
                       icon=":material/warning:")
        st.dataframe(df, hide_index=True, width="stretch")
        st.caption(f"{len(df)} ligne(s), bassins : {', '.join(sorted(df['bassin'].unique()))}.")
        refus, nouveaux = _controle_ecriture({str(b) for b in df["bassin"].unique()},
                                             ferme_import)
        if refus:
            st.error(refus, icon=":material/lock:")
        elif st.button("Importer ces mesures", type="primary", icon=":material/upload:"):
            n, erreurs = terrain.importer(df, par=email)
            if not erreurs:
                _rattacher_nouveaux(nouveaux, ferme_import, email)
            if erreurs:
                st.error("Rien n'a été importé. Corrigez le fichier :\n\n- "
                         + "\n- ".join(erreurs), icon=":material/error:")
            else:
                _journaliser(email, "mesures importées",
                             f"{fichier.name} : {n} valeur(s), {len(df)} ligne(s)")
                st.success(f"{n} valeur(s) importée(s).", icon=":material/check:")


def _import_sonde(email: str) -> None:
    st.write("Le fichier exporté par l'enregistreur de la sonde : un relevé toutes les quelques "
             "minutes, avec la date et l'heure. Les colonnes O₂ (mg/L ou % de saturation), "
             "température (°C ou °F), pH et salinité sont reconnues ; les lignes d'informations "
             "en tête du fichier sont sautées.")
    st.caption(f"Valeur du jour écrite dans les mesures : **O₂ = minimum du jour**, température "
               f"et pH = moyenne. Une valeur saisie à la main le même jour est gardée. Un jour "
               f"couvert à moins de {sondes.COUVERTURE_MIN:.0%} n'écrit pas de valeur du jour ; "
               "tous les relevés sont gardés pour les courbes sur 24 h.")
    _, droits = _acces()
    if _bassins_permis(email, droits) is not None and not ferme.fermes_utilisateur(email):
        st.warning(_SANS_FERME, icon=":material/lock:")
        return
    noms = _bassins_visibles()
    ferme_sonde = _ferme_nouveaux("sonde_ferme", "Ferme des nouveaux bassins du fichier")
    defaut = st.selectbox("Bassin si le fichier n'a pas de colonne « bassin »", [""] + noms,
                          key="sonde_bassin", format_func=lambda b: _nom_bassin(b) if b else "") or st.text_input("… ou nom d'un nouveau bassin",
                                                               key="sonde_bassin_nouveau")
    fichier = st.file_uploader("Fichier de la sonde", type=["csv", "txt", "xlsx", "xls"],
                               key="sonde_fichier")
    if fichier is None:
        return
    try:
        lu = sondes.lire(fichier.name, fichier.getvalue(), str(defaut))
    except Exception as exc:
        st.error(f"Lecture impossible : {exc}", icon=":material/error:")
        return
    rel = lu["releves"]
    for c in lu["conversions"]:
        st.info(c, icon=":material/swap_horiz:")
    if lu["ignorees"]:
        st.caption("Colonnes ignorées : " + ", ".join(lu["ignorees"]))
    erreurs = sondes.controler(rel)
    for e in erreurs:
        st.error(e, icon=":material/error:")
    res = sondes.resumer(rel)
    vue = pd.DataFrame({
        "Bassin": res["bassin"], "Jour": res["jour"], "Relevés": res["releves"],
        "Couverture": res["couverture"], "O₂ min (mg/L)": res["o2_min"],
        "Heure du min": res["o2_heure_min"], "O₂ moyen": res["o2_moy"],
        "Temp. moyenne (°C)": res["temp_moy"], "pH moyen": res["ph_moy"],
        "Valeur du jour": res["complet"].map({True: "écrite", False: "jour incomplet"})})
    st.dataframe(vue, hide_index=True, width="stretch", column_config={
        "Jour": st.column_config.DateColumn(format="DD/MM/YYYY"),
        "Couverture": st.column_config.ProgressColumn(format="percent", min_value=0,
                                                      max_value=1),
        **{c: st.column_config.NumberColumn(format="%.2f") for c in (
            "O₂ min (mg/L)", "O₂ moyen", "Temp. moyenne (°C)", "pH moyen")}})
    st.caption(f"{len(rel)} relevé(s), du {rel['horodatage'].min():%d/%m/%Y %H:%M} au "
               f"{rel['horodatage'].max():%d/%m/%Y %H:%M}, pas d'environ "
               f"{res['pas_min'].iloc[0]:g} min ; bassins : "
               f"{', '.join(sorted(rel['bassin'].unique()))}.")
    refus, nouveaux = _controle_ecriture({str(b) for b in rel["bassin"].unique()}, ferme_sonde)
    if refus:
        st.error(refus, icon=":material/lock:")
        return
    if st.button("Importer ces relevés", type="primary", icon=":material/upload:",
                 disabled=bool(erreurs)):
        r = sondes.importer(rel, par=email, fichier=fichier.name)
        if r["erreurs"]:
            st.error("Rien n'a été importé :\n\n- " + "\n- ".join(r["erreurs"]),
                     icon=":material/error:")
            return
        _rattacher_nouveaux(nouveaux, ferme_sonde, email)
        _journaliser(email, "relevés de sonde importés",
                     f"{fichier.name} : {r['releves']} valeur(s), {len(r['jours'])} jour(s)")
        st.success(f"{r['releves']} valeur(s) gardée(s) ; valeur du jour écrite pour "
                   f"{len(r['jours'])} jour(s).", icon=":material/check:")
        if r["gardees"]:
            st.info("Valeurs saisies à la main gardées : " + ", ".join(
                f"{b} {j:%d/%m} ({terrain.PAR_CLE[k].libelle})" for b, j, k in r["gardees"]),
                icon=":material/back_hand:")
        if r["incomplets"]:
            st.warning("Jours incomplets, sans valeur du jour : " + ", ".join(
                f"{b} {j:%d/%m}" for b, j in r["incomplets"]), icon=":material/warning:")


def _releves_24h(bassin: str, debut: date | None, email: str, droits: Sequence[str]) -> None:
    """Courbe sur 24 h des relevés de sonde, comparée au besoin à une simulation enregistrée."""
    jours = sondes.jours_avec_releves(bassin)
    if not jours:
        return
    st.subheader("Relevés de sonde sur 24 h", anchor=False)
    c1, c2 = st.columns(2)
    jour = c1.selectbox("Jour", jours[::-1], format_func=lambda j: f"{j:%d/%m/%Y}",
                        key=f"sonde_jour::{bassin}")
    liste = _resultats_visibles(email, droits)
    sim = c2.selectbox("Comparer à une simulation enregistrée", liste, index=None,
                       format_func=lambda r: f"n° {r['id']} · {r['nom']}",
                       placeholder="Aucune", key=f"sonde_sim::{bassin}",
                       disabled=debut is None,
                       help="Le jour du cycle est compté depuis la mise en eau du bassin.")
    rel = sondes.releves(bassin, datetime.combine(jour, datetime.min.time()),
                         datetime.combine(jour + timedelta(days=1), datetime.min.time()))
    rel["t"] = (rel["horodatage"].dt.hour + rel["horodatage"].dt.minute / 60.0)
    modele = None
    if sim is not None and debut is not None:
        charge = sims.charger(int(sim["id"]))
        k = (jour - debut).days
        if charge is not None:
            d = charge[0]
            t = np.asarray(d["t"], dtype=float)
            # Le calcul commence à 6 h : t = k est le jour k à 6 h, pas à minuit.
            heure = (t - k) * 24.0 + _HEURE_DEPART
            sel = (heure >= -1e-6) & (heure <= 24.0 + 1e-6)
            if sel.any():
                modele = pd.DataFrame({"t": heure[sel],
                                       **{c: np.asarray(d["frame"][c], dtype=float)[sel]
                                          for c in ("o2", "temp", "ph") if c in d["frame"]}})
            else:
                st.caption(f"La simulation ne couvre pas le jour {k} du cycle.")
    cols = [st.container()] * 3          # un graphique par ligne, pleine largeur
    for i, (cle, lab) in enumerate((("o2", "O₂ dissous (mg/L)"), ("temp", "Température (°C)"),
                                    ("ph", "pH"))):
        if rel[cle].isna().all():
            continue
        df = rel[["t", cle]].rename(columns={cle: "sonde"})
        series = [("Sonde", "sonde")]
        if modele is not None and cle in modele:
            df = pd.concat([df, modele[["t", cle]].rename(columns={cle: "modele"})])
            df = df.sort_values("t")
            series.append(("Modèle", "modele"))
        seuils = [(s_, f"min {s_:g}") for c, (sens, s_, _) in terrain.REPERES.items()
                  if c == cle and sens == "<"]
        spec = _line(df, series, ylabel="", zoom=False, fmt="%,.2f", thresholds=seuils)
        spec["xAxis"]["name"] = "heure"
        spec["xAxis"]["min"], spec["xAxis"]["max"] = 0, 24
        with cols[i % 3]:
            with _panel(lab):
                st.echarts_chart(spec, height=240, alt=f"{lab} sur 24 h")


_AIDE_MESURES = """
**À quoi sert cette page ?** À **relire** ce qui a été mesuré dans un bassin. On n'y saisit
rien (sauf la fiche du bassin) : les mesures se notent dans la page **Saisie terrain**.

**Pour quel bassin ?** Celui choisi en haut. Chaque bassin a ses propres mesures.

**Qui la voit ?** Tout le monde : fermier, chercheur, administrateur. Seuls le chercheur et
l'administrateur peuvent **supprimer** les mesures d'un jour (en cas d'erreur de saisie) ; la
suppression est notée dans le journal avec le nom de la personne.

**Ce que vous trouvez, de haut en bas :**

1. **Fiche du bassin** : date de mise en eau des poissons (le *jour 0* du cycle), volume
   d'eau et nombre de poissons mis au départ. À remplir une fois : sans la date, les mesures
   ne peuvent pas être reliées au temps du modèle et le calage est impossible.
2. **Chiffres clés** : nombre de jours mesurés, dernière mesure, jour du cycle, dernier poids.
3. **Courbes** : choisissez les grandeurs à tracer (O2, TAN, NO2, poids…). Les lignes
   pointillées sont les **seuils d'alerte** (par exemple O2 minimal, NO2 maximal).
4. **Relevés de sonde sur 24 h** : les mesures prises plusieurs fois dans la journée.
5. **Tableau** : toutes les valeurs, un jour par ligne ; une case vide = pas mesuré ce
   jour-là. Le bouton télécharge ce tableau pour Excel.
6. **Pour le calage du modèle** : les mêmes mesures, converties dans les unités du modèle.
   C'est ce que la page **Calage** utilise pour ajuster le modèle à ce bassin.

**Est-ce enregistré ?** Oui : tout ce qui est saisi dans Saisie terrain reste dans la base de
l'application, même après fermeture.
"""


def _mesures_page() -> None:
    email, droits = _acces()
    st.title("Mesures de terrain", icon=":material/monitoring:", anchor=False)
    st.caption("Tout ce qui a été noté pour un bassin dans Saisie terrain : courbes, tableau "
               "et données prêtes pour le calage.")
    with st.expander("Comprendre cette page", icon=":material/help:"):
        st.markdown(_AIDE_MESURES)
    bassin = _choix_bassin("mesures_bassin", nouveau=False)
    if not bassin:
        st.info("Aucune mesure pour l'instant : commencez par la page « Saisie terrain ».",
                icon=":material/edit_note:")
        return
    info = {b["bassin"]: b for b in terrain.bassins()}[bassin]
    debut = date.fromisoformat(info["mise_en_eau"]) if info.get("mise_en_eau") else None

    with st.expander("Fiche du bassin" + ("" if debut else " — date de mise en eau à renseigner"),
                     expanded=debut is None, icon=":material/water:"):
        with st.form(f"fiche::{bassin}", border=False):
            c1, c2, c3 = st.columns(3)
            d = c1.date_input("Mise en eau des poissons (jour 0)", value=debut,
                              format="DD/MM/YYYY")
            vol = c2.number_input("Volume (m³)", 0.0, 1e5, info.get("volume_m3"), 1.0,
                help="Volume d'eau du bassin.")
            nf = c3.number_input("Poissons empoissonnés", 0.0, 1e7, info.get("n_poissons"), 100.0)
            if st.form_submit_button("Enregistrer la fiche", icon=":material/save:"):
                terrain.regler_bassin(bassin, mise_en_eau=d, volume_m3=vol, n_poissons=nf)
                _journaliser(email, "fiche bassin", f"{bassin} : mise en eau {d}")
                st.rerun()

    df = terrain.tableau(bassin)
    if df.empty:
        st.info("Ce bassin n'a pas encore de mesures.", icon=":material/edit_note:")
        return
    ref = debut or df["jour"].min()
    df.insert(2, "t", [(j - ref).days for j in df["jour"]])

    present = [m for m in terrain.MESURES if m.cle in df.columns and df[m.cle].notna().any()]
    with st.container(horizontal=True):
        st.metric("Jours mesurés", len(df))
        st.metric("Dernière mesure", f"{df['jour'].max():%d/%m/%Y}")
        if debut:
            st.metric("Jour du cycle", (date.today() - debut).days)
        if "poids_moyen" in df.columns and df["poids_moyen"].notna().any():
            st.metric("Dernier poids moyen", f"{df['poids_moyen'].dropna().iloc[-1]:.0f} g")

    choix = st.multiselect(
        "Grandeurs à tracer", [m.cle for m in present] + (
            ["nh3_libre"] if "nh3_libre" in df.columns and df["nh3_libre"].notna().any() else []),
        default=[c for c in ("o2", "tan", "no2", "poids_moyen") if c in df.columns],
        format_func=lambda c: _libelle(terrain.PAR_CLE[c]) if c in terrain.PAR_CLE
        else "NH₃ libre (mg N/L)")
    cols = [st.container()] * 2          # un graphique par ligne, pleine largeur
    for i, cle in enumerate(choix):
        lab = _libelle(terrain.PAR_CLE[cle]) if cle in terrain.PAR_CLE else "NH₃ libre (mg N/L)"
        seuils = [(s, f"{'min' if sens == '<' else 'max'} {s:g}")
                  for c, (sens, s, _) in terrain.REPERES.items() if c == cle]
        spec = _line(df[["t", cle]].dropna(), [(lab, cle)], ylabel="",
                     thresholds=seuils, zoom=False, fmt="%,.3g")
        spec["series"][0].update({"showSymbol": True, "symbolSize": 6})
        spec["xAxis"]["name"] = "jour du cycle" if debut else "jours depuis la 1re mesure"
        spec["xAxis"].pop("min", None)
        with cols[i % 2]:
            with _panel(lab):
                st.echarts_chart(spec, height=240, alt=lab)

    _releves_24h(bassin, debut, email, droits)

    st.subheader("Tableau", anchor=False)
    config = {m.cle: st.column_config.NumberColumn(_libelle(m)) for m in terrain.MESURES}
    config.update({"jour": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
                   "t": "Jour du cycle" if debut else "Jour (rel.)",
                   "nh3_libre": st.column_config.NumberColumn("NH₃ libre (mg N/L)",
                                                              format="%.3f"),
                   "remarque": "Remarque", "bassin": None})
    if "remarque" in df:
        df["remarque"] = df["remarque"].fillna("")
    st.dataframe(df, hide_index=True, width="stretch", column_config=config)
    noms_fr = {m.cle: _libelle(m) for m in terrain.MESURES}
    noms_fr.update({"jour": "Date", "t": "Jour du cycle" if debut else "Jour (rel.)",
                    "nh3_libre": "NH₃ libre (mg N/L)", "remarque": "Remarque",
                    "bassin": "Bassin"})
    st.download_button("Télécharger (CSV)", _csv(df.rename(columns=noms_fr)),
                       f"mesures_{_slug(bassin)}.csv",
                       "text/csv", icon=":material/download:")

    if "corriger_mesures" in droits:
        with st.container(horizontal=True, vertical_alignment="bottom"):
            j = st.selectbox("Supprimer toutes les mesures d'un jour", list(df["jour"]),
                             index=None, format_func=lambda x: f"{x:%d/%m/%Y}",
                             placeholder="Choisir une date")
            if st.button("Supprimer", icon=":material/delete:", disabled=j is None):
                n = terrain.supprimer_jour(bassin, j)
                _journaliser(email, "mesures supprimées", f"{bassin}, {j:%d/%m/%Y} : {n} valeur(s)")
                st.rerun()

    st.subheader("Pour le calage du modèle", anchor=False)
    if not debut:
        st.info("Renseignez la date de mise en eau dans la fiche du bassin : elle fixe le jour 0 "
                "qui relie vos mesures au temps du modèle.", icon=":material/event:")
        return
    obs = terrain.observations_calage(bassin)
    if not obs:
        st.info("Aucune mesure utilisable pour le calage.", icon=":material/info:")
        return
    st.caption("Vos mesures converties dans les unités du modèle (alcalinité en éq/m³) : ce "
               "sont les cibles que la page Calage cherche à atteindre. L'aliment, la "
               "température et les apports notés ne sont pas des cibles : le calage les "
               "rejoue tels quels. Le cône Imhoff est converti en MES quand c'est possible.")
    st.dataframe(pd.DataFrame(obs).rename(columns={"t_d": "Jour du cycle",
                                                   **calage.OBS_LIBELLES}),
                 hide_index=True, width="stretch")
    st.download_button("Télécharger les observations (JSON)",
                       json.dumps(obs, indent=1).encode(), f"observations_{_slug(bassin)}.json",
                       "application/json", icon=":material/download:")


def _nom_resultat(r: dict[str, Any]) -> str:
    """Un résultat dans une liste : plusieurs peuvent porter le même nom, d'où le poids final et
    la date."""
    w = (r.get("indicateurs") or {}).get("w_final")
    poids = f" · {w:.0f} g" if isinstance(w, (int, float)) and math.isfinite(w) else ""
    return f"n° {r['id']} · {r['nom']}{poids} · {r['cree_le'][:16].replace('T', ' ')}"


def _systemes_page() -> None:
    """Biofloc calculé à côté du RAS et de l'étang, aérés ou non (calcul simplifié)."""
    email, droits = _acces()
    if "administrer" not in droits:
        st.error("Page réservée aux administrateurs.", icon=":material/lock:")
        return
    st.title("Comparer les systèmes d'élevage", icon=":material/compare:", anchor=False)
    st.caption("Un résultat biofloc déjà calculé, à côté du RAS et de l'étang, aérés ou non. "
               "Chaque système est rempli à **sa densité permise** (littérature). On compare "
               "seulement le rendement et les entrées : aliment (indice de conversion publié, à "
               "choisir), électricité et eau (formules publiées).")
    liste = [r for r in sims.lister() if r.get("indicateurs")]
    if not liste:
        st.info("Aucun résultat enregistré : lancez d'abord une simulation biofloc.",
                icon=":material/info:")
        return
    ids = [int(r["id"]) for r in liste]
    noms = {int(r["id"]): _nom_resultat(r) for r in liste}
    voulu = st.session_state.get("sys_sid")
    sid = st.selectbox("Scénario biofloc de référence", ids, format_func=noms.get,
                       index=ids.index(voulu) if voulu in ids else 0, key="sys_choix")
    c = sims.charger(sid)
    if c is None:
        st.error(f"Résultat n° {sid} introuvable.", icon=":material/error:")
        return
    data, cfgp, _ = c
    try:
        ref = systemes.reference(data, cfgp)
    except Exception as exc:
        st.error(f"Ce résultat ne permet pas la comparaison : {exc}", icon=":material/error:")
        return
    if ref.biomasse_finale_kg <= ref.biomasse_initiale_kg or ref.volume_m3 <= 0:
        st.warning("Ce résultat n'a pas de croissance : choisissez un cycle complet.",
                   icon=":material/warning:")
        return
    with st.container(horizontal=True):
        st.metric("Durée", f"{ref.duree_j:.0f} j", border=True)
        st.metric("Poids initial → final", f"{ref.poids_initial_g:.0f} → {ref.poids_final_g:.0f} g",
                  border=True)
        st.metric("Poisson récolté (biofloc)", f"{ref.biomasse_finale_kg:,.0f} kg".replace(",", " "),
                  border=True)
        st.metric("Volume du bassin", f"{ref.volume_m3:,.0f} m³".replace(",", " "), border=True)

    choix: dict[str, str] = {}
    with _panel("Indice de conversion de l'aliment (choisir une étude publiée)",
                "Kg d'aliment pour 1 kg de poisson produit. Chaque valeur vient d'une étude ou "
                "d'une enquête publiée : lisez ses conditions et choisissez celle qui ressemble "
                "le plus à votre élevage."):
        for s in systemes.INDICE_DEFAUT:
            liste = systemes.indices(s)
            ids_i = [i.id for i in liste]
            titres = {i.id: i.titre for i in liste}
            choix[s] = st.selectbox(systemes.NOMS[s], ids_i, format_func=titres.get,
                                    index=ids_i.index(systemes.INDICE_DEFAUT[s]),
                                    key=f"sys_indice_{s}")
            i = systemes.indice(choix[s])
            v2 = (lambda x: f"{x:.2f}".replace(".", ","))
            ecart = "" if i.bas == i.haut else f" (de {v2(i.bas)} à {v2(i.haut)})"
            with st.container(border=True):
                st.markdown(f"**Indice {v2(i.fcr)}{ecart}** · [{i.source}]({i.lien})")
                st.markdown(f"**Conditions de l'étude** : {i.conditions}")
                st.markdown(f"**Quand le choisir** : {i.choisir}")
        st.caption("Biofloc : l'indice vient du scénario calculé "
                   f"({ref.fcr:.2f}).".replace(".", ",", 1))

    defaut = systemes.Hypotheses()
    hyp_df = pd.DataFrame([{"hypothèse": systemes.LIBELLES_HYP[k], "bas": v[0], "central": v[1],
                            "haut": v[2], "source": systemes.SOURCES_HYP[k], "_k": k}
                           for k, v in defaut.__dict__.items()])
    with st.expander("Autres hypothèses (valeurs publiées, modifiables)",
                     icon=":material/tune:"):
        st.caption("« Central » sert au résultat principal ; « bas » et « haut » donnent la "
                   "fourchette. « Hypothèse » dans la colonne source veut dire qu'aucune valeur "
                   "publiée n'a été trouvée. Les changements ne valent que pour cet écran.")
        edit = st.data_editor(hyp_df, hide_index=True, width="stretch", key="sys_hyp",
                              column_config={"_k": None,
                                             "hypothèse": st.column_config.TextColumn(disabled=True),
                                             "source": st.column_config.TextColumn(disabled=True)})
    hyp = systemes.Hypotheses(**{r["_k"]: (float(r["bas"]), float(r["central"]), float(r["haut"]))
                                 for r in edit.to_dict("records")})
    tab = systemes.tableau(ref, hyp, choix)
    fmt = {lib: n for lib, _, n in systemes.LIGNES}

    def cellule(lib: str, v: tuple) -> str:
        c_, lo, hi = v
        if c_ is None:
            return "—"
        n = fmt[lib]
        f = (lambda x: f"{x:,.{n}f}".replace(",", " "))
        return f(c_) if abs(hi - lo) < 1e-9 else f"{f(c_)}  ({f(lo)} à {f(hi)})"

    def table(lignes: list[str]) -> pd.DataFrame:
        return pd.DataFrame([{"": lib, **{systemes.NOMS[s]: cellule(lib, tab[lib][s])
                                          for s in systemes.SYSTEMES}} for lib in lignes])

    meme = [lib for lib, _, _ in systemes.LIGNES_MEME_PRODUCTION]
    par_kg = [lib for lib, _, _ in systemes.LIGNES if lib not in meme]
    with _panel("Rendement et entrées par kg de poisson",
                "Valeur centrale, puis la fourchette (bas à haut) entre parenthèses."):
        st.dataframe(table(par_kg), hide_index=True, width="stretch")
    with _panel(f"Pour produire autant que le biofloc ({ref.biomasse_finale_kg:,.0f} kg)"
                .replace(",", " "),
                "Volume ou surface nécessaire, et entrées totales du cycle."):
        st.dataframe(table(meme), hide_index=True, width="stretch")
        st.download_button("Télécharger les deux tableaux (CSV)",
                           _csv(pd.concat([table(par_kg), table(meme)])),
                           "comparaison_systemes.csv", "text/csv",
                           icon=":material/download:", key="sys_csv")

    for lib in ("Densité à la récolte (kg/m³)", "Aliment par kg de poisson (kg/kg)",
                "Électricité par kg de poisson (kWh/kg)", "Eau par kg de poisson (m³/kg)"):
        df = pd.DataFrame({"système": [systemes.NOMS[s] for s in systemes.SYSTEMES],
                           "valeur": [tab[lib][s][0] for s in systemes.SYSTEMES]})
        _bar_chart(df, "système", "valeur", lib, height=260)

    st.subheader("Conduite et points d'attention", anchor=False)
    for s in systemes.SYSTEMES:
        with st.expander(systemes.NOMS[s]):
            st.markdown(systemes.CONDUITE[s])
    st.info(systemes.PROBIOTIQUE, icon=":material/science:")
    st.caption(systemes.LIMITES)


# --------------------------------------------------------------------------- stratégie nationale
_SN_CSS = """
<style>
@keyframes sn-fond {0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
@keyframes sn-monte {from{opacity:0;transform:translateY(18px) scale(.98)}to{opacity:1;transform:none}}
@keyframes sn-barre {from{width:0}}
@keyframes sn-vague {0%{transform:translateX(0)}100%{transform:translateX(-50%)}}
@keyframes sn-pouls {0%,100%{box-shadow:0 0 0 0 rgba(0,184,148,.55)}70%{box-shadow:0 0 0 10px rgba(0,184,148,0)}}
.sn-hero{position:relative;overflow:hidden;border-radius:22px;padding:30px 32px 46px;color:#fff;
  background:linear-gradient(120deg,#063a5b,#0b6e8f,#00a38c,#1f4e9e,#063a5b);background-size:300% 300%;
  animation:sn-fond 16s ease infinite;box-shadow:0 18px 40px -18px rgba(6,58,91,.7)}
.sn-hero h1{margin:0 0 6px;font-size:2rem;line-height:1.15;color:#fff}
.sn-hero p{margin:0;opacity:.92;max-width:900px;font-size:1.02rem}
.sn-hero .sn-tag{display:inline-block;margin:0 8px 12px 0;padding:3px 12px;border-radius:999px;
  background:rgba(255,255,255,.16);backdrop-filter:blur(6px);font-size:.8rem;letter-spacing:.03em}
.sn-hero .sn-live{display:inline-block;width:9px;height:9px;border-radius:50%;background:#00e0b4;
  margin-right:6px;animation:sn-pouls 2s infinite}
.sn-vagues{position:absolute;left:0;bottom:0;width:200%;height:42px;opacity:.35;animation:sn-vague 14s linear infinite}
.sn-grille{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:6px 0 4px}
.sn-carte{position:relative;border-radius:18px;padding:16px 18px 18px;background:linear-gradient(160deg,rgba(37,125,224,.10),rgba(0,184,148,.06));
  border:1px solid rgba(37,125,224,.22);opacity:0;animation:sn-monte .7s cubic-bezier(.2,.8,.2,1) forwards;
  transition:transform .25s ease, box-shadow .25s ease}
.sn-carte:hover{transform:translateY(-4px);box-shadow:0 14px 28px -16px rgba(37,125,224,.65)}
.sn-carte .sn-lib{font-size:.82rem;opacity:.75;text-transform:uppercase;letter-spacing:.04em}
.sn-carte .sn-val{font-size:1.4rem;line-height:1.25;font-weight:800;margin-top:4px;
  background:linear-gradient(90deg,#257de0,#00b894);-webkit-background-clip:text;background-clip:text;color:transparent}
.sn-carte .sn-det{font-size:.82rem;opacity:.75;margin-top:2px}
.sn-carte .sn-jauge{height:6px;border-radius:6px;background:rgba(127,127,127,.18);margin-top:10px;overflow:hidden}
.sn-carte .sn-jauge i{display:block;height:100%;border-radius:6px;background:linear-gradient(90deg,#257de0,#00b894);
  animation:sn-barre 1.6s cubic-bezier(.2,.8,.2,1)}
.sn-frise{position:relative;margin:10px 0 0 10px;padding-left:28px;border-left:3px solid transparent;
  border-image:linear-gradient(#257de0,#00b894,#f2a600) 1}
.sn-etape{position:relative;margin:0 0 16px;padding:14px 18px;border-radius:16px;border:1px solid rgba(127,127,127,.22);
  background:rgba(127,127,127,.05);opacity:0;animation:sn-monte .6s ease forwards;transition:transform .2s}
.sn-etape:hover{transform:translateX(6px)}
.sn-etape:before{content:"";position:absolute;left:-38px;top:18px;width:16px;height:16px;border-radius:50%;
  background:#fff;border:4px solid #00b894;animation:sn-pouls 2.4s infinite}
.sn-etape b{font-size:1.02rem}.sn-etape .sn-quand{float:right;font-size:.8rem;padding:2px 10px;border-radius:999px;
  background:rgba(37,125,224,.14)}
.sn-etape .sn-ind{margin-top:6px;font-size:.85rem;opacity:.8}
.sn-src{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
.sn-src a{display:block;text-decoration:none;color:inherit;padding:14px 16px;border-radius:14px;
  border:1px solid rgba(127,127,127,.22);opacity:0;animation:sn-monte .5s ease forwards;transition:all .2s}
.sn-src a:hover{border-color:#257de0;transform:translateY(-3px);box-shadow:0 10px 22px -14px rgba(37,125,224,.7)}
.sn-src small{display:block;opacity:.65;margin-top:6px;word-break:break-all}
</style>
"""

_SN_VAGUES = ('<svg class="sn-vagues" viewBox="0 0 1200 40" preserveAspectRatio="none">'
              '<path d="M0 20 Q75 0 150 20 T300 20 T450 20 T600 20 T750 20 T900 20 T1050 20 T1200 20 V40 H0Z" '
              'fill="#fff"/></svg>')


def _fr(x: float, n: int = 0) -> str:
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",")


def _sn_cartes(cartes: Sequence[tuple[str, str, str, float]]) -> None:
    """Cartes chiffrées animées : (libellé, valeur, détail, part 0-1 pour la jauge)."""
    morceaux = []
    for i, (lib, val, det, part) in enumerate(cartes):
        jauge = (f'<div class="sn-jauge"><i style="width:{max(2, min(100, part * 100)):.0f}%"></i></div>'
                 if part >= 0 else "")
        morceaux.append(f'<div class="sn-carte" style="animation-delay:{i * 0.07:.2f}s">'
                        f'<div class="sn-lib">{_h.escape(lib)}</div><div class="sn-val">{_h.escape(val)}</div>'
                        f'<div class="sn-det">{_h.escape(det)}</div>{jauge}</div>')
    st.html(_SN_CSS + '<div class="sn-grille">' + "".join(morceaux) + "</div>")


def _sn_reference(reg_ref: str) -> tuple[Any, str]:
    if reg_ref == "defaut":
        return (strategie.REF_DEFAUT, f"{strategie.REF_DEFAUT_NOM} (180 j, 10 → "
                f"{strategie.REF_DEFAUT.poids_final_g:.0f} g)")
    try:
        c = sims.charger(int(reg_ref))
        if c is not None:
            ref = systemes.reference(c[0], c[1])
            if ref.biomasse_finale_kg > ref.biomasse_initiale_kg:
                return ref, f"Résultat enregistré n° {reg_ref}"
    except Exception:
        pass
    return strategie.REF_DEFAUT, f"{strategie.REF_DEFAUT_NOM} (résultat choisi illisible)"


def _sn_garder_reference(cle: str, email: str) -> None:
    """Garde tout de suite le résultat choisi ; les autres cases en cours ne changent pas."""
    base = {**st.session_state["sn_base"], "reference": st.session_state[cle]}
    strategie.enregistrer(base, par=email)
    st.session_state.update(sn_base=base, sn_quand=datetime.now().isoformat(), sn_par=email)
    _journaliser(email, "stratégie nationale : résultat de référence", str(base["reference"]))


def _strategie_page() -> None:
    """Stratégie nationale de pisciculture (Algérie) : calculs, chiffres et références modifiables."""
    email, droits = _acces()
    if "administrer" not in droits:
        st.error("Page réservée aux administrateurs.", icon=":material/lock:")
        return
    if "sn_base" not in st.session_state:
        reg0, quand0, par0 = strategie.charger()
        st.session_state.update(sn_base=reg0, sn_quand=quand0, sn_par=par0, sn_v=0)
    base = st.session_state["sn_base"]
    v = st.session_state["sn_v"]

    quand = st.session_state.get("sn_quand") or ""
    maj = (f"Données modifiées le {quand[:10]} par {_h.escape(st.session_state.get('sn_par') or '?')}"
           if quand else "Valeurs de départ (sources publiques)")
    st.html(_SN_CSS + '<div class="sn-hero"><span class="sn-tag"><span class="sn-live"></span>Administrateur</span>'
            '<span class="sn-tag">Algérie · eau douce</span><span class="sn-tag">' + maj + '</span>'
            '<h1>Stratégie nationale de pisciculture</h1>'
            '<p>Du bassin au pays : combien d\'aliment, d\'alevins, d\'électricité, d\'eau et de dinars '
            'pour atteindre les objectifs. Tout se modifie dans l\'onglet « Modifier les données » '
            'et se recalcule aussitôt.</p>' + _SN_VAGUES + "</div>")

    # ---- 0. Résultat biofloc de référence : en haut, car toute la page en dépend.
    with st.container(border=True):
        liste = [r for r in sims.lister() if r.get("indicateurs")]
        noms = {**{str(r["id"]): _nom_resultat(r) for r in liste},
                "defaut": strategie.REF_DEFAUT_NOM}
        opts = list(noms)
        ref_choix = str(base.get("reference", "defaut"))
        ref_id = st.selectbox(
            "Résultat biofloc utilisé dans toute la page", opts, format_func=lambda o: noms.get(o, o),
            index=opts.index(ref_choix if ref_choix in opts else "defaut"), key=f"sn_ref{v}",
            on_change=_sn_garder_reference, args=(f"sn_ref{v}", email),
            help="Vos résultats enregistrés, du plus récent au plus ancien. Le choix est gardé.")
        ref, ref_nom = _sn_reference(ref_id)
        if ref_choix not in opts:
            st.warning(f"Le résultat n° {ref_choix} a été supprimé : choisissez-en un autre.",
                       icon=":material/warning:")
        elif ref_id != "defaut" and ref is strategie.REF_DEFAUT:
            st.warning("Ce résultat ne peut pas servir de référence (pas de croissance ou données "
                       "manquantes) : la page utilise la référence du modèle.",
                       icon=":material/warning:")
        st.caption("Le biofloc est pris tel que le simulateur l'a calculé (aliment, survie, poids "
                   "final, électricité, eau, mélasse, bicarbonate) : la stratégie nationale le "
                   "multiplie seulement par le nombre de fois nécessaire. Prenez un cycle complet. "
                   "Les RAS et les étangs utilisent l'indice de conversion choisi dans « Modifier "
                   "les données ».")

    t_bord, t_cout, t_strat, t_feuille, t_src, t_edit = st.tabs([
        ":material/space_dashboard: Tableau de bord", ":material/payments: Coûts détaillés",
        ":material/stacked_bar_chart: Comparer les stratégies",
        ":material/route: Feuille de route", ":material/menu_book: Références",
        ":material/edit: Modifier les données"])

    # ---- 1. Édition d'abord (affichée dans le dernier onglet) : le calcul suit les valeurs saisies.
    with t_edit:
        st.caption("Modifiez les cases puis regardez les autres onglets : tout est recalculé. "
                   "« Enregistrer » garde les valeurs pour la prochaine ouverture.")
        with st.container(border=True):
            st.markdown("**Chiffres nationaux**")
            dfp = pd.DataFrame([{"cle": k, "Paramètre": lib, "Valeur": float(base["parametres"].get(k, val)),
                                 "Unité": u, "Source": src}
                                for k, (lib, val, u, src) in strategie.PARAMETRES.items()])
            dfp = st.data_editor(dfp, key=f"sn_par{v}", hide_index=True, width="stretch",
                                 height=(len(dfp) + 1) * 35 + 3,
                                 column_order=["Paramètre", "Valeur", "Unité", "Source"],
                                 disabled=["Paramètre", "Unité", "Source"],
                                 column_config={"Valeur": st.column_config.NumberColumn(min_value=0.0, format="%.2f")})
        noms_sys = [strategie.NOMS[x] for x in strategie.SYSTEMES]
        col_sys = {n: st.column_config.NumberColumn(min_value=0.0, format="%.4g") for n in noms_sys}
        col_statut = st.column_config.SelectboxColumn("Statut", options=list(strategie.STATUTS), required=True)
        with st.container(border=True):
            st.markdown("**Prix des postes calculés par le modèle (un prix par système)**")
            st.caption("La quantité par kg (aliment, kWh, m³, alevins) vient du calcul ; "
                       "saisissez seulement le prix, différent par système si besoin.")
            dpc = st.data_editor(pd.DataFrame([{
                "cle": c, "Poste": nom, "Unité": unite,
                **{strategie.NOMS[x]: float(base["prix_calcules"][c]["prix"].get(x, 0.0)) for x in strategie.SYSTEMES},
                "Statut": base["prix_calcules"][c]["statut"], "Source": base["prix_calcules"][c]["source"]}
                for c, (nom, unite) in strategie.POSTES_CALCULES.items()]),
                key=f"sn_pc{v}", hide_index=True, width="stretch",
                column_order=["Poste", "Unité", *noms_sys, "Statut", "Source"], disabled=["Poste", "Unité"],
                column_config={**col_sys, "Statut": col_statut})
        with st.container(border=True):
            st.markdown("**Autres intrants : quantité par système et prix**")
            st.caption("Ajoutez une ligne pour tout autre intrant (dernière ligne du tableau), "
                       "supprimez-en avec la case à gauche. Une quantité de 0 = intrant non utilisé dans ce système. "
                       "Les lignes « à renseigner » ne comptent pas tant que prix et quantité sont à 0.")
            bases = strategie.BASES
            dfi = st.data_editor(pd.DataFrame([{
                "Intrant": x["nom"], "Unité": x["unite"], "Prix (DA par unité)": x["prix"],
                "Quantité donnée": bases[x["base"]],
                **{strategie.NOMS[y]: x["q"].get(y, 0.0) for y in strategie.SYSTEMES},
                "Statut": x["statut"], "Source": x["source"], "auto": x.get("auto", "")} for x in base["intrants"]],
                columns=["Intrant", "Unité", "Prix (DA par unité)", "Quantité donnée", *noms_sys, "Statut", "Source",
                         "auto"]),
                key=f"sn_int{v}", hide_index=True, width="stretch", num_rows="dynamic",
                column_order=["Intrant", "Unité", "Prix (DA par unité)", "Quantité donnée", *noms_sys, "Statut",
                              "Source"],
                column_config={**col_sys, "Prix (DA par unité)": st.column_config.NumberColumn(
                    min_value=0.0, format="%.4g"),
                    "Quantité donnée": st.column_config.SelectboxColumn(options=list(bases.values()), required=True),
                    "Statut": col_statut})
        with st.container(border=True):
            st.markdown("**Investissement et main-d'œuvre par système**")
            st.caption("Investissement : par kg de capacité annuelle, par m³ de bassin ou par ha d'étang ; "
                       "terrain non compris. Il est remboursé sur la durée avec le taux d'intérêt des chiffres nationaux.")
            ui = strategie.UNITES_INVEST
            dfx = st.data_editor(pd.DataFrame([{
                "cle": x, "Système": strategie.NOMS[x], "Investissement (DA)": f["invest"], "Par": ui[f["unite"]],
                "Durée (ans)": f["duree_ans"], "t par ouvrier et par an": f["t_par_ouvrier"],
                "Statut": f["statut"], "Source": f["source"]} for x, f in base["fixes"].items()]),
                key=f"sn_fix{v}", hide_index=True, width="stretch",
                column_order=["Système", "Investissement (DA)", "Par", "Durée (ans)", "t par ouvrier et par an",
                              "Statut", "Source"], disabled=["Système"],
                column_config={"Investissement (DA)": st.column_config.NumberColumn(min_value=0.0, format="%,.0f"),
                               "Par": st.column_config.SelectboxColumn(options=list(ui.values()), required=True),
                               "Durée (ans)": st.column_config.NumberColumn(min_value=1.0, max_value=50.0),
                               "t par ouvrier et par an": st.column_config.NumberColumn(min_value=0.1),
                               "Statut": col_statut})
        with st.container(border=True):
            st.markdown("**Autres investissements : serre, chauffage, terrain…**")
            st.caption("Montant par système dans l'unité choisie (0 = sans objet). Ajoutez une ligne pour tout "
                       "autre équipement. Durée 0 = non amorti (terrain) : seuls les intérêts sont comptés.")
            dfa = st.data_editor(pd.DataFrame([{
                "Investissement": x["nom"], "Par": ui[x["unite"]], "Durée (ans)": x["duree_ans"],
                **{strategie.NOMS[y]: x["montant"].get(y, 0.0) for y in strategie.SYSTEMES},
                "Statut": x["statut"], "Source": x["source"]} for x in base["autres_invest"]],
                columns=["Investissement", "Par", "Durée (ans)", *noms_sys, "Statut", "Source"]),
                key=f"sn_aut{v}", hide_index=True, width="stretch", num_rows="dynamic",
                column_config={**{n: st.column_config.NumberColumn(min_value=0.0, format="%,.0f") for n in noms_sys},
                               "Par": st.column_config.SelectboxColumn(options=list(ui.values()), required=True),
                               "Durée (ans)": st.column_config.NumberColumn(min_value=0.0, max_value=50.0),
                               "Statut": col_statut})
        with st.container(border=True):
            st.markdown("**Stratégies : part de la production ajoutée par système (%)**")
            st.caption("Ajoutez ou supprimez des lignes pour créer vos propres stratégies. "
                       "Les parts sont ramenées à 100 % si leur total est différent.")
            dfm = pd.DataFrame([{"Stratégie": n, **{strategie.NOMS[s]: float(m.get(s, 0)) for s in strategie.SYSTEMES}}
                                for n, m in base["mixes"].items()])
            dfm = st.data_editor(dfm, key=f"sn_mix{v}", hide_index=True, width="stretch", num_rows="dynamic",
                                 column_config={strategie.NOMS[s]: st.column_config.NumberColumn(
                                     min_value=0.0, max_value=100.0, step=5.0, format="%.0f %%")
                                     for s in strategie.SYSTEMES})
        with st.container(border=True):
            st.markdown("**Cycles par an et indice de conversion de chaque système**")
            st.caption("Les cycles comptés sont limités à 365 / (durée du cycle + jours de vide) : "
                       "voir « Jours de vide entre deux cycles » dans les chiffres nationaux.")
            dfc = pd.DataFrame([{"cle": s, "Système": strategie.NOMS[s],
                                 "Cycles par an": float(base["cycles"].get(s, 1.0))} for s in strategie.SYSTEMES])
            dfc = st.data_editor(dfc, key=f"sn_cyc{v}", hide_index=True, width="stretch",
                                 column_order=["Système", "Cycles par an"], disabled=["Système"],
                                 column_config={"Cycles par an": st.column_config.NumberColumn(
                                     min_value=0.2, max_value=6.0, step=0.5, format="%.1f")})
            indices = {}
            for s in systemes.INDICE_DEFAUT:
                ids = [i.id for i in systemes.indices(s)]
                cur = base["indices"].get(s, systemes.INDICE_DEFAUT[s])
                indices[s] = st.selectbox(f"Indice de conversion : {systemes.NOMS[s]}", ids,
                                          index=ids.index(cur) if cur in ids else 0, key=f"sn_ind_{s}{v}",
                                          format_func=lambda i: systemes.indice(i).titre)
        with st.container(border=True):
            st.markdown("**Références**")
            dfs = st.data_editor(pd.DataFrame(base["sources"], columns=["sujet", "info", "lien"]),
                                 key=f"sn_src{v}", hide_index=True, width="stretch", num_rows="dynamic",
                                 column_config={"sujet": "Sujet", "info": "Ce qui est publié",
                                                "lien": st.column_config.LinkColumn("Lien")})
        with st.container(border=True):
            st.markdown("**Feuille de route**")
            dff = st.data_editor(pd.DataFrame(base["feuille"], columns=["phase", "quand", "actions", "indicateur"]),
                                 key=f"sn_feu{v}", hide_index=True, width="stretch", num_rows="dynamic",
                                 column_config={"phase": "Phase", "quand": "Quand", "actions": "Actions",
                                                "indicateur": "Indicateur à suivre"})

    def _texte(x: Any) -> str:
        """Case de texte : vide pour None ou NaN (ligne ajoutée puis laissée vide), sinon le texte."""
        if x is None or (isinstance(x, float) and not math.isfinite(x)):
            return ""
        return str(x).strip()

    def _nombre(x: Any, defaut: float = 0.0) -> float:
        try:
            f = float(x)
            return f if math.isfinite(f) else defaut
        except (TypeError, ValueError):
            return defaut

    inv = {strategie.NOMS[s]: s for s in strategie.SYSTEMES}
    reg = strategie.completer({
        "reference": ref_id,
        "parametres": {r["cle"]: _nombre(r["Valeur"], strategie.PARAMETRES[r["cle"]][1])
                       for r in dfp.to_dict("records")},
        "cycles": {r["cle"]: _nombre(r["Cycles par an"], 1.0) for r in dfc.to_dict("records")},
        "mixes": {_texte(r.get("Stratégie")): {inv[c]: _nombre(r.get(c)) for c in inv}
                  for r in dfm.to_dict("records") if _texte(r.get("Stratégie"))},
        "indices": indices,
        "sources": [{k: _texte(r.get(k)) for k in ("sujet", "info", "lien")}
                    for r in dfs.to_dict("records") if any(_texte(r.get(k)) for k in ("sujet", "info", "lien"))],
        "feuille": [{k: _texte(r.get(k)) for k in ("phase", "quand", "actions", "indicateur")}
                    for r in dff.to_dict("records") if any(_texte(r.get(k)) for k in ("phase", "actions"))],
    })
    inv_base = {n: c for c, n in strategie.BASES.items()}
    inv_ui = {n: c for c, n in strategie.UNITES_INVEST.items()}
    reg = strategie.completer({
        **reg,
        "prix_calcules": {r["cle"]: {"prix": {x: _nombre(r.get(strategie.NOMS[x])) for x in strategie.SYSTEMES},
                                     "statut": _texte(r.get("Statut")) or "hypothèse", "source": _texte(r.get("Source"))}
                          for r in dpc.to_dict("records")},
        "intrants": [{"nom": _texte(r.get("Intrant")), "unite": _texte(r.get("Unité")),
                      "prix": _nombre(r.get("Prix (DA par unité)")),
                      "base": inv_base.get(r.get("Quantité donnée"), "par_kg_poisson"),
                      "q": {x: _nombre(r.get(strategie.NOMS[x])) for x in strategie.SYSTEMES},
                      "statut": _texte(r.get("Statut")) or "hypothèse", "source": _texte(r.get("Source")),
                      "auto": _texte(r.get("auto"))}
                     for r in dfi.to_dict("records") if _texte(r.get("Intrant"))],
        "fixes": {r["cle"]: {"invest": _nombre(r.get("Investissement (DA)")),
                             "unite": inv_ui.get(r.get("Par"), "kg_an"),
                             "duree_ans": max(1.0, _nombre(r.get("Durée (ans)"), 10.0)),
                             "t_par_ouvrier": max(0.1, _nombre(r.get("t par ouvrier et par an"), 10.0)),
                             "statut": _texte(r.get("Statut")) or "hypothèse", "source": _texte(r.get("Source"))}
                  for r in dfx.to_dict("records")},
        "autres_invest": [{"nom": _texte(r.get("Investissement")),
                           "unite": inv_ui.get(r.get("Par"), "kg_an"),
                           "duree_ans": max(0.0, _nombre(r.get("Durée (ans)"))),
                           "montant": {x: _nombre(r.get(strategie.NOMS[x])) for x in strategie.SYSTEMES},
                           "statut": _texte(r.get("Statut")) or "hypothèse", "source": _texte(r.get("Source"))}
                          for r in dfa.to_dict("records") if _texte(r.get("Investissement"))],
    })
    reg["reference"] = ref_id
    modifie = json.dumps(reg, sort_keys=True, default=str) != json.dumps(
        {**strategie.completer(base), "reference": base.get("reference", "defaut")}, sort_keys=True, default=str)

    with t_edit:
        with st.container(horizontal=True):
            if st.button("Enregistrer", type="primary", icon=":material/save:", disabled=not modifie):
                strategie.enregistrer(reg, par=email)
                st.session_state.update(sn_base=reg, sn_quand=datetime.now().isoformat(), sn_par=email,
                                        sn_v=v + 1)
                _journaliser(email, "stratégie nationale modifiée", "")
                st.toast("Données enregistrées", icon=":material/check_circle:")
                st.rerun()
            if st.button("Annuler les modifications", icon=":material/undo:", disabled=not modifie):
                st.session_state["sn_v"] = v + 1
                st.rerun()
            if st.button("Revenir aux valeurs de départ", icon=":material/restart_alt:"):
                strategie.reinitialiser()
                st.session_state.update(sn_base=strategie.defaut(), sn_quand="", sn_par="", sn_v=v + 1)
                st.rerun()
        if modifie:
            st.caption(":material/edit_note: Modifications en cours, pas encore enregistrées.")

    if not reg["mixes"]:
        with t_bord:
            st.warning("Aucune stratégie : ajoutez-en une dans « Modifier les données ».", icon=":material/warning:")
        return

    # ---- 2. Calculs
    p = reg["parametres"]
    u = strategie.par_kg(ref, reg["indices"])
    ajout_c = max(0.0, p["objectif_court_t"] - p["production_actuelle_t"])
    ajout_l = max(0.0, p["objectif_long_t"] - p["production_actuelle_t"])
    noms_mix = list(reg["mixes"])
    res = {n: strategie.besoins(ajout_l, m, u, reg, ref) for n, m in reg["mixes"].items()}
    res_c = {n: strategie.besoins(ajout_c, m, u, reg, ref) for n, m in reg["mixes"].items()}
    an_c, an_l = int(p["annee_court"]), int(p["annee_long"])

    # ---- 3. Tableau de bord
    with t_bord:
        with st.container(horizontal=True, vertical_alignment="bottom"):
            choix = st.segmented_control("Stratégie affichée", noms_mix, default=noms_mix[min(1, len(noms_mix) - 1)],
                                         key="sn_vue") or noms_mix[0]
            horizon = st.segmented_control("Horizon", [an_c, an_l], default=an_l, key="sn_horizon") or an_l
        r = (res if horizon == an_l else res_c)[choix]
        ajout = ajout_l if horizon == an_l else ajout_c
        mx = {c: max(x[c] for x in res.values()) or 1 for c in ("aliment_t", "gwh", "eau_mm3", "surface_ha",
                                                               "volume_m3", "alevins_m")}
        bio_txt = (f"biofloc tel que simulé (indice {_fr(u['biofloc']['fcr'], 2)}, survie "
                   f"{u['biofloc']['survie']:.0%}, récolte {_fr(ref.biomasse_finale_kg)} kg par bassin et par cycle)")
        st.caption(f"Base de calcul : {ref_nom} ; {bio_txt}. Valeurs centrales ; les jauges comparent à la "
                   f"stratégie qui en demande le plus en {an_l}.")
        _sn_cartes([
            ("Production à ajouter", f"{_fr(ajout)} t/an",
             f"de {_fr(p['production_actuelle_t'])} à {_fr(p['objectif_long_t' if horizon == an_l else 'objectif_court_t'])} t",
             -1),
            ("Aliment", f"{_fr(r['aliment_t'])} t/an", f"soit {_fr(r['usines'], 1)} usines de "
             f"{_fr(p['capacite_usine_t'])} t", r["aliment_t"] / mx["aliment_t"]),
            ("Alevins", f"{_fr(r['alevins_m'], 1)} millions/an", "poissons à mettre en bassin",
             r["alevins_m"] / mx["alevins_m"]),
            ("Électricité", f"{_fr(r['gwh'], 1)} GWh/an", f"{_fr(r['cout_elec_mda'], 2)} milliard de DA",
             r["gwh"] / mx["gwh"]),
            ("Eau", f"{_fr(r['eau_mm3'], 1)} millions de m³", "remplissage, pertes et renouvellement",
             r["eau_mm3"] / mx["eau_mm3"]),
            ("Étangs", f"{_fr(r['surface_ha'])} ha",
             f"profondeur {_fr(systemes.Hypotheses().profondeur_etang[1], 1)} m",
             r["surface_ha"] / mx["surface_ha"]),
            ("Bassins fermés", f"{_fr(r['volume_m3'])} m³", "biofloc et RAS", r["volume_m3"] / mx["volume_m3"]),
            ("Biofloc : fois le scénario", f"× {_fr(r['par_systeme']['biofloc'].get('fois_scenario', 0))}",
             f"soit {_fr(r['par_systeme']['biofloc'].get('bassins_scenario', 0))} bassins comme celui du scénario",
             -1),
            ("Investissement à faire", f"{_fr(r['investissement_mda'], 1)} milliards de DA",
             "bassins, étangs, équipements et autres investissements saisis", -1),
            ("Coût complet par kg", f"{_fr(r['cout_kg'])} DA", "intrants, investissement, entretien, main-d'œuvre",
             min(1.0, r["cout_kg"] / max(1.0, p["prix_vente_da_kg"]))),
            ("Reste par kg vendu", f"{_fr(r['reste_kg'])} DA", f"vente {_fr(p['prix_vente_da_kg'])} DA/kg ; "
             f"{_fr(r['reste_prime_kg'])} DA avec la prime", max(0.0, r["reste_kg"]) / max(1.0, p["prix_vente_da_kg"])),
        ])

        traj = strategie.trajectoire(reg)
        with _panel("Trajectoire de production visée (t/an)",
                    "Ligne droite entre la production actuelle et chaque objectif."):
            st.echarts_chart({
                **ANIMATION,
                "tooltip": {"trigger": "axis", "valueFormatter": "%,.0f t"},
                "grid": {"left": 12, "right": 24, "top": 24, "bottom": 8, "containLabel": True},
                "xAxis": {"type": "category", "data": [str(a) for a, _ in traj], "boundaryGap": False},
                "yAxis": {"type": "value"},
                "series": [{"type": "line", "name": "Production visée", "smooth": True,
                            "data": [round(t) for _, t in traj], "symbolSize": 9,
                            "lineStyle": {"width": 4, "color": COULEURS[0]},
                            "itemStyle": {"color": COULEURS[2]},
                            "areaStyle": _degrade(COULEURS[0], 0.35),
                            "markPoint": {"data": [{"type": "max", "name": "Objectif"}]}}],
            }, height=320, alt="Trajectoire de production visée")

        part = pd.DataFrame([{"Système": strategie.NOMS[s], "t": round(x["tonnes"])}
                             for s, x in r["par_systeme"].items()])
        with _panel(f"Répartition de la production ajoutée : {choix}"):
            st.echarts_chart({
                **ANIMATION, "color": list(COULEURS),
                "tooltip": {"trigger": "item", "valueFormatter": "%,.0f t"},
                "legend": {"bottom": 0},
                "series": [{"type": "pie", "radius": ["42%", "72%"], "roseType": "radius",
                            "itemStyle": {"borderRadius": 10, "borderColor": "#fff", "borderWidth": 2},
                            "label": {"formatter": "{b}\n{d} %"},
                            "data": [{"name": a, "value": b} for a, b in zip(part["Système"], part["t"])]}],
            }, height=360, alt="Répartition par système")

        cout = pd.DataFrame(
            [{"Poste": "Ventes", "Milliards de DA": round(r["ventes_mda"], 2)},
             {"Poste": "Prime de l'État", "Milliards de DA": round(r["prime_mda"], 2)},
             {"Poste": "Total des coûts", "Milliards de DA": round(r["cout_total_mda"], 2)}]
            + [{"Poste": k, "Milliards de DA": round(x, 2)}
               for k, x in sorted(r["couts_mda"].items(), key=lambda kv: -kv[1]) if x > 0])
        _bar_chart(cout, "Poste", "Milliards de DA", f"Argent en jeu par an en {horizon} (milliards de DA)",
                   caption="Détail par système et par poste dans l'onglet « Coûts détaillés ».",
                   horizontal=True, fmt="%,.2f")

    # ---- 3 bis. Coûts détaillés
    cpk = strategie.couts_par_kg(u, reg, ref)
    with t_cout:
        manque = strategie.a_renseigner(reg)
        if manque:
            st.warning("Pas encore comptés (statut « à renseigner ») : " + ", ".join(manque)
                       + ". Saisissez prix et quantités dans « Modifier les données ».", icon=":material/info:")
        sans_q = strategie.prix_sans_quantite(reg)
        if sans_q:
            st.warning("Prix saisi mais quantité 0 dans tous les systèmes, donc coût nul : "
                       + ", ".join(sans_q) + ". Saisissez la quantité par système dans « Modifier les "
                       "données » (tableau « Autres intrants »).", icon=":material/warning:")
        _sn_cartes([(strategie.NOMS[x], f"{_fr(cpk[x]['total'])} DA/kg",
                     f"vente {_fr(p['prix_vente_da_kg'])} DA/kg : reste {_fr(p['prix_vente_da_kg'] - cpk[x]['total'])} DA",
                     min(1.0, cpk[x]["total"] / max(1.0, p["prix_vente_da_kg"]))) for x in strategie.SYSTEMES])
        _bar_chart(pd.DataFrame({"Système": [strategie.NOMS[x] for x in strategie.SYSTEMES],
                                 "DA par kg": [round(cpk[x]["total"]) for x in strategie.SYSTEMES]}),
                   "Système", "DA par kg", "Coût complet d'un kg de tilapia récolté",
                   caption="Sur les cartes, la jauge montre la part du prix de vente absorbée par les coûts.",
                   horizontal=True, fmt="%,.0f")
        sys_vu = st.segmented_control("Système détaillé", strategie.SYSTEMES, default="biofloc",
                                      format_func=strategie.NOMS.get, key="sn_cout_sys") or "biofloc"
        c = cpk[sys_vu]
        postes = sorted(((k, x) for k, x in c["postes"].items() if x > 0), key=lambda kv: -kv[1])
        _bar_chart(pd.DataFrame({"Poste": [k for k, _ in postes], "DA par kg": [round(x, 1) for _, x in postes]}),
                   "Poste", "DA par kg", f"{strategie.NOMS[sys_vu]} : coût de chaque poste par kg récolté",
                   horizontal=True, fmt="%,.1f")
        src = {strategie.POSTES_CALCULES[k][0]: (reg["prix_calcules"][k]["statut"], reg["prix_calcules"][k]["source"],
                                                  reg["prix_calcules"][k]["prix"].get(sys_vu, 0.0))
               for k in strategie.POSTES_CALCULES}
        src.update({x["nom"]: (x["statut"], x["source"], x["prix"]) for x in reg["intrants"]})
        for nom, quoi in c["sources_q"].items():
            if nom in src:
                src[nom] = (src[nom][0], f"Quantité : {quoi} ({ref_nom}). " + src[nom][1], src[nom][2])
        src.update({x["nom"]: (x["statut"], x["source"], None) for x in reg["autres_invest"]})
        fx = reg["fixes"][sys_vu]
        src["Investissement (remboursement et intérêts)"] = (fx["statut"], fx["source"], None)
        src["Entretien"] = ("hypothèse", f"{_fr(p['entretien_pct'], 1)} % de l'investissement par an", None)
        src["Main-d'œuvre"] = ("hypothèse", f"{_fr(fx['t_par_ouvrier'])} t par ouvrier et par an ; salaire "
                               f"{_fr(p['salaire_mensuel_da'])} DA/mois + {_fr(p['charges_sociales_pct'])} % de charges",
                               None)
        if sys_vu in strategie.ETANGS:
            rz = strategie.RELIZANE
            ecart = c["invest_base_kg_an"] / rz["da_kg_an"]
            msg = (f"Base de l'investissement : {_fr(fx['invest'])} DA {strategie.UNITES_INVEST[fx['unite']].removeprefix('DA ')}"
                   f". Le modèle produit {_fr(c['capacite_t_ha_an'], 1)} t/ha/an, soit "
                   f"{_fr(c['invest_base_kg_an'])} DA par kg de capacité annuelle. Relizane annonce "
                   f"{_fr(rz['t_ha_an'])} t/ha/an, soit {_fr(rz['da_kg_an'])} DA par kg/an.")
            if ecart > 1.5 or ecart < 0.67:
                st.warning(msg + f" Écart : × {_fr(ecart, 1)}. Si les 100 t/an de Relizane sont confirmées, "
                           "passez l'investissement en « DA par kg/an de capacité » (≈ 400).",
                           icon=":material/compare_arrows:")
            else:
                st.info(msg, icon=":material/compare_arrows:")
        with _panel(f"Calcul détaillé : {strategie.NOMS[sys_vu]}",
                    f"Investissement : {_fr(c['invest_kg_an'])} DA par kg de capacité annuelle (dont "
                    f"{_fr(c['invest_base_kg_an'])} pour les bassins et équipements), sur "
                    f"{_fr(fx['duree_ans'])} ans à {_fr(p['taux_interet_pct'], 1)} %. "
                    f"{_fr(c['cycles'], 2)} cycles par an."):
            st.dataframe(pd.DataFrame([{
                "Poste": k, "Quantité par kg": (_fr(c["quantites"][k][0], 3) + " " + c["quantites"][k][1])
                if k in c["quantites"] else "",
                "Prix": "" if src.get(k, ("", "", None))[2] is None else f"{_fr(src[k][2], 2)} DA",
                "DA par kg": round(x, 1), "Part": f"{x / max(1e-9, c['total']):.0%}",
                "Statut": src.get(k, ("", "", None))[0], "Source": src.get(k, ("", "", None))[1]}
                for k, x in postes] + [{"Poste": "Total", "Quantité par kg": "", "Prix": "",
                                        "DA par kg": round(c["total"], 1), "Part": "100%", "Statut": "", "Source": ""}]),
                hide_index=True, width="stretch")
        with _panel("Tous les systèmes, poste par poste (DA par kg)"):
            tous = sorted({k for x in cpk.values() for k, y in x["postes"].items() if y > 0})
            st.dataframe(pd.DataFrame({"Poste": tous + ["Total"], **{
                strategie.NOMS[x]: [round(cpk[x]["postes"].get(k, 0.0), 1) for k in tous] + [round(cpk[x]["total"], 1)]
                for x in strategie.SYSTEMES}}), hide_index=True, width="stretch")

    # ---- 4. Comparer les stratégies
    with t_strat:
        lignes = [("Aliment (t/an)", "aliment_t", 0), ("Usines d'aliment", "usines", 1),
                  ("Alevins (millions/an)", "alevins_m", 1), ("Électricité (GWh/an)", "gwh", 1),
                  ("Eau (millions de m³/an)", "eau_mm3", 1), ("Étangs (ha)", "surface_ha", 0),
                  ("Bassins fermés (m³)", "volume_m3", 0), ("Coût aliment (milliards DA)", "cout_aliment_mda", 2),
                  ("Coût électricité (milliards DA)", "cout_elec_mda", 2),
                  ("Coûts totaux (milliards DA)", "cout_total_mda", 2),
                  ("Investissement à faire (milliards DA)", "investissement_mda", 1),
                  ("Coût complet par kg (DA)", "cout_kg", 0), ("Prime (milliards DA)", "prime_mda", 2),
                  ("Ventes (milliards DA)", "ventes_mda", 2), ("Reste par kg (DA)", "reste_kg", 0)]
        metr = st.selectbox("Comparer sur", [l[0] for l in lignes], key="sn_metr")
        cle, n = next((c, k) for l, c, k in lignes if l == metr)
        _bar_chart(pd.DataFrame({"Stratégie": noms_mix, metr: [round(res[m][cle], n) for m in noms_mix]}),
                   "Stratégie", metr, f"{metr}, en {an_l}", horizontal=True, fmt="%,.1f")
        for titre, rr, aj in ((f"D'ici {an_c} : {_fr(ajout_c)} t de plus par an", res_c, ajout_c),
                              (f"D'ici {an_l} : {_fr(ajout_l)} t de plus par an", res, ajout_l)):
            with _panel(titre):
                st.dataframe(pd.DataFrame({"Besoin par an": [l[0] for l in lignes],
                                           **{m: [_fr(rr[m][c], k) for _, c, k in lignes] for m in noms_mix}}),
                             hide_index=True, width="stretch")
        with _panel("Entrées par kg récolté (valeurs centrales)",
                    "Biofloc : résultat du scénario choisi, tel quel. RAS et étang : indice choisi et formules publiées."):
            st.dataframe(pd.DataFrame([{
                "Système": strategie.NOMS[s], "Indice de conversion": round(u[s]["fcr"], 2),
                "Aliment kg/kg": round(u[s]["aliment"], 2), "kWh/kg": round(u[s]["kwh"], 2),
                "Eau m³/kg": round(u[s]["eau"], 2), "kg/m³ par cycle": round(u[s]["kg_m3_cycle"], 2),
                "Survie": f"{u[s]['survie']:.0%}"} for s in strategie.SYSTEMES]), hide_index=True, width="stretch")
        with _panel("Aliment selon l'étude publiée retenue",
                    "Même stratégie, avec les indices publiés les plus bas puis les plus hauts."):
            for m in noms_mix:
                lo, hi = strategie.fourchette_aliment(ajout_l, reg["mixes"][m], ref)
                st.markdown(f"- **{_h.escape(m)}** : de {_fr(lo)} à {_fr(hi)} t/an, soit "
                            f"{_fr(lo / p['capacite_usine_t'], 1)} à {_fr(hi / p['capacite_usine_t'], 1)} usines")

    # ---- 5. Feuille de route
    with t_feuille:
        etapes = "".join(
            f'<div class="sn-etape" style="animation-delay:{i * 0.12:.2f}s"><span class="sn-quand">'
            f'{_h.escape(e["quand"])}</span><b>{_h.escape(e["phase"])}</b><div>{_h.escape(e["actions"])}</div>'
            f'<div class="sn-ind">Indicateur : {_h.escape(e["indicateur"])}</div></div>'
            for i, e in enumerate(reg["feuille"]))
        st.html(_SN_CSS + f'<div class="sn-frise">{etapes}</div>')
        rb = res.get("B. Équilibré", res[choix])
        st.caption(f"Repères chiffrés pour {an_l} (stratégie {'B' if 'B. Équilibré' in res else choix}) : "
                   f"{_fr(rb['aliment_t'])} t d'aliment, {_fr(rb['usines'], 1)} usines, "
                   f"{_fr(rb['alevins_m'], 1)} millions d'alevins par an.")

    # ---- 6. Références
    with t_src:
        cartes = "".join(
            f'<a href="{_h.escape(s["lien"])}" target="_blank" rel="noopener" style="animation-delay:{i * 0.05:.2f}s">'
            f'<b>{_h.escape(s["sujet"])}</b><div>{_h.escape(s["info"])}</div><small>{_h.escape(s["lien"])}</small></a>'
            for i, s in enumerate(reg["sources"]) if s["lien"].startswith(("http://", "https://")))
        st.html(_SN_CSS + f'<div class="sn-src">{cartes}</div>')
        with _panel("Sources des prix et des coûts",
                    "Chaque ligne se modifie dans « Modifier les données ». Statut « hypothèse » : "
                    "à remplacer par un devis ou un prix relevé."):
            lignes_src = ([{"Poste": strategie.POSTES_CALCULES[k][0], "Statut": x["statut"], "Source": x["source"]}
                           for k, x in reg["prix_calcules"].items()]
                          + [{"Poste": x["nom"], "Statut": x["statut"], "Source": x["source"]} for x in reg["intrants"]]
                          + [{"Poste": f"Investissement et main-d'œuvre : {strategie.NOMS[k]}", "Statut": x["statut"],
                              "Source": x["source"]} for k, x in reg["fixes"].items()]
                          + [{"Poste": x["nom"], "Statut": x["statut"], "Source": x["source"]}
                             for x in reg["autres_invest"]]
                          + [{"Poste": lib, "Statut": "hypothèse" if "ypothèse" in src else "source", "Source": src}
                             for k, (lib, _, _, src) in strategie.PARAMETRES.items()
                             if k in ("taux_interet_pct", "entretien_pct", "salaire_mensuel_da", "charges_sociales_pct",
                                      "jours_vide")])
            st.dataframe(pd.DataFrame(lignes_src), hide_index=True, width="stretch")
            n_h = sum(1 for x in lignes_src if x["Statut"] != "source")
            st.caption(f"{n_h} ligne(s) sur {len(lignes_src)} reposent sur une hypothèse ou restent à renseigner.")
        st.caption("Indices de conversion et formules RAS et étang : voir la page « Comparer les systèmes "
                   "d'élevage » et REFERENTIEL_RAS_ETANG.md. Chiffres nationaux : annonces publiques, souvent "
                   "contradictoires, à remplacer par des statistiques officielles.")


def _comptes_page() -> None:
    email, droits = _acces()
    if "administrer" not in droits:
        st.error("Page réservée aux administrateurs.", icon=":material/lock:")
        return
    st.title("Comptes et rôles", icon=":material/group:", anchor=False)
    if not _auth_configuree():
        st.warning(
            "**Mode local : aucune connexion n'est configurée**, donc ces comptes ne sont pas "
            "encore appliqués. Pour les activer, ajoutez une section `[auth]` (Google ou "
            "Microsoft) dans `.streamlit/secrets.toml` : chaque personne se connecte alors avec "
            "son compte et reçoit le rôle défini ici.", icon=":material/info:")
    st.caption(f"Base : `{store.chemin_db()}` · Adresses toujours administrateur "
               f"(variable `BFTSIM_ADMINS`) : {', '.join(store.admins_initiaux()) or 'aucune'}.")

    with st.form("compte", clear_on_submit=True):
        c1, c2, c3 = st.columns([3, 2, 2])
        adresse = c1.text_input("Adresse e-mail du compte")
        nom = c2.text_input("Nom (facultatif)")
        role = c3.selectbox("Rôle", store.ROLES, format_func=store.LIBELLE_ROLE.get)
        actif = st.checkbox("Compte actif", True)
        if st.form_submit_button("Ajouter ou mettre à jour", type="primary",
                                 icon=":material/person_add:"):
            if adresse.strip().lower() == email and (role != "admin" or not actif):
                st.error("Vous ne pouvez pas retirer vos propres droits d'administrateur.",
                         icon=":material/lock:")
            else:
                try:
                    store.enregistrer_utilisateur(adresse, role, nom=nom, actif=actif, par=email)
                    _journaliser(email, "compte enregistré",
                                 f"{adresse.strip().lower()} → {store.LIBELLE_ROLE[role]}"
                                 + ("" if actif else " (désactivé)"))
                    st.success(f"Compte {adresse} enregistré.", icon=":material/check:")
                except ValueError as exc:
                    st.error(str(exc), icon=":material/error:")

    comptes = store.utilisateurs()
    if not comptes:
        st.info("Aucun compte pour l'instant.", icon=":material/group_off:")
        return
    df = pd.DataFrame(comptes)
    df["role"] = df["role"].map(store.LIBELLE_ROLE)
    df["actif"] = df["actif"].astype(bool)
    st.dataframe(df, hide_index=True, width="stretch", column_config={
        "email": "Adresse", "nom": "Nom", "role": "Rôle", "actif": "Actif",
        "cree_le": "Créé le (UTC)", "cree_par": "Créé par"})
    _fermes_des_comptes(email, comptes)
    st.subheader("Supprimer un compte", anchor=False)
    with st.container(horizontal=True, vertical_alignment="bottom"):
        cible = st.selectbox("Supprimer un compte", [c["email"] for c in comptes],
                             index=None, placeholder="Choisir une adresse")
        if st.button("Supprimer", icon=":material/delete:", disabled=cible is None):
            if cible == email:
                st.error("Vous ne pouvez pas supprimer votre propre compte.",
                         icon=":material/lock:")
            elif store.supprimer_utilisateur(str(cible)):
                _journaliser(email, "compte supprimé", str(cible))
                st.rerun()


def _fermes_des_comptes(email: str, comptes: list[dict[str, Any]]) -> None:
    """Rattache chercheurs et opérateurs à leurs fermes, et les bassins sans ferme à une ferme."""
    st.subheader("Fermes des comptes", anchor=False)
    st.caption("L'administrateur voit tout. Un chercheur ou un opérateur ne voit que les bassins "
               "des fermes choisies ici, et seulement ses propres résultats, calculs et fiches "
               "de calage. Sans connexion configurée (mode local), rien n'est cloisonné.")
    liste_fermes = ferme.fermes()
    if not liste_fermes:
        st.info("Aucune ferme : créez-en une dans Administration → Fermes et app mobile.",
                icon=":material/agriculture:")
        return
    noms = {int(f["id"]): str(f["nom"]) for f in liste_fermes}
    par_compte = ferme.fermes_par_utilisateur()
    autres = [c for c in comptes if c["role"] != "admin"]
    if autres:
        st.dataframe(pd.DataFrame([{
            "Adresse": c["email"], "Rôle": store.LIBELLE_ROLE[str(c["role"])],
            "Fermes": ", ".join(noms.get(i, str(i)) for i in par_compte.get(str(c["email"]), []))
                      or "aucune (ne voit aucun bassin)"} for c in autres]),
            hide_index=True, width="stretch")
        with st.container(horizontal=True, vertical_alignment="bottom"):
            cible = st.selectbox("Compte", [str(c["email"]) for c in autres], index=None,
                                 placeholder="Choisir une adresse", key="fc_compte")
            choix = st.multiselect("Ses fermes", list(noms), format_func=noms.get,
                                   default=par_compte.get(str(cible), []) if cible else [],
                                   placeholder="Aucune", key=f"fc_fermes::{cible}",
                                   disabled=cible is None)
            if st.button("Enregistrer les fermes", icon=":material/save:", disabled=cible is None):
                ferme.regler_fermes_utilisateur(str(cible), choix, par=email)
                _journaliser(email, "fermes du compte", f"{cible} → "
                             + (", ".join(noms[i] for i in choix) or "aucune"))
                st.rerun()
    libres = [str(b["bassin"]) for b in terrain.bassins()
              if ferme.ferme_du_bassin(str(b["bassin"])) is None]
    if libres:
        st.markdown("**Bassins saisis sans ferme**")
        st.caption("Bassins notés dans Saisie terrain sans ferme (avant ce réglage, ou par un "
                   "administrateur) : seul l'administrateur les voit tant qu'ils n'en ont pas.")
        with st.container(horizontal=True, vertical_alignment="bottom"):
            b_libre = st.selectbox("Bassin", libres, index=None, placeholder="Choisir un bassin",
                                   key="fc_bassin")
            f_libre = st.selectbox("Ferme", list(noms), format_func=noms.get, index=None,
                                   placeholder="Choisir une ferme", key="fc_bassin_ferme")
            if st.button("Rattacher", icon=":material/link:",
                         disabled=b_libre is None or f_libre is None):
                ferme.rattacher_bassin_terrain(str(b_libre), int(f_libre or 0), par=email)
                _journaliser(email, "bassin rattaché", f"{b_libre} → {noms[int(f_libre or 0)]}")
                st.rerun()


def _journal_page() -> None:
    _, droits = _acces()
    if "administrer" not in droits:
        st.error("Page réservée aux administrateurs.", icon=":material/lock:")
        return
    st.title("Journal d'activité", icon=":material/history:", anchor=False)
    st.caption("Connexions, simulations lancées, scénarios enregistrés et changements de "
               "comptes, du plus récent au plus ancien (heures en UTC).")
    lignes = store.lire_journal(limite=5000)
    if not lignes:
        st.info("Le journal est vide.", icon=":material/history:")
        return
    df = pd.DataFrame(lignes)
    c1, c2 = st.columns(2)
    actions = c1.multiselect("Actions", sorted(df["action"].unique()))
    personnes = c2.multiselect("Personnes", sorted(df["email"].unique()))
    if actions:
        df = df[df["action"].isin(actions)]
    if personnes:
        df = df[df["email"].isin(personnes)]
    st.dataframe(df, hide_index=True, width="stretch", column_config={
        "horodatage": "Date et heure (UTC)", "email": "Personne", "action": "Action",
        "detail": "Détail"})
    st.download_button("Télécharger (CSV)", _csv(df), "journal_bftsim.csv", "text/csv",
                       icon=":material/download:")


_NIVEAU = {"rouge": ("À traiter", "red", ":material/error:"),
           "orange": ("À surveiller", "orange", ":material/warning:"),
           "vert": ("Tout va bien", "green", ":material/check_circle:"),
           "gris": ("Hors cycle ou sans plan", "gray", ":material/schedule:")}


def _spec_prevu_mesure(prevu: list[float | None] | None, reel: list[list[float]],
                       titre: str) -> dict[str, Any]:
    series: list[dict[str, Any]] = []
    if prevu:
        series.append({"name": "prévu (plan du jour 0)", "type": "line", "showSymbol": False,
                       "data": [[j, v] for j, v in enumerate(prevu)], "connectNulls": True,
                       "lineStyle": {"width": 2}})
    series.append({"name": "mesuré", "type": "scatter", "symbolSize": 8, "data": reel})
    return {**ANIMATION, "color": list(cmp.PALETTE),
            "tooltip": {"trigger": "item", "valueFormatter": "%,.3g"},
            "legend": {"top": 0}, "grid": {"left": 12, "right": 18, "top": 36, "bottom": 28,
                                            "containLabel": True},
            "xAxis": {"type": "value", "name": "jour", "min": 0},
            "yAxis": {"type": "value", "scale": True}, "series": series}


def _fiche_bassin(fiche: dict[str, Any]) -> None:
    """Caractéristiques saisies à la création du bassin, en lecture seule."""
    with st.expander("Fiche du bassin (caractéristiques saisies à sa création)",
                     icon=":material/assignment:"):
        lignes = ferme.fiche_lisible(fiche)
        st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch",
                     height=35 * (len(lignes) + 1) + 3, column_config={
                         "Groupe": st.column_config.TextColumn(width="small"),
                         "Valeur": st.column_config.TextColumn(width="large")})


def _suivi_page() -> None:
    email, droits = _acces()
    if "comparer" not in droits:
        st.error("Page réservée aux chercheurs et administrateurs.", icon=":material/lock:")
        return
    st.title("Suivi des bassins", icon=":material/monitor_heart:", anchor=False)
    st.caption(f"Rouge : une mesure d'aujourd'hui ou d'hier dépasse un seuil d'alerte. Orange : "
               f"plus de {suivi.JOURS_SANS_SAISIE} jours sans saisie, pesée à plus de "
               f"±{100 * suivi.ECART_POIDS:.0f} % du plan, aliment à plus de "
               f"±{100 * suivi.ECART_ALIMENT:.0f} % de la consigne {suivi.JOURS_ECART_ALIMENT} "
               f"jours de suite, protocole suivi à moins de "
               f"{100 * suivi.TAUX_PROTOCOLE_MIN:.0f} % sur 7 jours, ou plan en échec.")
    permis = _bassins_permis(email, droits)
    etats = [e for e in suivi.tableau() if permis is None or e["bassin"] in permis]
    if not etats:
        st.info("Aucun bassin suivi : créez une ferme et un code d'accès (Administration → "
                "Fermes et app mobile), puis l'éleveur crée son bassin depuis l'app.",
                icon=":material/agriculture:")
        return
    with st.container(horizontal=True):
        for niv in suivi.NIVEAUX:
            st.metric(_NIVEAU[niv][0], sum(e["niveau"] == niv for e in etats), border=True)
        st.metric("Réponses d'éleveurs à lire", sum(e["messages"]["reponses"] for e in etats),
                  border=True)

    for niv in suivi.NIVEAUX:
        groupe = [e for e in etats if e["niveau"] == niv]
        if not groupe:
            continue
        lib, couleur, icone = _NIVEAU[niv]
        st.subheader(f"{lib} ({len(groupe)})", anchor=False)
        for e in groupe:
            with st.container(border=True):
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.markdown(f"**{e['ferme']} · {e['nom']}**")
                    st.badge(lib, color=couleur, icon=icone)
                    st.caption(f"jour {e['j']} / {e['duree']}")
                    st.caption("dernière saisie : " + (f"j{e['derniere_saisie_j']}"
                                                       if e["derniere_saisie"] else "aucune"))
                    if e["taux_protocole"] is not None:
                        st.caption(f"protocole 7 j : {100 * e['taux_protocole']:.0f} %")
                    m = e["messages"]
                    if m["reponses"]:
                        st.badge(f"{m['reponses']} réponse(s) à lire", color="blue",
                                 icon=":material/mark_chat_unread:")
                    elif m["ouverts"]:
                        st.caption(f"{m['ouverts']} message(s) en cours")
                    if st.button("Ouvrir", key=f"suivi_ouvrir_{e['bassin']}",
                                 icon=":material/open_in_full:", type="tertiary"):
                        st.session_state["suivi_bassin"] = e["bassin"]
                for r in e["raisons"]:
                    st.markdown(f"- {r}")
                if e["infos"]:
                    st.caption(" · ".join(e["infos"]))

    st.divider()
    par_id = {e["bassin"]: e for e in etats}
    ids = list(par_id)
    choix = st.session_state.get("suivi_bassin")
    sel = st.selectbox("Détail d'un bassin", ids, index=ids.index(choix) if choix in ids else None,
                       format_func=lambda b: f"{par_id[b]['ferme']} · {par_id[b]['nom']}",
                       placeholder="Choisir un bassin ou cliquer sur « Ouvrir »")
    if sel is None:
        return
    st.session_state["suivi_bassin"] = sel
    e = par_id[sel]
    b = ferme.bassin_de_ferme(sel, None)
    st.subheader(f"{e['ferme']} · {e['nom']} — jour {e['j']} / {e['duree']}", anchor=False)
    if ferme.plan_calcule(sel) is not None:
        if st.button("Ouvrir les résultats complets", icon=":material/query_stats:",
                     help="Tous les tableaux et courbes du plan, comme pour un scénario. Pour le "
                          "comparer à des scénarios : page Comparer des scénarios."):
            if _calculer_bassins({f"{e['ferme']} · {e['nom']}": sel}):
                st.session_state["res_ouvrir"] = ferme.resultat_du_bassin(sel)
                st.session_state.pop("res_table", None)
                st.switch_page(_pages_cibles()["resultats"])
    _fiche_bassin(b["fiche"])
    comp = ferme.comparaison(b)
    zone = st.container()                # un graphique par ligne, pleine largeur
    for cle, titre in (("poids_moyen", "Poids moyen (g)"), ("o2", "Oxygène (mg/L)")):
        with zone:
            with _panel(titre):
                st.echarts_chart(_spec_prevu_mesure((comp["prevu"] or {}).get(cle),
                                                    comp["reel"].get(cle, []), titre),
                                 height=260, alt=titre)
    df = terrain.tableau(sel)
    with _panel("Dernières saisies", "Les 10 derniers jours saisis, du plus récent au plus "
                                     "ancien."):
        if df.empty:
            st.caption("Aucune saisie.")
        else:
            config: dict[str, Any] = {m.cle: st.column_config.NumberColumn(_libelle(m))
                                      for m in terrain.MESURES}
            config.update({"jour": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
                           "nh3_libre": st.column_config.NumberColumn("NH₃ libre (mg N/L)",
                                                                      format="%.3f"),
                           "remarque": "Remarque", "bassin": None})
            if "remarque" in df:
                df["remarque"] = df["remarque"].fillna("")
            st.dataframe(df.iloc[::-1].head(10), hide_index=True, width="stretch",
                         column_config=config)

    st.subheader("Messages à l'éleveur", anchor=False)
    with st.form(f"msg_{sel}", clear_on_submit=True):
        texte = st.text_area("Nouveau message", max_chars=2000, placeholder=(
            "Ex. : O₂ bas deux matins de suite — ajoutez un aérateur la nuit et baissez la "
            "ration à 80 % jusqu'à jeudi."))
        if st.form_submit_button("Envoyer", type="primary", icon=":material/send:"):
            try:
                mid = suivi.envoyer(sel, texte, par=email)
                _journaliser(email, "message à l'éleveur", f"{sel} n° {mid}")
                st.success("Message envoyé : l'éleveur le verra en haut de son écran "
                           "« Aujourd'hui ».", icon=":material/check:")
            except ValueError as exc:
                st.error(str(exc), icon=":material/error:")
    hist = suivi.messages(sel)
    if not hist:
        st.caption("Aucun message pour ce bassin.")
    lib_statut = {"envoye": ("envoyé, pas encore lu", "gray"), "lu": ("lu", "blue"),
                  "fait": ("fait", "green")}
    for m in hist:
        with st.container(border=True):
            with st.container(horizontal=True, vertical_alignment="center"):
                st.caption(f"{m['cree_le'][:16].replace('T', ' ')} (UTC) · {m['auteur']}")
                st.badge(lib_statut[m["statut"]][0], color=lib_statut[m["statut"]][1])
            st.markdown(m["texte"])
            if m["reponse"]:
                st.info(f"**Réponse de l'éleveur** ({(m['repondu_le'] or '')[:16].replace('T', ' ')}"
                        f") : {m['reponse']}", icon=":material/reply:")
    if e["messages"]["reponses"] and st.button(        # le badge reste tant qu'on ne clique pas
            "Marquer les réponses comme lues", icon=":material/mark_chat_read:",
            key=f"suivi_lu::{sel}"):
        suivi.reponses_vues(sel)
        st.rerun()


def _calage_des_fermes(email: str, liste: list[dict[str, Any]]) -> None:
    """Choix, ferme par ferme, de la fiche de calage validée appliquée aux prochains plans."""
    st.subheader("Calage utilisé pour les plans", anchor=False)
    st.caption("Les plans envoyés à l'app mobile sont calculés avec les paramètres par défaut, "
               "sauf si une fiche de calage **validée** est choisie ici. Elle s'applique aux "
               "plans calculés ensuite (nouveaux bassins, plans relancés) ; un plan déjà figé ne "
               "change pas. Choisissez une fiche calée dans des conditions proches de la ferme "
               "(aliment, température, densité).")
    valides = [f for f in fiches.lister(avec_retirees=False) if f["statut"] == "valide"]
    lignes = []
    for f in liste:
        fc = ferme.fiche_calage_de(int(f["id"]))
        if fc is None:
            etat = "aucune : non calé"
        elif fc["statut"] != "valide":
            etat = f"{fc['nom']} v{fc['version']} retirée : les plans repassent en non calé"
        else:
            m = fiches.etat_modele(fc)
            etat = f"{fc['nom']} v{fc['version']}" + ("" if m["a_jour"] else f" · {m['texte']}")
        lignes.append({"Ferme": f["nom"], "Fiche de calage": etat})
    st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch")
    if not valides:
        st.caption("Aucune fiche validée pour l'instant : une fiche se valide dans la page "
                   "Calage, après avoir prédit un autre bassin ou un autre cycle.")
        return
    with st.form("calage_ferme", border=True):
        c1, c2 = st.columns(2)
        fch = c1.selectbox("Ferme", liste, format_func=lambda f: f["nom"], index=None,
                           placeholder="Choisir une ferme")
        fid = c2.selectbox("Fiche validée", [None] + [f["id"] for f in valides],
                           format_func=lambda i: "Aucune (paramètres par défaut)" if i is None
                           else fiches.resume(next(f for f in valides if f["id"] == i)))
        if st.form_submit_button("Appliquer aux prochains plans", icon=":material/tune:"):
            if fch is None:
                st.error("Choisissez une ferme.", icon=":material/error:")
            else:
                try:
                    ferme.choisir_fiche_calage(int(fch["id"]), fid)
                    _journaliser(email, "calage de ferme",
                                 f"{fch['nom']} : {'aucune' if fid is None else f'fiche {fid}'}")
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc), icon=":material/error:")


@st.dialog("Vérifier les prix du bassin avant le calcul", width="large")
def _dialogue_prix_plan(email: str, b: dict[str, Any]) -> None:
    fiche = b["fiche"]
    st.caption(f"{b['ferme']} · {b['nom']} : prix de la fiche du bassin. Un prix resté égal "
               "au prix d'exemple du modèle est signalé. L'éleveur les change dans la fiche, "
               "sur l'app mobile.")
    defauts = {c["cle"]: c["defaut"] for c in ferme.schema_fiche()}

    def _exemple(cle: str) -> bool:
        x, d = fiche.get(cle), defauts.get(cle)
        return x is None or (d is not None and abs(float(x) - float(d)) < 1e-9)

    lignes = [{"Prix": c.libelle, "Valeur": fiche.get(c.cle), "Unité": c.unite,
               "Origine": "exemple" if _exemple(c.cle) else "fiche"}
              for c in ferme.FICHE if c.groupe == "Économie" and c.type == "nombre"]
    st.markdown(f"**Monnaie** : {libelle_monnaie(fiche.get('monnaie'))}")
    st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch",
                 column_config={"Valeur": st.column_config.NumberColumn(format="%.2f")})
    exemples = [x["Prix"] for x in lignes if x["Origine"] == "exemple"]
    if exemples:
        st.warning("Prix d'exemple, non saisis dans la fiche : " + ", ".join(exemples) + ".",
                   icon=":material/fact_check:")
    b1, b2 = st.columns(2)
    if b1.button("Relancer avec ces prix", type="primary", icon=":material/refresh:",
                 width="stretch"):
        ferme.demander_plan(b["bassin"], par=email)
        _journaliser(email, "plan relancé", b["bassin"])
        st.rerun()
    if b2.button("Modifier", icon=":material/edit:", width="stretch"):
        st.rerun()


def _fermes_page() -> None:
    email, droits = _acces()
    if "administrer" not in droits:
        st.error("Page réservée aux administrateurs.", icon=":material/lock:")
        return
    st.title("Fermes et app mobile", icon=":material/agriculture:", anchor=False)
    url = os.environ.get("BFTSIM_URL_MOBILE", "http://localhost:8000").rstrip("/")
    st.caption(f"L'app mobile des éleveurs est servie par l'API (`uvicorn bftsim3.api:app`), à "
               f"l'adresse `{url}` (variable `BFTSIM_URL_MOBILE`). L'éleveur se connecte avec "
               "Google : enregistrez son Gmail pour sa ferme. Les mesures saisies sur le téléphone arrivent dans "
               "Mesures et dans Calage.")
    gauche, droite = st.columns(2)
    with gauche.form("ferme", clear_on_submit=True, border=True):
        st.markdown("**Nouvelle ferme**")
        nom = st.text_input("Nom de la ferme")
        if st.form_submit_button("Créer", icon=":material/add:"):
            try:
                fid = ferme.creer_ferme(nom, par=email)
                _journaliser(email, "ferme créée", f"{nom} (n° {fid})")
                st.success(f"Ferme « {nom} » créée.", icon=":material/check:")
            except ValueError as exc:
                st.error(str(exc), icon=":material/error:")
    liste = ferme.fermes()
    with droite.form("gmail", clear_on_submit=True, border=True):
        st.markdown("**Gmail d'un éleveur**")
        fg = st.selectbox("Ferme", liste, format_func=lambda f: f["nom"], index=None,
                          placeholder="Choisir une ferme", key="gmail_ferme")
        adresse = st.text_input("Adresse Gmail", placeholder="prenom.nom@gmail.com")
        qui_g = st.text_input("Nom de la personne", key="gmail_nom")
        if st.form_submit_button("Enregistrer", icon=":material/person_add:", disabled=not liste):
            if fg is None:
                st.error("Choisissez une ferme.", icon=":material/error:")
            else:
                try:
                    comptes.enregistrer_gmail(int(fg["id"]), adresse, qui_g, par=email)
                    _journaliser(email, "Gmail enregistré", f"{fg['nom']} : {adresse.strip()}")
                    st.success(f"{adresse.strip()} peut maintenant se connecter à la ferme "
                               f"« {fg['nom']} » avec Google.", icon=":material/check:")
                except ValueError as exc:
                    st.error(str(exc), icon=":material/error:")
    ancien = st.expander("Ancienne méthode : code d'accès", icon=":material/key:")
    with ancien.form("acces", clear_on_submit=True, border=False):
        fch = st.selectbox("Ferme", liste, format_func=lambda f: f["nom"], index=None,
                           placeholder="Choisir une ferme")
        qui = st.text_input("Nom de la personne")
        if st.form_submit_button("Générer le code", icon=":material/key:", disabled=not liste):
            if fch is None:
                st.error("Choisissez une ferme.", icon=":material/error:")
            else:
                code = ferme.creer_acces(int(fch["id"]), qui, par=email)
                _journaliser(email, "code d'accès créé", f"{fch['nom']} : {qui}")
                st.session_state["_dernier_code"] = (fch["nom"], qui, code)
    if st.session_state.get("_dernier_code"):
        fn, qui, code = st.session_state["_dernier_code"]
        with st.container(border=True):
            st.markdown(f"**Code de {qui or 'l’éleveur'} ({fn})** — il ne sera plus affiché : "
                        "transmettez-le maintenant (en personne ou par message privé).")
            st.code(code, language=None)
            st.markdown("Lien qui ouvre l'app et enregistre le code :")
            st.code(f"{url}/#code={code}", language=None)
            if st.button("J'ai transmis le code", icon=":material/done:"):
                del st.session_state["_dernier_code"]
                st.rerun()
    if not liste:
        st.info("Aucune ferme pour l'instant.", icon=":material/agriculture:")
        return

    _calage_des_fermes(email, liste)

    st.subheader("Bassins suivis", anchor=False)
    bassins = ferme.tous_les_bassins()
    if not bassins:
        st.caption("Aucun bassin : l'éleveur le crée depuis l'app mobile.")
    lignes = []
    for b in bassins:
        ref = ferme.plan_reference(b["bassin"])
        res = None
        if ref and ref["statut"] == "pret":
            res = (ferme.contenu_plan(int(ref["id"]), avec_taches=False) or {}).get("resume")
        n_mes = len(terrain.tableau(b["bassin"]))
        lignes.append({"Ferme": b["ferme"], "Bassin": b["nom"], "Identifiant": b["bassin"],
                       "Mise en charge": b["fiche"]["mise_en_eau"],
                       "Jour": ferme.jour_du_cycle(b), "Durée": b["fiche"]["duree_j"],
                       "Plan": {"pret": "figé", "calcul": "en calcul", "echec": "échec"}.get(
                           ref["statut"], "") if ref else "aucun",
                       "Calage du plan": (f"{ref['fiche_calage']['nom']} "
                                          f"v{ref['fiche_calage']['version']}"
                                          if ref and ref.get("fiche_calage") else "non calé"),
                       "Poids final prévu (g)": res["poids_final_g"] if res else None,
                       "Marge prudente": (res.get("marges") or {}).get("prudent") if res else None,
                       "Marge prévue": res.get("marge") if res else None,
                       "Jours saisis": n_mes})
    if lignes:
        st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch")
        st.caption("Pour caler le modèle sur un bassin : page Calage, en choisissant son "
                   "identifiant.")
        echecs = [b for b, r in zip(bassins, lignes) if r["Plan"] in ("échec", "aucun")]
        if echecs:
            cible = st.selectbox("Relancer le plan d'un bassin", echecs,
                                 format_func=lambda b: f"{b['ferme']} · {b['nom']}")
            if st.button("Relancer le calcul du plan", icon=":material/refresh:"):
                _dialogue_prix_plan(email, cible)          # prix de la fiche vérifiés d'abord

    st.subheader("Codes d'accès", anchor=False)
    codes = ferme.acces()
    if codes:
        st.dataframe(pd.DataFrame(codes).drop(columns=["ferme_id"]), hide_index=True,
                     width="stretch", column_config={
                         "id": "N°", "ferme": "Ferme", "nom": "Personne", "actif": "Actif",
                         "cree_le": "Créé le", "cree_par": "Créé par",
                         "dernier_usage": "Dernier usage"})
        actifs = [c for c in codes if c["actif"]]
        with st.container(horizontal=True, vertical_alignment="bottom"):
            c = st.selectbox("Désactiver un code (téléphone perdu, départ…)", actifs, index=None,
                             format_func=lambda c: f"n° {c['id']} · {c['ferme']} · {c['nom']}",
                             placeholder="Choisir un code")
            if st.button("Désactiver", icon=":material/block:", disabled=c is None):
                ferme.desactiver_acces(int(c["id"]))
                _journaliser(email, "code d'accès désactivé", f"n° {c['id']}")
                st.rerun()

    st.subheader("Comptes Google", anchor=False)
    enregistres = comptes.gmails()
    if enregistres:
        st.markdown("**Gmail enregistrés**")
        st.dataframe(pd.DataFrame(enregistres), hide_index=True, width="stretch", column_config={
            "email": "Gmail", "ferme": "Ferme", "nom": "Personne", "ajoute_le": "Enregistré le",
            "etat": "État"})
        with st.container(horizontal=True, vertical_alignment="bottom"):
            r = st.selectbox("Retirer un Gmail (coupe aussi son compte)", enregistres, index=None,
                             format_func=lambda g: f"{g['ferme']} · {g['email']}",
                             placeholder="Choisir une adresse")
            if st.button("Retirer", icon=":material/block:", disabled=r is None):
                comptes.retirer_gmail(r["email"])
                _journaliser(email, "Gmail retiré", f"{r['ferme']} : {r['email']}")
                st.rerun()
    st.caption("Comptes déjà reliés, par leur Gmail ou par un code. Désactiver un code ne coupe "
               "pas le compte : le couper ici. Pour rendre l'accès, enregistrez de nouveau le Gmail.")
    lies = comptes.comptes()
    if not lies:
        st.caption("Aucun compte Google relié." if comptes.actif() else
                   "Connexion Google non réglée sur ce serveur (SUPABASE_URL et "
                   "SUPABASE_PUBLISHABLE_KEY).")
    else:
        st.dataframe(pd.DataFrame(lies).drop(columns=["user_id", "ferme_id"]), hide_index=True,
                     width="stretch", column_config={
                         "ferme": "Ferme", "email": "Adresse", "nom": "Personne",
                         "lie_le": "Relié le", "actif": "Actif"})
        actifs_g = [c for c in lies if c["actif"]]
        with st.container(horizontal=True, vertical_alignment="bottom"):
            g = st.selectbox("Couper un compte Google", actifs_g, index=None,
                             format_func=lambda c: f"{c['ferme']} · {c['email'] or c['nom']}",
                             placeholder="Choisir un compte")
            if st.button("Couper", icon=":material/block:", disabled=g is None):
                comptes.delier(g["user_id"])
                _journaliser(email, "compte Google coupé", g["email"] or g["user_id"])
                st.rerun()


def _maintenance_page() -> None:
    email, droits = _acces()
    if "administrer" not in droits:
        st.error("Page réservée aux administrateurs.", icon=":material/lock:")
        return
    st.title("Maintenance", icon=":material/build:", anchor=False)
    e = admin.etat()
    with st.container(horizontal=True):
        st.metric("Base", f"{e['taille_octets'] / 1e6:.2f} Mo", border=True)
        st.metric("Scénarios enregistrés", e["n_scenarios"], border=True)
        st.metric("Version du code", e["version_code"], border=True)
        st.metric("Empreinte du modèle", e["empreinte_modele"], border=True,
                  help="Change dès qu'un fichier du moteur change. Une fiche de calage "
                       "validée avec une autre empreinte doit être revalidée.")
    st.caption(f"Base : `{e['base']}` · Scénarios : `{e['scenarios']}` · SQLite {e['sqlite']}")
    if not _auth_configuree():
        st.warning("Mode local : aucune connexion n'est configurée. N'exposez pas ce serveur "
                   "sur un réseau dans cet état (voir MISE_EN_SERVICE.md).",
                   icon=":material/warning:")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Contenu de la base", anchor=False)
        st.dataframe(pd.DataFrame({"Table": list(e["tables"]),
                                   "Lignes": list(e["tables"].values())}),
                     hide_index=True, width="stretch")
    with c2:
        st.subheader("Calculs", anchor=False)
        trav = _travailleur()
        if trav is None:
            st.info("Pas de travailleur dans ce serveur (BFTSIM_TRAVAILLEUR=0) : un processus "
                    "`python -m bftsim3.jobs travailleur` doit tourner à part.",
                    icon=":material/info:")
        else:
            st.success(f"Travailleur actif · {os.environ.get('BFTSIM_PARALLELES', '1')} "
                       "calcul(s) à la fois.", icon=":material/check_circle:")
        if e["calculs"]:
            st.dataframe(pd.DataFrame({"Statut": [jobs.LIBELLE_STATUT.get(k, k)
                                                  for k in e["calculs"]],
                                       "Nombre": list(e["calculs"].values())}),
                         hide_index=True, width="stretch")
        else:
            st.caption("Aucun calcul enregistré.")

    st.subheader("Sauvegarde", anchor=False)
    st.caption("Archive zip : copie cohérente de la base (comptes, journal, mesures, calculs, "
               "fiches) et scénarios. Sur un serveur, programmez plutôt "
               "`python -m bftsim3.admin sauvegarder` chaque nuit. La restauration se fait en "
               "ligne de commande, application arrêtée.")
    dos = admin.dossier_sauvegardes()
    der = admin.derniere_sauvegarde(dos)
    if not dos.is_dir():
        st.warning(f"Dossier des sauvegardes de nuit introuvable (`{dos}`) : la sauvegarde "
                   "automatique n'est pas installée (MISE_EN_SERVICE.md, section 6).",
                   icon=":material/warning:")
    elif der is None:
        st.error(f"Aucune sauvegarde de nuit dans `{dos}`. Si la tâche de nuit est installée, "
                 "elle échoue : voir `/var/log/bftsim-sauvegarde.log` sur le serveur.",
                 icon=":material/error:")
    elif der["age_h"] > admin.ALERTE_SAUVEGARDE_H:
        st.error(f"Dernière sauvegarde de nuit il y a {der['age_h'] / 24:.1f} jours "
                 f"(`{der['fichier']}`) : la sauvegarde automatique ne fonctionne plus. Voir "
                 "`/var/log/bftsim-sauvegarde.log` sur le serveur.", icon=":material/error:")
    else:
        st.success(f"Dernière sauvegarde de nuit : il y a {der['age_h']:.0f} h "
                   f"(`{der['fichier']}`, {der['nombre']} archives gardées). Pensez à copier "
                   "ce dossier hors de la machine.", icon=":material/check_circle:")
    with st.container(horizontal=True, vertical_alignment="bottom"):
        if st.button("Préparer une sauvegarde", icon=":material/inventory_2:"):
            try:
                st.session_state["_maint_zip"] = (admin.archive_octets(),
                                                  f"{admin.PREFIXE}{admin._horodatage()}.zip")
                _journaliser(email, "sauvegarde téléchargée")
            except Exception as exc:
                st.error(f"Sauvegarde impossible : {exc}", icon=":material/error:")
        prete = st.session_state.get("_maint_zip")
        if prete:
            st.download_button(f"Télécharger {prete[1]}", prete[0], prete[1], "application/zip",
                               type="primary", icon=":material/download:", on_click="ignore")

    st.subheader("Entretien", anchor=False)
    a, b, c = st.columns(3)
    with a.container(border=True):
        st.markdown("**Contrôle d'intégrité**")
        if st.button("Vérifier la base", icon=":material/verified:"):
            res = admin.verifier()
            if res == ["ok"]:
                st.success("Base saine.", icon=":material/check:")
            else:
                st.error("Problème : " + " ; ".join(res[:5]), icon=":material/error:")
    with b.container(border=True):
        st.markdown("**Vieux calculs**")
        jours = st.number_input("Supprimer les calculs finis depuis plus de (jours)", 7, 3650,
                                90, step=7)
        if st.button("Supprimer", icon=":material/delete_sweep:"):
            n = admin.purger_calculs(int(jours))
            _journaliser(email, "calculs purgés", f"{n} de plus de {int(jours)} j")
            st.success(f"{n} calcul(s) supprimé(s).", icon=":material/check:")
    with c.container(border=True):
        st.markdown("**Place disque**")
        if st.button("Compacter la base", icon=":material/compress:"):
            avant, apres = admin.compacter()
            st.success(f"{avant / 1e6:.2f} Mo → {apres / 1e6:.2f} Mo", icon=":material/check:")


# --------------------------------------------------------------------------- test
def _selftest() -> int:
    """Chaîne complète hors Streamlit : run 2 j, curage MS, terrain, exports."""
    params = {
        "top": {
            "duration_d": 2.0, "n_fish": 500.0, "volume_m3": 20.0,
            "sludge_target_ms_gMS_m2": 0.2, "sludge_interval_d": 1.0,
        },
        "sections": {},
        "engine_opts": {"temp_amp_c": 1.0, "salt_no2_cible_ratio": 8.0, "po4_min_cible": 0.05},
        "eco_opts": {"fingerling_price": 0.05, "fixed_cost_per_d": 10.0},
    }
    data, cfgp = _simulate(params, DEFAULT_YAML)
    t = data["t"]
    assert len(t) >= 2, "run trop court"
    for name, arr in data["states"].items():
        assert len(arr) == len(t), f"série {name} désalignée"
    for key in ("tss", "uia", "h2s_free", "xsed_ms_m2", "o2sat", "co2free", "co2sat", "tn",
                "feed_kg", "fcr", "feed_rate", "w", "biomass"):
        assert len(data[key]) == len(t), f"série {key} désalignée"
    assert np.isfinite(data["tss"]).all(), "TSS non fini"
    assert max(data["drift"].values()) <= 1e-11, f"drift trop élevé : {data['drift']}"
    assert data["meta"]["drains"] >= 1, "curage MS non déclenché"
    assert data["inputs"]["drained_ms_kg"] > 0.0, "masse curée non comptabilisée"
    # B2/B14 : entretien réel exporté ; B9 : H2S libre exposé
    assert data["stats"].get("maint_real_kj_kg08_d", 0.0) > 0.0
    assert data["diag"] is not None and "max_h2s_free" in data["diag"]

    bil = _bilans(data, cfgp)
    assert abs(bil["Aliment distribué (kg)"] - data["stats"]["feed_nominal_kg"]) < 1e-9
    assert "Floc produit (kg MS, approx.)" in bil
    assert bil["Floc purgé (kg MS)"] >= 0.0
    assert audit_farm_observations(FarmCheckInput()) == []

    frame = data["frame"]
    spec = _line(frame, [("Poids", "w"), ("FCR", "fcr")], ylabel="g",
                 thresholds=((1.3, "cible"),), bands=((0.0, 1.0, "bande"),),
                 windows=((0.5, 1.0, "panne"),))
    assert len(spec["series"]) == 2 and "markArea" in spec["series"][0]
    assert spec["dataset"]["source"] is frame
    bars = _bars(pd.DataFrame({"a": ["x", "y"], "b": [1.0, 2.0]}), "a", "b")
    assert bars["series"][0]["type"] == "bar"
    assert bars["xAxis"]["axisLabel"]["interval"] == 0       # tous les noms écrits
    assert _spark(np.arange(400, dtype=float)) is not None

    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        full = dict(params, yaml="", top=dict(params["top"], outages=((1.0, 1.25, 0.0),),
                                              purge_tss_cible=420.0, exchange_no3_cible=120.0),
                    sections={"bio": {"k_La_20": 9.0}, "pilot": {"target_do": 5.5}})
        save_scenario("Bassin 2 été", full, Path(tmp))
        assert list_scenarios(Path(tmp)) == ["Bassin 2 été"]
        back = load_scenario("Bassin 2 été", Path(tmp))
        assert back == full, f"aller-retour du scénario non fidèle : {back} != {full}"
        cfg_back = _apply(ScenarioConfig(), back)
        assert cfg_back.purge_tss_cible == 420.0 and cfg_back.exchange_no3_cible == 120.0
        assert cfg_back.outages == ((1.0, 1.25, 0.0),) and cfg_back.bio.k_La_20 == 9.0
        assert "/" not in _slug("../../etc/passwd") and "\\" not in _slug("a\\b")

    # Défaut -> enregistré -> rechargé : mêmes curseurs, donc « non modifié »
    base0 = ScenarioConfig()
    ref0 = _build_params(_widget_defaults(base0, None), "", base0)
    with tempfile.TemporaryDirectory() as tmp:
        save_scenario("Essai", ref0, Path(tmp))
        back = load_scenario("Essai", Path(tmp))
        base1 = _apply(ScenarioConfig(), back)
        assert _build_params(_widget_defaults(base1, back), "", base1) == ref0
    assert _is_default_name("défaut") and _is_default_name(" Default ") and not _is_default_name("Essai")
    outs2 = ((1.0, 1.1, 0.0), (1.5, 1.6, 0.5))
    cfg_multi = replace(ScenarioConfig(), outages=outs2)
    p_multi = _build_params(_widget_defaults(cfg_multi, None), "", cfg_multi)
    assert p_multi["top"]["outages"] == outs2

    csv_b, json_b = _csv_bytes(data), _json_bytes(data, cfgp)
    yaml_b = yaml.safe_dump(cfgp, allow_unicode=True, sort_keys=False).encode()
    md_b = _md_bytes(data, cfgp).encode()
    assert all(len(b) > 200 for b in (csv_b, json_b, yaml_b, md_b)), "export vide"
    entetes = csv_b.decode("utf-8-sig").splitlines()[0].split(";")
    assert {"MES (g MS/m³)", "Boue au fond (g MS/m²)", "H2S libre (mg S/L)"} <= set(entetes), \
        "colonnes du CSV"
    print(f"selftest OK : {len(t)} points, {len(frame.columns)} colonnes, "
          f"drains={data['meta']['drains']}, elapsed={data['meta']['elapsed_s']:.3f}s, "
          f"CSV {len(csv_b) / 1024:.1f} Ko")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(_selftest())
    main()

