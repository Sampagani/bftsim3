"""Calage du modèle sur des mesures de terrain, et expériences jumelles pour le tester.

Principe :

* les **actions notées** au bassin sont **rejouées** telles quelles par le moteur : aliment
  distribué et température du jour (un jour non noté reprend la valeur du modèle), puis carbone,
  bicarbonate, purge, renouvellement d'eau, sel, phosphore et poissons morts. Pour ceux-là, dès
  qu'un seul jour est noté, le modèle ne décide plus rien pour tout le cycle et un jour non noté
  compte comme « rien fait » (ou aucun mort) ;
* les **mesures** (pesées, TAN, NO2, NO3, MES…) servent de cible ;
* on cale **par blocs**, peu de paramètres à la fois (croissance, puis nitrification, puis
  solides), avec :func:`bftsim3.calib.calibrate_v2`.

Une **expérience jumelle** fabrique de fausses mesures réalistes à partir de paramètres
« vrais » choisis (simulation + protocole de prélèvement + bruit d'appareil). Caler ces mesures
en partant des valeurs par défaut dit si l'outil retrouve les paramètres cachés, et avec quel
protocole. Elle teste l'outil, pas la justesse du modèle.

Les données d'un calage sont copiées dans la demande de calcul : un calage reste rejouable
même si les mesures du bassin changent ensuite.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np

from bftsim3 import etudes, terrain
from bftsim3.calib import calibrate_v2, co2_mg_l, evaluate_observations
from bftsim3.chemistry import alk_titree
from bftsim3.states import S, tss_gMS_m3

Rapport = etudes.Rapport

# --------------------------------------------------------------------------- blocs
# Ordre conseillé : la croissance d'abord (elle fixe la biomasse, donc les rejets d'azote),
# puis la nitrification, puis les solides.
BLOCS: dict[str, dict[str, Any]] = {
    "croissance": {
        "libelle": "Croissance (pesées)",
        # a_ED n'est pas calé : les expériences jumelles montrent qu'il se compense avec le
        # plafond du floc et n'est pas identifiable sur des pesées seules (écart de 27 à 32 %
        # de sa plage, même avec une pesée par semaine). Il reste réglable à la main.
        "params": ("fish.f_floc_diet_max",),
        "obs": ("w_mean_g",),
        "conseil": "Il faut l'aliment distribué jour par jour : une erreur de 10 % sur "
                   "l'aliment noté fausse le plafond calé de 40 % de sa plage. L'énergie digestible "
                   "de l'aliment n'est pas calée (impossible à séparer avec des pesées seules).",
    },
    "nitrification": {
        "libelle": "Nitrification (TAN, NO2, NO3)",
        "params": ("bio.mu_max_AOB", "bio.mu_max_NOB"),
        "obs": ("tan", "no2", "no3"),
        "conseil": "Au moins 3 analyses de TAN et de NO2 par semaine.",
    },
    "solides": {
        "libelle": "Solides (MES)",
        "params": ("bio.k_H_XF",),
        "obs": ("tss",),
        "conseil": "Une MES pesée (filtration, 105 °C) par semaine ; le cône Imhoff ne suffit pas.",
    },
}
# Ce que chaque paramètre calé veut dire, en mots simples (affiché dans la page Calage).
PARAM_SENS = {
    "fish.f_floc_diet_max": "part maximale du repas que le poisson peut tirer du floc "
                            "(0,18 = jusqu'à 18 % de la ration complète)",
    "bio.mu_max_AOB": "vitesse des bactéries qui transforment l'ammoniac (TAN) en nitrite (NO2)",
    "bio.mu_max_NOB": "vitesse des bactéries qui transforment le nitrite (NO2) en nitrate (NO3)",
    "bio.k_H_XF": "vitesse à laquelle les matières lentes (fibres, boues) sont décomposées : "
                  "plus elle est basse, plus les MES s'accumulent",
}
OBS_LIBELLES = {"w_mean_g": "Poids moyen (g)", "tan": "TAN (mg N/L)", "no2": "NO2 (mg N/L)",
                "no3": "NO3 (mg N/L)", "tss": "MES (mg/L)", "o2": "O2 (mg/L)", "ph": "pH",
                "alk": "Alcalinité (eq/m³)", "po4": "PO4 (mg P/L)",
                "sal": "Salinité (mg/L)", "co2": "CO2 (mg/L)",
                "n_fish": "Poissons vivants", "biomasse_kg": "Biomasse (kg)"}
# Conversion Imhoff → MES propre au bassin : au moins IMHOFF_PAIRES_MIN jours où les deux sont
# mesurés, et des rapports MES / Imhoff assez réguliers (coefficient de variation maximal).
IMHOFF_PAIRES_MIN = 3
IMHOFF_CV_MAX = 0.35


def conversion_imhoff(df) -> dict[str, Any]:
    """Rapport MES / Imhoff du bassin, estimé sur les jours où les deux sont mesurés.

    Le rapport dépend du floc (densité, âge) : il n'est utilisé que s'il est régulier."""
    if "imhoff" not in df.columns or "tss" not in df.columns:
        return {"utilisable": False, "paires": 0, "raison": "pas de couple MES + Imhoff"}
    paires = df[(df["imhoff"] > 0) & df["tss"].notna()]
    n = len(paires)
    if n < IMHOFF_PAIRES_MIN:
        return {"utilisable": False, "paires": n,
                "raison": f"{n} jour(s) avec MES et Imhoff le même jour, il en faut "
                          f"{IMHOFF_PAIRES_MIN}"}
    r = (paires["tss"] / paires["imhoff"]).astype(float)
    cv = float(r.std(ddof=1) / r.mean()) if r.mean() > 0 else float("inf")
    out = {"paires": n, "rapport": float(r.median()), "cv": cv}
    if not cv <= IMHOFF_CV_MAX:
        return {**out, "utilisable": False,
                "raison": f"rapport MES / Imhoff trop variable ({cv:.0%} > {IMHOFF_CV_MAX:.0%})"}
    return {**out, "utilisable": True, "raison": ""}


def bornes(cle: str) -> tuple[float, float]:
    """Plage de calage d'un paramètre ``groupe.nom`` : celle du catalogue."""
    for c in etudes.candidats():
        if c["cle"] == cle:
            return float(c["bas"]), float(c["haut"])
    raise ValueError(f"pas de plage connue pour {cle}")


# --------------------------------------------------------------------------- données
def donnees_bassin(bassin: str, path: Path | None = None) -> dict[str, Any]:
    """Tout ce qu'il faut pour caler sur un bassin : réglages, actions jour par jour, mesures.

    Les listes ``aliment_kg_j`` et ``temp_c`` ont une valeur par jour depuis la mise en eau
    (NaN = jour non noté : le modèle reprend alors sa propre ration ou sa température)."""
    info = {b["bassin"]: b for b in terrain.bassins(path)}.get(bassin)
    if not info or not info.get("mise_en_eau"):
        raise ValueError(f"date de mise en eau inconnue pour « {bassin} »")
    debut = date.fromisoformat(str(info["mise_en_eau"]))
    df = terrain.tableau(bassin, path)
    if df.empty:
        raise ValueError(f"aucune mesure pour « {bassin} »")
    df = df.assign(j=[(j - debut).days for j in df["jour"]])
    df = df[df["j"] >= 0]
    duree = int(df["j"].max()) + 1
    aliment = [float("nan")] * duree
    temp = [float("nan")] * duree
    for _, r in df.iterrows():
        if "aliment" in df.columns and r.get("aliment") == r.get("aliment"):
            aliment[int(r["j"])] = float(r["aliment"])
        if "temp" in df.columns and r.get("temp") == r.get("temp"):
            temp[int(r["j"])] = float(r["temp"])
    actions: dict[str, list[float]] = {}
    for cle in terrain.REJEU_ACTIONS:
        if cle in df.columns and df[cle].notna().any():
            serie = [0.0] * duree                         # jour non noté = rien fait
            for _, r in df[df[cle].notna()].iterrows():
                serie[int(r["j"])] = float(r[cle])
            actions[cle] = serie
    obs = [{k: v for k, v in o.items() if k != "temp"}       # la température est rejouée
           for o in terrain.observations_calage(bassin, path)]
    obs = [o for o in obs if len(o) > 1 and o["t_d"] < duree]
    imhoff = conversion_imhoff(df)
    imhoff["jours_convertis"] = 0
    if imhoff["utilisable"]:                      # jours avec Imhoff seul : MES estimée
        par_jour = {int(o["t_d"]): o for o in obs}
        for _, r in df[(df["imhoff"] > 0) & df["tss"].isna()].iterrows():
            j = int(r["j"])
            if j >= duree:
                continue
            o = par_jour.setdefault(j, {"t_d": float(j)})
            o["tss"] = float(r["imhoff"]) * imhoff["rapport"]
            imhoff["jours_convertis"] += 1
        obs = sorted(par_jour.values(), key=lambda o: o["t_d"])
    w0 = next((o["w_mean_g"] for o in obs if o["t_d"] == 0 and "w_mean_g" in o), None)
    return {
        "bassin": bassin, "mise_en_eau": debut.isoformat(), "duree_d": max(duree, 2),
        "volume_m3": info.get("volume_m3"), "w0_g": w0,
        "n_poissons": _poissons_vivants(bassin, info.get("n_poissons"), path),
        "aliment_kg_j": aliment, "temp_c": temp, "observations": obs,
        "jours_aliment": sum(1 for a in aliment if a == a),
        "actions": actions,
        "imhoff": imhoff,
    }


def _poissons_vivants(bassin: str, n: Any, path: Path | None = None) -> float | None:
    """Poissons mis en eau, moins les pertes à la mise en charge de la fiche (comme le plan)."""
    from bftsim3 import ferme
    if not n:
        return None
    b = ferme.bassin_de_ferme(bassin, None, path)
    perte = float(((b or {}).get("fiche") or {}).get("pertes_depart_pct") or 0.0) / 100.0
    return float(round(float(n) * (1.0 - perte))) if perte > 0.0 else float(n)


# R10 : seuils à partir desquels un recalage vaut la peine (un calage sur trop peu de points
# ajuste le bruit). Pesées hors mise en eau, mesures d'azote (TAN ou NO2), durée couverte, part
# des jours où l'aliment est noté (sans lui, le rejeu reprend la ration du modèle).
SEUILS_RECALAGE = {"pesees": 3, "azote": 6, "jours": 21, "part_aliment": 0.7}


def proposition(donnees: Mapping[str, Any] | None) -> dict[str, Any]:
    """R10 : assez de mesures réelles pour proposer un recalage ? Critères chiffrés, texte simple."""
    obs = list((donnees or {}).get("observations") or [])
    duree = int((donnees or {}).get("duree_d") or 0)
    aliment = int((donnees or {}).get("jours_aliment") or 0)
    s = SEUILS_RECALAGE
    jours = int(max((o["t_d"] for o in obs), default=0))
    criteres = [
        {"cle": "pesees", "libelle": "Pesées", "a": sum(1 for o in obs if "w_mean_g" in o and o["t_d"] > 0),
         "faut": s["pesees"]},
        {"cle": "azote", "libelle": "Mesures TAN ou nitrite", "a": sum(1 for o in obs if "tan" in o or "no2" in o),
         "faut": s["azote"]},
        {"cle": "jours", "libelle": "Jours suivis", "a": jours, "faut": s["jours"]},
        {"cle": "aliment", "libelle": "Jours avec l'aliment noté", "a": aliment,
         "faut": math.ceil(s["part_aliment"] * max(duree, 1))},
    ]
    pret = bool(donnees) and all(c["a"] >= c["faut"] for c in criteres)
    manque = [f"{c['libelle'].lower()} : {c['a']} sur {c['faut']}" for c in criteres if c["a"] < c["faut"]]
    texte = ("Assez de mesures pour caler le modèle sur ce bassin : le plan suivra mieux votre ferme."
             if pret else "Pas encore assez de mesures pour caler le modèle (" + " ; ".join(manque) + ").")
    return {"pret": pret, "criteres": criteres, "texte": texte}


def empreinte(donnees: Mapping[str, Any]) -> str:
    """Empreinte courte des données (traçabilité d'un jeu de calage)."""
    brut = json.dumps(donnees, sort_keys=True, default=str, allow_nan=True)
    return hashlib.sha256(brut.encode()).hexdigest()[:12]


def preparer(params: Mapping[str, Any], donnees: Mapping[str, Any]) -> dict[str, Any]:
    """Paramètres du tableau de bord réglés sur le bassin, avec le rejeu des actions."""
    racine = {"racine.duration_d": float(donnees["duree_d"])}
    for cle, nom in (("volume_m3", "volume_m3"), ("n_poissons", "n_fish"), ("w0_g", "w0_g")):
        if donnees.get(cle):
            racine[f"racine.{nom}"] = float(donnees[cle])
    p = etudes.appliquer(params, racine)
    eng = dict(p.get("engine_opts") or {})
    eng["ration_imposee_kg_j"] = [float(a) for a in donnees["aliment_kg_j"]]
    eng["temp_imposee_c"] = [float(t) for t in donnees["temp_c"]]
    for cle, serie in (donnees.get("actions") or {}).items():   # absent des anciens calages
        eng[terrain.REJEU_ACTIONS[cle]] = [float(v) for v in serie]
    p["engine_opts"] = eng
    return p


def _lancer(params: Mapping[str, Any]):
    from bftsim3.economics import run_from_config
    d = etudes._dash()
    cfg = d._apply(d._base_config(params["yaml"]), dict(params))
    res = run_from_config(cfg, **dict(params.get("engine_opts") or {}))
    if res.nan_count:
        raise RuntimeError("simulation interrompue (valeurs non finies)")
    return res, cfg


def _eval_kwargs(cfg) -> dict[str, Any]:
    return {"conv_vss": cfg.bio.conv_COD_VSS, "conv_ms": cfg.bio.conv_COD_MS,
            "xmin_on": cfg.bio.xmin_on}


def _filtrer(obs: Sequence[Mapping[str, float]], cles: Sequence[str]) -> list[dict[str, float]]:
    out = []
    for o in obs:
        r = {k: float(v) for k, v in o.items() if k in cles}
        if r:
            out.append({"t_d": float(o["t_d"]), **r})
    return out


def _rmse(res, cfg, obs: Sequence[Mapping[str, float]]) -> dict[str, float]:
    if not obs:
        return {}
    _, rmse = evaluate_observations(res, list(obs), **_eval_kwargs(cfg))
    return rmse


def _serie_jour(res, cfg, cle: str, jours: Sequence[float]) -> list[float]:
    """Valeur du modèle à chaque jour demandé (même heure que les mesures : jour entier)."""
    ppd = max(1, int(round(1.0 / float(res.t[1] - res.t[0]))))
    out = []
    for j in jours:
        i = min(len(res.t) - 1, int(round(j * ppd)))
        if cle == "w_mean_g":
            out.append(float(res.w_mean_ts[i]) if res.w_mean_ts is not None else float("nan"))
        elif cle == "ph":
            out.append(float(res.ph[i]))
        elif cle == "tss":
            out.append(float(tss_gMS_m3(res.y[i], cfg.bio.conv_COD_VSS, cfg.bio.conv_COD_MS,
                                        cfg.bio.xmin_on)))
        elif cle == "alk":
            out.append(float(alk_titree(res.y[i, int(S.ALK)], res.y[i, int(S.PO4)])))
        else:
            if cle in ("n_fish", "biomasse_kg"):
                n = float(res.n_ts[i]) if res.n_ts is not None else float("nan")
                w = float(res.w_mean_ts[i]) if res.w_mean_ts is not None else float("nan")
                out.append(n if cle == "n_fish" else n * w / 1000.0)
                continue
            if cle == "co2":
                out.append(float(co2_mg_l(res.y[i])))
                continue
            st = {"o2": S.O2, "tan": S.TAN, "no2": S.NO2, "no3": S.NO3, "po4": S.PO4,
                  "temp": S.TEMP, "sal": S.SAL}[cle]
            out.append(float(res.y[i, int(st)]))
    return out


def _courbes(res, cfg, obs: Sequence[Mapping[str, float]], duree: float) -> dict[str, Any]:
    jours = [float(j) for j in range(int(duree))]
    cles = sorted({k for o in obs for k in o if k != "t_d"})
    return {"jours": jours, **{k: _serie_jour(res, cfg, k, jours) for k in cles}}


# --------------------------------------------------------------------------- calage
def caler(job: Mapping[str, Any], rapport: Rapport) -> dict[str, Any]:
    """Calage par blocs, en arrière-plan.

    ``job`` : ``{"params", "donnees" (voir donnees_bassin), "blocs": [nom, ...],
    "max_eval": int, "vrais"?: {cle: valeur} (expérience jumelle)}``."""
    donnees = job["donnees"]
    obs = list(donnees["observations"])
    if not obs:
        raise ValueError("aucune mesure utilisable pour le calage")
    blocs = [b for b in job.get("blocs") or list(BLOCS) if b in BLOCS]
    max_eval = int(job.get("max_eval") or 40)
    p = preparer(job["params"], donnees)
    total = 2 + max_eval * len(blocs) + 2 * len(blocs)
    fait = [0]

    def avance(msg: str) -> None:
        fait[0] += 1
        rapport(min(0.99, fait[0] / total), msg)

    rapport(0.0, "Simulation avec les valeurs de départ")
    res0, cfg0 = _lancer(p)
    rmse_avant = _rmse(res0, cfg0, obs)
    courbes_avant = _courbes(res0, cfg0, obs, donnees["duree_d"])
    etapes = []
    for nom in blocs:
        b = BLOCS[nom]
        obs_b = _filtrer(obs, b["obs"])
        if not obs_b:
            etapes.append({"bloc": nom, "ignore": True,
                           "raison": "aucune mesure de " + ", ".join(b["obs"])})
            continue
        cles = list(b["params"])
        lo = np.array([bornes(c)[0] for c in cles])
        hi = np.array([bornes(c)[1] for c in cles])
        x0 = np.clip([etudes.valeur_base(p, c) for c in cles], lo, hi)

        def runner(vec: np.ndarray, _cles=cles, _nom=nom, _p=p):
            avance(f"{BLOCS[_nom]['libelle']} : "
                   + ", ".join(f"{c.split('.')[1]} = {v:.3g}" for c, v in zip(_cles, vec)))
            return _lancer(etudes.appliquer(_p, dict(zip(_cles, map(float, vec)))))[0]

        out = calibrate_v2(runner, obs_b, x0, lo, hi, max_eval=max_eval,
                           eval_kwargs=_eval_kwargs(cfg0))
        x_fit = [float(v) for v in out["x_fit"]]
        p = etudes.appliquer(p, dict(zip(cles, x_fit)))
        largeur = hi - lo
        etapes.append({
            "bloc": nom, "ignore": False, "n_eval": int(out["n_eval"]),
            "n_obs": sum(len(o) - 1 for o in obs_b),
            "rmse_avant": out.get("rmse_x0") or {}, "rmse_apres": out.get("rmse_fit") or {},
            "params": [{"cle": c, "avant": float(a), "apres": v, "bas": float(l), "haut": float(h),
                        "a_la_borne": bool(min(v - l, h - v) < 0.02 * w)}
                       for c, a, v, l, h, w in zip(cles, x0, x_fit, lo, hi, largeur)],
        })
    rapport(min(0.99, (total - 1) / total), "Simulation avec les valeurs calées")
    res1, cfg1 = _lancer(p)
    valeurs = {q["cle"]: q["apres"] for e in etapes if not e["ignore"] for q in e["params"]}
    resultat = {
        "bassin": donnees.get("bassin"), "empreinte": empreinte(donnees),
        "duree_d": donnees["duree_d"], "n_mesures": sum(len(o) - 1 for o in obs),
        "jours_aliment": donnees.get("jours_aliment", 0),
        "actions_rejouees": sorted(donnees.get("actions") or {}),
        "etapes": etapes, "valeurs": valeurs,
        "rmse_avant": rmse_avant, "rmse_apres": _rmse(res1, cfg1, obs),
        "observations": obs, "courbes_avant": courbes_avant,
        "courbes_apres": _courbes(res1, cfg1, obs, donnees["duree_d"]),
    }
    if job.get("vrais"):
        resultat["vrais"] = dict(job["vrais"])
        resultat["retrouves"] = retrouves(valeurs, job["vrais"])
    rapport(1.0, "Terminé")
    return resultat


def retrouves(valeurs: Mapping[str, float], vrais: Mapping[str, float],
              tolerance: float = 0.10) -> list[dict[str, Any]]:
    """Expérience jumelle : écart entre valeurs calées et valeurs cachées, en % de la plage."""
    out = []
    for cle, vrai in vrais.items():
        if cle not in valeurs:
            continue
        lo, hi = bornes(cle)
        ecart = (valeurs[cle] - vrai) / (hi - lo)
        out.append({"cle": cle, "vrai": float(vrai), "cale": float(valeurs[cle]),
                    "ecart_plage": float(ecart), "retrouve": abs(ecart) <= tolerance})
    return out


# --------------------------------------------------------------------------- jumeau
# Jours de la semaine (0 = jour de mise en eau) où chaque mesure est prise.
PROTOCOLES: dict[str, dict[str, Any]] = {
    "allege": {"libelle": "Allégé", "pesee_j": 28, "tan": (0,), "no3": (0,), "tss": (0,),
               "alk": (0,)},
    "standard": {"libelle": "Standard (conseillé)", "pesee_j": 14, "tan": (0, 2, 4),
                 "no3": (0,), "tss": (0,), "alk": (0, 3)},
    "intensif": {"libelle": "Intensif", "pesee_j": 7, "tan": (0, 1, 2, 3, 4, 5, 6),
                 "no3": (0, 3), "tss": (0, 3), "alk": (0, 2, 4)},
}
# Bruit d'appareil : écart-type = absolu + relatif × valeur.
BRUIT: dict[str, tuple[float, float]] = {
    "temp": (0.2, 0.0), "o2": (0.2, 0.0), "ph": (0.05, 0.0), "tan": (0.05, 0.05),
    "no2": (0.02, 0.05), "no3": (1.0, 0.08), "po4": (0.05, 0.08), "alk": (5.0, 0.03),
    "tss": (0.0, 0.10), "poids_moyen": (0.0, 0.04),
}


def jumeau(params: Mapping[str, Any], vrais: Mapping[str, float], *, duree_d: int = 84,
           protocole: str = "standard", graine: int = 0, erreur_aliment: float = 0.0,
           bruit: bool = True) -> dict[str, Any]:
    """Fausses mesures réalistes tirées d'une simulation aux paramètres ``vrais``.

    Renvoie ``{"lignes": [{"j", cle: valeur...}], "reglages", "vrais"}`` au format de la saisie
    terrain (unités du terrain). ``erreur_aliment`` biaise l'aliment noté (0,1 = +10 %)."""
    if protocole not in PROTOCOLES:
        raise ValueError(f"protocole inconnu : {protocole}")
    pr = PROTOCOLES[protocole]
    p = etudes.appliquer(params, {"racine.duration_d": float(duree_d), **vrais})
    res, cfg = _lancer(p)
    rng = np.random.default_rng(graine)
    ppd = max(1, int(round(1.0 / float(res.t[1] - res.t[0]))))

    def bruite(cle: str, v: float) -> float:
        if not bruit:
            return v
        a, r = BRUIT[cle]
        return max(0.0, v + rng.normal(0.0, a + r * abs(v)))

    ration = np.asarray(res.ration_ts, dtype=float) / 1000.0
    lignes = []
    for j in range(int(duree_d)):
        i = j * ppd
        jour = j % 7
        ligne: dict[str, float] = {"j": j}
        ligne["aliment"] = round(float(ration[min(len(ration) - 1, i + ppd)] - ration[i])
                                 * (1.0 + erreur_aliment)
                                 * (1.0 + (rng.normal(0, 0.02) if bruit else 0.0)), 1)
        ligne["temp"] = round(bruite("temp", float(res.y[i, int(S.TEMP)])), 1)
        ligne["o2"] = round(bruite("o2", float(res.y[i, int(S.O2)])), 1)
        ligne["ph"] = round(bruite("ph", float(res.ph[i])), 2)
        if jour in pr["tan"]:
            ligne["tan"] = round(bruite("tan", float(res.y[i, int(S.TAN)])), 2)
            ligne["no2"] = round(bruite("no2", float(res.y[i, int(S.NO2)])), 2)
        if jour in pr["no3"]:
            ligne["no3"] = round(bruite("no3", float(res.y[i, int(S.NO3)])), 0)
            ligne["po4"] = round(bruite("po4", float(res.y[i, int(S.PO4)])), 2)
        if jour in pr["alk"]:
            alk = 50.04 * alk_titree(float(res.y[i, int(S.ALK)]), float(res.y[i, int(S.PO4)]))
            ligne["alk"] = round(bruite("alk", alk), 0)
        if jour in pr["tss"]:
            tss = tss_gMS_m3(res.y[i], cfg.bio.conv_COD_VSS, cfg.bio.conv_COD_MS, cfg.bio.xmin_on)
            ligne["tss"] = round(bruite("tss", float(tss)), -1)
        if j % int(pr["pesee_j"]) == 0:
            ligne["poids_moyen"] = round(bruite("poids_moyen", float(res.w_mean_ts[i])), 1)
            ligne["n_peses"] = 40.0
        lignes.append(ligne)
    return {"lignes": lignes, "vrais": dict(vrais),
            "reglages": {"volume_m3": float(cfg.volume_m3), "n_poissons": float(cfg.n_fish),
                         "duree_d": int(duree_d), "protocole": protocole, "graine": graine,
                         "erreur_aliment": erreur_aliment}}


def enregistrer_jumeau(nom: str, jum: Mapping[str, Any], *, par: str,
                       debut: date | None = None, path: Path | None = None) -> str:
    """Écrit une expérience jumelle dans les mesures, sous un bassin « JUMEAU-… »."""
    bassin = nom if nom.upper().startswith("JUMEAU") else f"JUMEAU-{nom}"
    debut = debut or date(2027, 1, 4)
    for jj in [r["bassin"] for r in terrain.bassins(path)]:
        if jj == bassin:
            for _, r in terrain.tableau(bassin, path).iterrows():
                terrain.supprimer_jour(bassin, r["jour"], path)
    terrain.regler_bassin(bassin, mise_en_eau=debut, volume_m3=jum["reglages"]["volume_m3"],
                          n_poissons=jum["reglages"]["n_poissons"], path=path)
    vrais = ", ".join(f"{k} = {v:g}" for k, v in jum["vrais"].items())
    for ligne in jum["lignes"]:
        vals = {k: float(v) for k, v in ligne.items() if k != "j" and v == v}
        terrain.enregistrer(bassin, debut + timedelta(days=int(ligne["j"])), vals, par=par,
                            source="jumeau",
                            remarque=(f"Expérience jumelle — valeurs cachées : {vrais}"
                                      if ligne["j"] == 0 else ""), path=path)
    return bassin


def est_jumeau(bassin: str) -> bool:
    return bassin.upper().startswith("JUMEAU")


def borne_relative(cle: str, valeur: float) -> float:
    """Position d'une valeur dans sa plage (0 = bas, 1 = haut)."""
    lo, hi = bornes(cle)
    return (valeur - lo) / (hi - lo) if hi > lo else math.nan
