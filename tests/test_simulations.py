"""Étape 13 de l'app : simulations, comparaison, essais, stratégie et références (X08–X18).

Preuves : une simulation lancée depuis l'API est calculée par la file, avec sa traçabilité dans
le JSON et dans le CSV ; les écarts sont ceux de ``comparaison`` ; l'analyse d'un essai donne la
même chose que le test de Welch de scipy ; seuls les comptes chercheur calculent."""

from __future__ import annotations

import csv
import io
import math
from datetime import date, timedelta

import pytest

from bftsim3 import comparaison as cmp
from bftsim3 import comptes, ferme, jobs, recherche, simulations

PROJET = "6f1c2b9e-0d4a-4c1e-9a77-3b2f5d8e1a10"
JWT = "a" * 20 + "." + "b" * 20 + "." + "c" * 20


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "f.db"))
    for v in ("SUPABASE_URL", "SUPABASE_PUBLISHABLE_KEY"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("BFTSIM_RECHERCHE_ESSAI", "1")
    return tmp_path


def _client():
    from fastapi.testclient import TestClient

    from bftsim3 import api
    return TestClient(api.app)


_N = iter(range(1000))


def _code():
    nom = f"Ferme essai {next(_N)}"
    return {"Authorization": "Bearer " + ferme.creer_acces(ferme.creer_ferme(nom), "Nadia")}


def _calculer(sid):
    """Fait le travail du travailleur : réserve le calcul puis l'exécute ici."""
    jobs._maj(sid, None, statut="en_cours")
    jobs.executer(sid)


# --------------------------------------------------------------------------- fonctions pures
def test_analyse_egale_welch_de_scipy():
    from scipy import stats
    t, x = [3.1, 3.4, 2.9, 3.6], [3.9, 4.4, 4.1]
    a = simulations.analyse(t, x)
    ref = stats.ttest_ind(x, t, equal_var=False)
    assert a["p"] == pytest.approx(float(ref.pvalue))
    assert a["difference"] == pytest.approx(sum(x) / 3 - sum(t) / 4)
    lo, hi = a["ic95"]
    assert lo < a["difference"] < hi
    assert (lo + hi) / 2 == pytest.approx(a["difference"])
    assert a["temoin"]["n"] == 4 and a["traite"]["ecart_type"] == pytest.approx(0.2516611, rel=1e-6)


def test_analyse_sans_intervalle_avec_un_bassin_par_groupe():
    a = simulations.analyse([10.0], [12.0])
    assert a["difference"] == 2.0 and a["difference_pct"] == 20.0
    assert a["ic95"] is None and a["p"] is None
    assert simulations.analyse([], [1.0])["difference"] is None


def test_moyennes_bassins_sur_la_fenetre():
    d = {"fermes": [{"alias": "F-1", "bassins": [
        {"alias": "F-1/B1", "jours": [{"j": 1, "mesures": {"o2": 4.0}}, {"j": 5, "mesures": {"o2": 6.0}},
                                      {"j": 9, "mesures": {"o2": 100.0}}]},
        {"alias": "F-1/B2", "jours": [{"j": 2, "mesures": {"temp": 27}}]}]}]}
    m = simulations.moyennes_bassins(d, "o2", ["F-1/B1", "F-1/B2", "F-9/B1"], 0, 6)
    assert m == {"F-1/B1": 5.0, "F-1/B2": None, "F-9/B1": None}


def test_comparer_reprend_les_ecarts_de_comparaison():
    ia = {k: float(i + 1) for i, (k, *_) in enumerate(cmp.INDICATEURS)}
    ib = {k: v * 1.1 for k, v in ia.items()}
    ib["survie"] = None
    a = {"id": 1, "titre": "A", "resultat": {"indicateurs": ia, "monnaie": "DZD"}}
    b = {"id": 2, "titre": "B", "resultat": {"indicateurs": ib, "monnaie": "DZD"}}
    c = simulations.comparer(a, b)
    df = cmp.tableau_indicateurs([("a", ia), ("b", {k: (math.nan if v is None else v) for k, v in ib.items()})],
                                 "DZD")
    for ligne, (_, r) in zip(c["lignes"], df.iterrows(), strict=True):
        attendu = r["écart b (%)"]
        if math.isfinite(attendu):
            assert ligne["ecart_pct"] == pytest.approx(attendu)
        else:
            assert ligne["ecart_pct"] is None
    marge = next(x for x in c["lignes"] if x["cle"] == "marge")
    assert marge["meilleur"] == "b" and marge["unite"] == "DZD"
    assert next(x for x in c["lignes"] if x["cle"] == "fcr")["meilleur"] == "a"


def test_comparer_sans_gagnant_monetaire_si_monnaies_differentes():
    ia = {k: 1.0 for k, *_ in cmp.INDICATEURS}
    ib = {k: 2.0 for k, *_ in cmp.INDICATEURS}
    c = simulations.comparer({"id": 1, "titre": "A", "resultat": {"indicateurs": ia, "monnaie": "DZD"}},
                             {"id": 2, "titre": "B", "resultat": {"indicateurs": ib, "monnaie": "TND"}})
    assert next(x for x in c["lignes"] if x["cle"] == "marge")["meilleur"] is None
    assert c["monnaie"] == ""


def test_controler_les_reglages():
    assert simulations.controler("chercheur-4", {"duration": 60, "densite": 1.5}) == {
        "duration": 60.0, "densite": 1.5}
    for regl in ({"duration": 10}, {"t_c": "chaud"}, {"inconnu": 1}):
        with pytest.raises(ValueError):
            simulations.controler("chercheur-4", regl)
    with pytest.raises(ValueError):
        simulations.controler("admin-1", {})


def test_references_toutes_lues():
    refs = simulations.references()
    assert len(refs) >= 20
    assert all(r["titre"] and r["section"] for r in refs)
    avn = refs[0]
    assert avn["titre"].startswith("Avnimelech") and len(avn["apports"]) == 2
    assert any(r["a_verifier"] for r in refs) and any(r["lien"] for r in refs)


def test_strategie_egale_couts_par_kg(db):
    from bftsim3 import strategie as st
    reg, _, _ = st.charger()
    cpk = st.couts_par_kg(st.par_kg(st.REF_DEFAUT, reg["indices"]), reg, st.REF_DEFAUT)
    s = simulations.strategie()
    assert [x["systeme"] for x in s["systemes"]] == list(st.SYSTEMES)
    for x in s["systemes"]:
        assert x["total"] == pytest.approx(cpk[x["systeme"]]["total"])
        assert sum(p["montant"] for p in x["postes"]) == pytest.approx(
            sum(v for v in cpk[x["systeme"]]["postes"].values() if math.isfinite(v)))


# --------------------------------------------------------------------------- API
def test_simulation_lancee_suivie_comparee_et_exportee(db):
    cl = _client()
    h = _code()
    cat = cl.get("/api/recherche/scenarios", headers=h).json()
    assert {s["id"] for s in cat["scenarios"]} >= {"operateur-1", "chercheur-4"}
    assert [r["cle"] for r in cat["reglages"]] == ["duration", "t_c", "densite"]

    r = cl.post("/api/recherche/simulations", headers=h,
                json={"scenario": "operateur-1", "reglages": {"duration": 30}})
    assert r.status_code == 202, r.text
    a = r.json()
    assert a["statut"] == "en_attente" and a["titre"] == "Cycle de référence · 30 j"
    assert cl.get(f"/api/recherche/simulations/{a['id']}", headers=h).json()["resultat"] is None
    assert cl.get(f"/api/recherche/simulations/{a['id']}/csv", headers=h).status_code == 409
    _calculer(a["id"])
    b = cl.post("/api/recherche/simulations", headers=h,
                json={"scenario": "chercheur-4", "reglages": {"duration": 30, "t_c": 30}}).json()
    _calculer(b["id"])

    s = cl.get(f"/api/recherche/simulations/{a['id']}", headers=h).json()
    assert s["statut"] == "termine"
    t = s["tracabilite"]
    assert len(t["empreinte_modele"]) == 12 and t["version_code"] and t["scenario"] == "operateur-1"
    assert t["reglages"] == {"duration": 30} and t["duree_j"] == 30
    res = s["resultat"]
    assert res["indicateurs"]["w_final"] > 10 and res["indicateurs"]["survie"] > 50
    assert len(res["series"]["poids"]) in (30, 31) and res["series"]["poids"][0][0] == 0

    lignes = list(csv.DictReader(io.StringIO(
        cl.get(f"/api/recherche/simulations/{a['id']}/csv", headers=h).text)))
    assert lignes and {x["empreinte_modele"] for x in lignes} == {t["empreinte_modele"]}
    assert {x["version_code"] for x in lignes} == {t["version_code"]}
    assert lignes[0]["reglages"] == "duration=30"

    c = cl.get("/api/recherche/comparaison", params={"a": a["id"], "b": b["id"]}, headers=h).json()
    assert c["titre_b"].startswith("Probiotique")
    poids = next(x for x in c["lignes"] if x["cle"] == "w_final")
    assert poids["ecart_pct"] == pytest.approx(100 * (poids["b"] - poids["a"]) / poids["a"])

    liste = cl.get("/api/recherche/simulations", headers=h).json()
    assert [x["id"] for x in liste] == [b["id"], a["id"]]

    autre = _code()        # une autre ferme (donc un autre chercheur en mode essai) ne la voit pas
    assert cl.get(f"/api/recherche/simulations/{a['id']}", headers=autre).status_code == 404
    assert cl.get("/api/recherche/simulations", headers=autre).json() == []


def test_trois_simulations_au_plus_et_annulation(db):
    cl = _client()
    h = _code()
    ids = [cl.post("/api/recherche/simulations", headers=h, json={"scenario": "operateur-1"}).json()["id"]
           for _ in range(3)]
    r = cl.post("/api/recherche/simulations", headers=h, json={"scenario": "operateur-1"})
    assert r.status_code == 429
    annule = cl.delete(f"/api/recherche/simulations/{ids[0]}", headers=h).json()
    assert annule["statut"] == "annule"
    assert cl.post("/api/recherche/simulations", headers=h, json={"scenario": "operateur-1"}).status_code == 202


def test_reglage_hors_bornes_refuse(db):
    cl = _client()
    r = cl.post("/api/recherche/simulations", headers=_code(),
                json={"scenario": "operateur-1", "reglages": {"t_c": 50}})
    assert r.status_code == 422 and "Température" in r.text


def test_seuls_les_chercheurs_calculent(db, monkeypatch):
    cl = _client()
    assert cl.get("/api/recherche/scenarios").status_code == 401
    monkeypatch.setenv("SUPABASE_URL", "https://exemple.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_essai")
    monkeypatch.setattr(comptes, "utilisateur", lambda j: {"id": "u-1", "email": "x@exemple.org"})
    role = {"v": "eleveur"}
    monkeypatch.setattr(comptes, "_demande", lambda *a, **k: [{"role": role["v"]}])
    h = {"Authorization": "Bearer " + JWT}
    assert cl.get("/api/recherche/scenarios", headers=h).status_code == 403
    assert cl.get("/api/recherche/scenarios", headers=_code()).status_code == 401   # code : pas Google
    role["v"] = "chercheur"
    assert cl.get("/api/recherche/scenarios", headers=h).status_code == 200
    assert recherche.chercheur(JWT) == "recherche:u-1"


def test_analyse_d_essai_par_l_api(db, monkeypatch):
    cl = _client()
    h = _code()
    fid = int(ferme.acces_par_code(h["Authorization"][7:])["ferme_id"])
    debut = (date.today() - timedelta(days=10)).isoformat()
    bassins = []
    for nom, o2 in (("T1", 5.0), ("T2", 5.4), ("P1", 6.0), ("P2", 6.6)):
        fiche = {"nom": nom, "mise_en_eau": debut, "duree_j": 30, "n_poissons": 2000, "volume_m3": 50,
                 "prix_aliment": 180}
        b = cl.post("/api/bassins", json=fiche, headers=h).json()["bassin"]
        bassins.append(b)
        lot = {"entrees": [{"uuid": f"{b}-{j}", "type": "mesure", "bassin": b, "jour": j,
                            "corps": {"valeurs": {"o2": o2 + 0.1 * j}}} for j in (2, 3, 4)]}
        assert cl.post("/api/journal", json=lot, headers=h).json()["refusees"] == []
    appels = []

    def faux(jeton, projet, action, quoi):
        appels.append((action, quoi))
        return [{"serveur_ferme_id": fid, "alias": "F-0001"}]
    monkeypatch.setattr(recherche, "autoriser", lambda j, p, a, q="", path=None: faux(j, p, a, q))
    d = recherche.donnees([{"serveur_ferme_id": fid, "alias": "F-0001"}], PROJET)
    o2_j2 = {b["alias"]: b["jours"][0]["mesures"]["o2"] for b in d["fermes"][0]["bassins"]}
    temoins = sorted((a for a, v in o2_j2.items() if v < 5.8), key=o2_j2.get)
    traites = sorted((a for a, v in o2_j2.items() if v > 5.8), key=o2_j2.get)
    r = cl.get("/api/recherche/essais/analyse", headers=h, params={
        "projet": PROJET, "variable": "o2", "temoin": ",".join(temoins),
        "traite": ",".join(traites), "j_debut": 2, "j_fin": 4})
    assert r.status_code == 200, r.text
    a = r.json()
    assert a["bassins"][temoins[0]] == pytest.approx(5.3)
    assert a["temoin"]["moyenne"] == pytest.approx(5.5) and a["traite"]["moyenne"] == pytest.approx(6.6)
    assert a["difference"] == pytest.approx(1.1) and a["ic95"] is not None
    assert appels == [("consulter", "les mesures (analyse d'un essai)")]
    mauvais = cl.get("/api/recherche/essais/analyse", headers=h, params={
        "projet": PROJET, "variable": "o2", "temoin": "F-0001/B1", "traite": "F-0001/B1",
        "j_debut": 2, "j_fin": 4})
    assert mauvais.status_code == 422


def test_references_publiques(db):
    r = _client().get("/api/recherche/references")
    assert r.status_code == 200 and len(r.json()) >= 20
