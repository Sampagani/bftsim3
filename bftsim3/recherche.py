"""Données des fermes pour la recherche (app mobile, étape 12 : X05, X06).

Un chercheur ne lit les données d'une ferme que si elle a rejoint son projet ET accepté le
partage (tables Supabase ``projets``, ``consentements`` : voir
``supabase/migrations/20261223090000_projets_consentements.sql``). Le serveur ne décide pas
seul : il appelle la fonction Supabase ``ouvrir_donnees`` avec la session du chercheur. Elle
vérifie qu'il est membre du projet, note l'accès dans ``journal_acces_donnees`` (visible par
l'éleveur) et rend les fermes consentantes avec leur alias. Pas de données sans ligne au journal.

Ce qui sort (anonymisé) :

- pour chaque ferme : son alias (``F-3A2C``, propre au projet) ; ni nom, ni code, ni
  téléphone, ni position ;
- pour chaque bassin : un alias (``F-3A2C/B1``), la fiche technique sans le nom ni les prix,
  les mesures par jour du cycle, le nombre de tâches faites, reportées ou annulées et la
  présence d'un bilan ; pas les remarques, observations ni messages (texte libre, qui peut
  contenir des noms).

Mode d'essai (banc de captures, tests) : sans ``SUPABASE_URL`` et avec
``BFTSIM_RECHERCHE_ESSAI=1``, un code d'accès valide ouvre les données de toutes les fermes du
serveur. Jamais quand Supabase est réglé.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import urllib.error
import uuid
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from bftsim3 import comptes, ferme, journal_mobile, terrain

ACTIONS = ("consulter", "exporter")

# Fiche technique partagée : ni le nom du bassin, ni la monnaie, ni les prix (données commerciales).
FICHE_PARTAGEE: tuple[tuple[str, str, str], ...] = (
    ("mise_en_eau", "Date de mise en eau", "date"),
    ("duree_j", "Durée prévue du cycle", "j"),
    ("volume_m3", "Volume d'eau", "m³"),
    ("profondeur_m", "Profondeur", "m"),
    ("n_poissons", "Poissons mis en charge", "nombre"),
    ("poids_initial_g", "Poids moyen à la mise en charge", "g"),
    ("temperature_c", "Température prévue", "°C"),
    ("ration_pct", "Ration", "% biomasse/j"),
    ("carbone", "Source de carbone", ""),
    ("ratio_cn", "Rapport C/N visé", ""),
    ("probiotique_j", "Probiotique tous les", "j"),
    ("mes_cible", "MES visées", "mg/L"),
    ("o2_cible", "Oxygène visé", "mg/L"),
    ("kla", "Aération (kLa)", "1/h"),
    ("echange_eau", "Renouvellement d'eau (1 = oui)", "0/1"),
    ("curage", "Curage des boues (1 = oui)", "0/1"),
)
TACHES = (("taches_faites", "Tâches du plan faites", "nombre"),
          ("taches_reportees", "Tâches reportées", "nombre"),
          ("taches_annulees", "Tâches annulées", "nombre"),
          ("bilan_du_soir", "Bilan du soir rempli (1 = oui)", "0/1"))


class Refus(Exception):
    """Accès refusé ; ``code`` est le statut HTTP à rendre."""

    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


# --------------------------------------------------------------------------- autorisation
def essai_actif() -> bool:
    return not comptes.actif() and os.environ.get("BFTSIM_RECHERCHE_ESSAI", "").strip() == "1"


def alias_essai(projet: str, ferme_id: int) -> str:
    return "F-" + hashlib.md5(f"{projet}:{ferme_id}".encode()).hexdigest()[:4].upper()


def _projet_valide(projet: str) -> str:
    try:
        return str(uuid.UUID(projet))
    except (ValueError, AttributeError, TypeError) as e:
        raise Refus(422, "identifiant de projet invalide") from e


def _rpc_ouvrir(jeton: str, projet: str, action: str, quoi: str) -> list[dict[str, Any]]:
    """Appelle ``ouvrir_donnees`` avec la session du chercheur (la base applique ses droits)."""
    cle = os.environ.get("SUPABASE_PUBLISHABLE_KEY", "").strip()
    try:
        rep = comptes._demande("POST", "/rest/v1/rpc/ouvrir_donnees", cle, jeton,
                               {"p": projet, "action": action, "quoi": quoi})
    except urllib.error.HTTPError as e:
        try:
            message = json.loads(e.read().decode("utf-8")).get("message") or ""
        except (ValueError, AttributeError):
            message = ""
        if e.code >= 500:
            raise Refus(503, "Supabase momentanément indisponible") from e
        code = e.code if e.code in (401, 403, 404) else 422
        raise Refus(code, message or "accès refusé") from e
    except (urllib.error.URLError, TimeoutError) as e:
        raise Refus(503, "Supabase injoignable") from e
    return [{"serveur_ferme_id": int(r["serveur_ferme_id"]), "alias": str(r["alias"])}
            for r in (rep or [])]


def autoriser(jeton: str, projet: str, action: str, quoi: str = "",
              path: Path | None = None) -> list[dict[str, Any]]:
    """Fermes consentantes du projet, avec leur alias ; l'accès est noté (voir le module)."""
    projet = _projet_valide(projet)
    if action not in ACTIONS:
        raise Refus(422, f"action inconnue : {action}")
    if not jeton:
        raise Refus(401, "session absente")
    if comptes.actif():
        if not comptes.ressemble_a_un_jeton(jeton):
            raise Refus(401, "connexion Google nécessaire pour la recherche")
        return _rpc_ouvrir(jeton, projet, action, quoi)
    if essai_actif():
        if ferme.acces_par_code(jeton, path) is None:
            raise Refus(401, "code d'accès absent, inconnu ou désactivé")
        return sorted(({"serveur_ferme_id": int(f["id"]), "alias": alias_essai(projet, int(f["id"]))}
                       for f in ferme.fermes(path)), key=lambda f: f["alias"])
    raise Refus(503, "recherche indisponible : Supabase n'est pas réglé sur ce serveur")


def chercheur(jeton: str, path: Path | None = None) -> str:
    """Identité de calcul d'un chercheur (« recherche:<id> ») pour les simulations (étape 13).

    Avec Supabase : session Google valide et rôle « chercheur » dans ``profils``. En mode essai :
    un code d'accès de ferme suffit (banc de captures, tests)."""
    if not jeton:
        raise Refus(401, "session absente")
    if comptes.actif():
        if not comptes.ressemble_a_un_jeton(jeton):
            raise Refus(401, "connexion Google nécessaire pour la recherche")
        try:
            u = comptes.utilisateur(jeton)
        except ConnectionError as e:
            raise Refus(503, "connexion Google momentanément indisponible") from e
        if u is None:
            raise Refus(401, "session Google expirée ou invalide")
        cle = os.environ.get("SUPABASE_PUBLISHABLE_KEY", "").strip()
        try:
            rep = comptes._demande("GET", f"/rest/v1/profils?select=role&id=eq.{u['id']}", cle, jeton)
        except (urllib.error.URLError, TimeoutError) as e:
            raise Refus(503, "Supabase injoignable") from e
        if not rep or (rep[0] or {}).get("role") != "chercheur":
            raise Refus(403, "réservé aux comptes chercheur")
        return f"recherche:{u['id']}"
    if essai_actif():
        a = ferme.acces_par_code(jeton, path)
        if a is None:
            raise Refus(401, "code d'accès absent, inconnu ou désactivé")
        return f"recherche:ferme{a['ferme_id']}"
    raise Refus(503, "recherche indisponible : Supabase n'est pas réglé sur ce serveur")


# --------------------------------------------------------------------------- données
def _nombre(v: Any) -> float | int | None:
    if v is None or isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    if x != x:
        return None
    return int(x) if x.is_integer() else round(x, 4)


def _fiche(fiche: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for cle, _, unite in FICHE_PARTAGEE:
        if cle not in fiche or fiche[cle] in (None, ""):
            continue
        v = fiche[cle]
        if unite == "0/1":
            out[cle] = 1 if v in (True, 1, "1", "true", "oui") else 0
        elif unite in ("date", ""):
            out[cle] = str(v)
        elif (n := _nombre(v)) is not None:
            out[cle] = n
    return out


def _taches_par_jour(bassin: str, ferme_id: int, path: Path | None) -> dict[int, dict[str, int]]:
    """Dernier état de chaque tâche, compté par jour ; bilan rempli ou non (sans son texte)."""
    etat: dict[tuple[int, str], str] = {}
    bilans: set[int] = set()
    for e in journal_mobile.entrees(bassin, ferme_id=ferme_id, path=path):
        j = int(e["jour"])
        if e["type"] == "tache":
            etat[(j, str(e["corps"].get("tache") or ""))] = str(e["corps"].get("etat") or "")
        elif e["type"] == "bilan":
            bilans.add(j)
    out: dict[int, dict[str, int]] = {}
    for (j, _), et in etat.items():
        d = out.setdefault(j, {})
        nom = {"fait": "taches_faites", "plus_tard": "taches_reportees", "annule": "taches_annulees"}.get(et)
        if nom:
            d[nom] = d.get(nom, 0) + 1
    for j in bilans:
        out.setdefault(j, {})["bilan_du_soir"] = 1
    return out


def _cles_mesures() -> list[str]:
    return [m.cle for m in terrain.MESURES] + ["nh3_libre"]


def donnees(fermes: list[dict[str, Any]], projet: str, path: Path | None = None) -> dict[str, Any]:
    """Données anonymisées des fermes données par :func:`autoriser`."""
    cles = _cles_mesures()
    sortie = []
    for f in fermes:
        fid = int(f["serveur_ferme_id"])
        bassins = sorted(ferme.bassins_de(fid, path, archives=True), key=lambda b: (b["cree_le"], b["bassin"]))
        liste = []
        for i, b in enumerate(bassins, start=1):
            debut = date.fromisoformat(b["fiche"]["mise_en_eau"])
            jours: dict[int, dict[str, Any]] = {}
            df = terrain.tableau(b["bassin"], path)
            for _, r in df.iterrows():
                j = (r["jour"] - debut).days
                vals = {k: _nombre(r[k]) for k in cles if k in r}
                vals = {k: v for k, v in vals.items() if v is not None}
                if vals:
                    jours[j] = {"j": j, "date": r["jour"].isoformat(), "mesures": vals}
            for j, t in _taches_par_jour(b["bassin"], fid, path).items():
                jours.setdefault(j, {"j": j, "date": date.fromordinal(debut.toordinal() + j).isoformat(),
                                     "mesures": {}})["taches"] = t
            plan = ferme.plan_reference(b["bassin"], path)
            liste.append({
                "alias": f"{f['alias']}/B{i}",
                "fiche": _fiche(b["fiche"]),
                "plan": ({"version": int(plan.get("version") or 0), "duree_j": int(plan["duree_d"]),
                          "statut": plan["statut"]} if plan else None),
                "jours": [jours[j] for j in sorted(jours)],
            })
        sortie.append({"alias": f["alias"], "bassins": liste})
    return {"projet": projet, "genere_le": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "fermes": sortie}


# --------------------------------------------------------------------------- dictionnaire et CSV
def dictionnaire() -> list[dict[str, Any]]:
    """Variables exportées : nom, libellé, unité, groupe, bornes, seuil d'alerte et sa source."""
    rep = terrain.reperes()
    out: list[dict[str, Any]] = []
    for cle, libelle, unite in FICHE_PARTAGEE:
        out.append({"variable": f"fiche.{cle}", "libelle": libelle, "unite": unite, "groupe": "Fiche du bassin",
                    "origine": "fiche saisie à la création du bassin"})
    for m in terrain.MESURES:
        d: dict[str, Any] = {"variable": m.cle, "libelle": m.libelle, "unite": m.unite, "groupe": m.groupe,
                             "mini": m.mini, "maxi": m.maxi, "origine": "mesure saisie par l'éleveur"}
        if m.cle in rep:
            d.update({"seuil_bas": rep[m.cle]["bas"], "seuil_haut": rep[m.cle]["haut"],
                      "source_seuil": rep[m.cle]["source"]})
        out.append(d)
    d = {"variable": "nh3_libre", "libelle": "Ammoniac libre (calculé)", "unite": "mg NH₃/L", "groupe": "Eau",
         "origine": "calculé depuis TAN, pH et température (terrain.nh3_libre)"}
    if "nh3_libre" in rep:
        d.update({"seuil_bas": rep["nh3_libre"]["bas"], "seuil_haut": rep["nh3_libre"]["haut"],
                  "source_seuil": rep["nh3_libre"]["source"]})
    out.append(d)
    for cle, libelle, unite in TACHES:
        out.append({"variable": cle, "libelle": libelle, "unite": unite, "groupe": "Journal",
                    "origine": "journal de l'app (dernier état de chaque tâche du jour)"})
    return out


COLONNES_DICTIONNAIRE = ("variable", "libelle", "unite", "groupe", "mini", "maxi", "seuil_bas",
                         "seuil_haut", "source_seuil", "origine")
COLONNES_DONNEES = ("ferme", "bassin", "j", "date", "variable", "valeur", "unite")


def _csv(colonnes: tuple[str, ...], lignes: list[dict[str, Any]]) -> str:
    tampon = io.StringIO()
    w = csv.DictWriter(tampon, fieldnames=list(colonnes), extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for ligne in lignes:
        w.writerow({k: ("" if ligne.get(k) is None else ligne.get(k)) for k in colonnes})
    return tampon.getvalue()


def csv_dictionnaire() -> str:
    return _csv(COLONNES_DICTIONNAIRE, dictionnaire())


def csv_donnees(d: dict[str, Any]) -> str:
    """Format long : une ligne par ferme, bassin, jour et variable (fiche : j vide)."""
    unites = {v["variable"]: v["unite"] for v in dictionnaire()}
    lignes: list[dict[str, Any]] = []
    for f in d["fermes"]:
        for b in f["bassins"]:
            base = {"ferme": f["alias"], "bassin": b["alias"]}
            for cle, v in b["fiche"].items():
                lignes.append({**base, "variable": f"fiche.{cle}", "valeur": v, "unite": unites.get(f"fiche.{cle}", "")})
            for jour in b["jours"]:
                for cle, v in {**jour["mesures"], **jour.get("taches", {})}.items():
                    lignes.append({**base, "j": jour["j"], "date": jour["date"], "variable": cle, "valeur": v,
                                   "unite": unites.get(cle, "")})
    return _csv(COLONNES_DONNEES, lignes)
