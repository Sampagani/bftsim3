"""Comparaison simplifiée de systèmes d'élevage : biofloc (scénario calculé), RAS et étangs.

Ce n'est pas une simulation : chaque système est rempli à sa densité permise (valeurs tirées
de la littérature, voir REFERENTIEL_RAS_ETANG.md) et l'on calcule seulement le rendement et
les entrées (aliment, électricité, eau). Le biofloc reprend le résultat du moteur tel quel.

Chaque paramètre a trois valeurs (bas, central, haut). Le résultat central utilise les valeurs
centrales ; la fourchette est le minimum et le maximum obtenus avec toutes les valeurs basses
puis toutes les valeurs hautes.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

G = 9.81
M3_PAR_HA = 10_000.0        # m² par hectare

SYSTEMES = ("biofloc", "ras_aere", "ras_non_aere", "etang_aere", "etang_non_aere")
NOMS = {
    "biofloc": "Biofloc (scénario calculé)",
    "ras_aere": "RAS aéré",
    "ras_non_aere": "RAS non aéré",
    "etang_aere": "Étang aéré",
    "etang_non_aere": "Étang ouvert non aéré",
}

# (bas, central, haut) ; unité dans le libellé. Sources : REFERENTIEL_RAS_ETANG.md et SOURCES_HYP.
Plage = tuple[float, float, float]


@dataclass
class Hypotheses:
    # Densité permise à la récolte
    dens_ras_aere: Plage = (32.0, 37.0, 46.0)          # kg/m³
    dens_ras_non_aere: Plage = (10.0, 15.0, 20.0)      # kg/m³
    rdt_etang_aere: Plage = (9.6, 15.1, 20.0)          # t/ha par cycle
    rdt_etang_non_aere: Plage = (5.8, 6.5, 10.2)       # t/ha par cycle
    profondeur_etang: Plage = (1.2, 1.2, 1.2)          # m (hypothèse fixe)
    # Survie
    surv_ras_aere: Plage = (0.89, 0.92, 0.96)
    surv_ras_non_aere: Plage = (0.89, 0.92, 0.96)
    surv_etang_aere: Plage = (0.91, 0.95, 0.97)
    surv_etang_non_aere: Plage = (0.87, 0.92, 0.98)
    # Électricité RAS
    debit_l_min_par_kg_j: Plage = (42.0, 63.0, 84.0)   # débit de recirculation par kg d'aliment/jour
    hauteur_pompe_m: Plage = (3.0, 3.0, 8.0)
    rendement_pompe: Plage = (0.70, 0.65, 0.55)        # bas = meilleur rendement (moins de kWh)
    o2_par_kg_aliment: Plage = (0.3, 0.5, 0.75)        # kg O₂ par kg d'aliment (poissons + biofiltre)
    kg_o2_par_kwh: Plage = (1.8, 1.2, 0.6)             # diffuseurs à faible profondeur
    # Électricité étang
    aerateur_kw_ha: Plage = (1.84, 3.7, 5.5)           # 1 à 3 ch par acre
    aerateur_h_j: Plage = (3.0, 4.5, 9.0)
    hauteur_pompage_etang_m: Plage = (3.0, 5.0, 10.0)
    # Eau
    eau_neuve_ras: Plage = (0.02, 0.05, 0.10)          # part du volume par jour
    evaporation_mm_j: Plage = (3.0, 5.0, 7.0)          # évaporation de l'étang (bac classe A × 0,75)
    infiltration_mm_j: Plage = (1.25, 2.5, 10.0)
    renouvellement_etang: Plage = (0.0, 0.01, 0.03)    # part du volume par jour

    def valeurs(self, k: int) -> dict[str, float]:
        """k = 0 bas, 1 central, 2 haut."""
        return {nom: v[k] for nom, v in self.__dict__.items()}


LIBELLES_HYP = {
    "dens_ras_aere": "RAS aéré : densité à la récolte (kg/m³)",
    "dens_ras_non_aere": "RAS non aéré : densité à la récolte (kg/m³)",
    "rdt_etang_aere": "Étang aéré : rendement par cycle (t/ha)",
    "rdt_etang_non_aere": "Étang non aéré : rendement par cycle (t/ha)",
    "profondeur_etang": "Étang : profondeur moyenne (m)",
    "surv_ras_aere": "RAS aéré : survie",
    "surv_ras_non_aere": "RAS non aéré : survie",
    "surv_etang_aere": "Étang aéré : survie",
    "surv_etang_non_aere": "Étang non aéré : survie",
    "debit_l_min_par_kg_j": "RAS : débit de recirculation (L/min par kg d'aliment donné par jour)",
    "hauteur_pompe_m": "RAS : hauteur de pompage (m)",
    "rendement_pompe": "Rendement des pompes",
    "o2_par_kg_aliment": "RAS aéré : oxygène consommé (kg O₂ par kg d'aliment)",
    "kg_o2_par_kwh": "RAS aéré : oxygène apporté par kWh (kg O₂/kWh)",
    "aerateur_kw_ha": "Étang aéré : puissance des aérateurs (kW/ha)",
    "aerateur_h_j": "Étang aéré : heures d'aération par jour",
    "hauteur_pompage_etang_m": "Étang : hauteur de pompage de l'eau (m)",
    "eau_neuve_ras": "RAS : eau neuve par jour (part du volume)",
    "evaporation_mm_j": "Étang : évaporation (mm/jour)",
    "infiltration_mm_j": "Étang : infiltration (mm/jour)",
    "renouvellement_etang": "Étang : renouvellement d'eau (part du volume par jour)",
}

# D'où vient chaque hypothèse. « Hypothèse » = pas de valeur publiée trouvée : à régler soi-même.
SOURCES_HYP = {
    "dens_ras_aere": "Gullian-Klanian et Arámburu-Adame 2013 (37,1 à 46,4 kg/m³) ; Kim et al. 2020 "
                     "(environ 32 kg/m³ à 894 g).",
    "dens_ras_non_aere": "Hypothèse : aucun RAS sans aération n'a été trouvé dans la littérature.",
    "rdt_etang_aere": "Sultana et al. 2017 (9,6 t/ha en 100 j) ; Roy et al. 2026 (15,1 t/ha en 120 j, "
                      "aération de surface) ; El-Sayed 2013, FAO (15 à 20 t/ha, étangs intensifs d'Égypte).",
    "rdt_etang_non_aere": "Salger et al. 2020 (5,8 à 6,6 t/ha) ; Sultana et al. 2017 (6,5 t/ha) ; "
                          "Roy et al. 2026 (10,2 t/ha, 10 poissons/m²).",
    "profondeur_etang": "Hypothèse ; les études citées ont 1 à 1,56 m d'eau.",
    "surv_ras_aere": "Gullian-Klanian 2013 (89,5 à 93,6 %) ; Sri-uam 2016 (91 %) ; Kim 2020 (96 %).",
    "surv_ras_non_aere": "Mêmes valeurs que le RAS aéré (pas d'étude sans aération).",
    "surv_etang_aere": "Roy et al. 2026 (90,8 à 96,9 %).",
    "surv_etang_non_aere": "Bahnasawy 2003 (87 %) ; Roy 2026 (92,3 %) ; Salger 2020 (97,7 %).",
    "debit_l_min_par_kg_j": "SRAC 453 (Malone 2013) : 42 à 84 L/min par kg d'aliment par jour.",
    "hauteur_pompe_m": "SRAC 453 : environ 3 m dans les RAS récents, 8 m dans les anciens.",
    "rendement_pompe": "Hypothèse (rendement courant d'une pompe centrifuge).",
    "o2_par_kg_aliment": "SRAC 451 (Masser, Rakocy, Losordo) : 0,3 à 0,75 kg O₂ par kg d'aliment.",
    "kg_o2_par_kwh": "SRAC 3700 (Tucker 2005) : diffuseurs à 1 m de fond, 1 à 3 lb O₂/ch·h "
                     "= 0,6 à 1,8 kg O₂/kWh.",
    "aerateur_kw_ha": "SRAC 3700 : 1 à 3 ch par acre couramment = 1,84 à 5,5 kW/ha.",
    "aerateur_h_j": "SRAC 3700 : 500 à 1 000 h par saison, soit 3 à 6 h par jour ; Sultana 2017 : 9 h.",
    "hauteur_pompage_etang_m": "Hypothèse (dépend du puits ou du canal).",
    "eau_neuve_ras": "Gullian-Klanian 2013 : 2,1 % par jour ; SRAC 452 : 5 à 10 % par jour.",
    "evaporation_mm_j": "FAO (manuel de formation, eau des étangs) : évaporation du bac classe A × 0,75. "
                        "Mettre la valeur de la station météo locale.",
    "infiltration_mm_j": "FAO (même manuel) : argile 1,25 à 10 mm/jour ; limon tassé 2 à 3 mm/jour.",
    "renouvellement_etang": "Hypothèse : les études citées ne font qu'un appoint (Bahnasawy 2003).",
}


@dataclass(frozen=True)
class Indice:
    """Un indice de conversion (kg d'aliment par kg de poisson produit) publié."""
    id: str
    systeme: str          # "ras", "etang_aere" ou "etang_non_aere"
    titre: str
    fcr: float
    bas: float
    haut: float
    source: str
    lien: str
    conditions: str
    choisir: str


_GULLIAN = ("Gullian-Klanian M. et Arámburu-Adame C. 2013. Lat. Am. J. Aquat. Res. 41(1):150-162",
            "https://www.scielo.cl/pdf/lajar/v41n1/art12.pdf")
_ROY = ("Roy et al. 2026. Aquaculture, Fish and Fisheries 6(5), doi 10.1002/aff2.70322",
        "https://dspace.stir.ac.uk/handle/1893/38459")
_SULTANA = ("Sultana T. et al. 2017. J. Bangladesh Agril. Univ. 15(1):113-122",
            "https://pdfs.semanticscholar.org/66c1/542802e0e027eb9741028493ba1c2b612b42.pdf")
_ELSAYED = ("El-Sayed A.-F.M. 2013. Pratiques d'alimentation du tilapia en Égypte, dans "
            "FAO Fisheries and Aquaculture Technical Paper 583, p. 101-129",
            "https://www.fao.org/fishery/docs/CDrom/T583/root/04.pdf")
_SALGER = ("Salger S.A. et al. 2020. PLOS ONE 15(7):e0236100",
           "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0236100")

INDICES: tuple[Indice, ...] = (
    # ---------------- RAS ----------------
    Indice("ras_gullian_400", "ras", "RAS, 400 poissons/m³ (Mexique) : 1,27", 1.27, 1.27, 1.27,
           *_GULLIAN,
           "RAS de 12 m³ au Yucatán. 400 poissons/m³, de 2,1 à 68,8 g en 70 jours. Eau à 25,6 °C, "
           "O₂ 5,1 mg/L, 2,1 % d'eau neuve par jour. Aliment à 40 puis 32 % de protéines. "
           "Survie 93,6 %, 37,1 kg/m³ à la fin.",
           "Pour un RAS bien conduit, en pré-grossissement (petits poissons). Optimiste pour un "
           "cycle complet jusqu'à 400-600 g, car les petits poissons convertissent mieux."),
    Indice("ras_gullian_500", "ras", "RAS, 500 poissons/m³ (Mexique) : 1,39", 1.39, 1.39, 1.39,
           *_GULLIAN,
           "Même RAS et même conduite. 500 poissons/m³, jusqu'à 66,3 g en 70 jours. "
           "Survie 91,8 %, 43,8 kg/m³.",
           "Valeur médiane pour un RAS chargé. Bon choix par défaut si l'on vise 40 à 45 kg/m³."),
    Indice("ras_gullian_600", "ras", "RAS surchargé, 600 poissons/m³ (Mexique) : 1,78", 1.78, 1.78,
           1.78, *_GULLIAN,
           "Même RAS. 600 poissons/m³, jusqu'à 59,8 g en 70 jours. Survie 89,5 %, 46,4 kg/m³. "
           "La croissance ralentit : l'eau devient limite.",
           "Pour voir ce que coûte une surcharge : plus de kg par m³ mais plus d'aliment par kg."),
    Indice("ras_sriuam", "ras", "RAS avec plantes, 50 poissons/m³ (Thaïlande) : 1,5", 1.5, 1.3, 1.7,
           "Sri-uam P. et al. 2016. Sustainability 8(7):592",
           "https://www.mdpi.com/2071-1050/8/7/592",
           "RAS « multi-trophique » : un bac de plantes et de sol nettoie l'eau. 50 poissons/m³, "
           "de 2,4 à 240 g en 112 jours. Aliment à 28 % de protéines. Seule l'eau évaporée est "
           "remplacée. Survie 91 %, 11 kg/m³. Indice 1,5 ± 0,2.",
           "Pour un petit RAS simple en climat chaud, à faible densité, qui va jusqu'à 250 g."),
    Indice("ras_hernandez", "ras", "RAS, alevinage seulement (Mexique) : 1,25", 1.25, 1.25, 1.25,
           "Hernández-Barraza C.A. et al. 2016. Lat. Am. J. Aquat. Res. 44(4):869-874",
           "https://www.lajar.cl/index.php/rlajar/article/view/vol44-issue4-fulltext-24",
           "Bacs de 3,14 m³ en recirculation, 180 alevins par bac. De 1,4 à 32 g en 75 jours. "
           "Eau à 28 °C, O₂ 4,7 mg/L. Aliment flottant à 50 % de protéines, 9 % de la biomasse "
           "par jour. Survie 85,6 %. (Hybride Spring : 1,14 ; lignée Pargo-UNAM : 1,40.)",
           "Seulement pour la phase alevin. Trop optimiste pour un grossissement complet."),
    Indice("ras_kim", "ras", "Bassins intensifs, gros poissons 894 g (Mexique) : 2,35", 2.35, 2.33,
           2.35, "Kim P.B., Gullian-Klanian M. et Seijo J.C. 2020. Lat. Am. J. Aquat. Res. "
           "48(1):65-73", "https://www.lajar.cl/index.php/rlajar/article/view/vol48-issue1-fulltext-2360",
           "Ferme commerciale au Yucatán. Bassins ronds de 1,7 m³ aérés par une soufflante de 5 ch "
           "(l'article ne parle pas de recirculation ; la revue MDPI 2025 le range avec les RAS). "
           "40 poissons/m³, de 100 à 894 g en 330 jours. Aliment à 35 % de protéines. Survie 96 %.",
           "Pour viser de très gros poissons sur un cycle long : l'indice monte avec la taille. "
           "Choix prudent (pessimiste) pour un RAS commercial."),
    Indice("ras_revue", "ras", "Moyenne des RAS en cycle complet (revue 2025) : 1,8", 1.8, 1.36, 2.35,
           "Production Costs and Growth Performance of Tilapia in Intensive Production Systems: "
           "A Review. Sustainability 2025, 17(4):1745",
           "https://www.mdpi.com/2071-1050/17/4/1745",
           "Moyenne des études RAS qui vont de l'alevin à la taille de vente : 65 poissons/m³, "
           "de 25 à 403 g en 193 jours en moyenne. Les essais à grande échelle (160 à 330 jours) "
           "vont de 1,36 à 2,35.",
           "Valeur « moyenne du terrain » quand on ne connaît pas encore son propre RAS."),
    # ---------------- Étang aéré ----------------
    Indice("ea_sultana", "etang_aere", "Étang aéré la nuit et le matin (Bangladesh) : 1,2", 1.2, 1.2,
           1.2, *_SULTANA,
           "Étangs en terre de 40 m², 1 m d'eau. 7,4 poissons/m², de 0,4 à 144 g en 100 jours "
           "(mai à septembre). Soufflante 9 h par jour (23-2 h, 3-6 h, 9-12 h). Eau à 28-32 °C, "
           "O₂ moyen 7,2 mg/L. 9,6 t/ha en 100 jours.",
           "Étang tropical bien aéré, poissons vendus petits (150 g). Indice bas, aidé par la "
           "nourriture naturelle de l'étang."),
    Indice("ea_roy_surface", "etang_aere", "Étang, aérateur de surface (Bangladesh) : 1,51", 1.51,
           1.46, 1.56, *_ROY,
           "Étangs en terre de 77 m³, 1,56 m d'eau. 10 poissons/m², de 0,9 à 161 g en 120 jours. "
           "Aérateur flottant de 1,5 kW, mis en route au jour 59 quand l'O₂ du matin passait sous "
           "4 mg/L. Aliment flottant de 40 à 28 % de protéines. Survie 95 %, 15,1 t/ha.",
           "Cas le plus courant : un aérateur de surface (type roue à aubes ou pompe flottante). "
           "Bon choix par défaut pour un étang aéré."),
    Indice("ea_roy_fond", "etang_aere", "Étang, diffuseurs au fond (Bangladesh) : 1,76", 1.76, 1.73,
           1.79, *_ROY,
           "Mêmes étangs et poissons. Soufflante de 1,5 kW et deux disques diffuseurs au fond. "
           "Moins d'O₂ en surface. 133 g à la fin, survie 90,8 %, 12 t/ha.",
           "Si l'étang est aéré par bulles au fond seulement : moins efficace qu'en surface."),
    Indice("ea_roy_combine", "etang_aere", "Étang, aération surface + fond (Bangladesh) : 1,41", 1.41,
           1.39, 1.43, *_ROY,
           "Mêmes étangs et poissons. Les deux systèmes ensemble (3 kW installés). 172 g à la fin, "
           "survie 96,9 %, 16,5 t/ha. Meilleur résultat de l'essai, mais deux fois plus de "
           "puissance installée.",
           "Étang très bien aéré, conduite soignée. Optimiste si l'on n'a qu'un aérateur."),
    Indice("ea_elsayed_granule", "etang_aere", "Étangs intensifs d'Égypte, granulé coulant : 1,35",
           1.35, 1.2, 1.5, *_ELSAYED,
           "Enquête FAO dans les fermes d'Égypte (Behaira, Kafr El-Sheikh). Étangs aérés par "
           "compresseurs ou roues à aubes, 5 à 10 poissons/m², pas d'engrais. Aliment à 25-35 % "
           "de protéines. Grossissement : 1,2 à 1,5. 15 à 20 t/ha.",
           "Pour une ferme commerciale qui donne un granulé qui coule (pas extrudé)."),
    Indice("ea_elsayed_extrude", "etang_aere", "Étangs intensifs d'Égypte, aliment extrudé : 1,1",
           1.1, 1.0, 1.2, *_ELSAYED,
           "Même enquête FAO. 70 % des fermes donnent un aliment extrudé (flottant). "
           "Grossissement : 1,0 à 1,2.",
           "Pour une ferme commerciale avec un aliment extrudé flottant, bien distribué. Optimiste."),
    Indice("ea_algazzar", "etang_aere", "Bassins béton aérés, désert égyptien : 1,3", 1.3, 1.3, 1.3,
           "Algazzar, Osman et Sadek 2008, cité par Sadek S. 2011, FAO",
           "https://www.fao.org/4/ba0114e/ba0114e08.pdf",
           "Ferme d'Al-Wadi (Wadi El-Natroun). Bassins ronds en béton de 250 m³, 8 500 poissons de "
           "50 g, 180 jours. Roues à aubes de 2 ch, 20 % d'eau changée par jour. 17 kg/m³ et "
           "510 g de gain.",
           "Pour un bassin béton intensif aéré avec beaucoup d'eau changée (plus proche d'un "
           "bassin que d'un étang en terre)."),
    # ---------------- Étang non aéré ----------------
    Indice("ena_sultana", "etang_non_aere", "Étang sans aération (Bangladesh) : 1,7", 1.7, 1.7, 1.7,
           *_SULTANA,
           "Mêmes étangs que l'essai aéré de Sultana : 7,4 poissons/m², 100 jours, mais sans "
           "soufflante. O₂ moyen 2,3 mg/L seulement. 111 g à la fin, 6,5 t/ha.",
           "Étang trop chargé pour se passer d'aération : l'indice monte parce que les poissons "
           "manquent d'oxygène."),
    Indice("ena_roy", "etang_non_aere", "Étang sans aération, 10 poissons/m² (Bangladesh) : 1,94",
           1.94, 1.91, 1.97, *_ROY,
           "Témoin sans aération de l'essai de Roy : 10 poissons/m², 120 jours, 112 g à la fin. "
           "Survie 92,3 %, 10,2 t/ha.",
           "Cas pessimiste : forte densité sans aérateur. Montre le coût en aliment du manque "
           "d'oxygène."),
    Indice("ena_bahnasawy", "etang_non_aere", "Étang fertilisé, demi-ration (Égypte) : 0,82", 0.82,
           0.82, 0.82,
           "Bahnasawy M.H., Abdel-Baky T.E. et Abd-Allah G.A. 2003. Arch. Pol. Fish. 11(2):277-285",
           "https://fal.infish.com.pl/index.php/FisheriesAndAquaticLife/article/view/130",
           "Étang en terre de 4 800 m² à Damiette, 1,2 m d'eau, sans aération. 2,4 poissons/m², "
           "de 6,4 g à 110-250 g en 210 jours. Engrais (superphosphate et urée). Aliment à 25 % "
           "de protéines, environ la moitié de la ration. Survie 87 %, 6,9 t/ha/an.",
           "Étang peu chargé et fertilisé : la nourriture naturelle fait une grande part. "
           "Très optimiste si l'étang est plus chargé ou non fertilisé."),
    Indice("ena_salger_engrais", "etang_non_aere", "Étang fertilisé, aliment chaque jour "
           "(Bangladesh) : 1,64", 1.64, 1.64, 1.64, *_SALGER,
           "Étangs de 0,1 ha à Mymensingh, 5 poissons/m² mâles, de 3,6 à 128 g en environ "
           "114 jours. Aliment à 30 % de protéines chaque jour, engrais chaque semaine. "
           "Survie 93,4 %, 6,3 t/ha.",
           "Étang semi-intensif classique, nourri chaque jour. Bon choix par défaut sans aération."),
    Indice("ena_salger_sans", "etang_non_aere", "Étang sans engrais, aliment chaque jour "
           "(Bangladesh) : 1,61", 1.61, 1.61, 1.61, *_SALGER,
           "Même essai, sans engrais. 130 g à la fin, survie 97,7 %, 6,6 t/ha.",
           "Étang nourri seulement à l'aliment, sans fertilisation."),
    Indice("ena_salger_1j2", "etang_non_aere", "Étang fertilisé, aliment un jour sur deux "
           "(Bangladesh) : 0,93", 0.93, 0.93, 0.93, *_SALGER,
           "Même essai, aliment un jour sur deux et engrais. 120 g à la fin, 5,8 t/ha.",
           "Pour économiser l'aliment en comptant sur la nourriture naturelle : moins de "
           "rendement, mais moins d'aliment par kg."),
    Indice("ena_elsayed_semi", "etang_non_aere", "Étangs semi-intensifs d'Égypte, granulé : 1,55",
           1.55, 1.3, 1.8, *_ELSAYED,
           "Enquête FAO. Étangs semi-intensifs, souvent fertilisés. Engraissement au granulé : 1,3 "
           "à 1,8 (extrudé : 1,0 à 1,4). L'auteur prévient que ces valeurs sont peu sûres, car la "
           "nourriture naturelle n'est pas comptée.",
           "Valeur « moyenne du terrain » pour un étang semi-intensif."),
    Indice("ena_bhujel", "etang_non_aere", "Étang fumé au fumier de poule (Thaïlande) : 0,6", 0.6,
           0.6, 0.6, "Bhujel R.C. 2013. Pratiques d'alimentation du tilapia en Thaïlande, dans "
           "FAO Fisheries and Aquaculture Technical Paper 583",
           "https://www.fao.org/fishery/docs/CDrom/T583/root/06.pdf",
           "Enquête 2010. 2,4 alevins/m², 866 kg/ha de fumier de poule, 128 kg d'aliment par ha "
           "et par jour. 6,1 t/ha, poissons de 200 à 500 g. Indice « apparent » : la nourriture "
           "naturelle n'est pas comptée.",
           "Seulement pour un étang très fertilisé. Ne pas l'utiliser pour un étang nourri "
           "surtout à l'aliment."),
)

# Indice proposé au départ pour chaque système.
INDICE_DEFAUT = {
    "ras_aere": "ras_gullian_500",
    "ras_non_aere": "ras_sriuam",
    "etang_aere": "ea_roy_surface",
    "etang_non_aere": "ena_salger_engrais",
}
_FAMILLE = {"ras_aere": "ras", "ras_non_aere": "ras", "etang_aere": "etang_aere",
            "etang_non_aere": "etang_non_aere"}


def indices(systeme: str) -> list[Indice]:
    """Indices publiés proposés pour un système (ras_aere, ras_non_aere, etang_aere, etang_non_aere)."""
    fam = _FAMILLE[systeme]
    return [i for i in INDICES if i.systeme == fam]


def indice(ident: str) -> Indice:
    for i in INDICES:
        if i.id == ident:
            return i
    raise KeyError(ident)


def _choix(choix: Mapping[str, str] | None) -> dict[str, Indice]:
    c = dict(INDICE_DEFAUT)
    c.update(choix or {})
    return {s: indice(c[s]) for s in INDICE_DEFAUT}


@dataclass
class Reference:
    """Ce que l'on reprend du scénario biofloc calculé."""
    volume_m3: float
    duree_j: float
    poids_initial_g: float
    poids_final_g: float
    biomasse_initiale_kg: float
    biomasse_finale_kg: float
    aliment_kg: float
    kwh: float
    eau_m3: float              # remplissage compris
    survie: float
    melasse_kg: float | None = None      # source de carbone dosée par le simulateur (None = inconnue)
    bicarbonate_kg: float | None = None  # NaHCO3 dosé par le simulateur (None = inconnu)

    @property
    def fcr(self) -> float:
        return self.aliment_kg / max(1e-9, self.biomasse_finale_kg - self.biomasse_initiale_kg)


def reference(d: Mapping[str, Any], cfgp: Mapping[str, Any]) -> Reference:
    """Extrait du résultat enregistré (data, cfgp) ce dont la comparaison a besoin."""
    t, w, bio, n = d["t"], d["w"], d["biomass"], d["n"]
    s, ins = d.get("stats") or {}, d.get("inputs") or {}
    vol = float(cfgp.get("volume_m3") or 0.0)
    aliment = s.get("feed_nominal_kg")
    if aliment is None:
        aliment = float(d["feed_kg"][-1])
    eau = (vol + float(ins.get("water_m3", 0.0)))
    return Reference(
        volume_m3=vol, duree_j=float(t[-1] - t[0]),
        poids_initial_g=float(w[0]), poids_final_g=float(w[-1]),
        biomasse_initiale_kg=float(bio[0]), biomasse_finale_kg=float(bio[-1]),
        aliment_kg=float(aliment), kwh=float(ins.get("kwh_aer", 0.0)), eau_m3=eau,
        survie=float(n[-1] / max(1e-9, n[0])),
        melasse_kg=float(ins["carbon_product_g"]) / 1000.0 if "carbon_product_g" in ins else None,
        # Alcalinité dosée (éq) en NaHCO3 : 84,007 g par équivalent.
        bicarbonate_kg=float(ins["alk_eq"]) * 0.084007 if "alk_eq" in ins else None)


@dataclass
class Resultat:
    """Pour 1 m³ d'eau d'élevage."""
    densite_kg_m3: float
    poissons_m3: float
    survie: float
    aliment_kg_m3: float
    kwh_m3: float
    eau_m3_m3: float
    rendement_t_ha: float | None = None
    details: dict[str, float] = field(default_factory=dict)

    def par_kg(self, x: float) -> float:
        return x / max(1e-9, self.densite_kg_m3)


def _fcr(ind: Indice, k: int) -> float:
    return (ind.bas, ind.fcr, ind.haut)[k]


def _ras(ref: Reference, h: dict[str, float], aere: bool, fcr: float) -> Resultat:
    dens = h["dens_ras_aere" if aere else "dens_ras_non_aere"]
    surv = h["surv_ras_aere" if aere else "surv_ras_non_aere"]
    poissons = dens / (ref.poids_final_g / 1000.0) / surv
    gain = dens - poissons * ref.poids_initial_g / 1000.0
    aliment = gain * fcr                                  # kg d'aliment par m³ de bassin
    # Débit de recirculation lié à l'aliment donné (SRAC 453), puis P = ρ g Q H / η.
    aliment_j = aliment / max(1e-9, ref.duree_j)
    q_m3_s = h["debit_l_min_par_kg_j"] * aliment_j / 1000.0 / 60.0
    kw_pompe = G * q_m3_s * h["hauteur_pompe_m"] / h["rendement_pompe"]
    kwh_pompe = kw_pompe * 24.0 * ref.duree_j
    # Oxygène consommé par kg d'aliment (SRAC 451) apporté par l'aération (SRAC 3700).
    kwh_o2 = aliment * h["o2_par_kg_aliment"] / h["kg_o2_par_kwh"] if aere else 0.0
    eau = 1.0 + h["eau_neuve_ras"] * ref.duree_j
    return Resultat(dens, poissons, surv, aliment, kwh_pompe + kwh_o2, eau,
                    details={"kwh_pompage": kwh_pompe, "kwh_oxygene": kwh_o2, "fcr": fcr,
                             "renouvellements_h": q_m3_s * 3600.0})


def _etang(ref: Reference, h: dict[str, float], aere: bool, fcr: float) -> Resultat:
    rdt = h["rdt_etang_aere" if aere else "rdt_etang_non_aere"]
    surv = h["surv_etang_aere" if aere else "surv_etang_non_aere"]
    prof = h["profondeur_etang"]
    dens = rdt * 1000.0 / (M3_PAR_HA * prof)              # kg/m³
    poissons = dens / (ref.poids_final_g / 1000.0) / surv
    gain = dens - poissons * ref.poids_initial_g / 1000.0
    aliment = gain * fcr
    # Bilan d'eau (FAO) : remplissage + (évaporation + infiltration) + renouvellement.
    pertes_m_j = (h["evaporation_mm_j"] + h["infiltration_mm_j"]) / 1000.0
    eau = 1.0 + (pertes_m_j / prof + h["renouvellement_etang"]) * ref.duree_j
    kwh_pompage = eau * G * h["hauteur_pompage_etang_m"] / h["rendement_pompe"] / 3600.0
    kwh_aer = 0.0
    if aere:   # puissance par hectare × heures par jour (SRAC 3700)
        kwh_aer = h["aerateur_kw_ha"] / (M3_PAR_HA * prof) * h["aerateur_h_j"] * ref.duree_j
    return Resultat(dens, poissons, surv, aliment, kwh_pompage + kwh_aer, eau, rendement_t_ha=rdt,
                    details={"kwh_pompage": kwh_pompage, "kwh_aerateurs": kwh_aer, "fcr": fcr})


def _biofloc(ref: Reference) -> Resultat:
    v = max(1e-9, ref.volume_m3)
    return Resultat(ref.biomasse_finale_kg / v,
                    ref.biomasse_initiale_kg / (ref.poids_initial_g / 1000.0) / v,
                    ref.survie, ref.aliment_kg / v, ref.kwh / v, ref.eau_m3 / v,
                    details={"fcr": ref.fcr})


def calculer(ref: Reference, hyp: Hypotheses | None = None, k: int = 1,
             choix: Mapping[str, str] | None = None) -> dict[str, Resultat]:
    """k = 0 bas, 1 central, 2 haut. choix = {système: id de l'indice de conversion publié}."""
    h = (hyp or Hypotheses()).valeurs(k)
    ind = _choix(choix)
    return {
        "biofloc": _biofloc(ref),
        "ras_aere": _ras(ref, h, True, _fcr(ind["ras_aere"], k)),
        "ras_non_aere": _ras(ref, h, False, _fcr(ind["ras_non_aere"], k)),
        "etang_aere": _etang(ref, h, True, _fcr(ind["etang_aere"], k)),
        "etang_non_aere": _etang(ref, h, False, _fcr(ind["etang_non_aere"], k)),
    }


LIGNES = (
    ("Indice de conversion utilisé (kg d'aliment/kg produit)", lambda r, p: r.details["fcr"], 2),
    ("Densité à la récolte (kg/m³)", lambda r, p: r.densite_kg_m3, 1),
    ("Rendement (t/ha)", lambda r, p: r.rendement_t_ha, 1),
    ("Survie (%)", lambda r, p: 100.0 * r.survie, 0),
    ("Poissons mis en charge (par m³)", lambda r, p: r.poissons_m3, 1),
    ("Aliment par kg de poisson (kg/kg)", lambda r, p: r.par_kg(r.aliment_kg_m3), 2),
    ("Électricité par kg de poisson (kWh/kg)", lambda r, p: r.par_kg(r.kwh_m3), 2),
    ("Eau par kg de poisson (m³/kg)", lambda r, p: r.par_kg(r.eau_m3_m3), 2),
    ("Volume d'eau d'élevage nécessaire (m³)", lambda r, p: p / max(1e-9, r.densite_kg_m3), 0),
    ("Surface d'étang nécessaire (ha)",
     lambda r, p: None if r.rendement_t_ha is None else p / 1000.0 / r.rendement_t_ha, 2),
    ("Aliment total (kg)", lambda r, p: p * r.par_kg(r.aliment_kg_m3), 0),
    ("Électricité totale (kWh)", lambda r, p: p * r.par_kg(r.kwh_m3), 0),
    ("Eau totale (m³)", lambda r, p: p * r.par_kg(r.eau_m3_m3), 0),
)
# Les quatre dernières lignes : pour produire autant de poisson que le scénario biofloc.
LIGNES_MEME_PRODUCTION = LIGNES[8:]


def tableau(ref: Reference, hyp: Hypotheses | None = None,
            choix: Mapping[str, str] | None = None) -> dict[str, dict[str, tuple]]:
    """{ligne: {système: (central, min, max)}} ; min et max viennent des valeurs basses et hautes."""
    runs = [calculer(ref, hyp, k, choix) for k in (0, 1, 2)]
    prod = ref.biomasse_finale_kg
    out: dict[str, dict[str, tuple]] = {}
    for lib, f, _ in LIGNES:
        out[lib] = {}
        for s in SYSTEMES:
            vals = [f(r[s], prod) for r in runs]
            if vals[1] is None:
                out[lib][s] = (None, None, None)
            else:
                out[lib][s] = (vals[1], min(vals), max(vals))
    return out


CONDUITE = {
    "biofloc": (
        "Très peu d'eau changée ; le floc nourrit en partie les poissons. L'aération doit tourner "
        "**sans arrêt** : une panne de quelques heures peut tuer le bassin. Il faut mesurer chaque "
        "jour (O₂, TAN, NO₂, MES), ajouter du carbone, purger et curer : cela demande du "
        "savoir-faire."),
    "ras_aere": (
        "La plus forte production par m³ et l'eau la mieux contrôlée. Il faut beaucoup "
        "d'équipements (filtres, biofiltre, pompes, oxygène), du courant **garanti** (groupe "
        "électrogène) et une équipe formée. Une panne de pompe ou d'oxygène est grave en quelques "
        "minutes ou heures ; une maladie se propage vite dans une eau commune."),
    "ras_non_aere": (
        "Même circuit que le RAS aéré, mais l'oxygène vient seulement du débit d'eau et d'un peu "
        "d'air : plus simple, mais il faut accepter une densité 2 à 3 fois plus faible. Surveiller "
        "l'oxygène quand il fait chaud et en fin de cycle. **Attention** : aucune étude publiée "
        "de RAS sans aération n'a été trouvée ; les indices proposés viennent de RAS aérés."),
    "etang_aere": (
        "Grande surface, peu de technique. Les aérateurs servent surtout **la nuit et à l'aube**, "
        "quand l'oxygène baisse. Dépend du climat (température, pluie). Les poissons peuvent "
        "prendre le goût de vase : prévoir un dégorgement en eau claire avant la vente."),
    "etang_non_aere": (
        "Le moins d'électricité, mais le plus de surface et le moins de rendement. Le risque "
        "principal est le **manque d'oxygène à l'aube** quand il fait chaud ou couvert : nourrir "
        "moins, surveiller les poissons qui viennent respirer en surface. La fertilisation fait "
        "pousser la nourriture naturelle."),
}

PROBIOTIQUE = (
    "**Probiotique** : les études montrent en moyenne une meilleure croissance, un meilleur indice "
    "de conversion et une meilleure résistance aux maladies, mais pas de hausse nette de la survie "
    "hors maladie. L'effet varie beaucoup selon la souche et la dose. Dans le biofloc, il est déjà "
    "compté par le moteur si le scénario en utilise ; pour les autres systèmes, il n'est pas compté.")

LIMITES = (
    "Ce tableau est une **aide à la décision**, pas une simulation. Chaque système est rempli à sa "
    "densité permise tirée de la littérature, avec les mêmes poissons au départ, le même poids "
    "final et la même durée que le scénario biofloc. L'aliment vient de l'**indice de conversion "
    "publié que vous choisissez** ; l'électricité et l'eau viennent de formules publiées (SRAC 451, "
    "453 et 3700, manuel FAO sur l'eau des étangs). La fourchette reprend l'écart publié de "
    "l'indice et les valeurs basses et hautes des hypothèses. Ne sont pas comptés : coûts, "
    "investissement, chauffage, maladies, climat mois par mois, pluie. Les études RAS publiées "
    "donnent de 0,8 à plus de 20 kWh par kg selon le climat, le chauffage et l'oxygène pur : "
    "le calcul ici ne compte que le pompage et l'aération, sans chauffage. Sources : "
    "REFERENTIEL_RAS_ETANG.md.")
