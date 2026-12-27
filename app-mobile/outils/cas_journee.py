"""Journées du serveur pour vérifier la journée construite par le téléphone (F10).

Une ferme jetable, un bassin de 30 jours (précision « Rapide »), quelques mesures (oxygène bas,
floc qui chute), puis, par l'API elle-même : le plan complet (``GET /plan``), l'Imhoff et les MES
réels (``GET /comparaison``) et la journée de plusieurs jours (``GET /jour/{j}``). Le test jest
``planLocal.test.ts`` reconstruit chaque journée depuis le plan seul et la compare.

Écrit ``tests/cas_journee.json``. Usage (racine du dépôt) : ``python app-mobile/outils/cas_journee.py``.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))
SORTIE = RACINE / "tests" / "cas_journee.json"
JOURS = (0, 3, 5, 6, 7, 10, 14, 17, 20, 29, 30, 35)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["BFTSIM_DB"] = str(Path(tmp) / "f.db")
        os.environ["BFTSIM_SCENARIOS"] = str(Path(tmp) / "scenarios")
        os.environ.pop("BFTSIM_ADMINS", None)
        from fastapi.testclient import TestClient

        from bftsim3 import api, ferme, jobs, terrain

        debut = date(2026, 1, 5)
        fid = ferme.creer_ferme("Ferme de cas")
        code = ferme.creer_acces(fid, "Cas", par="cas")
        b = ferme.creer_bassin(fid, {"nom": "Bassin cas", "mise_en_eau": debut.isoformat(),
                                     "duree_j": 30, "n_poissons": 2000, "volume_m3": 50,
                                     "probiotique_j": 7}, par="cas")
        ferme.demander_plan(b, par="cas", precision="Rapide")
        jobs.executer(int(ferme.plan_reference(b)["calcul_id"]))
        mesures = {
            3: {"temp": 29.0, "o2": 2.6, "ph": 8.7, "tan": 1.8, "no2": 0.4},
            7: {"temp": 28.0, "o2": 5.5, "ph": 7.3, "imhoff": 30.0, "tss": 410.0},
            10: {"imhoff": 12.0, "tss": 380.0, "o2": 5.0},
            14: {"tss": 900.0, "alk": 40.0},
            5: {"morts": 11.0, "temp": 21.0, "ph": 6.1, "tss": 640.0},   # tss : sous 1,2 × la cible
            20: {"morts": 10.0, "temp": 33.5, "no3": 320.0, "tss": 670.0},
        }
        for j, v in mesures.items():
            terrain.enregistrer(b, debut + timedelta(days=j), v, par="cas")
        client = TestClient(api.app)
        h = {"Authorization": f"Bearer {code}"}
        plan = client.get(f"/api/bassins/{b}/plan", headers=h).json()
        reel = client.get(f"/api/bassins/{b}/comparaison", headers=h).json()["reel"]
        journees = []
        for j in JOURS:
            d = client.get(f"/api/bassins/{b}/jour/{j}", headers=h).json()
            d.pop("messages", None)
            journees.append(d)
    floc = {k: reel.get(k, []) for k in ("imhoff", "tss")}
    SORTIE.write_text(json.dumps({"source": "app-mobile/outils/cas_journee.py", "plan": plan,
                                  "floc": floc, "journees": journees},
                                 ensure_ascii=False, indent=1) + "\n")
    print(f"{len(journees)} journées → {SORTIE.relative_to(RACINE)} "
          f"({SORTIE.stat().st_size // 1024} ko)")


if __name__ == "__main__":
    main()
