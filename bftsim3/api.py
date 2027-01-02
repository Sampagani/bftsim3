"""API de l'app mobile des éleveurs (FastAPI) et service de l'app elle-même.

Lancement (à côté du tableau de bord Streamlit, même base) ::

    uvicorn bftsim3.api:app --host 0.0.0.0 --port 8000

L'app mobile est servie à la racine (``/``) ; l'API sous ``/api``. Chaque requête de l'API
porte le code d'accès de l'éleveur : ``Authorization: Bearer <code>``. Un code donne accès à
une seule ferme ; un bassin d'une autre ferme répond « introuvable » (404), comme s'il
n'existait pas.

Le calcul du plan (environ 30 s pour 180 jours) passe par le travailleur de calculs : il faut
qu'un travailleur tourne (celui du tableau de bord Streamlit, ou
``python -m bftsim3.jobs travailleur``). ``BFTSIM_TRAVAILLEUR_API=1`` en démarre un dans l'API.

L'app Expo (dossier ``app-mobile``) appelle la même API. Sur téléphone, rien à régler ; pour
la tester dans un navigateur depuis une autre adresse, lister les origines permises dans
``BFTSIM_CORS`` (ex. ``http://localhost:8081``, séparées par des virgules).
"""

from __future__ import annotations

import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from bftsim3 import (api_dashboard, comptes, ferme, jobs, journal_mobile, limite, recherche, simulations,
                     store, suivi, terrain)
from bftsim3 import modeles_api as M

MOBILE = Path(__file__).resolve().parent / "mobile"



@asynccontextmanager
async def _cycle(_: FastAPI):
    arret = None
    if os.environ.get("BFTSIM_TRAVAILLEUR_API", "0").strip() == "1":
        arret = jobs.demarrer_en_fond(int(os.environ.get("BFTSIM_PARALLELES", "1")))
    yield
    if arret is not None:
        arret.set()


app = FastAPI(title="BFTSim — app éleveur", version="1", lifespan=_cycle,
              docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)


@app.middleware("http")
async def _debit_et_journal(request: Request, appel_suivant):
    """R13 : 429 au-delà du seuil par minute ; une ligne de journal par accès à /api/…."""
    chemin = request.url.path
    if not chemin.startswith("/api/") or chemin == "/api/sante" or request.method == "OPTIONS":
        return await appel_suivant(request)
    cle = limite.cle(request.headers.get("authorization"), request.client.host if request.client else None)
    debut = time.monotonic()
    attente = limite.fenetre.accepter(cle, limite.limite_par_minute())
    if attente:
        reponse = JSONResponse({"detail": "trop de demandes : attendez une minute"}, status_code=429,
                               headers={"Retry-After": str(int(attente + 0.999))})
    else:
        reponse = await appel_suivant(request)
    limite.journal.info("%s %s %s %.0fms %s", request.method, chemin, reponse.status_code,
                        (time.monotonic() - debut) * 1000, cle)
    return reponse


# Ajouté après le compteur, donc placé autour de lui (le dernier ajouté passe en premier) :
# un 429 porte aussi les en-têtes CORS, et la vérification préalable du navigateur (OPTIONS)
# reçoit sa réponse ici, sans être comptée.
_ORIGINES = [o.strip().rstrip("/") for o in os.environ.get("BFTSIM_CORS", "").split(",") if o.strip()]
if _ORIGINES:
    app.add_middleware(CORSMiddleware, allow_origins=_ORIGINES, allow_methods=["*"],
                       allow_headers=["authorization", "content-type", "idempotency-key"])


# --------------------------------------------------------------------------- accès
COMPTE_NON_RELIE = "compte non relié à une ferme"


def _jeton(request: Request) -> str:
    entete = request.headers.get("authorization", "")
    return entete[7:].strip() if entete.lower().startswith("bearer ") else ""


def _compte(jeton: str) -> dict[str, Any]:
    """Personne d'un jeton Supabase (connexion Google) ; 401 s'il n'est pas valide."""
    try:
        u = comptes.utilisateur(jeton)
    except ConnectionError as e:
        raise HTTPException(503, "connexion Google momentanément indisponible") from e
    if u is None:
        raise HTTPException(401, "session Google expirée ou invalide")
    return u


def acces(request: Request) -> dict[str, Any]:
    """Accès par code d'accès, ou par compte Google relié à une ferme."""
    jeton = _jeton(request)
    if jeton and comptes.ressemble_a_un_jeton(jeton):
        u = _compte(jeton)
        a = comptes.acces_par_compte(u["id"])
        if a is None:          # première connexion : Gmail enregistré par l'administrateur ?
            a = comptes.reconnaitre(u)
            if a is not None:
                store.journaliser(f"ferme{a['ferme_id']}:{u['email'] or u['id']}",
                                  "compte Google reconnu (mobile)", str(a["ferme_id"]))
        if a is None:
            raise HTTPException(403, COMPTE_NON_RELIE)
        return a
    a = ferme.acces_par_code(jeton) if jeton else None
    if a is None:
        raise HTTPException(401, "code d'accès absent, inconnu ou désactivé")
    return a


def _bassin(bassin: str, a: dict[str, Any]) -> dict[str, Any]:
    b = ferme.bassin_de_ferme(bassin, int(a["ferme_id"]))
    if b is None:
        raise HTTPException(404, "bassin introuvable")
    return b


def _par(a: dict[str, Any]) -> str:
    return f"ferme{a['ferme_id']}:{a['nom']}"


@app.exception_handler(ValueError)
def _erreur_valeur(_: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, status_code=422)


# --------------------------------------------------------------------------- routes
# Modèles de réponse (schéma OpenAPI → types de l'app) sans changer le JSON : une clé absente
# du dictionnaire renvoyé reste absente (voir modeles_api.py et tests/test_modeles_api.py).
_TEL_QUEL = {"response_model_exclude_unset": True}
# E08 : à monter quand une route change sans rester compatible (VERSION_API), et APP_MIN quand
# les anciennes apps ne doivent plus parler à ce serveur (elles affichent « Mettre à jour l'app »).
VERSION_API = 1
APP_MIN = 1
@app.get("/api/sante", response_model=M.Sante, **_TEL_QUEL)
def sante() -> dict[str, Any]:
    # E08 : version de l'API, et plus vieille version de l'app encore acceptée.
    return {"etat": "ok", "api": VERSION_API, "app_min": APP_MIN}


@app.get("/api/moi", response_model=M.Moi, **_TEL_QUEL)
def moi(a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    if a.get("compte"):
        comptes.completer_copie(a["compte"])
    return {"ferme": a["ferme"], "ferme_id": a["ferme_id"], "nom": a["nom"]}


class Liaison(BaseModel):
    code: str = Field(min_length=4, max_length=200)


@app.post("/api/lier", response_model=M.Moi, **_TEL_QUEL)
def lier(corps: Liaison, request: Request) -> dict[str, Any]:
    """Relie le compte Google de la session à la ferme d'un code d'accès (une seule fois)."""
    u = _compte(_jeton(request))
    r = comptes.lier(u, corps.code.strip())
    store.journaliser(f"ferme{r['ferme_id']}:{u['email'] or u['id']}", "compte Google relié (mobile)",
                      str(r["ferme_id"]) + ("" if r["recopie_faite"] else
                                            " · copie Supabase échouée : relier de nouveau pour la "
                                            "position et les photos"))
    return {"ferme": r["ferme"], "ferme_id": r["ferme_id"], "nom": u["nom"]}


@app.delete("/api/lier", response_model=M.Deliaison, **_TEL_QUEL)
def delier(request: Request) -> dict[str, bool]:
    """Coupe le lien entre le compte Google de la session et sa ferme (avant la suppression du
    compte dans Supabase). Sans lien, renvoie ``delie: false``."""
    u = _compte(_jeton(request))
    ok = comptes.delier(u["id"])
    if ok:
        store.journaliser(f"compte:{u['email'] or u['id']}", "compte Google délié (mobile)", u["id"])
    return {"delie": ok}


@app.get("/api/fiche", response_model=list[M.ChampFiche], **_TEL_QUEL)
def fiche_schema(a: dict[str, Any] = Depends(acces)) -> list[dict[str, Any]]:
    return ferme.schema_fiche(int(a["ferme_id"]))    # prix et monnaie du responsable


@app.get("/api/mesures", response_model=list[M.Mesure], **_TEL_QUEL)
def mesures_schema(a: dict[str, Any] = Depends(acces)) -> list[dict[str, Any]]:
    """Grandeurs saisissables, avec leur seuil d'alerte et sa source quand elles en ont un."""
    rep = terrain.reperes()
    out = []
    for m in terrain.MESURES:
        d: dict[str, Any] = {"cle": m.cle, "libelle": m.libelle, "unite": m.unite, "mini": m.mini,
                             "maxi": m.maxi, "pas": m.pas, "groupe": m.groupe, "aide": m.aide}
        if m.cle in rep:
            d["seuil"] = {k: rep[m.cle][k] for k in ("bas", "haut", "texte", "source")}
        out.append(d)
    return out


@app.get("/api/reperes", response_model=dict[str, M.Repere], **_TEL_QUEL)
def reperes(a: dict[str, Any] = Depends(acces)) -> dict[str, dict[str, Any]]:
    """Seuils d'alerte des mesures (o2, no2, tss, imhoff, alk, po4, co2, nh3_libre, ph)."""
    return terrain.reperes()


def _resume_bassin(b: dict[str, Any]) -> dict[str, Any]:
    ref = ferme.plan_reference(b["bassin"])
    return {"bassin": b["bassin"], "nom": b["nom"], "fiche": b["fiche"],
            "monnaie": str(b["fiche"].get("monnaie") or ""),
            "jour": ferme.jour_du_cycle(b), "archive_le": b.get("archive_le"),
            "plan": None if ref is None else {k: ref.get(k) for k in
                                              ("id", "statut", "message", "progression",
                                                    "fiche_calage", "version")}}


@app.get("/api/bassins", response_model=list[M.ResumeBassin], **_TEL_QUEL)
def bassins(a: dict[str, Any] = Depends(acces), archives: bool = False) -> list[dict[str, Any]]:
    return [_resume_bassin(b) for b in ferme.bassins_de(int(a["ferme_id"]), archives=archives)]


@app.post("/api/bassins", status_code=201, response_model=M.ResumeBassin, **_TEL_QUEL)
def creer_bassin(fiche: dict[str, Any], a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    bassin = ferme.creer_bassin(int(a["ferme_id"]), fiche, par=_par(a))
    store.journaliser(_par(a), "bassin créé (mobile)", bassin)
    ferme.demander_plan(bassin, par=_par(a))
    return _resume_bassin(_bassin(bassin, a))


@app.get("/api/bassins/{bassin}", response_model=M.ResumeBassin, **_TEL_QUEL)
def lire_bassin(bassin: str, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    return _resume_bassin(_bassin(bassin, a))


@app.delete("/api/bassins/{bassin}", response_model=M.ResumeBassin, **_TEL_QUEL)
def archiver_bassin(bassin: str, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    """R12 : archive (n'efface pas) ; le bassin quitte la liste et la journée, ses données restent."""
    _bassin(bassin, a)
    return _resume_bassin(ferme.archiver_bassin(bassin, par=_par(a)))


@app.get("/api/bassins/{bassin}/recalage", response_model=M.Recalage, **_TEL_QUEL)
def lire_recalage(bassin: str, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    return ferme.recalage(_bassin(bassin, a)["bassin"])


@app.post("/api/bassins/{bassin}/recalage", response_model=M.Recalage, **_TEL_QUEL)
def demander_recalage(bassin: str, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    """R10 : accord du responsable ; l'administrateur cale ensuite (page Calage)."""
    return ferme.demander_recalage(_bassin(bassin, a)["bassin"], par=_par(a))


@app.post("/api/bassins/{bassin}/plan", status_code=202, response_model=M.ResumeBassin, **_TEL_QUEL)
def relancer_plan(bassin: str, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    """Relance le calcul du plan de référence s'il a échoué (un plan prêt reste figé)."""
    b = _bassin(bassin, a)
    ref = ferme.plan_reference(bassin)
    if ref is not None and ref["statut"] != "echec":
        raise HTTPException(409, "le plan de référence existe déjà ; il est figé")
    ferme.demander_plan(bassin, par=_par(a))
    return _resume_bassin(b)


@app.get("/api/bassins/{bassin}/plan", response_model=M.Plan, **_TEL_QUEL,
         responses={304: {"description": "plan prêt inchangé depuis `depuis_version`"}})
def plan(bassin: str, a: dict[str, Any] = Depends(acces),
         depuis_version: int | None = None) -> Any:
    """Plan de référence. Avec ``depuis_version`` : 304 sans corps si le téléphone a déjà ce
    plan prêt (un plan prêt est figé : même version, même contenu)."""
    b = _bassin(bassin, a)
    ref = ferme.plan_reference(bassin)
    if ref is None:
        raise HTTPException(404, "pas de plan pour ce bassin")
    if depuis_version is not None and ref["statut"] == "pret" and ref["version"] == depuis_version:
        return Response(status_code=304)
    contenu = ferme.contenu_plan(int(ref["id"])) if ref["statut"] == "pret" else None
    return {"plan": ref, "contenu": contenu, "mise_en_eau": b["fiche"]["mise_en_eau"]}


def _avec_messages(d: dict[str, Any], bassin: str) -> dict[str, Any]:
    d["messages"] = suivi.messages(bassin, ouverts=True)
    return d


@app.get("/api/bassins/{bassin}/jour/{j}", response_model=M.Journee, **_TEL_QUEL)
def jour(bassin: str, j: int, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    return _avec_messages(ferme.journee(_bassin(bassin, a), j), bassin)


@app.get("/api/bassins/{bassin}/aujourdhui", response_model=M.Journee, **_TEL_QUEL)
def aujourdhui(bassin: str, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    b = _bassin(bassin, a)
    return _avec_messages(ferme.journee(b, ferme.jour_du_cycle(b)), bassin)


@app.get("/api/bassins/{bassin}/messages", response_model=list[M.Message], **_TEL_QUEL)
def lire_messages(bassin: str, a: dict[str, Any] = Depends(acces)) -> list[dict[str, Any]]:
    _bassin(bassin, a)
    return suivi.messages(bassin)


class Suite(BaseModel):
    statut: str = Field(pattern="^(lu|fait)$")
    reponse: str = Field(default="", max_length=1000)


@app.post("/api/bassins/{bassin}/messages/{mid}", response_model=M.Message, **_TEL_QUEL)
def suite_message(bassin: str, mid: int, s: Suite,
                  a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    _bassin(bassin, a)
    try:
        m = suivi.marquer(mid, bassin, s.statut, reponse=s.reponse)
    except LookupError:
        raise HTTPException(404, "message introuvable") from None
    store.journaliser(_par(a), f"message {s.statut} (mobile)",
                      f"{bassin} n° {mid}" + (" + réponse" if s.reponse.strip() else ""))
    return m


class Saisie(BaseModel):
    valeurs: dict[str, float | None] = Field(default_factory=dict)
    remarque: str = Field(default="", max_length=1000)
    # Secondes écoulées depuis la saisie sur le téléphone (0 ou absent : à l'instant).
    age_s: float | None = Field(default=None, ge=0)


@app.put("/api/bassins/{bassin}/jour/{j}", response_model=M.JourneeEnregistree, **_TEL_QUEL)
def saisir(bassin: str, j: int, s: Saisie, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    b = _bassin(bassin, a)
    res = ferme.enregistrer_journee(b, j, s.valeurs, par=_par(a), remarque=s.remarque,
                                    age_s=s.age_s)
    store.journaliser(_par(a), "mesures (mobile)", f"{bassin} j{j} : {res['enregistrees']}")
    return res


@app.get("/api/bassins/{bassin}/comparaison", response_model=M.Comparaison, **_TEL_QUEL)
def comparer(bassin: str, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    return ferme.comparaison(_bassin(bassin, a))


@app.get("/api/journee", response_model=M.JourneeFerme, **_TEL_QUEL)
def journee_ferme(a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    """Journée du jour (jour du cycle de chacun) de tous les bassins de la ferme."""
    return {"date": store.aujourdhui().isoformat(),
            "bassins": [{"bassin": b["bassin"], "nom": b["nom"],
                         "journee": _avec_messages(ferme.journee(b, ferme.jour_du_cycle(b)),
                                                   b["bassin"])}
                        for b in ferme.bassins_de(int(a["ferme_id"]))]}


class EntreeJournal(BaseModel):
    uuid: str = Field(min_length=1, max_length=100)
    type: str = Field(max_length=20)
    bassin: str = Field(default="", max_length=200)
    jour: int | None = None
    corps: dict[str, Any] = Field(default_factory=dict)
    age_s: float | None = Field(default=None, ge=0)     # secondes écoulées depuis la saisie


class LotJournal(BaseModel):
    entrees: list[EntreeJournal] = Field(max_length=journal_mobile.LOT_MAX)


@app.post("/api/journal", response_model=M.ReponseJournal, **_TEL_QUEL)
def envoyer_journal(lot: LotJournal, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    """Lot d'entrées du téléphone (mesure, tâche, bilan, message), idempotent par ``uuid`` :
    chaque entrée est acceptée ou refusée seule, avec son motif."""
    res = journal_mobile.recevoir(int(a["ferme_id"]), [e.model_dump() for e in lot.entrees],
                                  par=_par(a))
    store.journaliser(_par(a), "journal (mobile)",
                      f"{len(res['acceptees'])} acceptée(s) dont {res['doublons']} doublon(s), "
                      f"{len(res['refusees'])} refusée(s)")
    return res


@app.get("/api/bassins/{bassin}/journal", response_model=list[M.EntreeRecue], **_TEL_QUEL)
def historique(bassin: str, type: str | None = None, jour: int | None = None,
               a: dict[str, Any] = Depends(acces)) -> list[dict[str, Any]]:
    """Historique du bassin (J08) : entrées reçues des téléphones, les plus récentes d'abord."""
    _bassin(bassin, a)
    if type is not None and type not in journal_mobile.TYPES:
        raise HTTPException(422, "type : mesure, tache, bilan ou message")
    es = journal_mobile.entrees(bassin, type_=type, ferme_id=int(a["ferme_id"]), jour=jour)
    return [{k: e[k] for k in ("uuid", "type", "bassin", "jour", "corps", "par", "recu_le")}
            for e in reversed(es)][:500]


@app.get("/api/aujourdhui", response_model=M.DateServeur, **_TEL_QUEL)
def date_serveur() -> dict[str, str]:
    return {"date": store.aujourdhui().isoformat()}


# --------------------------------------------------------------------------- recherche (étape 12)
# Le chercheur se connecte avec son compte Google (pas de ferme à lui) ; ses droits sont ceux du
# projet dans Supabase (voir recherche.py). Chaque appel de données est noté au journal des accès.
def _ouvrir(request: Request, projet: str, action: str, quoi: str) -> list[dict[str, Any]]:
    try:
        return recherche.autoriser(_jeton(request), projet, action, quoi)
    except recherche.Refus as e:
        raise HTTPException(e.code, str(e)) from e


@app.get("/api/recherche/donnees", response_model=M.DonneesRecherche, **_TEL_QUEL)
def recherche_donnees(projet: str, request: Request) -> dict[str, Any]:
    """X05 : mesures, journal et fiches des fermes consentantes du projet, anonymisés."""
    return recherche.donnees(_ouvrir(request, projet, "consulter", "les mesures, tâches et fiches"), projet)


@app.get("/api/recherche/donnees.csv", response_class=Response,
         responses={200: {"content": {"text/csv": {}}}})
def recherche_csv(projet: str, request: Request) -> Response:
    """X06 : les mêmes données en CSV (format long), à joindre au dictionnaire des variables."""
    d = recherche.donnees(_ouvrir(request, projet, "exporter", "les mesures, tâches et fiches (CSV)"), projet)
    nom = f"bftsim-donnees-{store.aujourdhui().isoformat()}.csv"
    return Response(recherche.csv_donnees(d), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{nom}"'})


@app.get("/api/recherche/dictionnaire", response_model=list[M.VariableRecherche], **_TEL_QUEL)
def recherche_dictionnaire() -> list[dict[str, Any]]:
    """X06 : variables exportées (unités, bornes, seuils et leurs sources). Rien de privé."""
    return recherche.dictionnaire()


@app.get("/api/recherche/dictionnaire.csv", response_class=Response,
         responses={200: {"content": {"text/csv": {}}}})
def recherche_dictionnaire_csv() -> Response:
    return Response(recherche.csv_dictionnaire(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="bftsim-dictionnaire.csv"'})


# --------------------------------------------------------------------------- recherche (étape 13)
# Simulations, comparaison, essais, stratégie et références. Les simulations n'utilisent aucune
# donnée de ferme : il suffit d'être chercheur (recherche.chercheur). L'analyse d'un essai lit les
# données du projet et passe donc par le consentement des fermes et le journal des accès.
def chercheur(request: Request) -> str:
    try:
        return recherche.chercheur(_jeton(request))
    except recherche.Refus as e:
        raise HTTPException(e.code, str(e)) from e


def _simulation(sid: int, par: str) -> dict[str, Any]:
    s = simulations.lire(sid, par)
    if s is None:
        raise HTTPException(404, "simulation introuvable")
    return s


@app.get("/api/recherche/scenarios", response_model=M.CatalogueSimulations, **_TEL_QUEL)
def recherche_scenarios(_par: str = Depends(chercheur)) -> dict[str, Any]:
    """X08 : scénarios d'exemple, curseurs réglables, libellés des indicateurs et des séries."""
    return {"scenarios": simulations.scenarios(), "reglages": simulations.reglages(),
            "indicateurs": simulations.indicateurs_libelles(None),
            "series": simulations.series_libelles()}


@app.post("/api/recherche/simulations", status_code=202, response_model=M.ResumeSimulation, **_TEL_QUEL)
def recherche_lancer(d: M.DemandeSimulation, par: str = Depends(chercheur)) -> dict[str, Any]:
    """X08 : lance un scénario dans la file des calculs (3 au plus en même temps)."""
    try:
        sid = simulations.soumettre(d.scenario, d.reglages.model_dump(exclude_none=True), par)
    except OverflowError as e:
        raise HTTPException(429, str(e)) from e
    return {k: v for k, v in _simulation(sid, par).items()
            if k in M.ResumeSimulation.model_fields}


@app.get("/api/recherche/simulations", response_model=list[M.ResumeSimulation], **_TEL_QUEL)
def recherche_simulations(par: str = Depends(chercheur)) -> list[dict[str, Any]]:
    """X09 : mes simulations, de la plus récente à la plus ancienne."""
    return simulations.lister(par)


@app.get("/api/recherche/simulations/{sid}", response_model=M.Simulation, **_TEL_QUEL)
def recherche_simulation(sid: int, par: str = Depends(chercheur)) -> dict[str, Any]:
    """X09, X18 : état, résultat et traçabilité (modèle, code, scénario, réglages)."""
    return _simulation(sid, par)


@app.delete("/api/recherche/simulations/{sid}", response_model=M.ResumeSimulation, **_TEL_QUEL)
def recherche_annuler(sid: int, par: str = Depends(chercheur)) -> dict[str, Any]:
    _simulation(sid, par)
    simulations.annuler(sid, par)
    return {k: v for k, v in _simulation(sid, par).items() if k in M.ResumeSimulation.model_fields}


@app.get("/api/recherche/simulations/{sid}/csv", response_class=Response,
         responses={200: {"content": {"text/csv": {}}}})
def recherche_simulation_csv(sid: int, par: str = Depends(chercheur)) -> Response:
    """X18 : séries journalières avec l'empreinte du modèle et la version du code sur chaque ligne."""
    s = _simulation(sid, par)
    if s["resultat"] is None:
        raise HTTPException(409, "simulation pas encore terminée")
    return Response(simulations.csv_simulation(s), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="bftsim-simulation-{sid}.csv"'})


@app.get("/api/recherche/comparaison", response_model=M.ComparaisonSimulations, **_TEL_QUEL)
def recherche_comparaison(a: int, b: int, par: str = Depends(chercheur)) -> dict[str, Any]:
    """X10 : écarts de B à A, avec les mêmes règles que la page « Comparer » du tableau de bord."""
    sa, sb = _simulation(a, par), _simulation(b, par)
    if sa["resultat"] is None or sb["resultat"] is None:
        raise HTTPException(409, "les deux simulations doivent être terminées")
    return simulations.comparer(sa, sb)


@app.get("/api/recherche/essais/analyse", response_model=M.AnalyseEssai, **_TEL_QUEL)
def recherche_analyse(projet: str, variable: str, temoin: str, traite: str, j_debut: int, j_fin: int,
                      request: Request) -> dict[str, Any]:
    """X13 : moyenne par bassin sur la fenêtre, puis traité − témoin avec un intervalle de Welch."""
    bt = [x for x in temoin.split(",") if x]
    bx = [x for x in traite.split(",") if x]
    if not bt or not bx or set(bt) & set(bx):
        raise HTTPException(422, "il faut des bassins témoins et traités, tous différents")
    if j_fin < j_debut:
        raise HTTPException(422, "la fin de l'essai est avant son début")
    if variable not in {v["variable"] for v in recherche.dictionnaire()}:
        raise HTTPException(422, f"variable inconnue : {variable}")
    d = recherche.donnees(_ouvrir(request, projet, "consulter", "les mesures (analyse d'un essai)"), projet)
    moy = simulations.moyennes_bassins(d, variable, bt + bx, j_debut, j_fin)
    res = simulations.analyse([moy[b] for b in bt if moy[b] is not None],
                              [moy[b] for b in bx if moy[b] is not None])
    return {"variable": variable, "j_debut": j_debut, "j_fin": j_fin, "bassins": moy, **res}


@app.get("/api/recherche/strategie", response_model=M.Strategie, **_TEL_QUEL)
def recherche_strategie(_par: str = Depends(chercheur)) -> dict[str, Any]:
    """X17 : coût par kg de chaque système, comme l'onglet « Coûts détaillés » du tableau de bord."""
    return simulations.strategie()


@app.get("/api/recherche/references", response_model=list[M.Reference], **_TEL_QUEL)
def recherche_references() -> list[dict[str, Any]]:
    """X14 : bibliothèque des sources (REFERENCES.md). Rien de privé."""
    return simulations.references()


# --------------------------------------------------------------------------- tableau de bord web
# Application à part (son propre schéma OpenAPI) ; la limite de débit et CORS s'y appliquent aussi.
app.mount("/api/dashboard", api_dashboard.app, name="dashboard")


# --------------------------------------------------------------------------- app mobile
@app.get("/", include_in_schema=False)
def accueil() -> FileResponse:
    return FileResponse(MOBILE / "index.html", headers={"Cache-Control": "no-cache"})


@app.get("/sw.js", include_in_schema=False)
def service_worker() -> FileResponse:
    # À la racine pour que le service worker couvre toute l'app.
    return FileResponse(MOBILE / "sw.js", media_type="text/javascript",
                        headers={"Cache-Control": "no-cache"})


app.mount("/app", StaticFiles(directory=MOBILE), name="mobile")
