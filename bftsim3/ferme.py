"""Suivi d'élevage sur ferme : fermes, accès des éleveurs, fiche de bassin, plan du jour 0.

Le parcours :

1. un administrateur crée une **ferme** et un **code d'accès** pour l'éleveur ;
2. l'éleveur (app mobile) remplit la **fiche du bassin** (volume, poissons, poids initial,
   aliment, aération, prix…) ;
3. le serveur calcule le **plan de référence** : simulation complète sur la durée choisie, avec
   les consignes et les prélèvements jour par jour. Ce plan est **figé** : la base refuse toute
   modification une fois qu'il est prêt (déclencheur SQLite). C'est la prévision du jour 0 qu'on
   compare ensuite aux mesures ;
4. chaque jour, l'éleveur lit ses consignes, saisit ce qu'il a mesuré et ce qu'il a réellement
   fait (aliment distribué…) ; les mesures vont dans les mêmes tables que la saisie terrain, donc
   directement dans la page Calage.

Un administrateur peut choisir pour chaque ferme une **fiche de calage validée** : elle est
appliquée aux plans calculés ensuite, et une copie en est gardée dans le plan. Sans fiche (ou si
la fiche a été retirée depuis), le plan est calculé avec les paramètres par défaut, non calés.

Les **alertes sur mesure réelle passent avant le plan** : le plan vient d'un modèle non validé.

Chaque ferme ne voit que ses bassins : toute lecture passe par :func:`bassin_de_ferme`.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import secrets
import unicodedata
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from bftsim3 import eaux, limites, terrain
from bftsim3.engine import _HEURE_DEPART
from bftsim3.store import aujourdhui, connexion

Rapport = Callable[[float, str], None]

_SCHEMA = """
CREATE TABLE IF NOT EXISTS fermes (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nom       TEXT NOT NULL UNIQUE,
    cree_le   TEXT NOT NULL,
    cree_par  TEXT NOT NULL DEFAULT '',
    fiche_calage_id  INTEGER
);
CREATE TABLE IF NOT EXISTS acces_ferme (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    ferme_id        INTEGER NOT NULL REFERENCES fermes(id),
    nom             TEXT NOT NULL,
    jeton_hash      TEXT NOT NULL UNIQUE,
    actif           INTEGER NOT NULL DEFAULT 1,
    cree_le         TEXT NOT NULL,
    cree_par        TEXT NOT NULL DEFAULT '',
    dernier_usage   TEXT
);
CREATE TABLE IF NOT EXISTS bassins_ferme (
    bassin    TEXT PRIMARY KEY,
    ferme_id  INTEGER NOT NULL REFERENCES fermes(id),
    nom       TEXT NOT NULL,
    fiche     TEXT NOT NULL,
    cree_le   TEXT NOT NULL,
    cree_par  TEXT NOT NULL DEFAULT '',
    UNIQUE (ferme_id, nom)
);
CREATE TABLE IF NOT EXISTS plans (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    bassin            TEXT NOT NULL REFERENCES bassins_ferme(bassin),
    reference         INTEGER NOT NULL DEFAULT 1,
    statut            TEXT NOT NULL CHECK (statut IN ('calcul', 'pret', 'echec')),
    calcul_id         INTEGER,
    duree_d           INTEGER NOT NULL,
    fiche             TEXT NOT NULL,
    params            TEXT NOT NULL,
    empreinte_modele  TEXT NOT NULL,
    fiche_calage      TEXT,
    contenu           TEXT,
    message           TEXT NOT NULL DEFAULT '',
    cree_le           TEXT NOT NULL,
    cree_par          TEXT NOT NULL DEFAULT '',
    pret_le           TEXT
);
CREATE TABLE IF NOT EXISTS demandes_recalage (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    bassin     TEXT NOT NULL REFERENCES bassins_ferme(bassin),
    demande_le TEXT NOT NULL,
    par        TEXT NOT NULL DEFAULT '',
    traitee_le TEXT
);
CREATE TRIGGER IF NOT EXISTS plans_figes BEFORE UPDATE ON plans
WHEN OLD.statut = 'pret'
BEGIN
    SELECT RAISE(ABORT, 'plan figé : un plan prêt ne se modifie pas');
END;
CREATE TRIGGER IF NOT EXISTS plans_non_supprimes BEFORE DELETE ON plans
WHEN OLD.statut = 'pret'
BEGIN
    SELECT RAISE(ABORT, 'plan figé : un plan prêt ne se supprime pas');
END;
CREATE TABLE IF NOT EXISTS utilisateurs_fermes (
    email     TEXT NOT NULL,
    ferme_id  INTEGER NOT NULL REFERENCES fermes(id),
    lie_le    TEXT NOT NULL,
    lie_par   TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (email, ferme_id)
);
CREATE TABLE IF NOT EXISTS bassins_terrain_ferme (
    bassin    TEXT PRIMARY KEY,
    ferme_id  INTEGER NOT NULL REFERENCES fermes(id),
    lie_le    TEXT NOT NULL,
    lie_par   TEXT NOT NULL DEFAULT ''
);
"""


class _Db:
    def __init__(self, path: Path | None = None):
        self.cm = connexion(path)

    def __enter__(self):
        con = self.cm.__enter__()
        con.executescript(_SCHEMA)
        _ajouter_colonnes(con)
        return con

    def __exit__(self, *exc):
        return self.cm.__exit__(*exc)


# Colonnes ajoutées après coup : une base créée avant elles les reçoit à la première connexion.
_COLONNES_AJOUTEES = (("fermes", "fiche_calage_id", "INTEGER"), ("plans", "fiche_calage", "TEXT"),
                      ("bassins_ferme", "archive_le", "TEXT"))


def _ajouter_colonnes(con: Any) -> None:
    for table, col, typ in _COLONNES_AJOUTEES:
        if col in {r[1] for r in con.execute(f"PRAGMA table_info({table})")}:
            continue
        try:
            con.execute(f"ALTER TABLE {table} ADD COLUMN {col} {typ}")
        except Exception as exc:                       # une autre connexion l'a ajoutée
            if "duplicate column" not in str(exc):
                raise


def _maintenant() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _hash(jeton: str) -> str:
    return hashlib.sha256(jeton.strip().encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------- comptes du tableau de bord
# Un opérateur du tableau de bord ne voit que les bassins de ses fermes : ceux créés par l'app
# mobile (bassins_ferme) et ceux saisis dans le tableau de bord puis rattachés à une ferme
# (bassins_terrain_ferme). Chercheurs et administrateurs voient tout.
def _email(email: str) -> str:
    return email.strip().lower()


def fermes_utilisateur(email: str, path: Path | None = None) -> list[int]:
    with _Db(path) as con:
        return [int(r[0]) for r in con.execute(
            "SELECT ferme_id FROM utilisateurs_fermes WHERE email = ? ORDER BY ferme_id",
            (_email(email),))]


def regler_fermes_utilisateur(email: str, ferme_ids: Sequence[int], *, par: str = "",
                              path: Path | None = None) -> None:
    """Remplace la liste des fermes du compte (liste vide : aucune ferme)."""
    adresse = _email(email)
    if not adresse:
        raise ValueError("adresse vide")
    with _Db(path) as con:
        connues = {int(r[0]) for r in con.execute("SELECT id FROM fermes")}
        inconnues = sorted(set(map(int, ferme_ids)) - connues)
        if inconnues:
            raise ValueError(f"ferme(s) introuvable(s) : {inconnues}")
        con.execute("DELETE FROM utilisateurs_fermes WHERE email = ?", (adresse,))
        con.executemany("INSERT INTO utilisateurs_fermes VALUES (?, ?, ?, ?)",
                        [(adresse, int(f), _maintenant(), par) for f in sorted(set(ferme_ids))])


def fermes_par_utilisateur(path: Path | None = None) -> dict[str, list[int]]:
    with _Db(path) as con:
        out: dict[str, list[int]] = {}
        for r in con.execute("SELECT email, ferme_id FROM utilisateurs_fermes ORDER BY ferme_id"):
            out.setdefault(str(r[0]), []).append(int(r[1]))
        return out


def ferme_du_bassin(bassin: str, path: Path | None = None) -> int | None:
    """Ferme d'un bassin (app mobile ou rattaché), ``None`` s'il n'est rattaché à aucune."""
    with _Db(path) as con:
        r = (con.execute("SELECT ferme_id FROM bassins_ferme WHERE bassin = ?", (bassin,)).fetchone()
             or con.execute("SELECT ferme_id FROM bassins_terrain_ferme WHERE bassin = ?",
                            (bassin,)).fetchone())
        return int(r[0]) if r else None


def rattacher_bassin_terrain(bassin: str, ferme_id: int, *, par: str = "",
                             path: Path | None = None) -> None:
    """Rattache à une ferme un bassin saisi dans le tableau de bord (pas un bassin de l'app)."""
    bassin = bassin.strip()
    if ferme(ferme_id, path) is None:
        raise ValueError(f"ferme {ferme_id} introuvable")
    with _Db(path) as con:
        if con.execute("SELECT 1 FROM bassins_ferme WHERE bassin = ?", (bassin,)).fetchone():
            raise ValueError(f"« {bassin} » est un bassin de l'app mobile : sa ferme ne change pas")
        con.execute("INSERT INTO bassins_terrain_ferme VALUES (?, ?, ?, ?) ON CONFLICT(bassin) "
                    "DO UPDATE SET ferme_id = excluded.ferme_id, lie_le = excluded.lie_le, "
                    "lie_par = excluded.lie_par", (bassin, int(ferme_id), _maintenant(), par))


def bassins_des_fermes(ferme_ids: Sequence[int], path: Path | None = None) -> set[str]:
    """Bassins (archivés compris) des fermes données."""
    ids = sorted({int(f) for f in ferme_ids})
    if not ids:
        return set()
    marques = ",".join("?" * len(ids))
    with _Db(path) as con:
        return {str(r[0]) for r in con.execute(
            f"SELECT bassin FROM bassins_ferme WHERE ferme_id IN ({marques}) "
            f"UNION SELECT bassin FROM bassins_terrain_ferme WHERE ferme_id IN ({marques})",
            (*ids, *ids))}


# --------------------------------------------------------------------------- fermes et accès
def creer_ferme(nom: str, *, par: str = "", path: Path | None = None) -> int:
    nom = " ".join(nom.split())
    if not nom:
        raise ValueError("nom de ferme vide")
    with _Db(path) as con:
        try:
            return int(con.execute("INSERT INTO fermes (nom, cree_le, cree_par) VALUES (?, ?, ?)",
                                   (nom, _maintenant(), par)).lastrowid)
        except Exception as exc:
            if "UNIQUE" in str(exc):
                raise ValueError(f"la ferme « {nom} » existe déjà") from exc
            raise


def fermes(path: Path | None = None) -> list[dict[str, Any]]:
    with _Db(path) as con:
        return [dict(r) for r in con.execute(
            "SELECT f.*, (SELECT COUNT(*) FROM bassins_ferme b WHERE b.ferme_id = f.id) AS n_bassins, "
            "(SELECT COUNT(*) FROM acces_ferme a WHERE a.ferme_id = f.id AND a.actif = 1) AS n_acces "
            "FROM fermes f ORDER BY f.nom")]


def ferme(ferme_id: int, path: Path | None = None) -> dict[str, Any] | None:
    with _Db(path) as con:
        r = con.execute("SELECT * FROM fermes WHERE id = ?", (ferme_id,)).fetchone()
        return dict(r) if r else None


def choisir_fiche_calage(ferme_id: int, fiche_id: int | None, *, path: Path | None = None) -> None:
    """Fiche de calage appliquée aux prochains plans de la ferme (``None`` : aucune).

    Seule une fiche **validée** peut être choisie. Les plans déjà calculés ne changent pas."""
    from bftsim3 import fiches

    if ferme(ferme_id, path) is None:
        raise ValueError(f"ferme {ferme_id} introuvable")
    if fiche_id is not None:
        f = fiches.lire(int(fiche_id), path)
        if f is None:
            raise ValueError(f"fiche de calage {fiche_id} introuvable")
        if f["statut"] != "valide":
            raise ValueError("seule une fiche validée (testée sur un autre bassin ou un autre "
                             "cycle) peut servir aux plans d'une ferme")
    with _Db(path) as con:
        con.execute("UPDATE fermes SET fiche_calage_id = ? WHERE id = ?",
                    (None if fiche_id is None else int(fiche_id), ferme_id))
        if fiche_id is not None:          # R10 : les demandes de recalage de la ferme sont traitées
            con.execute("UPDATE demandes_recalage SET traitee_le = ? WHERE traitee_le IS NULL AND bassin IN "
                        "(SELECT bassin FROM bassins_ferme WHERE ferme_id = ?)", (_maintenant(), ferme_id))


def fiche_calage_de(ferme_id: int, path: Path | None = None) -> dict[str, Any] | None:
    """La fiche choisie pour la ferme, quel que soit son statut actuel (``None`` : aucune)."""
    from bftsim3 import fiches

    f = ferme(ferme_id, path)
    if f is None or f.get("fiche_calage_id") is None:
        return None
    return fiches.lire(int(f["fiche_calage_id"]), path)


def creer_acces(ferme_id: int, nom: str, *, par: str = "", path: Path | None = None) -> str:
    """Crée un code d'accès pour une personne de la ferme ; renvoie le code **en clair, une
    seule fois** (la base ne garde que son empreinte)."""
    if ferme(ferme_id, path) is None:
        raise ValueError(f"ferme {ferme_id} introuvable")
    nom = " ".join(nom.split()) or "éleveur"
    code = "-".join(secrets.token_hex(3).upper() for _ in range(4))   # ex. 1A2B3C-…
    with _Db(path) as con:
        con.execute("INSERT INTO acces_ferme (ferme_id, nom, jeton_hash, cree_le, cree_par) "
                    "VALUES (?, ?, ?, ?, ?)", (ferme_id, nom, _hash(code), _maintenant(), par))
    return code


def forme_code(saisie: str) -> str:
    """Forme d'un code d'accès tapé à la main : minuscules, espaces et tirets oubliés ou en
    trop sont tolérés (« 1a2b3c 4d5e6f… » → « 1A2B3C-4D5E6F-… »). Un autre texte est gardé tel quel."""
    brut = re.sub(r"[^0-9A-Za-z]", "", saisie).upper()
    if re.fullmatch(r"[0-9A-F]{24}", brut):
        return "-".join(brut[i:i + 6] for i in range(0, 24, 6))
    return saisie.strip()


def acces_par_code(code: str, path: Path | None = None) -> dict[str, Any] | None:
    """Accès actif correspondant à un code (et sa ferme), ou None. Note l'heure d'usage."""
    if not code or len(code) > 200:
        return None
    code = forme_code(code)
    with _Db(path) as con:
        r = con.execute(
            "SELECT a.id, a.ferme_id, a.nom, f.nom AS ferme FROM acces_ferme a "
            "JOIN fermes f ON f.id = a.ferme_id WHERE a.jeton_hash = ? AND a.actif = 1",
            (_hash(code),)).fetchone()
        if r is None:
            return None
        con.execute("UPDATE acces_ferme SET dernier_usage = ? WHERE id = ?", (_maintenant(), r["id"]))
        return dict(r)


def acces(ferme_id: int | None = None, path: Path | None = None) -> list[dict[str, Any]]:
    q = ("SELECT a.id, a.ferme_id, f.nom AS ferme, a.nom, a.actif, a.cree_le, a.cree_par, "
         "a.dernier_usage FROM acces_ferme a JOIN fermes f ON f.id = a.ferme_id")
    args: tuple = ()
    if ferme_id is not None:
        q += " WHERE a.ferme_id = ?"
        args = (ferme_id,)
    with _Db(path) as con:
        return [dict(r) for r in con.execute(q + " ORDER BY a.id", args)]


def desactiver_acces(acces_id: int, path: Path | None = None) -> bool:
    with _Db(path) as con:
        return con.execute("UPDATE acces_ferme SET actif = 0 WHERE id = ?", (acces_id,)).rowcount > 0


# --------------------------------------------------------------------------- fiche du bassin
@dataclass(frozen=True)
class Champ:
    cle: str
    libelle: str
    type: str                       # nombre | entier | date | texte | choix | booleen
    groupe: str
    unite: str = ""
    mini: float | None = None
    maxi: float | None = None
    pas: float | None = None
    dv: str | None = None           # clé des réglages du tableau de bord
    facteur: float = 1.0            # valeur saisie × facteur = réglage du tableau de bord
    defaut: Any = None              # sinon : défaut du tableau de bord ÷ facteur
    choix: tuple[tuple[str, str], ...] = ()
    aide: str = ""


def _choix_carbone() -> tuple[tuple[str, str], ...]:
    from bftsim3.biology import CARBON_SOURCES
    noms = {"molasses": "Mélasse de canne", "wheat_flour": "Farine de blé",
            "wheat_bran": "Son de blé", "rice_bran": "Son de riz"}
    return tuple((k, noms.get(k, k)) for k in CARBON_SOURCES)


FICHE: tuple[Champ, ...] = (
    Champ("nom", "Nom du bassin", "texte", "Bassin", aide="Par exemple « Bassin 3 »."),
    Champ("mise_en_eau", "Date de mise en charge (jour 0)", "date", "Bassin",
          aide="Jour où les poissons sont mis dans le bassin."),
    Champ("duree_j", "Durée du cycle prévue", "entier", "Bassin", "jours", 30, 365, 1,
          dv="duration", defaut=180),
    Champ("volume_m3", "Volume d'eau", "nombre", "Bassin", "m³", 1, 2000, 1, dv="volume"),
    Champ("profondeur_m", "Profondeur d'eau", "nombre", "Bassin", "m", 0.3, 4, 0.1, dv="depth"),
    Champ("n_poissons", "Nombre de poissons mis en charge", "entier", "Poissons", "poissons",
          100, 20000, 1, dv="n_fish"),
    Champ("poids_initial_g", "Poids moyen au jour 0", "nombre", "Poissons", "g", 1, 200, 0.1,
          dv="w0", aide="Pesez au moins 30 poissons et faites la moyenne."),
    Champ("pertes_depart_pct", "Pertes à la mise en charge", "nombre", "Poissons", "%", 0, 50, 1,
          defaut=0, aide="Poissons morts du transport ou des premiers jours. Le modèle ne les "
                         "prévoit pas : mettez ce que vous observez d'habitude."),
    Champ("temperature_c", "Température moyenne de l'eau attendue", "nombre", "Eau", "°C",
          23, 32, 0.5, dv="t_c"),
    Champ("eau_depart", "Eau du bassin au jour 0", "choix", "Eau", defaut="mur",
          choix=(("mur", "Floc déjà mûr (eau d'un bassin en marche)"), ("neuve", "Eau neuve, sans floc")),
          aide="Important. En eau neuve, l'ammoniac et le nitrite montent les premières semaines : "
               "le plan en tient compte seulement si vous le dites ici."),
    Champ("eau_analyse", "Analyse de l'eau claire", "choix", "Eau", defaut="",
          choix=(("", eaux.NON_ANALYSEE),),
          aide="Analyses gardées par le responsable de la ferme (« Mon eau » du tableau de bord). "
               "Si vous en choisissez une, ses valeurs mesurées remplacent l'alcalinité et le nitrate "
               "ci-dessous."),
    Champ("alcalinite_eau", "Alcalinité de l'eau neuve (puits, forage)", "nombre", "Eau",
          "mg CaCO₃/L", 0, 600, 5, defaut=100, aide="Sert quand l'eau est renouvelée ou complétée."),
    Champ("nitrate_eau", "Nitrate de l'eau neuve", "nombre", "Eau", "mg N/L", 0, 100, 0.5,
          defaut=0.5, aide="Une analyse de l'eau du puits le donne."),
    Champ("evaporation_mm", "Évaporation", "nombre", "Eau", "mm/jour", 0, 20, 0.5, defaut=0,
          aide="0 si vous ne savez pas. Une serre ou un bassin couvert évapore peu ; dehors, par "
               "temps chaud et venteux, beaucoup plus. L'eau évaporée est remplacée."),
    Champ("altitude_m", "Altitude de la ferme", "nombre", "Eau", "m", 0, 3000, 10, defaut=0,
          aide="En altitude, l'eau tient moins d'oxygène."),
    Champ("ration_pct", "Ration (en % de la table d'alimentation)", "nombre", "Alimentation",
          "%", 60, 100, 1, dv="ration", facteur=0.01,
          aide="82 % par défaut : le pilote l'ajuste ensuite selon l'eau."),
    Champ("repas_j", "Repas par jour", "choix", "Alimentation", defaut="0",
          choix=(("0", "Selon le poids (conseillé)"),
                 *((str(n), f"{n} repas") for n in range(2, 7))),
          aide="Selon le poids : 6 repas sous 2 g, 5 jusqu'à 30 g, 4 jusqu'à 175 g, puis 3 (FAO). "
               "Si vous ne pouvez pas nourrir aussi souvent, choisissez un nombre fixe : la ration "
               "du jour prévue est la même, en moins de repas."),
    Champ("monnaie", "Monnaie des prix", "choix", "Économie", dv="monnaie",
          choix=(("", "Non précisée"), ("DZD", "Dinar algérien (DZD)"), ("TND", "Dinar tunisien (TND)"),
                 ("EUR", "Euro (EUR)"), ("USD", "Dollar (USD)")),
          aide="Celle du responsable de la ferme par défaut. Les prix ne sont pas convertis."),
    Champ("prix_aliment", "Prix de l'aliment", "nombre", "Économie", "par kg", 0, 5000, 0.05,
          dv="fee_price", aide="Prix de l'aliment par défaut. Les aliments par tranche de poids "
                               "du responsable de la ferme gardent leurs propres prix."),
    Champ("carbone", "Source de carbone", "choix", "Floc", dv="carbon", choix=()),
    Champ("ratio_cn", "Rapport C:N visé", "nombre", "Floc", "g DCO/g N", 8, 25, 0.5,
          dv="ratio_cn", aide="Carbone ajouté (en DCO) par gramme d'azote ammoniacal. Ce n'est pas "
                              "le C:N total des livres, qui compte aussi l'aliment. Laisser la "
                              "valeur par défaut si vous ne savez pas."),
    Champ("carbone_regle", "Quand donner du carbone", "choix", "Floc", dv="carbon_mode", defaut="tan",
          choix=(("tan", "Au besoin : si l'ammoniac (TAN) dépasse 2 mg/L"),
                 ("quotidien", "Tous les jours, selon l'aliment donné")),
          aide="« Au besoin » : un floc mûr s'en passe souvent, et la source de carbone ne change "
               "alors rien au plan. « Tous les jours » : plus de floc et moins de nitrate, mais plus "
               "de boues et d'oxygène consommé."),
    Champ("probiotique_j", "Rappel probiotique (réensemencer le floc)", "choix", "Floc",
          defaut="7", choix=(("7", "Tous les 7 jours"), ("15", "Tous les 15 jours")),
          aide="Le calendrier rappelle de donner le probiotique à ce rythme, et tout de suite "
               "si le floc s'effondre. Le plan ne compte aucun effet du probiotique sur les "
               "poissons."),
    Champ("mes_cible", "MES visées (purge au-delà)", "nombre", "Floc", "mg/L", 300, 650, 10,
          dv="tss"),
    Champ("o2_cible", "Oxygène visé", "nombre", "Aération", "mg/L", 3, 7, 0.25, dv="do",
          aide="Sert à régler la ration. Il ne change pas la puissance de votre aérateur."),
    Champ("kla", "Capacité d'aération (k_La à 20 °C)", "nombre", "Aération", "1/h", 1, 15, 0.5,
          dv="kla", aide="Capacité maximale de votre aérateur, en marche jour et nuit. 6 est une "
                         "valeur moyenne, pas la vôtre : demandez-la au vendeur."),
    Champ("rendement_aerateur", "Rendement de l'aérateur", "nombre", "Aération", "kg O₂/kWh", 0.4, 4,
          0.1, dv="sae", aide="Écrit sur la fiche du vendeur. Sinon, laissez la valeur proposée."),
    Champ("prix_poisson", "Prix de vente du poisson", "nombre", "Économie", "par kg", 0, 10000,
          0.05, dv="f_price"),
    Champ("invendable_pct", "Poissons invendables", "nombre", "Économie", "%", 0, 50, 1, defaut=0,
          aide="Trop petits ou déformés : pas comptés dans la vente."),
    Champ("prix_kwh", "Prix de l'électricité", "nombre", "Économie", "par kWh", 0, 500, 0.01,
          dv="kwh_price"),
    Champ("prix_eau", "Prix de l'eau", "nombre", "Économie", "par m³", 0, 2000, 0.05,
          dv="water_price"),
    Champ("prix_alevin", "Prix d'un alevin", "nombre", "Économie", "par poisson", 0, 1000, 0.01,
          dv="fing_price"),
    Champ("prix_carbone", "Prix de la source de carbone", "nombre", "Économie", "par kg", 0,
          2000, 0.01, dv="molasses_price",
          aide="Prix du produit choisi en « Source de carbone » (mélasse, farine, son)."),
    Champ("prix_bicarbonate", "Prix du bicarbonate", "nombre", "Économie", "par kg", 0, 2000,
          0.01, dv="alk_price",
          aide="Bicarbonate de sodium. Ne le remplacez pas par le même poids de chaux ou de soude : "
               "elles sont plus fortes et font monter le pH d'un coup."),
    Champ("prix_probiotique", "Prix du probiotique", "nombre", "Économie", "par kg", 0, 100000, 0.1,
          defaut=0, aide="Compté dans la marge : 3 g par m³ à chaque rappel."),
    Champ("prix_sel", "Prix du sel", "nombre", "Économie", "par kg", 0, 2000, 0.01,
          dv="salt_price"),
    Champ("charges_fixes", "Charges fixes et main-d'œuvre", "nombre", "Économie", "par jour",
          0, 1e7, 1, dv="fixed_day"),
    Champ("echange_eau", "Renouvellement d'eau quand les nitrates montent", "booleen",
          "Options", dv="exch_on", defaut=True,
          aide="Sans lui, le nitrate s'accumule jusqu'à la récolte."),
    Champ("sel", "Sel contre le nitrite", "booleen", "Options", dv="salt_on",
          aide="Le plan demande du sel quand le nitrite dépasse 1 mg/L : utile en eau neuve."),
    Champ("curage", "Curage des boues du fond", "booleen", "Options", dv="drain_on"),
)
PAR_CHAMP = {c.cle: c for c in FICHE}


def _dash():
    from bftsim3 import dashboard_advanced   # import tardif : module lourd (Streamlit)
    return dashboard_advanced


def _defauts_dv(ferme_id: int | None = None, path: Path | None = None) -> dict[str, Any]:
    """Réglages par défaut ; avec ``ferme_id`` : prix et monnaie du responsable de la ferme
    (le compte qui l'a créée), s'il en a gardé."""
    d = _dash()
    base = d._base_config(d.DEFAULT_YAML)
    dv = d._widget_defaults(base, None)
    dv["monnaie"] = ""
    resp = responsable(ferme_id, path) if ferme_id is not None else ""
    if resp:
        dv.update(d._mes_prix(resp))
        dv["monnaie"] = d._ma_monnaie(resp)
        dv["molasses_price"] = dv.get(f"{dv['carbon']}_price", dv["molasses_price"])
    return dv


def responsable(ferme_id: int, path: Path | None = None) -> str:
    """Compte responsable de la ferme : celui qui l'a créée."""
    f = ferme(ferme_id, path)
    return str(f["cree_par"] or "") if f else ""


def aliments_du_responsable(ferme_id: int, path: Path | None = None) -> dict[str, Any] | None:
    """Programme d'aliments du responsable et les aliments qu'il utilise (None : par défaut)."""
    from bftsim3 import aliments as al
    from bftsim3 import store

    resp = responsable(ferme_id, path)
    if not resp:
        return None
    try:
        gardes = store.aliments_de(resp)
    except Exception:
        return None
    prog = gardes.get("programme") or []
    cat = {a["nom"]: a for a in gardes.get("aliments") or [] if a.get("nom")}
    if not prog or al.est_defaut(prog) or al.controler_programme(prog, list(cat)):
        return None
    utilises = {t["aliment"] for t in prog if t["aliment"] != al.DEFAUT}
    return {"programme": [dict(t) for t in prog],
            "catalogue": {n: dict(cat[n]) for n in sorted(utilises)}}


def eaux_du_responsable(ferme_id: int, path: Path | None = None) -> dict[str, dict[str, Any]]:
    """Analyses d'eau claire du responsable de la ferme qui peuvent servir au calcul."""
    from bftsim3 import store

    resp = responsable(ferme_id, path)
    if not resp:
        return {}
    try:
        gardees = store.eaux_de(resp)
    except Exception:
        return {}
    return {n: e for n, e in gardees.items() if not eaux.controler(e)}


def schema_fiche(ferme_id: int | None = None) -> list[dict[str, Any]]:
    """Champs de la fiche avec leurs valeurs par défaut (l'app mobile construit son formulaire
    à partir de cette liste). Avec ``ferme_id`` : préremplie avec les prix et la monnaie du
    responsable de la ferme."""
    dv = _defauts_dv(ferme_id)
    out = []
    for c in FICHE:
        r = asdict(c)
        if c.cle == "carbone":
            r["choix"] = [list(x) for x in _choix_carbone()]
        elif c.cle == "eau_analyse" and ferme_id is not None:
            r["choix"] = [list(x) for x in c.choix] + [
                [n, n] for n in eaux_du_responsable(ferme_id)]
        else:
            r["choix"] = [list(x) for x in c.choix]
        if c.defaut is not None:
            r["defaut"] = c.defaut
        elif c.dv is not None and c.dv in dv:
            v = dv[c.dv]
            r["defaut"] = (round(float(v) / c.facteur, 6) if c.type in ("nombre", "entier")
                           else bool(v) if c.type == "booleen" else v)
        if c.type == "date" and r["defaut"] is None:
            r["defaut"] = aujourdhui().isoformat()
        del r["dv"], r["facteur"]
        out.append(r)
    return out


def fiche_lisible(fiche: Mapping[str, Any]) -> list[dict[str, str]]:
    """Fiche d'un bassin en clair, dans l'ordre du formulaire : groupe, caractéristique, valeur."""
    monnaie, out = str(fiche.get("monnaie") or ""), []
    for c in FICHE:
        v = fiche.get(c.cle)
        if v is None:
            continue
        if c.type == "booleen":
            texte = "Oui" if v else "Non"
        elif c.type == "choix":
            texte = dict(_choix_carbone() if c.cle == "carbone" else c.choix).get(str(v), str(v))
        elif c.type == "date":
            texte = f"{date.fromisoformat(str(v)[:10]):%d/%m/%Y}"
        elif c.type in ("nombre", "entier"):
            x = f"{float(v):,.4f}".rstrip("0").rstrip(".").replace(",", " ").replace(".", ",")
            texte = " ".join(t for t in (x, monnaie if c.unite.startswith("par ") else "", c.unite) if t)
        else:
            texte = str(v)
        out.append({"Groupe": c.groupe, "Caractéristique": c.libelle, "Valeur": texte})
    for t in (fiche.get("aliments") or {}).get("programme") or []:
        g = t.get("jusqu_a_g")
        out.append({"Groupe": "Aliments par poids",
                    "Caractéristique": "Jusqu'à la récolte" if g is None else f"Jusqu'à {g:g} g",
                    "Valeur": str(t["aliment"])})
    if fiche.get("eau"):
        out += [{"Groupe": "Analyse de l'eau claire", "Caractéristique": lib, "Valeur": x}
                for lib, x in eaux.lignes(fiche["eau"], float(fiche.get("alcalinite_eau", 100.0)))]
    return sorted(out, key=lambda x: [y["Groupe"] for y in out].index(x["Groupe"]))


def valider_fiche(entree: Mapping[str, Any], ferme_id: int | None = None) -> dict[str, Any]:
    """Fiche complète (valeurs par défaut ajoutées) ; lève ValueError avec tous les problèmes."""
    schema = {c["cle"]: c for c in schema_fiche(ferme_id)}
    defauts = {cle: c["defaut"] for cle, c in schema.items()}
    fiche: dict[str, Any] = {}
    erreurs: list[str] = []
    for c in FICHE:
        v = entree.get(c.cle, defauts.get(c.cle))
        if c.cle in ("monnaie", "eau_analyse") and (v is None or not str(v).strip()):
            fiche[c.cle] = ""                    # non précisée : permis
            continue
        if v is None or (isinstance(v, str) and not v.strip()):
            erreurs.append(f"{c.libelle} : manquant")
            continue
        try:
            if c.type in ("nombre", "entier"):
                x = float(v)
                if not math.isfinite(x):
                    raise ValueError
                if c.type == "entier":
                    if abs(x - round(x)) > 1e-9:
                        raise ValueError
                    x = int(round(x))
                if (c.mini is not None and x < c.mini) or (c.maxi is not None and x > c.maxi):
                    erreurs.append(f"{c.libelle} = {x:g} {c.unite} : hors de [{c.mini:g} ; "
                                   f"{c.maxi:g}]")
                    continue
                fiche[c.cle] = x
            elif c.type == "date":
                fiche[c.cle] = date.fromisoformat(str(v)[:10]).isoformat()
            elif c.type == "booleen":
                if isinstance(v, str):
                    v = v.strip().lower() in ("1", "true", "oui", "vrai", "on")
                fiche[c.cle] = bool(v)
            elif c.type == "choix":
                options = [k for k, _ in schema[c.cle]["choix"]]
                if str(v) not in options:
                    erreurs.append(f"{c.libelle} : « {v} » n'est pas dans {options}")
                    continue
                fiche[c.cle] = str(v)
            else:
                texte = " ".join(str(v).split())
                if len(texte) > 60:
                    erreurs.append(f"{c.libelle} : 60 caractères au plus")
                    continue
                fiche[c.cle] = texte
        except (TypeError, ValueError):
            erreurs.append(f"{c.libelle} : valeur « {v} » illisible")
    if erreurs:
        raise ValueError(" ; ".join(erreurs))
    return fiche


# Plan de la ferme : alcalinité titrée jamais sous ce minimum (mg CaCO₃/L), et plus petite dose
# de bicarbonate demandée à l'éleveur (en dessous, elle est reportée sur la dose suivante).
ALCALINITE_MIN_PLAN = 100.0
DOSE_BICARBONATE_MIN_G_M3 = 5.0


def params_depuis_fiche(fiche: Mapping[str, Any], precision: str = "Standard") -> dict[str, Any]:
    """Paramètres de simulation du tableau de bord réglés par la fiche."""
    d = _dash()
    base = d._base_config(d.DEFAULT_YAML)
    dv = d._widget_defaults(base, None)
    for c in FICHE:
        if c.dv is None or c.cle not in fiche:
            continue
        v = fiche[c.cle]
        dv[c.dv] = round(float(v) * c.facteur, 10) if c.type in ("nombre", "entier") else v
    if "prix_carbone" in fiche:                 # prix du carbone choisi dans la fiche
        dv[f"{dv['carbon']}_price"] = float(fiche["prix_carbone"])
    dv["duration"] = int(fiche["duree_j"])
    dv["precision"] = precision
    dv["alk_on"], dv["alk_min"] = True, ALCALINITE_MIN_PLAN
    dv["ration_app"] = True          # on ne demande pas à l'éleveur de jeter de l'aliment
    dv["monnaie"] = str(fiche.get("monnaie") or "")
    dv["f_price"] = float(dv["f_price"]) * (1.0 - float(fiche.get("invendable_pct") or 0.0) / 100.0)
    al = fiche.get("aliments")                  # programme copié à la création du bassin
    if al:
        dv["programme"], dv["catalogue"] = al["programme"], al.get("catalogue") or {}
    dv["eau"] = _eau_de_la_fiche(fiche)
    params = d._build_params(dv, d.DEFAULT_YAML, base)
    _reglages_de_ferme(params, fiche)
    return params


# Eau neuve : presque pas de bactéries ni de floc (g DCO/m³), et pas d'ensemencement supposé. Les
# nitrifiants de départ sont réglés pour que le nitrite culmine vers 3 semaines et retombe vers
# 4 : des essais en bassins neufs trouvent la mise en route finie vers 30 jours.
EAU_NEUVE = {"XAOB": 1e-3, "XNOB": 1e-3, "XH": 5.0, "XS": 5.0, "XALG": 1.0, "XEPS": 1.0}


def _eau_de_la_fiche(fiche: Mapping[str, Any]) -> dict[str, Any] | None:
    """Analyse copiée à la création du bassin ; ce qu'elle ne mesure pas vient de la fiche."""
    if not fiche.get("eau"):
        return None
    return eaux.completer(fiche["eau"], float(fiche.get("alcalinite_eau", 100.0)),
                          float(fiche.get("nitrate_eau", 0.5)))


def _reglages_de_ferme(params: dict[str, Any], fiche: Mapping[str, Any]) -> None:
    """Réglages de la fiche qui n'ont pas de curseur dans le tableau de bord."""
    from bftsim3.biology import pression_altitude_kpa
    from bftsim3.chemistry import C_PAR_EQ_BICARBONATE

    top, sec = params["top"], params["sections"]
    # La capacité saisie est un maximum : pas de renfort automatique quand l'O₂ baisse.
    sec["bio"]["kla_boost_max"] = 0.0
    repas = int(fiche.get("repas_j") or 0)       # 0 ou fiche d'avant : selon le poids
    if repas:
        sec["fish"]["meals_per_day"] = repas
    if fiche.get("altitude_m"):
        sec["bio"]["P_atm_kPa"] = pression_altitude_kpa(float(fiche["altitude_m"]))
    alk = float(fiche.get("alcalinite_eau", 100.0)) / 50.0           # mg CaCO₃/L -> éq/m³
    no3 = float(fiche.get("nitrate_eau", 0.5))
    perte = float(fiche.get("pertes_depart_pct") or 0.0) / 100.0
    if perte > 0.0:                              # les alevins morts ont quand même été payés
        top["n_fish"] = round(float(top["n_fish"]) * (1.0 - perte))
        params["eco_opts"]["fingerling_price"] /= 1.0 - perte
    # Eau claire : l'analyse choisie si elle existe, sinon l'alcalinité et le nitrate de la fiche.
    analyse = _eau_de_la_fiche(fiche)
    claire = (eaux.vers_moteur(analyse) if analyse
              else {"ALK": alk, "O2": eaux.O2_EAU_NEUVE, "DIC": C_PAR_EQ_BICARBONATE * alk,
                    "NO3": no3, "SO4": 0.0})
    if fiche.get("eau_depart") == "neuve":
        mesures = {k: claire[k] for k in ("SAL", "CL", "TAN", "NO2", "PO4", "SO4")
                   if fiche.get("eau") and k in claire}
        # Le plan relève l'alcalinité au plancher avec du bicarbonate : il apporte aussi du carbone.
        manque = max(0.0, ALCALINITE_MIN_PLAN / 50.0 - claire["ALK"])
        top["init"] = {**EAU_NEUVE, "ALK": claire["ALK"] + manque,
                       "DIC": claire["DIC"] + C_PAR_EQ_BICARBONATE * manque,
                       "NO3": claire.get("NO3", no3), **mesures}
        params["engine_opts"]["floc_seed_on"] = False
    else:                                        # l'eau d'un bassin en marche n'est pas rachetée
        params["eco_opts"]["premier_remplissage"] = False
    if not fiche.get("eau") and (alk, no3) != (2.0, 0.5):    # sinon : défaut du moteur, ou analyse
        top["makeup"] = claire
    evap = float(fiche.get("evaporation_mm") or 0.0)
    if evap > 0.0:                               # remplacée par l'eau claire (``engine.run_v2``)
        sec.setdefault("env", {})["evap_rate_d"] = evap / 1000.0 / float(top["depth_m"])


# ------------------------------------------------------- ce que le plan doit dire à l'éleveur
O2_PANNE = 1.0                  # mg/L : sous ce niveau, les poissons sont en danger tout de suite
DENSITE_HAUTE = 40.0            # kg/m³ : au-delà, bassin très chargé (repère prudent)
PROBIOTIQUE_G_M3 = 3.0          # dose de produit par rappel (défaut du tableau de bord)
# Trois cas de marge : écarts choisis par l'app pour montrer l'incertitude, pas des mesures.
CAS_MARGE = (("prudent", 0.85, 1.10, 0.90), ("prévu", 1.0, 1.0, 1.0), ("bon", 1.05, 0.95, 1.05))
CAS_MARGE_TEXTE = ("Cas prudent : récolte −15 %, aliment +10 %, prix de vente −10 %. Bon cas : récolte "
                   "+5 %, aliment −5 %, prix +5 %. Ces écarts sont des exemples, pas des mesures.")


def autonomie_min(data: Mapping[str, Any], jour0: float, jour1: float) -> float | None:
    """Minutes avant que l'O₂ tombe à ``O2_PANNE`` si l'aération s'arrête, à la pire heure entre
    ``jour0`` et ``jour1``. Consommation supposée constante : un peu plus court que la réalité."""
    g, t = data.get("gas") or {}, np.asarray(data["t"], dtype=float)
    if "o2_cons" not in g or len(g["o2_cons"]) != len(t):
        return None
    o2, conso = np.asarray(data["frame"]["o2"], dtype=float), np.asarray(g["o2_cons"], dtype=float)
    m = (t >= jour0) & (t <= jour1) & (conso > 0.0)
    if not m.any():
        return None
    return float(np.min(np.maximum(0.0, o2[m] - O2_PANNE) / conso[m]) * 1440.0)


def _duree_texte(minutes: float) -> str:
    if minutes < 90.0:
        return f"environ {max(5, int(5 * round(minutes / 5.0)))} minutes"
    return f"environ {minutes / 60.0:.0f} heures"


# Croissance du tilapia du Nil : les deux essais publiés les plus rapides trouvés en bac intensif,
# Université des Îles Vierges, 24 semaines chacun (températures non données dans ce que nous avons lu) :
#  * aquaponie, SRAC 454 : 79,2 → 813,8 g, 4,4 g/j, FCR 1,7, 61,5 kg/m³ ;
#  * bac de 200 m³ à floc, USDA-NIFA 0179067 : 73,6 → 678 g, FCR 1,93, 13,8 kg/m³.
# Le poids gagné par jour augmente avec la taille : on compare la racine cubique du poids, qui
# croît presque en ligne droite, à partir de la taille où ces essais commencent.
POIDS_ESSAIS_G = 79.2
VITESSE_MAX = (813.8 ** (1 / 3) - 79.2 ** (1 / 3)) / 168.0        # g^(1/3) par jour
VITESSE_FLOC = (678.0 ** (1 / 3) - 73.6 ** (1 / 3)) / 168.0
JOURS_CONTROLE = 60             # en dessous, trop court face à des essais de 24 semaines


def controle_croissance(t: Any, w: Any) -> dict[str, float] | None:
    """Poids final prévu, et poids qu'aurait le même bassin au rythme des essais publiés.

    ``None`` si le poisson ne dépasse pas la taille de départ des essais assez longtemps."""
    t, w = np.asarray(t, dtype=float), np.asarray(w, dtype=float)
    if not len(w) or len(t) != len(w) or not np.isfinite(w).all() or w[-1] <= POIDS_ESSAIS_G:
        return None
    i = int(np.argmax(w >= POIDS_ESSAIS_G))
    jours = float(t[-1] - t[i])
    if jours < JOURS_CONTROLE:
        return None
    x = float(w[i]) ** (1 / 3)
    maxi, floc = ((x + v * jours) ** 3 for v in (VITESSE_MAX, VITESSE_FLOC))
    return {"poids": float(w[-1]), "maxi": maxi, "floc": floc, "gain": float(w[-1] - w[i]) / jours,
            "trop": bool(w[-1] > maxi)}


def texte_croissance(c: Mapping[str, float]) -> str:
    return (f"{c['poids']:.0f} g à la fin, c'est plus que les meilleurs essais publiés que nous avons "
            f"trouvés. À leur rythme, ce bassin finirait entre {round(c['floc'], -1):.0f} et "
            f"{round(c['maxi'], -1):.0f} g. La récolte et la marge prévues sont donc trop belles elles aussi.")


def avertissements_plan(data: Mapping[str, Any], contenu: Mapping[str, Any],
                        fiche: Mapping[str, Any]) -> list[dict[str, str]]:
    """Ce que les chiffres du plan ne disent pas seuls : ``[{cle, niveau, titre, texte}]``."""
    out: list[dict[str, str]] = []

    def dire(cle: str, niveau: str, titre: str, texte: str) -> None:
        out.append({"cle": cle, "niveau": niveau, "titre": titre, "texte": texte})

    def pic(serie: str, sens: Any = max) -> tuple[float, int]:
        v = [(x, j) for j, x in enumerate(contenu["series"][serie]) if x is not None]
        return sens(v) if v else (float("nan"), 0)
    duree = int(contenu["duree_d"])
    debut, fin = autonomie_min(data, 0, min(7, duree)), autonomie_min(data, duree - 7, duree)
    if fin is not None:
        t = f"Si le courant s'arrête, l'oxygène tombe sous 1 mg/L en {_duree_texte(fin)} en fin de cycle"
        if debut is not None and debut > 1.5 * fin:
            t += f" ({_duree_texte(debut)} au début)"
        dire("panne", "important", "Coupure de courant",
             t + ". Prévoyez un groupe électrogène ou de l'oxygène de secours, avec une alarme, et un "
             "aérateur de réserve. Le plan suppose qu'il n'y a aucune coupure.")
    o2, j = pic("o2", min)
    if o2 < 3.0:
        dire("aeration", "important", "Aérateur trop juste",
             f"L'oxygène prévu descend à {o2:.1f} mg/L vers le jour {j}. Ajoutez de l'aération ou "
             "mettez moins de poissons.".replace(".", ",", 1))
    if fiche.get("eau_depart") == "neuve":
        (no2, j2), (tan, j1) = pic("no2"), pic("tan")
        dire("eau", "important", "Eau neuve : premières semaines à risque",
             f"L'ammoniac (TAN) monte à {tan:.0f} mg/L vers le jour {j1}, puis le nitrite à {no2:.0f} "
             f"mg/L vers le jour {j2}. Mesurez-les tous les jours. Pour réduire le risque : versez de "
             "l'eau d'un bassin mûr, commencez avec peu de poissons, donnez peu d'aliment.")
    else:
        dire("eau", "info", "Floc supposé déjà mûr",
             "Ce plan suppose que l'eau contient déjà un floc qui travaille. En eau neuve, "
             "l'ammoniac et le nitrite montent les premières semaines et des poissons peuvent mourir : "
             "choisissez alors « Eau neuve » dans la fiche.")
    chaude = limites.texte_eau_chaude(float(fiche.get("temperature_c") or 0.0),
                                      float(fiche.get("ration_pct") or 100.0) / 100.0)
    if chaude:
        dire("eau_chaude", "important", "Eau chaude : poids peut-être plus haut que prévu", chaude)
    no3, j = pic("no3")
    if no3 > terrain.REPERES["no3"][1]:
        dire("nitrate", "important", "Nitrate élevé",
             f"Le nitrate prévu atteint {no3:.0f} mg/L au jour {j}. Au-delà de 500, la croissance du "
             "tilapia baisse, et le modèle ne compte pas cet effet. Activez le renouvellement d'eau.")
    if not any(c.get("carbone_kg") for c in contenu["consignes"]):
        dire("carbone", "info", "Aucun apport de carbone prévu",
             "L'ammoniac prévu reste sous le seuil : la source de carbone et le rapport C:N de la fiche "
             "ne changent rien à ce plan. Gardez quand même de la mélasse en réserve.")
    dens = float(contenu["series"]["biomasse"][-1] or 0.0) / max(1e-9, float(fiche.get("volume_m3") or 0.0))
    if dens > DENSITE_HAUTE:
        dire("densite", "important", "Bassin très chargé",
             f"{dens:.0f} kg de poisson par m³ à la récolte. Le modèle n'a pas été vérifié à cette "
             "charge, et la moindre panne y est grave.")
    poids = [x for x in contenu["series"]["poids_moyen"] if x is not None]
    croissance = controle_croissance(range(len(poids)), poids)
    if croissance and croissance["trop"]:
        dire("croissance", "important", "Poids final trop beau", texte_croissance(croissance))
    pa, pv = float(fiche.get("prix_aliment") or 0.0), float(fiche.get("prix_poisson") or 0.0)
    if pv > 0.0 and pa >= pv:
        dire("prix", "important", "Prix à vérifier",
             "L'aliment est aussi cher que le poisson. Avez-vous mis le prix du sac au lieu du prix au "
             "kilo ?")
    dire("survie", "info", "Survie optimiste",
         "Le modèle ne connaît ni les maladies, ni les coupures, ni les erreurs de conduite. Vos "
         "propres pertes des cycles passés sont un meilleur repère.")
    fixes = float(fiche.get("charges_fixes") or 0.0)
    remplissage = ([] if fiche.get("eau_depart") == "neuve"
                   else ["le premier remplissage (eau d'un bassin en marche)"])
    oublis = ([] if fixes > 0.0 else ["la main-d'œuvre et les charges fixes (0 dans la fiche)"]) + (
        [] if float(fiche.get("prix_probiotique") or 0.0) > 0.0 else ["le probiotique (prix 0)"])
    dire("couts", "info", "Pas compté dans la marge",
         ", ".join([*oublis, *remplissage, "l'usure du matériel", "le transport", "les analyses",
                    "l'électricité des pompes"]).capitalize() + ".")
    return out


def eco_avec_probiotique(data: Mapping[str, Any], fiche: Mapping[str, Any], duree: float,
                         volume_m3: float) -> dict[str, Any]:
    """Économie d'une simulation, plus le probiotique que le plan rappelle de donner."""
    eco = dict(data.get("eco") or {})
    if "revenue" in eco:
        kg = (math.ceil(duree / rythme_probiotique(fiche)) * PROBIOTIQUE_G_M3 * volume_m3 / 1000.0)
        prix = float(fiche.get("prix_probiotique") or 0.0)
        eco["inputs"] = {**eco["inputs"], "probiotic_kg": kg, "probiotic_used": True,
                         "probiotic_unit_price": prix}
        eco["costs"] = {**eco["costs"], "probiotic": kg * prix}
        eco["total_cost"] += kg * prix
        eco["net_margin"] -= kg * prix
    return eco


def _completer_plan(data: Mapping[str, Any], contenu: dict[str, Any], fiche: Mapping[str, Any],
                    volume_m3: float) -> dict[str, Any]:
    """Ajoute au plan les pertes de départ, le probiotique, les trois marges et les avertissements ;
    renvoie l'économie corrigée (pour le journal économique)."""
    duree, res = int(contenu["duree_d"]), contenu["resume"]
    vif = 1.0 - float(fiche.get("pertes_depart_pct") or 0.0) / 100.0
    if vif < 1.0:
        s = contenu["series"]["survie"]
        contenu["series"]["survie"] = [None if x is None else round(x * vif, 3) for x in s]
        res["survie_pct"] = contenu["series"]["survie"][-1]
    eco = eco_avec_probiotique(data, fiche, duree, volume_m3)
    if "revenue" in eco:
        r, a = float(eco["revenue"]), float(eco["costs"]["feed"])
        autres = float(eco["total_cost"]) - a
        res["marge"] = _num(eco["net_margin"], 0)
        res["marges"] = {nom: _num(r * rec * pv - a * al - autres, 0) for nom, rec, al, pv in CAS_MARGE}
        res["marges_texte"] = CAS_MARGE_TEXTE
    contenu["avertissements"] = avertissements_plan(data, contenu, fiche)
    return eco


# --------------------------------------------------------------------------- bassins
def _slug(texte: str) -> str:
    t = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-").upper()[:30] or "BASSIN"


def creer_bassin(ferme_id: int, entree: Mapping[str, Any], *, par: str = "",
                 path: Path | None = None) -> str:
    """Enregistre un bassin et sa fiche ; renvoie son identifiant (``F<ferme>-<NOM>``)."""
    if ferme(ferme_id, path) is None:
        raise ValueError(f"ferme {ferme_id} introuvable")
    fiche = valider_fiche(entree, ferme_id)
    al = aliments_du_responsable(ferme_id, path)
    if al is not None:                           # figé avec la fiche, donc avec le plan
        fiche["aliments"] = al
    if fiche["eau_analyse"]:                     # même règle pour l'analyse de l'eau
        eau = eaux_du_responsable(ferme_id, path).get(fiche["eau_analyse"])
        if eau is None:
            raise ValueError(f"analyse d'eau « {fiche['eau_analyse']} » introuvable")
        fiche["eau"] = eau
        if eau.get("alcalinite") is not None:
            fiche["alcalinite_eau"] = float(eau["alcalinite"])
        if eau.get("nitrate") is not None:
            fiche["nitrate_eau"] = round(float(eau["nitrate"]) * eaux.N_PAR_NO3, 2)
    bassin = f"F{ferme_id}-{_slug(fiche['nom'])}"
    with _Db(path) as con:
        if con.execute("SELECT 1 FROM bassins_ferme WHERE ferme_id = ? AND nom = ?",
                       (ferme_id, fiche["nom"])).fetchone():
            raise ValueError(f"un bassin « {fiche['nom']} » existe déjà dans cette ferme")
        base, n = bassin, 2                    # un bassin archivé (R12) garde son identifiant
        while con.execute("SELECT 1 FROM bassins_ferme WHERE bassin = ?", (bassin,)).fetchone():
            bassin, n = f"{base}-{n}", n + 1
        con.execute("INSERT INTO bassins_ferme (bassin, ferme_id, nom, fiche, cree_le, cree_par) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (bassin, ferme_id, fiche["nom"], json.dumps(fiche), _maintenant(), par))
    terrain.regler_bassin(bassin, mise_en_eau=date.fromisoformat(fiche["mise_en_eau"]),
                          volume_m3=float(fiche["volume_m3"]),
                          n_poissons=float(fiche["n_poissons"]), path=path)
    return bassin


def _ligne_bassin(r: Any) -> dict[str, Any]:
    d = dict(r)
    d["fiche"] = json.loads(d["fiche"])
    return d


def bassins_de(ferme_id: int, path: Path | None = None, *,
               archives: bool = False) -> list[dict[str, Any]]:
    """Bassins de la ferme ; ceux archivés (R12) seulement avec ``archives=True``."""
    filtre = "" if archives else " AND archive_le IS NULL"
    with _Db(path) as con:
        return [_ligne_bassin(r) for r in con.execute(
            f"SELECT * FROM bassins_ferme WHERE ferme_id = ?{filtre} ORDER BY nom", (ferme_id,))]


def archiver_bassin(bassin: str, par: str = "", path: Path | None = None) -> dict[str, Any]:
    """R12 : le bassin sort des listes, ses données (plans, mesures, journal) restent. Son nom reçoit
    « (archivé AAAA-MM-JJ) » pour qu'un nouveau bassin puisse reprendre le même nom au cycle suivant."""
    with _Db(path) as con:
        r = con.execute("SELECT * FROM bassins_ferme WHERE bassin = ?", (bassin,)).fetchone()
        if r is None:
            raise KeyError(bassin)
        if r["archive_le"]:
            return _ligne_bassin(r)
        le = _maintenant()
        nom = f"{r['nom']} (archivé {le[:10]})"
        if con.execute("SELECT 1 FROM bassins_ferme WHERE ferme_id = ? AND nom = ?",
                       (r["ferme_id"], nom)).fetchone():
            nom = f"{nom} {bassin}"
        con.execute("UPDATE bassins_ferme SET archive_le = ?, nom = ? WHERE bassin = ?", (le, nom, bassin))
        r = con.execute("SELECT * FROM bassins_ferme WHERE bassin = ?", (bassin,)).fetchone()
    from bftsim3 import store
    store.journaliser(par, "bassin archivé", bassin)
    return _ligne_bassin(r)


def bassin_de_ferme(bassin: str, ferme_id: int | None,
                    path: Path | None = None) -> dict[str, Any] | None:
    """Le bassin, s'il appartient à la ferme (``ferme_id=None`` : tous, pour l'administration)."""
    with _Db(path) as con:
        r = con.execute("SELECT * FROM bassins_ferme WHERE bassin = ?", (bassin,)).fetchone()
    if r is None or (ferme_id is not None and int(r["ferme_id"]) != int(ferme_id)):
        return None
    return _ligne_bassin(r)


def tous_les_bassins(path: Path | None = None) -> list[dict[str, Any]]:
    with _Db(path) as con:
        return [_ligne_bassin(r) for r in con.execute(
            "SELECT b.*, f.nom AS ferme FROM bassins_ferme b JOIN fermes f ON f.id = b.ferme_id "
            "ORDER BY f.nom, b.nom")]


def recalage(bassin: str, path: Path | None = None) -> dict[str, Any]:
    """R10 : proposition de recalage du bassin, et la demande en attente s'il y en a une."""
    from bftsim3 import calage
    try:
        donnees = calage.donnees_bassin(bassin, path)
    except ValueError:                                    # aucune mesure encore
        donnees = None
    with _Db(path) as con:
        d = con.execute("SELECT demande_le FROM demandes_recalage WHERE bassin = ? AND traitee_le IS NULL "
                        "ORDER BY id DESC LIMIT 1", (bassin,)).fetchone()
    return {**calage.proposition(donnees), "demande_le": d["demande_le"] if d else None}


def demander_recalage(bassin: str, par: str = "", path: Path | None = None) -> dict[str, Any]:
    """R10 : le responsable accepte le recalage. La demande attend l'administrateur (page Calage),
    qui cale, valide une fiche et l'applique : rien ne change dans le plan sans lui. Refusée si les
    mesures ne suffisent pas ; une seule demande en attente par bassin."""
    r = recalage(bassin, path)
    if not r["pret"]:
        raise ValueError(r["texte"])
    if r["demande_le"] is None:
        with _Db(path) as con:
            con.execute("INSERT INTO demandes_recalage (bassin, demande_le, par) VALUES (?, ?, ?)",
                        (bassin, _maintenant(), par))
        from bftsim3 import store
        store.journaliser(par, "recalage demandé", bassin)
    return recalage(bassin, path)


def demandes_recalage(path: Path | None = None) -> list[dict[str, Any]]:
    """Demandes en attente, pour la page d'administration."""
    with _Db(path) as con:
        return [dict(r) for r in con.execute(
            "SELECT d.*, b.nom, f.nom AS ferme FROM demandes_recalage d "
            "JOIN bassins_ferme b ON b.bassin = d.bassin JOIN fermes f ON f.id = b.ferme_id "
            "WHERE d.traitee_le IS NULL ORDER BY d.id")]


def jour_du_cycle(b: Mapping[str, Any], aujourd_hui: date | None = None) -> int:
    debut = date.fromisoformat(b["fiche"]["mise_en_eau"])
    return ((aujourd_hui or aujourdhui()) - debut).days


# --------------------------------------------------------------------------- calendrier
# Protocole « standard » de la page Calage, mis en jours : jour de la semaine du cycle (j % 7).
PROTOCOLE = {
    "quotidien": ("temp", "o2", "ph", "aliment", "morts"),
    "tan_no2": (0, 2, 4),
    "no3_po4": (0,),
    "tss_imhoff": (0, 3),
    "alk": (0, 3),
    "pesee_j": 14,
    "probiotique_j": 7,             # rappel par défaut ; la fiche du bassin peut dire 15
    # Chaque jour, à noter seulement si c'est fait : le calage les rejoue, et une case vide
    # compte comme « rien fait » dès qu'un apport a été noté une fois.
    "si_fait": ("carbone", "bicarbonate", "purge_m3", "echange_m3", "curage_m3", "sel_kg",
                "phosphore_g", "probiotique_g"),
}
HEURE = {"o2": "le matin, avant le premier repas ; une fois par semaine, avant l'aube (valeur la plus basse)",
         "temp": "le matin, avec l'oxygène", "ph": "le matin",
         "aliment": "total distribué dans la journée", "morts": "le soir"}


# Chute du floc : la dernière mesure tombe sous cette part du plus haut des 7 jours d'avant.
CHUTE_FLOC = 0.5


def rythme_probiotique(fiche: Mapping[str, Any] | None) -> int:
    """Jours entre deux rappels de probiotique (fiche du bassin, sinon 7)."""
    try:
        return int((fiche or {}).get("probiotique_j", PROTOCOLE["probiotique_j"]))
    except (TypeError, ValueError):
        return int(PROTOCOLE["probiotique_j"])


def rappel_probiotique(j: int, tous_les: int = 7) -> bool:
    """Jour de rappel : le jour 0 (ensemencement), puis tous les ``tous_les`` jours."""
    return j >= 0 and j % max(1, int(tous_les)) == 0


def chute_du_floc(par_jour: Mapping[int, Mapping[str, float]], j: int) -> str | None:
    """Texte si l'Imhoff ou les MES du jour ``j`` ont chuté de moitié en une semaine."""
    for cle, nom, unite in (("imhoff", "Imhoff", "mL/L"), ("tss", "MES", "mg/L")):
        v = par_jour.get(j, {}).get(cle)
        avant = [par_jour[k][cle] for k in range(j - 7, j) if cle in par_jour.get(k, {})]
        if v is None or not avant:
            continue
        haut = max(avant)
        if haut > 0 and v < CHUTE_FLOC * haut:
            return (f"Le floc s'effondre ({nom} {haut:g} → {v:g} {unite}) : donnez le "
                    "probiotique et la source de carbone aujourd'hui pour réensemencer, sans "
                    "attendre le rappel.")
    return None


def prelevements(j: int, probiotique_j: int | None = None) -> list[dict[str, Any]]:
    """Ce qu'il faut mesurer ou noter le jour ``j`` du cycle."""
    rappel = rappel_probiotique(j, probiotique_j or PROTOCOLE["probiotique_j"])
    s = j % 7
    cles = list(PROTOCOLE["quotidien"])
    if s in PROTOCOLE["tan_no2"]:
        cles += ["tan", "no2"]
    if s in PROTOCOLE["no3_po4"]:
        cles += ["no3", "po4"]
    if s in PROTOCOLE["tss_imhoff"]:
        cles += ["tss", "imhoff"]
    if s in PROTOCOLE["alk"]:
        cles += ["alk"]
    if j % int(PROTOCOLE["pesee_j"]) == 0:
        cles += ["poids_moyen", "n_peses"]
    cles += list(PROTOCOLE["si_fait"])
    out = []
    for k in cles:
        m = terrain.PAR_CLE[k]
        quand = HEURE.get(k, "le matin" if m.groupe in ("Eau", "Azote", "Floc") else "")
        if k == "poids_moyen":
            quand = "pesée d'au moins 30 poissons, avant le repas"
        if k in PROTOCOLE["si_fait"]:
            quand = "si fait aujourd'hui : quantité totale de la journée"
        if k == "probiotique_g" and rappel:
            quand = ("à faire aujourd'hui : rappel du probiotique (réensemencer le floc). "
                     "Notez la quantité versée")
        out.append({"cle": k, "libelle": m.libelle, "unite": m.unite, "quand": quand,
                    "si_fait": k in PROTOCOLE["si_fait"],
                    "rappel": k == "probiotique_g" and rappel,
                    "aide": m.aide, "mini": m.mini, "maxi": m.maxi, "pas": m.pas})
    return out


# --------------------------------------------------------------------------- plan
SERIES = (("poids_moyen", "w", "Poids moyen", "g"), ("biomasse", "biomass", "Biomasse", "kg"),
          ("survie", "surv", "Survie", "%"), ("temp", "temp", "Température", "°C"),
          ("o2", "o2", "Oxygène dissous", "mg/L"), ("ph", "ph", "pH", ""),
          ("tan", "tan", "TAN", "mg N/L"), ("no2", "no2", "Nitrite", "mg N/L"),
          ("no3", "no3", "Nitrate", "mg N/L"), ("po4", "po4", "Phosphate", "mg P/L"),
          ("alk", "alk_caco3", "Alcalinité", "mg CaCO₃/L"), ("tss", "tss", "MES", "mg/L"),
          ("nh3_libre", "nh3", "NH₃ libre", "mg N/L"))


HEURE_MESURE_H = 7.0             # heure civile ; le calcul commence à _HEURE_DEPART (6 h)
SERIES_EAU = ("temp", "ph", "tan", "no2", "no3", "po4", "alk", "tss", "nh3_libre")


def _num(x: Any, nd: int = 3) -> float | None:
    x = float(x)
    return round(x, nd) if math.isfinite(x) else None


def construire_plan(data: Mapping[str, Any], duree: int,
                    repas: tuple[float, ...] | Callable[[float], tuple[float, ...]],
                    carbone_nom: str, volume_m3: float = 0.0) -> dict[str, Any]:
    """Plan jour par jour à partir d'une simulation complète (sortie de ``_simulate``).

    ``repas`` : heures des repas, les mêmes tous les jours, ou une fonction du poids (g)."""
    fr = data["frame"]
    t = np.asarray(data["t"], dtype=float)
    n = len(t)
    fin = float(t[-1]) if n else 0.0
    if int((data.get("meta") or {}).get("nan") or 0) > 0 or fin < duree - 0.5:
        raise ValueError(f"le calcul s'est arrêté au jour {fin:.0f} sur {duree} : plan refusé. "
                         "Relancez-le ; si cela se répète, vérifiez les valeurs de la fiche.")
    idx = [int(min(n - 1, np.searchsorted(t, j - 1e-9))) for j in range(duree + 1)]
    # Valeurs prévues à l'heure où l'on mesure : eau à 7 h ; oxygène = minimum du jour (on
    # demande la mesure du matin avant le repas, la plus basse) ; poissons en début de journée.
    matin = [int(min(n - 1, np.searchsorted(
        t, j + (HEURE_MESURE_H - _HEURE_DEPART) / 24.0 - 1e-9)))
             for j in range(duree + 1)]
    # Aliment à distribuer : la ration offerte (perte comprise), pas seulement la part mangée.
    feed = np.asarray(data["ration_kg"], dtype=float)
    series: dict[str, list[float | None]] = {"j": list(range(duree + 1))}
    for cle, col, _, _ in SERIES:
        v = np.asarray(fr[col], dtype=float)
        if cle == "o2":
            series[cle] = [_num(np.min(v[idx[j]:max(idx[j] + 1, idx[min(j + 1, duree)])]))
                           for j in range(duree)] + [None]   # jour de récolte : pas de journée simulée
        elif cle in SERIES_EAU:
            series[cle] = [_num(v[i]) for i in matin]
        else:
            series[cle] = [_num(v[i]) for i in idx]
    series["aliment_kg"] = [_num(feed[idx[j + 1]] - feed[idx[j]]) for j in range(duree)] + [None]
    # R11 : oxygène prévu heure par heure (0 h … 23 h, heure civile), pour les rappels de nuit (le
    # creux est avant l'aube). Interpolé sur la grille du modèle ; 24 valeurs par jour du cycle.
    # Le calcul commence à 6 h : rien n'est prévu avant, le premier jour.
    o2 = np.asarray(fr["o2"], dtype=float)
    heures = (np.arange(duree * 24, dtype=float) - _HEURE_DEPART) / 24.0
    o2_h = np.interp(heures, t, o2)
    o2_horaire = [[None if heures[j * 24 + h] < 0.0 else _num(o2_h[j * 24 + h], 2)
                   for h in range(24)] for j in range(duree)]

    par_jour: dict[int, dict[str, float]] = {}
    for a in data["actions"]:
        j = int(math.floor(float(a["t_d"]) + 1e-9))
        if j >= duree:
            j = duree - 1
        if j < 0:
            continue
        d = par_jour.setdefault(j, {})
        k = a["kind"]
        if k == "carbon":
            d["carbone_kg"] = d.get("carbone_kg", 0.0) + float(a.get("amount_product_g", 0.0)) / 1000
        elif k == "purge":
            d["purge_m3"] = d.get("purge_m3", 0.0) + float(a.get("amount_m3", 0.0))
            d["purge_boues_kg"] = d.get("purge_boues_kg", 0.0) + float(a.get("amount_kg_ms", 0.0))
        elif k == "exchange":
            d["echange_m3"] = d.get("echange_m3", 0.0) + float(a.get("amount_m3", 0.0))
        elif k == "sludge_drain":
            d["curage_m3"] = d.get("curage_m3", 0.0) + float(a.get("amount_m3", 0.0))
            d["curage_boues_kg"] = d.get("curage_boues_kg", 0.0) + float(a.get("amount_kg_ms", 0.0))
        elif k == "salt":
            d["sel_kg"] = d.get("sel_kg", 0.0) + float(a.get("amount_kg", 0.0))
        elif k == "po4_dose":
            d["phosphore_g"] = d.get("phosphore_g", 0.0) + float(a.get("amount_gP", 0.0))
        elif k == "bicarbonate":
            d["bicarbonate_kg"] = d.get("bicarbonate_kg", 0.0) + float(a.get("amount_kg", 0.0))
        elif k == "probiotic":
            d["probiotique"] = 1.0

    # Les doses trop petites pour être pesées attendent la suivante.
    reste, seuil = 0.0, DOSE_BICARBONATE_MIN_G_M3 * volume_m3 / 1000.0
    for j in sorted(par_jour):
        kg = par_jour[j].pop("bicarbonate_kg", 0.0) + reste
        reste = kg
        if kg > 0.0 and kg >= seuil:
            par_jour[j]["bicarbonate_kg"], reste = kg, 0.0

    consignes = []
    for j in range(duree):
        a = par_jour.get(j, {})
        alim = series["aliment_kg"][j] or 0.0
        # Poids en début de journée (6 h), comme le moteur quand il choisit l'horaire du jour.
        heures_j = repas(float(fr["w"][idx[j]])) if callable(repas) else repas
        c: dict[str, Any] = {
            "j": j, "aliment_kg": round(alim, 2), "repas": len(heures_j),
            "heures_repas": [f"{int(h):02d}:{int(round((h % 1) * 60)):02d}" for h in heures_j],
            "aliment_par_repas_kg": round(alim / max(1, len(heures_j)), 2),
        }
        for k, v in a.items():
            c[k] = round(v, 3)
        if "carbone_kg" in c:
            c["carbone_source"] = carbone_nom
        consignes.append(c)

    eco = data.get("eco") or {}
    resume = {
        "poids_final_g": series["poids_moyen"][-1], "biomasse_finale_kg": series["biomasse"][-1],
        "survie_pct": series["survie"][-1],
        "aliment_total_kg": _num(feed[idx[-1]] - feed[idx[0]], 1),
        "fcr": _num(np.asarray(data["fcr_dist"], dtype=float)[idx[-1]], 3),    # sur le distribué
        "marge": _num(eco.get("net_margin", float("nan")), 0),
        "libelle_marge": eco.get("margin_label", ""),
        "monnaie": str((data.get("meta") or {}).get("monnaie") or ""),
    }
    return {"duree_d": duree, "series": series,
            "unites": {c: (lib, u) for c, _, lib, u in SERIES},
            "consignes": consignes, "resume": resume, "o2_horaire": o2_horaire}


def demander_plan(bassin: str, *, par: str, precision: str = "Standard",
                  recalcul: bool = False, path: Path | None = None) -> int:
    """Crée le plan (statut « calcul ») et soumet son calcul ; renvoie l'identifiant du plan.

    Un seul plan de référence par bassin : le premier. ``recalcul=True`` crée un plan
    supplémentaire, jamais de référence."""
    from bftsim3 import fiches, jobs

    b = bassin_de_ferme(bassin, None, path)
    if b is None:
        raise ValueError(f"bassin {bassin} introuvable")
    ref = plan_reference(bassin, path)
    if not recalcul and ref is not None and ref["statut"] in ("calcul", "pret"):
        raise ValueError("ce bassin a déjà un plan de référence : il est figé")
    params = params_depuis_fiche(b["fiche"], precision)
    calage = fiche_calage_de(int(b["ferme_id"]), path)
    copie = None
    if calage is not None and calage["statut"] == "valide":   # retirée depuis : non calé
        params = fiches.appliquer(params, calage)
        copie = json.dumps({k: calage[k] for k in ("id", "nom", "version", "valeurs",
                                                   "empreinte_modele")})
    with _Db(path) as con:
        pid = int(con.execute(
            "INSERT INTO plans (bassin, reference, statut, duree_d, fiche, params, "
            "empreinte_modele, fiche_calage, cree_le, cree_par) "
            "VALUES (?, ?, 'calcul', ?, ?, ?, ?, ?, ?, ?)",
            (bassin, 0 if (recalcul and ref is not None and ref["statut"] != "echec") else 1,
             int(b["fiche"]["duree_j"]), json.dumps(b["fiche"]), jobs._json(params),
             fiches.empreinte_modele(), copie, _maintenant(), par)).lastrowid)
    jid = jobs.soumettre("plan", f"Plan du jour 0 — {b['nom']}", {"plan_id": pid}, par=par,
                         path=path)
    with _Db(path) as con:
        con.execute("UPDATE plans SET calcul_id = ? WHERE id = ?", (jid, pid))
    return pid


def calculer(job: Mapping[str, Any], rapport: Rapport) -> dict[str, Any]:
    """Calcul d'un plan (type de calcul « plan ») ; écrit le plan et le fige."""
    from bftsim3.fish import heures_repas

    pid = int(job["plan_id"])
    with _Db() as con:
        r = con.execute("SELECT * FROM plans WHERE id = ?", (pid,)).fetchone()
    if r is None or r["statut"] != "calcul":
        raise ValueError(f"plan {pid} introuvable ou déjà calculé")
    params = json.loads(r["params"])
    fiche = json.loads(r["fiche"])
    rapport(0.05, "simulation du cycle complet")
    d = _dash()
    try:
        data, _ = d._simulate(params, params["yaml"])
        cfg = d._apply(d._base_config(params["yaml"]), dict(params))
        fp = cfg.fish
        nom_c = dict(_choix_carbone()).get(fiche.get("carbone", ""), fiche.get("carbone", ""))
        rapport(0.9, "consignes jour par jour")
        contenu = construire_plan(data, int(r["duree_d"]), lambda w: heures_repas(fp, w),
                                  nom_c, float(cfg.volume_m3))
        data = {**data, "eco": _completer_plan(data, contenu, fiche, float(cfg.volume_m3))}
    except Exception as exc:
        with _Db() as con:
            con.execute("UPDATE plans SET statut = 'echec', message = ? WHERE id = ?",
                        (str(exc)[:500], pid))
        raise
    with _Db() as con:
        con.execute("UPDATE plans SET statut = 'pret', contenu = ?, pret_le = ? WHERE id = ?",
                    (json.dumps(contenu, allow_nan=False), _maintenant(), pid))
    if r["reference"]:
        try:                                     # le bassin s'ouvre comme un scénario calculé
            _garder_resultat(str(r["bassin"]), data, d._plain(cfg), params, fiche)
        except Exception:                        # recalculable depuis la page Résultats
            pass
    try:                                         # journal économique : prix et marge du plan
        from bftsim3 import journal_eco
        b = bassin_de_ferme(str(r["bassin"]), None)
        journal_eco.ajouter(str(r["cree_par"] or ""), "plan de bassin",
                            f"{b['nom'] if b else r['bassin']} ({r['bassin']})", data,
                            d._plain(cfg), params)
    except Exception:                            # le plan reste prêt même si le journal échoue
        pass
    return {"plan_id": pid, "bassin": r["bassin"], "resume": contenu["resume"]}


# ------------------------------------------------- le plan d'un bassin comme résultat enregistré
AUTEUR_BASSIN = "bassin:"        # auteur d'un résultat venu d'un plan : « bassin:<identifiant> »


def _garder_resultat(bassin: str, data: Mapping[str, Any], cfgp: Mapping[str, Any],
                     params: Mapping[str, Any], fiche: Mapping[str, Any], note: str = "",
                     path: Path | None = None) -> int:
    """Range le calcul complet d'un plan dans les résultats enregistrés, au nom du bassin."""
    from bftsim3 import resultats

    b = bassin_de_ferme(bassin, None, path)
    f = ferme(int(b["ferme_id"]), path) if b else None
    nom = f"{f['nom']} · {b['nom']}" if b and f else bassin
    sid, nouveau = resultats.enregistrer(data, cfgp, params, nom=nom,
                                         par=AUTEUR_BASSIN + bassin, path=path)
    if nouveau:
        notes = ["Plan du bassin, créé dans l'app"]
        if note:
            notes.append(note)
        if float(fiche.get("pertes_depart_pct") or 0.0) > 0.0:
            notes.append("survie comptée après les pertes à la mise en charge")
        resultats.renommer(sid, nom, " ; ".join(notes) + ".", path=path)
    return sid


def plan_calcule(bassin: str, path: Path | None = None) -> dict[str, Any] | None:
    """Paramètres et fiche figés du plan de référence prêt ; ``None`` s'il n'y en a pas."""
    ref = plan_reference(bassin, path)
    if ref is None or ref["statut"] != "pret":
        return None
    with _Db(path) as con:
        r = con.execute("SELECT params, fiche, empreinte_modele FROM plans WHERE id = ?",
                        (int(ref["id"]),)).fetchone()
    return {"params": json.loads(r["params"]), "fiche": json.loads(r["fiche"]),
            "empreinte_modele": r["empreinte_modele"]}


def resultat_du_bassin(bassin: str, path: Path | None = None) -> int | None:
    """Résultat complet du plan, calculé avec la version actuelle du modèle ; sinon ``None``."""
    from bftsim3 import resultats

    p = plan_calcule(bassin, path)
    return None if p is None else resultats.chercher(p["params"], path, par=AUTEUR_BASSIN + bassin)


def calculer_resultat(bassin: str, path: Path | None = None) -> int:
    """Refait le calcul complet du plan (réglages figés, modèle actuel) et le garde. Le plan que
    voit l'éleveur ne change pas."""
    from bftsim3 import fiches

    sid = resultat_du_bassin(bassin, path)
    if sid is not None:
        return sid
    p = plan_calcule(bassin, path)
    if p is None:
        raise ValueError("ce bassin n'a pas de plan prêt")
    data, cfgp = _dash()._simulate(p["params"], p["params"]["yaml"])
    if data["meta"].get("nan"):
        raise ValueError("simulation interrompue (valeurs non finies)")
    data = {**data, "eco": eco_avec_probiotique(data, p["fiche"], float(data["meta"]["duration_d"]),
                                                float(cfgp["volume_m3"]))}
    ancien = p["empreinte_modele"] != fiches.empreinte_modele()
    return _garder_resultat(
        bassin, data, cfgp, p["params"], p["fiche"],
        "recalculé avec le modèle actuel, plus récent que celui du plan affiché dans l'app : "
        "les chiffres peuvent différer un peu" if ancien else "", path)


def _synchroniser(r: Any, path: Path | None) -> dict[str, Any]:
    """Ligne de plan ; un plan dont le calcul a échoué ou disparu passe en « échec »."""
    from bftsim3 import jobs

    p = dict(r)
    if "fiche_calage" in p:          # nom et version seulement : les valeurs restent au serveur
        fc = json.loads(p["fiche_calage"]) if p["fiche_calage"] else None
        p["fiche_calage"] = None if fc is None else {k: fc[k] for k in ("nom", "version")}
    if p["statut"] == "calcul" and p["calcul_id"]:
        j = jobs.lire(int(p["calcul_id"]), path)
        if j is None or j["statut"] in ("echec", "annule"):
            msg = (j or {}).get("message") or "calcul introuvable"
            with _Db(path) as con:
                con.execute("UPDATE plans SET statut = 'echec', message = ? WHERE id = ? "
                            "AND statut = 'calcul'", (msg, p["id"]))
            p["statut"], p["message"] = "echec", msg
        else:
            p["progression"] = float(j.get("progression") or 0.0)
            attente = jobs.message_attente(j, path)
            if attente:
                p["message"] = attente
    return p


# Version d'un plan : son rang parmi les plans du bassin (1, 2, 3…). Elle augmente à chaque
# nouveau plan (relance après échec, recalcul) ; un plan prêt étant figé, même version = même plan.
_VERSION = ("(SELECT COUNT(*) FROM plans p2 WHERE p2.bassin = plans.bassin "
            "AND p2.id <= plans.id) AS version")


def plan_reference(bassin: str, path: Path | None = None) -> dict[str, Any] | None:
    """Le plan de référence le plus récent non en échec, sinon le dernier (sans contenu)."""
    with _Db(path) as con:
        rows = con.execute("SELECT id, bassin, reference, statut, calcul_id, duree_d, "
                           "empreinte_modele, fiche_calage, message, cree_le, pret_le, "
                           f"{_VERSION} FROM plans "
                           "WHERE bassin = ? AND reference = 1 ORDER BY id", (bassin,)).fetchall()
    plans = [_synchroniser(r, path) for r in rows]
    vivants = [p for p in plans if p["statut"] != "echec"]
    return (vivants or plans or [None])[0]


def bassin_du_calcul(calcul_id: int, path: Path | None = None) -> str | None:
    """Bassin du plan calculé par ce calcul (page Calculs → « Voir le résultat »)."""
    with _Db(path) as con:
        r = con.execute("SELECT bassin FROM plans WHERE calcul_id = ? ORDER BY id DESC LIMIT 1",
                        (int(calcul_id),)).fetchone()
        return str(r[0]) if r else None


def plans_du_bassin(bassin: str, path: Path | None = None) -> list[dict[str, Any]]:
    with _Db(path) as con:
        rows = con.execute("SELECT id, bassin, reference, statut, calcul_id, duree_d, "
                           "empreinte_modele, fiche_calage, message, cree_le, pret_le, "
                           f"{_VERSION} FROM plans "
                           "WHERE bassin = ? ORDER BY id", (bassin,)).fetchall()
    return [_synchroniser(r, path) for r in rows]


BOUE_KG_MS_M3 = 20.0            # boue du fond : 20 kg de matière sèche par m³ (défaut du moteur)


def _o2_en_heure_civile(o2: list[list[float | None]]) -> list[list[float | None]]:
    """Plan d'avant : ses 24 valeurs par jour partaient de 6 h (début du calcul), pas de minuit.
    Reconnu à sa toute première valeur, remplie ; un plan récent n'a rien avant 6 h le jour 0."""
    if not o2 or not o2[0] or o2[0][0] is None:
        return o2
    d = int(_HEURE_DEPART)
    plat = [None] * d + [v for jour in o2 for v in jour]
    return [plat[24 * j:24 * (j + 1)] for j in range(len(o2))]


def contenu_plan(plan_id: int, path: Path | None = None, *,
                 avec_taches: bool = True) -> dict[str, Any] | None:
    """Contenu d'un plan prêt, avec ``taches[j]`` dérivées des consignes (voir :func:`taches`)."""
    with _Db(path) as con:
        r = con.execute("SELECT contenu, fiche FROM plans WHERE id = ? AND statut = 'pret'",
                        (plan_id,)).fetchone()
    if not r:
        return None
    contenu = json.loads(r["contenu"])
    for c in contenu["consignes"]:            # plan d'avant : curage connu en matière sèche seulement
        if c.get("curage_boues_kg") and "curage_m3" not in c:
            c["curage_m3"] = round(float(c["curage_boues_kg"]) / BOUE_KG_MS_M3, 3)
    if contenu.get("o2_horaire"):
        contenu["o2_horaire"] = _o2_en_heure_civile(contenu["o2_horaire"])
    if not avec_taches:
        return contenu
    fiche = json.loads(r["fiche"])
    tous_les = rythme_probiotique(fiche)
    contenu["reperes"] = reperes_bassin(fiche)
    contenu["taches"] = [taches(j, c, tous_les) for j, c in enumerate(contenu["consignes"])]
    contenu["protocole"] = protocole(len(contenu["consignes"]), tous_les)
    return contenu


def protocole(duree: int, tous_les: int) -> dict[str, Any]:
    """Prélèvements du plan sous forme compacte, pour que le téléphone construise une journée
    sans réseau (F10) : les clés de chaque jour, une fiche par mesure, et les deux textes qui
    changent les jours de rappel du probiotique. Voir :func:`prelevements` et :func:`journee`."""
    cles: list[list[str]] = []
    mesures: dict[str, dict[str, Any]] = {}
    quand_rappel = ""
    for j in range(duree):
        jour = prelevements(j, tous_les)
        cles.append([p["cle"] for p in jour])
        for p in jour:
            if p["rappel"]:
                quand_rappel = p["quand"]
            else:
                mesures.setdefault(p["cle"], p)
    return {"probiotique_j": tous_les, "cles": cles, "mesures": mesures,
            "quand_rappel": quand_rappel, "rappel": texte_rappel_probiotique(tous_les)}


def texte_rappel_probiotique(tous_les: int) -> str:
    return (f"Rappel : donnez le probiotique aujourd'hui pour entretenir et "
            f"réensemencer le floc (tous les {tous_les} jours).")


# --------------------------------------------------------------------------- jour et comparaison
CONSIGNES_LIBELLES = {
    "aliment_kg": ("Aliment à distribuer", "kg"),
    "carbone_kg": ("Carbone à ajouter", "kg"),
    "bicarbonate_kg": ("Bicarbonate à ajouter", "kg"),
    "purge_m3": ("Purge des boues (eau retirée)", "m³"),
    "echange_m3": ("Renouvellement d'eau", "m³"),
    "curage_m3": ("Curage du fond (boue à retirer)", "m³"),
    "sel_kg": ("Sel à ajouter", "kg"),
    "phosphore_g": ("Phosphore à ajouter", "g P"),
}


# Pourquoi de chaque tâche : les déclencheurs du pilote et des régulateurs du modèle
# (``catalogue.ACTIONS``, ``advisor.PilotConfig``), dits simplement. Aucun calcul en plus.
POURQUOI = {
    "repas": "Ration du plan : le pilote l'ajuste au poids des poissons, à la température et à "
             "l'oxygène prévus.",
    "carbone_kg": "Le carbone nourrit les bactéries du floc, qui transforment l'ammoniac rejeté "
                  "par les poissons (rapport carbone/azote du plan).",
    "bicarbonate_kg": "L'alcalinité prévue baisse : le bicarbonate de sodium la garde au-dessus de "
                      "100 mg/L et tient le pH.",
    "purge_m3": "Les matières en suspension prévues dépassent la cible : purger évite le "
                "colmatage des branchies.",
    "echange_m3": "Le nitrate prévu dépasse la cible : un renouvellement d'eau le fait baisser.",
    "curage_m3": "La boue prévue au fond dépasse la cible : la retirer évite qu'elle "
                       "consomme l'oxygène.",
    "sel_kg": "Le nitrite prévu est haut : le chlorure du sel protège les poissons.",
    "phosphore_g": "Le phosphate prévu passe sous le minimum : les bactéries du floc en manquent.",
    "probiotique": "Rythme de la fiche : le probiotique entretient et réensemence le floc.",
    "mesures": "Protocole de suivi : ces mesures comparent le bassin au plan et déclenchent les "
               "alertes.",
    "pesee": "Pesée tous les 14 jours : elle vérifie la croissance prévue et règle la ration.",
    "releve": "Relevé du soir : morts du jour et aliment réellement distribué.",
}
# Apports du plan : quantité de la consigne → (titre, unité, mesure qui dit que c'est fait).
APPORTS = (("carbone_kg", "Ajouter le carbone", "kg", "carbone"),
           ("bicarbonate_kg", "Ajouter le bicarbonate", "kg", "bicarbonate"),
           ("purge_m3", "Purger les boues", "m³", "purge_m3"),
           ("echange_m3", "Renouveler l'eau", "m³", "echange_m3"),
           ("curage_m3", "Curer le fond", "m³", "curage_m3"),
           ("sel_kg", "Ajouter le sel", "kg", "sel_kg"),
           ("phosphore_g", "Ajouter le phosphore", "g P", "phosphore_g"))
_PESEE = ("poids_moyen", "n_peses")


def moment_de_l_heure(heure: str) -> str:
    """« matin » avant 11 h, « midi » avant 15 h, sinon « soir » (même règle que l'app)."""
    try:
        h = int(heure.split(":")[0])
    except ValueError:
        return "matin"
    return "matin" if h < 11 else ("midi" if h < 15 else "soir")


def taches(j: int, consigne: Mapping[str, Any] | None, tous_les: int = 7) -> list[dict[str, Any]]:
    """Tâches du jour ``j`` : ``{id, moment, heure, type, titre, quantite, unite, pourquoi, cles}``.

    L'``id`` est stable (même jour, même plan → même id) et identique à celui de l'app
    (``repas-08:00``, ``apport-carbone_kg``, ``mesures-matin``…) : une tâche cochée hors ligne
    se retrouve au retour du réseau."""
    prel = prelevements(j, tous_les)
    out: list[dict[str, Any]] = []

    def ajouter(id_: str, moment: str, type_: str, titre: str, pourquoi: str, *,
                heure: str | None = None, quantite: float | None = None, unite: str = "",
                cles: list[str] | None = None) -> None:
        out.append({"id": id_, "moment": moment, "heure": heure, "type": type_, "titre": titre,
                    "quantite": quantite, "unite": unite, "pourquoi": pourquoi,
                    "cles": cles or []})

    mesures = [p for p in prel if not p["si_fait"] and p["cle"] not in _PESEE]
    soir = [p for p in mesures if "soir" in p["quand"] or p["quand"].startswith("total")]
    matin = [p for p in mesures if p not in soir]
    if matin:
        ajouter("mesures-matin", "matin", "mesures", "Mesures du matin", POURQUOI["mesures"],
                cles=[p["cle"] for p in matin])
    if any(p["cle"] == "poids_moyen" for p in prel):
        ajouter("pesee", "matin", "mesures", "Pesée", POURQUOI["pesee"], cles=list(_PESEE))
    c = consigne or {}
    if float(c.get("aliment_kg") or 0) > 0:
        for h in c.get("heures_repas") or []:
            ajouter(f"repas-{h}", moment_de_l_heure(h), "repas", f"Repas de {h}",
                    POURQUOI["repas"], heure=h, quantite=c.get("aliment_par_repas_kg"),
                    unite="kg")
    for cle, titre, unite, mesure in APPORTS:
        q = float(c.get(cle) or 0)
        if q > 0:
            if cle == "carbone_kg" and c.get("carbone_source"):
                titre = f"{titre} ({c['carbone_source']})"
            ajouter(f"apport-{cle}", "midi", "apport", titre, POURQUOI[cle], quantite=round(q, 3),
                    unite=unite, cles=[mesure])
    if float(c.get("probiotique") or 0) > 0 or any(p["rappel"] for p in prel):
        ajouter("apport-probiotique", "midi", "apport", "Donner le probiotique",
                f"{POURQUOI['probiotique']} Tous les {tous_les} jours.", cles=["probiotique_g"])
    if soir:
        ajouter("releve-soir", "soir", "releve", "Relevé du soir", POURQUOI["releve"],
                cles=[p["cle"] for p in soir])
    return out


def _mesures_du_jour(bassin: str, jour: date, path: Path | None) -> dict[str, float]:
    df = terrain.tableau(bassin, path)
    if df.empty:
        return {}
    ligne = df[df["jour"] == jour]
    if ligne.empty:
        return {}
    r = ligne.iloc[0]
    return {m.cle: float(r[m.cle]) for m in terrain.MESURES
            if m.cle in r and r[m.cle] == r[m.cle]}


def _floc_recent(bassin: str, debut: date, j: int, path: Path | None
                 ) -> dict[int, dict[str, float]]:
    """Imhoff et MES saisis du jour ``j - 7`` au jour ``j``, par jour du cycle."""
    df = terrain.tableau(bassin, path)
    out: dict[int, dict[str, float]] = {}
    if df.empty:
        return out
    for _, r in df.iterrows():
        k = (r["jour"] - debut).days
        if j - 7 <= k <= j:
            out[k] = {c: float(r[c]) for c in ("imhoff", "tss") if c in r and r[c] == r[c]}
    return out


def rappels_du_jour(bassin: str, jour: date, path: Path | None = None
                    ) -> tuple[list[str], list[str]]:
    """(urgences, rappels) du probiotique pour un bassin à une date : chute du floc, ou jour
    de rappel au rythme de la fiche (7 j si le bassin n'a pas de fiche de ferme)."""
    info = {b["bassin"]: b for b in terrain.bassins(path)}.get(bassin)
    if not info or not info.get("mise_en_eau"):
        return [], []
    debut = date.fromisoformat(str(info["mise_en_eau"]))
    j = (jour - debut).days
    chute = chute_du_floc(_floc_recent(bassin, debut, j, path), j)
    if chute:
        return [chute], []
    b = bassin_de_ferme(bassin, None, path)
    tous_les = rythme_probiotique(b["fiche"] if b else None)
    if rappel_probiotique(j, tous_les):
        return [], [f"Rappel : donnez le probiotique aujourd'hui pour entretenir et "
                    f"réensemencer le floc (tous les {tous_les} jours)."]
    return [], []


# Alerte de mortalité : part du stock mis en charge qui meurt en un jour. Repère de ferme (chaque
# élevage fixe le sien, aucun seuil publié ne fait référence) ; 5 poissons au moins.
MORTS_ALERTE_PCT_J = 0.5
MORTS_ALERTE_MIN = 5
MES_ALERTE_FACTEUR = 1.2                 # la purge se déclenche à la cible : on alerte au-dessus


def reperes_bassin(fiche: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Repères d'alerte qui dépendent du bassin (même forme que ``terrain.reperes``) : morts du
    jour selon le stock, MES selon la cible de purge choisie dans la fiche."""
    morts = max(MORTS_ALERTE_MIN,
                math.ceil(MORTS_ALERTE_PCT_J / 100.0 * float(fiche.get("n_poissons") or 0.0)))
    general = terrain.reperes()["tss"]
    mes = max(float(general["haut"]), MES_ALERTE_FACTEUR * float(fiche.get("mes_cible") or 0.0))
    return {
        "tss": {**general, "haut": round(mes)},
        "morts": {"libelle": "Morts", "unite": "poissons", "bas": None, "haut": morts,
                  "texte": "mortalité anormale pour un jour",
                  "source": "repère de ferme : 0,5 % du stock par jour"},
    }


# Conduite à tenir devant une alerte ; mêmes textes que l'app (``planLocal.ts``).
ACTION_MORTS = ("Mortalité anormale : mesurez tout de suite l'oxygène, le TAN, le nitrite et le pH, "
                "retirez les morts et prévenez votre conseiller ou un vétérinaire.")
ACTION_FROID = ("Eau trop froide : les poissons mangent et digèrent mal. Réduisez la ration et "
                "protégez ou chauffez le bassin.")
ACTION_CHAUD = ("Eau trop chaude : elle tient moins d'oxygène. Renforcez l'aération, ombragez le "
                "bassin et réduisez la ration.")
ACTION_NITRATE = ("Nitrate haut : renouvelez une partie de l'eau avec une eau saine, à la même "
                  "température, et mesurez de nouveau dans quelques jours.")
# Un pH haut rend l'ammoniac plus toxique : le bicarbonate est le remède du pH bas seulement.
ACTION_PH_BAS = "Alcalinité ou pH bas : ajoutez du bicarbonate de sodium, en plusieurs petites doses."
ACTION_PH_HAUT = ("pH trop haut : n'ajoutez ni bicarbonate ni chaux. Mesurez le TAN (l'ammoniac est "
                  "plus toxique à pH haut), réduisez la ration et mesurez de nouveau le pH demain "
                  "matin.")


def journee(b: Mapping[str, Any], j: int, path: Path | None = None) -> dict[str, Any]:
    """Consignes, prélèvements, valeurs prévues et saisies, alertes pour le jour ``j``."""
    debut = date.fromisoformat(b["fiche"]["mise_en_eau"])
    jour = debut + timedelta(days=j)
    ref = plan_reference(b["bassin"], path)
    contenu = (contenu_plan(int(ref["id"]), path, avec_taches=False)
               if ref and ref["statut"] == "pret" else None)
    duree = int(b["fiche"]["duree_j"])
    prevu: dict[str, float | None] = {}
    consignes: dict[str, Any] | None = None
    if contenu and 0 <= j <= duree:
        s = contenu["series"]
        prevu = {k: s[k][j] for k, *_ in SERIES}
        if j < duree:
            consignes = contenu["consignes"][j]
    saisi = _mesures_du_jour(b["bassin"], jour, path)
    du_bassin = reperes_bassin(b["fiche"])
    alertes = terrain.alertes(saisi, du_bassin)
    actions_alerte = []
    tous_les = rythme_probiotique(b["fiche"])
    chute = chute_du_floc(_floc_recent(b["bassin"], debut, j, path), j)
    if chute:
        actions_alerte.append(chute)
    rappels = []
    if not chute and 0 <= j < duree and rappel_probiotique(j, tous_les):
        rappels.append(texte_rappel_probiotique(tous_les))
    if any(a.startswith("Oxygène") for a in alertes):
        actions_alerte.append("Oxygène bas : renforcez l'aération tout de suite et réduisez ou "
                              "sautez le prochain repas, quoi que dise le plan.")
    if any(a.startswith("Morts") for a in alertes):
        actions_alerte.append(ACTION_MORTS)
    if any(a.startswith(("Nitrite", "NH₃")) for a in alertes):
        actions_alerte.append("Azote toxique : réduisez la ration, vérifiez l'apport de carbone ; "
                              "un renouvellement d'eau partiel est possible.")
    temp = saisi.get("temp")
    if temp is not None and temp < terrain.TEMP_PLAGE[0]:
        actions_alerte.append(ACTION_FROID)
    if temp is not None and temp > terrain.TEMP_PLAGE[1]:
        actions_alerte.append(ACTION_CHAUD)
    if any(a.startswith("Matières") for a in alertes):
        actions_alerte.append("MES hautes : purgez le décanteur aujourd'hui.")
    ph = saisi.get("ph")
    if any(a.startswith("Alcalinité") for a in alertes) or (ph is not None
                                                             and ph < terrain.PH_PLAGE[0]):
        actions_alerte.append(ACTION_PH_BAS)
    if ph is not None and ph > terrain.PH_PLAGE[1]:
        actions_alerte.append(ACTION_PH_HAUT)
    if any(a.startswith("Nitrate") for a in alertes):
        actions_alerte.append(ACTION_NITRATE)
    return {"j": j, "date": jour.isoformat(), "duree_d": duree,
            "hors_cycle": not (0 <= j < duree),
            "plan": None if ref is None else {k: ref[k] for k in ("id", "statut", "message",
                                                                "version")},
            "consignes": consignes,
            "prelevements": prelevements(j, tous_les) if 0 <= j < duree else [],
            "taches": taches(j, consignes, tous_les) if 0 <= j < duree else [],
            "o2_horaire": (contenu.get("o2_horaire") or [[]] * duree)[j] if contenu and 0 <= j < duree else [],
            "prevu": prevu, "saisi": saisi, "alertes": alertes,
            "actions_alerte": actions_alerte, "rappels": rappels, "reperes": du_bassin}


def comparaison(b: Mapping[str, Any], path: Path | None = None) -> dict[str, Any]:
    """Séries prévues (plan de référence) et mesures réelles, par grandeur."""
    ref = plan_reference(b["bassin"], path)
    contenu = (contenu_plan(int(ref["id"]), path, avec_taches=False)
               if ref and ref["statut"] == "pret" else None)
    debut = date.fromisoformat(b["fiche"]["mise_en_eau"])
    df = terrain.tableau(b["bassin"], path)
    reel: dict[str, list[list[float]]] = {}
    if not df.empty:
        for _, r in df.iterrows():
            j = (r["jour"] - debut).days
            for k, *_ in SERIES:
                if k in r and r[k] == r[k]:
                    reel.setdefault(k, []).append([j, float(r[k])])
            if "aliment" in r and r["aliment"] == r["aliment"]:
                reel.setdefault("aliment_kg", []).append([j, float(r["aliment"])])
            # Imhoff : pas de courbe prévue, mais le téléphone en a besoin pour voir la chute du floc.
            if "imhoff" in r and r["imhoff"] == r["imhoff"]:
                reel.setdefault("imhoff", []).append([j, float(r["imhoff"])])
    return {"plan": None if ref is None else {k: ref[k] for k in ("id", "statut")},
            "prevu": contenu["series"] if contenu else None,
            "unites": contenu["unites"] if contenu else {c: (lib, u) for c, _, lib, u in SERIES},
            "resume": contenu["resume"] if contenu else None, "reel": reel,
            "reperes": reperes_bassin(b["fiche"])}


def enregistrer_journee(b: Mapping[str, Any], j: int, valeurs: Mapping[str, Any], *, par: str,
                        remarque: str = "", age_s: float | None = None,
                        path: Path | None = None) -> dict[str, Any]:
    """Mesures et actions réelles du jour ``j`` (mêmes tables que la saisie terrain).
    ``age_s`` : temps écoulé depuis la saisie sur le téléphone (voir ``terrain.note_le``)."""
    duree = int(b["fiche"]["duree_j"])
    if not (0 <= j <= duree + 30):
        raise ValueError(f"jour {j} hors du cycle (0 à {duree})")
    debut = date.fromisoformat(b["fiche"]["mise_en_eau"])
    jour = debut + timedelta(days=j)
    if jour > aujourdhui() + timedelta(days=1):
        raise ValueError("impossible de saisir des mesures pour un jour futur")
    propres = {k: (None if v in (None, "") else float(v)) for k, v in valeurs.items()}
    n = terrain.enregistrer(b["bassin"], jour, propres, par=par, source="mobile",
                            remarque=remarque, note_le=terrain.note_le(age_s), path=path)
    return {"enregistrees": n, **journee(b, j, path)}
