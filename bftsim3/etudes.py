"""Études longues lancées en arrière-plan : sensibilité et optimisation de la conduite.

Chaque étude part de paramètres au format du tableau de bord (``{"yaml", "top", "sections",
"engine_opts", "eco_opts"}``), appelle ``rapport(fraction, message)`` pour signaler sa progression
et renvoie un résultat sérialisable en JSON (stocké par :mod:`bftsim3.jobs`).
"""

from __future__ import annotations

import copy
import math
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from bftsim3 import aliments
from bftsim3 import catalogue as cat
from bftsim3 import comparaison as cmp

Rapport = Callable[[float, str], None]

# Paramètres qui vont par deux : les changer seuls créerait un réglage incohérent.
_RATION = ("sections.pilot.feed_frac_base", "sections.fish.feed_frac")
_O2 = ("sections.pilot.target_do", "sections.bio.DO_cible")
_TSS = ("top.purge_tss_cible", "sections.pilot.tss_cible")
COUPLAGES: dict[str, tuple[str, ...]] = {
    "pilot.feed_frac_base": _RATION, "fish.feed_frac": _RATION,
    "pilot.target_do": _O2, "bio.DO_cible": _O2,
    "racine.purge_tss_cible": _TSS, "pilot.tss_cible": _TSS,
}
# Réglages de l'aliment du modèle à reporter sur les aliments du programme par tranche, qui
# n'ont pas cette information sur leur étiquette (sinon l'étude trouverait un effet nul).
_ALIMENT = {"fish.ADC_P_pellet": "ADC_P", "fish.ADC_DM_feed": "ADC_DM",
            "fish.ADC_Fat_pellet": "ADC_Fat", "fish.ADC_Carb_pellet": "ADC_Carb",
            "fish.f_C_feed": "f_C"}
# Ceux que l'étiquette donne : sans effet quand chaque tranche a son propre aliment.
_ETIQUETTE = frozenset({"fish.DE_pellet_sp", "fish.P_feed", "fish.f_ash_feed", "fish.fat_pellet",
                        "fish.carb_pellet", "fish.fiber_pellet", "fish.moisture_pellet"})
GROUPES_ETUDIABLES = ("racine", "bio", "env", "fish", "pilot", "eco")
_RACINE_EXCLUS = {"duration_d", "dt_max_min", "record_min"}   # réglages de calcul, pas du bassin


def _dash():
    # Import tardif : le tableau de bord importe ce module.
    from bftsim3 import dashboard_advanced
    return dashboard_advanced


# --------------------------------------------------------------------------- paramètres
def candidats() -> list[dict[str, Any]]:
    """Paramètres numériques qu'une étude de sensibilité peut faire varier, avec leur plage."""
    out = []
    for r in cat.parametres():
        if r["type"] != "nombre" or r["groupe"] not in GROUPES_ETUDIABLES:
            continue
        if r["groupe"] == "racine" and r["parametre"] in _RACINE_EXCLUS:
            continue
        try:
            lo, hi = float(r["plage_min"]), float(r["plage_max"])
        except (TypeError, ValueError):
            continue
        if not (math.isfinite(lo) and math.isfinite(hi)) or lo >= hi:
            continue
        cle = f"{r['groupe']}.{r['parametre']}"
        out.append({"cle": cle, "section": r["section"], "bas": lo, "haut": hi,
                    "source": r["source_plage"], "description": r["description"]})
    return out


def chemins(cle: str, params: Mapping[str, Any]) -> tuple[str, ...]:
    """Emplacements à modifier dans les paramètres du tableau de bord pour ``groupe.nom``."""
    if cle in COUPLAGES:
        return COUPLAGES[cle]
    groupe, nom = cle.split(".", 1)
    if groupe == "racine":
        if nom in (params.get("engine_opts") or {}):
            return (f"engine_opts.{nom}",)
        return (f"top.{nom}",)
    return (f"sections.{groupe}.{nom}",)


def appliquer(params: Mapping[str, Any], changements: Mapping[str, float]) -> dict[str, Any]:
    """Copie des paramètres avec ``{groupe.nom: valeur}`` appliqués (couplages compris)."""
    p = copy.deepcopy(dict(params))
    for cle, valeur in changements.items():
        for chemin in chemins(cle, p):
            noeud = p
            *parents, feuille = chemin.split(".")
            for k in parents:
                noeud = noeud.setdefault(k, {})
            noeud[feuille] = float(valeur)
        if cle in _ALIMENT:
            for a in ((p.get("aliments") or {}).get("catalogue") or {}).values():
                a[_ALIMENT[cle]] = float(valeur)
    return p


def sans_effet(params: Mapping[str, Any]) -> frozenset[str]:
    """Paramètres étudiables que ce scénario n'utilise pas, à cause de son programme d'aliments."""
    prog = (params.get("aliments") or {}).get("programme") or []
    if not prog or any(t["aliment"] == aliments.DEFAUT for t in prog):
        return frozenset()
    return _ETIQUETTE


def valeur_base(params: Mapping[str, Any], cle: str) -> float:
    """Valeur actuelle de ``groupe.nom`` dans le scénario décrit par ``params``."""
    d = _dash()
    cfg = d._apply(d._base_config(params["yaml"]), dict(params))
    groupe, nom = cle.split(".", 1)
    if groupe == "racine":
        eng = params.get("engine_opts") or {}
        v = eng[nom] if nom in eng else getattr(cfg, nom)
    else:
        v = getattr(getattr(cfg, groupe), nom)
    return float("nan") if v is None else float(v)


def _simuler(params: Mapping[str, Any]) -> tuple[dict[str, float], float]:
    d = _dash()
    data, cfgp = d._simulate(dict(params), params["yaml"])
    if data["meta"]["nan"]:
        raise RuntimeError("simulation interrompue (valeurs non finies)")
    return cmp.indicateurs(data, cfgp), float(data["meta"]["elapsed_s"])


# --------------------------------------------------------------------------- sensibilité
def sensibilite(job: Mapping[str, Any], rapport: Rapport) -> dict[str, Any]:
    """Un paramètre à la fois, au bas puis au haut de sa plage, tous les autres au scénario.

    ``job`` : ``{"params": ..., "variables": [{"cle", "bas", "haut"}, ...]}``."""
    params = job["params"]
    variables = list(job["variables"])
    if not variables:
        raise ValueError("aucune variable à étudier")
    n_runs = 1 + 2 * len(variables)
    rapport(0.0, "Scénario de référence")
    base, _ = _simuler(params)
    lignes = []
    for i, v in enumerate(variables):
        res = {"cle": v["cle"], "bas": float(v["bas"]), "haut": float(v["haut"]),
               "defaut": valeur_base(params, v["cle"])}
        for j, borne in enumerate(("bas", "haut")):
            fait = 1 + 2 * i + j
            rapport(fait / n_runs, f"{v['cle']} = {res[borne]:g} ({fait + 1}/{n_runs})")
            try:
                res[f"ind_{borne}"], _ = _simuler(appliquer(params, {v["cle"]: res[borne]}))
            except Exception as exc:          # un réglage extrême peut faire échouer le run
                res[f"ind_{borne}"] = None
                res[f"erreur_{borne}"] = f"{type(exc).__name__}: {exc}"
        lignes.append(res)
    rapport(1.0, "Terminé")
    return {"base": base, "variables": lignes,
            "duree_j": float(params["top"]["duration_d"])}


def tornade(resultat: Mapping[str, Any], indicateur: str) -> list[dict[str, Any]]:
    """Écarts à la référence au bas et au haut de chaque paramètre, triés du plus influent."""
    ref = float(resultat["base"].get(indicateur, float("nan")))
    out = []
    for v in resultat["variables"]:
        bas = (v.get("ind_bas") or {}).get(indicateur, float("nan"))
        haut = (v.get("ind_haut") or {}).get(indicateur, float("nan"))
        bas, haut = float("nan" if bas is None else bas), float("nan" if haut is None else haut)
        ecart = max(abs(bas - ref) if math.isfinite(bas) else 0.0,
                    abs(haut - ref) if math.isfinite(haut) else 0.0)
        out.append({"cle": v["cle"], "bas": v["bas"], "haut": v["haut"], "defaut": v["defaut"],
                    "valeur_bas": bas, "valeur_haut": haut,
                    "delta_bas": bas - ref, "delta_haut": haut - ref, "amplitude": ecart,
                    "echec": bool(v.get("erreur_bas") or v.get("erreur_haut"))})
    return sorted(out, key=lambda r: r["amplitude"], reverse=True)


# --------------------------------------------------------------------------- optimisation
BORNES_OPT = {"feed_frac": (0.65, 1.00), "target_do": (3.5, 6.0), "tss_cible": (250.0, 650.0)}


def departs_par_defaut(x_scenario: Sequence[float], n: int) -> list[list[float]]:
    """Le réglage du scénario, puis des points répartis dans les bornes (recherche locale :
    plusieurs départs limitent le risque de rester sur un optimum local)."""
    autres = [[0.75, 4.5, 450.0], [0.92, 5.5, 350.0], [0.85, 4.0, 600.0]]
    return [list(map(float, x_scenario))] + autres[: max(0, n - 1)]


def optimisation(job: Mapping[str, Any], rapport: Rapport) -> dict[str, Any]:
    """``optimize_management`` depuis un ou plusieurs points de départ.

    ``job`` : ``{"params", "max_eval", "n_departs", "contraintes": {...}}``."""
    from bftsim3.economics import optimize_management
    d = _dash()
    params = job["params"]
    cfg = d._apply(d._base_config(params["yaml"]), dict(params))
    max_eval = int(job.get("max_eval", 30))
    contraintes = dict(job.get("contraintes") or {})
    base_ff = cfg.pilot.feed_frac_base if cfg.pilot.enabled else cfg.fish.feed_frac
    base_tss = cfg.purge_tss_cible if cfg.purge_tss_cible is not None else cfg.pilot.tss_cible
    departs = departs_par_defaut([base_ff, cfg.pilot.target_do, base_tss],
                                 int(job.get("n_departs", 1)))
    total = max_eval * len(departs) + 2
    faits = 0
    resultats = []
    for k, x0 in enumerate(departs):
        def prog(n: int, point: dict[str, float], k: int = k) -> None:
            rapport(min(0.99, (faits + n) / total),
                    f"Départ {k + 1}/{len(departs)}, évaluation {n} : marge "
                    f"{point['net_margin']:.0f}" + (" (contraintes dépassées)"
                                                    if point["penalty"] > 0 else ""))
        opt = optimize_management(cfg, max_eval=max_eval, x0=x0,
                                  engine_opts=params.get("engine_opts"),
                                  eco_opts=params.get("eco_opts"), progress=prog, **contraintes)
        faits += len(opt["history"])
        cle = (round(opt["feed_frac"], 6), round(opt["target_do"], 6), round(opt["tss_cible"], 6))
        final = next((h for h in opt["history"]
                      if (h["feed_frac"], h["target_do"], h["tss_cible"]) == cle), {})
        resultats.append({"x0": opt["x0"], "feed_frac": opt["feed_frac"],
                          "target_do": opt["target_do"], "tss_cible": opt["tss_cible"],
                          "net_margin": float(opt["economics"]["net_margin"]),
                          "penalty": float(final.get("penalty", float("nan"))),
                          "n_eval": int(opt["n_eval"]), "max_eval": max_eval,
                          "history": opt["history"]})
    meilleur = min(range(len(resultats)),
                   # les limites d'abord, la marge ensuite, quelle que soit la monnaie
                   key=lambda i: (resultats[i]["penalty"], -resultats[i]["net_margin"]))
    b = resultats[meilleur]
    changements = {"pilot.feed_frac_base": b["feed_frac"], "pilot.target_do": b["target_do"],
                   "pilot.tss_cible": b["tss_cible"]}
    params_opt = appliquer(params, changements)
    params_opt["sections"]["pilot"]["enabled"] = True          # l'optimiseur force le pilote
    if cfg.purge_tss_cible is None:                             # purge coupée : elle le reste
        params_opt["top"]["purge_tss_cible"] = None
    rapport(min(0.99, (faits + 1) / total), "Évaluation du scénario d'origine")
    ind_base, _ = _simuler(params)
    rapport(min(0.99, (faits + 2) / total), "Évaluation de l'optimum")
    ind_opt, _ = _simuler(params_opt)
    rapport(1.0, "Terminé")
    return {"departs": resultats, "meilleur": meilleur, "params_opt": params_opt,
            "ind_base": ind_base, "ind_opt": ind_opt, "contraintes": contraintes,
            "pilote_force": not cfg.pilot.enabled}


def _caler(job: Mapping[str, Any], rapport: Rapport) -> dict[str, Any]:
    from bftsim3.calage import caler          # import tardif : calage importe ce module
    return caler(job, rapport)


def _valider(job: Mapping[str, Any], rapport: Rapport) -> dict[str, Any]:
    from bftsim3.fiches import valider          # import tardif, comme _caler
    return valider(job, rapport)


def _plan(job: Mapping[str, Any], rapport: Rapport) -> dict[str, Any]:
    from bftsim3.ferme import calculer          # import tardif, comme _caler
    return calculer(job, rapport)


def _simulation(job: Mapping[str, Any], rapport: Rapport) -> dict[str, Any]:
    from bftsim3.simulations import executer    # import tardif, comme _caler
    return executer(job, rapport)


def _simulation_dashboard(job: Mapping[str, Any], rapport: Rapport) -> dict[str, Any]:
    from bftsim3.api_dashboard import executer  # import tardif, comme _caler
    return executer(job, rapport)


TYPES: dict[str, Callable[[Mapping[str, Any], Rapport], dict[str, Any]]] = {
    "sensibilite": sensibilite,
    "optimisation": optimisation,
    "calage": _caler,
    "validation": _valider,
    "plan": _plan,
    "simulation": _simulation,
    "simulation_dashboard": _simulation_dashboard,
}
LIBELLE_TYPE = {"sensibilite": "Sensibilité", "optimisation": "Optimisation",
                "calage": "Calage", "validation": "Validation d'une fiche",
                "plan": "Plan du jour 0 (ferme)",
                "simulation": "Simulation (app chercheur)",
                "simulation_dashboard": "Simulation (tableau de bord web)"}
