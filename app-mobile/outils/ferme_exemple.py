"""Ferme d'exemple pour le banc de captures web (tâche A09).

Usage : python outils/ferme_exemple.py <dossier>  (depuis app-mobile/, avec la racine du dépôt
dans PYTHONPATH). Crée <dossier>/demo.db, écrit le code d'accès dans <dossier>/code.txt et
demande le plan des deux bassins (calculé ensuite par le serveur lancé avec
BFTSIM_TRAVAILLEUR_API=1). Les données sont fictives.
"""
from __future__ import annotations

import os
import sys
from datetime import date, timedelta
from pathlib import Path

dossier = Path(sys.argv[1]).resolve()
dossier.mkdir(parents=True, exist_ok=True)
db = dossier / "demo.db"
if db.exists():
    db.unlink()
os.environ["BFTSIM_DB"] = str(db)
os.environ["BFTSIM_SCENARIOS"] = str(dossier / "scenarios")

from bftsim3 import ferme, terrain  # noqa: E402  (après BFTSIM_DB)

aujourd_hui = date.today()
fid = ferme.creer_ferme("Ferme d'essai", par="banc", path=db)
code = ferme.creer_acces(fid, "Éleveur d'essai", par="banc", path=db)
bassins = []
for nom, il_y_a in (("Bassin 1", 0), ("Bassin Nord", 27)):
    entree = {**{c["cle"]: c.get("defaut") for c in ferme.schema_fiche(fid)},
              "nom": nom, "mise_en_eau": (aujourd_hui - timedelta(days=il_y_a)).isoformat()}
    bassins.append(ferme.creer_bassin(fid, entree, par="banc", path=db))

# Quelques jours de mesures sur le bassin Nord, dont une alerte (oxygène bas aujourd'hui).
nord = bassins[1]
for k in range(6, 0, -1):
    terrain.enregistrer(nord, aujourd_hui - timedelta(days=k),
                        {"temp": 28.2, "o2": 5.6 - 0.1 * k, "ph": 7.4, "tan": 0.6, "no2": 0.3,
                         # Floc bien établi il y a 6 jours (K10 : sa chute se voit à la mesure suivante).
                         **({"imhoff": 32.0, "tss": 420.0} if k == 6 else {})},
                        par="banc", path=db)
terrain.enregistrer(nord, aujourd_hui, {"temp": 28.6, "o2": 2.7, "ph": 7.2, "tan": 0.9},
                    par="banc", remarque="Eau un peu trouble ce matin.", path=db)

for b in bassins:
    ferme.demander_plan(b, par="banc", path=db)
(dossier / "code.txt").write_text(code)
print(f"ferme {fid}, bassins {bassins}, code dans {dossier / 'code.txt'}")
