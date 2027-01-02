"""API du tableau de bord web (Next.js), servie sous ``/api/dashboard`` par ``api.py``.

Application FastAPI à part : son schéma (``/api/dashboard/openapi.json``) ne se mélange pas à
celui de l'app mobile.

* **Accès** : compte Google (Supabase) seulement. L'adresse est celle que Google a vérifiée
  (``comptes.utilisateur`` → ``email_google``) ; le rôle est relu dans la base à chaque appel.
* **Mêmes règles que Streamlit** : on lance un scénario **enregistré**, après avoir vu et confirmé
  les prix ; des réglages modifiés sont d'abord enregistrés sous un nom ; chacun voit ses calculs et ses résultats, l'administrateur voit tout.
* **Le navigateur n'envoie que les valeurs du formulaire** (``reglages_web``), contrôlées ici :
  jamais un paramètre brut du modèle ni un chemin de fichier. Le serveur construit les
  paramètres comme Streamlit. Un même calcul garde donc la même clé que
  dans Streamlit et n'est pas refait.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from datetime import date, datetime
from typing import Annotated, Any, Literal, Optional, Union

import numpy as np
import pandas as pd
from fastapi import Body, Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from bftsim3 import comparaison as cmp
from bftsim3 import comptes, fiches, jobs, journal_eco, reglages_web, store
from bftsim3 import resultats as sims

TYPE = "simulation_dashboard"
MAX_COMPARES = 4
MAX_ACTIVES = MAX_COMPARES   # calculs en file ou en cours par personne : de quoi comparer
MAX_SERIES = 12            # séries par demande
# Parties d'un résultat renvoyées telles quelles ; les séries ont leur propre route.
_DETAIL = ("stats", "eco", "inputs", "diag", "drift", "closure", "solver", "actions",
           "outages", "meta", "warnings")
# Séries gardées hors du tableau principal, aux mêmes instants : (groupe, clé) -> (libellé,
# facteur). Unités et facteurs de Streamlit (onglets Oxygène et Actions).
_COURBES_PLUS: dict[tuple[str, str], tuple[str, float]] = {
    ("pilot", "feed_frac"): ("Ration appliquée (part de la table)", 1.0),
    ("pilot", "do_cible"): ("O₂ visé (mg/L)", 1.0),
    ("pilot", "carbon_scale"): ("Carbone autorisé (%)", 100.0),
    ("gas", "o2_prod"): ("O₂ produit (g O₂/m³/j)", 1.0),
    ("gas", "o2_cons"): ("O₂ consommé (g O₂/m³/j)", 1.0),
    ("gas", "o2_aer"): ("O₂ apporté (g O₂/m³/j)", 1.0),
    ("gas", "dic_prod"): ("Carbone inorganique produit (g C/m³/j)", 1.0),
    ("gas", "dic_cons"): ("Carbone inorganique consommé (g C/m³/j)", 1.0),
    ("gas", "dic_gas"): ("Carbone inorganique dégazé (g C/m³/j)", 1.0),
}
_LIBELLES_PLUS = {f"{g}.{c}": lib for (g, c), (lib, _) in _COURBES_PLUS.items()}

app = FastAPI(title="BFTSim — tableau de bord", version="1",
              docs_url="/docs", openapi_url="/openapi.json", redoc_url=None)


@app.exception_handler(ValueError)
def _erreur_valeur(_: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, status_code=422)


# --------------------------------------------------------------------------- modèles
class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Moi(_Strict):
    email: str
    nom: str
    role: Literal["operateur", "chercheur", "admin"]
    droits: list[str]


class Scenario(_Strict):
    nom: str
    description: str


class LignePrix(_Strict):
    libelle: str
    prix: float
    unite: str
    exemple: bool


class TranchePrix(_Strict):
    tranche: str
    aliment: str
    prix_kg: float
    exemple: bool


class Prix(_Strict):
    """Ce que montre la fenêtre « Vérifier les prix avant le calcul »."""
    monnaie: str
    prix: list[LignePrix]
    tranches: list[TranchePrix]
    exemples: list[str]


class Fiche(_Strict):
    id: int
    resume: str
    statut: str


class Tranche(_Strict):
    jusqu_a_g: Optional[float]         # null : jusqu'à la fin du cycle (dernière tranche)
    aliment: str = Field(max_length=120)


class Aliment(_Strict):
    """Composition en parts (0,30 = 30 %) ; ``DE`` null : énergie calculée."""
    nom: str = Field(max_length=120)
    cp: float
    fat: float
    ash: float
    fiber: float
    moisture: float
    P: float
    DE: Optional[float] = None
    prix: float


class AlimentPropose(Aliment):
    energie: Optional[float]           # MJ/kg, donnée ou calculée
    a_moi: bool                        # false : vient du scénario, non modifiable
    exemple: bool                      # composition et prix d'exemple, jamais gardés


class ProgrammeAGarder(_Strict):
    nom: str = Field(max_length=120)
    tranches: list[Tranche] = Field(min_length=1, max_length=30)


class ProgrammePropose(_Strict):
    nom: str
    tranches: list[Tranche]
    a_moi: bool                        # false : fourni (FAO, modèle), non modifiable


class PrixModifiable(LignePrix):
    cle: str
    maxi: float


class Reglages(_Strict):
    """Tout ce que la barre latérale de Streamlit montre pour un scénario."""
    sections: list[dict[str, Any]]     # description du formulaire (``reglages_web.SECTIONS``)
    valeurs: dict[str, Any]
    modifiable: bool                   # false : opérateur, réglages en lecture seule
    prix: list[PrixModifiable]
    monnaie: str
    monnaies: dict[str, str]
    aliments: list[AlimentPropose]
    programme: list[Tranche]
    programmes: list[ProgrammePropose]
    secondes_par_jour: dict[str, float]


class MesPrix(_Strict):
    prix: dict[str, float]
    monnaie: str = ""


class DemandeCalcul(_Strict):
    """``valeurs`` : réglages modifiés, à enregistrer sous un nom (``enregistrer_sous``) ;
    ``prix``, ``monnaie`` et ``programme`` : ceux affichés, sinon ceux du compte."""
    scenario: str = Field(max_length=120)
    prix_confirmes: bool = False
    fiche: Optional[int] = None
    valeurs: dict[str, Any] = Field(default_factory=dict)
    enregistrer_sous: Optional[str] = Field(None, max_length=80)
    remplacer: bool = False
    prix: Optional[dict[str, float]] = None
    monnaie: Optional[str] = None
    garder_prix: bool = True           # false : prix « pour voir », non gardés par le compte
    programme: Optional[list[Tranche]] = Field(None, max_length=30)


class Calcul(_Strict):
    id: int
    titre: str
    statut: Literal["en_attente", "en_cours", "termine", "echec", "annule"]
    progression: float
    message: str
    auteur: str
    cree_le: str
    debut: Optional[str] = None
    fin: Optional[str] = None
    resultat_id: Optional[int] = None
    trace: Optional[str] = None        # administrateur seulement ; absent sinon


class Lancement(_Strict):
    """``resultat_id`` : déjà calculé avec les mêmes réglages ; sinon ``calcul`` à suivre."""
    scenario: str                      # nom retenu, utile après ``enregistrer_sous``
    calcul: Optional[Calcul] = None
    resultat_id: Optional[int] = None


class ResumeResultat(_Strict):
    id: int
    nom: str
    note: str
    auteur: str
    cree_le: str
    duree_d: float
    monnaie: str
    modele_actuel: bool
    empreinte_modele: str
    version_code: str
    indicateurs: dict[str, Optional[Union[int, float]]]


class Resultat(ResumeResultat):
    params: dict[str, Any]
    donnees: dict[str, Any]
    series: list[str]


class Series(_Strict):
    t: list[Optional[float]]
    series: dict[str, list[Optional[float]]]


class ResultatCompare(_Strict):
    id: int
    nom: str
    duree_d: float
    monnaie: str
    modele_actuel: bool


class LigneIndicateur(_Strict):
    """``valeurs`` et ``ecarts_pct`` suivent l'ordre des résultats ; l'écart est calculé par
    rapport au premier (null pour lui)."""
    cle: str
    libelle: str
    unite: str
    chiffres: int
    valeurs: list[Optional[float]]
    ecarts_pct: list[Optional[float]]
    meilleur: Optional[int]            # n° du résultat ; null : égalité ou sans objet


class LigneEntree(_Strict):
    libelle: str
    valeurs: list[str]


class Trace(_Strict):
    id: int
    t: list[Optional[float]]
    y: list[Optional[float]]


class Courbe(_Strict):
    cle: str
    libelle: str
    traces: list[Trace]


class LigneBilan(_Strict):
    libelle: str
    unite: str
    valeurs: list[Optional[float]]


class Comparaison(_Strict):
    resultats: list[ResultatCompare]
    monnaie: Optional[str]             # null : monnaies différentes, marges non comparables
    indicateurs: list[LigneIndicateur]
    entrees: list[LigneEntree]         # réglages qui changent d'un résultat à l'autre
    bilans: list[LigneBilan]           # matière et intrants du cycle, valeurs par résultat
    courbes_disponibles: dict[str, str]
    courbes: list[Courbe]


class Renommage(_Strict):
    nom: str = Field(max_length=120)
    note: Optional[str] = Field(None, max_length=2000)


# --------------------------------------------------------------------------- outils
def _dash():
    from bftsim3 import dashboard_advanced     # import tardif : module lourd (Streamlit)
    return dashboard_advanced


def _propre(x: Any) -> Any:
    """Valeur prête pour le JSON du navigateur, qui refuse NaN et l'infini (→ null)."""
    if isinstance(x, np.generic):
        x = x.item()
    if isinstance(x, float):
        return x if math.isfinite(x) else None
    if x is None or isinstance(x, (bool, int, str)):
        return x
    if isinstance(x, Mapping):
        return {str(k): _propre(v) for k, v in x.items()}
    if isinstance(x, pd.DataFrame):
        return [_propre(r) for r in x.to_dict(orient="records")]
    if isinstance(x, (np.ndarray, pd.Series)):
        return [_propre(v) for v in x.tolist()]
    if isinstance(x, (list, tuple)):
        return [_propre(v) for v in x]
    if isinstance(x, (date, datetime)):
        return x.isoformat()
    return str(x)


# --------------------------------------------------------------------------- accès
def compte(request: Request) -> dict[str, Any]:
    """Personne connectée avec Google et inscrite dans « Comptes et rôles »."""
    entete = request.headers.get("authorization", "")
    jeton = entete[7:].strip() if entete.lower().startswith("bearer ") else ""
    if not comptes.actif():
        raise HTTPException(503, "connexion Google non réglée sur ce serveur")
    if not jeton:
        raise HTTPException(401, "session absente")
    try:
        u = comptes.utilisateur(jeton)
    except ConnectionError as e:
        raise HTTPException(503, "connexion Google momentanément indisponible") from e
    if u is None:
        raise HTTPException(401, "session Google expirée ou invalide")
    email = str(u.get("email_google") or "").strip().lower()
    if not email:
        raise HTTPException(403, "connectez-vous avec un compte Google")
    role = store.role_de(email)
    if role is None:
        raise HTTPException(403, "ce compte n'a pas accès au simulateur : demandez à un "
                                 "administrateur de l'ajouter")
    return {"email": email, "nom": str(u.get("nom") or email), "role": role,
            "droits": store.DROITS[role]}


def lanceur(u: dict[str, Any] = Depends(compte)) -> dict[str, Any]:
    if "simuler" not in u["droits"]:
        raise HTTPException(403, "ce compte ne peut pas lancer de simulation")
    return u


@app.get("/moi", response_model=Moi)
def moi(u: dict[str, Any] = Depends(compte)) -> dict[str, Any]:
    return {**u, "droits": sorted(u["droits"])}


# --------------------------------------------------------------------------- scénarios
def _noms() -> list[str]:
    d = _dash()
    return [d.DEFAULT_SCENARIO] + [n for n in d.list_scenarios() if not d._is_default_name(n)]


def _verifier_prix(prix: Mapping[str, float], monnaie: str) -> dict[str, float]:
    d = _dash()
    bornes = {k: (lib, maxi) for k, lib, _, maxi, _ in d.PRIX}
    for k, x in prix.items():
        if k not in bornes:
            raise ValueError(f"prix inconnu : {k[:40]}")
        lib, maxi = bornes[k]
        if not (math.isfinite(x) and 0.0 <= x <= maxi):
            raise ValueError(f"{lib} : prix entre 0 et {maxi:g}")
    if monnaie and monnaie not in d.MONNAIES:
        raise ValueError("monnaie inconnue")
    return {k: float(x) for k, x in prix.items()}


def _valeurs(nom: str, email: str, prix: Mapping[str, float] | None = None,
             monnaie: str | None = None, programme: list[dict[str, Any]] | None = None
             ) -> tuple[dict[str, Any], dict[str, Any], str, Any]:
    """(valeurs, prix du compte ou du scénario, fichier de base, configuration) d'un scénario
    enregistré, avec les prix et les aliments du compte ou ceux donnés : la même construction
    que la barre latérale de Streamlit."""
    if nom not in _noms():
        raise HTTPException(404, "scénario introuvable")
    d = _dash()
    v, yaml_path, base = d._reglages_scenario(nom)
    v.update(d._mes_prix(email))
    v["monnaie"] = d._ma_monnaie(email)
    avant = {k: v[k] for k in (*d.CLES_PRIX, "monnaie")}
    v.update(_verifier_prix(prix or {}, monnaie or ""))
    if monnaie is not None:
        v["monnaie"] = monnaie
    v["catalogue"] = d._catalogue_aliments(base, email, v["fee_price"])
    v["programme"] = (d._programme_initial(base, email, list(v["catalogue"]))
                      if programme is None else programme)
    return v, avant, yaml_path, base


def _recap(v: dict[str, Any], avant: dict[str, Any], email: str) -> dict[str, Any]:
    """Récapitulatif des prix à confirmer ; refuse un programme d'aliments incorrect."""
    d = _dash()
    erreurs = d.aliments.controler_programme(v["programme"], list(v["catalogue"]))
    if erreurs:
        raise ValueError("programme d'aliments à corriger : " + " ; ".join(erreurs))
    r = d._recap_prix({"v": v, "dv": avant, "email": email, "catalogue": v["catalogue"]})
    return {"monnaie": r["monnaie"], "exemples": r["exemples"],
             "prix": [{"libelle": x["Intrant"], "prix": x["Prix"], "unite": x["Unité"],
                       "exemple": bool(x["exemple"])} for x in r["prix"]],
             "tranches": [{"tranche": x["Tranche"], "aliment": x["Aliment"],
                           "prix_kg": x["Prix (par kg)"], "exemple": bool(x["exemple"])}
                          for x in r["tranches"]]}


@app.get("/scenarios", response_model=list[Scenario])
def scenarios(_u: dict[str, Any] = Depends(lanceur)) -> list[dict[str, Any]]:
    d = _dash()
    return [{"nom": n, "description": "" if n == d.DEFAULT_SCENARIO else d.scenario_description(n)}
            for n in _noms()]


@app.get("/scenarios/{nom}/prix", response_model=Prix)
def prix_du_scenario(nom: str, u: dict[str, Any] = Depends(lanceur)) -> dict[str, Any]:
    """Prix et aliments à vérifier avant de lancer ce scénario."""
    v, avant, _, _ = _valeurs(nom, u["email"])
    return _recap(v, avant, u["email"])


def _peut_modifier(u: Mapping[str, Any]) -> bool:
    return {"reglages_experts", "enregistrer_scenario"} <= set(u["droits"])


def _aliments_proposes(catalogue: Mapping[str, dict[str, Any]], email: str) -> list[dict[str, Any]]:
    d = _dash()
    gardes = {a.get("nom") for a in store.aliments_de(email)["aliments"]}
    return [{**{k: a.get(k) for k in Aliment.model_fields}, "energie": d._energie_calculee(a)
             if a.get("DE") is None else a["DE"], "a_moi": not a.get("scenario"),
             "exemple": not a.get("scenario") and nom not in gardes}
            for nom, a in catalogue.items()]


@app.get("/scenarios/{nom}/reglages", response_model=Reglages)
def reglages_du_scenario(nom: str, u: dict[str, Any] = Depends(lanceur)) -> dict[str, Any]:
    """Formulaire d'un scénario : réglages, prix, aliments et tranches de poids."""
    d = _dash()
    v, avant, _, _ = _valeurs(nom, u["email"])
    exemples = {x["libelle"]: x["exemple"] for x in _recap(v, avant, u["email"])["prix"]}
    return {"sections": reglages_web.sections(v, "administrer" in u["droits"]),
            "valeurs": _propre(reglages_web.valeurs_web(v)), "modifiable": _peut_modifier(u),
            "prix": [{"cle": k, "libelle": lib, "unite": unite, "maxi": maxi, "prix": float(v[k]),
                      "exemple": exemples[lib]} for k, lib, unite, maxi, _ in d.PRIX],
            "monnaie": v["monnaie"], "monnaies": d.MONNAIES,
            "aliments": _aliments_proposes(v["catalogue"], u["email"]),
            "programme": v["programme"],
            "programmes": d.aliments.programmes_proposes(store.programmes_de(u["email"])),
            "secondes_par_jour": {k: p[2] for k, p in d.PRECISIONS.items()}}


@app.put("/prix", status_code=204)
def garder_prix(p: MesPrix, u: dict[str, Any] = Depends(lanceur)) -> None:
    """Garde les prix et la monnaie du compte (« Prix et monnaie » de Streamlit)."""
    manquants = [lib for k, lib, *_ in _dash().PRIX if k not in p.prix]
    if manquants:
        raise ValueError("prix manquants : " + ", ".join(manquants))
    store.enregistrer_prix(u["email"], _verifier_prix(p.prix, p.monnaie), p.monnaie)


@app.put("/aliments", response_model=list[AlimentPropose])
def garder_aliments(liste: Annotated[list[Aliment], Body(min_length=1, max_length=50)],
                    u: dict[str, Any] = Depends(lanceur)) -> list[dict[str, Any]]:
    """Garde les aliments du compte (« Mes aliments » de Streamlit)."""
    al = _dash().aliments
    nouveaux = [{**a.model_dump(), "nom": " ".join(a.nom.split())} for a in liste]
    noms = [a["nom"] for a in nouveaux]
    erreurs = [e for a in nouveaux for e in al.controler(a)]
    erreurs += [f"« {n} » apparaît deux fois" for n in sorted(set(noms)) if noms.count(n) > 1]
    if erreurs:
        raise ValueError("Aliments non gardés : " + " ; ".join(erreurs))
    for a in nouveaux:
        a["exemple"] = al.est_exemple(a)
    store.enregistrer_aliments(u["email"], aliments=nouveaux)
    return _aliments_proposes({a["nom"]: a for a in nouveaux}, u["email"])


@app.put("/programmes", response_model=list[ProgrammePropose])
def garder_programme(p: ProgrammeAGarder,
                     u: dict[str, Any] = Depends(lanceur)) -> list[dict[str, Any]]:
    """Garde un programme d'aliments sous un nom ; remplace celui du même nom."""
    al = _dash().aliments
    nom = " ".join(p.nom.split())
    tranches = [t.model_dump() for t in p.tranches]
    # Un aliment peut venir du scénario ouvert : sa présence est vérifiée au lancement.
    erreurs = (al.controler_nom_programme(nom)
               + al.controler_programme(tranches, [t["aliment"] for t in tranches]))
    miens = store.programmes_de(u["email"])
    if len(miens) >= 50 and nom.casefold() not in {n.casefold() for n in miens}:
        erreurs.append("50 programmes au plus : supprimez-en un")
    if erreurs:
        raise ValueError("Programme non gardé : " + " ; ".join(erreurs))
    store.enregistrer_programme(u["email"], nom, tranches)
    return al.programmes_proposes(store.programmes_de(u["email"]))


@app.delete("/programmes", response_model=list[ProgrammePropose])
def supprimer_programme(nom: str, u: dict[str, Any] = Depends(lanceur)) -> list[dict[str, Any]]:
    """Supprime un programme du compte ; les scénarios enregistrés gardent leurs tranches."""
    if not store.supprimer_programme(u["email"], nom):
        raise HTTPException(404, "programme introuvable")
    return _dash().aliments.programmes_proposes(store.programmes_de(u["email"]))


def _fiches_visibles(u: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Fiches de calage proposées : validées ; pour un chercheur, aussi les siennes."""
    return [f for f in fiches.lister(avec_retirees=False)
            if f["statut"] == "valide" or ("reglages_experts" in u["droits"]
                                           and ("toutes_fermes" in u["droits"]
                                                or f["cree_par"] == u["email"]))]


@app.get("/fiches", response_model=list[Fiche])
def fiches_calage(u: dict[str, Any] = Depends(lanceur)) -> list[dict[str, Any]]:
    return [{"id": f["id"], "resume": fiches.resume(f), "statut": f["statut"]}
            for f in _fiches_visibles(u)]


# --------------------------------------------------------------------------- calculs
def executer(job: Mapping[str, Any], rapport: Any) -> dict[str, Any]:
    """Type de calcul « simulation_dashboard » (appelé par ``jobs`` dans un processus à part).

    Le résultat complet va dans la table ``simulations`` ; le calcul ne garde que son numéro."""
    d = _dash()
    params = dict(job["params"])
    rapport(0.05, "Simulation du cycle")
    data, cfgp = d._simulate(params, params["yaml"], d._yaml_signature(params["yaml"]))
    if data["meta"]["nan"]:
        raise RuntimeError("simulation interrompue (valeurs non finies)")
    rapport(0.95, "Enregistrement du résultat")
    sid, nouvelle = sims.enregistrer(data, cfgp, params, nom=job["nom"], par=job["par"])
    _noter_eco(job["par"], job["nom"], data, cfgp, params)
    return {"resultat_id": sid, "nouvelle": nouvelle}


def _noter_eco(email: str, nom: str, data: Mapping[str, Any], cfgp: Mapping[str, Any],
               params: Mapping[str, Any]) -> None:
    """Une ligne du journal économique par lancement ; une erreur ici ne perd pas le résultat."""
    try:
        journal_eco.ajouter(email, "simulation", nom, data, cfgp, params)
    except Exception as exc:
        store.journaliser(email, "journal économique non complété", str(exc)[:300])


def _voit_tout(u: Mapping[str, Any]) -> bool:
    return "administrer" in u["droits"]


def _calcul_json(j: Mapping[str, Any], u: Mapping[str, Any]) -> dict[str, Any]:
    res = j.get("resultat") or {}
    out = {"id": j["id"], "titre": j["titre"], "statut": j["statut"],
           "progression": float(j["progression"] or 0.0),
           "message": str(j["message"] or "").split("\n", 1)[0][:300], "auteur": j["cree_par"],
           "cree_le": j["cree_le"], "debut": j["debut"], "fin": j["fin"],
           "resultat_id": res.get("resultat_id")}
    if _voit_tout(u) and res.get("trace"):
        out["trace"] = res["trace"]
    return out


def _calcul(id_: int, u: Mapping[str, Any]) -> dict[str, Any]:
    j = jobs.lire(id_)
    if j is None or j["type"] != TYPE or not (_voit_tout(u) or j["cree_par"] == u["email"]):
        raise HTTPException(404, "calcul introuvable")
    return j


def _nom_a_enregistrer(nom: str, remplacer: bool, u: Mapping[str, Any]) -> str:
    """Nom de fichier du scénario à enregistrer ; un nom déjà pris doit être remplacé exprès."""
    if not _peut_modifier(u):
        raise HTTPException(403, "ce compte lance les scénarios enregistrés tels quels")
    d = _dash()
    propre = d._slug(nom)
    if d._is_default_name(propre):
        raise ValueError("« Défaut » est protégé : choisissez un autre nom.")
    pris = next((n for n in _noms() if n.casefold() == propre.casefold()), None)
    if pris and not remplacer:
        raise HTTPException(409, f"« {pris} » existe déjà : choisissez un autre nom, ou "
                                 "remplacez-le.")
    return pris or propre


@app.post("/simulations", status_code=202, response_model=Lancement,
          response_model_exclude_unset=True,
          responses={200: {"model": Lancement, "description": "Déjà calculé"},
                     409: {"description": "Prix à confirmer (``detail.prix``)"}})
def lancer(d: DemandeCalcul, reponse: Response,
           u: dict[str, Any] = Depends(lanceur)) -> dict[str, Any]:
    """Lance un scénario enregistré, ou renvoie son résultat s'il est déjà calculé. Avec
    ``enregistrer_sous`` : enregistre d'abord les réglages sous ce nom, puis lance."""
    email, dash = u["email"], _dash()
    v, avant, yaml_path, base = _valeurs(
        d.scenario, email, d.prix, d.monnaie,
        None if d.programme is None else [t.model_dump() for t in d.programme])
    recap = _recap(v, avant, email)
    reference = dash._build_params(v, yaml_path, base)
    reglages = reglages_web.verifier(d.valeurs, v["floc_cap"])
    if ("administrer" not in u["droits"]
            and reglages.get("floc_cap", v["floc_cap"]) != v["floc_cap"]):
        raise HTTPException(403, "le plafond du floc est réservé à l'administrateur")
    v.update(reglages)
    params = dash._build_params(v, yaml_path, base)
    scenario = d.scenario
    if d.enregistrer_sous is not None:
        scenario = _nom_a_enregistrer(d.enregistrer_sous, d.remplacer, u)
    elif params != reference:
        # Jamais de calcul sur des réglages non enregistrés : on ne pourrait pas le retrouver.
        raise ValueError("Réglages modifiés : donnez un nom au scénario pour l'enregistrer et "
                         "le lancer.")
    a_enregistrer = params             # sans la fiche de calage, choisie à chaque lancement
    if d.fiche is not None:
        if d.fiche not in {f["id"] for f in _fiches_visibles(u)}:
            raise HTTPException(404, "fiche de calage introuvable")
        params = fiches.appliquer(params, fiches.lire(d.fiche))
    if not d.prix_confirmes:
        raise HTTPException(409, {"message": "prix à vérifier avant le calcul", "prix": recap})
    nom = f"{scenario} · {params['top']['duration_d']:g} j"

    sid = sims.chercher(params, par=email)
    charge = sims.charger(sid) if sid is not None else None
    if charge is None:
        actives = [j for j in jobs.lister(par=email, type_=TYPE)
                   if j["statut"] in jobs.STATUTS_ACTIFS]
        if len(actives) >= MAX_ACTIVES:
            raise HTTPException(429, f"déjà {len(actives)} simulations en cours : attendez "
                                     "qu'une finisse")

    # Prix vus et confirmés : gardés pour ce compte, comme après la fenêtre de Streamlit.
    store.enregistrer_aliments(email, programme=v["programme"])
    if d.garder_prix and (recap["exemples"] or any(v[k] != x for k, x in avant.items())):
        store.enregistrer_prix(email, {k: float(v[k]) for k in dash.CLES_PRIX}, v["monnaie"])
    if d.enregistrer_sous is not None:
        existait = scenario in _noms()
        dash.save_scenario(scenario, a_enregistrer)
        store.journaliser(email, "scénario mis à jour" if existait else "scénario enregistré",
                          scenario)
    store.journaliser(email, "simulation", f"scénario « {scenario} », {v['duration']} j (web)")

    if charge is not None:
        _noter_eco(email, nom, charge[0], charge[1], params)
        reponse.status_code = 200
        return {"scenario": scenario, "resultat_id": sid}
    jid = jobs.soumettre(TYPE, nom, {"params": params, "nom": nom, "par": email}, par=email)
    return {"scenario": scenario, "calcul": _calcul_json(_calcul(jid, u), u)}


@app.get("/calculs", response_model=list[Calcul], response_model_exclude_unset=True)
def calculs(u: dict[str, Any] = Depends(compte)) -> list[dict[str, Any]]:
    """Calculs lancés depuis le web, du plus récent au plus ancien (``resultat_id`` : voir le
    détail d'un calcul)."""
    return [_calcul_json(j, u)
            for j in jobs.lister(par=None if _voit_tout(u) else u["email"], type_=TYPE, limite=50)]


@app.get("/calculs/{id_}", response_model=Calcul, response_model_exclude_unset=True)
def calcul(id_: int, u: dict[str, Any] = Depends(compte)) -> dict[str, Any]:
    return _calcul_json(_calcul(id_, u), u)


@app.delete("/calculs/{id_}", response_model=Calcul, response_model_exclude_unset=True)
def annuler(id_: int, u: dict[str, Any] = Depends(compte)) -> dict[str, Any]:
    """Annule un calcul en attente ou en cours ; sans effet s'il est déjà fini."""
    _calcul(id_, u)
    if jobs.annuler(id_):
        store.journaliser(u["email"], "calcul annulé", f"n° {id_}")
    return _calcul_json(_calcul(id_, u), u)


# --------------------------------------------------------------------------- résultats
def _resume(r: Mapping[str, Any], actuelle: str) -> dict[str, Any]:
    return {"id": r["id"], "nom": r["nom"], "note": r["note"], "auteur": r["cree_par"],
            "cree_le": r["cree_le"], "duree_d": r["duree_d"], "monnaie": r["monnaie"] or "",
            "modele_actuel": r["empreinte_modele"] == actuelle,
            "empreinte_modele": r["empreinte_modele"], "version_code": r["version_code"],
            "indicateurs": _propre(r["indicateurs"])}


def _verifier(fiche: Mapping[str, Any] | None, u: Mapping[str, Any]) -> None:
    if fiche is None or not (_voit_tout(u) or fiche["cree_par"] == u["email"]):
        raise HTTPException(404, "résultat introuvable")


def _ouvrir(sid: int, u: Mapping[str, Any]
            ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    _verifier(sims.lire(sid), u)              # droits d'abord : la fiche est légère
    c = sims.charger(sid)
    if c is None:
        raise HTTPException(404, "résultat introuvable")
    return c


@app.get("/resultats", response_model=list[ResumeResultat])
def resultats(u: dict[str, Any] = Depends(compte)) -> list[dict[str, Any]]:
    actuelle = fiches.empreinte_modele()
    return [_resume(r, actuelle)
            for r in sims.lister(par=None if _voit_tout(u) else u["email"])]


def _tableau(data: Mapping[str, Any]) -> pd.DataFrame:
    """Toutes les séries d'un résultat : le tableau principal, puis les décisions du pilote
    (« pilot.… ») et les flux de gaz (« gas.… »), s'ils ont été gardés."""
    frame = data["frame"]
    plus = {}
    for (g, c), (_, facteur) in _COURBES_PLUS.items():
        y = (data.get(g) or {}).get(c)
        if y is not None and len(y) == len(frame):
            plus[f"{g}.{c}"] = facteur * np.asarray(y, dtype=float)
    return frame.assign(**plus)


def _bilans(data: Mapping[str, Any], cfgp: Mapping[str, Any]) -> dict[str, Any]:
    """Bilans matière et intrants de Streamlit ; vide si le résultat ne garde pas les états."""
    return _dash()._bilans(data, cfgp) if data.get("states") else {}


def _lignes_bilans(bilans: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """« Floc purgé (kg MS) » → libellé et unité, une valeur par résultat."""
    lignes = []
    for cle in dict.fromkeys(c for b in bilans for c in b):
        libelle, _, unite = cle.rpartition(" (")
        lignes.append({"libelle": libelle, "unite": unite.rstrip(")"),
                       "valeurs": [_propre(b.get(cle)) for b in bilans]})
    return lignes


def _liste(texte: str) -> list[str]:
    return list(dict.fromkeys(c.strip() for c in texte.split(",") if c.strip()))


# Avant « /resultats/{sid} », sinon « comparaison » serait lu comme un numéro.
@app.get("/resultats/comparaison", response_model=Comparaison)
def comparer(ids: str = Query(description="1 à 4 numéros ; le premier sert de référence"),
             courbes: str = Query("w,o2,no2,tss", description="noms séparés par des virgules"),
             journalier: bool = Query(True, description="moyenne par jour ; false : tous les "
                                                        "points, pour voir les minima"),
             u: dict[str, Any] = Depends(compte)) -> dict[str, Any]:
    """Ouvre un résultat ou en compare 2 à 4 : mêmes chiffres que la page « Résultats
    enregistrés »."""
    try:
        sids = list(dict.fromkeys(int(x) for x in _liste(ids)))
    except ValueError as e:
        raise HTTPException(422, "ids : numéros séparés par des virgules") from e
    if not 1 <= len(sids) <= MAX_COMPARES:
        raise HTTPException(422, f"choisissez de 1 à {MAX_COMPARES} résultats")
    voulues = _liste(courbes)
    libelles = {**cmp.COURBES, **_LIBELLES_PLUS}
    inconnues = [c for c in voulues if c not in libelles]
    if inconnues:
        raise HTTPException(422, "courbes inconnues : " + ", ".join(inconnues))

    charges = [_ouvrir(sid, u) for sid in sids]
    noms = [str(sid) for sid in sids]                  # étiquettes uniques, retraduites en n°
    inds = [(n, cmp.indicateurs(data, cfgp)) for n, (data, cfgp, _) in zip(noms, charges)]
    monnaie = cmp.monnaie_commune([cmp.monnaie_de(data) for data, _, _ in charges])
    tableau = cmp.tableau_indicateurs(inds, monnaie)
    best = cmp.meilleur(inds, ignorer=() if monnaie else cmp.MONETAIRES)
    lignes = [{"cle": cle, "libelle": lab, "unite": cmp.unite(brute, monnaie), "chiffres": ch,
               "valeurs": [_propre(r[n]) for n in noms],
               "ecarts_pct": [None] + [_propre(r[f"écart {n} (%)"]) for n in noms[1:]],
               "meilleur": int(best[cle]) if cle in best else None}
              for (cle, lab, brute, ch, _), (_, r) in zip(cmp.INDICATEURS, tableau.iterrows())]
    entrees = cmp.entrees_modifiees([(n, f["params"]) for n, (_, _, f) in zip(noms, charges)])
    tableaux = [_tableau(data) for data, _, _ in charges]
    dispo = {c: lab for c, lab in libelles.items() if all(c in t for t in tableaux)}

    def trace(sid: int, frame: pd.DataFrame, col: str) -> dict[str, Any]:
        t, y = frame["t"].to_numpy(), frame[col].to_numpy()
        if journalier:
            t, y = cmp.moyenne_journaliere(t, y)
        return {"id": sid, "t": _propre(t), "y": _propre(y)}

    actuelle = fiches.empreinte_modele()
    return {
        "resultats": [{"id": sid, "nom": f["nom"], "duree_d": f["duree_d"],
                       "monnaie": f["monnaie"] or "",
                       "modele_actuel": f["empreinte_modele"] == actuelle}
                      for sid, (_, _, f) in zip(sids, charges)],
        "monnaie": monnaie, "indicateurs": lignes,
        "entrees": [{"libelle": str(r["entrée"]), "valeurs": [str(r[n]) for n in noms]}
                    for _, r in entrees.iterrows()],
        "bilans": _lignes_bilans([_bilans(data, cfgp) for data, cfgp, _ in charges]),
        "courbes_disponibles": dispo,
        "courbes": [{"cle": c, "libelle": dispo[c],
                     "traces": [trace(sid, t, c) for sid, t in zip(sids, tableaux)]}
                    for c in voulues if c in dispo]}


@app.get("/resultats/{sid}", response_model=Resultat)
def resultat(sid: int, u: dict[str, Any] = Depends(compte)) -> dict[str, Any]:
    """Résultat complet, sauf les séries : ``series`` donne leurs noms."""
    data, cfgp, fiche = _ouvrir(sid, u)
    return {**_resume(fiche, fiches.empreinte_modele()), "params": _propre(fiche["params"]),
            "donnees": {**{k: _propre(data.get(k)) for k in _DETAIL},
                        "bilans": _propre(_bilans(data, cfgp))},
            "series": [c for c in _tableau(data).columns if c != "t"]}


@app.get("/resultats/{sid}/series", response_model=Series)
def series(sid: int, cles: str = Query(description="noms séparés par des virgules"),
           u: dict[str, Any] = Depends(compte)) -> dict[str, Any]:
    """Séries demandées, tous les points (aucun minimum ni maximum perdu) ; t en jours."""
    demandees = _liste(cles)
    if not demandees or len(demandees) > MAX_SERIES:
        raise HTTPException(422, f"demandez de 1 à {MAX_SERIES} séries")
    frame = _tableau(_ouvrir(sid, u)[0])
    inconnues = [c for c in demandees if c not in frame.columns]
    if inconnues:
        raise HTTPException(422, "séries inconnues : " + ", ".join(inconnues))
    return {"t": _propre(frame["t"]), "series": {c: _propre(frame[c]) for c in demandees}}


@app.patch("/resultats/{sid}", response_model=ResumeResultat)
def renommer(sid: int, d: Renommage, u: dict[str, Any] = Depends(compte)) -> dict[str, Any]:
    _verifier(sims.lire(sid), u)
    sims.renommer(sid, d.nom, d.note)
    fiche = sims.lire(sid)
    _verifier(fiche, u)
    return _resume(fiche, fiches.empreinte_modele())


@app.delete("/resultats/{sid}", status_code=204)
def supprimer(sid: int, u: dict[str, Any] = Depends(compte)) -> Response:
    _verifier(sims.lire(sid), u)
    sims.supprimer(sid)
    store.journaliser(u["email"], "résultat supprimé", f"n° {sid}")
    return Response(status_code=204)
