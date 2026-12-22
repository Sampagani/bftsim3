"""Écrit le schéma OpenAPI de l'API mobile sans lancer de serveur.

    python -m bftsim3.exporter_openapi [chemin]      # défaut : app-mobile/openapi.json

L'app Expo en génère ses types : ``npm run types`` (dans ``app-mobile``).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

DEFAUT = Path(__file__).resolve().parent.parent / "app-mobile" / "openapi.json"


def exporter(chemin: Path = DEFAUT) -> Path:
    from bftsim3.api import app

    chemin.write_text(json.dumps(app.openapi(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                      encoding="utf-8")
    return chemin


if __name__ == "__main__":
    print(exporter(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAUT))
