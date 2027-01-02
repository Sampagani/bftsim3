"""Connexion Google (Supabase) : vérification du jeton simulée, liaison par Gmail ou par code."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from bftsim3 import api, comptes, ferme

JETON = "eyJhbGciOiJFUzI1NiJ9." + "a" * 40 + ".signature"
AUTRE = "eyJhbGciOiJFUzI1NiJ9." + "b" * 40 + ".signature"


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "t.db"))
    monkeypatch.setenv("SUPABASE_URL", "https://exemple.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_test")
    monkeypatch.delenv("SUPABASE_SECRET_KEY", raising=False)
    personnes = {JETON: {"id": "u-1", "email": "a@exemple.fr", "nom": "Amina"},
                 AUTRE: {"id": "u-2", "email": "b@exemple.fr", "nom": "Brahim"}}
    monkeypatch.setattr(comptes, "utilisateur", lambda j: personnes.get(j))
    f1 = ferme.creer_ferme("Ferme A")
    f2 = ferme.creer_ferme("Ferme B")
    return TestClient(api.app), ferme.creer_acces(f1, "Amina"), ferme.creer_acces(f2, "Brahim")


def _h(j):
    return {"Authorization": f"Bearer {j}"}


def test_compte_non_relie_puis_relie(client):
    c, code_a, _ = client
    r = c.get("/api/moi", headers=_h(JETON))
    assert r.status_code == 403 and r.json()["detail"] == api.COMPTE_NON_RELIE
    r = c.post("/api/lier", json={"code": code_a}, headers=_h(JETON))
    assert r.status_code == 200 and r.json()["ferme"] == "Ferme A"
    assert c.get("/api/moi", headers=_h(JETON)).json()["ferme"] == "Ferme A"
    assert c.get("/api/bassins", headers=_h(JETON)).status_code == 200


def test_cloisonnement_et_refus(client):
    c, code_a, code_b = client
    c.post("/api/lier", json={"code": code_a}, headers=_h(JETON))
    c.post("/api/lier", json={"code": code_b}, headers=_h(AUTRE))
    assert c.get("/api/moi", headers=_h(AUTRE)).json()["ferme"] == "Ferme B"
    # Jeton inconnu de Supabase : 401 ; mauvais code : 422 ; lier sans jeton Google : 401.
    inconnu = "eyJhbGciOiJFUzI1NiJ9." + "c" * 40 + ".x"
    assert c.get("/api/moi", headers=_h(inconnu)).status_code == 401
    assert c.post("/api/lier", json={"code": "FAUX-CODE"}, headers=_h(JETON)).status_code == 422
    assert c.post("/api/lier", json={"code": code_a}, headers=_h(code_a)).status_code == 401
    # Les codes marchent toujours.
    assert c.get("/api/moi", headers=_h(code_a)).json()["ferme"] == "Ferme A"


def test_couper_un_compte(client):
    c, code_a, _ = client
    c.post("/api/lier", json={"code": code_a}, headers=_h(JETON))
    assert comptes.delier("u-1")
    assert c.get("/api/moi", headers=_h(JETON)).status_code == 403
    assert [x["actif"] for x in comptes.comptes()] == [0]


def test_delier_depuis_l_app(client):
    c, code_a, _ = client
    c.post("/api/lier", json={"code": code_a}, headers=_h(JETON))
    r = c.delete("/api/lier", headers=_h(JETON))
    assert r.status_code == 200 and r.json() == {"delie": True}
    assert c.get("/api/moi", headers=_h(JETON)).status_code == 403
    assert c.delete("/api/lier", headers=_h(AUTRE)).json() == {"delie": False}
    assert c.delete("/api/lier", headers=_h(code_a)).status_code == 401   # un code n'est pas un compte


def test_sans_supabase_le_jeton_est_refuse(tmp_path, monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    assert comptes.actif() is False
    assert comptes.utilisateur(JETON) is None


# ------------------------------------------------------------ Gmail enregistré par l'administrateur
@pytest.fixture()
def gmail(client, monkeypatch):
    u = {"id": "u-9", "email": "nomferme@gmail.com", "nom": "Compte Google",
         "email_google": "nomferme@gmail.com"}
    monkeypatch.setattr(comptes, "utilisateur", lambda j: dict(u) if j == JETON else None)
    f = {x["nom"]: x["id"] for x in ferme.fermes()}
    return client[0], u, f["Ferme A"], f["Ferme B"]


def test_gmail_enregistre_est_reconnu_sans_code(gmail):
    c, _, fa, _ = gmail
    assert c.get("/api/moi", headers=_h(JETON)).status_code == 403
    comptes.enregistrer_gmail(fa, " Nom.Ferme@Gmail.com ", "Amina")       # points et majuscules
    assert comptes.gmails()[0]["etat"] == "pas encore connecté"
    r = c.get("/api/moi", headers=_h(JETON))
    assert r.status_code == 200 and r.json() == {"ferme": "Ferme A", "ferme_id": fa, "nom": "Amina"}
    assert comptes.gmails()[0]["etat"] == "relié"


def test_gmail_non_verifie_par_google_est_refuse(gmail):
    c, u, fa, _ = gmail
    comptes.enregistrer_gmail(fa, u["email"])
    u["email_google"] = ""               # compte créé par mot de passe avec la même adresse
    assert c.get("/api/moi", headers=_h(JETON)).status_code == 403


def test_gmail_retire_puis_rendu(gmail):
    c, u, fa, fb = gmail
    comptes.enregistrer_gmail(fa, u["email"])
    assert c.get("/api/moi", headers=_h(JETON)).status_code == 200
    with pytest.raises(ValueError, match="Ferme A"):
        comptes.enregistrer_gmail(fb, u["email"])
    assert comptes.retirer_gmail(u["email"]) and not comptes.retirer_gmail(u["email"])
    assert c.get("/api/moi", headers=_h(JETON)).status_code == 403
    comptes.enregistrer_gmail(fb, u["email"])
    assert c.get("/api/moi", headers=_h(JETON)).json()["ferme"] == "Ferme B"


def test_compte_coupe_n_est_pas_relie_tout_seul(gmail):
    c, u, fa, _ = gmail
    comptes.enregistrer_gmail(fa, u["email"])
    c.get("/api/moi", headers=_h(JETON))
    comptes.delier("u-9")
    assert c.get("/api/moi", headers=_h(JETON)).status_code == 403
    assert comptes.gmails()[0]["etat"] == "coupé"
    comptes.enregistrer_gmail(fa, u["email"])                     # l'administrateur rend l'accès
    assert c.get("/api/moi", headers=_h(JETON)).status_code == 200


@pytest.mark.parametrize("adresse", ["", "amina", "amina@", "@gmail.com", "+x@gmail.com", "a b@gmail.com"])
def test_gmail_mal_ecrit(gmail, adresse):
    with pytest.raises(ValueError, match="mal écrite"):
        comptes.enregistrer_gmail(gmail[2], adresse)


def test_copie_supabase_reessayee(gmail, monkeypatch):
    c, u, fa, _ = gmail
    appels = []

    def copie(*a):
        appels.append(a)
        if len(appels) == 1:
            raise OSError("réseau")
        return True
    monkeypatch.setattr(comptes, "recopier_dans_supabase", copie)
    comptes.enregistrer_gmail(fa, u["email"])
    for _ in range(3):
        assert c.get("/api/moi", headers=_h(JETON)).status_code == 200
    assert appels == [("u-9", fa, "Ferme A")] * 2                 # échec, réussite, puis plus rien
