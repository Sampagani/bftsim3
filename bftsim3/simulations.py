"""Volet chercheur de l'app mobile (étape 13) : scénarios, simulations, comparaison, essais.

Le téléphone ne simule pas : il choisit un scénario d'exemple, règle trois curseurs et le serveur
calcule dans la file des calculs (``jobs``, type « simulation »). Le résultat garde de quoi le
retrouver : empreinte du modèle, version du code, scénario et réglages (traçabilité, X18).

L'analyse d'un essai témoin / traité (X13) est une fonction pure : moyenne par bassin sur la
fenêtre de l'essai, puis différence des moyennes avec un intervalle de Welch à 95 %.
"""

from __future__ import annotations

import csv
import io
import math
import re
import unicodedata
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from bftsim3 import comparaison as cmp
from bftsim3 import scenarios_exemples as se

# Curseurs que l'app peut régler : (clé du tableau de bord, libellé, unité, mini, maxi, pas).
REGLAGES: tuple[tuple[str, str, str, float, float, float], ...] = (
    ("duration", "Durée du cycle", "j", 30.0, 240.0, 10.0),
    ("t_c", "Température de l'eau", "°C", 20.0, 34.0, 0.5),
    ("densite", "Densité (× celle du scénario)", "×", 0.5, 2.0, 0.1),
)
PAR_REGLAGE = {r[0]: r for r in REGLAGES}
MAX_ACTIVES = 3          # simulations en file ou en cours par personne
TYPE = "simulation"

# Séries journalières renvoyées à l'app : (clé, colonne du modèle, agrégat, libellé, unité).
SERIES: tuple[tuple[str, str, str, str, str], ...] = (
    ("poids", "w", "dernier", "Poids moyen", "g"),
    ("biomasse", "biomass", "dernier", "Biomasse", "kg"),
    ("o2_min", "o2", "min", "O₂ minimum du jour", "mg/L"),
    ("tan_max", "tan", "max", "TAN maximum du jour", "mg N/L"),
    ("nh3_max", "nh3", "max", "NH₃ libre maximum du jour", "mg N/L"),
    ("no2_max", "no2", "max", "Nitrite maximum du jour", "mg N/L"),
    ("tss", "tss", "moyenne", "MES moyennes du jour", "mg/L"),
    ("temp", "temp", "moyenne", "Température moyenne", "°C"),
)


def _slug(nom: str) -> str:
    """« Opérateur 1 - Cycle de référence » → « operateur-1 »."""
    court = unicodedata.normalize("NFKD", nom.split(" - ", 1)[0].lower())
    s = re.sub(r"[^a-z0-9]+", "-", court.encode("ascii", "ignore").decode()).strip("-")
    return s or "scenario"


def _exemples() -> dict[str, se.Exemple]:
    return {_slug(ex.nom): ex for ex in se.EXEMPLES if ex.role != "admin"}


def _dash():
    from bftsim3 import dashboard_advanced     # import tardif : module lourd (Streamlit)
    return dashboard_advanced


def _defauts() -> dict[str, Any]:
    d = _dash()
    return d._widget_defaults(d._base_config(d.DEFAULT_YAML), None)


def scenarios() -> list[dict[str, Any]]:
    """Scénarios d'exemple (opérateur, chercheur) et valeur de départ de chaque curseur."""
    v0 = _defauts()
    out = []
    for cle, ex in _exemples().items():
        v = se._curseurs(v0, ex.curseurs)
        out.append({
            "id": cle, "nom": ex.nom.split(" - ", 1)[-1], "role": ex.role, "quoi": ex.quoi,
            "pourquoi": ex.pourquoi, "regarder": ex.regarder,
            "reglages": {"duration": float(v["duration"]), "t_c": float(v["t_c"]), "densite": 1.0},
        })
    return out


def reglages() -> list[dict[str, Any]]:
    return [{"cle": c, "libelle": lab, "unite": u, "mini": lo, "maxi": hi, "pas": pas}
            for c, lab, u, lo, hi, pas in REGLAGES]


def controler(scenario: str, regl: Mapping[str, Any]) -> dict[str, float]:
    """Réglages bornés ; ValueError si le scénario ou un curseur est inconnu ou hors bornes."""
    if scenario not in _exemples():
        raise ValueError(f"scénario inconnu : {scenario}")
    propre: dict[str, float] = {}
    for cle, val in (regl or {}).items():
        if cle not in PAR_REGLAGE:
            raise ValueError(f"réglage inconnu : {cle}")
        _, lab, unite, lo, hi, _ = PAR_REGLAGE[cle]
        try:
            x = float(val)
        except (TypeError, ValueError) as e:
            raise ValueError(f"{lab} : nombre attendu") from e
        if not math.isfinite(x) or x < lo or x > hi:
            raise ValueError(f"{lab} : entre {lo:g} et {hi:g} {unite}")
        propre[cle] = x
    return propre


def parametres(scenario: str, regl: Mapping[str, float]) -> dict[str, Any]:
    """Paramètres du tableau de bord pour un scénario d'exemple et des réglages contrôlés."""
    d = _dash()
    base = d._base_config(d.DEFAULT_YAML)
    v0 = d._widget_defaults(base, None)
    ex = _exemples()[scenario]
    modifs = dict(ex.curseurs)
    if "densite" in regl:
        modifs["n_fish"] = float(modifs.get("n_fish", 1.0)) * float(regl["densite"])
    if "duration" in regl:
        modifs["duration"] = int(round(regl["duration"]))
    if "t_c" in regl:
        modifs["t_c"] = float(regl["t_c"])
    yaml_base = d.DEFAULT_YAML if d._resolve_yaml(d.DEFAULT_YAML) else ""
    return d._build_params(se._curseurs(v0, modifs), yaml_base, base)


def titre(scenario: str, regl: Mapping[str, float]) -> str:
    ex = _exemples()[scenario]
    morceaux = [ex.nom.split(" - ", 1)[-1]]
    if "duration" in regl:
        morceaux.append(f"{regl['duration']:g} j")
    if "t_c" in regl:
        morceaux.append(f"{regl['t_c']:g} °C")
    if "densite" in regl and abs(regl["densite"] - 1.0) > 1e-9:
        morceaux.append(f"densité × {regl['densite']:g}")
    return " · ".join(morceaux)


def tracabilite(scenario: str, regl: Mapping[str, float], params: Mapping[str, Any]) -> dict[str, Any]:
    from bftsim3 import admin, fiches
    top = params.get("top") or {}
    return {"empreinte_modele": fiches.empreinte_modele(), "version_code": admin.version_code(),
            "scenario": scenario, "reglages": dict(regl),
            "duree_j": float(top.get("duration_d") or 0.0),
            "calcule_le": datetime.now(timezone.utc).isoformat(timespec="seconds")}


# --------------------------------------------------------------------------- calcul
def _fini(x: Any) -> float | None:
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def series_journalieres(frame: Any) -> dict[str, list[list[float]]]:
    """Une valeur par jour et par série (min, max, moyenne ou dernière valeur du jour)."""
    import numpy as np
    jour = np.floor(frame["t"].to_numpy(dtype=float) + 1e-9).astype(int)
    # Le dernier instant (t = durée) forme à lui seul un « jour » d'un point : on l'écarte, sinon
    # son minimum ou son maximum d'un seul relevé fait un saut trompeur en fin de courbe.
    n = np.bincount(jour - jour.min()) if len(jour) else np.array([])
    if len(n) >= 2 and n[-1] < 0.5 * np.median(n):
        garder = jour < jour.max()
        frame, jour = frame[garder], jour[garder]
    out: dict[str, list[list[float]]] = {}
    for cle, col, agg, _, _ in SERIES:
        if col not in frame:
            continue
        g = frame[col].groupby(jour)
        s = {"min": g.min, "max": g.max, "moyenne": g.mean, "dernier": g.last}[agg]()
        out[cle] = [[int(j), round(float(v), 4)] for j, v in s.items() if math.isfinite(float(v))]
    return out


def executer(job: Mapping[str, Any], rapport: Any) -> dict[str, Any]:
    """Type de calcul « simulation » (appelé par ``jobs`` dans un processus à part)."""
    params = job["params"]
    rapport(0.05, "Simulation du cycle")
    data, cfgp = _dash()._simulate(dict(params), params["yaml"])
    if data["meta"]["nan"]:
        raise RuntimeError("simulation interrompue (valeurs non finies)")
    rapport(0.95, "Indicateurs")
    ind = {k: _fini(v) for k, v in cmp.indicateurs(data, cfgp).items()}
    return {"indicateurs": ind, "monnaie": cmp.monnaie_de(data) or "",
            "series": series_journalieres(data["frame"]),
            "tracabilite": dict(job.get("tracabilite") or {}),
            "duree_calcul_s": round(float(data["meta"].get("elapsed_s") or 0.0), 1)}


def soumettre(scenario: str, regl: Mapping[str, Any], par: str, path: Path | None = None) -> int:
    from bftsim3 import jobs
    propre = controler(scenario, regl)
    actives = [j for j in jobs.lister(par=par, type_=TYPE, path=path)
               if j["statut"] in jobs.STATUTS_ACTIFS]
    if len(actives) >= MAX_ACTIVES:
        raise OverflowError(f"déjà {len(actives)} simulations en cours : attendez qu'une finisse")
    params = parametres(scenario, propre)
    return jobs.soumettre(TYPE, titre(scenario, propre),
                          {"params": params, "scenario": scenario, "reglages": propre,
                           "tracabilite": tracabilite(scenario, propre, params)},
                          par=par, path=path)


def _resume(j: Mapping[str, Any]) -> dict[str, Any]:
    return {"id": int(j["id"]), "titre": str(j["titre"]), "statut": str(j["statut"]),
            "progression": float(j.get("progression") or 0.0), "message": str(j.get("message") or ""),
            "cree_le": str(j["cree_le"]), "fin": j.get("fin")}


def lister(par: str, path: Path | None = None) -> list[dict[str, Any]]:
    from bftsim3 import jobs
    return [_resume(j) for j in jobs.lister(par=par, type_=TYPE, limite=50, path=path)]


def lire(sid: int, par: str, path: Path | None = None) -> dict[str, Any] | None:
    """Simulation de ``par`` (None si elle n'existe pas ou appartient à quelqu'un d'autre)."""
    from bftsim3 import jobs
    j = jobs.lire(sid, path)
    if j is None or j["type"] != TYPE or j["cree_par"] != par:
        return None
    out = _resume(j)
    res = j.get("resultat") if j["statut"] == "termine" else None
    out["scenario"] = str(j["params"].get("scenario") or "")
    out["reglages"] = dict(j["params"].get("reglages") or {})
    out["tracabilite"] = dict(j["params"].get("tracabilite") or {})
    out["resultat"] = None if res is None else {
        "indicateurs": res["indicateurs"], "monnaie": res.get("monnaie") or "",
        "series": res["series"], "duree_calcul_s": res.get("duree_calcul_s")}
    if j["statut"] == "echec":
        out["message"] = out["message"].split("\n", 1)[0][:300]
    return out


def annuler(sid: int, par: str, path: Path | None = None) -> bool:
    from bftsim3 import jobs
    return lire(sid, par, path) is not None and jobs.annuler(sid, path)


def indicateurs_libelles(monnaie: str | None) -> list[dict[str, Any]]:
    """Libellés des indicateurs ; ``monnaie=None`` garde « ¤ » dans l'unité (l'app la remplace
    par la monnaie de chaque résultat)."""
    return [{"cle": k, "libelle": lab, "unite": u if monnaie is None else cmp.unite(u, monnaie or None),
             "chiffres": ch, "sens": sens} for k, lab, u, ch, sens in cmp.INDICATEURS]


def series_libelles() -> list[dict[str, str]]:
    return [{"cle": k, "libelle": lab, "unite": u} for k, _, _, lab, u in SERIES]


def comparer(a: Mapping[str, Any], b: Mapping[str, Any]) -> dict[str, Any]:
    """Écarts de B à A pour chaque indicateur (mêmes règles que ``comparaison``)."""
    ra, rb = a["resultat"], b["resultat"]
    monnaie = cmp.monnaie_commune([ra.get("monnaie") or "", rb.get("monnaie") or ""])
    nan = float("nan")
    ia = {k: (nan if v is None else v) for k, v in ra["indicateurs"].items()}
    ib = {k: (nan if v is None else v) for k, v in rb["indicateurs"].items()}
    ignorer = () if monnaie is not None else cmp.MONETAIRES
    best = cmp.meilleur([("a", ia), ("b", ib)], ignorer=ignorer)
    df = cmp.tableau_indicateurs([("a", ia), ("b", ib)], monnaie)
    lignes = []
    for (cle, lab, u, ch, sens), (_, r) in zip(cmp.INDICATEURS, df.iterrows(), strict=True):
        lignes.append({"cle": cle, "libelle": lab, "unite": cmp.unite(u, monnaie),
                       "chiffres": ch, "sens": sens, "a": _fini(r["a"]), "b": _fini(r["b"]),
                       "ecart_pct": _fini(r["écart b (%)"]), "meilleur": best.get(cle)})
    return {"a": int(a["id"]), "b": int(b["id"]), "titre_a": a["titre"], "titre_b": b["titre"],
            "monnaie": monnaie or "", "lignes": lignes}


def csv_simulation(s: Mapping[str, Any]) -> str:
    """Séries journalières en format long, avec la traçabilité sur chaque ligne (X18)."""
    t = s.get("tracabilite") or {}
    libs = {x["cle"]: x for x in series_libelles()}
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(("simulation", "scenario", "j", "variable", "valeur", "unite",
                "empreinte_modele", "version_code", "reglages"))
    regl = ";".join(f"{k}={v:g}" for k, v in sorted((t.get("reglages") or {}).items()))
    for cle, points in (s["resultat"] or {}).get("series", {}).items():
        for j, v in points:
            w.writerow((s["id"], t.get("scenario", ""), j, cle, v, libs.get(cle, {}).get("unite", ""),
                        t.get("empreinte_modele", ""), t.get("version_code", ""), regl))
    return buf.getvalue()


# --------------------------------------------------------------------------- essais (X13)
def moyennes_bassins(d: Mapping[str, Any], variable: str, bassins: Sequence[str],
                     j_debut: int, j_fin: int) -> dict[str, float | None]:
    """Moyenne de ``variable`` par bassin (alias) sur les jours ``j_debut..j_fin`` compris."""
    par_alias = {b["alias"]: b for f in d["fermes"] for b in f["bassins"]}
    out: dict[str, float | None] = {}
    for alias in bassins:
        b = par_alias.get(alias)
        vals = [] if b is None else [
            float(jr["mesures"][variable]) for jr in b["jours"]
            if j_debut <= int(jr["j"]) <= j_fin and jr["mesures"].get(variable) is not None]
        out[alias] = sum(vals) / len(vals) if vals else None
    return out


def analyse(temoin: Sequence[float], traite: Sequence[float]) -> dict[str, Any]:
    """Moyennes, écarts-types, différence (traité − témoin) et intervalle de Welch à 95 %.

    Il faut au moins deux bassins par groupe pour l'intervalle ; sinon il reste vide."""
    from scipy import stats

    def groupe(x: Sequence[float]) -> dict[str, Any]:
        n = len(x)
        m = sum(x) / n if n else None
        sd = (math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1)) if n >= 2 and m is not None else None)
        return {"n": n, "moyenne": m, "ecart_type": sd}

    gt, gx = groupe(list(temoin)), groupe(list(traite))
    out: dict[str, Any] = {"temoin": gt, "traite": gx, "difference": None, "difference_pct": None,
                           "ic95": None, "p": None, "ddl": None}
    if gt["moyenne"] is None or gx["moyenne"] is None:
        return out
    diff = gx["moyenne"] - gt["moyenne"]
    out["difference"] = diff
    if abs(gt["moyenne"]) > 1e-12:
        out["difference_pct"] = 100.0 * diff / abs(gt["moyenne"])
    if gt["n"] >= 2 and gx["n"] >= 2:
        vt, vx = gt["ecart_type"] ** 2 / gt["n"], gx["ecart_type"] ** 2 / gx["n"]
        se_ = math.sqrt(vt + vx)
        if se_ > 0:
            ddl = (vt + vx) ** 2 / (vt ** 2 / (gt["n"] - 1) + vx ** 2 / (gx["n"] - 1))
            q = float(stats.t.ppf(0.975, ddl))
            out["ic95"] = [diff - q * se_, diff + q * se_]
            out["p"] = float(2 * stats.t.sf(abs(diff / se_), ddl))
            out["ddl"] = ddl
    return out


# --------------------------------------------------------------------------- stratégie (X17)
def strategie() -> dict[str, Any]:
    """Coût par kg de chaque système, avec les données enregistrées de la page Stratégie et la
    référence par défaut (mêmes appels que le tableau de bord)."""
    from bftsim3 import strategie as st
    reg, quand, _par = st.charger()
    ref = st.REF_DEFAUT
    u = st.par_kg(ref, reg["indices"])
    cpk = st.couts_par_kg(u, reg, ref)
    systemes = []
    for s in st.SYSTEMES:
        c = cpk[s]
        systemes.append({
            "systeme": s, "nom": st.NOMS[s], "total": _fini(c["total"]) or 0.0,
            "invest_kg_an": _fini(c.get("invest_kg_an")) or 0.0,
            "postes": [{"poste": p, "montant": _fini(v) or 0.0}
                       for p, v in sorted(c["postes"].items(), key=lambda kv: -float(kv[1]))
                       if _fini(v)],
            "fcr": _fini(u[s]["fcr"]), "survie": _fini(u[s]["survie"]),
            "kg_m3_cycle": _fini(u[s]["kg_m3_cycle"]),
        })
    return {"monnaie": "DA", "mis_a_jour": quand or "", "reference": {
        "volume_m3": ref.volume_m3, "duree_j": ref.duree_j, "poids_initial_g": ref.poids_initial_g},
        "systemes": systemes}


# --------------------------------------------------------------------------- références (X14)
REFERENCES_MD = Path(__file__).resolve().parent.parent / "REFERENCES.md"
_NUMERO = re.compile(r"^(\s*)\d+\.\s+(.*)$")


def _blocs(texte: str) -> list[tuple[str, str, list[str]]]:
    """(section, sous-section, lignes) de chaque élément numéroté, lignes suivantes comprises."""
    out: list[tuple[str, str, list[str]]] = []
    section = sous = ""
    cour: list[str] | None = None
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            section, sous, cour = ligne[3:].strip(), "", None
        elif ligne.startswith("### "):
            sous, cour = ligne[4:].strip(), None
        elif (m := _NUMERO.match(ligne)) and not m.group(1):
            cour = [m.group(2)]
            out.append((section, sous, cour))
        elif cour is not None and (ligne.startswith(" ") or not ligne.strip()):
            if ligne.strip():
                cour.append(ligne)
        else:
            cour = None
    return out


def references(chemin: Path | None = None) -> list[dict[str, Any]]:
    """Sources numérotées de REFERENCES.md : section, titre en gras, précision, apports, lien."""
    out: list[dict[str, Any]] = []
    for section, sous, lignes in _blocs((chemin or REFERENCES_MD).read_text(encoding="utf-8")):
        tete: list[str] = []
        apports: list[str] = []
        retrait = -1                       # retrait du dernier « - » : la suite est plus à droite
        for ligne in lignes:
            s = ligne.strip()
            r = len(ligne) - len(ligne.lstrip())
            if s.startswith("- "):
                apports.append(s[2:])
                retrait = r
            elif apports and r > retrait:
                apports[-1] += " " + s
            else:
                tete.append(s)
                retrait = 10 ** 6 if apports else -1
        entete = " ".join(tete)
        liens = re.findall(r"<(https?://[^>]+)>", " ".join(lignes))
        entete = re.sub(r"<https?://[^>]+>", "", entete).strip()
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)$", entete)
        titre, reste = (m.group(1), m.group(2)) if m else (entete, "")
        reste = reste.replace("*à vérifier*", "").strip(" ,:")
        out.append({"id": f"r{len(out) + 1}", "section": section, "sous_section": sous,
                    "titre": titre.strip().rstrip("."), "precision": reste.replace("*", ""),
                    "apports": [a.replace("**", "").replace("*", "") for a in apports],
                    "lien": liens[0] if liens else None,
                    "a_verifier": "à vérifier" in " ".join(lignes)})
    return out
