"""Stratégie nationale : passer d'un bassin au pays (tonnes, usines d'aliment, alevins, GWh, eau, DA).

Les entrées par kg de chaque système viennent de :mod:`bftsim3.systemes` (biofloc : résultat
enregistré ; RAS et étang : indices de conversion et formules publiés). Les chiffres nationaux
(production, objectifs, prix, prime…) sont modifiables par l'administrateur et enregistrés dans
la base (table ``strategie``) ; tout est recalculé à chaque modification.

Valeurs de départ et sources : ``etudes/algerie/FEUILLE_DE_ROUTE_ALGERIE.md``.
"""

from __future__ import annotations

import copy
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from bftsim3 import store, systemes as S

SYSTEMES = ("biofloc", "ras_aere", "ras_non_aere", "etang_aere", "etang_non_aere")
NOMS = {"biofloc": "Biofloc sous serre", "ras_aere": "RAS aéré", "ras_non_aere": "RAS non aéré",
        "etang_aere": "Étang ou bassin agricole aéré", "etang_non_aere": "Étang non aéré"}
ETANGS = ("etang_aere", "etang_non_aere")

# Scénario biofloc par défaut du simulateur (180 j, 10 → 651 g), utilisé sans résultat choisi.
REF_DEFAUT = S.Reference(volume_m3=100.0, duree_j=180.0, poids_initial_g=10.0,
                         poids_final_g=651.44, biomasse_initiale_kg=56.0,
                         biomasse_finale_kg=3514.03, aliment_kg=3617.43,
                         kwh=15398.61, eau_m3=232.74, survie=0.963)

# Chaque paramètre : (libellé, valeur, unité, source ou « hypothèse »).
PARAMETRES: dict[str, tuple[str, float, str, str]] = {
    "production_actuelle_t": ("Production actuelle", 7_000, "t/an",
                              "Ministère, tilapia 2023 (d'autres articles : 250 à 500 t)"),
    "objectif_court_t": ("Objectif à court terme", 20_000, "t/an", "APS, mai 2026 : plus de 20 000 t en 2027"),
    "annee_court": ("Année de l'objectif court", 2027, "", "APS, mai 2026"),
    "objectif_long_t": ("Objectif à long terme", 40_000, "t/an",
                        "Ministre, oct. 2024 : 40 000 t en eau douce en 2030"),
    "annee_long": ("Année de l'objectif long", 2030, "", "Ministre, oct. 2024"),
    "prix_vente_da_kg": ("Prix de vente", 650, "DA/kg", "Ministère 2024 : 600 à 700 DA/kg"),
    "prime_da_kg": ("Prime à la production", 50, "DA/kg", "Prime tilapia depuis janvier 2024"),
    "prix_aliment_da_kg": ("Prix de l'aliment", 170, "DA/kg", "Article ancien : hypothèse à actualiser"),
    "prix_kwh_da": ("Prix de l'électricité", 4.68, "DA/kWh",
                    "GlobalPetrolPrices, non officiel : hypothèse"),
    "prix_eau_da_m3": ("Prix de l'eau pompée", 0.0, "DA/m³", "Hypothèse (0 = forage de la ferme)"),
    "prix_alevin_da": ("Prix d'un alevin", 0.0, "DA", "Hypothèse (0 = non compté)"),
    "capacite_usine_t": ("Capacité d'une usine d'aliment", 6_000, "t/an",
                         "Usine d'Aïn Oussara, 6 000 t/an annoncées"),
    "habitants_m": ("Population", 47.0, "millions", "Hypothèse (ordre de grandeur)"),
}

CYCLES_DEFAUT = {"biofloc": 2.0, "ras_aere": 2.0, "ras_non_aere": 2.0,
                 "etang_aere": 1.0, "etang_non_aere": 1.0}

MIXES_DEFAUT: dict[str, dict[str, float]] = {
    "A. Étangs et bassins agricoles d'abord": {"biofloc": 20, "ras_aere": 10, "ras_non_aere": 0,
                                               "etang_aere": 70, "etang_non_aere": 0},
    "B. Équilibré": {"biofloc": 30, "ras_aere": 20, "ras_non_aere": 0,
                     "etang_aere": 50, "etang_non_aere": 0},
    "C. Intensif (bassins fermés)": {"biofloc": 40, "ras_aere": 40, "ras_non_aere": 0,
                                     "etang_aere": 20, "etang_non_aere": 0},
}

SOURCES_DEFAUT: list[dict[str, str]] = [
    {"sujet": "Production de tilapia",
     "info": "Environ 7 000 t en 2023 selon le ministère ; d'autres articles disent 250 t ou 500 t",
     "lien": "https://www.algerie360.com/le-prix-du-tilapia-ne-depassera-pas-700-da-kg-voici-les-ambitions-du-ministere-de-la-peche-2024/"},
    {"sujet": "Objectif 2027", "info": "Plus de 20 000 t de poisson d'élevage par an",
     "lien": "https://www.aps.dz/en/economy/agriculture-fisheries/mp5hxt5z-aquaculture-algeria-targets-20-000-ton-fish-output-by-2027"},
    {"sujet": "Objectif 2030", "info": "40 000 t en eau douce sur 200 000 t de produits halieutiques",
     "lien": "https://www.algerie-eco.com/2024/10/27/lalgerie-vise-a-doubler-sa-production-halieutique-dici-2030/"},
    {"sujet": "Plan tilapia 2025", "info": "4 000 t de tilapia en 3 ans, 45 millions d'alevins, 13 wilayas",
     "lien": "https://algerie-eco.com/2025/11/05/aquaculture-un-plan-pour-produire-4-000-tonnes-de-tilapia-et-45-millions-dalevins/"},
    {"sujet": "Prime", "info": "50 DA par kg de tilapia produit depuis janvier 2024",
     "lien": "https://algeriebrevesnews.dz/peche-de-tilapia-aide-de-letat-de-50-da-au-kilo-a-partir-de-janvier/"},
    {"sujet": "Prix et aliment", "info": "Tilapia 500 à 550 DA/kg ; aliment local 170 DA/kg (article ancien)",
     "lien": "https://www.lexpressiondz.com/nationale/le-tilapia-s-invite-dans-nos-assiettes-363949"},
    {"sujet": "Usine d'aliment d'Ouargla", "info": "Unité de Hassi Ben Abdallah attendue fin 2026",
     "lien": "https://algerie-eco.com/2026/11/06/ouargla-lunite-de-production-daliments-de-poissons-operationnelle-avant-fin-2026/"},
    {"sujet": "Eau chaude du Sud", "info": "Nappe albienne à 30-70 °C ; environ 1 500 t/an à Ghardaïa et Ouargla (ancien)",
     "lien": "https://www.worldenergy.org/assets/images/imported/2013/10/WER_2013_9_Geothermal.pdf"},
    {"sujet": "Pisciculture intégrée", "info": "Tilapia dans les bassins d'irrigation des palmeraies (FAO)",
     "lien": "https://openknowledge.fao.org/server/api/core/bitstreams/67ca9d4a-83cc-4e9b-aa09-fefbccf904f7/content"},
    {"sujet": "Électricité", "info": "Environ 4,7 DA/kWh entreprises (non officiel) ; barème CREG 2021",
     "lien": "https://creg.gov.dz/wp-content/uploads/2021/11/Tarif-BT-BP-FR.pdf"},
    {"sujet": "Consommation", "info": "2,4 à 7 kg de poisson par habitant et par an selon les estimations",
     "lien": "https://fr.wikipedia.org/wiki/P%C3%AAche_en_Alg%C3%A9rie"},
]

FEUILLE_DEFAUT: list[dict[str, str]] = [
    {"phase": "0. Base fiable", "quand": "1er semestre 2027",
     "actions": "Recenser les fermes actives et leur production réelle ; relever prix au producteur et prix de l'aliment",
     "indicateur": "Production 2026 mesurée, pas annoncée"},
    {"phase": "1. Fermes pilotes", "quand": "2027",
     "actions": "Trois fermes suivies chaque semaine dans l'app : bassin agricole aéré au Sud, biofloc sous serre au Nord, RAS",
     "indicateur": "Indice de conversion, survie, kWh/kg et m³/kg réels"},
    {"phase": "2. Aliment et alevins", "quand": "2027-2028",
     "actions": "Mettre en service les usines d'aliment ; écloseries régionales",
     "indicateur": "Tonnes d'aliment local et alevins livrés"},
    {"phase": "3. Choix de la stratégie", "quand": "fin 2027",
     "actions": "Choisir A, B ou C selon les pilotes et le coût d'investissement",
     "indicateur": "Coût complet par kg dans chaque système"},
    {"phase": "4. Montée en charge", "quand": "2028-2030",
     "actions": "Étangs et bassins aérés, bassins fermés, formation, crédit et prime liés à la production mesurée",
     "indicateur": "Tonnes produites chaque année"},
    {"phase": "5. Marché", "quand": "dès 2027",
     "actions": "Circuits de vente, transformation (filets), suivi du prix au consommateur",
     "indicateur": "Prix moyen et invendus"},
]


def defaut() -> dict[str, Any]:
    """Réglages de départ (copie modifiable)."""
    return {
        "parametres": {k: v[1] for k, v in PARAMETRES.items()},
        "cycles": dict(CYCLES_DEFAUT),
        "mixes": copy.deepcopy(MIXES_DEFAUT),
        "indices": dict(S.INDICE_DEFAUT),
        "sources": copy.deepcopy(SOURCES_DEFAUT),
        "feuille": copy.deepcopy(FEUILLE_DEFAUT),
    }


def completer(r: Mapping[str, Any] | None) -> dict[str, Any]:
    """Réglages enregistrés, complétés par les valeurs de départ pour ce qui manque."""
    d = defaut()
    for k, v in (r or {}).items():
        if k in ("parametres", "cycles", "indices") and isinstance(v, Mapping):
            d[k].update({kk: vv for kk, vv in v.items() if kk in d[k]})
        elif k in ("mixes", "sources", "feuille") and v:
            d[k] = copy.deepcopy(v)
    d["indices"] = {s: i for s, i in d["indices"].items()
                    if i in {x.id for x in S.INDICES}} or dict(S.INDICE_DEFAUT)
    return d


# --------------------------------------------------------------------------- stockage
_SCHEMA = """
CREATE TABLE IF NOT EXISTS strategie (
    id           INTEGER PRIMARY KEY CHECK (id = 1),
    donnees      TEXT NOT NULL,
    modifie_le   TEXT NOT NULL,
    modifie_par  TEXT NOT NULL DEFAULT ''
);
"""


def charger(path: Path | None = None) -> tuple[dict[str, Any], str, str]:
    """(réglages, modifié le, modifié par) ; valeurs de départ si rien n'est enregistré."""
    with store.connexion(path) as con:
        con.executescript(_SCHEMA)
        row = con.execute("SELECT donnees, modifie_le, modifie_par FROM strategie WHERE id = 1").fetchone()
    if row is None:
        return defaut(), "", ""
    try:
        return completer(json.loads(row["donnees"])), row["modifie_le"], row["modifie_par"]
    except (ValueError, TypeError):
        return defaut(), "", ""


def enregistrer(r: Mapping[str, Any], par: str = "", path: Path | None = None) -> None:
    quand = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with store.connexion(path) as con:
        con.executescript(_SCHEMA)
        con.execute("INSERT INTO strategie (id, donnees, modifie_le, modifie_par) VALUES (1, ?, ?, ?) "
                    "ON CONFLICT(id) DO UPDATE SET donnees = excluded.donnees, "
                    "modifie_le = excluded.modifie_le, modifie_par = excluded.modifie_par",
                    (json.dumps(completer(r), ensure_ascii=False), quand, par))


def reinitialiser(path: Path | None = None) -> None:
    with store.connexion(path) as con:
        con.executescript(_SCHEMA)
        con.execute("DELETE FROM strategie WHERE id = 1")


# --------------------------------------------------------------------------- calculs
def par_kg(ref: S.Reference, indices: Mapping[str, str] | None = None,
           hyp: S.Hypotheses | None = None, k: int = 1) -> dict[str, dict[str, float]]:
    """Entrées par kg récolté pour chaque système (k : 0 bas, 1 central, 2 haut)."""
    res = S.calculer(ref, hyp, k=k, choix=indices)
    out = {}
    for s in SYSTEMES:
        r = res[s]
        d = max(1e-9, r.densite_kg_m3)
        out[s] = {"aliment": r.aliment_kg_m3 / d, "kwh": r.kwh_m3 / d, "eau": r.eau_m3_m3 / d,
                  "kg_m3_cycle": d, "survie": r.survie, "fcr": float(r.details.get("fcr", 0.0)),
                  "rdt_t_ha": r.rendement_t_ha or 0.0}
    return out


def besoins(tonnes: float, mix: Mapping[str, float], unites: Mapping[str, Mapping[str, float]],
            reg: Mapping[str, Any], ref: S.Reference, k: int = 1,
            hyp: S.Hypotheses | None = None) -> dict[str, float]:
    """Besoins annuels pour produire ``tonnes`` de plus par an avec la répartition ``mix`` (%)."""
    p, cyc = reg["parametres"], reg["cycles"]
    prof = (hyp or S.Hypotheses()).profondeur_etang[k]
    total = sum(max(0.0, float(v)) for v in mix.values()) or 1.0
    poids_kg = max(1e-6, ref.poids_final_g / 1000.0)
    t = dict.fromkeys(("aliment_t", "gwh", "eau_mm3", "volume_m3", "surface_ha", "alevins_m"), 0.0)
    t["par_systeme"] = {}
    for s in SYSTEMES:
        part = max(0.0, float(mix.get(s, 0.0))) / total
        if part <= 0:
            continue
        kg, u = tonnes * 1000.0 * part, unites[s]
        vol = kg / u["kg_m3_cycle"] / max(0.1, float(cyc.get(s, 1.0)))
        ligne = {"tonnes": kg / 1000, "aliment_t": kg * u["aliment"] / 1000, "gwh": kg * u["kwh"] / 1e6,
                 "eau_mm3": kg * u["eau"] / 1e6, "alevins_m": kg / poids_kg / max(0.05, u["survie"]) / 1e6}
        if s in ETANGS:
            ligne["surface_ha"] = vol / (prof * 10_000)
        else:
            ligne["volume_m3"] = vol
        t["par_systeme"][s] = ligne
        for c, x in ligne.items():
            if c != "tonnes":
                t[c] += x
    kg_tot = max(1e-9, tonnes * 1000)
    t["usines"] = t["aliment_t"] / max(1.0, float(p["capacite_usine_t"]))
    t["cout_aliment_mda"] = t["aliment_t"] * 1000 * p["prix_aliment_da_kg"] / 1e9
    t["cout_elec_mda"] = t["gwh"] * 1e6 * p["prix_kwh_da"] / 1e9
    t["cout_eau_mda"] = t["eau_mm3"] * 1e6 * p["prix_eau_da_m3"] / 1e9
    t["cout_alevins_mda"] = t["alevins_m"] * 1e6 * p["prix_alevin_da"] / 1e9
    t["ventes_mda"] = kg_tot * p["prix_vente_da_kg"] / 1e9
    t["prime_mda"] = kg_tot * p["prime_da_kg"] / 1e9
    couts = t["cout_aliment_mda"] + t["cout_elec_mda"] + t["cout_eau_mda"] + t["cout_alevins_mda"]
    t["cout_kg"] = couts * 1e9 / kg_tot
    t["reste_kg"] = p["prix_vente_da_kg"] - t["cout_kg"]
    return t


def trajectoire(reg: Mapping[str, Any]) -> list[tuple[int, float]]:
    """Tonnes visées par an : droite de la production actuelle à l'objectif court, puis au long."""
    p = reg["parametres"]
    a0 = int(p["annee_court"]) - 1
    pts = [(a0, p["production_actuelle_t"]), (int(p["annee_court"]), p["objectif_court_t"]),
           (int(p["annee_long"]), p["objectif_long_t"])]
    out = []
    for (a1, t1), (a2, t2) in zip(pts, pts[1:]):
        for a in range(a1, a2):
            out.append((a, t1 + (t2 - t1) * (a - a1) / max(1, a2 - a1)))
    out.append(pts[-1])
    return out


def fourchette_aliment(tonnes: float, mix: Mapping[str, float], ref: S.Reference) -> tuple[float, float]:
    """Aliment (t/an) avec les indices publiés les plus bas puis les plus hauts de chaque système."""
    fam = {"ras_aere": "ras", "ras_non_aere": "ras", "etang_aere": "etang_aere",
           "etang_non_aere": "etang_non_aere"}
    total = sum(max(0.0, float(v)) for v in mix.values()) or 1.0
    lo = hi = 0.0
    for s in SYSTEMES:
        part = max(0.0, float(mix.get(s, 0.0))) / total
        if s == "biofloc":
            a = b = ref.fcr
        else:
            f = [i.fcr for i in S.INDICES if i.systeme == fam[s]]
            a, b = min(f), max(f)
        lo += tonnes * part * a
        hi += tonnes * part * b
    return lo, hi
