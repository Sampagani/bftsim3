"""Journal des actions (origine, regroupement par jour) et guide d'utilisation."""
from bftsim3 import guide, libelles

ACTS = [{"t_d": 0.2, "kind": "carbon", "source": "molasses", "amount_gCOD": 5.0,
         "amount_product_g": 7.0},
        {"t_d": 0.7, "kind": "carbon", "source": "molasses", "amount_gCOD": 5.0,
         "amount_product_g": 7.0},
        {"t_d": 1.5, "kind": "carbon", "source": "molasses", "amount_gCOD": 4.0,
         "amount_product_g": 6.0, "mode": "quotidien"},
        {"t_d": 1.0, "kind": "purge", "amount_m3": 1.0, "amount_kg_ms": 3.0},
        {"t_d": 2.0, "kind": "salt", "amount_kg": 2.0, "rejeu": 1.0},
        {"t_d": 0.0, "kind": "floc_seed", "amount_ms": 1.0}]


def test_origine_de_chaque_action():
    d = libelles.actions_detaillees(ACTS)
    par = dict(zip(d["jour"], d["décidé par"]))
    assert par[0.2] == "pilote (dosage continu)"
    assert par[1.5] == "règle automatique du scénario"
    assert par[1.0] == "règle automatique du scénario"
    assert par[2.0] == "noté par la ferme"
    assert par[0.0] == "démarrage du cycle"


def test_une_ligne_par_jour_additionne():
    j = libelles.actions_par_jour(libelles.actions_detaillees(ACTS))
    carb0 = j[(j["jour"] == 0) & (j["action"] == "Carbone")].iloc[0]
    assert carb0["fois dans la journée"] == 2
    assert carb0["produit (g)"] == 14.0
    assert len(j) == 5


def test_chaque_action_a_un_pourquoi():
    assert set(libelles.ACTIONS) <= set(libelles.POURQUOI)


def test_guide_sections_et_html():
    titres = [t for t, _ in guide.sections()]
    assert len(titres) == 7 and titres[-1] == "7. Mots techniques"
    h = guide.en_html()
    assert h.startswith("<!DOCTYPE html>") and "<table>" in h and "**" not in h
    for nom in libelles.ACTIONS.values():
        assert nom in guide.texte(), nom
