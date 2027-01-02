"""Catalogue complet du simulateur : paramètres, interrupteurs, actions, entrées et sorties.

Les paramètres sont lus directement dans les classes du code (valeur par défaut et commentaire
de la ligne), donc le catalogue reste complet quand le code change. Les plages viennent, par
ordre de priorité :
  1. des curseurs du tableau de bord (plage de conduite proposée à l'utilisateur) ;
  2. de l'étude de sensibilité sur 180 j (plage testée, avec l'effet mesuré sur le poids) ;
  3. sinon d'une plage exploratoire de ×0,5 à ×1,5 la valeur par défaut, NON validée.

Export : python -m bftsim3.catalogue [dossier]   (écrit un CSV par table)
"""

from __future__ import annotations

import inspect
import re
from dataclasses import MISSING, fields, is_dataclass
from typing import Any

from bftsim3.advisor import FarmCheckInput, PilotConfig
from bftsim3.biology import CARBON_SOURCES, BioParams
from bftsim3.env import EnvParams
from bftsim3.fish import FeedSpec, FishParams
from bftsim3.scenario import ALK_FIELD_KEYS, STATE_NAME_TO_S, EcoParams, ScenarioConfig

# Section YAML -> classe. "racine" = clés au premier niveau du YAML (ScenarioConfig).
GROUPES: dict[str, type] = {
    "racine": ScenarioConfig,
    "bio": BioParams,
    "env": EnvParams,
    "fish": FishParams,
    "feeds (par aliment)": FeedSpec,
    "pilot": PilotConfig,
    "eco": EcoParams,
    "farm_checks": FarmCheckInput,
}

LIBELLE_GROUPE = {
    "racine": "Scénario (conduite générale)",
    "bio": "Biologie et chimie de l'eau",
    "env": "Environnement : sédiment, décanteur, aération",
    "fish": "Poisson et alimentation",
    "feeds (par aliment)": "Aliments (une ligne par aliment)",
    "pilot": "Pilote automatique et seuils d'alerte",
    "eco": "Prix (économie)",
    "farm_checks": "Contrôles terrain (diagnostic)",
}

# Champs de ScenarioConfig qui ne sont pas des réglages (conteneurs ou internes).
_RACINE_EXCLUS = {"init", "bio", "env", "fish", "pilot", "eco", "makeup", "outages",
                  "farm_checks", "warnings"}
_EXCLUS = {"fish.feeds"}  # liste d'aliments : voir la section feeds

_FRACTION = re.compile(r"^(ADC|f_|eta|frac|alpha_aer|Y_|edibilite|PD_|PL_|P_feed|P_body|"
                       r"feed_frac|share|fat|fiber|moisture|starch|cp)")
_TEMPERATURE = re.compile(r"(^T_|^t_|_c$|^T$|temp)")


def _plage_exploratoire(nom: str, val: float) -> tuple[float, float, str]:
    """Plage d'exploration NON validée, bornée par la physique quand c'est évident."""
    if _TEMPERATURE.search(nom) and 0.0 < val < 60.0:
        return val - 5.0, val + 5.0, "exploratoire ±5 °C (non validée)"
    if nom.startswith("pH") or nom.startswith("ph_"):
        return val - 0.5, val + 0.5, "exploratoire ±0,5 pH (non validée)"
    if nom == "P_atm_kPa":
        return 80.0, 101.325, "physique : niveau de la mer à ~1900 m"
    lo, hi = val * 0.5, val * 1.5
    if _FRACTION.search(nom) and 0.0 < val <= 1.0:
        hi = min(hi, 1.0)
    return lo, hi, "exploratoire ×0,5–×1,5 (non validée)"


def _usage_dans_le_code() -> str:
    """Texte de tous les modules hors définitions de classes de paramètres (pour l'usage)."""
    from pathlib import Path
    txt = []
    for f in Path(__file__).parent.glob("*.py"):
        if f.name in ("catalogue.py",):
            continue
        txt.append(f.read_text(encoding="utf-8"))
    return "\n".join(txt)

# (min, max, source) : curseurs du tableau de bord
_PLAGES_TABLEAU: dict[str, tuple[float, float]] = {
    "racine.t_c": (23.0, 32.0), "racine.temp_amp_c": (0.0, 6.0),
    "racine.purge_tss_cible": (250.0, 650.0), "racine.purge_c_conc": (1.0, 20.0),
    "racine.purge_interval_d": (1.0, 7.0), "racine.exchange_interval_d": (1.0, 14.0),
    "racine.sludge_interval_d": (1.0, 14.0),
    "pilot.feed_frac_base": (0.75, 1.00), "pilot.target_do": (3.0, 7.0),
    "pilot.tss_cible": (250.0, 650.0), "pilot.feed_frac_min": (0.40, 0.80),
    "pilot.o2_hypoxia": (1.5, 5.0), "pilot.uia_alert": (0.02, 0.30),
    "pilot.fcr_target_max": (1.10, 1.60),
    "fish.feed_frac": (0.75, 1.00), "fish.cp_scale": (0.85, 1.15),
    "fish.f_floc_diet_max": (0.05, 1.0), "fish.probiotic_uia_protection": (0.0, 1.0),
    "fish.probiotic_adc_gain": (0.0, 0.3), "fish.probiotic_stress_protection": (0.0, 1.0),
    "bio.DO_cible": (3.0, 7.0), "bio.carbon_ratio": (8.0, 25.0), "bio.k_La_20": (1.0, 15.0), "bio.probiotic_log_max": (1.0, 4.0),
    "bio.alpha_aer": (0.3, 1.0),
    "eco.fish_per_kg": (0.0, 20.0), "eco.feed_per_kg": (0.0, 10.0), "eco.kwh": (0.0, 1.0),
    "eco.water_per_m3": (0.0, 5.0),
}

# Étude de sensibilité du 02/01/2027 (outils/mesurer_chiffres.py) : 180 j, précision Standard, un
# paramètre à la fois, bassin de 100 m³ et programme d'aliments FAO. Plages publiées quand il y en a.
# (bas, haut, poids bas g, poids haut g, autre effet notable)
SENSIBILITE_REF = {"poids_g": 356.1, "fcr": 1.356, "marge": 615.0}
SENSIBILITE: dict[str, tuple[float, float, float, float, str]] = {
    "racine.n_fish": (3300, 10000, 353.7, 334.1, "marge -277 → 1613 ; O2 min 5,75 → 4,07"),
    "racine.t_c": (26.0, 32.0, 382.3, 289.2, "356 g à 28 °C ; marge 911 → -114 ; FCR 1,30 → 1,52"),
    "pilot.feed_frac_base": (0.75, 1.00, 287.9, 502.6,
                             "marge 178 → 1106 ; NO2 max 0,11 → 0,26 ; NaHCO3 +67 %"),
    "pilot.target_do": (5.0, 7.0, 356.1, 353.7, "kWh/kg +11 % ; marge 615 → 433"),
    "racine.purge_tss_cible": (200.0, 500.0, 338.2, 356.4,
                               "356 g à 400 ; à 200 : NO2 max 9,5 et survie 91 % au lieu de 96 %"),
    "bio.carbon_ratio": (15.0, 17.0, 356.1, 356.1, "aucun effet : ce scénario ne reçoit pas de carbone"),
    "bio.pH_cible": (7.0, 7.6, 356.2, 356.1, "NO2 max 0,125 → 0,105 ; NaHCO3 +6 %"),
    "fish.cp_scale": (0.89, 1.14, 291.4, 435.3, "FCR 1,49 → 1,23 ; NO3 final 531 → 841 ; NaHCO3 +65 %"),
    "fish.ed_inc_const": (6.0, 6.8, 360.1, 346.0, "plage de la littérature ; FCR 1,35 → 1,37"),
    "fish.V_filt_max": (0.06, 0.10, 356.1, 356.1, "AUCUN effet : ne pas caler"),
    "fish.f_floc_diet_max": (0.15, 0.60, 326.0, 420.1,
                             "aucune source au-dessus de 0,56 ; incertain : à caler (point 8)"),
    "fish.ADC_P_pellet": (0.84, 0.91, 331.0, 374.1, "incertain : à mesurer"),
    "bio.mu_max_AOB": (0.64, 1.06, 356.3, 356.0, "NO2 max 0,107 → 0,112 : effet faible"),
    "bio.k_H_XF": (0.5, 5.8, 338.0, 356.2, "à 0,5 : FCR 1,41 et MES moyennes 343 au lieu de 229"),
    "bio.mu_max_H": (3.6, 6.0, 356.0, 356.2, "aucun effet visible"),
}

# Paramètres que l'opérateur règle (conduite) ; les autres sont des paramètres de modèle.
_CONDUITE = {
    "racine.n_fish", "racine.t_c", "racine.temp_amp_c", "racine.duration_d", "racine.w0_g",
    "racine.volume_m3", "racine.depth_m", "racine.purge_tss_cible", "racine.purge_c_conc",
    "racine.purge_interval_d", "racine.exchange_no3_cible", "racine.exchange_interval_d",
    "racine.sludge_target_gCOD_m2", "racine.sludge_target_ms_gMS_m2", "racine.sludge_interval_d",
    "racine.carbon_interval_d", "racine.carbon_mode", "racine.carbon_heure_h",
    "racine.carbon_tan_seuil", "racine.salt_no2_cible_ratio", "racine.salt_no2_trigger",
    "racine.po4_min_cible", "racine.po4_dose_target", "racine.alk_min_cible", "racine.alk_dose_pas",
    "bio.carbon_ratio", "bio.carbon_source", "bio.pH_cible", "bio.DO_cible", "bio.k_La_20",
    "bio.probiotic_interval_d", "bio.probiotic_dose_cfu_ml",
    "fish.feed_frac", "fish.cp_scale", "fish.meals_per_day", "fish.meal_hours",
    "fish.feed_plan_on", "fish.ration_const", "fish.cp_const",
}

# Plages tirées de la littérature (prioritaires sur les curseurs du tableau de bord).
# f_floc_diet_max : floc mangé / ration de granulés. Ordre de grandeur calculé à partir de
# l'absorption de floc mesurée à l'azote 15 sur tilapia de 107 g (Avnimelech : 0,29 g de
# protéine de floc par poisson et par jour), en supposant une ration de 1,5 à 2,5 % du poids
# à 30 % de protéine et un floc à 30-40 % de protéine. Cohérent avec Burford et al. 2004
# (crevette : 18-29 % de l'azote retenu) et Azim & Little 2008 (tilapia : 24 % de protéine
# suffit en biofloc). Calcul approché, à confirmer par calage. Bas de la plage : référentiel du
# projet, 0,15 à 0,21 (REFERENCES.md n° 52).
PLAGES_LITTERATURE: dict[str, tuple[float, float, str]] = {
    # Énergie du gain du tilapia (corps entier) : Xie et al. 1997 (~6 kJ/g),
    # Lupatsch et al. 2010 (6,8 kJ/g) ; contrôle interne par la composition corporelle : 6,31.
    "fish.ed_inc_const": (6.0, 6.8, "littérature (Xie et al. 1997 ; Lupatsch et al. 2010)"),
    "fish.f_floc_diet_max": (0.15, 0.60, "littérature (référentiel du projet 0,15 à 0,21 ; azote 15 sur tilapia)"),
    # Entretien du tilapia : 56 à 89 kJ/kg^0,8/j sur 8 essais, ÷ 251,2 pour l'unité du code.
    "fish.a_E": (0.22, 0.35, "littérature (Schrama et al. 2018, 8 essais de tilapia)"),
    # Entretien : + 63 % de 24 à 32 °C, soit 1,84 ; oxygène au repos 1,79 ; revue du genre 1,5 à 2,0.
    "fish.q10_maint": (1.5, 2.0, "littérature (Wageningen 2023 ; J. Therm. Biol. 2022)"),
    # Cellulose avec oxygène : 0,35 à 3,74 /j à 20 °C, ÷ 0,642 (courbe de température) = à 30 °C.
    "bio.k_H_XF": (0.5, 5.8, "littérature (cellulose avec oxygène : Ahmed 2020, Elbahrawi 2021, Kim et al. 2022)"),
    # Références complètes : REFERENCES.md n° 30.
    "bio.K_N_ALG": (0.01, 0.045, "littérature (manuel de Cornell, chapitre 12)"),
    "bio.K_CO2_ALG": (0.012, 0.15, "littérature (Ji et al. 2017)"),
    "bio.k_light_tss": (0.008, 0.2, "littérature (Montana DEQ 2013 ; modèle de Chlorella)"),
    "fish.ADC_phos": (0.41, 0.65, "littérature (sans phytase 0,41 à 0,49 ; avec phytase 0,65)"),
    "fish.TSS_gill_crit": (200.0, 500.0, "littérature (Hargreaves 2013, SRAC 4503)"),
    "pilot.tss_gill_alert": (300.0, 500.0, "littérature (Hargreaves 2013, SRAC 4503)"),
    "fish.meals_per_day": (2.0, 6.0, "littérature (FAO, tables 24, 26 et 28 : 1 à 8 repas ; l'app en accepte 2 à 6)"),
    "fish.prot_floc_max": (0.22, 0.34, "littérature (protéines mesurées dans le floc, REFERENCES.md n° 54)"),
    "fish.d_floc_um": (50.0, 1000.0, "littérature (Ekasari et al. 2014 : moyenne 74 ; revues)"),
}

# Paramètres à caler sur des mesures (incertains, effet démontré ou non mesuré).
_A_CALER = {"fish.f_floc_diet_max", "fish.ADC_P_pellet",
            "fish.ADC_phos", "bio.k_H_XF", "bio.mu_max_AOB", "bio.mu_max_NOB", "bio.k_H"}

# Descriptions pour les champs sans commentaire dans le code source.
DESCRIPTIONS: dict[str, str] = {
    'racine.duration_d': 'Durée du cycle simulé (j)',
    'racine.dt_max_min': 'Pas de calcul maximal (min) ; plus petit = plus précis et plus lent',
    'racine.record_min': "Intervalle d'enregistrement des résultats (min)",
    'racine.volume_m3': "Volume d'eau du bassin (m³)",
    'racine.depth_m': "Profondeur d'eau (m)",
    'racine.t_c': "Température de l'eau (°C)",
    'racine.t_min_c': 'Température minimale admise par le scénario (°C)',
    'racine.t_max_c': 'Température maximale admise par le scénario (°C)',
    'racine.par_max': 'Lumière maximale pour les algues (PAR, W/m²)',
    'racine.day_length_h': 'Durée du jour (h)',
    'racine.n_fish': 'Nombre de poissons empoissonnés',
    'racine.w0_g': 'Poids moyen initial des poissons (g)',
    'racine.purge_tss_cible': 'MES au-delà desquelles on purge (g MS/m³) ; vide = pas de purge',
    'racine.purge_c_conc': "Concentration du floc dans l'eau purgée (× celle du bassin)",
    'racine.purge_interval_d': 'Fréquence de contrôle de la purge (j)',
    'racine.exchange_no3_cible': "NO3 au-delà duquel on renouvelle l'eau (mg N/L) ; vide = pas d'échange",
    'racine.exchange_interval_d': "Fréquence de contrôle de l'échange d'eau (j)",
    'racine.sludge_target_gCOD_m2': 'Charge organique du fond qui déclenche le curage (g DCO/m²)',
    'racine.sludge_target_ms_gMS_m2': 'Charge totale du fond qui déclenche le curage (g MS/m²)',
    'racine.sludge_interval_d': 'Fréquence de contrôle du curage (j)',
    'racine.sludge_conc_gMS_m3': 'Concentration des boues retirées au curage (g MS/m³)',
    'racine.salt_no2_cible_ratio': 'Ratio Cl-/NO2- à maintenir par salage ; vide = pas de salage',
    'racine.salt_no2_trigger': 'NO2 qui déclenche le salage (mg N/L)',
    'racine.po4_min_cible': "PO4 sous lequel on apporte du phosphore (mg P/L) ; vide = pas d'apport",
    'racine.po4_dose_target': 'PO4 visé après un apport (mg P/L)',
    'racine.alk_min_cible': "Alcalinité titrée minimale tenue au bicarbonate (mg CaCO3/L) ; vide = pas d'apport",
    'racine.alk_dose_pas': 'Remontée au-dessus du minimum après un apport (mg CaCO3/L)',
    'bio.k_La_20': "Coefficient de transfert d'O2 de l'aération à 20 °C (1/h)",
    'bio.theta_aer': "Correction de l'aération avec la température",
    'bio.alpha_aer': "Efficacité de l'aération en eau chargée / eau propre",
    'bio.alpha_tss_k': "Perte d'efficacité d'aération par g de MES (m³/g)",
    'bio.co2_ppm': "CO2 de l'air (ppm)",
    'bio.DO_cible': "O2 visé par l'aération (mg/L) ; fixé par le pilote s'il est actif",
    'bio.kla_boost_max': "Surplus maximal d'aération quand l'O2 est sous la cible",
    'bio.f_CO2_O2': "Dégazage du CO2 relatif à l'O2",
    'bio.f_N2_O2': "Dégazage du N2 relatif à l'O2",
    'bio.k_NH3_20': "Volatilisation de l'ammoniac à 20 °C",
    'bio.theta_NH3': 'Correction de la volatilisation avec la température',
    'bio.mu_max_H': 'Croissance maximale des bactéries hétérotrophes (1/j)',
    'bio.K_S': 'Affinité des hétérotrophes pour le substrat (g DCO/m³)',
    'bio.K_O2_H': "Affinité des hétérotrophes pour l'O2 (mg/L)",
    'bio.K_NH4_H': 'Affinité des hétérotrophes pour le TAN (mg N/L)',
    'bio.K_PO4_het': 'Affinité des hétérotrophes pour le PO4 (mg P/L)',
    'bio.Y_H': 'Rendement des hétérotrophes sur substrat (g biomasse/g DCO)',
    'bio.Y_H_mel': 'Rendement des hétérotrophes sur mélasse',
    'bio.f_EPS': 'Part de la croissance bactérienne en EPS (exopolymères)',
    'bio.probiotic_cfu_ml': "Probiotique initial dans l'eau (UFC/mL)",
    'bio.probiotic_ref_cfu': 'Niveau de référence du probiotique (UFC/mL)',
    'bio.k_probiotic': 'Gain de croissance bactérienne dû au probiotique',
    'bio.k_probiotic_nit': 'Gain de croissance des nitrifiantes dû au probiotique (par log10)',
    'bio.probiotic_log_max': "Écart de dose, en facteurs 10, au-delà duquel le probiotique n'apporte plus rien",
    'bio.probiotic_interval_d': 'Intervalle entre doses de probiotique (j) ; 0 = jamais',
    'bio.probiotic_dose_cfu_ml': 'Dose de probiotique (UFC/mL)',
    'bio.probiotic_half_life_d': "Demi-vie du probiotique dans l'eau (j)",
    'bio.probiotic_full_cfu_ml': "Niveau dans l'eau donnant la protection NH3 entière (UFC/mL)",
    'bio.floc_seed_startup_d': "Durée de l'ensemencement en floc au démarrage (j)",
    'bio.T_min_bact': 'Température minimale des bactéries (°C)',
    'bio.T_opt_bact': 'Température optimale des bactéries (°C)',
    'bio.T_max_bact': 'Température maximale des bactéries (°C)',
    'bio.b_T_bact': 'Forme de la courbe de température des bactéries',
    'bio.b_H': 'Mortalité des hétérotrophes (1/j)',
    'bio.b_EPS': 'Dégradation des EPS (1/j)',
    'bio.k_H': 'Hydrolyse de la matière organique particulaire XS (1/j)',
    'bio.K_X': "Saturation de l'hydrolyse",
    'bio.q_den': "Vitesse de dénitrification dans l'eau",
    'bio.K_NO3': 'Affinité pour le NO3 en dénitrification (mg N/L)',
    'bio.K_O2_den': "Inhibition de la dénitrification par l'O2 (mg/L)",
    'bio.k_urea': "Hydrolyse de l'urée en TAN (1/j)",
    'bio.f_XI': 'Part inerte de la biomasse morte',
    'bio.f_lysis_XS': 'Part de la biomasse morte qui redevient substrat',
    'bio.mu_max_AOB': 'Croissance maximale des bactéries nitritantes AOB (1/j)',
    'bio.K_NH4_AOB': 'Affinité des AOB pour le TAN (mg N/L)',
    'bio.K_O2_AOB': "Affinité des AOB pour l'O2 (mg/L)",
    'bio.Y_AOB': 'Rendement des AOB',
    'bio.b_AOB': 'Mortalité des AOB (1/j)',
    'bio.mu_max_NOB': 'Croissance maximale des bactéries nitratantes NOB (1/j)',
    'bio.K_NO2_NOB': 'Affinité des NOB pour le NO2 (mg N/L)',
    'bio.K_O2_NOB': "Affinité des NOB pour l'O2 (mg/L)",
    'bio.Y_NOB': 'Rendement des NOB',
    'bio.b_NOB': 'Mortalité des NOB (1/j)',
    'bio.K_ALK': "Besoin d'alcalinité de la nitrification (meq/L)",
    'bio.K_PO4_nit': 'Affinité des nitrifiantes pour le PO4 (mg P/L)',
    'bio.theta_nit': 'Correction de la nitrification AOB avec la température',
    'bio.theta_nit_NOB': 'Correction de la nitrification NOB avec la température',
    'bio.T_ref_nit': 'Température de référence de la nitrification (°C)',
    'bio.K_I_FA_AOB': "Inhibition des AOB par l'ammoniac libre",
    'bio.K_I_FA_NOB': "Inhibition des NOB par l'ammoniac libre",
    'bio.K_I_FNA': "Inhibition par l'acide nitreux libre",
    'bio.pH_lo_nit': 'pH sous lequel la nitrification ralentit',
    'bio.pH_hi_nit': 'pH au-dessus duquel la nitrification ralentit',
    'bio.mu_max_ALG': 'Croissance maximale des algues (1/j)',
    'bio.K_N_ALG': "Affinité des algues pour l'azote (mg N/L)",
    'bio.K_CO2_ALG': 'Affinité des algues pour le CO2',
    'bio.K_I_ALG': 'Lumière de saturation des algues',
    'bio.K_PO4_alg': 'Affinité des algues pour le PO4 (mg P/L)',
    'bio.Q_10_ALG': 'Effet de la température sur les algues (Q10)',
    'bio.b_ALG': 'Mortalité des algues (1/j)',
    'bio.k_light_bg': "Atténuation de la lumière par l'eau claire (1/m)",
    'bio.k_light_tss': 'Atténuation de la lumière par les MES (m²/g)',
    'bio.pH_cible': 'pH visé par le dosage de NaHCO3',
    'bio.gain_alk_ph': "Intensité du dosage d'alcalinité",
    'bio.tau_dose': "Temps de réponse du dosage d'alcalinité (j)",
    'bio.C_per_eq': "Carbone apporté par eq d'alcalinité (12 = NaHCO3)",
    'bio.carbon_ratio': 'Carbone ajouté par g de TAN excrété (g DCO/g N) ; 18,7 = tout le TAN assimilé',
    'bio.carbon_source': 'Source de carbone',
    'bio.DO_min_carbone': 'O2 sous lequel le carbone est suspendu (mg/L)',
    'bio.ramp_o2_carbone': 'Progressivité de la reprise du carbone au-dessus de DO_min_carbone',
    'bio.ramp_o2_dmin': "O2 sous lequel l'oxydation ralentit (mg/L)",
    'bio.n_hill_fa': "Forme de l'inhibition par l'ammoniac libre",
    'bio.conv_COD_VSS': 'Conversion DCO → matière volatile',
    'bio.conv_COD_MS': 'Conversion DCO → matière sèche',
    'bio.xmin_on': 'Compter la matière minérale dans les MES',
    'env.r_settle_min': 'Décantation renforcée de la matière minérale',
    'env.beta_min': 'Effet de la part minérale sur la décantation',
    'env.k_sed_min': 'Minéralisation aérobie du sédiment (1/j)',
    'env.K_O2_sed': "Affinité du sédiment pour l'O2 (mg/L)",
    'env.theta_sed': "Correction de l'activité du sédiment avec la température",
    'env.T_ref_sed': 'Température de référence du sédiment (°C)',
    'env.L_aer_gCOD_m2': 'Charge du fond au-delà de laquelle il devient anoxique (g DCO/m²)',
    'env.k_sed_denit': 'Dénitrification dans le sédiment (1/j)',
    'env.K_NO3_sed': 'Affinité du sédiment pour le NO3 (mg N/L)',
    'env.k_sed_ferm': 'Fermentation dans le sédiment (1/j)',
    'env.k_resusp': 'Remise en suspension du sédiment (1/j)',
    'env.k_sed_so4': 'Sulfato-réduction dans le sédiment (production de H2S)',
    'env.K_SO4_sed': 'Affinité pour le sulfate (mg S/L)',
    'env.k_h2s_ox': "Oxydation du H2S par l'O2",
    'env.K_O2_h2s': "Affinité de l'oxydation du H2S pour l'O2 (mg/L)",
    'env.f_H2S_O2': "Dégazage du H2S relatif à l'O2",
    'env.k_clar_d': 'Débit vers le décanteur (volumes/j)',
    'env.eta_trap': 'Efficacité de capture des MES par le décanteur',
    'env.k_ras_d': 'Retour des boues du décanteur vers le bassin (1/j)',
    'env.q_clar_den': 'Dénitrification dans le décanteur',
    'env.K_NO3_clar': 'Affinité du décanteur pour le NO3 (mg N/L)',
    'env.K_S_clar': 'Affinité du décanteur pour le substrat',
    'env.b_clar': 'Mortalité de la biomasse dans le décanteur (1/j)',
    'env.f_XI_clar': 'Part inerte formée dans le décanteur',
    'env.makeup_sal': "Salinité de l'eau d'appoint (g/m³)",
    'env.makeup_cl': "Chlorure de l'eau d'appoint (mg/L)",
    'env.makeup_alk': "Alcalinité de l'eau d'appoint (meq/L)",
    'env.makeup_no3': "NO3 de l'eau d'appoint (mg N/L)",
    'env.makeup_dic': "Carbone inorganique de l'eau d'appoint (g C/m³)",
    'env.makeup_o2': "O2 de l'eau d'appoint (mg/L)",
    'env.makeup_po4': "PO4 de l'eau d'appoint (mg P/L)",
    'env.makeup_tan': "TAN de l'eau d'appoint (mg N/L)",
    'env.makeup_no2': "NO2 de l'eau d'appoint (mg N/L)",
    'env.makeup_so4': "Sulfate de l'eau d'appoint (mg S/L)",
    'env.theta_aer': "Correction de l'aération avec la température",
    'env.alpha_aer': "Efficacité de l'aération en eau chargée",
    'env.alpha_tss_k': "Perte d'efficacité d'aération par g de MES",
    'env.conv_COD_VSS': 'Conversion DCO → matière volatile',
    'env.conv_COD_MS': 'Conversion DCO → matière sèche',
    'env.xmin_on': 'Compter la matière minérale dans les MES',
    'fish.a_F': 'Appétit maximal : coefficient (ration physiologique = a_F × W^b_F)',
    'fish.b_F': 'Appétit maximal : exposant du poids',
    'fish.a_F_petit': "Appétit maximal du petit poisson : coefficient. Joue de 10,5 à environ "
                      "280 g, avec un raccord dès 5 g ; 0 = une seule courbe",
    'fish.b_F_petit': 'Appétit maximal du petit poisson : exposant du poids',
    'fish.feed_frac': "Part de la table de ration réellement distribuée ; fixée par le pilote s'il est actif",
    'fish.f_waste': "Part de l'aliment distribué non mangé",
    'fish.f_waste_dens': 'Gaspillage supplémentaire à forte densité',
    'fish.DENS_50': "Densité qui réduit l'appétit de moitié (kg/m³)",
    'fish.DENS_n': "Forme de l'effet de la densité",
    'fish.beta_COD_feed': "DCO par g d'aliment",
    'fish.beta_COD_feces': 'DCO par g de fèces',
    'fish.ADC_DM_feed': "Digestibilité de la matière sèche de l'aliment",
    'fish.ADC_P_pellet': "Digestibilité des protéines de l'aliment",
    'fish.Q_ox': "Énergie par g d'O2 consommé (kJ/g)",
    'fish.RQ': 'Quotient respiratoire (CO2 produit / O2 consommé)',
    'fish.a_E': "Besoin d'entretien : coefficient (kJ/g^b_e/j ; 0,28 = 70 kJ/kg^0,8/j)",
    'fish.b_e': "Besoin d'entretien : exposant du poids",
    'fish.c_pump_maint': "Surcoût d'entretien quand le poisson filtre beaucoup",
    'fish.a_P': "Perte de protéines d'entretien : coefficient",
    'fish.b_p': "Perte de protéines d'entretien : exposant du poids",
    'fish.k_g': "Efficacité de l'énergie pour la croissance",
    'fish.k_p': 'Efficacité de la protéine digérée pour la croissance',
    'fish.a_ED': "Énergie du poisson : ordonnée (kJ/g). Sert seulement si ed_inc_const = 0 "
                 "(ancienne droite, sans source) ; non identifiable sur des pesées",
    'fish.b_ED': "Énergie du poisson : pente avec le poids (kJ/g par g). Sert seulement si "
                 "ed_inc_const = 0",
    'fish.PD_fish': 'Part de protéines dans le poisson',
    'fish.PL_fish': 'Part de lipides dans le poisson',
    'fish.P_feed': "Phosphore de l'aliment (g P/g)",
    'fish.P_body': 'Phosphore du poisson (g P/g)',
    'fish.f_ash_feed': "Cendres de l'aliment",
    'fish.f_C_feed': "Carbone de l'aliment (g C/g)",
    'fish.T_min': 'Température minimale du tilapia (°C)',
    'fish.T_opt': 'Température optimale du tilapia (°C)',
    'fish.T_max': 'Température maximale du tilapia (°C)',
    'fish.b_T': 'Forme de la courbe de température (côté froid)',
    'fish.b_T_high': 'Forme de la courbe de température (côté chaud)',
    'fish.q10_maint': "Effet de la température sur l'entretien (Q10) : 1,8 = 80 % de plus pour 10 °C de plus",
    'fish.t_ref_maint': "Température de référence de l'entretien (°C)",
    'fish.e_maint_ft_on': 'Entretien modulé par la courbe de croissance (à laisser sur off : q10_maint règle déjà la température)',
    'fish.ed_inc_const': "Énergie du gain (kJ/g). Défaut 6,3 ; plage de la littérature 6,0 "
                         "(Xie et al. 1997) à 6,8 (Lupatsch et al. 2010). 0 = ancienne droite "
                         "a_ED + 2·b_ED·W, sans source",
    'fish.ne_cp': 'Énergie nette des protéines (kJ/g), mode énergie nette',
    'fish.ne_fat': 'Énergie nette des lipides (kJ/g)',
    'fish.ne_starch': "Énergie nette de l'amidon (kJ/g)",
    'fish.ne_nsp': 'Énergie nette des fibres (kJ/g)',
    'fish.starch_frac_nfe': "Part d'amidon dans l'extractif non azoté",
    'fish.ADC_Starch': "Digestibilité de l'amidon",
    'fish.ADC_NSP': 'Digestibilité des fibres',
    'fish.fhp_ref': 'Production de chaleur à jeun de référence',
    'fish.q10_fhp': 'Effet de la température sur la chaleur à jeun (Q10)',
    'fish.t_ref_fhp': 'Température de référence de la chaleur à jeun (°C)',
    'fish.fat_pellet': "Lipides de l'aliment",
    'fish.carb_pellet': "Glucides de l'aliment ; négatif = calculés par différence",
    'fish.fiber_pellet': "Fibres de l'aliment",
    'fish.moisture_pellet': "Humidité de l'aliment",
    'fish.ADC_Fat_pellet': 'Digestibilité des lipides',
    'fish.ADC_Carb_pellet': 'Digestibilité des glucides',
    'fish.DO_crit': 'O2 en dessous duquel le poisson cesse de manger et souffre (mg/L)',
    'fish.DO_ref': "O2 au-dessus duquel l'appétit est complet (mg/L)",
    'fish.K_DO': "Forme de l'effet de l'O2 sur l'appétit",
    'fish.K_I_UIA': "Inhibition de l'appétit par l'ammoniac libre (mg N/L)",
    'fish.TSS_gill_scale': "Vitesse de la perte d'appétit au-delà de TSS_gill_crit",
    'fish.n_hill_tox': 'Forme des effets toxiques',
    'fish.b_Z': 'Baisse de la mortalité de fond avec le poids',
    'fish.Z_anoxie_max': "Mortalité quand il n'y a plus d'oxygène (1/j)",
    'fish.O2_anoxie': "Oxygène sous lequel les poissons meurent en quelques heures (mg/L)",
    'fish.Z_o2_max': "Mortalité maximale due au manque d'O2 (1/j)",
    'fish.Z_tox_max': 'Mortalité maximale due aux toxiques (1/j)',
    'fish.UIA_crit_mort': 'Ammoniac libre mortel (mg N/L)',
    'fish.NO2_crit_mort': 'Nitrite mortel (mg N/L)',
    'fish.H2S_crit_mort': 'H2S libre mortel (mg S/L)',
    'fish.f_uree_basal': "Part de l'azote excrété en urée (normale)",
    'fish.f_uree_max': 'Part supplémentaire en urée sous stress ammoniac',
    'fish.UIA_50': "Ammoniac libre qui donne la moitié du surplus d'urée",
    'fish.meals_per_day': 'Nombre de repas par jour ; 0 = selon le poids',
    'fish.meal_hours': 'Heures des repas',
    'fish.meal_dur_h': "Durée d'un repas (h)",
    'fish.k_gut_d': "Vitesse de vidange de l'intestin (1/j)",
    'fish.q10_gut': 'Effet de la température sur la digestion (Q10)',
    'fish.t_ref_gut': 'Température de référence de la digestion (°C)',
    'fish.V_filt_max': "Filtration maximale d'eau pour brouter le floc (L par heure et par g^b_pump) ; sans effet mesuré",
    'fish.b_pump': 'Filtration : exposant du poids',
    'fish.a_ES': 'Écartement des branchiospines : coefficient (µm)',
    'fish.b_ES': 'Écartement des branchiospines : exposant du poids',
    'fish.k_sieving': 'Netteté du tamisage du floc par les branchies',
    'fish.d_floc_um': 'Taille des flocs (µm)',
    'fish.eta_mucus': 'Capture du floc par le mucus',
    'fish.eta_max_vis': 'Capture visuelle maximale du floc (petits poissons)',
    'fish.W_vis': 'Poids au-delà duquel la capture visuelle disparaît (g)',
    'fish.R_stom_max': "Plafond de remplissage de l'estomac (g d'aliment/g de poisson)",
    'fish.f_floc_diet_max': 'Floc mangé au maximum, en part de la ration complète ; à caler (point 8). '
                            'Plage littérature : 0,15 à 0,6 (calcul approché). '
                            'Attention : 0 = aucun plafond (floc illimité), pas « sans floc »',
    'fish.edibilite_ALG': 'Part des algues consommable',
    'fish.K_refuge_ALG': "Concentration d'algues sous laquelle elles échappent au broutage",
    'fish.k_comp_grazing': 'Broutage compensatoire quand la ration est réduite',
    'fish.GE_floc': 'Énergie brute du floc (kJ/g)',
    'fish.f_prot_floc': 'Part de protéines du floc assimilable',
    'fish.prot_floc_max': 'Protéines du floc mangé, au maximum (g/g de matière sèche) ; 0 = pas de limite',
    'fish.ADC_DM_H': 'Digestibilité de la matière des bactéries',
    'fish.ADC_DM_ALG': 'Digestibilité de la matière des algues',
    'fish.ADC_DM_S': 'Digestibilité de la matière du substrat',
    'fish.ADC_DM_EPS': 'Digestibilité de la matière des EPS',
    'fish.ADC_E_H': "Digestibilité de l'énergie des bactéries",
    'fish.ADC_E_ALG': "Digestibilité de l'énergie des algues",
    'fish.ADC_E_S': "Digestibilité de l'énergie du substrat",
    'fish.ADC_E_EPS': "Digestibilité de l'énergie des EPS",
    'fish.ADC_P_H': 'Digestibilité des protéines des bactéries',
    'fish.ADC_P_ALG': 'Digestibilité des protéines des algues',
    'fish.ADC_P_S': 'Digestibilité des protéines du substrat',
    'fish.ADC_P_EPS': 'Digestibilité des protéines des EPS',
    'fish.conv_COD_VSS': 'Conversion DCO → matière volatile',
    'fish.conv_COD_MS': 'Conversion DCO → matière sèche',
    'fish.xmin_on': 'Compter la matière minérale dans les MES',
    'fish.fasting_catab_on': 'Le poisson puise dans ses réserves à jeun',
    'fish.feed_plan_on': 'Ration et protéines suivent la table selon le poids',
    'fish.ration_const': 'Ration fixe si feed_plan_on = off (g/g de poisson/j)',
    'fish.cp_const': 'Protéines fixes si feed_plan_on = off',
    'fish.cp_scale': 'Multiplie les protéines de la table (1 = table)',
    'feeds (par aliment).name': "Nom de l'aliment",
    'feeds (par aliment).cp': 'Protéines (g/g)',
    'feeds (par aliment).f_C': 'Carbone (g C/g)',
    'feeds (par aliment).f_ash': 'Cendres (g/g)',
    'feeds (par aliment).ADC_DM': 'Digestibilité de la matière sèche',
    'feeds (par aliment).ADC_P': 'Digestibilité des protéines',
    'feeds (par aliment).price_per_kg': 'Prix (monnaie du compte/kg)',
    'feeds (par aliment).w_max_g': "Poids de poisson jusqu'auquel cet aliment est servi (g)",
    'feeds (par aliment).fat': 'Lipides (g/g)',
    'feeds (par aliment).fiber': 'Fibres (g/g)',
    'feeds (par aliment).moisture': 'Humidité (g/g)',
    'feeds (par aliment).ADC_Fat': 'Digestibilité des lipides',
    'feeds (par aliment).ADC_Carb': 'Digestibilité des glucides',
    'pilot.enabled': 'Pilote automatique actif',
    'pilot.do_margin_ff': "Marge d'O2 ajoutée en cas de H2S ou de CO2 élevé (mg/L)",
    'pilot.carbon_tss_cutoff': 'Part de la MES cible au-delà de laquelle le carbone est réduit (jusqu’à 0 à tss_gill_alert)',
    'pilot.feed_frac_base': 'Ration de base du pilote (part de la table)',
    'pilot.feed_frac_min': 'Ration minimale du pilote',
    'pilot.fcr_target_max': 'FCR au-delà duquel le diagnostic alerte',
    'pilot.uia_alert': 'Ammoniac libre qui fait couper la ration (mg N/L)',
    'pilot.dens_limit_frac': 'Seuil de limitation par la densité dans le diagnostic',
    'pilot.floc_rich_threshold': 'Floc au-delà duquel la ration est réduite (g/m³)',
    'pilot.uia_alert_diag': "Ammoniac libre d'alerte du diagnostic (mg N/L)",
    'pilot.ph_min_alert': "pH minimal d'alerte",
    'pilot.ph_max_alert': "pH maximal d'alerte",
    'eco.fish_per_kg': 'Prix de vente du poisson (/kg)',
    'eco.feed_per_kg': "Prix de l'aliment (/kg) si l'aliment n'a pas son propre prix",
    'eco.molasses_per_kg': 'Prix de la mélasse (/kg)',
    'eco.wheat_flour_per_kg': 'Prix de la farine de blé (/kg)',
    'eco.wheat_bran_per_kg': 'Prix du son de blé (/kg)',
    'eco.rice_bran_per_kg': 'Prix du son de riz (/kg)',
    'eco.alk_per_kg': 'Prix du NaHCO3 (/kg)',
    'eco.kwh': "Prix de l'électricité (/kWh)",
    'eco.water_per_m3': "Prix de l'eau (/m³)",
    'eco.sae_kgO2_kWh': "Rendement de l'aérateur (kg O2/kWh)",
    'eco.salt_per_kg': 'Prix du sel (/kg)',
    'eco.phosphorus_per_kg': 'Prix du phosphore ajouté (/kg de P)',
    'eco.probiotic_per_kg': 'Prix du probiotique (/kg de produit)',
    'eco.probiotic_g_m3': 'Dose de probiotique (g de produit/m³ par apport)',
    'eco.probiotic_interval_j': 'Probiotique : jours entre deux apports',
    'farm_checks.dead_zones_observed': 'Zones mortes visibles dans le bassin',
    'farm_checks.generator_ats_ok': 'Groupe électrogène et inverseur fonctionnels',
    'farm_checks.backup_o2_ok': 'O2 de secours disponible',
    'farm_checks.probes_calibrated_ok': 'Sondes pH/O2 étalonnées',
    'farm_checks.raw_water_chlorine_mg_l': "Chlore dans l'eau brute (mg/L)",
    'farm_checks.liner_leak_suspected': 'Fuite de la géomembrane suspectée',
    'farm_checks.rotten_egg_odor': "Odeur d'œuf pourri (H2S)",
    'farm_checks.heavy_white_foam': 'Mousse blanche épaisse',
    'farm_checks.filamentous_bulking': 'Bactéries filamenteuses au microscope',
    'farm_checks.abnormal_swimming_or_piping': 'Nage anormale ou poissons en surface',
    'farm_checks.exophthalmia_or_ulcers': 'Yeux exorbités ou ulcères',
    'farm_checks.pale_or_brown_gills': 'Branchies pâles ou brunes',
    'farm_checks.parasites_on_smear': 'Parasites au frottis',
    'farm_checks.biosecurity_breach': 'Rupture de biosécurité',
    'farm_checks.feed_mold_or_rancid': 'Aliment moisi ou rance',
    'farm_checks.size_cv_pct': 'Hétérogénéité des tailles (CV %)',
    'farm_checks.off_flavor_geosmin': 'Goût de terre (géosmine)',
    'farm_checks.extra_notes': 'Notes libres',
}


_RE_LIGNE = re.compile(r"^\s{4}(\w+)\s*:\s*[^=]+?(?:=\s*(.+?))?\s*(?:#\s*(.*))?$")


def _commentaires(cls: type) -> dict[str, str]:
    """Commentaire de fin de ligne (et lignes de commentaire juste au-dessus) de chaque champ."""
    out: dict[str, str] = {}
    try:
        src = inspect.getsource(cls).splitlines()
    except (OSError, TypeError):
        return out
    au_dessus: list[str] = []
    for ligne in src[1:]:
        brut = ligne.strip()
        if brut.startswith("#"):
            au_dessus.append(brut.lstrip("# ").strip())
            continue
        m = _RE_LIGNE.match(ligne)
        if m and not brut.startswith(("def ", "@", "return")):
            txt = (m.group(3) or "").strip()
            if not txt and au_dessus:
                txt = " ".join(au_dessus)
            out[m.group(1)] = txt
        au_dessus = []
    return out


def _defaut(f) -> Any:
    if f.default is not MISSING:
        return f.default
    if f.default_factory is not MISSING:  # type: ignore[misc]
        return f.default_factory()  # type: ignore[misc]
    return None


def _type_txt(val: Any, f) -> str:
    if isinstance(val, bool):
        return "on/off"
    if isinstance(val, int | float):
        return "nombre"
    if isinstance(val, str):
        return "texte"
    if isinstance(val, tuple):
        return "liste"
    t = str(f.type)
    if "bool" in t:
        return "on/off"
    return "nombre" if ("float" in t or "int" in t) else "autre"


def _fmt(v: Any) -> str:
    if v is None:
        return "—"
    if v == ():
        return "vide"
    if isinstance(v, bool):
        return "on" if v else "off"
    if isinstance(v, float):
        if v == float("inf"):
            return "∞"
        return f"{v:.6g}"
    return str(v)


def parametres() -> list[dict[str, Any]]:
    """Tous les paramètres réglables, avec défaut, plage, source de la plage et effet mesuré."""
    lignes: list[dict[str, Any]] = []
    code = _usage_dans_le_code()
    for groupe, cls in GROUPES.items():
        com = _commentaires(cls)
        inst = cls(name="exemple", cp=0.30) if cls is FeedSpec else cls()
        for f in fields(cls):
            if groupe == "racine" and f.name in _RACINE_EXCLUS:
                continue
            val = getattr(inst, f.name, _defaut(f))
            if is_dataclass(val) or isinstance(val, dict | list):
                continue
            cle = f"{groupe}.{f.name}"
            if cle in _EXCLUS:
                continue
            typ = _type_txt(val, f)
            pmin = pmax = None
            source = ""
            if typ == "on/off":
                source = "on / off"
            elif cle in PLAGES_LITTERATURE:
                pmin, pmax, source = PLAGES_LITTERATURE[cle]
            elif cle in _PLAGES_TABLEAU:
                pmin, pmax = _PLAGES_TABLEAU[cle]
                source = "curseur du tableau de bord"
            elif cle in SENSIBILITE:
                pmin, pmax = SENSIBILITE[cle][:2]
                source = "étude de sensibilité"
            elif f.name == "carbon_source":
                source = "choix : " + ", ".join(sorted(CARBON_SOURCES))
            elif typ == "nombre" and isinstance(val, int | float) and val not in (0, float("inf")):
                pmin, pmax, source = _plage_exploratoire(f.name, float(val))
            sens = SENSIBILITE.get(cle)
            effet = ""
            if sens:
                effet = f"poids {sens[2]:.0f} → {sens[3]:.0f} g ({_fmt(sens[0])} → {_fmt(sens[1])})"
                if sens[4]:
                    effet += f" ; {sens[4]}"
            if cle in _A_CALER:
                role = "à caler sur mesures"
            elif cle in _CONDUITE or groupe in ("eco", "farm_checks", "feeds (par aliment)"):
                role = "conduite / saisie"
            elif groupe == "pilot":
                role = "pilote et alertes"
            elif typ == "on/off":
                role = "interrupteur de modèle"
            else:
                role = "modèle (expert)"
            # Lu par les équations ? (accès .nom ou clé "nom" ailleurs que dans sa définition)
            utilise = bool(re.search(rf"(\.{f.name}\b|[\"']{f.name}[\"'])", code))
            if groupe == "eco" and f.name.endswith("_per_kg"):
                utilise = True   # prix des sources de carbone lus par getattr(eco, f"{source}_per_kg")
            lignes.append({
                "groupe": groupe, "section": LIBELLE_GROUPE[groupe], "parametre": f.name,
                "cle_yaml": (f.name if groupe == "racine" else
                             f"feeds[i].{f.name}" if groupe.startswith("feeds") else cle),
                "type": typ, "defaut": _fmt(val), "plage_min": _fmt(pmin), "plage_max": _fmt(pmax),
                "source_plage": source, "role": role, "effet_mesure": effet,
                "description": com.get(f.name, "") or DESCRIPTIONS.get(cle, ""),
                "utilise": "oui" if utilise else "NON (sans effet)",
            })
    return lignes


# Dispositifs activables dans le YAML (en plus des paramètres on/off des classes).
DISPOSITIFS: list[dict[str, str]] = [
    {"nom": "Pilote automatique", "yaml": "pilot: {enabled: true}", "defaut": "on",
     "effet": "Ajuste en continu la ration, le carbone et la consigne O2.",
     "interet": "Off = conduite fixe, sert de témoin pour mesurer l'apport du pilote."},
    {"nom": "Ration intelligente (coupures de stress)", "yaml": "pilot: {smart_feed_on: true}",
     "defaut": "on",
     "effet": "Coupe la ration si O2 bas, NH3, NO2, H2S ou MES > tss_gill_alert (500, ou 1,2 × la MES cible si elle est plus haute) ; freine le carbone au-delà de la MES cible.",
     "interet": "Off = aucune coupure, même en crise : montre l'effet du stress seul."},
    {"nom": "Purge des boues", "yaml": "purge: {enabled: true, overrides: {TSS_cible: 400, c_conc: 4.5, interval_d: 1}}",
     "defaut": "on (400)", "effet": "Purge quand les MES dépassent la cible.",
     "interet": "Off = accumulation libre des MES."},
    {"nom": "Échange d'eau sur NO3", "yaml": "exchange: {enabled: true, NO3_cible: 300, interval_d: 7}",
     "defaut": "off", "effet": "Renouvelle l'eau quand le NO3 dépasse la cible.",
     "interet": "Coût de l'eau contre accumulation de NO3."},
    {"nom": "Curage du sédiment", "yaml": "sludge_drain: {enabled: true, target_ms_gMS_m2: 200, interval_d: 7}",
     "defaut": "off", "effet": "Vidange des boues du fond.", "interet": "Risque H2S et dépôts."},
    {"nom": "Salage automatique (Cl-/NO2-)", "yaml": "salt_dosing: {enabled: true, cl_no2_ratio: 8, no2_trigger: 1}",
     "defaut": "off", "effet": "Ajoute du NaCl pour garder Cl-/NO2- au-dessus du ratio.",
     "interet": "Protection contre le nitrite."},
    {"nom": "Alcalinité minimum", "yaml": "alk_dosing: {enabled: true, min: 100, pas: 20}",
     "defaut": "off", "effet": "Ajoute du bicarbonate dès que l'alcalinité titrée passe sous le minimum.",
     "interet": "Tenir le tampon de l'eau, au prix du bicarbonate."},
    {"nom": "Apport de phosphore", "yaml": "po4_dosing: {enabled: true, min: 0.05, target: 0.3}",
     "defaut": "off", "effet": "Remonte le PO4 s'il passe sous le seuil.",
     "interet": "Aliment pauvre en P."},
    {"nom": "Mode d'apport du carbone",
     "yaml": "carbon_dosing: {mode: continu}", "defaut": "tan (seuil 2 mg N/L)",
     "effet": "continu : dosage permanent réglé par le pilote ; quotidien : un apport par jour à "
              "heure_h (méthode d'Avnimelech) ; tan : apport seulement si le TAN contrôlé à "
              "heure_h dépasse tan_seuil mg N/L.",
     "interet": "Comparer le dosage du modèle aux pratiques des fermes (voir REFERENCES.md)."},
    {"nom": "Carbone en impulsions", "yaml": "carbon_interval_d: 3", "defaut": "1 (continu)",
     "effet": "> 1 : carbone apporté tous les N jours au lieu de continu.",
     "interet": "Comparer dosage continu et manuel."},
    {"nom": "Probiotique", "yaml": "bio: {probiotic_interval_d: 15}", "defaut": "0 (off)",
     "effet": "Doses régulières : hétérotrophes plus rapides, mortalité NH3 réduite.",
     "interet": "Tester l'effet probiotique."},
    {"nom": "Panne d'aération", "yaml": "outages: [{start_d: 60, end_d: 60.25, aer_mult: 0}]",
     "defaut": "aucune", "effet": "Coupe (aer_mult 0) ou réduit l'aération entre deux dates.",
     "interet": "Résistance du bassin à une panne."},
    {"nom": "Décanteur latéral", "yaml": "env: {clarifier_on: true}", "defaut": "off",
     "effet": "Retire des MES et dénitrifie.", "interet": "Système avec ou sans décanteur."},
    {"nom": "Sédimentation", "yaml": "env: {sedimentation_on: true}", "defaut": "on",
     "effet": "Les particules tombent au fond.", "interet": "Off = bassin parfaitement brassé."},
    {"nom": "H2S dynamique", "yaml": "env: {h2s_dyn_on: true}", "defaut": "on",
     "effet": "Les boues produisent du H2S.", "interet": "Risque H2S."},
    {"nom": "Ensemencement en floc", "yaml": "Python : run_from_config(cfg, floc_seed_on=False)",
     "defaut": "on", "effet": "Apport de floc les 7 premiers jours.", "interet": "Off = démarrage à froid."},
    {"nom": "Plan d'alimentation (table)", "yaml": "fish: {feed_plan_on: true}", "defaut": "on",
     "effet": "Ration et protéines selon le poids.", "interet": "Off = ration_const / cp_const fixes."},
    {"nom": "Ration selon la température", "yaml": "fish: {ration_ft_on: true}", "defaut": "off",
     "effet": "La ration baisse loin de l'optimum thermique.",
     "interet": "À activer pour toute étude de température."},
    {"nom": "Ration limitée à l'appétit", "yaml": "fish: {ration_appetit_on: true}",
     "defaut": "off (on dans les plans de ferme)",
     "effet": "La ration ne dépasse pas ce que les poissons peuvent manger, perte normale comprise.",
     "interet": "Moins d'aliment perdu dans l'eau froide, trop chaude ou très chargée."},
    {"nom": "Entretien selon la courbe de croissance", "yaml": "fish: {e_maint_ft_on: true}", "defaut": "off",
     "effet": "L'entretien suit aussi la courbe thermique de l'appétit, en plus de q10_maint.",
     "interet": "À laisser sur off : q10_maint suffit pour la température."},
    {"nom": "Énergie nette", "yaml": "fish: {ne_on: true}", "defaut": "off",
     "effet": "Système énergie nette au lieu de l'énergie digestible.",
     "interet": "Alternative scientifique à comparer."},
    {"nom": "Repas discrets", "yaml": "fish: {discrete_meals_on: true, meals_per_day: 0}", "defaut": "on",
     "effet": "Repas à heures fixes : 6 par jour sous 2 g, 5 jusqu'à 30 g, 4 jusqu'à 175 g, puis 3 "
              "(FAO). meals_per_day: 2 à 6 impose un nombre fixe.",
     "interet": "Fréquence des repas."},
    {"nom": "Catabolisme au jeûne", "yaml": "fish: {fasting_catab_on: true}", "defaut": "on",
     "effet": "Le poisson puise dans ses réserves à jeun.", "interet": "Laisser on."},
    {"nom": "Altitude du site", "yaml": "altitude_m: 650", "defaut": "0 (101,325 kPa)",
     "effet": "Fixe la pression, donc les saturations O2/CO2/N2.", "interet": "Adapter au site."},
]

# Actions enregistrées dans res.action_log (kind -> description)
ACTIONS: list[dict[str, str]] = [
    {"kind": "floc_seed", "action": "Ensemencement en floc", "declencheur": "démarrage (7 premiers jours)",
     "quantites": "amount_ms (kg MS)", "reglage": "bio.floc_seed_startup_d ; floc_seed_on"},
    {"kind": "carbon", "action": "Apport de carbone", "declencheur": "continu ou quotidien : TAN excrété × carbon_ratio × carbon_scale du pilote ; "
                                                                  "tan : TAN présent × carbon_ratio × carbon_scale si TAN > seuil",
     "quantites": "amount_gCOD, amount_product_g, source (+ mode, tan_mg_l hors continu)",
     "reglage": "bio.carbon_ratio, carbon_source, carbon_interval_d, carbon_dosing"},
    {"kind": "purge", "action": "Purge des boues", "declencheur": "MES > cible, vérifiée tous les interval_d",
     "quantites": "amount_m3, amount_kg_ms", "reglage": "purge.overrides.TSS_cible, c_conc, interval_d"},
    {"kind": "exchange", "action": "Échange d'eau", "declencheur": "NO3 > cible",
     "quantites": "amount_m3", "reglage": "exchange.NO3_cible, interval_d"},
    {"kind": "sludge_drain", "action": "Curage du sédiment", "declencheur": "charge du fond > cible",
     "quantites": "amount_m3, amount_kg_ms", "reglage": "sludge_drain.*"},
    {"kind": "salt", "action": "Salage", "declencheur": "NO2 > no2_trigger et Cl- < ratio × NO2",
     "quantites": "amount_kg (NaCl)", "reglage": "salt_dosing.*"},
    {"kind": "po4_dose", "action": "Apport de phosphore", "declencheur": "PO4 < min",
     "quantites": "amount_gP", "reglage": "po4_dosing.*"},
    {"kind": "probiotic", "action": "Dose de probiotique", "declencheur": "tous les probiotic_interval_d",
     "quantites": "dose", "reglage": "bio.probiotic_*"},
    {"kind": "outage", "action": "Panne d'aération", "declencheur": "dates du scénario",
     "quantites": "end_d, aer_mult", "reglage": "outages"},
    {"kind": "bicarbonate", "action": "Bicarbonate",
     "declencheur": "pH < pH_cible (total du jour), ou alcalinité titrée < alk_dosing.min",
     "quantites": "amount_kg ; total dans inputs_used['alk_eq']",
     "reglage": "bio.pH_cible, gain_alk_ph ; alk_dosing.*"},
    {"kind": "(continu) pilote", "action": "Ration, O2 visé, carbone autorisé",
     "declencheur": "à chaque pas, selon stress et MES", "quantites": "res.pilot_ts : feed_frac, do_cible, carbon_scale",
     "reglage": "pilot.*"},
]

_UNITES_ETAT = {
    "TAN": "mg N/L", "NO2": "mg N/L", "NO3": "mg N/L", "O2": "mg O2/L", "ALK": "meq/L (modèle, P inclus)",
    "DIC": "g C/m³", "SS": "g DCO/m³", "SMEL": "g DCO/m³", "XH": "g DCO/m³", "XS": "g DCO/m³",
    "XALG": "g DCO/m³", "XAOB": "g DCO/m³", "XNOB": "g DCO/m³", "XI": "g DCO/m³", "N2": "mg N/L",
    "UREA": "mg N/L", "PO4": "mg P/L", "SAL": "g/m³ (pas ppt)", "CL": "mg Cl/L", "XMIN": "g MS/m³",
    "DEPTH": "m", "HOUR": "h", "TEMP": "°C", "XSED": "g DCO/m³", "SO4": "mg S/L", "H2S": "mg S/L",
    "XEPS": "g DCO/m³", "DFLOC": "µm (réservé)", "TAIR": "°C (réservé)", "SOLAR": "W/m² (réservé)",
    "WIND": "m/s (réservé)", "XF": "g DCO/m³",
}


def entrees() -> list[dict[str, str]]:
    """Clés d'état initial du YAML (section init:) avec unité et valeur initiale par défaut."""
    from bftsim3 import run_v2
    y0 = run_v2(duration_d=1.0 / 24.0, record_min=60.0, n_fish=0).y[0]
    out = []
    for cle, st in STATE_NAME_TO_S.items():
        out.append({"cle_yaml": f"init.{cle}", "etat": st.name,
                    "unite": _UNITES_ETAT.get(st.name, ""), "defaut_initial": _fmt(float(y0[int(st)]))})
    for cle, fac in ALK_FIELD_KEYS.items():
        out.append({"cle_yaml": f"init.{cle}", "etat": "ALK (converti)",
                    "unite": "meq/L" if fac == 1.0 else "mg CaCO3/L",
                    "defaut_initial": "— (mesure de terrain, convertie avec le PO4)"})
    return out


SORTIES: list[dict[str, str]] = [
    {"sortie": "fish_stats.w_mean_g", "unite": "g", "sens": "Poids moyen final"},
    {"sortie": "fish_stats.biomass_kg", "unite": "kg", "sens": "Biomasse finale"},
    {"sortie": "fish_stats.survival_pct", "unite": "%", "sens": "Survie"},
    {"sortie": "fish_stats.fcr_eaten", "unite": "—", "sens": "FCR sur l'aliment mangé"},
    {"sortie": "fish_stats.fcr_nominal", "unite": "—", "sens": "FCR sur l'aliment distribué"},
    {"sortie": "fish_stats.fcr_bio", "unite": "—", "sens": "FCR biologique (floc compris)"},
    {"sortie": "fish_stats.feed_kg", "unite": "kg", "sens": "Aliment mangé"},
    {"sortie": "fish_stats.grazed_ms_kg", "unite": "kg MS", "sens": "Floc brouté"},
    {"sortie": "fish_stats.n_excr_mg_kg08_d", "unite": "mg N/kg^0,8/j", "sens": "Azote excrété (TAN + urée)"},
    {"sortie": "fish_stats.ed_inc_kj_g", "unite": "kJ/g", "sens": "Énergie du gain (à comparer à 4–8)"},
    {"sortie": "diagnostic.max_uia_mgN_L", "unite": "mg N/L", "sens": "NH3 libre maximal (alerte 0,08 ; mortalité 0,15)"},
    {"sortie": "diagnostic.max_no2_mgN_L", "unite": "mg N/L", "sens": "Nitrite maximal"},
    {"sortie": "diagnostic.min_o2_mg_L", "unite": "mg/L", "sens": "O2 minimal"},
    {"sortie": "diagnostic.max_h2s_free_mgS_L", "unite": "mg S/L", "sens": "H2S libre maximal"},
    {"sortie": "diagnostic.min_alk_titree_eq_m3", "unite": "meq/L", "sens": "Alcalinité titrée minimale"},
    {"sortie": "diagnostic.dominant_limit", "unite": "—", "sens": "Facteur limitant la croissance le plus souvent"},
    {"sortie": "diagnostic.recommendations", "unite": "texte", "sens": "Alertes et conseils du modèle"},
    {"sortie": "inputs_used.carbon_product_g", "unite": "g", "sens": "Carbone (produit) consommé"},
    {"sortie": "inputs_used.alk_eq", "unite": "eq", "sens": "Alcalinité dosée (× 0,084 = kg NaHCO3)"},
    {"sortie": "inputs_used.kwh_aer", "unite": "kWh", "sens": "Électricité d'aération (majorant)"},
    {"sortie": "inputs_used.water_m3", "unite": "m³", "sens": "Eau utilisée (purge + échange + curage)"},
    {"sortie": "inputs_used.purged_ms_kg", "unite": "kg MS", "sens": "Matière sèche purgée"},
    {"sortie": "inputs_used.salt_added_kg", "unite": "kg", "sens": "Sel ajouté"},
    {"sortie": "economics.net_margin / margin_label", "unite": "monnaie du compte", "sens": "Marge (nette ou sur coûts variables)"},
    {"sortie": "economics.cost_per_kg_fish", "unite": "monnaie du compte/kg", "sens": "Coût par kg de poisson"},
    {"sortie": "action_log", "unite": "liste", "sens": "Toutes les actions datées (voir onglet Actions)"},
    {"sortie": "pilot_ts", "unite": "séries", "sens": "Décisions du pilote dans le temps"},
    {"sortie": "y (états)", "unite": "voir Entrées", "sens": "Les 40 états à chaque pas de sortie"},
    {"sortie": "drift_max", "unite": "—", "sens": "Contrôle de validité : doit rester < 1e-10"},
]


def toutes_les_tables() -> dict[str, list[dict[str, Any]]]:
    return {"parametres": parametres(), "dispositifs": DISPOSITIFS, "actions": ACTIONS,
            "entrees": entrees(), "sorties": SORTIES}


def _export(dossier: str) -> None:
    import csv
    from pathlib import Path
    d = Path(dossier)
    d.mkdir(parents=True, exist_ok=True)
    for nom, lignes in toutes_les_tables().items():
        with (d / f"catalogue_{nom}.csv").open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";")
            w.writeheader()
            w.writerows(lignes)
        print(f"{nom:12s} : {len(lignes):4d} lignes -> {d / f'catalogue_{nom}.csv'}")


if __name__ == "__main__":
    import sys
    _export(sys.argv[1] if len(sys.argv) > 1 else "catalogue")
