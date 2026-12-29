"""Étape 8 de l'app : plan versionné, tâches structurées, journée de la ferme, journal par lots,
seuils des mesures, plan seulement s'il a changé, bilan du soir (R01–R09)."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from bftsim3 import ferme, jobs, journal_mobile, suivi, terrain


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "f.db"))
    monkeypatch.delenv("BFTSIM_ADMINS", raising=False)
    monkeypatch.setattr(ferme, "params_depuis_fiche",
                        lambda f, precision="Standard", _o=ferme.params_depuis_fiche: _o(f, "Rapide"))
    return tmp_path


def _client():
    from fastapi.testclient import TestClient

    from bftsim3 import api
    return TestClient(api.app)


def _ferme(cl, nom, bassin="B1", recul=3, calculer=True):
    code = ferme.creer_acces(ferme.creer_ferme(nom), "Ali")
    h = {"Authorization": "Bearer " + code}
    fiche = {"nom": bassin, "mise_en_eau": (date.today() - timedelta(days=recul)).isoformat(),
             "duree_j": 30, "n_poissons": 2000, "volume_m3": 50}
    r = cl.post("/api/bassins", json=fiche, headers=h)
    assert r.status_code == 201, r.text
    b = r.json()["bassin"]
    if calculer:
        jobs.executer(int(ferme.plan_reference(b)["calcul_id"]))
    return h, b


# --------------------------------------------------------------------------- R01, R02, R08
def test_version_et_taches_du_plan(db):
    cl = _client()
    h, b = _ferme(cl, "Ferme A")
    p = cl.get(f"/api/bassins/{b}/plan", headers=h).json()
    assert p["plan"]["version"] == 1 and p["plan"]["statut"] == "pret"
    assert cl.get(f"/api/bassins/{b}", headers=h).json()["plan"]["version"] == 1
    taches = p["contenu"]["taches"]
    assert len(taches) == len(p["contenu"]["consignes"]) == 30
    j0 = {t["id"]: t for t in taches[0]}
    assert {"mesures-matin", "pesee", "releve-soir"} <= j0.keys()
    repas = [t for t in taches[0] if t["type"] == "repas"]
    c0 = p["contenu"]["consignes"][0]
    assert [t["id"] for t in repas] == [f"repas-{h_}" for h_ in c0["heures_repas"]]
    assert all(t["quantite"] == c0["aliment_par_repas_kg"] and t["unite"] == "kg" for t in repas)
    assert all(t["pourquoi"] and t["moment"] in ("matin", "midi", "soir") for t in taches[0])
    # même tâche, même id : la liste est stable d'une lecture à l'autre
    assert cl.get(f"/api/bassins/{b}/plan", headers=h).json()["contenu"]["taches"] == taches
    # les apports du plan deviennent des tâches avec leur quantité
    for j, c in enumerate(p["contenu"]["consignes"]):
        if c.get("carbone_kg"):
            t = {x["id"]: x for x in taches[j]}["apport-carbone_kg"]
            assert t["quantite"] == pytest.approx(c["carbone_kg"]) and t["cles"] == ["carbone"]
            break
    # la journée porte les tâches du jour et la version
    jr = cl.get(f"/api/bassins/{b}/jour/0", headers=h).json()
    assert jr["taches"] == taches[0] and jr["plan"]["version"] == 1
    assert cl.get(f"/api/bassins/{b}/jour/40", headers=h).json()["taches"] == []

    # R08 : 304 si le téléphone a déjà ce plan prêt, le plan sinon
    r = cl.get(f"/api/bassins/{b}/plan?depuis_version=1", headers=h)
    assert r.status_code == 304 and r.content == b""
    assert cl.get(f"/api/bassins/{b}/plan?depuis_version=0", headers=h).json()["plan"]["version"] == 1


def test_version_augmente_a_chaque_nouveau_plan(db):
    cl = _client()
    h, b = _ferme(cl, "Ferme A", calculer=False)
    with ferme._Db() as con:                                   # le premier calcul échoue
        con.execute("UPDATE plans SET statut = 'echec', message = 'essai' WHERE bassin = ?", (b,))
    assert cl.get(f"/api/bassins/{b}/plan?depuis_version=1", headers=h).status_code == 200
    r = cl.post(f"/api/bassins/{b}/plan", headers=h)
    assert r.status_code == 202 and r.json()["plan"]["version"] == 2
    jobs.executer(int(ferme.plan_reference(b)["calcul_id"]))
    assert cl.get(f"/api/bassins/{b}/plan?depuis_version=1", headers=h).status_code == 200
    assert cl.get(f"/api/bassins/{b}/plan?depuis_version=2", headers=h).status_code == 304


def test_taches_sans_plan_et_probiotique():
    t = ferme.taches(0, None, 7)
    assert [x["id"] for x in t] == ["mesures-matin", "pesee", "apport-probiotique", "releve-soir"]
    assert "Tous les 7 jours" in t[2]["pourquoi"]
    t = ferme.taches(1, {"aliment_kg": 6, "heures_repas": ["08:00", "12:30", "17:00"],
                         "aliment_par_repas_kg": 2, "sel_kg": 1.5}, 7)
    ids = {x["id"]: x for x in t}
    assert [ids[f"repas-{h}"]["moment"] for h in ("08:00", "12:30", "17:00")] == ["matin", "midi", "soir"]
    assert ids["apport-sel_kg"]["quantite"] == 1.5 and "pesee" not in ids
    assert "apport-probiotique" not in ids


# --------------------------------------------------------------------------- R03
def test_journee_de_la_ferme(db):
    cl = _client()
    assert cl.get("/api/journee").status_code == 401
    h, b = _ferme(cl, "Ferme A")
    cl.post("/api/bassins", json={"nom": "B2", "mise_en_eau": date.today().isoformat(),
                                  "duree_j": 30, "n_poissons": 1000, "volume_m3": 20}, headers=h)
    _, autre = _ferme(cl, "Ferme B", calculer=False)
    suivi.envoyer(b, "Vérifiez l'aérateur", par="conseiller")
    r = cl.get("/api/journee", headers=h)
    assert r.status_code == 200
    d = r.json()
    assert d["date"] == date.today().isoformat()
    noms = {x["nom"]: x for x in d["bassins"]}
    assert set(noms) == {"B1", "B2"} and autre not in {x["bassin"] for x in d["bassins"]}
    assert noms["B1"]["journee"]["j"] == 3 and noms["B2"]["journee"]["j"] == 0
    assert noms["B1"]["journee"]["taches"] and noms["B1"]["journee"]["messages"]


# --------------------------------------------------------------------------- R04–R06, R09
def test_journal_acces(db):
    cl = _client()
    lot = {"entrees": [{"uuid": "u1", "type": "mesure", "bassin": "x", "jour": 0,
                        "corps": {"valeurs": {"o2": 5}}}]}
    assert cl.post("/api/journal", json=lot).status_code == 401
    h, b = _ferme(cl, "Ferme A", calculer=False)
    h2, b2 = _ferme(cl, "Ferme B", calculer=False)
    lot["entrees"][0]["bassin"] = b2                           # bassin d'une autre ferme
    r = cl.post("/api/journal", json=lot, headers=h).json()
    assert r == {"acceptees": [], "doublons": 0,
                 "refusees": [{"uuid": "u1", "motif": "bassin inconnu"}]}
    assert terrain.tableau(b2).empty


def test_journal_nominal_idempotent_et_refus(db):
    cl = _client()
    h, b = _ferme(cl, "Ferme A", calculer=False)
    mid = suivi.envoyer(b, "Purgez le décanteur", par="conseiller")
    lot = {"entrees": [
        {"uuid": "m1", "type": "mesure", "bassin": b, "jour": 3,
         "corps": {"valeurs": {"o2": 4.2, "temp": 27}, "remarque": "eau claire"}},
        {"uuid": "t1", "type": "tache", "bassin": b, "jour": 3,
         "corps": {"tache": "repas-08:00", "etat": "fait"}},
        {"uuid": "b1", "type": "bilan", "bassin": b, "jour": 3,
         "corps": {"morts": 4, "observations": "poissons calmes"}},
        {"uuid": "g1", "type": "message", "bassin": b,
         "corps": {"message": mid, "statut": "fait", "reponse": "purgé"}},
        # refus, chacun avec son motif
        {"uuid": "x1", "type": "mesure", "bassin": b, "jour": 3, "corps": {"valeurs": {"o2": 99}}},
        {"uuid": "x2", "type": "mesure", "bassin": "inconnu", "jour": 3,
         "corps": {"valeurs": {"o2": 5}}},
        {"uuid": "x3", "type": "mesure", "bassin": b, "jour": 90, "corps": {"valeurs": {"o2": 5}}},
        {"uuid": "x4", "type": "tache", "bassin": b, "jour": 3, "corps": {"tache": "pesee",
                                                                          "etat": "oublie"}},
        {"uuid": "x5", "type": "photo", "bassin": b, "jour": 3, "corps": {}},
        {"uuid": "x6", "type": "bilan", "bassin": b, "jour": 3, "corps": {}},
        {"uuid": "x7", "type": "mesure", "bassin": b, "corps": {"valeurs": {"o2": 5}}},
    ]}
    r = cl.post("/api/journal", json=lot, headers=h)
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["acceptees"] == ["m1", "t1", "b1", "g1"] and d["doublons"] == 0
    motifs = {x["uuid"]: x["motif"] for x in d["refusees"]}
    assert set(motifs) == {"x1", "x2", "x3", "x4", "x5", "x6", "x7"}
    assert "hors de la plage possible" in motifs["x1"]
    assert motifs["x2"] == "bassin inconnu"
    assert "hors du cycle" in motifs["x3"]
    assert "état" in motifs["x4"] and "type inconnu" in motifs["x5"]
    assert "bilan vide" in motifs["x6"] and "jour du cycle" in motifs["x7"]

    # enregistrés là où le tableau de bord les lit (R09 : morts et observations du bilan)
    ligne = terrain.tableau(b).iloc[0]
    assert ligne["o2"] == 4.2 and ligne["morts"] == 4
    assert ligne["remarque"] == "eau claire · Bilan du soir : poissons calmes"
    assert suivi.messages(b)[0]["statut"] == "fait" and suivi.messages(b)[0]["reponse"] == "purgé"
    assert [e["corps"]["tache"] for e in journal_mobile.entrees(b, type_="tache")] == ["repas-08:00"]

    # R05 : même lot renvoyé = rien de nouveau, doublons comptés et acquittés
    r2 = cl.post("/api/journal", json=lot, headers=h).json()
    assert r2["acceptees"] == ["m1", "t1", "b1", "g1"] and r2["doublons"] == 4
    assert len(r2["refusees"]) == 7
    assert len(journal_mobile.entrees(b)) == 4
    assert terrain.tableau(b).iloc[0]["remarque"] == "eau claire · Bilan du soir : poissons calmes"
    # même uuid deux fois dans un lot : une seule fois enregistré
    e = {"uuid": "d1", "type": "bilan", "bassin": b, "jour": 2, "corps": {"morts": 1}}
    r3 = cl.post("/api/journal", json={"entrees": [e, e]}, headers=h).json()
    assert r3 == {"acceptees": ["d1", "d1"], "doublons": 1, "refusees": []}
    assert len(journal_mobile.entrees(b, type_="bilan")) == 2


def test_journal_lot_trop_gros(db):
    cl = _client()
    h, b = _ferme(cl, "Ferme A", calculer=False)
    e = [{"uuid": f"u{i}", "type": "tache", "bassin": b, "jour": 0,
          "corps": {"tache": "pesee", "etat": "fait"}} for i in range(journal_mobile.LOT_MAX + 1)]
    assert cl.post("/api/journal", json={"entrees": e}, headers=h).status_code == 422


# --------------------------------------------------------------------------- R07
def test_mesures_avec_seuils_et_source(db):
    cl = _client()
    assert cl.get("/api/mesures").status_code == 401
    h, _ = _ferme(cl, "Ferme A", calculer=False)
    m = {x["cle"]: x for x in cl.get("/api/mesures", headers=h).json()}
    assert m["o2"]["seuil"] == {"bas": 3.0, "haut": None, "texte": "hypoxie (seuil du pilote)",
                                "source": terrain.SOURCES_REPERES["o2"]}
    assert m["ph"]["seuil"]["bas"] == 6.5 and m["ph"]["seuil"]["haut"] == 8.5
    assert m["imhoff"]["seuil"]["source"] == "terrain (seuil prudent)"
    assert m["temp"]["seuil"]["bas"] == 23.0 and m["no3"]["seuil"]["haut"] == 300.0
    assert "seuil" not in m["tan"]                              # pas de repère : pas de clé
    assert set(terrain.SOURCES_REPERES) == set(terrain.REPERES) | set(terrain.PLAGES)


# --------------------------------------------------------------------------- étape 9 (J02, J08)
def test_historique_du_bassin_et_defait(db):
    cl = _client()
    h, b = _ferme(cl, "Ferme H", calculer=False)
    h2, b2 = _ferme(cl, "Ferme I", calculer=False)
    lot = {"entrees": [
        {"uuid": "t1", "type": "tache", "bassin": b, "jour": 2,
         "corps": {"tache": "repas-08:00", "etat": "fait", "quantite": 1.5, "unite": "kg", "par": "Karim"}},
        {"uuid": "t2", "type": "tache", "bassin": b, "jour": 2,
         "corps": {"tache": "repas-08:00", "etat": "defait"}},
        {"uuid": "b1", "type": "bilan", "bassin": b, "jour": 3,
         "corps": {"morts": 1, "observations": "Eau : marron."}},
    ]}
    r = cl.post("/api/journal", json=lot, headers=h).json()
    assert r["acceptees"] == ["t1", "t2", "b1"] and not r["refusees"]
    tout = cl.get(f"/api/bassins/{b}/journal", headers=h).json()
    assert [e["uuid"] for e in tout] == ["b1", "t2", "t1"]  # les plus récentes d'abord
    assert tout[2]["corps"]["par"] == "Karim" and tout[2]["par"].startswith("ferme")
    assert [e["uuid"] for e in cl.get(f"/api/bassins/{b}/journal?type=tache", headers=h).json()] == ["t2", "t1"]
    assert [e["uuid"] for e in cl.get(f"/api/bassins/{b}/journal?jour=3", headers=h).json()] == ["b1"]
    assert cl.get(f"/api/bassins/{b}/journal?type=autre", headers=h).status_code == 422
    # une autre ferme ne lit pas cet historique
    assert cl.get(f"/api/bassins/{b}/journal", headers=h2).status_code in (403, 404)
    assert cl.get(f"/api/bassins/{b2}/journal", headers=h2).json() == []


# --------------------------------------------------------------------------- R12
def test_archiver_garde_les_donnees(db):
    cl = _client()
    h, b = _ferme(cl, "Ferme R12", bassin="Nord", calculer=False)
    assert [x["bassin"] for x in cl.get("/api/bassins", headers=h).json()] == [b]
    r = cl.delete(f"/api/bassins/{b}", headers=h)
    assert r.status_code == 200 and r.json()["archive_le"] and "archivé" in r.json()["nom"]
    assert cl.get("/api/bassins", headers=h).json() == []
    assert cl.get("/api/journee", headers=h).json()["bassins"] == []
    # données gardées : lecture directe et liste des archives
    assert cl.get(f"/api/bassins/{b}", headers=h).status_code == 200
    assert [x["bassin"] for x in cl.get("/api/bassins?archives=true", headers=h).json()] == [b]
    # le nom est libre pour le cycle suivant ; archiver deux fois ne change rien
    fiche = {"nom": "Nord", "mise_en_eau": date.today().isoformat(), "duree_j": 30,
             "n_poissons": 2000, "volume_m3": 50}
    assert cl.post("/api/bassins", json=fiche, headers=h).status_code == 201
    assert cl.delete(f"/api/bassins/{b}", headers=h).json()["nom"] == r.json()["nom"]
    # une autre ferme ne peut pas archiver ce bassin
    h2, _ = _ferme(cl, "Ferme R12 bis", calculer=False)
    assert cl.delete(f"/api/bassins/{b}", headers=h2).status_code == 404


# --------------------------------------------------------------------------- R11
def test_o2_horaire(db):
    cl = _client()
    h, b = _ferme(cl, "Ferme R11")
    c = cl.get(f"/api/bassins/{b}/plan", headers=h).json()["contenu"]
    o2 = c["o2_horaire"]
    assert len(o2) == c["duree_d"] and all(len(jour) == 24 for jour in o2)
    # Heure civile : le calcul commence à 6 h, rien n'est prévu avant le premier jour.
    assert o2[0][:6] == [None] * 6
    plat = [v for jour in o2 for v in jour][6:]
    assert all(v is not None and 0 < v < 20 for v in plat)
    # Une journée civile chevauche deux jours du calcul (6 h à 6 h), même série du modèle.
    assert min(o2[5]) >= min(c["series"]["o2"][4:6]) - 0.05
    jr = cl.get(f"/api/bassins/{b}/jour/2", headers=h).json()
    assert jr["o2_horaire"] == o2[2]


# --------------------------------------------------------------------------- R10
def test_seuil_du_recalage(db):
    from bftsim3 import calage
    s = calage.SEUILS_RECALAGE
    assert calage.proposition(None)["pret"] is False

    def donnees(pesees, azote, jours, aliment, duree=30):
        obs = [{"t_d": 0.0, "w_mean_g": 5.0}]
        obs += [{"t_d": float(i + 1), "w_mean_g": 10.0 + i} for i in range(pesees)]
        obs += [{"t_d": float(i + 1), "tan": 0.5} for i in range(azote)]
        obs.append({"t_d": float(jours), "no3": 1.0})
        return {"observations": obs, "duree_d": duree, "jours_aliment": aliment}

    juste = donnees(s["pesees"], s["azote"], s["jours"], 21)
    assert calage.proposition(juste)["pret"] is True
    for moins in (donnees(s["pesees"] - 1, s["azote"], s["jours"], 21),
                  donnees(s["pesees"], s["azote"] - 1, s["jours"], 21),
                  donnees(s["pesees"], s["azote"], s["jours"] - 1, 21),
                  donnees(s["pesees"], s["azote"], s["jours"], 20)):
        p = calage.proposition(moins)
        assert p["pret"] is False and "sur" in p["texte"]

    # par l'API : pas assez de mesures → proposition non prête, demande refusée (422)
    cl = _client()
    h, b = _ferme(cl, "Ferme R10", recul=40, calculer=False)
    r = cl.get(f"/api/bassins/{b}/recalage", headers=h).json()
    assert r["pret"] is False and r["demande_le"] is None and len(r["criteres"]) == 4
    assert cl.post(f"/api/bassins/{b}/recalage", headers=h).status_code == 422
    # assez de mesures : la demande est gardée une seule fois, visible pour l'administrateur
    debut = date.today() - timedelta(days=40)
    for j in range(31):
        v = {"aliment": 2.0, "temp": 28.0}
        if j % 3 == 0:
            v["tan"] = 0.4
        if j in (7, 14, 21, 28):
            v["poids_moyen"] = 10.0 + j
        terrain.enregistrer(b, debut + timedelta(days=j), v, par="t")
    assert cl.get(f"/api/bassins/{b}/recalage", headers=h).json()["pret"] is True
    d1 = cl.post(f"/api/bassins/{b}/recalage", headers=h).json()
    d2 = cl.post(f"/api/bassins/{b}/recalage", headers=h).json()
    assert d1["demande_le"] and d1["demande_le"] == d2["demande_le"]
    assert [d["bassin"] for d in ferme.demandes_recalage()] == [b]


# --------------------------------------------------------------------------- point 83
def test_une_vieille_saisie_hors_ligne_n_ecrase_pas_la_recente(db):
    """Deux téléphones, même bassin, même jour : la saisie notée en dernier gagne, quel que soit
    l'ordre d'arrivée ; les observations des deux bilans restent."""
    cl = _client()
    h, b = _ferme(cl, "Ferme V", calculer=False)

    def bilan(uid, morts, obs, age):
        r = cl.post("/api/journal", headers=h, json={"entrees": [
            {"uuid": uid, "type": "bilan", "bassin": b, "jour": 2, "age_s": age,
             "corps": {"morts": morts, "observations": obs}}]}).json()
        assert r["acceptees"] == [uid]

    def saisi():
        return cl.get(f"/api/bassins/{b}/jour/2", headers=h).json()["saisi"]
    bilan("recent", 5, "calmes", 60)
    bilan("vieux", 2, "nerveux", 7200)                     # noté 2 h avant, arrivé après
    assert saisi()["morts"] == 5
    bilan("nouveau", 7, "calmes le soir", 0)
    assert saisi()["morts"] == 7
    remarque = terrain.tableau(b)["remarque"].iloc[0]
    assert all(x in remarque for x in ("nerveux", "calmes", "calmes le soir"))

    def mesure(o2, age):
        r = cl.put(f"/api/bassins/{b}/jour/2", headers=h,
                   json={"valeurs": {"o2": o2}, "remarque": "", "age_s": age})
        assert r.status_code == 200
        return r.json()
    assert mesure(5.5, 30)["enregistrees"] == 1
    r = mesure(4.0, 3600)
    assert r["enregistrees"] == 0 and r["saisi"]["o2"] == 5.5
    assert mesure(6.0, None)["saisi"]["o2"] == 6.0         # ancienne app, sans age_s : comme avant
