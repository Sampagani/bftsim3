"""Points 11 à 13, 24, 30, 33, 35, 37, 38, 47, 50 à 54, 57, 58, 60, 67, 73, 80, 89, 90, 99, 100."""
from __future__ import annotations

import json
import subprocess
import sys
import threading
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from bftsim3 import comparaison as cmp
from bftsim3 import dashboard_advanced as d
from bftsim3 import ferme, jobs
from bftsim3.economics import run_from_config
from bftsim3.states import S


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("BFTSIM_DB", str(tmp_path / "t.db"))
    return tmp_path


def plan(top=None, **fiche):
    """Fiche -> (données, contenu du plan complété, économie), par le vrai chemin, JSON compris."""
    f = ferme.valider_fiche({"nom": "x", "mise_en_eau": "2026-12-01", "duree_j": 30,
                             "poids_initial_g": 100, **fiche})
    p = json.loads(json.dumps(ferme.params_depuis_fiche(f, "Rapide")))
    p["top"].update(top or {})
    data, _ = d._simulate(p, p["yaml"])
    c = ferme.construire_plan(data, f["duree_j"], (8.0,), "Mélasse", f["volume_m3"])
    return data, c, ferme._completer_plan(data, c, f, f["volume_m3"])


def cles(c):
    return {a["cle"] for a in c["avertissements"]}


def texte(c, cle):
    return next(a["texte"] for a in c["avertissements"] if a["cle"] == cle)


@pytest.fixture(scope="module")
def base():
    return plan()


def test_autonomie_annoncee_proche_de_la_panne_simulee(base):
    """Point 38 : la durée annoncée est celle que donne une vraie panne dans le moteur."""
    data = base[0]
    t, o2 = np.asarray(data["t"]), np.asarray(data["frame"]["o2"])
    j = float(t[np.argmin(np.where(t > 25, o2, 99.0))])            # à l'heure la plus basse
    prevu = ferme.autonomie_min(data, j - 1e-6, j + 1e-6)
    f = ferme.valider_fiche({"nom": "x", "mise_en_eau": "2026-12-01", "duree_j": 30, "poids_initial_g": 100})
    p = ferme.params_depuis_fiche(f, "Rapide")
    p["top"].update(outages=((j, j + 0.2, 0.0),), record_min=5.0, dt_max_min=5.0)
    r = run_from_config(d._apply(d._base_config(p["yaml"]), p), **p["engine_opts"])
    y = r.y[:, int(S.O2)]
    reel = 1440.0 * (r.t[(r.t > j) & (y < ferme.O2_PANNE)][0] - j)
    assert 0.5 * reel - 6 <= prevu <= reel + 6, (prevu, reel)
    assert "Si le courant s'arrête" in texte(base[1], "panne")


def test_sans_oxygene_les_poissons_meurent_en_heures(base):
    """Point 13 : 1 à 2 h sans oxygène tuent environ la moitié du bassin, pas 1 %."""
    ref = float(base[0]["frame"]["surv"].iloc[-1])
    data = plan(top={"outages": ((28.0, 28.0 + 4 / 24, 0.0),)})[0]
    assert float(data["frame"]["surv"].iloc[-1]) < 0.7 * ref
    assert ref > 95.0


def test_capacite_d_aeration_est_un_maximum():
    """Point 37 : plus de renfort caché ; un aérateur trop petit se voit et se dit."""
    f = ferme.valider_fiche({"nom": "x", "mise_en_eau": "2026-12-01"})
    assert ferme.params_depuis_fiche(f)["sections"]["bio"]["kla_boost_max"] == 0.0
    _, petit, eco1 = plan(kla=1.5, n_poissons=9000)
    _, grand, eco2 = plan(kla=6, n_poissons=9000)
    assert min(x for x in petit["series"]["o2"] if x) < 3.0 and "aeration" in cles(petit)
    assert "aeration" not in cles(grand)
    assert eco2["inputs"]["electricity_kwh"] == pytest.approx(4 * eco1["inputs"]["electricity_kwh"], rel=1e-3)


def test_eau_neuve(base):
    """Point 24 : pic d'ammoniac puis de nitrite, retombé vers 4 semaines, et des morts."""
    data, c, _ = plan(eau_depart="neuve")
    no2 = c["series"]["no2"]
    assert max(no2) > 3.0 > 10 * no2[-1] and 7 <= int(np.argmax(no2)) <= 25
    assert c["resume"]["survie_pct"] < base[1]["resume"]["survie_pct"] - 5
    assert float(data["inputs"]["floc_added_ms_kg"]) == 0.0
    assert "premières semaines" in next(a["titre"] for a in c["avertissements"] if a["cle"] == "eau")
    assert "déjà un floc" in texte(base[1], "eau")


def test_nitrate_et_renouvellement():
    """Point 30 : renouvellement proposé d'office ; sans lui, le plan prévient."""
    schema = {c["cle"]: c for c in ferme.schema_fiche()}
    assert schema["echange_eau"]["defaut"] is True
    g = dict(duree_j=60, poids_initial_g=200)
    assert "nitrate" in cles(plan(echange_eau=False, **g)[1])
    assert "nitrate" not in cles(plan(**g)[1])


def test_regle_du_carbone(base):
    """Point 67 : le plan dit quand le carbone ne sert pas, et la règle se choisit."""
    assert "carbone" in cles(base[1]) and "ne changent rien" in texte(base[1], "carbone")
    _, c, eco = plan(carbone_regle="quotidien")
    assert "carbone" not in cles(c) and eco["inputs"]["carbon_kg"] > 50


def test_eau_du_puits_altitude_evaporation_rendement(base):
    """Points 33, 35, 47, 50."""
    ref = base[2]["inputs"]
    haut = plan(altitude_m=1500)[1]
    assert min(haut["series"]["o2"][:-1]) < min(base[1]["series"]["o2"][:-1]) - 0.3
    _, c, eco = plan(evaporation_mm=10, alcalinite_eau=300, nitrate_eau=20, rendement_aerateur=0.8)
    assert eco["inputs"]["water_m3"] > ref["water_m3"] + 15       # 10 mm × 83 m² × 30 j = 25 m³
    assert eco["inputs"]["alk_kg"] < ref["alk_kg"]
    assert eco["inputs"]["electricity_kwh"] == pytest.approx(2 * ref["electricity_kwh"], rel=1e-3)


def test_pertes_invendables_probiotique(base):
    """Points 12, 54, 58 : comptés dans la survie et dans l'argent."""
    _, c, eco = plan(pertes_depart_pct=10, invendable_pct=10, prix_probiotique=20)
    r0, e0 = base[1]["resume"], base[2]
    assert c["resume"]["survie_pct"] == pytest.approx(0.9 * r0["survie_pct"], abs=0.5)
    assert c["series"]["survie"][0] == pytest.approx(90, abs=0.1)
    assert eco["revenue"] < 0.86 * e0["revenue"]
    assert eco["costs"]["probiotic"] == pytest.approx(5 * 3 * 100 / 1000 * 20)      # 5 rappels en 30 j
    assert eco["net_margin"] == pytest.approx(eco["revenue"] - eco["total_cost"])
    a = plan(prix_alevin=0.1, pertes_depart_pct=10)[2]["costs"]["fingerlings"]
    assert a == pytest.approx(5600 * 0.1, rel=1e-3)                  # les morts ont été payés


def test_trois_marges_et_couts_oublies(base):
    """Points 51, 52, 60."""
    m = base[1]["resume"]["marges"]
    assert m["prudent"] < m["prévu"] == base[1]["resume"]["marge"] < m["bon"]
    t = texte(base[1], "couts")
    assert "usure du matériel" in t and "main-d'œuvre" in t and "transport" in t
    assert "main-d'œuvre" not in texte(plan(charges_fixes=5)[1], "couts")


def test_densite_et_prix_du_sac():
    """Points 57 et 80."""
    c = plan(n_poissons=20000, poids_initial_g=200, prix_aliment=60, prix_poisson=3)[1]
    assert {"densite", "prix"} <= cles(c)


def test_croissance_trop_belle(base):
    """Point 10."""
    data, c, _ = base
    f = {"volume_m3": 100}
    assert "croissance" not in cles({"avertissements": ferme.avertissements_plan(data, c, f)})
    s = {**c["series"], "poids_moyen": [100.0 + 7 * j for j in range(91)]}
    assert "croissance" in cles({"avertissements": ferme.avertissements_plan(
        data, {**c, "series": s}, f)})


def test_critere_de_poids_sur_les_essais_publies():
    """Les essais publiés passent eux-mêmes ; un plan de 14 à 794 g en 180 jours, non."""
    def courbe(w0, w1, n):          # racine cubique du poids en ligne droite
        a, b = w0 ** (1 / 3), w1 ** (1 / 3)
        return ferme.controle_croissance(range(n + 1), [(a + (b - a) * j / n) ** 3 for j in range(n + 1)])

    assert not courbe(79.2, 813.0, 168)["trop"] and not courbe(73.6, 678.0, 168)["trop"]
    c = courbe(14.0, 794.0, 180)
    assert c["trop"] and c["floc"] < c["maxi"] < 794
    assert ferme.controle_croissance(range(181), [40.0] * 181) is None      # trop petit pour juger
    assert ferme.controle_croissance(range(31), range(100, 193, 3)) is None  # trop court
    assert ferme.controle_croissance([], []) is None


def test_ancienne_fiche_garde_ses_reponses():
    """Une fiche d'avant, sans les nouveaux champs, se calcule toujours, sans rien inventer."""
    f = ferme.valider_fiche({"nom": "x", "mise_en_eau": "2026-12-01"})
    neufs = ("eau_depart", "alcalinite_eau", "nitrate_eau", "evaporation_mm", "altitude_m",
             "pertes_depart_pct", "carbone_regle", "rendement_aerateur", "invendable_pct",
             "prix_probiotique", "sel")
    assert set(neufs) <= set(f)
    vieille = {k: v for k, v in f.items() if k not in neufs}
    assert ferme.params_depuis_fiche(vieille) == ferme.params_depuis_fiche(f)


# --------------------------------------------------------------------------- comparaison, calculs
def test_pas_de_gagnant_pour_un_petit_ecart():
    """Point 73."""
    a = {k: 100.0 for k, *_ in cmp.INDICATEURS}
    assert "w_final" not in cmp.meilleur([("A", a), ("B", dict(a, w_final=101.5))])
    assert cmp.meilleur([("A", a), ("B", dict(a, w_final=103.0))])["w_final"] == "B"
    assert cmp.meilleur([("A", dict(a, marge=-100.0)), ("B", dict(a, marge=50.0))])["marge"] == "B"


def _vieux(minutes):
    return (datetime.now(timezone.utc) - timedelta(minutes=minutes)).isoformat(timespec="seconds")


def test_calcul_qui_attend_pour_rien(db):
    """Point 90 : message après 10 minutes si rien ne tourne ; aucun si la file avance."""
    b = ferme.creer_bassin(ferme.creer_ferme("F"), {"nom": "B", "mise_en_eau": "2026-12-01"})
    ferme.demander_plan(b, par="t")
    jid = int(ferme.plan_reference(b)["calcul_id"])
    assert "programme de calcul" not in str(ferme.plan_reference(b).get("message"))
    jobs._maj(jid, cree_le=_vieux(15))
    assert "attend depuis 15 minutes" in ferme.plan_reference(b)["message"]
    autre = jobs.soumettre("plan", "autre", {"plan_id": 99}, par="t")
    jobs._maj(autre, statut="en_cours", debut=_vieux(1))
    assert "attend depuis" not in str(ferme.plan_reference(b).get("message"))


@pytest.mark.parametrize(("code", "debut", "attendu"), [
    ("import sys; sys.exit(3)", 0, "Relancez-le"),                         # point 99
    ("import time; time.sleep(60)", 13 * 60, "a dépassé 12 heures"),       # point 90
])
def test_calcul_mort_ou_sans_fin(db, monkeypatch, code, debut, attendu):
    jid = jobs.soumettre("plan", "x", {"plan_id": 1}, par="t")
    vrai = subprocess.Popen
    lances = []

    def faux(cmd, **k):
        jobs._maj(jid, debut=_vieux(debut))
        lances.append(vrai([sys.executable, "-c", code], **k))
        return lances[-1]
    monkeypatch.setattr(jobs.subprocess, "Popen", faux)
    arret = threading.Event()
    fil = threading.Thread(target=jobs.travailleur, args=(arret,), kwargs={"pause_s": 0.05})
    fil.start()
    for _ in range(200):
        if jobs.lire(jid)["statut"] == "echec":
            break
        arret.wait(0.05)
    arret.set()
    fil.join(10)
    assert attendu in jobs.lire(jid)["message"] and "code" not in jobs.lire(jid)["message"]
    assert lances[0].poll() is not None                     # rien ne tourne encore


# --------------------------------------------------------------------------- écrans du tableau de bord
@pytest.fixture(scope="module")
def deux_cycles():
    base = d._base_config(d.DEFAULT_YAML)
    v = d._widget_defaults(base, None)
    out = []
    for nom, duree, prix in (("A", 10, 2.8), ("B", 20, 3.5)):
        p = d._build_params({**v, "duration": duree, "duration_d": duree}, d.DEFAULT_YAML, base)
        p["top"]["duration_d"] = duree
        p["sections"].setdefault("eco", {})["fish_per_kg"] = prix
        out.append((nom, *d._simulate(p, p["yaml"]), p))
    return out


def _page(fonction, *args):
    from streamlit.testing.v1 import AppTest

    def page(fonction, args):
        import bftsim3.dashboard_advanced as dash
        getattr(dash, fonction)(*args)
    at = AppTest.from_function(page, args=(fonction, args), default_timeout=60).run()
    assert not at.exception, at.exception
    return at


def test_comparer_des_durees_et_prix_differents(deux_cycles):
    """Point 74."""
    def avis(cycles):
        at = _page("_afficher_comparaison", [(n, x, c) for n, x, c, _ in cycles],
                   [(n, p) for n, _, _, p in cycles])
        return " ".join(w.value for w in at.warning)
    a, b = deux_cycles
    t = avis([a, b])
    assert "même durée" in t and "Les prix ne sont pas les mêmes" in t
    t = avis([a, ("A bis", *a[1:])])
    assert "même durée" not in t and "Les prix" not in t


def test_ecran_valeurs_coupees_et_croissance(deux_cycles):
    """Points 63, 10."""
    _, data, cfgp, _ = deux_cycles[0]
    assert not any("négatives" in w.value for w in _page(
        "_audit", {**data, "clipped_fish_flux": {}}, cfgp).warning)
    assert any("négatives" in w.value for w in _page(
        "_audit", {**data, "clipped_fish_flux": {"O2": 3.0}}, cfgp).warning)
    n = len(data["t"])
    vite = {**data, "t": np.linspace(0, 100, n), "w": np.linspace(80, 900, n)}
    assert any("meilleurs essais publiés" in w.value for w in _page("_croissance_trop_belle", vite).warning)
    assert not _page("_croissance_trop_belle", data).warning


def test_floc_de_demarrage_montre(deux_cycles):
    """Point 54 : le floc versé au départ est dit, avec sa quantité."""
    _, data, cfgp, _ = deux_cycles[0]
    data = {**data, "inputs": {**data["inputs"], "floc_added_ms_kg": 49.0}}
    at = _page("_apports_block", data, d._bilans(data, cfgp))
    assert any("49 kg de floc (matière sèche)" in c.value.replace("\u202f", " ").replace("\xa0", " ") for c in at.caption)


@pytest.mark.parametrize(("o2", "n"), [(3.55, 1), (3.45, 1), (4.5, 0)])
def test_optimum_colle_a_une_limite(o2, n):
    """Point 71."""
    r = {"contraintes": {"min_o2_limit": 3.5, "max_uia_limit": 0.08, "max_no2_limit": 2.0},
         "ind_opt": {"o2_min": o2, "nh3_max": 0.02, "no2_max": 0.1}}
    assert len(d._limites_proches(r)) == n


def test_sel_dans_la_fiche():
    """Point 45 : l'option sel de la fiche apporte du sel, et il est payé."""
    g = dict(eau_depart="neuve", prix_sel=1)          # le sel répond au pic de nitrite
    sans, avec = plan(**g)[2], plan(sel=True, **g)[2]
    assert avec["inputs"]["salt_kg"] > 10 > sans["inputs"]["salt_kg"]
    assert avec["costs"]["salt"] > 0


def test_page_des_limites():
    from streamlit.testing.v1 import AppTest

    def page():
        import bftsim3.dashboard_advanced as dash
        dash._limites_page()
    at = AppTest.from_function(page, default_timeout=60).run()
    assert not at.exception
    assert any("maladies" in m.value for m in at.markdown)


def test_eau_chaude_avertit_et_conseille_une_ration():
    """Au-dessus de 30 °C seulement ; le conseil disparaît si la ration est déjà assez haute."""
    from bftsim3 import limites
    assert limites.texte_eau_chaude(30.0, 0.82) is None
    assert limites.texte_eau_chaude(float("nan"), 0.82) is None
    assert limites.ration_eau_chaude(28.0) == pytest.approx(0.82)
    assert limites.ration_eau_chaude(32.0) == pytest.approx(0.82 * 1.13)
    basse, haute = limites.texte_eau_chaude(32.0, 0.82), limites.texte_eau_chaude(32.0, 0.94)
    assert "32,0 °C" in basse and "93 % de la table de ration au lieu de 82 %" in basse and "pas une valeur publiée" in basse
    assert "trop bas" in haute and "de la table" not in haute
    assert "eau_chaude" in cles(plan(temperature_c=32, ration_pct=82)[1])
    assert "eau_chaude" not in cles(plan(temperature_c=28)[1])
