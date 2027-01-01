"""Variables qui jouent sur le grossissement : valeur conseillée, plage publiée et références.

Une seule règle : la page « Croissance » ne laisse régler une variable que dans la plage écrite ici,
et une variable sans plage publiée n'est pas réglable (``SANS_PLAGE``). Les plages viennent de
REFERENTIEL_PARAMETRES.md et de REFERENCES.md (n° 32)."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping

from bftsim3 import etudes

# Ce qui a été lu de chaque source : à afficher tel quel, sans le rendre plus solide.
LU = "lu"
RESUME = "résumé de recherche seulement"
REFERENTIEL = "repris du référentiel du projet"

DENSITE = "densite"          # poissons par m³ : devient un nombre de poissons selon le volume

GROUPES: dict[str, str] = {
    "conduite": "Conduite de l'élevage",
    "bassin": "Température et densité",
    "poisson": "Biologie du poisson",
}


@dataclass(frozen=True)
class Source:
    titre: str
    url: str
    lecture: str


@dataclass(frozen=True)
class Variable:
    cle: str                 # ``groupe.nom`` du catalogue, ou DENSITE
    groupe: str
    libelle: str
    conseille: float
    bas: float
    haut: float
    pas: float
    format: str
    plage: str               # d'où viennent les bornes
    pourquoi: str            # d'où vient la valeur conseillée
    sources: tuple[Source, ...]
    choix: tuple[tuple[int, str], ...] = ()   # valeurs permises, si tout l'intervalle ne l'est pas


_BIEN_ETRE = Source("Revue bien-être du tilapia du Nil (2025)",
                    "https://pmc.ncbi.nlm.nih.gov/articles/PMC12089788/", REFERENTIEL)
_RATION = Source("Bambi Langa et al. 2026, ration en biofloc",
                 "https://doi.org/10.1155/are/6748659", LU)
_ARTICLE_1 = Source("Tilapia en biofloc, C/N 10 à 20 (72 à 315 g)",
                    "https://doi.org/10.1590/0001-3765202620250607", LU)
_ARTICLE_4 = Source("Tilapia en biofloc, 50 à 200 poissons/m³ (jusqu'à 250 g)",
                    "https://doi.org/10.1038/s41598-025-28812-x", LU)
_HARGREAVES = Source("Hargreaves 2013, SRAC 4503 (biofloc)",
                     "https://srac.msstate.edu/pdfs/Fact%20Sheets/4503%20Biofloc%20Production"
                     "%20Systems%20for%20Aquaculture.pdf", LU)
_BESOINS = Source("Israeli J. Aquaculture, besoins du tilapia",
                  "https://ija.scholasticahq.com/article/20354.pdf", REFERENTIEL)
_FACTORIEL = Source("Modèle bioénergétique factoriel du tilapia",
                    "https://www.researchgate.net/publication/319991622_Bioenergetics-Based_"
                    "Factorial_Model_to_Determine_Feed_Requirement_and_Waste_Output_of_Tilapia_"
                    "Produced_under_Commercial_Conditions", REFERENTIEL)
_ENTRETIEN_2021 = Source("Aquaculture 533 (2021), énergie et digestibilité",
                         "https://doi.org/10.1016/j.aquaculture.2020.736226", LU)
_OXYGENE = Source("Tran-Duy et al. 2012, oxygène et prise alimentaire",
                  "https://open-science.unesco.org/records/qf7tk-2r933", RESUME)
_MODELE = Source("Référentiel du projet (Cuenco 1985)", "", REFERENTIEL)


VARIABLES: tuple[Variable, ...] = (
    # ---------------------------------------------------------------- conduite
    Variable(
        "pilot.feed_frac_base", "conduite", "Ration (part de la table)", 0.82, 0.75, 1.0, 0.01,
        "%.2f", "En biofloc, une ration réduite de 20 à 25 % est tolérée ; au-delà de 20 à 30 %, "
        "la croissance baisse.",
        "Valeur de l'app, dans la plage. Ce n'est pas un optimum publié : vers 1, le poisson peut "
        "grossir plus, mais il gaspille plus d'aliment.", (_RATION,)),
    Variable(
        "fish.cp_scale", "conduite", "Protéines de l'aliment (× l'étiquette)", 1.0, 0.89, 1.14,
        0.01, "%.2f", "25 à 32 % de protéines en grossissement, rapportés aux 28 % que l'app donne "
        "aux gros poissons (25/28 et 32/28, calcul fait ici).",
        "1 = l'aliment tel qu'il est. Besoins publiés : 40 % sous 20 g, 34 % de 20 à 200 g, 30 % "
        "de 200 à 600 g ; et 29,8 % de 400 à 700 g.",
        (Source("Besoin en protéines selon le poids",
                "https://www.sciencedirect.com/science/article/abs/pii/S0044848609008849",
                REFERENTIEL),
         Source("Besoin en protéines en grossissement, aliment sans farine de poisson",
                "https://www.globalseafood.org/advocate/grow-out-protein-requirements-of-nile-"
                "tilapia-fed-fishmeal-free-diets/", RESUME),
         Source("Al Hafedh 1999, 25 à 45 % de protéines, de 0,5 à 264 g",
                "https://agris.fao.org/search/en/records/65de30adb766d82b18fc8d6d", RESUME))),
    Variable(
        "fish.meals_per_day", "conduite", "Repas par jour", 0, 0, 6, 1, "%d",
        "Selon le poids : 6 repas jusqu'à 1 g, 5 de 2 à 15 g, 4 de 30 à 100 g, 3 dès 175 g "
        "(FAO, élevage intensif). Ou un nombre fixe, de 2 à 6.",
        "Même source que la table de ration de l'app. Les études ne sont pas d'accord entre "
        "elles : 2 repas suffisent chez Nawwab (16 g au départ) et dans un essai d'alevins en "
        "biofloc ; 4 sont meilleurs de 5 à 20 g dans un autre.",
        (Source("FAO, table 26b (Orachunwong et al. 2001)",
                "https://www.fao.org/fileadmin/user_upload/affris/img/Niletilapia_table/table_26.pdf",
                LU),
         Source("Nawwab 1987, thèse, Stirling (passages sur les repas)",
                "https://www.storre.stir.ac.uk/handle/1893/31334", LU),
         Source("Fréquence des repas en biofloc, 5 à 20 g",
                "https://agris.fao.org/search/en/records/685144f253e52c13fc75eabb", RESUME),
         Source("Fréquence des repas en biofloc, alevins (WAS)",
                "https://www.was.org/Meetings/ShowAbstract.aspx?Id=43240", RESUME)),
        choix=((0, "selon le poids"), (2, "2"), (3, "3"), (4, "4"), (5, "5"), (6, "6"))),
    Variable(
        "pilot.target_do", "conduite", "Oxygène visé (mg/L)", 5.0, 5.0, 7.0, 0.25, "%.2f",
        "Plus de 5 mg/L conseillé ; essais réussis de 5,0 à 7,4 mg/L (7 = limite de l'app).",
        "Appétit complet vers 3 mg/L sous 100 g et vers 5,5 mg/L au-dessus de 200 g. Dans l'app, "
        "il est complet à 5 pour tous les poids : viser plus haut coûte de l'électricité sans "
        "gain de poids calculé.", (_BIEN_ETRE, _OXYGENE, _ARTICLE_1, _ARTICLE_4)),
    Variable(
        "racine.purge_tss_cible", "conduite", "MES maximum avant purge (mg/L)", 400, 200, 500, 10,
        "%d", "200 à 500 mg/L conseillés pour le tilapia en biofloc.",
        "Au milieu de la plage de 300 à 500 mg/L donnée pour le tilapia. Trop bas, il y a moins "
        "de floc à manger ; trop haut, les branchies sont gênées.", (_HARGREAVES, _ARTICLE_4)),
    Variable(
        "bio.carbon_ratio", "conduite", "Carbone apporté (g DCO/g N)", 16.14, 15.0, 17.0, 0.01,
        "%.2f", "15,2 g de glucides par g d'azote, soit 15 à 17 g de DCO.",
        "15,17 g de glucides × 1,063 g DCO/g (Ebeling 2006). Effet indirect : il change l'eau et "
        "le floc à manger.",
        (Source("Ebeling et al. 2006, stœchiométrie",
                "https://www.aesweb.org/presentations/biofloc/lasvegas2006/Review%20of%20"
                "autotrophic%20and%20heterotrophic%20bacterial%20control%20of%20ammonia-nitrogen"
                "%20in%20zero-exchange%20production%20systems-%20stoichiometry%20and%20"
                "experimental%20verification.pdf", REFERENTIEL),)),
    # ---------------------------------------------------------------- bassin
    Variable(
        "racine.t_c", "bassin", "Température de l'eau (°C)", 28.5, 26.0, 32.0, 0.5, "%.1f",
        "Bonne croissance de 26 à 32 °C, pic publié vers 30 °C.",
        "Pic d'appétit du modèle (28,5 °C). De 28 à 32 °C, les essais donnent des poids proches, "
        "sur des poissons de moins de 140 g.",
        (_BIEN_ETRE,
         Source("Likongwe et al. 1996, 24 à 32 °C",
                "https://ecowin.org/pdf/documents/Likongwe%201996%20effect%20of%20water%20"
                "temperature%20and%20salinity%20of%20tilapia%20growth.pdf", LU),
         Source("Workagegn, 24 à 34 °C",
                "https://thefishsite.com/articles/evaluation-of-growth-performance-feed-"
                "utilization-efficiency-and-survival-rate-of-juvenile-nile-tilapia-reared-at-"
                "different-water-temperature", LU))),
    Variable(
        DENSITE, "bassin", "Densité (poissons/m³)", 50, 33, 100, 1, "%d",
        "33 par m³ (optimum économique) à 100 par m³ (meilleur poids individuel d'un essai à 100, "
        "150 et 200, de 11,5 g et sur 90 jours).",
        "50 par m³ en grossissement dans un essai en biofloc. Plus de poissons = plus de kilos, "
        "mais des poissons plus petits.",
        (Source("Bassins tropicaux, optimum économique",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC3433476/", REFERENTIEL),
         _ARTICLE_1, _ARTICLE_4,
         Source("Tilapia en biofloc à 100, 150 et 200 poissons/m³",
                "https://agris.fao.org/search/en/records/66263039d3a67e33644240c5", RESUME))),
    # ---------------------------------------------------------------- poisson
    Variable(
        "fish.a_E", "poisson", "Énergie d'entretien (kJ/g⁰·⁸/j)", 0.28, 0.22, 0.35, 0.005, "%.3f",
        "56 à 89 kJ/kg⁰·⁸/j sur 8 essais, soit 0,22 à 0,35 dans l'unité de l'app.",
        "Moyenne des 8 essais : 71 kJ/kg⁰·⁸/j.",
        (Source("Schrama et al. 2018, 8 essais de tilapia",
                "https://doi.org/10.1017/S0007114518000259", LU), _ENTRETIEN_2021)),
    Variable(
        "fish.q10_maint", "poisson", "Effet de la chaleur sur l'entretien (Q10)", 1.8, 1.5, 2.0,
        0.05, "%.2f", "1,5 à 2,0 de 25 à 35 °C.", "1,84 (croissance) et 1,79 (oxygène au repos).",
        (Source("Température et énergie, Wageningen", "https://edepot.wur.nl/634101", RESUME),
         Source("J. Thermal Biology 2022", "https://doi.org/10.1016/j.jtherbio.2022.103206",
                RESUME))),
    Variable(
        "fish.k_g", "poisson", "Efficacité de l'énergie", 0.64, 0.61, 0.68, 0.01, "%.2f",
        "0,61 à 0,68.", "Une thèse lue mesure 0,645 avec de l'amidon.", (_FACTORIEL,)),
    Variable(
        "fish.k_p", "poisson", "Efficacité de la protéine", 0.54, 0.40, 0.55, 0.01, "%.2f",
        "0,40 à 0,55 ; elle dépend du rapport protéine/énergie de l'aliment.",
        "0,53 en biofloc dans le référentiel ; 0,50 et 0,53 calculés sur un article lu.",
        (_ENTRETIEN_2021, _FACTORIEL, _BESOINS)),
    Variable(
        "fish.ed_inc_const", "poisson", "Énergie dans 1 g de poisson (kJ/g)", 6.3, 6.0, 6.8, 0.1,
        "%.1f", "6,0 à 6,8 (Xie 1997 ; Lupatsch 2010).",
        "6,2 à 6,4 chez Nawwab 1987 ; moyenne de 6,7 dans une autre étude. Un article lu donne plus : 7,2 à 8,1.",
        (_BESOINS, _ENTRETIEN_2021)),
    Variable(
        "fish.PD_fish", "poisson", "Protéines dans 1 g de poisson", 0.15, 0.142, 0.167, 0.001,
        "%.3f", "0,138 + 0,000037 × poids, soit 0,142 à 100 g ; jusqu'à 0,167 dans une autre étude.",
        "0,149 à 0,163 publié ; 0,151 à 0,153 dans un article lu ; 0,166 à 0,187 chez Nawwab 1987.",
        (Source("Composition du tilapia en cages selon le poids",
                "https://www.researchgate.net/publication/276156794_Length-weight_relationship_"
                "and_prediction_equations_of_body_composition_for_growing-finishing_cage-farmed_"
                "Nile_tilapia", REFERENTIEL), _BESOINS, _ENTRETIEN_2021)),
    Variable(
        "fish.ADC_P_pellet", "poisson", "Protéine digérée (part)", 0.88, 0.84, 0.91, 0.01, "%.2f",
        "0,84 à 0,91 selon l'ingrédient.", "0,880 à 0,916 mesuré dans un article lu.",
        (Source("Digestibilité des ingrédients, tilapia du Nil",
                "https://www.sciencedirect.com/science/article/abs/pii/S0044848604007148",
                REFERENTIEL),
         Source("Animals 2020, protéine digérée", "https://doi.org/10.3390/ani10101724", LU))),
    Variable(
        "fish.a_F", "poisson", "Appétit maximal : coefficient", 0.125, 0.10, 0.15, 0.005, "%.3f",
        "0,10 à 0,15.", "Joue surtout au-dessus de 280 g : plus petit, l'app suit la courbe "
        "mesurée par Nawwab (9,0 % du poids par jour à 10 g, 2,4 % à 200 g). Va avec l'exposant "
        "ci-dessous.",
        (_MODELE, Source("Nawwab 1987, thèse, Stirling",
                         "https://www.storre.stir.ac.uk/handle/1893/31334", LU))),
    Variable(
        "fish.b_F", "poisson", "Appétit maximal : exposant du poids", 0.68, 0.65, 0.75, 0.01,
        "%.2f", "0,65 à 0,75.", "0,65 dans une étude, de la larve à 700 g.",
        (_MODELE, Source("Nawwab 1987, thèse, Stirling",
                         "https://www.storre.stir.ac.uk/handle/1893/31334", LU))),
    Variable(
        "fish.T_opt", "poisson", "Température du meilleur appétit (°C)", 28.5, 27.0, 30.0, 0.5,
        "%.1f", "27 à 30 °C.", "Un article lu donne 26 à 30 °C.",
        (_MODELE, _BIEN_ETRE, _ARTICLE_1)),
    Variable(
        "fish.DO_ref", "poisson", "Oxygène de l'appétit complet (mg/L)", 5.0, 3.0, 5.5, 0.25,
        "%.2f", "3 mg/L sous 100 g, 5,5 mg/L au-dessus de 200 g.",
        "Valeur de l'app, la même à tous les poids.", (_OXYGENE,)),
    Variable(
        "fish.DO_crit", "poisson", "Oxygène où le poisson cesse de manger (mg/L)", 1.2, 0.7, 1.6,
        0.1, "%.1f", "0,7 à 1,6 mg/L : gêne forte puis mort.", "Valeur de l'app, dans la plage.",
        (_BIEN_ETRE,)),
    Variable(
        "fish.TSS_gill_crit", "poisson", "MES qui gênent les branchies (mg/L)", 500, 200, 500, 10,
        "%d", "200 à 500 mg/L conseillés ; gêne possible dès 220 à 250.",
        "Haut de la plage conseillée.", (_HARGREAVES,)),
    Variable(
        "fish.K_I_UIA", "poisson", "Ammoniac libre qui réduit l'appétit (mg N/L)", 0.10, 0.068,
        0.144, 0.002, "%.3f", "Aucun effet à 0,068 ; croissance réduite à 0,144.",
        "Entre les deux doses de l'étude.",
        (Source("El-Shafai et al. 2004, NH₃ chronique",
                "https://ui.adsabs.harvard.edu/abs/2004Aquac.232..117E/abstract", RESUME),)),
)

# Elles jouent aussi sur la croissance, mais rien de publié ne borne ce réglage-là.
SANS_PLAGE: dict[str, str] = {
    "bio.k_La_20": "Capacité d'aération : dépend de votre aérateur (fiche du vendeur ou mesure).",
    "fish.b_T_high": "Perte d'appétit en eau chaude : calée sur trois essais, pas publiée.",
    "fish.DENS_50": "Densité qui réduit l'appétit de moitié : ordre de grandeur, aucun article ne "
                    "la donne.",
    "fish.K_I_NO2": "Nitrite qui réduit l'appétit : on ne trouve que des doses mortelles.",
    "fish.K_I_H2S": "H₂S qui réduit l'appétit : on ne trouve que des doses mortelles.",
    "fish.R_stom_max": "Plafond de remplissage de l'estomac : le plus gros repas est mesuré à "
                       "partir de 10 g seulement, et la valeur publiée bloque les alevins.",
    "fish.f_floc_diet_max": "Floc mangé au maximum : les études mesurent la part d'azote venue du "
                            "floc, pas la part de la ration.",
}


def valeur_scenario(params: Mapping[str, Any], var: Variable) -> float:
    """Valeur actuelle dans le scénario ; NaN si le réglage est éteint (pas de purge)."""
    if var.cle != DENSITE:
        return etudes.valeur_base(params, var.cle)
    return (etudes.valeur_base(params, "racine.n_fish")
            / etudes.valeur_base(params, "racine.volume_m3"))


def controler(valeurs: Mapping[str, float]) -> list[str]:
    """Erreurs de saisie : variable inconnue ou valeur hors de la plage publiée."""
    par_cle = {v.cle: v for v in VARIABLES}
    out = []
    for cle, x in valeurs.items():
        v = par_cle.get(cle)
        if v is None:
            out.append(f"{cle} : aucune plage publiée, réglage impossible ici")
        elif v.choix and x not in [c for c, _ in v.choix]:
            out.append(f"{v.libelle} : {x:g} n'est pas permis ; choix : "
                       + ", ".join(nom for _, nom in v.choix))
        elif not (math.isfinite(x) and v.bas - 1e-9 <= x <= v.haut + 1e-9):
            out.append(f"{v.libelle} : {x:g} est hors de la plage publiée, {v.bas:g} à {v.haut:g}")
    return out


def changements(params: Mapping[str, Any], valeurs: Mapping[str, float]) -> dict[str, float]:
    """Ce que ces valeurs changent dans le scénario, en clés du catalogue. Une valeur égale à celle
    du scénario n'y est pas : l'écrire toucherait aussi la composition de ses aliments."""
    erreurs = controler(valeurs)
    if erreurs:
        raise ValueError(" ; ".join(erreurs))
    out: dict[str, float] = {}
    for v in VARIABLES:
        if v.cle not in valeurs:
            continue
        x = float(valeurs[v.cle])
        if math.isclose(x, valeur_scenario(params, v), rel_tol=1e-9, abs_tol=1e-12):
            continue
        if v.cle == DENSITE:
            out["racine.n_fish"] = float(round(x * etudes.valeur_base(params, "racine.volume_m3")))
        else:
            out[v.cle] = x
    return out


def appliquer(params: Mapping[str, Any], valeurs: Mapping[str, float]) -> dict[str, Any]:
    """Copie du scénario avec ces valeurs, contrôlées ; le scénario reçu n'est pas modifié."""
    return etudes.appliquer(params, changements(params, valeurs))
