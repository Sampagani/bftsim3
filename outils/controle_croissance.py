"""Contrôle de la croissance : essais publiés rejoués et scénario par défaut.

Compare quatre réglages : « Avant » (valeurs d'avant les corrections n° 30 et 31 de REFERENCES.md),
« Appétit avant » (toutes les corrections, sauf l'appétit en eau chaude), « 3 repas » (3 repas à tous les poids, REFERENCES.md n° 49) et « Actuel » (valeurs du code). Chaque essai
reçoit la quantité d'aliment réellement donnée par ses auteurs : le poids calculé doit donc
tomber près du poids mesuré. N'écrit rien dans l'app.

    python outils/controle_croissance.py
"""
from __future__ import annotations

import logging
import os
import sys
import tempfile
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["BFTSIM_DB"] = str(Path(tempfile.gettempdir()) / "bftsim_controle.db")   # jamais la vraie base
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)

# nom : réglages remis à leur ancienne valeur ; vide = valeurs du code
VERSIONS: dict[str, dict[str, dict[str, float]]] = {
    "Avant": {
        "fish": {"TSS_gill_crit": 600.0, "ADC_phos": 0.75, "d_floc_um": 400.0,
                 "a_ES": 124.0, "b_ES": 0.20, "W_vis": 100.0, "b_T_high": 4.0},
        "bio": {"K_N_ALG": 0.50, "K_CO2_ALG": 0.50, "k_light_tss": 0.005},
        "pilot": {"tss_gill_alert": 700.0, "tss_cible": 550.0},
        "top": {"purge_tss_cible": 550.0},
    },
    "Appétit avant": {"fish": {"b_T_high": 4.0}},   # n° 31 : ne joue qu'au-dessus de 28,5 °C
    "3 repas": {"fish": {"meals_per_day": 3}},      # n° 49 : avant les repas selon le poids
    "Poisson avant": {"fish": {"ed_inc_const": 6.5, "PD_fish": 0.149,
                               "a_F_petit": 0.0}},   # n° 51
    "Énergie 6,5": {"fish": {"ed_inc_const": 6.5}},        # n° 51, une valeur à la fois
    "Sans a_F_petit": {"fish": {"a_F_petit": 0.0}},        # n° 51, une valeur à la fois
    "Protéine 16 %": {"fish": {"PD_fish": 0.16}},   # valeur essayée, pas retenue (n° 51)
    "Floc 0,40": {"fish": {"f_floc_diet_max": 0.40}},   # n° 52 : valeur d'avant
    "Floc avant": {"fish": {"f_floc_diet_max": 0.18, "prot_floc_max": 0.0}},   # n° 54 : valeurs d'avant
    "Actuel": {},
}
TEMPERATURES = (23.0, 28.0, 32.0)          # scénario par défaut
# nom : (poids départ g, poids mesuré g, poissons/m³, jours, survie, FCR publié, °C, protéine, lipides,
#        cendres, fibres, carbone, aération ×, aliment kg/m³ si le FCR n'est pas publié)
ESSAIS = {
    "Article 1, biofloc": (71.2, 314.8, 50, 107, .969, 1.30, 24.9, .34, .06, .09, .05, "quotidien", 1, None),
    "Article 4, biofloc": (10.5, 251.0, 50, 180, .93, 1.36, 27.0, .30, .06, .09, .05, "quotidien", 1, None),
    "Article 11, biofloc": (71.43, 252.9, 31.7, 109, .8917, 1.38, 26.6, .41, .1164, .0661, .0179, "tan", 1, None),
    "Article 5, nurserie": (.66, 18.7, 200, 44, .995, 1.14, 28.0, .38, .06, .09, .05, "tan", 1, None),
    "Article 2, biofloc": (11.43, 33.35, 538, 63, .929, None, 26.7, .50, .10, .09, .03, "quotidien", 1.5, 10.582),
    "Article 1, eau claire": (76.2, 317.1, 50, 107, .944, 1.40, 25.5, .34, .06, .09, .05, "clair", 1, None),
    "Article 2, eau claire": (11.43, 63.4, 538, 63, .981, None, 26.7, .50, .10, .09, .03, "clair", 2, 18.634),
    # Nawwab 1987, tableau 45 (REFERENCES.md n° 50) : 20 poissons par bac de 50 L, 3 repas par jour.
    # Aliment kg/m³ = mg mangés par poisson et par jour × 49 j × 400 poissons/m³ ÷ 10⁶.
    # Survie pas donnée (comptée 100 %) ; fibres pas données (5 % comme les autres).
    "Nawwab, jeûne": (14.09, 11.60, 400, 49, 1.0, None, 27.5, .49, .075, .0975, .05, "clair", 2, 0.0),
    "Nawwab, ration 1 %": (13.90, 21.27, 400, 49, 1.0, None, 27.5, .49, .075, .0975, .05, "clair", 2, 3.337),
    "Nawwab, ration 2 %": (14.00, 32.60, 400, 49, 1.0, None, 27.5, .49, .075, .0975, .05, "clair", 2, 8.095),
    "Nawwab, ration 3 %": (14.71, 51.65, 400, 49, 1.0, None, 27.5, .49, .075, .0975, .05, "clair", 2, 17.248),
    "Nawwab, ration 4 %": (14.80, 41.80, 400, 49, 1.0, None, 27.5, .49, .075, .0975, .05, "clair", 2, 19.335),
}
GROUPES = ("Article", "Nawwab")            # un écart moyen par groupe : le premier reste comparable à avant
DEFAUT = "Scénario par défaut"


def calcule(tache: tuple[str, str, float | None]) -> dict[str, float]:
    """Lance un essai avec la version demandée (température : scénario par défaut seulement)."""
    nom, version, t_c = tache
    anciens = VERSIONS[version]
    from dataclasses import replace

    import bftsim3.dashboard_advanced as dash
    from bftsim3.economics import run_from_config
    from bftsim3.fish import FeedSpec

    jours = 180 if nom == DEFAUT else ESSAIS[nom][3]
    p = dash._params_compares([dash.DEFAULT_SCENARIO], [], jours, None if nom == DEFAUT else "Rapide")[0][1]
    if nom == DEFAUT:
        for bloc, valeurs in anciens.items():
            (p["top"] if bloc == "top" else p["sections"].setdefault(bloc, {})).update(valeurs)
        p["top"]["t_c"] = t_c
        d, cfgp = dash._simulate(p, p["yaml"])
        from bftsim3 import systemes
        ref = systemes.reference(d, cfgp)
        return {"poids": ref.poids_final_g, "fcr": ref.fcr, "marge": float(d["eco"]["net_margin"]),
                "ref": repr(ref)}
    w0, wf, dens, _, survie, fcr, temp, cp, fat, cendres, fibre, carbone, air, aliment = ESSAIS[nom]
    cfg = dash._apply(dash._base_config(p["yaml"]), dict(p))
    volume = 100.0
    n = dens * volume
    cfg.volume_m3, cfg.n_fish, cfg.w0_g, cfg.t_c, cfg.duration_d = volume, n, w0, temp, float(jours)
    for bloc, valeurs in anciens.items():
        for cle, valeur in valeurs.items():
            setattr(cfg if bloc == "top" else getattr(cfg, bloc), cle, valeur)
    cfg.fish.cp_scale = 1.0
    feed = FeedSpec("essai", cp, fat=fat, f_ash=cendres, fiber=fibre)
    cfg.fish.feeds = (replace(feed, DE=feed.de_calc_kj_g()),)
    cfg.bio.k_La_20 *= air
    opts = {k: v for k, v in dict(p.get("engine_opts") or {}).items()
            if k not in ("volume_m3", "n_fish", "w0_g", "t_c", "duration_d", "exchange_no3_cible")}
    opts["carbon_mode"] = "quotidien" if carbone == "quotidien" else "tan"
    if carbone == "clair":                      # pas de floc à manger, eau renouvelée
        cfg.fish.f_floc_diet_max = 1e-9
        cfg.exchange_no3_cible = 60.0
    total = aliment * volume if fcr is None else fcr * n * (survie * wf - w0) / 1000.0
    parts = [w0 * (wf / w0) ** ((k + .5) / jours) * (1 - (1 - survie) * (k + .5) / jours) for k in range(jours)]
    if nom.startswith("Article 1,"):            # ration publiée : 2,0 % puis 1,3 % du poids par jour
        parts = [q * (2 - .7 * k / jours) for k, q in enumerate(parts)]
    opts["ration_imposee_kg_j"] = [q * total / sum(parts) for q in parts]
    return {"poids": float(run_from_config(cfg, **opts).w_mean_ts[-1])}


def main() -> None:
    taches = [(n, v, None) for n in ESSAIS for v in VERSIONS]
    taches += [(DEFAUT, v, t) for v in VERSIONS for t in TEMPERATURES]
    print(f"{len(taches)} calculs en cours, patientez…", flush=True)
    with ProcessPoolExecutor(max(1, min(4, (os.cpu_count() or 2) - 1))) as ex:
        res = dict(zip(taches, ex.map(calcule, taches)))
    print(f"\n{'Essai':<24}{'°C':>6}{'Mesuré':>9}" + "".join(f"{v:>17}" for v in VERSIONS))
    ecarts: dict[tuple[str, str], list[float]] = {(g, v): [] for g in GROUPES for v in VERSIONS}
    for nom in ESSAIS:
        wf, ligne = ESSAIS[nom][1], ""
        for v in VERSIONS:
            w = res[nom, v, None]["poids"]
            e = 100.0 * (w / wf - 1.0)
            ecarts[nom.split()[0].rstrip(","), v].append(abs(e))
            ligne += f"{w:>9.1f} ({e:+4.0f}%)"
        print(f"{nom:<24}{ESSAIS[nom][6]:>6.1f}{wf:>9.1f}{ligne}")
    for g in GROUPES:
        moyennes = [sum(ecarts[g, v]) / len(ecarts[g, v]) for v in VERSIONS]
        print(f"{'Écart moyen, ' + g:<39}" + "".join(f"{x:>16.0f}%" for x in moyennes))
    print(f"\n{DEFAUT} (180 jours) : poids final en g")
    print(f"{'°C':<39}" + "".join(f"{v:>17}" for v in VERSIONS))
    for t in TEMPERATURES:
        print(f"{t:<39.0f}" + "".join(f"{res[DEFAUT, v, t]['poids']:>17.0f}" for v in VERSIONS))
    x = res[DEFAUT, "Actuel", 28.0]
    print(f"\nÀ 28 °C : poids {x['poids']:.0f} g, FCR {x['fcr']:.2f}, marge {x['marge']:.0f}")
    print(f"\nPour la page Stratégie :\n{x['ref']}")


if __name__ == "__main__":
    main()
