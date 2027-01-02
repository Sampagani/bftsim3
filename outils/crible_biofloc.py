"""Crible du FCR : chaque réglage du biofloc, du probiotique, du carbone et du poisson, un par un.

Part du scénario « Chercheur 7 » (biofloc + probiotique + mélasse). Chaque réglage est mis au bas
puis au haut de sa plage : plage publiée, sinon référentiel du projet, sinon ± 20 % (sans source).
Rôle et références viennent des fiches de ``referentiel/``. Écrit ``CRIBLE_BIOFLOC.md`` (tableaux
mesurés seulement, entre deux repères) et ``outils/crible_biofloc.json``. Ne change rien dans l'app.

    python outils/crible_biofloc.py                       # tout : environ 20 minutes
    python outils/crible_biofloc.py fish.a_E bio.b_H      # ces réglages seulement, le reste est relu
"""
from __future__ import annotations

import json
import logging
import math
import os
import re
import sys
import tempfile
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
os.environ["BFTSIM_DB"] = str(Path(tempfile.gettempdir()) / "bftsim_crible.db")     # jamais la vraie base
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)

SORTIE, DOC = Path(__file__).with_name("crible_biofloc.json"), RACINE / "CRIBLE_BIOFLOC.md"
DEBUT, FIN = "<!-- crible : début -->", "<!-- crible : fin -->"
# Fiches lues : titre du tableau -> début du nom de fichier.
GROUPES = {"Bactéries du floc": "3-3-", "Carbone, alcalinité et probiotique": "3-6-",
           "Floc mangé": "3-11-", "Aliment et digestion": "3-9-",
           "Énergie et protéines du poisson": "3-10-", "Nitrification": "3-4-", "Algues": "3-5-"}
# Plages publiées, lues dans les fiches ; remplacent celles du référentiel du projet.
PUBLIEES: dict[str, tuple[float, float]] = {
    "bio.mu_max_H": (3.0, 6.0), "bio.K_S": (5.0, 20.0), "bio.K_O2_H": (0.2, 0.5), "bio.K_NH4_H": (0.01, 0.15),
    "bio.Y_H": (0.63, 0.67), "bio.Y_H_mel": (0.63, 0.80), "bio.f_EPS": (0.10, 0.40),
    "bio.b_H": (0.10, 0.62), "bio.b_EPS": (0.12, 0.17), "bio.k_H_XF": (0.5, 5.8),
    "bio.f_XI": (0.08, 0.20), "bio.f_lysis_XS": (0.7, 0.92),
    "bio.mu_max_ALG": (1.0, 2.0), "bio.K_N_ALG": (0.01, 0.045), "bio.K_CO2_ALG": (0.012, 0.15),
    "bio.k_light_tss": (0.008, 0.2), "bio.K_PO4_alg": (0.001, 0.05),
    "fish.f_floc_diet_max": (0.15, 0.56), "fish.a_ES": (35.0, 45.0), "fish.b_ES": (0.0, 0.05),
    "fish.d_floc_um": (50.0, 1000.0), "fish.W_vis": (5.0, 25.0), "fish.f_prot_floc": (0.80, 0.93),
    "fish.prot_floc_max": (0.34, 0.52),
    "fish.GE_floc": (18.1, 20.2), "fish.ADC_DM_H": (0.37, 0.60), "fish.ADC_DM_S": (0.25, 0.37),
    "fish.ADC_DM_ALG": (0.45, 0.76), "fish.ADC_E_H": (0.42, 0.55), "fish.ADC_E_S": (0.22, 0.42),
    "fish.ADC_E_ALG": (0.45, 0.76), "fish.ADC_P_H": (0.70, 0.90), "fish.ADC_P_S": (0.30, 0.46),
    "fish.ADC_P_ALG": (0.65, 0.905),
    "fish.ADC_P_pellet": (0.84, 0.91), "fish.ADC_phos": (0.41, 0.65), "fish.a_E": (0.22, 0.35),
    "fish.b_e": (0.79, 0.80), "fish.a_P": (0.0039, 0.0078), "fish.k_g": (0.61, 0.68), "fish.k_p": (0.35, 0.54),
    "fish.q10_maint": (1.5, 2.0), "fish.ed_inc_const": (6.0, 6.8), "fish.PD_fish": (0.142, 0.167),
    "fish.PL_fish": (0.049, 0.072),
    "bio.theta_nit": (1.062, 1.10), "bio.theta_nit_NOB": (1.054, 1.098),
}
# Essais sans source : plus larges que ± 20 %, pour voir ce que vaut l'hypothèse du modèle.
HYPOTHESES: dict[str, tuple[float, float]] = {
    "bio.k_probiotic": (0.0, 0.24), "bio.probiotic_log_max": (1.0, 2.0), "bio.k_probiotic_nit": (0.0, 0.10),
    "fish.probiotic_adc_gain": (0.0, 0.08),
    "bio.carbon_ratio": (8.0, 20.0), "bio.DO_min_carbone": (2.0, 3.5),
    "bio.pH_cible": (6.5, 8.0), "fish.ADC_Fat_pellet": (0.80, 0.95),
}
# Unités, constantes physiques, interrupteurs et réglages remplacés par l'aliment du programme.
IGNORES = {"bio.conv_COD_VSS", "bio.conv_COD_MS", "bio.xmin_on", "bio.C_per_eq", "bio.T_ref_nit",
           "bio.carbon_source", "bio.probiotic_ref_cfu", "bio.probiotic_cfu_ml",
           "bio.probiotic_interval_d", "bio.probiotic_dose_cfu_ml", "bio.probiotic_half_life_d",
           "bio.ramp_o2_dmin", "bio.T_min_bact", "bio.T_max_bact", "bio.T_opt_nit_hi", "bio.T_max_nit",
           "bio.T_opt_alg_hi", "bio.T_max_alg", "fish.conv_COD_VSS", "fish.conv_COD_MS", "fish.xmin_on",
           "fish.ne_on", "fish.ne_cp", "fish.ne_fat", "fish.ne_starch", "fish.ne_nsp", "fish.starch_frac_nfe",
           "fish.ADC_Starch", "fish.ADC_NSP", "fish.fhp_ref", "fish.q10_fhp", "fish.t_ref_fhp",
           "fish.t_ref_maint", "fish.e_maint_ft_on", "fish.fasting_catab_on", "fish.carb_pellet",
           "fish.a_ED", "fish.b_ED", "fish.P_excr_alk_eq_mol"}
# Ce que l'éleveur choisit : libellé -> curseurs bas et haut (texte, valeurs).
CONDUITE: dict[str, tuple[tuple[str, dict[str, Any]], ...]] = {
    "Ration (part de la table)": (("0,75", {"ration": 0.75}), ("1,00", {"ration": 1.0})),
    "Température": (("25 °C", {"t_c": 25.0}), ("31 °C", {"t_c": 31.0})),
    "Densité": (("33/m³", {"n_fish": 3300 / 5600}), ("80/m³", {"n_fish": 8000 / 5600})),
    "Poids de départ": (("5 g", {"w0": 5.0}), ("30 g", {"w0": 30.0})),
    "Oxygène visé": (("4 mg/L", {"do": 4.0}), ("6 mg/L", {"do": 6.0})),
    "MES visées": (("300 mg/L", {"tss": 300}), ("600 mg/L", {"tss": 600})),
    "Probiotique": (("sans", {"probiotic": False}), ("avec", {})),
    "Apport du carbone": (("seuil TAN", {"carbon_mode": "tan"}), ("continu", {"carbon_mode": "continu"})),
    "Heure du carbone": (("8 h", {"carbon_heure": 8}), ("18 h", {"carbon_heure": 18})),
    "Source de carbone (1)": (("farine de blé", {"carbon": "wheat_flour"}), ("son de blé", {"carbon": "wheat_bran"})),
    "Source de carbone (2)": (("mélasse", {}), ("son de riz", {"carbon": "rice_bran"})),
    "Repas par jour": (("2", {"_brut": {"fish.meals_per_day": 2}}), ("6", {"_brut": {"fish.meals_per_day": 6}})),
}


def fiches(prefixe: str) -> list[dict[str, str]]:
    texte = next((RACINE / "referentiel").glob(prefixe + "*.md")).read_text(encoding="utf-8")
    out = []
    for b in re.split(r"(?m)^#### ", texte)[1:]:
        def champ(motif: str, b: str = b) -> str:
            m = re.search(motif + r"[^*]*:\*\* (.+)", b)
            return m.group(1).strip() if m else ""
        projet = re.search(r"\*\*Référentiel du projet.*?plage \[([\d,.]+) ; ([\d,.]+)\]", b)
        out.append({"cle": b.split("`")[1], "role": champ(r"\*\*À quoi il sert "),
                    "place": champ(r"\*\*Place dans le code ").split("`")[1] if "**Place dans le code" in b else "",
                    "projet": " ".join(projet.groups()) if projet else ""})
    return out


def plage(cle: str, valeur: float, projet: str) -> tuple[float, float, str]:
    if cle in PUBLIEES:
        return (*PUBLIEES[cle], "publiée")
    if cle in HYPOTHESES:
        return (*HYPOTHESES[cle], "essai")
    if projet:
        a, b = (float(x.replace(",", ".")) for x in projet.split())
        return max(a, 1e-4), b, "projet"
    return 0.8 * valeur, 1.2 * valeur, "±20 %"


def calcule(tache: tuple[dict[str, Any], dict[str, float]]) -> dict[str, float]:
    """Un calcul : curseurs changés dans « Chercheur 7 », puis valeurs écrites dans le moteur."""
    import numpy as np

    import bftsim3.dashboard_advanced as dash
    from bftsim3 import comparaison, etudes
    from bftsim3.scenarios_exemples import EXEMPLES, _curseurs
    curseurs, brut = dict(tache[0]), dict(tache[1])
    brut.update(curseurs.pop("_brut", {}))
    base = dash._base_config(dash.DEFAULT_YAML)
    v = dash._widget_defaults(base, None)
    ex = next(e for e in EXEMPLES if e.nom.startswith("Chercheur 7"))
    v = _curseurs(v, {"duration": 180, "precision": "Rapide", **ex.curseurs, **curseurs})
    p = dash._build_params(v, dash.DEFAULT_YAML, base)
    if brut:
        p = etudes.appliquer(p, brut)
    data, cfg = dash._simulate(p, p["yaml"])
    if data["meta"]["nan"]:
        raise RuntimeError("valeurs non finies")
    ind, f = comparaison.indicateurs(data, cfg), data["frame"]
    w = f["w"].to_numpy()
    fcr300 = float(f["fcr_dist"].to_numpy()[np.argmax(w >= 300.0)]) if w.max() >= 300.0 else math.nan
    return {"poids": float(ind["w_final"]), "fcr": float(ind["fcr_dist"]), "fcr300": fcr300,
            "survie": float(ind["survie"]), "o2": float(ind["o2_min"]), "no2": float(ind["no2_max"])}


def essai(tache: tuple[dict[str, Any], dict[str, float]]) -> dict[str, Any]:
    try:
        return calcule(tache)
    except Exception as exc:                         # un réglage extrême peut faire échouer le calcul
        return {"echec": f"{type(exc).__name__}: {exc}"[:120]}


def _n(x: float, d: int) -> str:
    return "–" if not math.isfinite(x) else f"{x:.{d}f}".replace(".", ",")


def _g(x: float) -> str:
    return f"{x:.4g}".replace(".", ",")


def lignes(rangs: list[dict[str, Any]], ref: dict[str, float]) -> list[str]:
    def case(r: dict[str, Any]) -> str:
        if "echec" in r:
            return "échec"
        ecart = 100 * (r["fcr"] / ref["fcr"] - 1)
        if abs(ecart) < 0.05 and abs(r["poids"] / ref["poids"] - 1) < 0.0005:
            return "aucun effet"
        return f"{_n(r['fcr'], 3)} ({ecart:+.1f} %) · {r['poids']:.0f} g".replace(".", ",")

    def nom(x: dict[str, Any]) -> str:
        return f"`{x['cle']}` ({x['place']})" if x.get("place") else x["cle"]

    def effet(x: dict[str, Any]) -> float:
        fs = [r["fcr"] for r in (x["r_bas"], x["r_haut"]) if "fcr" in r]
        return max((abs(f / ref["fcr"] - 1) for f in fs), default=0.0)
    return [f"| {nom(x)} | {x['role']} | {x['valeur']} | {x['bas']} | {case(x['r_bas'])} | {x['haut']} | "
            f"{case(x['r_haut'])} | {x['source']} |" for x in sorted(rangs, key=effet, reverse=True)]


def main() -> None:
    from bftsim3.biology import BioParams
    from bftsim3.fish import FishParams
    lu: dict[str, Any] = {}
    defauts = {"bio": BioParams(), "fish": FishParams()}
    debut = time.time()
    hors: list[str] = []
    tableaux: dict[str, list[dict[str, Any]]] = {"Conduite (ce que l'éleveur choisit)": [
        {"cle": n, "role": "", "valeur": "", "bas": a[0], "haut": b[0], "source": "conduite",
         "t": ((a[1], {}), (b[1], {}))} for n, (a, b) in CONDUITE.items()]}
    for titre, prefixe in GROUPES.items():
        rangs = tableaux.setdefault(titre, [])
        fs = fiches(prefixe) + ([{"cle": f"fish.probiotic_{k}", "projet": "", "place": "fish.py", "role": r} for k, r in (
            ("uia_protection", "Mortalité due à l'ammoniac évitée par le probiotique."),
            ("stress_protection", "Part du stress (oxygène, nitrite) évitée par le probiotique."))]
            if prefixe == "3-6-" else [])
        for f in fs:
            bloc, _, nom = f["cle"].partition(".")
            valeur = getattr(defauts[bloc], nom)
            if f["cle"] in IGNORES or isinstance(valeur, (bool, str, tuple)):
                v = ("oui" if valeur else "non") if isinstance(valeur, bool) else valeur
                hors.append(f"| `{f['cle']}` ({f['place']}) | {f['role']} | "
                            f"{v if isinstance(v, str) else _g(v)} |")
                continue
            bas, haut, source = plage(f["cle"], float(valeur), f["projet"])
            rangs.append({"cle": f["cle"], "role": f["role"], "place": f["place"], "valeur": _g(valeur), "bas": _g(bas),
                          "haut": _g(haut), "source": source,
                          "t": (({}, {f["cle"]: bas}), ({}, {f["cle"]: haut}))})
    tous = [x for rs in tableaux.values() for x in rs]
    voulus = set(sys.argv[1:])
    inconnus = voulus - {x["cle"] for x in tous}
    if inconnus:
        raise SystemExit(f"réglage inconnu ou non essayé : {', '.join(sorted(inconnus))}")
    anciens = {}
    if voulus:
        lu = json.loads(SORTIE.read_text(encoding="utf-8"))
        anciens = {x["cle"]: x for rs in lu["tableaux"].values() for x in rs if x["cle"] not in voulus}
    a_faire = [x for x in tous if x["cle"] not in anciens]
    taches = [({}, {})] + [t for x in a_faire for t in x["t"]]
    print(f"{len(taches)} calculs. Laissez la fenêtre ouverte.", flush=True)
    with ProcessPoolExecutor(max(1, min(4, os.cpu_count() or 2))) as ex:
        res = list(ex.map(essai, taches))
    ref = res[0]
    if "echec" in ref:
        raise SystemExit(ref["echec"])
    if anciens and abs(ref["fcr"] - lu["reference"]["fcr"]) > 1e-6:
        raise SystemExit("le point de départ a changé : relancer tout le crible")
    for i, x in enumerate(a_faire):
        x["r_bas"], x["r_haut"] = res[1 + 2 * i], res[2 + 2 * i]
    for x in tous:
        del x["t"]
        if x["cle"] in anciens:
            x["r_bas"], x["r_haut"] = anciens[x["cle"]]["r_bas"], anciens[x["cle"]]["r_haut"]
    SORTIE.write_text(json.dumps({"reference": ref, "tableaux": tableaux}, ensure_ascii=False, indent=1) + "\n",
                      encoding="utf-8")
    corps = [DEBUT, "", f"Départ : FCR {_n(ref['fcr'], 3)}, {ref['poids']:.0f} g en 180 jours, "
             f"FCR {_n(ref['fcr300'], 3)} à 300 g.", ""]
    for titre, rangs in tableaux.items():
        corps += [f"### {titre}", "", "| Réglage | Ce qu'il fait | Valeur | Bas | FCR · poids | Haut | FCR · poids | Plage |",
                  "|---|---|---|---|---|---|---|---|", *lignes(rangs, ref), ""]
    corps += ["### Réglages non essayés un par un", "", "Unités, constantes, interrupteurs, températures limites, "
              "doses (le probiotique est essayé en bloc : avec ou sans) et options fermées dans ce scénario.", "",
              "| Réglage | Ce qu'il fait | Valeur |", "|---|---|---|", *hors, "", FIN]
    texte = DOC.read_text(encoding="utf-8") if DOC.exists() else f"# Crible\n\n{DEBUT}\n{FIN}\n"
    avant, reste = texte.split(DEBUT, 1)
    DOC.write_text(avant + "\n".join(corps) + reste.split(FIN, 1)[1], encoding="utf-8")
    print(f"{DOC.name} écrit ({(time.time() - debut) / 60:.0f} min).")


if __name__ == "__main__":
    main()
