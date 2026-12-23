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
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from bftsim3 import comptes, ferme, jobs, journal_mobile, store, suivi, terrain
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
@app.get("/api/sante", response_model=M.Sante, **_TEL_QUEL)
def sante() -> dict[str, str]:
    return {"etat": "ok"}


@app.get("/api/moi", response_model=M.Moi, **_TEL_QUEL)
def moi(a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    return {"ferme": a["ferme"], "ferme_id": a["ferme_id"], "nom": a["nom"]}


class Liaison(BaseModel):
    code: str = Field(min_length=4, max_length=200)


@app.post("/api/lier", response_model=M.Moi, **_TEL_QUEL)
def lier(corps: Liaison, request: Request) -> dict[str, Any]:
    """Relie le compte Google de la session à la ferme d'un code d'accès (une seule fois)."""
    u = _compte(_jeton(request))
    r = comptes.lier(u, corps.code.strip())
    store.journaliser(f"ferme{r['ferme_id']}:{u['email'] or u['id']}", "compte Google relié (mobile)",
                      str(r["ferme_id"]))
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
            "jour": ferme.jour_du_cycle(b),
            "plan": None if ref is None else {k: ref.get(k) for k in
                                              ("id", "statut", "message", "progression",
                                                    "fiche_calage", "version")}}


@app.get("/api/bassins", response_model=list[M.ResumeBassin], **_TEL_QUEL)
def bassins(a: dict[str, Any] = Depends(acces)) -> list[dict[str, Any]]:
    return [_resume_bassin(b) for b in ferme.bassins_de(int(a["ferme_id"]))]


@app.post("/api/bassins", status_code=201, response_model=M.ResumeBassin, **_TEL_QUEL)
def creer_bassin(fiche: dict[str, Any], a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    bassin = ferme.creer_bassin(int(a["ferme_id"]), fiche, par=_par(a))
    store.journaliser(_par(a), "bassin créé (mobile)", bassin)
    ferme.demander_plan(bassin, par=_par(a))
    return _resume_bassin(_bassin(bassin, a))


@app.get("/api/bassins/{bassin}", response_model=M.ResumeBassin, **_TEL_QUEL)
def lire_bassin(bassin: str, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    return _resume_bassin(_bassin(bassin, a))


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


@app.put("/api/bassins/{bassin}/jour/{j}", response_model=M.JourneeEnregistree, **_TEL_QUEL)
def saisir(bassin: str, j: int, s: Saisie, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    b = _bassin(bassin, a)
    res = ferme.enregistrer_journee(b, j, s.valeurs, par=_par(a), remarque=s.remarque)
    store.journaliser(_par(a), "mesures (mobile)", f"{bassin} j{j} : {res['enregistrees']}")
    return res


@app.get("/api/bassins/{bassin}/comparaison", response_model=M.Comparaison, **_TEL_QUEL)
def comparer(bassin: str, a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    return ferme.comparaison(_bassin(bassin, a))


@app.get("/api/journee", response_model=M.JourneeFerme, **_TEL_QUEL)
def journee_ferme(a: dict[str, Any] = Depends(acces)) -> dict[str, Any]:
    """Journée du jour (jour du cycle de chacun) de tous les bassins de la ferme."""
    return {"date": date.today().isoformat(),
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
    return {"date": date.today().isoformat()}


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
