"""Cherche la conduite qui donne le meilleur poids et le meilleur FCR, sans dégrader l'eau.

Étape 1 : toutes les combinaisons de protéine de l'aliment, de ration et de probiotique.
Étape 2 : les meilleures sont refaites avec d'autres densités, puis avec d'autres valeurs des
réglages mal connus du modèle. Une conduite qui ne gagne que dans un cas n'est pas un bon choix.

Seules des choses que l'éleveur peut changer sont cherchées : aucun réglage du poisson ou du floc
n'est « optimisé ». Scénario par défaut de l'app, programme d'aliments FAO, 180 jours.
N'écrit rien dans l'app : affiche les tableaux et les range dans ``outils/rendement.json``.

    python outils/chercher_rendement.py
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
from collections.abc import Mapping
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["BFTSIM_DB"] = str(Path(tempfile.gettempdir()) / "bftsim_rendement.db")  # jamais la vraie base
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)

SORTIE = Path(__file__).with_name("rendement.json")
PROTEINES = (1.0,)                         # × l'étiquette : aliment du commerce, tel quel
RATIONS = (0.75, 0.82, 0.90, 1.0)          # part de la table ; même plage
POISSONS = (4500.0, 6700.0)                # étape 2 ; 5 600 par défaut dans 100 m³
# Étape 2 : réglages mal connus (plages de mesurer_chiffres.py), puis un été chaud.
DOUTES: dict[str, dict[str, float]] = {
    "floc 0,15": {"fish.f_floc_diet_max": 0.15}, "floc 0,40": {"fish.f_floc_diet_max": 0.40},
    "protéine digérée 84 %": {"fish.ADC_P_pellet": 0.84},
    "protéine digérée 91 %": {"fish.ADC_P_pellet": 0.91},
    "énergie du gain 6,8": {"fish.ed_inc_const": 6.8},
    "eau à 31 °C": {"racine.t_c": 31.0},
}
# Une conduite est retenue si l'eau reste bonne. NO2 : alerte du pilote (``no2_alert``) ;
# O2 et survie : choix du projet, plus prudents que l'alerte d'hypoxie (3 mg/L).
O2_MIN, NO2_MAX, SURVIE_MIN = 4.0, 2.0, 95.0
COLONNES = (("w_final", "poids g", 1), ("fcr_dist", "FCR", 3), ("survie", "survie", 1),
            ("biomasse", "récolte kg", 0), ("aliment", "aliment kg", 0), ("marge", "marge", 0),
            ("o2_min", "O2 min", 2), ("no2_max", "NO2 max", 3), ("no3_final", "NO3 fin", 0),
            ("tss_moy", "MES moy", 0), ("bicarbonate", "bicarb", 0), ("kwh_kg", "kWh/kg", 2))
Conduite = tuple[float, float, bool, float]     # protéine, ration, probiotique, poissons
REFERENCE: Conduite = (1.0, 0.82, False, 5600.0)


def nom(c: Conduite) -> str:
    return (f"prot ×{c[0]:.2f} ration {100 * c[1]:.0f} % " + ("probio " if c[2] else "")
            + (f"{c[3]:.0f} poissons" if c[3] != REFERENCE[3] else "")).strip()


def bases() -> dict[bool, dict[str, Any]]:
    """Paramètres du scénario par défaut d'un nouveau compte, sans puis avec probiotique."""
    import bftsim3.dashboard_advanced as dash
    from bftsim3 import etudes
    from bftsim3.scenarios_exemples import _curseurs

    base = dash._base_config(dash.DEFAULT_YAML)
    v0 = dash._widget_defaults(base, None)
    v0["duration"] = 180
    v0["catalogue"] = dash._catalogue_aliments(base, "rendement", v0["fee_price"])
    v0["programme"] = dash._programme_initial(base, "rendement", list(v0["catalogue"]))
    out = {p: dash._build_params(_curseurs(v0, {"probiotic": p}), dash.DEFAULT_YAML, base)
           for p in (False, True)}
    vu = tuple(etudes.valeur_base(out[False], k)
               for k in ("fish.cp_scale", "pilot.feed_frac_base", "racine.n_fish"))
    if any(abs(a - b) > 1e-9 for a, b in zip(vu, (REFERENCE[0], REFERENCE[1], REFERENCE[3]))):
        raise SystemExit(f"Le scénario par défaut a changé {vu} : revoir REFERENCE.")
    return out


def calcule(params: dict[str, Any]) -> dict[str, float]:
    import bftsim3.dashboard_advanced as dash
    from bftsim3 import comparaison
    data, cfgp = dash._simulate(params, params["yaml"])
    if data["meta"]["nan"]:
        raise RuntimeError("valeurs non finies")
    ind = comparaison.indicateurs(data, cfgp)
    return {k: float(ind[k]) for k, _, _ in COLONNES}


def lancer(ex: ProcessPoolExecutor, a_faire: Mapping[str, dict[str, Any]],
           echecs: dict[str, str]) -> dict[str, dict[str, float]]:
    futurs = {ex.submit(calcule, p): n for n, p in a_faire.items()}
    res = {}
    for i, f in enumerate(as_completed(futurs), 1):
        n = futurs[f]
        try:
            res[n] = f.result()
        except Exception as exc:                     # un réglage extrême peut faire échouer le calcul
            echecs[n] = f"{type(exc).__name__}: {exc}"
        print(f"  {i}/{len(a_faire)}  {n}", flush=True)
    return {n: res[n] for n in a_faire if n in res}


def eau_bonne(r: Mapping[str, float]) -> bool:
    return r["o2_min"] >= O2_MIN and r["no2_max"] <= NO2_MAX and r["survie"] >= SURVIE_MIN


def compromis(r: Mapping[str, float], ref: Mapping[str, float]) -> float:
    """Poids et FCR comptés à parts égales, par rapport à la référence (1 = pareil)."""
    return math.sqrt(r["w_final"] / ref["w_final"] * ref["fcr_dist"] / r["fcr_dist"])


def surcout_max(r: Mapping[str, float], ref: Mapping[str, float]) -> float:
    """Hausse du prix de chaque kg d'aliment qui ramène la marge à celle de la référence."""
    return (r["marge"] - ref["marge"]) / r["aliment"] if r["aliment"] > 0.0 else float("nan")


def tableau(res: Mapping[str, Mapping[str, float]], ref: Mapping[str, float]) -> None:
    print(f"{'conduite':<46}" + "".join(f"{lab:>11}" for _, lab, _ in COLONNES)
          + f"{'compromis':>11}{'surcoût max':>12}{'eau':>9}")
    for n, r in res.items():
        print(f"{n:<46}" + "".join(
            f"{r[k]:>11.{d}f}" if math.isfinite(r[k]) else f"{'-':>11}" for k, _, d in COLONNES)
            + f"{compromis(r, ref):>11.3f}{surcout_max(r, ref):>12.3f}"
            + f"{'bonne' if eau_bonne(r) else 'À RISQUE':>9}")


def main() -> None:
    from bftsim3 import etudes
    b = bases()

    def params(c: Conduite, doute: Mapping[str, float] | None = None) -> dict[str, Any]:
        return etudes.appliquer(b[c[2]], {"fish.cp_scale": c[0], "pilot.feed_frac_base": c[1],
                                          "racine.n_fish": c[3], **(doute or {})})

    debut, echecs = time.time(), {}
    grille = {nom(c): c for c in ((p, r, prob, REFERENCE[3])
                                  for prob in (False, True) for p in PROTEINES for r in RATIONS)}
    with ProcessPoolExecutor(max(1, min(4, (os.cpu_count() or 2) - 1))) as ex:
        print(f"Étape 1 : {len(grille)} calculs. Laissez la fenêtre ouverte.", flush=True)
        un = lancer(ex, {n: params(c) for n, c in grille.items()}, echecs)
        n_ref = nom(REFERENCE)
        if n_ref not in un:
            raise SystemExit(f"La référence a échoué : {echecs.get(n_ref)}")
        ref = un[n_ref]
        bons = {n: r for n, r in un.items() if eau_bonne(r)}
        if not bons:
            tableau(un, ref)
            raise SystemExit("Aucune conduite ne garde une eau bonne : envoyer ce tableau.")
        choix = {
            "meilleur poids": max(bons, key=lambda n: bons[n]["w_final"]),
            "meilleur FCR": min(bons, key=lambda n: bons[n]["fcr_dist"]),
            "meilleur compromis": max(bons, key=lambda n: compromis(bons[n], ref)),
            "meilleure marge": max(bons, key=lambda n: bons[n]["marge"]),
        }
        retenus = list(dict.fromkeys(choix.values()))
        deux_params = {}
        for n in retenus:
            p, r, prob, _ = grille[n]
            for k in POISSONS:
                c = (p, r, prob, k)
                deux_params[nom(c)] = params(c)
        for d, x in DOUTES.items():
            for n in dict.fromkeys([n_ref, *retenus]):
                deux_params[f"{n} | {d}"] = params(grille[n], x)
        print(f"Étape 2 : {len(deux_params)} calculs.", flush=True)
        deux = lancer(ex, deux_params, echecs)

    SORTIE.write_text(json.dumps({"reference": n_ref, "choix": choix, "etape_1": un,
                                  "etape_2": deux, "echecs": echecs},
                                 ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("\n===== À COPIER =====")
    print(f"Référence : {n_ref}. Eau bonne : O2 min ≥ {O2_MIN:g}, NO2 max ≤ {NO2_MAX:g}, "
          f"survie ≥ {SURVIE_MIN:g} %.\nSurcoût max : hausse du prix par kg d'aliment avant de "
          "perdre l'avantage sur la référence (prix du probiotique non compris s'il vaut 0).")
    print("\nÉtape 1")
    tableau(un, ref)
    print("\nChoix (eau bonne seulement)")
    for quoi, n in choix.items():
        print(f"  {quoi:<20} {n}")
    print("\nÉtape 2 : autres densités (comparées à la référence)")
    tableau({n: r for n, r in deux.items() if " | " not in n}, ref)
    print("\nÉtape 2 : le gain tient-il ? (écart avec la référence refaite avec le même doute)")
    for d in DOUTES:
        r0 = deux.get(f"{n_ref} | {d}")
        for n in retenus:
            r = deux.get(f"{n} | {d}")
            if r is None or r0 is None:
                print(f"  {d:<24}{n:<40} ÉCHEC")
                continue
            print(f"  {d:<24}{n:<40} poids {r['w_final']:6.1f} ({100 * (r['w_final'] / r0['w_final'] - 1):+5.1f} %)"
                  f"  FCR {r['fcr_dist']:.3f} ({100 * (r['fcr_dist'] / r0['fcr_dist'] - 1):+5.1f} %)"
                  f"  eau {'bonne' if eau_bonne(r) else 'À RISQUE'}")
    for n, e in echecs.items():
        print(f"ÉCHEC {n} : {e}")
    print(f"===== FIN ({(time.time() - debut) / 60:.0f} min) =====")


if __name__ == "__main__":
    main()
