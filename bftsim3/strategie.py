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
    "capacite_usine_t": ("Capacité d'une usine d'aliment", 6_000, "t/an",
                         "Usine d'Aïn Oussara, 6 000 t/an annoncées"),
    "habitants_m": ("Population", 47.0, "millions", "Hypothèse (ordre de grandeur)"),
    "taux_interet_pct": ("Taux d'intérêt du crédit d'investissement", 6.0, "%/an",
                         "Hypothèse (taux bancaire courant ; 0 pour un prêt ANADE non rémunéré)"),
    "entretien_pct": ("Entretien et réparations", 2.0, "% de l'investissement par an",
                      "Hypothèse (valeur courante des budgets d'élevage)"),
    "salaire_mensuel_da": ("Salaire mensuel d'un ouvrier", 36_000, "DA/mois",
                           "Hypothèse : 1,5 × SNMG ; SNMG 24 000 DA depuis janvier 2026 (décret 26-01)"),
    "charges_sociales_pct": ("Charges sociales de l'employeur", 26.0, "% du salaire",
                             "CNAS, part patronale"),
}

# Ancien emplacement des prix (réglages enregistrés avant les coûts détaillés).
_ANCIENS_PRIX = {"prix_aliment_da_kg": "aliment", "prix_kwh_da": "kwh", "prix_eau_da_m3": "eau",
                 "prix_alevin_da": "alevins"}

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

# --------------------------------------------------------------------------- coûts détaillés
# Postes dont la quantité par kg vient du calcul (aliment, kWh, eau, alevins) : seul le prix
# se saisit, un par système. Statut : « source » (chiffre publié), « hypothèse » ou « à renseigner ».
POSTES_CALCULES: dict[str, tuple[str, str]] = {
    "aliment": ("Aliment", "DA/kg"),
    "kwh": ("Électricité", "DA/kWh"),
    "eau": ("Eau pompée", "DA/m³"),
    "alevins": ("Alevins", "DA/alevin"),
}

PRIX_CALCULES_DEFAUT: dict[str, dict[str, Any]] = {
    "aliment": {"prix": dict.fromkeys(SYSTEMES, 170.0), "statut": "hypothèse",
                "source": "Aliment local 170 DA/kg (L'Expression, article ancien) ; aucun prix 2025 publié "
                          "trouvé : demander un devis à l'ONAB ou aux usines"},
    "kwh": {"prix": dict.fromkeys(SYSTEMES, 4.68), "statut": "hypothèse",
            "source": "Environ 4,7 DA/kWh entreprises (GlobalPetrolPrices, non officiel) ; barème CREG 2021"},
    "eau": {"prix": dict.fromkeys(SYSTEMES, 0.0), "statut": "hypothèse",
            "source": "0 = forage de la ferme (seul le pompage, déjà compté en kWh) ; mettre le prix si l'eau est achetée"},
    "alevins": {"prix": dict.fromkeys(SYSTEMES, 10.0), "statut": "source",
                "source": "10 DA l'alevin (responsable du secteur, L'Expression, ancien) ; une annonce "
                          "EspaceAgro propose 40 DA : à vérifier auprès des écloseries"},
}

# Comment la quantité d'un autre intrant est donnée.
BASES: dict[str, str] = {
    "par_kg_aliment": "par kg d'aliment",
    "par_kg_poisson": "par kg de poisson récolté",
    "par_m3_cycle": "par m³ d'eau et par cycle",
    "par_ha_cycle": "par ha et par cycle (étangs)",
}
STATUTS = ("source", "hypothèse", "à renseigner")


def _q(**kw: float) -> dict[str, float]:
    return {s: float(kw.get(s, 0.0)) for s in SYSTEMES}


INTRANTS_DEFAUT: list[dict[str, Any]] = [
    {"nom": "Mélasse (source de carbone)", "unite": "kg", "prix": 40.0, "base": "par_kg_aliment",
     "q": _q(biofloc=0.37), "statut": "hypothèse",
     "source": "Quantité : environ 0,37 kg par kg d'aliment pour passer le rapport C/N de 7 à 15 "
               "(Panigrahi et al. 2019, d'après Avnimelech 2009). Prix : hypothèse, aucun prix algérien publié"},
    {"nom": "Bicarbonate de sodium", "unite": "kg", "prix": 100.0, "base": "par_kg_aliment",
     "q": _q(biofloc=0.13, ras_aere=0.25, ras_non_aere=0.25), "statut": "hypothèse",
     "source": "RAS : 0,25 kg par kg d'aliment (règle de Timmons et al., citée par World Aquaculture 2018). "
               "Biofloc : environ la moitié (Ebeling et al. 2006 : 3,57 au lieu de 7,05 g d'alcalinité par g "
               "d'azote). Prix : hypothèse"},
    {"nom": "Chaux agricole", "unite": "kg", "prix": 15.0, "base": "par_ha_cycle",
     "q": _q(etang_aere=1000, etang_non_aere=1000), "statut": "hypothèse",
     "source": "1 t/ha par cycle : dose courante, à ajuster selon l'analyse du sol (Wurts et Masser, SRAC 4100). "
               "Prix : hypothèse"},
    {"nom": "Fumier de volaille", "unite": "kg", "prix": 5.0, "base": "par_ha_cycle",
     "q": _q(etang_non_aere=866), "statut": "hypothèse",
     "source": "866 kg/ha par cycle (enquête 2010 en Thaïlande, indice « étang fumé » de la comparaison). "
               "Prix : hypothèse"},
    {"nom": "Probiotiques", "unite": "kg", "prix": 0.0, "base": "par_m3_cycle", "q": _q(),
     "statut": "à renseigner", "source": "Dose et prix du fournisseur"},
    {"nom": "Oxygène pur", "unite": "kg", "prix": 0.0, "base": "par_kg_aliment", "q": _q(),
     "statut": "à renseigner", "source": "Seulement si l'élevage en utilise (RAS à forte densité)"},
    {"nom": "Sel", "unite": "kg", "prix": 0.0, "base": "par_m3_cycle", "q": _q(),
     "statut": "à renseigner", "source": "Traitements ponctuels"},
    {"nom": "Soins vétérinaires et traitements", "unite": "DA", "prix": 1.0, "base": "par_kg_poisson",
     "q": _q(), "statut": "à renseigner", "source": "Montant en DA par kg récolté"},
    {"nom": "Glace, emballage et transport", "unite": "DA", "prix": 1.0, "base": "par_kg_poisson",
     "q": _q(), "statut": "à renseigner", "source": "Montant en DA par kg vendu"},
]

# Investissement : montant par kg de capacité annuelle, par m³ de bassin ou par ha d'étang.
UNITES_INVEST: dict[str, str] = {"kg_an": "DA par kg/an de capacité", "m3": "DA par m³ de bassin",
                                 "ha": "DA par ha d'étang"}
_MALAWI = ("Étude d'une ferme de 800 t/an (Global Seafood Alliance, « Optimizing tilapia biofloc "
           "technology systems, part 3 ») : biofloc 2,73 $, étang 2,86 $, RAS 2,89 $ par kg de capacité "
           "annuelle, convertis à 138 DA/$ (hypothèse)")
FIXES_DEFAUT: dict[str, dict[str, Any]] = {
    "biofloc": {"invest": 377.0, "unite": "kg_an", "duree_ans": 10.0, "t_par_ouvrier": 13.0,
                "statut": "source", "source": _MALAWI + " ; serre non comprise. Ouvriers : 13 t par "
                "personne et par an (FAO, élevage en raceways, hypothèse transposée)"},
    "ras_aere": {"invest": 399.0, "unite": "kg_an", "duree_ans": 10.0, "t_par_ouvrier": 13.0,
                 "statut": "source", "source": _MALAWI + ". Un fabricant annonce 10 à 12 € par kg/an "
                 "pour un RAS. Ouvriers : FAO, hypothèse transposée"},
    "ras_non_aere": {"invest": 399.0, "unite": "kg_an", "duree_ans": 10.0, "t_par_ouvrier": 13.0,
                     "statut": "hypothèse", "source": "Comme le RAS aéré"},
    "etang_aere": {"invest": 20_000_000.0, "unite": "ha", "duree_ans": 20.0, "t_par_ouvrier": 10.0,
                   "statut": "source", "source": "Relizane : 2 ha de bassins pour 40 millions de DA, 100 t/an "
                   "annoncées (Agroligne). Ouvriers : hypothèse"},
    "etang_non_aere": {"invest": 20_000_000.0, "unite": "ha", "duree_ans": 20.0, "t_par_ouvrier": 5.0,
                       "statut": "hypothèse", "source": "Même terrassement qu'à Relizane ; ouvriers : hypothèse"},
}


def defaut() -> dict[str, Any]:
    """Réglages de départ (copie modifiable)."""
    return {
        "parametres": {k: v[1] for k, v in PARAMETRES.items()},
        "cycles": dict(CYCLES_DEFAUT),
        "mixes": copy.deepcopy(MIXES_DEFAUT),
        "indices": dict(S.INDICE_DEFAUT),
        "sources": copy.deepcopy(SOURCES_DEFAUT),
        "feuille": copy.deepcopy(FEUILLE_DEFAUT),
        "prix_calcules": copy.deepcopy(PRIX_CALCULES_DEFAUT),
        "intrants": copy.deepcopy(INTRANTS_DEFAUT),
        "fixes": copy.deepcopy(FIXES_DEFAUT),
    }


def completer(r: Mapping[str, Any] | None) -> dict[str, Any]:
    """Réglages enregistrés, complétés par les valeurs de départ pour ce qui manque."""
    d = defaut()
    for k, v in (r or {}).items():
        if k in ("parametres", "cycles", "indices") and isinstance(v, Mapping):
            d[k].update({kk: vv for kk, vv in v.items() if kk in d[k]})
        elif k in ("mixes", "sources", "feuille") and v:
            d[k] = copy.deepcopy(v)
        elif k == "intrants" and isinstance(v, list):
            d[k] = [_intrant(x) for x in v if isinstance(x, Mapping) and str(x.get("nom") or "").strip()]
        elif k in ("prix_calcules", "fixes") and isinstance(v, Mapping):
            for cle, val in v.items():
                if cle in d[k] and isinstance(val, Mapping):
                    for c2, x in val.items():
                        if isinstance(d[k][cle].get(c2), dict) and isinstance(x, Mapping):
                            d[k][cle][c2].update({s: float(y) for s, y in x.items() if s in SYSTEMES})
                        elif c2 in d[k][cle]:
                            d[k][cle][c2] = x
    # Réglages enregistrés avant les coûts détaillés : un seul prix par poste.
    anciens = (r or {}).get("parametres") or {}
    if "prix_calcules" not in (r or {}):
        for vieux, poste in _ANCIENS_PRIX.items():
            if vieux in anciens:
                d["prix_calcules"][poste]["prix"] = dict.fromkeys(SYSTEMES, float(anciens[vieux]))
    d["indices"] = {s: i for s, i in d["indices"].items()
                    if i in {x.id for x in S.INDICES}} or dict(S.INDICE_DEFAUT)
    return d


def _intrant(x: Mapping[str, Any]) -> dict[str, Any]:
    """Ligne d'intrant nettoyée (valeurs manquantes à 0, base et statut connus)."""
    def f(v: Any) -> float:
        try:
            v = float(v)
            return v if v == v and abs(v) != float("inf") else 0.0
        except (TypeError, ValueError):
            return 0.0
    q = x.get("q") if isinstance(x.get("q"), Mapping) else {}
    return {"nom": str(x.get("nom") or "").strip(), "unite": str(x.get("unite") or ""),
            "prix": max(0.0, f(x.get("prix"))),
            "base": x.get("base") if x.get("base") in BASES else "par_kg_poisson",
            "q": {s: max(0.0, f(q.get(s))) for s in SYSTEMES},
            "statut": x.get("statut") if x.get("statut") in STATUTS else "hypothèse",
            "source": str(x.get("source") or "")}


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


def annuite(taux_pct: float, duree_ans: float) -> float:
    """Part de l'investissement à payer chaque année (remboursement et intérêts)."""
    n, r = max(1.0, float(duree_ans)), max(0.0, float(taux_pct)) / 100.0
    return 1.0 / n if r <= 0 else r / (1.0 - (1.0 + r) ** -n)


def capacite_kg_an(s: str, unites: Mapping[str, Mapping[str, float]], reg: Mapping[str, Any],
                   hyp: S.Hypotheses | None = None, k: int = 1) -> dict[str, float]:
    """kg produits par an pour 1 m³ de bassin et pour 1 ha d'étang."""
    prof = (hyp or S.Hypotheses()).profondeur_etang[k] if s in ETANGS else 1.0
    m3 = unites[s]["kg_m3_cycle"] * max(0.1, float(reg["cycles"].get(s, 1.0)))
    return {"m3": m3, "ha": m3 * prof * 10_000}


def couts_par_kg(unites: Mapping[str, Mapping[str, float]], reg: Mapping[str, Any], ref: S.Reference,
                 hyp: S.Hypotheses | None = None, k: int = 1) -> dict[str, dict[str, Any]]:
    """Coût de chaque poste en DA par kg récolté, pour chaque système.

    Renvoie ``{système: {"postes": {poste: DA/kg}, "quantites": {poste: (quantité/kg, unité)},
    "invest_kg_an": DA par kg de capacité annuelle, "total": DA/kg}}``.
    """
    p = reg["parametres"]
    prof = (hyp or S.Hypotheses()).profondeur_etang[k]
    poids_kg = max(1e-6, ref.poids_final_g / 1000.0)
    out: dict[str, dict[str, Any]] = {}
    for s in SYSTEMES:
        u = unites[s]
        postes: dict[str, float] = {}
        qtes: dict[str, tuple[float, str]] = {}
        calc = {"aliment": u["aliment"], "kwh": u["kwh"], "eau": u["eau"],
                "alevins": 1.0 / poids_kg / max(0.05, u["survie"])}
        for cle, (nom, unite) in POSTES_CALCULES.items():
            prix = float(reg["prix_calcules"][cle]["prix"].get(s, 0.0))
            postes[nom] = calc[cle] * prix
            qtes[nom] = (calc[cle], unite.split("/")[-1])
        for x in reg["intrants"]:
            q = float(x["q"].get(s, 0.0))
            if q <= 0:
                continue
            par_kg = {"par_kg_aliment": q * u["aliment"], "par_kg_poisson": q,
                      "par_m3_cycle": q / max(1e-9, u["kg_m3_cycle"]),
                      "par_ha_cycle": q / max(1e-9, u["kg_m3_cycle"] * (prof if s in ETANGS else 1.0) * 10_000),
                      }[x["base"]]
            postes[x["nom"]] = postes.get(x["nom"], 0.0) + par_kg * float(x["prix"])
            qtes[x["nom"]] = (par_kg, x["unite"])
        f = reg["fixes"][s]
        cap = capacite_kg_an(s, unites, reg, hyp, k)
        inv = float(f["invest"])
        inv_kg = inv if f["unite"] == "kg_an" else inv / max(1e-9, cap.get(f["unite"], 1.0))
        postes["Investissement (remboursement et intérêts)"] = inv_kg * annuite(
            p["taux_interet_pct"], f["duree_ans"])
        postes["Entretien"] = inv_kg * p["entretien_pct"] / 100.0
        cout_ouvrier = p["salaire_mensuel_da"] * 12 * (1 + p["charges_sociales_pct"] / 100.0)
        postes["Main-d'œuvre"] = cout_ouvrier / max(1.0, float(f["t_par_ouvrier"]) * 1000.0)
        out[s] = {"postes": postes, "quantites": qtes, "invest_kg_an": inv_kg,
                  "total": sum(postes.values())}
    return out


def a_renseigner(reg: Mapping[str, Any]) -> list[str]:
    """Intrants marqués « à renseigner » (non comptés tant qu'ils n'ont ni quantité ni prix)."""
    return [x["nom"] for x in reg["intrants"] if x["statut"] == "à renseigner"]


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
    # Coûts : chaque poste de chaque système, pondéré par les tonnes de ce système.
    cpk = couts_par_kg(unites, reg, ref, hyp, k)
    postes: dict[str, float] = {}
    t["investissement_mda"] = 0.0
    for s, ligne in t["par_systeme"].items():
        kg = ligne["tonnes"] * 1000
        ligne["cout_kg"] = cpk[s]["total"]
        ligne["investissement_mda"] = kg * cpk[s]["invest_kg_an"] / 1e9
        t["investissement_mda"] += ligne["investissement_mda"]
        for nom, da_kg in cpk[s]["postes"].items():
            postes[nom] = postes.get(nom, 0.0) + kg * da_kg / 1e9
    t["couts_mda"] = postes
    noms = {c: n for c, (n, _) in POSTES_CALCULES.items()}
    t["cout_aliment_mda"] = postes.get(noms["aliment"], 0.0)
    t["cout_elec_mda"] = postes.get(noms["kwh"], 0.0)
    t["cout_eau_mda"] = postes.get(noms["eau"], 0.0)
    t["cout_alevins_mda"] = postes.get(noms["alevins"], 0.0)
    t["cout_total_mda"] = sum(postes.values())
    t["ventes_mda"] = kg_tot * p["prix_vente_da_kg"] / 1e9
    t["prime_mda"] = kg_tot * p["prime_da_kg"] / 1e9
    t["cout_kg"] = t["cout_total_mda"] * 1e9 / kg_tot
    t["reste_kg"] = p["prix_vente_da_kg"] - t["cout_kg"]
    t["reste_prime_kg"] = t["reste_kg"] + p["prime_da_kg"]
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
