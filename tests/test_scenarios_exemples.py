"""Scénarios d'exemple par rôle : écrits, relus par le tableau de bord, décrits."""
from bftsim3 import dashboard_advanced as dash
from bftsim3.scenarios_exemples import EXEMPLES, ecrire


def test_exemples_ecrits_relus_et_decrits(tmp_path):
    chemins = ecrire(tmp_path)
    assert len(chemins) == len(EXEMPLES) == 13
    assert {e.role for e in EXEMPLES} == {"operateur", "chercheur", "admin"}
    noms = dash.list_scenarios(tmp_path)
    for ex in EXEMPLES:
        assert ex.nom in noms
        p = dash.load_scenario(ex.nom, tmp_path)
        cfg = dash._apply(dash._base_config(p["yaml"]), p)
        texte = dash.scenario_description(ex.nom, tmp_path)
        assert texte.startswith("Quoi : ") and "Pourquoi : " in texte
        if ex.nom.startswith("Opérateur 2"):
            assert len(cfg.outages) == 2
        if ex.nom.startswith("Chercheur 1"):
            assert not cfg.pilot.enabled
        if ex.nom.startswith("Chercheur 5"):
            assert cfg.sludge_target_ms_gMS_m2 is None
        if ex.nom.startswith("Chercheur 7"):
            assert [(f.name, f.cp) for f in cfg.fish.feeds] == [
                ("Alevin 40 %", 0.40), ("Juvénile 35 %", 0.35), ("Grossissement 30 %", 0.30)]
            assert cfg.bio.carbon_ratio == 10.0 and "pas prouvé" in texte
        if ex.nom.startswith("Admin 1"):
            assert cfg.duration_d == 30.0
    # Une deuxième écriture garde les fichiers existants.
    assert ecrire(tmp_path) == []
