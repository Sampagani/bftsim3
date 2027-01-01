"""Mesure les chiffres montrés dans le Catalogue et dans SCENARIOS_EXEMPLES.md.

1. Étude de sensibilité : chaque paramètre de ``catalogue.SENSIBILITE`` au bas puis au haut de sa
   plage, les autres au scénario par défaut. Quand la page Croissance donne une plage publiée,
   c'est elle qui est essayée.
2. Les scénarios d'exemple par rôle.

Scénario par défaut de l'app, tel qu'un nouveau compte le voit (programme d'aliments FAO).
N'écrit rien dans l'app : affiche les tableaux et les range dans ``outils/chiffres_mesures.json``.

    python outils/mesurer_chiffres.py
"""
from __future__ import annotations

import json
import logging
import math
import os
import sys
import tempfile
import time
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["BFTSIM_DB"] = str(Path(tempfile.gettempdir()) / "bftsim_mesures.db")    # jamais la vraie base
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)

SORTIE = Path(__file__).with_name("chiffres_mesures.json")
REFERENCE, MODELE = "Défaut (programme FAO)", "Défaut (aliment du modèle)"
# Plage publiée d'un paramètre absent de la page Croissance (REFERENCES.md n° 29 et 52).
PLAGES = {"bio.k_H_XF": (0.5, 5.8), "fish.f_floc_diet_max": (0.15, 0.60)}
COLONNES = (("w_final", "poids g", 1), ("survie", "survie", 1), ("fcr_dist", "FCR", 3),
            ("marge", "marge", 0), ("o2_min", "O2 min", 2), ("no2_max", "NO2 max", 3),
            ("no3_final", "NO3 fin", 0), ("tss_max", "MES max", 0), ("tss_moy", "MES moy", 0),
            ("kwh_kg", "kWh/kg", 2), ("bicarbonate", "bicarb", 0), ("carbone", "carbone", 0))


def plages() -> dict[str, tuple[float, float]]:
    from bftsim3 import catalogue, croissance
    publiees = {("racine.n_fish" if v.cle == croissance.DENSITE else v.cle): v
                for v in croissance.VARIABLES}
    out = {}
    for cle, ligne in catalogue.SENSIBILITE.items():
        v = publiees.get(cle)
        if v is None:
            out[cle] = PLAGES.get(cle, (float(ligne[0]), float(ligne[1])))
        else:                                   # densité : poissons par m³ dans 100 m³
            f = 100.0 if v.cle == croissance.DENSITE else 1.0
            out[cle] = (v.bas * f, v.haut * f)
    return out


def taches() -> dict[str, dict[str, Any]]:
    """Nom du calcul → paramètres complets."""
    import bftsim3.dashboard_advanced as dash
    from bftsim3 import etudes
    from bftsim3.scenarios_exemples import EXEMPLES, _curseurs

    base = dash._base_config(dash.DEFAULT_YAML)
    v0 = dash._widget_defaults(base, None)
    v0["duration"] = 180
    modele = dash._build_params(v0, dash.DEFAULT_YAML, base)
    compte = "mesures"
    v0["catalogue"] = dash._catalogue_aliments(base, compte, v0["fee_price"])
    v0["programme"] = dash._programme_initial(base, compte, list(v0["catalogue"]))
    ref = dash._build_params(v0, dash.DEFAULT_YAML, base)
    if etudes.valeur_base(ref, "racine.volume_m3") != 100.0:
        raise SystemExit("Le bassin par défaut ne fait plus 100 m³ : revoir plages().")
    out = {REFERENCE: ref, MODELE: modele}
    for cle, bornes in plages().items():
        for x in bornes:
            out[f"{cle} = {x:g}"] = etudes.appliquer(ref, {cle: x})
    for ex in EXEMPLES:
        out[ex.nom] = dash._build_params(_curseurs(v0, ex.curseurs), dash.DEFAULT_YAML, base)
    return out


def calcule(params: dict[str, Any]) -> dict[str, float]:
    import bftsim3.dashboard_advanced as dash
    from bftsim3 import comparaison
    data, cfgp = dash._simulate(params, params["yaml"])
    if data["meta"]["nan"]:
        raise RuntimeError("valeurs non finies")
    ind = comparaison.indicateurs(data, cfgp)
    ind["tss_max"] = float(data["frame"]["tss"].max())
    return {k: float(ind[k]) for k, _, _ in COLONNES}


def main() -> None:
    a_faire = taches()
    print(f"{len(a_faire)} calculs, plusieurs minutes. Laissez la fenêtre ouverte.", flush=True)
    debut, res, echecs = time.time(), {}, {}
    with ProcessPoolExecutor(max(1, min(4, (os.cpu_count() or 2) - 1))) as ex:
        futurs = {ex.submit(calcule, p): nom for nom, p in a_faire.items()}
        for i, f in enumerate(as_completed(futurs), 1):
            nom = futurs[f]
            try:
                res[nom] = f.result()
            except Exception as exc:                 # un réglage extrême peut faire échouer le calcul
                echecs[nom] = f"{type(exc).__name__}: {exc}"
            print(f"  {i}/{len(a_faire)}  {nom}", flush=True)
    SORTIE.write_text(json.dumps({"resultats": {n: res[n] for n in a_faire if n in res},
                                  "echecs": echecs}, ensure_ascii=False, indent=1) + "\n",
                      encoding="utf-8")
    print("\n===== À COPIER =====")
    print(f"{'calcul':<42}" + "".join(f"{lab:>10}" for _, lab, _ in COLONNES))
    for nom in a_faire:
        if nom in res:
            print(f"{nom:<42}" + "".join(
                f"{res[nom][k]:>10.{d}f}" if math.isfinite(res[nom][k]) else f"{'-':>10}"
                for k, _, d in COLONNES))
        else:
            print(f"{nom:<42}ÉCHEC : {echecs[nom]}")
    print(f"===== FIN ({(time.time() - debut) / 60:.0f} min) =====")


if __name__ == "__main__":
    main()
