"""Maintenance d'une installation BFTSim : état, sauvegarde, restauration, vérification, purge.

Tout ce qui doit survivre à une mise à jour tient dans deux endroits :

* la base SQLite (``BFTSIM_DB``) : comptes, journal, mesures de terrain, calculs, fiches de calage ;
* le dossier des scénarios enregistrés (``BFTSIM_SCENARIOS``).

Une **sauvegarde** est une archive zip qui contient une copie cohérente de la base (faite avec
l'API de sauvegarde de SQLite, donc sûre pendant que l'application tourne) et les scénarios.

En ligne de commande ::

    python -m bftsim3.admin etat
    python -m bftsim3.admin sauvegarder /chemin/sauvegardes --garder 14
    python -m bftsim3.admin verifier
    python -m bftsim3.admin purger --jours 90
    python -m bftsim3.admin restaurer /chemin/sauvegardes/bftsim-....zip --oui
"""

from __future__ import annotations

import argparse
import io
import os
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from bftsim3 import store

PREFIXE = "bftsim-"
_NOM_DB = "bftsim.db"
_DOSSIER_SCN = "scenarios"
_ROOT = Path(__file__).resolve().parents[1]
STATUTS_FINIS = ("termine", "echec", "annule")
# Une sauvegarde de nuit plus vieille que ça signale une sauvegarde automatique en panne.
ALERTE_SAUVEGARDE_H = 36.0


def dossier_sauvegardes() -> Path:
    """Dossier des sauvegardes de nuit (``BFTSIM_SAUVEGARDES``, par défaut ``/sauvegardes``)."""
    defaut = (Path(__file__).resolve().parents[1] / "sauvegardes" if os.name == "nt"
              else "/sauvegardes")               # Windows : deploy/windows-sauvegarde.bat
    return Path(os.environ.get("BFTSIM_SAUVEGARDES", defaut))


def derniere_sauvegarde(dossier: Path | None = None) -> dict[str, Any] | None:
    """La plus récente archive du dossier, avec son âge en heures ; ``None`` s'il n'y en a pas."""
    d = dossier or dossier_sauvegardes()
    if not d.is_dir():
        return None
    archives = sorted(d.glob(f"{PREFIXE}*.zip"), key=lambda f: f.stat().st_mtime)
    if not archives:
        return None
    f = archives[-1]
    le = datetime.fromtimestamp(f.stat().st_mtime, timezone.utc)
    return {"fichier": f.name, "le": le.isoformat(timespec="minutes"),
            "age_h": (datetime.now(timezone.utc) - le).total_seconds() / 3600.0,
            "taille_octets": f.stat().st_size, "nombre": len(archives)}


def _horodatage() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def version_code() -> str:
    """``BFTSIM_VERSION`` (fixée à la construction de l'image) ou le commit git, sinon « inconnue »."""
    env = os.environ.get("BFTSIM_VERSION", "").strip()
    if env:
        return env
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=_ROOT,
                             capture_output=True, text=True, timeout=5)
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return "inconnue"


# --------------------------------------------------------------------------- état
def verifier(path: Path | None = None) -> list[str]:
    """Résultat de ``PRAGMA integrity_check`` : ``["ok"]`` si la base est saine."""
    p = path or store.chemin_db()
    if not p.is_file():
        return [f"base absente : {p}"]
    con = sqlite3.connect(p, timeout=30.0)
    try:
        return [str(r[0]) for r in con.execute("PRAGMA integrity_check").fetchall()]
    finally:
        con.close()


def etat(path: Path | None = None) -> dict[str, Any]:
    """Chemins, tailles, lignes par table, calculs par statut, version du code et du modèle."""
    from bftsim3 import fiches   # import tardif : fiches importe le moteur

    p = path or store.chemin_db()
    scn = store.dossier_scenarios()
    res: dict[str, Any] = {
        "base": str(p), "base_existe": p.is_file(),
        "taille_octets": p.stat().st_size if p.is_file() else 0,
        "scenarios": str(scn),
        "n_scenarios": len(list(scn.glob("*.yaml"))) if scn.is_dir() else 0,
        "tables": {}, "calculs": {},
        "version_code": version_code(), "empreinte_modele": fiches.empreinte_modele(),
        "sqlite": sqlite3.sqlite_version,
    }
    if not p.is_file():
        return res
    con = sqlite3.connect(p, timeout=30.0)
    try:
        noms = [r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name")]
        res["tables"] = {n: con.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0]
                         for n in noms}
        if "calculs" in noms:
            res["calculs"] = dict(con.execute(
                "SELECT statut, COUNT(*) FROM calculs GROUP BY statut").fetchall())
    finally:
        con.close()
    return res


# --------------------------------------------------------------------------- sauvegarde
def _copie_db(source: Path, cible: Path) -> None:
    """Copie cohérente d'une base SQLite, même ouverte par d'autres processus."""
    src = sqlite3.connect(source, timeout=30.0)
    dst = sqlite3.connect(cible)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()


def archive_octets(path: Path | None = None) -> bytes:
    """Archive zip (base + scénarios) en mémoire, pour un bouton de téléchargement."""
    p = path or store.chemin_db()
    if not p.is_file():
        raise FileNotFoundError(f"base absente : {p} (rien à sauvegarder ; elle est créée "
                                "à la première ouverture de l'application)")
    scn = store.dossier_scenarios()
    buf = io.BytesIO()
    with tempfile.TemporaryDirectory() as tmp:
        copie = Path(tmp) / _NOM_DB
        _copie_db(p, copie)
        controle = verifier(copie)
        if controle != ["ok"]:
            raise RuntimeError(f"la copie de la base n'est pas saine : {controle[:3]}")
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(copie, _NOM_DB)
            if scn.is_dir():
                for f in sorted(scn.glob("*.yaml")):
                    z.write(f, f"{_DOSSIER_SCN}/{f.name}")
            z.writestr("LISEZMOI.txt",
                       f"Sauvegarde BFTSim du {datetime.now(timezone.utc).isoformat()} (UTC)\n"
                       f"Code : {version_code()}\nBase d'origine : {p}\n"
                       f"Restaurer : python -m bftsim3.admin restaurer <ce fichier> --oui\n")
    return buf.getvalue()


def sauvegarder(dossier: Path, *, garder: int | None = None,
                path: Path | None = None) -> Path:
    """Écrit ``bftsim-AAAAMMJJ-HHMMSS.zip`` dans ``dossier`` ; garde les ``garder`` plus récentes."""
    dossier.mkdir(parents=True, exist_ok=True)
    cible = dossier / f"{PREFIXE}{_horodatage()}.zip"
    tmp = cible.with_suffix(".zip.part")
    tmp.write_bytes(archive_octets(path))
    os.chmod(tmp, 0o640)              # comptes et mesures : pas lisibles par tous sur la machine
    tmp.replace(cible)
    if garder is not None and garder > 0:
        anciennes = sorted(dossier.glob(f"{PREFIXE}*.zip"))[:-garder]
        for f in anciennes:
            f.unlink()
    return cible


def restaurer(archive: Path, *, path: Path | None = None,
              dossier_securite: Path | None = None) -> Path | None:
    """Remplace la base et les scénarios par ceux de l'archive.

    L'état actuel est d'abord sauvegardé (dans ``dossier_securite``, par défaut à côté de la
    base, sous-dossier ``avant-restauration``) ; renvoie le chemin de cette sauvegarde.
    Arrêtez l'application pendant la restauration.
    """
    p = path or store.chemin_db()
    scn = store.dossier_scenarios()
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(archive) as z:
        noms = z.namelist()
        if _NOM_DB not in noms:
            raise ValueError(f"{archive} : pas de {_NOM_DB} dans l'archive")
        for n in noms:   # pas de chemin qui sorte du dossier temporaire
            if n.startswith("/") or ".." in Path(n).parts:
                raise ValueError(f"{archive} : chemin refusé dans l'archive ({n})")
        z.extractall(tmp)
        nouvelle = Path(tmp) / _NOM_DB
        controle = verifier(nouvelle)
        if controle != ["ok"]:
            raise ValueError(f"la base de l'archive n'est pas saine : {controle[:3]}")
        securite = None
        if p.is_file():
            securite = sauvegarder(dossier_securite or p.parent / "avant-restauration", path=p)
        p.parent.mkdir(parents=True, exist_ok=True)
        _copie_db(nouvelle, p)
        src_scn = Path(tmp) / _DOSSIER_SCN
        if src_scn.is_dir():
            scn.mkdir(parents=True, exist_ok=True)
            for f in scn.glob("*.yaml"):
                f.unlink()
            for f in src_scn.glob("*.yaml"):
                (scn / f.name).write_bytes(f.read_bytes())
    return securite


def purger_calculs(jours: int, path: Path | None = None) -> int:
    """Supprime les calculs finis (terminés, en échec, annulés) de plus de ``jours`` jours.

    Les fiches de calage gardent leurs valeurs : elles ne dépendent pas de la ligne de calcul.
    """
    if jours < 1:
        raise ValueError("jours doit valoir au moins 1")
    from bftsim3 import jobs

    limite = (datetime.now(timezone.utc) - timedelta(days=jours)).isoformat(timespec="seconds")
    with jobs._Db(path) as con:
        cur = con.execute(
            f"DELETE FROM calculs WHERE statut IN ({','.join('?' * len(STATUTS_FINIS))}) "
            "AND COALESCE(fin, cree_le) < ?", (*STATUTS_FINIS, limite))
        return cur.rowcount


def compacter(path: Path | None = None) -> tuple[int, int]:
    """``VACUUM`` : rend au disque la place libérée ; renvoie (taille avant, taille après)."""
    p = path or store.chemin_db()
    avant = p.stat().st_size
    con = sqlite3.connect(p, timeout=30.0)
    try:
        con.execute("VACUUM")
    finally:
        con.close()
    return avant, p.stat().st_size


# --------------------------------------------------------------------------- ligne de commande
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m bftsim3.admin",
                                 description="Maintenance d'une installation BFTSim.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("etat", help="chemins, tailles, lignes par table, versions")
    s = sub.add_parser("sauvegarder", help="archive zip de la base et des scénarios")
    s.add_argument("dossier", type=Path)
    s.add_argument("--garder", type=int, default=None, help="nombre d'archives à conserver")
    sub.add_parser("verifier", help="contrôle d'intégrité de la base")
    pu = sub.add_parser("purger", help="supprimer les vieux calculs finis")
    pu.add_argument("--jours", type=int, required=True)
    sub.add_parser("compacter", help="VACUUM de la base")
    r = sub.add_parser("restaurer", help="remplacer la base et les scénarios par une archive")
    r.add_argument("archive", type=Path)
    r.add_argument("--oui", action="store_true", help="confirmer le remplacement")
    a = ap.parse_args(argv)
    try:
        return _executer(a)
    except (OSError, ValueError, RuntimeError, sqlite3.Error, zipfile.BadZipFile) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1


def _executer(a: argparse.Namespace) -> int:
    if a.cmd == "etat":
        e = etat()
        print(f"Base        : {e['base']} ({e['taille_octets'] / 1e6:.2f} Mo)"
              + ("" if e["base_existe"] else " — absente"))
        print(f"Scénarios   : {e['scenarios']} ({e['n_scenarios']} fichiers)")
        print(f"Code        : {e['version_code']} · modèle {e['empreinte_modele']} · "
              f"SQLite {e['sqlite']}")
        for t, n in e["tables"].items():
            print(f"  {t:<20} {n:>8}")
        if e["calculs"]:
            print("Calculs     : " + ", ".join(f"{k} {v}" for k, v in e["calculs"].items()))
        return 0
    if a.cmd == "sauvegarder":
        print(sauvegarder(a.dossier, garder=a.garder))
        return 0
    if a.cmd == "verifier":
        res = verifier()
        print("\n".join(res))
        return 0 if res == ["ok"] else 1
    if a.cmd == "purger":
        print(f"{purger_calculs(a.jours)} calcul(s) supprimé(s).")
        return 0
    if a.cmd == "compacter":
        avant, apres = compacter()
        print(f"{avant / 1e6:.2f} Mo → {apres / 1e6:.2f} Mo")
        return 0
    if a.cmd == "restaurer":
        if not a.oui:
            print("La restauration remplace la base et les scénarios actuels. Arrêtez "
                  "l'application, puis relancez avec --oui.")
            return 2
        sec = restaurer(a.archive)
        print(f"Restauré depuis {a.archive}."
              + (f" État précédent sauvegardé dans {sec}." if sec else ""))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
