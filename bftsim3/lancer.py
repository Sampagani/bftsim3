"""Tout lancer sur un poste (PC personnel) : tableau de bord, API de l'app mobile, travailleur.

    python -m bftsim3.lancer

Tableau de bord : http://localhost:8501 · app mobile : http://localhost:8000 (ou l'adresse du
PC sur le réseau local). Un seul travailleur de calculs tourne, dans ce processus. Ctrl+C
arrête tout.
"""

from __future__ import annotations

import os
import subprocess
import sys
import threading
from pathlib import Path

from bftsim3 import jobs, store

_ROOT = Path(__file__).resolve().parents[1]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    port_tdb = argv[0] if len(argv) > 0 else "8501"
    port_api = argv[1] if len(argv) > 1 else "8000"
    env = dict(os.environ, BFTSIM_TRAVAILLEUR="0", BFTSIM_TRAVAILLEUR_API="0")
    env.setdefault("BFTSIM_URL_MOBILE", f"http://localhost:{port_api}")
    # Sans connexion Google réglée, le tableau de bord s'ouvre en administrateur : il n'écoute donc
    # que sur cet ordinateur. BFTSIM_ADRESSE_TDB=0.0.0.0 l'ouvre au réseau. L'API reste ouverte aux
    # téléphones, qui doivent donner un code d'accès.
    adresse = os.environ.get("BFTSIM_ADRESSE_TDB", "").strip() or "127.0.0.1"
    procs = [
        subprocess.Popen([sys.executable, "-m", "streamlit", "run",
                          str(_ROOT / "bftsim3" / "dashboard_advanced.py"),
                          "--server.port", port_tdb, "--server.address", adresse,
                          "--browser.serverAddress", "localhost",
                          "--browser.gatherUsageStats", "false"],
                         cwd=_ROOT, env=env),
        subprocess.Popen([sys.executable, "-m", "uvicorn", "bftsim3.api:app",
                          "--host", "0.0.0.0", "--port", port_api], cwd=_ROOT, env=env),
    ]
    arret = threading.Event()
    n = int(os.environ.get("BFTSIM_PARALLELES", "1"))
    print(f"BFTSim : tableau de bord http://localhost:{port_tdb} · app mobile "
          f"http://localhost:{port_api} · base {store.chemin_db()} · {n} calcul(s) à la fois. "
          "Ctrl+C pour tout arrêter.", flush=True)
    try:
        jobs.travailleur(arret, paralleles=n)
    except KeyboardInterrupt:
        pass
    finally:
        arret.set()
        for p in procs:
            p.terminate()
        for p in procs:
            try:
                p.wait(10)
            except subprocess.TimeoutExpired:
                p.kill()
    return 0


if __name__ == "__main__":
    sys.exit(main())
