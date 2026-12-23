"""Les cas d'alerte partagés avec l'app (K01, K03, K10) sont à jour avec le serveur."""
import importlib.util
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("cas_alertes", RACINE / "app-mobile" / "outils" / "cas_alertes.py")
cas_alertes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cas_alertes)


def test_cas_a_jour():
    cas, secours = cas_alertes.construire()
    assert json.loads(cas_alertes.CAS.read_text(encoding="utf-8")) == json.loads(json.dumps(cas)), \
        "relancer : python app-mobile/outils/cas_alertes.py"
    lu = json.loads(cas_alertes.SECOURS.read_text(encoding="utf-8"))
    assert lu["reperes"] == json.loads(json.dumps(secours["reperes"])), "copie de secours des seuils périmée"


def test_assez_de_cas():
    cas, _ = cas_alertes.construire()
    assert len(cas["journees"]) >= 30
    assert sum(1 for j in cas["journees"] if j["alertes"]) >= 15
    assert any(c["texte"] for c in cas["chute_floc"]) and any(not c["texte"] for c in cas["chute_floc"])
