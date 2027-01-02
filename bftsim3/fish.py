"""Population poissons L0 v2 : broutage réaliste (EPS + NPN), repas discrets & stress sanitaires."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

from bftsim3.chemistry import MOLAR_MASS_C, MOLAR_MASS_P, pka_h2s, pka_nh4, speciate_newton
from bftsim3.states import COMP, S, UREA_C_PER_N

_RATE_TABLE = ((0.1, 0.30), (1.0, 0.10), (5.0, 0.06), (20.0, 0.04),
               (100.0, 0.03), (250.0, 0.02), (500.0, 0.015), (2000.0, 0.012))
_CP_TABLE = ((0.1, 0.44), (1.0, 0.44), (5.0, 0.40), (20.0, 0.36),
             (100.0, 0.31), (250.0, 0.28), (2000.0, 0.28))

# Repas discrets à heures fixes, 2 à 6 fois par jour (aucun nourrissage continu). Heures : choix du projet.
_MEAL_SCHEDULES: dict[int, tuple[float, ...]] = {
    2: (8.0, 16.0),
    3: (8.0, 12.5, 17.0),
    4: (7.0, 11.0, 15.0, 19.0),
    5: (7.5, 10.25, 13.0, 15.75, 18.5),
    6: (7.5, 9.75, 12.0, 14.25, 16.5, 18.75),
}
# Nombre de repas par jour selon le poids (g) : FAO, table 26b (Orachunwong et al. 2001), élevage
# intensif. Lignes publiées : 6 jusqu'à 1 g, 5 de 2 à 15 g, 4 de 30 à 100 g, 3 dès 175 g. Entre
# deux lignes, on garde le nombre de la plus petite. REFERENCES.md n° 49.
_REPAS_PAR_POIDS: tuple[tuple[float, int], ...] = ((2.0, 6), (30.0, 5), (175.0, 4), (math.inf, 3))
_CENDRES_FLOC = 0.35       # cendres du floc mesurées avec ses protéines (REFERENCES.md n° 54)
# Le nombre de repas est fixé une fois par jour, à cette heure (début du calcul, avant le premier repas).
_DEBUT_JOURNEE_H = 6.0

I_N_SS = float(COMP[0, int(S.SS)])
I_N_XS = float(COMP[0, int(S.XS)])
I_N_XH = float(COMP[0, int(S.XH)])
I_N_XALG = float(COMP[0, int(S.XALG)])
I_N_XEPS = float(COMP[0, int(S.XEPS)])
I_P_SS = float(COMP[3, int(S.SS)])
I_P_XS = float(COMP[3, int(S.XS)])
I_P_XH = float(COMP[3, int(S.XH)])
I_P_XALG = float(COMP[3, int(S.XALG)])
I_P_XEPS = float(COMP[3, int(S.XEPS)])
C_COD_ORG = float(COMP[1, int(S.SS)])
ALK_PER_N = 1.0 / 14.0


def _log_interp(table: tuple[tuple[float, float], ...], w: float) -> float:
    w = max(1e-3, float(w))
    if w <= table[0][0]:
        return table[0][1]
    for (w0, v0), (w1, v1) in zip(table, table[1:]):
        if w <= w1:
            f = (math.log(w) - math.log(w0)) / (math.log(w1) - math.log(w0))
            return v0 + f * (v1 - v0)
    return table[-1][1]


def _meal_mult(hr: float, dt_macro_d: float, meal_hours: tuple[float, ...], meal_dur_h: float) -> float:
    """Multiplicateur exact de distribution sur créneaux horaires (intégrale journalière = 1)."""
    if not meal_hours or meal_dur_h <= 0.0:
        return 1.0
    dt_h = max(1e-9, dt_macro_d * 24.0)
    tot_dur = len(meal_hours) * meal_dur_h
    overlap = 0.0
    for mh in meal_hours:
        for shift in (-24.0, 0.0, 24.0):
            a = max(hr, mh + shift)
            b = min(hr + dt_h, mh + shift + meal_dur_h)
            if b > a:
                overlap += b - a
    return (overlap / dt_h) * (24.0 / tot_dur)


@dataclass(frozen=True)
class FeedSpec:
    """Granulé réellement acheté : composition, prix, et fin de bande de poids."""
    name: str
    cp: float                # g protéines / g aliment
    DE: float = 14.2         # MJ/kg (énergie digestible, saisie ou calculée)
    P: float = 0.010         # g P / g aliment
    f_C: float = 0.506
    f_ash: float = 0.09
    ADC_DM: float = 0.78
    ADC_P: float = 0.88
    price_per_kg: float = 1.15
    w_max_g: float = float("inf")
    fat: float = 0.06
    carb: float = -1.0       # <0 = NFE par différence
    fiber: float = 0.05
    moisture: float = 0.10
    ADC_Fat: float = 0.90
    ADC_Carb: float = 0.73
    # Tranche « aliment par défaut » : protéine selon la table du modèle et composition des
    # paramètres du poisson ; seuls le nom et le prix servent (coûts par produit).
    defaut: bool = False

    def carb_g_g(self) -> float:
        if self.carb >= 0.0:
            return self.carb
        return nfe_by_difference(self.cp, self.fat, self.f_ash, self.fiber, self.moisture)

    def proteine_a_l_echelle(self, k: float) -> FeedSpec:
        """Même aliment avec ``k`` fois sa protéine (``cp_scale``). Les glucides font l'appoint,
        le reste de la composition et le prix ne changent pas ; l'énergie digestible, saisie ou
        calculée, varie de l'écart que donne ce remplacement."""
        if k == 1.0 or self.defaut:          # « défaut » : la table du modèle est déjà mise à l'échelle
            return self
        carb = self.carb_g_g()
        cp = min(self.cp * k, self.cp + carb)            # pas plus de 100 % de matière
        autre = replace(self, cp=cp, carb=carb + self.cp - cp)
        return replace(autre, DE=self.DE + autre.de_calc_kj_g() - self.de_calc_kj_g())

    def ge_kj_g(self) -> float:
        return 23.6 * self.cp + 39.5 * self.fat + 17.2 * self.carb_g_g()

    def de_calc_kj_g(self) -> float:
        return (23.6 * self.ADC_P * self.cp + 39.5 * self.ADC_Fat * self.fat
                + 17.2 * self.ADC_Carb * self.carb_g_g())

    def dcp_g_g(self) -> float:
        return self.ADC_P * self.cp

    def dfat_g_g(self) -> float:
        return self.ADC_Fat * self.fat

    def dcarb_g_g(self) -> float:
        return self.ADC_Carb * self.carb_g_g()

    def ne_kj_g(self, p) -> float:
        nfe = self.carb_g_g()
        starch = p.starch_frac_nfe * nfe
        return (p.ne_cp * self.dcp_g_g() + p.ne_fat * self.dfat_g_g()
                + p.ne_starch * p.ADC_Starch * starch
                + p.ne_nsp * p.ADC_NSP * (nfe - starch))


def nfe_by_difference(cp: float, fat: float, ash: float, fiber: float, moisture: float) -> float:
    return max(0.0, 1.0 - cp - fat - ash - fiber - moisture)


@dataclass
class FishParams:
    a_F: float = 0.125
    b_F: float = 0.68
    # Petit poisson : plus grand appétit mesuré de 10,5 à 178 g à 27,5 °C, 25 × W^-0,443 % du poids par
    # jour (Nawwab 1987, REFERENCES.md n° 51). Joue de 10,5 à environ 280 g, a_F × W^b_F ailleurs ;
    # raccord de 5 à 10,5 g : voir appetit_max. a_F_petit = 0 : une seule courbe, comme avant.
    a_F_petit: float = 0.25
    b_F_petit: float = 0.557
    feed_frac: float = 0.82
    f_waste: float = 0.03
    f_waste_dens: float = 0.03
    DENS_50: float = 35.0
    DENS_n: float = 2.0
    beta_COD_feed: float = 1.35
    beta_COD_feces: float = 1.15
    ADC_DM_feed: float = 0.78
    ADC_P_pellet: float = 0.88
    ADC_phos: float = 0.45           # digestibilité du phosphore de l'aliment (P fécal = (1 - ADC) x P) ; 0,41 à 0,49 sans phytase, 0,65 avec
    P_excr_alk_eq_mol: float = 1.0   # eq ALK par mol de P dissous libéré : H2PO4- compensé par un cation
                                     # (0 = libéré comme H3PO4, comportement v3 d'origine qui acidifie l'eau)
    DE_pellet_sp: float = 14.2
    Q_ox: float = 13.56
    RQ: float = 0.83
    a_E: float = 0.28  # Besoin d'entretien (kJ/g^0,8/j), soit 70 kJ/kg^0,8/j ; tilapia : 56 à 89, moyenne 71 (Schrama et al. 2018, doi:10.1017/S0007114518000259)
    b_e: float = 0.80
    c_pump_maint: float = 0.10
    a_P: float = 0.00485
    b_p: float = 0.70
    k_g: float = 0.64
    k_p: float = 0.54
    a_ED: float = 5.37
    b_ED: float = 0.0055
    PD_fish: float = 0.15            # poisson entier nourri : 0,149 à 0,187 mesuré, 0,15 conseillé en biofloc, REFERENCES.md n° 51
    PL_fish: float = 0.07            # poisson entier : 0,049 à 0,072 (Wageningen 2025)
    P_feed: float = 0.010
    P_body: float = 0.0045
    f_ash_feed: float = 0.09
    f_C_feed: float = 0.506
    # Seuils thermiques & sanitaires
    T_min: float = 16.0
    T_opt: float = 28.5
    T_max: float = 38.0
    b_T: float = 4.0
    b_T_high: float = 1.0           # 91 % d'appétit à 32 °C ; calé sur des essais, REFERENCES.md n° 31
    ration_ft_on: bool = False       # False = ration table fixe (historique) ; True = modulée par f_T
    # True : l'éleveur arrête de nourrir quand les poissons ne mangent plus (la ration ne dépasse
    # pas ce qu'ils peuvent manger, perte normale comprise). False : table donnée en entier.
    ration_appetit_on: bool = False
    # Entretien selon la température : + 63 % de 24 à 32 °C (Aquaculture, 2023,
    # https://edepot.wur.nl/634101), soit un Q10 de 1,84 ; oxygène au repos : 1,79 de 18 à 38 °C
    # (J. Therm. Biol. 2022, doi:10.1016/j.jtherbio.2022.103206). a_E est la valeur à 28 °C.
    q10_maint: float = 1.8
    t_ref_maint: float = 28.0
    e_maint_ft_on: bool = False
    # Énergie du gain (kJ/g). 6,3 : milieu de 6,2 à 6,4 (Nawwab 1987, REFERENCES.md n° 51), dans la
    # plage 6,0 (Xie et al. 1997) à 6,8 (Lupatsch et al. 2010) ; contrôle interne du modèle par la
    # composition corporelle : 6,31. 0 = ancienne droite a_ED + 2·b_ED·W (sans source, 10,6 kJ/g à 480 g).
    ed_inc_const: float = 6.3
    # Énergie nette (NE)
    ne_on: bool = False
    ne_cp: float = 13.2
    ne_fat: float = 33.5
    ne_starch: float = 12.5
    ne_nsp: float = 0.9
    starch_frac_nfe: float = 0.68
    ADC_Starch: float = 0.962
    ADC_NSP: float = 0.243
    fhp_ref: float = 41.0
    q10_fhp: float = 1.9
    t_ref_fhp: float = 28.0
    fat_pellet: float = 0.06
    carb_pellet: float = -1.0
    fiber_pellet: float = 0.05
    moisture_pellet: float = 0.10
    ADC_Fat_pellet: float = 0.90
    ADC_Carb_pellet: float = 0.73
    DO_crit: float = 1.20
    DO_ref: float = 5.00
    K_DO: float = 2.50
    K_I_UIA: float = 0.10
    K_I_NO2: float = 8.0             # mg N/L (en eau douce sans chlorure)
    K_CL_NO2: float = 50.0           # mg Cl-/L doublant la tolérance aux nitrites (0 = off)
    cl_from_sal_frac: float = 0.55   # part Cl- dans SAL si S.CL n'est pas initialisé
    K_I_H2S: float = 0.04            # mg S/L H2S libre
    TSS_gill_crit: float = 500.0     # g MS/m³ ; 200 à 500 conseillés : Hargreaves 2013, SRAC 4503
    TSS_gill_scale: float = 500.0
    n_hill_tox: float = 2.0
    # Mortalité basale + stress
    Z_0: float = 0.0015
    b_Z: float = 0.42
    Z_o2_max: float = 0.50
    # Anoxie : sous O2_anoxie, mortalité en heures et non en jours. 11 1/j à O2 nul = la moitié des
    # poissons en 1,5 h. FAO (1988, AC168E) : T. guineensis et S. melanotheron, sans accès à l'air,
    # meurent en 1 à 2 h en enceinte fermée. Pas de mesure trouvée pour O. niloticus dans ces
    # conditions : ordre de grandeur, à vérifier.
    Z_anoxie_max: float = 11.0
    O2_anoxie: float = 0.50          # mg/L
    Z_tox_max: float = 0.15
    # Probiotique : réduction relative de la mortalité due au NH3 (UIA) à pleine efficacité.
    # 0,65 = Liao et al. 2023 (Anim Nutr 15:375, doi:10.1016/j.aninu.2023.05.016) :
    # mortalité au challenge NH3 aigu 25 % -> 8,75 % à la dose efficace. 0 = aucun effet.
    # Pas d'effet sur Z_0 (mortalité de fond). Les trois effets ci-dessous ne jouent que si le
    # probiotique est donné (efficacité > 0) ; ils sont proportionnels à l'efficacité (0..1).
    probiotic_uia_protection: float = 0.65
    # Digestion : gain relatif de digestibilité de l'aliment (protéine, lipides, glucides,
    # matière sèche, énergie) à pleine efficacité. Essais Bacillus chez le tilapia : enzymes
    # digestives plus actives et FCR plus bas ; en biofloc l'effet est plus faible et variable
    # (REFERENCES.md). 0,04 = +4 %, valeur prudente.
    probiotic_adc_gain: float = 0.04
    # Stress : part de l'effet du stress (O2 bas, NH3, NO2) sur l'appétit et sur la mortalité
    # (O2, NO2) que le probiotique évite à pleine efficacité (cortisol plus bas, meilleure
    # résistance). 0,30 = prudent ; le NH3 garde sa propre protection (probiotic_uia_protection).
    probiotic_stress_protection: float = 0.30
    Z_temp_max: float = 0.25         # d^-1 choc thermique hors [T_min, T_max]
    UIA_crit_mort: float = 0.15
    NO2_crit_mort: float = 10.0
    H2S_crit_mort: float = 0.03
    f_uree_basal: float = 0.12
    f_uree_max: float = 0.23
    UIA_50: float = 1.45
    # Repas discrets & transit digestif
    discrete_meals_on: bool = True
    meals_per_day: int = 0           # repas par jour, 2 à 6 ; 0 = selon le poids du poisson (6 puis 5, 4 et 3) : FAO, table 26b
    meal_hours: tuple[float, ...] = ()   # heures des repas ; vide = horaires automatiques
    meal_dur_h: float = 0.5
    k_gut_d: float = 4.0
    q10_gut: float = 1.9
    t_ref_gut: float = 28.0
    # Broutage M2-BIS réaliste
    V_filt_max: float = 0.08         # eau filtrée pour brouter le floc, par HEURE (L/h/g^b_pump) : 29 L/kg/h à 100 g ; mesuré ~25 ; sans effet mesuré
    b_pump: float = 0.78
    a_ES: float = 40.0               # écartement des branchiospines (µm) ; environ 0,04 mm publié, unités à confirmer
    b_ES: float = 0.0                # écartement des branchiospines : exposant du poids ; presque fixe selon la même étude
    k_sieving: float = 0.035
    d_floc_um: float = 74.0          # taille des flocs (µm) ; moyenne mesurée : Ekasari et al. 2014
    eta_mucus: float = 0.28
    eta_max_vis: float = 0.50
    W_vis: float = 25.0              # poids où la capture visuelle s'efface (g) ; l'adulte ne chasse plus à vue : Northcott 1988, Zoologia 2015
    R_stom_max: float = 0.06         # plafond de remplissage de l'estomac (g d'aliment/g de poisson), pas la capacité mesurée (repas de 0,013 à 0,020 sec) ; 0,02 affame les alevins : REFERENCES.md n° 30
    f_floc_diet_max: float = 0.24   # floc mangé au maximum (part de la ration complète) ; azote 15 : 0,24 à 0,34, REFERENCES.md n° 52 et 54
    edibilite_ALG: float = 0.7
    K_refuge_ALG: float = 10.0
    k_comp_grazing: float = 3.0
    GE_floc: float = 20.2
    f_prot_floc: float = 0.90
    # Protéines brutes du floc mangé, au maximum (g/g de matière sèche, à 35 % de cendres). Mesuré : 0,22 à 0,34,
    # 0,30 en grossissement (REFERENCES.md n° 54) ; 0,34 = haut de la plage, choix du projet. Le modèle seul, avec
    # ses bactéries pures, donnerait environ 0,42. L'azote en trop est rejeté, pas perdu. 0 = pas de limite.
    prot_floc_max: float = 0.34
    ADC_DM_H: float = 0.60
    ADC_DM_ALG: float = 0.55
    ADC_DM_S: float = 0.25
    ADC_DM_EPS: float = 0.30
    ADC_E_H: float = 0.55
    ADC_E_ALG: float = 0.50
    ADC_E_S: float = 0.22
    ADC_E_EPS: float = 0.25
    ADC_P_H: float = 0.70
    ADC_P_ALG: float = 0.65
    ADC_P_S: float = 0.30
    ADC_P_EPS: float = 0.35
    conv_COD_VSS: float = 1.0 / 1.42
    conv_COD_MS: float = 0.873
    xmin_on: bool = True
    fasting_catab_on: bool = True
    feed_plan_on: bool = True
    ration_const: float = 0.03
    cp_const: float = 0.31
    cp_scale: float = 1.0
    feeds: tuple[FeedSpec, ...] = ()


def repas_selon_poids(w_g: float) -> int:
    """Nombre de repas par jour pour un poisson de ce poids (FAO, table 26b)."""
    return next((n for w_max, n in _REPAS_PAR_POIDS if w_g < w_max), 3)


def heures_repas(p: FishParams, w_g: float) -> tuple[float, ...]:
    """Heures des repas du jour : celles du réglage, sinon selon le nombre de repas ou le poids."""
    n = int(p.meals_per_day)
    if p.meal_hours and n in (0, len(p.meal_hours)):
        return tuple(p.meal_hours)
    return _MEAL_SCHEDULES[n or repas_selon_poids(w_g)]


@dataclass
class FishExchange:
    rates: np.ndarray
    fish_body: np.ndarray
    solids: np.ndarray
    feed_ext: np.ndarray
    closure: np.ndarray
    tan_load_gN_m3_d: float
    limiting_nutrient: str = "protein"


class CohortsL0:
    def __init__(self, p: FishParams, n0: float, w0: float, volume_m3: float) -> None:
        self.p = p
        self.N0 = float(n0)
        self.W0 = float(w0)
        self.N = float(n0)
        self.W = float(w0)
        self.V = float(volume_m3)
        self.gut_feed_g = 0.0
        self.gut_n_g = 0.0
        self.feed_eaten_g = 0.0
        self.feed_ration_g = 0.0
        # Rejeu terrain : aliment réellement distribué (g/j pour le bassin) ; None = ration du modèle
        self.ration_imposee_g_d: float | None = None
        # Rejeu terrain : poissons morts notés ce jour-là (par jour) ; None = mortalité du modèle
        self.morts_imposees_d: float | None = None
        self.eaten_by_feed: dict[str, float] = {}
        self.ration_by_feed: dict[str, float] = {}
        self.cp_last = 0.0
        self.feed_last: FeedSpec | None = None
        self._plateau_D = 0.0
        self._plateau_floc = 0.0
        self._plateau_maint = 0.0
        self._plateau_q = 0.0
        self._cp_q = 0.0
        self._eaten_q = 0.0
        self.grazed_ms_g = 0.0
        self.maint_kj = 0.0
        self.maint_ref_kj = 0.0
        self.de_pellet_kj = 0.0
        self.de_floc_kj = 0.0
        self.dead_g = 0.0
        self.n_excr_g = 0.0
        self._w08_days = 0.0
        self._last_flux: dict = {}
        self.probiotic_eff = 0.0          # 0..1, fixé par le moteur selon le niveau UFC/mL
        self.probiotic_saved = 0.0        # poissons épargnés (mortalité NH3 évitée), cumul
        self._repas_du_jour: tuple[float, ...] = ()
        self._heure_journee = math.inf    # heures écoulées depuis _DEBUT_JOURNEE_H au dernier appel
        if p.meals_per_day not in (0, 2, 3, 4, 5, 6):        # 0,5 ou 2,5 : refusé, pas arrondi
            raise ValueError(f"meals_per_day={p.meals_per_day} : 2 à 6 repas/j, "
                             "ou 0 (selon le poids)")
        if int(p.meals_per_day) == 0 and p.meal_hours and not 2 <= len(p.meal_hours) <= 6:
            raise ValueError(f"meal_hours={p.meal_hours} : 2 à 6 heures de repas, ou vide")
        prev_w = 0.0
        for spec in p.feeds:
            if not 0.0 < spec.cp <= 1.0:
                raise ValueError(f"FeedSpec {spec.name!r} : cp doit être dans ]0, 1]")
            if not (math.isfinite(spec.DE) and spec.DE > 0.0):
                raise ValueError(f"FeedSpec {spec.name!r} : DE doit être > 0")
            if spec.w_max_g <= prev_w:
                raise ValueError("feeds : w_max_g doit être strictement croissant")
            prev_w = spec.w_max_g
        if p.feeds and not math.isinf(p.feeds[-1].w_max_g):
            raise ValueError("feeds : le dernier aliment doit avoir w_max_g = inf (champ omis)")
        # cp_scale agit sur les aliments du programme comme sur la table du modèle.
        self.feeds = tuple(spec.proteine_a_l_echelle(p.cp_scale) for spec in p.feeds)

    def _f_do(self, do: float) -> float:
        p = self.p
        if do <= p.DO_crit:
            return 0.0
        num = (do - p.DO_crit) / (p.K_DO + do - p.DO_crit)
        den = (p.DO_ref - p.DO_crit) / (p.K_DO + p.DO_ref - p.DO_crit)
        return min(1.0, num / den) if den > 0.0 else 0.0

    def _f_T(self, tc: float) -> float:
        p = self.p
        if tc <= p.T_min or tc >= p.T_max:
            return 0.0
        if tc < p.T_opt:
            v = (tc - p.T_min) / (p.T_opt - p.T_min)
            b = p.b_T
        else:
            v = (p.T_max - tc) / (p.T_max - p.T_opt)
            b = p.b_T_high
        return (v ** b) * math.exp(b * (1.0 - v))

    def _fluxes(self, y: np.ndarray, dt_macro: float) -> dict:
        v = y.tolist()
        p = self.p
        o2 = max(0.0, v[S.O2])
        no2 = max(0.0, v[S.NO2])
        h2s = max(0.0, v[S.H2S])
        tc = v[S.TEMP]
        hr = v[S.HOUR]
        sal_gm3 = max(0.0, v[S.SAL])
        sal_ppt = sal_gm3 * 1e-3
        cl_eff = max(0.0, v[S.CL]) if v[S.CL] > 0.0 else p.cl_from_sal_frac * sal_gm3
        cl_prot = (1.0 + cl_eff / p.K_CL_NO2) if p.K_CL_NO2 > 0.0 else 1.0

        carb = speciate_newton(v[S.ALK], v[S.DIC], tc, sal_ppt=sal_ppt,
                               po4_gP_m3=v[S.PO4], borate=True)
        f_nh3 = 1.0 / (1.0 + 10.0 ** (pka_nh4(tc, sal_ppt) - carb.ph))
        uia = max(0.0, v[S.TAN]) * f_nh3
        f_h2s_free = 1.0 / (1.0 + 10.0 ** (carb.ph - pka_h2s(tc, sal_ppt)))
        h2s_free = h2s * f_h2s_free

        xh, xs = max(0.0, v[S.XH]), max(0.0, v[S.XS])
        xalg, xeps = max(0.0, v[S.XALG]), max(0.0, v[S.XEPS])
        pool_cod = xh + xs + xalg + xeps
        conv_org = p.conv_COD_VSS if p.xmin_on else p.conv_COD_MS
        xmin = max(0.0, v[S.XMIN]) if p.xmin_on else 0.0
        tss_org = pool_cod * conv_org
        tss_tot = tss_org + xmin
        frac_org = tss_org / tss_tot if tss_tot > 0.0 else 0.0

        f_do = self._f_do(o2)
        f_uia = 1.0 / (1.0 + (uia / p.K_I_UIA) ** p.n_hill_tox)
        k_no2_eff = p.K_I_NO2 * cl_prot
        f_no2 = 1.0 / (1.0 + (no2 / k_no2_eff) ** p.n_hill_tox) if k_no2_eff > 0.0 else 1.0
        f_h2s = 1.0 / (1.0 + (h2s_free / p.K_I_H2S) ** p.n_hill_tox) if p.K_I_H2S > 0.0 else 1.0
        prot_stress = min(1.0, max(0.0, p.probiotic_stress_protection * self.probiotic_eff))
        if prot_stress > 0.0:                # probiotique : moins de perte d'appétit au stress
            f_do = 1.0 - (1.0 - f_do) * (1.0 - prot_stress)
            f_uia = 1.0 - (1.0 - f_uia) * (1.0 - prot_stress)
            f_no2 = 1.0 - (1.0 - f_no2) * (1.0 - prot_stress)
        f_tss_app = (1.0 / (1.0 + ((tss_tot - p.TSS_gill_crit) / p.TSS_gill_scale) ** p.n_hill_tox)
                     if (tss_tot > p.TSS_gill_crit and p.TSS_gill_scale > 0.0) else 1.0)
        f_t = self._f_T(tc)
        B = self.N * self.W
        dens_kg_m3 = B / (1000.0 * max(1e-9, self.V))
        f_dens = 1.0 / (1.0 + (dens_kg_m3 / p.DENS_50) ** p.DENS_n) if p.DENS_50 > 0.0 else 1.0

        feed: FeedSpec | None = None
        for cand in self.feeds:
            if self.W <= cand.w_max_g:
                feed = cand
                break
        if feed is None and self.feeds:
            feed = self.feeds[-1]
        nom_aliment = feed.name if feed is not None else ""
        if feed is not None and feed.defaut:
            feed = None                      # composition du modèle, comme sans programme
        self.feed_last = feed

        faim = appetit_max(p, self.W)
        r_phys = self.N * faim * f_t * f_do * f_uia * f_no2 * f_h2s * f_tss_app
        appetite = r_phys * f_dens
        if p.feed_plan_on:
            ration_pleine = _log_interp(_RATE_TABLE, self.W) * B
            cp = _log_interp(_CP_TABLE, self.W) * p.cp_scale
        else:
            ration_pleine = p.ration_const * B
            cp = p.cp_const * p.cp_scale
        ration_pleine *= f_t if p.ration_ft_on else 1.0
        ration_table = ration_pleine * p.feed_frac
        imposee = self.ration_imposee_g_d is not None
        if imposee:
            # L'aliment noté est distribué tel quel ; ce que le poisson ne mange pas reste dans l'eau.
            ration_table = max(0.0, float(self.ration_imposee_g_d))

        de_sp = p.DE_pellet_sp
        adc_p_pellet = p.ADC_P_pellet
        adc_dm_feed = p.ADC_DM_feed
        p_feed_c = p.P_feed
        f_ash_c = p.f_ash_feed
        f_c_c = p.f_C_feed
        fat_feed = p.fat_pellet
        carb_feed = p.carb_pellet
        adc_fat = p.ADC_Fat_pellet
        adc_carb = p.ADC_Carb_pellet
        if feed is not None:
            cp = feed.cp
            de_sp, adc_p_pellet, adc_dm_feed = feed.DE, feed.ADC_P, feed.ADC_DM
            p_feed_c, f_ash_c, f_c_c = feed.P, feed.f_ash, feed.f_C
            fat_feed, carb_feed = feed.fat, feed.carb_g_g()
            adc_fat, adc_carb = feed.ADC_Fat, feed.ADC_Carb
        elif carb_feed < 0.0:
            carb_feed = nfe_by_difference(cp, fat_feed, f_ash_c, p.fiber_pellet,
                                          p.moisture_pellet)
        gain_dig = max(0.0, p.probiotic_adc_gain * self.probiotic_eff)
        if gain_dig > 0.0:                   # probiotique : aliment mieux digéré
            k_dig = 1.0 + gain_dig
            adc_p_pellet = min(0.97, adc_p_pellet * k_dig)
            adc_fat = min(0.97, adc_fat * k_dig)
            adc_carb = min(0.97, adc_carb * k_dig)
            adc_dm_feed = min(0.97, adc_dm_feed * k_dig)
            de_sp *= k_dig
        if p.ne_on:
            de_sp = (23.6 * adc_p_pellet * cp + 39.5 * adc_fat * fat_feed
                     + 17.2 * adc_carb * carb_feed)

        f_waste_eff = min(0.25, p.f_waste + p.f_waste_dens * (1.0 - f_dens))
        k_gut_t = p.k_gut_d * p.q10_gut ** ((tc - p.t_ref_gut) / 10.0)
        k_gut_eff = min(k_gut_t, 0.9 / max(1e-9, dt_macro))
        if p.discrete_meals_on:
            # Horaire choisi une fois par jour : un poisson qui passe une tranche de poids à midi
            # garde l'horaire du matin, sinon un repas serait sauté ou donné deux fois.
            heure_j = (hr - _DEBUT_JOURNEE_H + 1e-6) % 24.0
            if not self._repas_du_jour or heure_j < self._heure_journee:
                self._repas_du_jour = heures_repas(p, self.W)
            self._heure_journee = heure_j
            meal_hours = self._repas_du_jour
            mm = _meal_mult(hr, dt_macro, meal_hours, p.meal_dur_h)
            if mm > 0.0 and (o2 > p.DO_crit or imposee):
                ration = ration_table * mm
                gut_cap_rate = max(0.0, self.N * p.R_stom_max * self.W - self.gut_feed_g) / max(1e-9, dt_macro)
                if p.ration_appetit_on and not imposee:
                    ration = min(ration, min(appetite * mm, gut_cap_rate) / (1.0 - f_waste_eff))
                eaten = (min(appetite * mm, ration * (1.0 - f_waste_eff), gut_cap_rate)
                         if o2 > p.DO_crit else 0.0)
            else:
                ration = eaten = 0.0
            uneaten = max(0.0, ration - eaten)
            dig = k_gut_eff * self.gut_feed_g
            n_dig = k_gut_eff * self.gut_n_g
            n_in_meal = eaten * (cp / 6.25)
        else:
            if imposee:
                ration = ration_table
            else:
                ration = min(ration_table, appetite / (1.0 - f_waste_eff)) if o2 > p.DO_crit else 0.0
            eaten = min(appetite, ration * (1.0 - f_waste_eff)) if o2 > p.DO_crit else 0.0
            uneaten = max(0.0, ration - eaten)
            dig = eaten
            n_dig = eaten * (cp / 6.25)
            n_in_meal = n_dig

        # Broutage M2-BIS réaliste
        grazed_ok = False
        if pool_cod > 1e-9 and o2 > p.DO_crit:
            fh, fs, falg, feps = xh / pool_cod, xs / pool_cod, xalg / pool_cod, xeps / pool_cod
            edib = p.edibilite_ALG
            if p.K_refuge_ALG > 0.0:
                edib *= xalg / (xalg + p.K_refuge_ALG)
            falg = falg * edib
            w = fh + fs + falg + feps
            if w > 1e-12:
                grazed_ok = True
                fh, fs, falg, feps = fh / w, fs / w, falg / w, feps / w
                adc_dm_floc = fh * p.ADC_DM_H + fs * p.ADC_DM_S + falg * p.ADC_DM_ALG + feps * p.ADC_DM_EPS
                adc_e_floc = fh * p.ADC_E_H + fs * p.ADC_E_S + falg * p.ADC_E_ALG + feps * p.ADC_E_EPS

                es_um = p.a_ES * (self.W ** p.b_ES)
                eta_filt = 1.0 / (1.0 + math.exp(-p.k_sieving * (p.d_floc_um - es_um)))
                eta_vis = p.eta_max_vis * math.exp(-self.W / p.W_vis)
                eta_capt = min(1.0, p.eta_mucus + (1.0 - p.eta_mucus) * eta_filt + eta_vis)

                deficit = max(0.0, 1.0 - dig / r_phys) if r_phys > 1e-9 else 0.0
                v_filt_m3_d = 0.024 * p.V_filt_max * (self.W ** p.b_pump) * (1.0 + p.k_comp_grazing * deficit)
                term_filt = v_filt_m3_d * tss_tot * eta_capt * f_tss_app
                term_stom = max(
                    0.0, p.R_stom_max * self.W - self.gut_feed_g / max(1e-9, self.N)
                ) * k_gut_eff
                ref_daily = ration_pleine / max(1e-9, self.N)       # moins d'aliment ne réduit pas le floc permis
                term_cap = (p.f_floc_diet_max * ref_daily * f_tss_app) if p.f_floc_diet_max > 0.0 else float("inf")
                i_floc_ms = min(term_filt, term_stom, term_cap)
                cod_avail = pool_cod * self.V
                cod_desired = i_floc_ms * frac_org * self.N / conv_org
                r_g_max = min(1.0, 0.5 / max(1e-9, dt_macro))
                cod_grazed = min(cod_desired, r_g_max * cod_avail)
                r_g = cod_grazed / cod_avail

        if not grazed_ok:
            deficit = 0.0
            adc_dm_floc = p.ADC_DM_H
            adc_e_floc = p.ADC_E_H
            cod_grazed = r_g = 0.0
            fh = fs = falg = feps = 0.0
            i_floc_ms = term_filt = term_stom = term_cap = 0.0

        n_grazed = cod_grazed * (I_N_XH * fh + I_N_XS * fs + I_N_XALG * falg + I_N_XEPS * feps)
        p_grazed = cod_grazed * (I_P_XH * fh + I_P_XS * fs + I_P_XALG * falg + I_P_XEPS * feps)
        cod_fec_floc = cod_grazed * (1.0 - adc_dm_floc)
        n_fec_floc = I_N_XS * cod_fec_floc
        p_fec_floc = I_P_XS * cod_fec_floc
        grazed_ms = cod_grazed * conv_org

        DE_pellet = dig * de_sp
        DE_floc = grazed_ms * p.GE_floc * adc_e_floc
        DE = DE_pellet + DE_floc
        if p.ne_on:
            starch_feed = p.starch_frac_nfe * carb_feed
            nsp_feed = carb_feed - starch_feed
            ne_pellet = (p.ne_cp * dig * adc_p_pellet * cp
                         + p.ne_fat * dig * adc_fat * fat_feed
                         + p.ne_starch * dig * p.ADC_Starch * starch_feed
                         + p.ne_nsp * dig * p.ADC_NSP * nsp_feed)
            ne_floc = DE_floc * p.k_g
            f_fhp_t = p.q10_fhp ** ((tc - p.t_ref_fhp) / 10.0)
            e_maint = (self.N * (p.fhp_ref / (1000.0 ** p.b_e)) * (self.W ** p.b_e)
                       * f_fhp_t * (1.0 + p.c_pump_maint * deficit))
            e_maint_ref = e_maint / f_fhp_t
            dE_net = ne_pellet + ne_floc - e_maint
        else:
            f_maint_t = p.q10_maint ** ((tc - p.t_ref_maint) / 10.0)
            f_maint_ft = f_t if p.e_maint_ft_on else 1.0
            e_maint = self.N * p.a_E * (self.W ** p.b_e) * f_maint_ft * f_maint_t * (1.0 + p.c_pump_maint * deficit)
            e_maint_ref = e_maint / f_maint_t
            dE_net = DE - e_maint
        ed_body = p.a_ED + p.b_ED * self.W
        ed_inc = p.ed_inc_const if p.ed_inc_const > 0.0 else p.a_ED + 2.0 * p.b_ED * self.W

        can_catab = p.fasting_catab_on and (o2 > 0.05)
        k_energy = 1.0 if p.ne_on else p.k_g
        # Une seule droite, nourri ou à jeun : énergie gardée = k_g × (énergie digérée − entretien).
        # À jeun : 0,64 × 70 = 45 kJ/kg^0,8/j ; mesuré 25 à 44 vers 28 °C (REFERENCES.md n° 50).
        bilan = dE_net if can_catab else max(0.0, dE_net)
        dw_energy = k_energy * bilan / (max(1e-9, self.N) * ed_inc)

        DP_pellet = 6.25 * n_dig * adc_p_pellet
        if cod_grazed > 0.0:
            dp_floc_raw = 6.25 * p.f_prot_floc * cod_grazed * (
                p.ADC_P_H * I_N_XH * fh + p.ADC_P_S * I_N_XS * fs
                + p.ADC_P_ALG * I_N_XALG * falg + p.ADC_P_EPS * I_N_XEPS * feps
            )
            prot_floc = 6.25 * n_grazed / grazed_ms
            prot_max = p.prot_floc_max / (1.0 - _CENDRES_FLOC)      # par g de matière organique
            if 0.0 < prot_max < prot_floc:
                dp_floc_raw *= prot_max / prot_floc
            DP_floc = min(dp_floc_raw, 6.25 * max(0.0, n_grazed - n_fec_floc))
        else:
            DP_floc = 0.0
        DP = DP_pellet + DP_floc
        p_maint = self.N * p.a_P * (self.W ** p.b_p)
        dP_net = DP - p_maint
        if not can_catab or dP_net >= 0.0:
            dP = p.k_p * max(0.0, dP_net)
            dw_protein = dP / (max(1e-9, self.N) * p.PD_fish)
        else:
            dP = 0.0
            dw_protein = dP_net / (max(1e-9, self.N) * p.PD_fish)

        limiting = "protein" if dw_protein <= dw_energy else "energy"
        dw = min(dw_energy, dw_protein)
        if self.W > 0.0 and dw < 0.0:
            dw = max(dw, -0.5 * self.W)
        growth = self.N * dw

        # Mortalité basale + stress aigu/chronique (O2, UIA, NO2 modulé par Cl-, H2S, T° extrême)
        z_base = p.Z_0 * (self.W ** (-p.b_Z))
        z_stress = 0.0
        z_uia_avoided = 0.0                  # mortalité évitée par le probiotique (NH3, O2, NO2)
        if o2 < p.DO_crit:
            z_o2 = p.Z_o2_max * ((p.DO_crit - o2) / p.DO_crit) ** 2
            z_stress += z_o2 * (1.0 - prot_stress)
            z_uia_avoided += z_o2 * prot_stress
        if uia > p.UIA_crit_mort:
            z_uia = p.Z_tox_max * ((uia - p.UIA_crit_mort) / (p.UIA_crit_mort + uia)) ** 2
            evite = z_uia * min(1.0, max(0.0, p.probiotic_uia_protection * self.probiotic_eff))
            z_uia_avoided += evite
            z_stress += z_uia - evite
        no2_crit_eff = p.NO2_crit_mort * cl_prot
        if no2 > no2_crit_eff:
            z_no2 = p.Z_tox_max * ((no2 - no2_crit_eff) / (no2_crit_eff + no2)) ** 2
            z_stress += z_no2 * (1.0 - prot_stress)
            z_uia_avoided += z_no2 * prot_stress
        if h2s_free > p.H2S_crit_mort:
            z_stress += p.Z_tox_max * ((h2s_free - p.H2S_crit_mort) / (p.H2S_crit_mort + h2s_free)) ** 2
        if p.Z_temp_max > 0.0:
            if tc > p.T_max:
                z_stress += p.Z_temp_max * min(4.0, ((tc - p.T_max) / 4.0) ** 2)
            elif tc < p.T_min:
                z_stress += p.Z_temp_max * min(4.0, ((p.T_min - tc) / 4.0) ** 2)
        Z = min(1.0, z_base + z_stress)
        if o2 < p.O2_anoxie:
            Z += p.Z_anoxie_max * (1.0 - o2 / p.O2_anoxie)
        if self.morts_imposees_d is not None:            # répartis sur la journée, jamais plus que N
            Z = min(max(0.0, self.morts_imposees_d) / max(1e-9, self.N), 1.0 / max(1e-9, dt_macro))
            z_uia_avoided = 0.0
        dead_mass = Z * self.N * self.W

        feces = dig * (1.0 - adc_dm_feed)
        ash = (eaten + uneaten) * f_ash_c if p.xmin_on else 0.0
        cod_fec = feces * p.beta_COD_feces
        cod_dig = dig * p.beta_COD_feed
        cod_eaten = eaten * p.beta_COD_feed
        cod_uneaten = uneaten * p.beta_COD_feed

        # Fèces : N et P réels = parts non digérées (ADC_P, ADC_phos). XS n'en porte que ce
        # que sa composition fixe permet ; le reste de la DCO va en XF (sans N ni P) et
        # l'excédent éventuel de N/P passe en TAN/PO4 (lixiviation).
        n_fec_true = n_dig * (1.0 - adc_p_pellet)
        p_fec_true = dig * p_feed_c * (1.0 - p.ADC_phos)
        cod_fec_xs = max(0.0, min(cod_fec, n_fec_true / I_N_XS, p_fec_true / I_P_XS))
        cod_fec_xf = cod_fec - cod_fec_xs
        n_fec_leach = n_fec_true - I_N_XS * cod_fec_xs
        p_fec_leach = p_fec_true - I_P_XS * cod_fec_xs
        # Aliment perdu : composition réelle du granulé, même partage XS / XF / dissous.
        n_un_true = uneaten * (cp / 6.25)
        p_un_true = uneaten * p_feed_c
        cod_un_xs = max(0.0, min(cod_uneaten, n_un_true / I_N_XS, p_un_true / I_P_XS))
        cod_un_xf = cod_uneaten - cod_un_xs
        n_un_leach = n_un_true - I_N_XS * cod_un_xs
        p_un_leach = p_un_true - I_P_XS * cod_un_xs
        n_fec = n_fec_true
        n_ret = (p.PD_fish * growth) / 6.25 if (can_catab and growth < 0.0) else (
            max(0.0, min(dP, p.PD_fish * growth)) / 6.25)
        n_dead = dead_mass * p.PD_fish / 6.25
        tan_raw = n_dig + n_grazed - n_fec - n_fec_floc - n_ret
        p_n_diss = max(0.0, tan_raw)
        catab_n = max(0.0, -tan_raw)
        f_uree = p.f_uree_basal + p.f_uree_max * uia / (p.UIA_50 + uia)
        urea_n = f_uree * p_n_diss
        tan = (1.0 - f_uree) * p_n_diss + n_fec_leach + n_un_leach

        p_dig = dig * p_feed_c
        p_eaten = eaten * p_feed_c
        p_uneaten = p_un_true
        p_fec = p_fec_true
        if can_catab and growth < 0.0:
            p_ret = p.P_body * growth
        else:
            p_abs = max(0.0, p_dig + p_grazed - p_fec - p_fec_floc)
            p_ret = min(max(0.0, p.P_body * growth), p_abs)
        p_dead = p.P_body * dead_mass
        p_raw = p_dig + p_grazed - p_fec - p_fec_floc - p_ret
        p_diss = max(0.0, p_raw) + p_fec_leach + p_un_leach
        catab_p = max(0.0, -p_raw)

        cod_body = growth * ed_inc / p.Q_ox
        cod_dead = dead_mass * ed_body / p.Q_ox
        w_de = DE_floc / DE if DE > 0.0 else 0.0
        cod_body_floc = cod_body * w_de
        cod_body_pellet = cod_body - cod_body_floc
        cod_resp_floc = max(0.0, cod_grazed - cod_body_floc - cod_fec_floc)
        r_o2 = max(0.0, cod_dig - cod_body_pellet - cod_fec)
        r_o2_cap = 0.5 * o2 * self.V / max(1e-9, dt_macro)
        if r_o2 + cod_resp_floc > r_o2_cap and o2 < 0.5:
            scale_o2 = r_o2_cap / max(1e-12, r_o2 + cod_resp_floc)
            r_o2 *= scale_o2
            cod_resp_floc *= scale_o2
        cod_residual = (cod_dig - cod_body_pellet - cod_fec - r_o2
                        + cod_grazed - cod_body_floc - cod_fec_floc - cod_resp_floc)

        c_dig = dig * f_c_c
        c_eaten = eaten * f_c_c
        c_uneaten = C_COD_ORG * cod_uneaten
        c_grazed = C_COD_ORG * cod_grazed
        c_body = C_COD_ORG * cod_body
        c_fec = C_COD_ORG * cod_fec
        c_fec_floc = C_COD_ORG * cod_fec_floc
        c_dead = C_COD_ORG * cod_dead
        co2_c = r_o2 * p.RQ * MOLAR_MASS_C / 32.00
        co2_c_floc = C_COD_ORG * cod_resp_floc
        c_urea = UREA_C_PER_N * urea_n
        c_residual = c_dig + c_grazed - c_body - c_fec - c_fec_floc - co2_c - co2_c_floc - c_urea

        return {
            "eaten": eaten, "ration": ration, "dig": dig, "n_dig": n_dig, "n_in_meal": n_in_meal,
            "grazed_ms": grazed_ms,
            "de_pellet": DE_pellet, "de_floc": DE_floc,
            "dw": dw, "dw_energy": dw_energy, "dw_protein": dw_protein, "limiting": limiting,
            "Z": Z, "dead_mass": dead_mass,
            "tan": tan, "urea_n": urea_n, "r_o2": r_o2, "cod_resp_floc": cod_resp_floc,
            "cod_uneaten": cod_uneaten, "cod_fec": cod_fec, "cod_fec_floc": cod_fec_floc,
            "r_g": r_g, "cod_grazed": cod_grazed,
            "f_xh": fh, "f_xs": fs, "f_xalg": falg, "f_xeps": feps,
            "xh": xh, "xs": xs, "xalg": xalg, "xeps": xeps, "ash": ash,
            "i_floc_ms": i_floc_ms, "term_filt": term_filt,
            "term_stom": term_stom, "term_cap": term_cap,
            "co2_c": co2_c, "co2_c_floc": co2_c_floc, "p_diss": p_diss,
            "n_ret": n_ret, "n_dead": n_dead, "catab_n": catab_n, "n_uneaten": n_un_true,
            "cod_fec_xs": cod_fec_xs, "cod_fec_xf": cod_fec_xf,
            "cod_un_xs": cod_un_xs, "cod_un_xf": cod_un_xf,
            "c_body": c_body, "c_dead": c_dead, "c_eaten": c_eaten, "c_dig": c_dig, "c_uneaten": c_uneaten, "c_residual": c_residual,
            "cod_body": cod_body, "cod_dead": cod_dead, "cod_eaten": cod_eaten, "cod_dig": cod_dig, "cod_residual": cod_residual,
            "p_ret": p_ret, "p_dead": p_dead, "catab_p": catab_p, "p_eaten": p_eaten, "p_dig": p_dig, "p_uneaten": p_uneaten,
            "feed": nom_aliment,
            "cp": cp,
            "DP_pellet": DP_pellet,
            "DP_floc": DP_floc,
            "p_maint": p_maint,
            "e_maint": e_maint,
            "e_maint_ref": e_maint_ref,          # ramené à la température de référence (28 °C)
            "z_uia_avoided": z_uia_avoided,
        }

    def exchange(self, y: np.ndarray, dt_macro: float) -> FishExchange:
        f = self._fluxes(y, dt_macro)
        self._last_flux = f
        rates = np.zeros(S.N_STATES, dtype=float)
        V = self.V
        rates[S.TAN] = f["tan"] / V
        rates[S.UREA] = f["urea_n"] / V
        # NH4+ excrété : +1 eq/14 g N ; P dissous excrété sous forme H2PO4- (cation associé) :
        # le solveur compte le P à partir de H3PO4, donc +P_excr_alk_eq_mol eq/mol P.
        alk_p_eq = f["p_diss"] * self.p.P_excr_alk_eq_mol / MOLAR_MASS_P   # eq/j
        rates[S.ALK] = (f["tan"] * ALK_PER_N + alk_p_eq) / V
        rates[S.O2] = -(f["r_o2"] + f["cod_resp_floc"]) / V
        cg = f["cod_grazed"] / V
        rates[S.XS] = (f["cod_fec_xs"] + f["cod_un_xs"] + f["cod_fec_floc"]) / V - cg * f["f_xs"]
        rates[S.XF] = (f["cod_fec_xf"] + f["cod_un_xf"]) / V
        rates[S.XH] = -cg * f["f_xh"]
        rates[S.XALG] = -cg * f["f_xalg"]
        rates[S.XEPS] = -cg * f["f_xeps"]
        rates[S.XMIN] = f["ash"] / V
        rates[S.DIC] = (f["co2_c"] + f["co2_c_floc"]) / V
        rates[S.PO4] = f["p_diss"] / V

        fish_body = np.array([
            f["n_ret"] - f["n_dead"] - f["catab_n"] + (f["n_in_meal"] - f["n_dig"]),
            f["c_body"] - f["c_dead"] + (f["c_eaten"] - f["c_dig"]),
            f["cod_body"] - f["cod_dead"] + (f["cod_eaten"] - f["cod_dig"]),
            f["p_ret"] - f["p_dead"] - f["catab_p"] + (f["p_eaten"] - f["p_dig"]),
            0.0, 0.0,
        ], dtype=float)
        solids = np.array([f["n_dead"], f["c_dead"], f["cod_dead"], f["p_dead"], 0.0, 0.0], dtype=float)
        feed_ext = np.array([
            f["n_in_meal"] + f["n_uneaten"],
            f["c_eaten"] + f["c_uneaten"],
            f["cod_eaten"] + f["cod_uneaten"],
            f["p_eaten"] + f["p_uneaten"],
            # Cations minéraux de l'aliment (Ca, K, Na...) qui accompagnent le P dissous excrété :
            # charge apportée = -ALK ajoutée (l'ALK porte la charge -1 dans COMP).
            0.0, -alk_p_eq,
        ], dtype=float)
        closure = np.array([0.0, f["c_residual"], f["cod_residual"], 0.0, 0.0, 0.0], dtype=float)
        return FishExchange(
            rates=rates, fish_body=fish_body, solids=solids,
            feed_ext=feed_ext, closure=closure,
            tan_load_gN_m3_d=(f["tan"] + f["urea_n"]) / V,
            limiting_nutrient=str(f["limiting"]),
        )

    def advance(self, dt_eff: float) -> None:
        f = self._last_flux
        p = self.p
        n_prev = self.N
        self.gut_feed_g = max(0.0, self.gut_feed_g + (f["eaten"] - f["dig"]) * dt_eff)
        self.gut_n_g = max(0.0, self.gut_n_g + (f["n_in_meal"] - f["n_dig"]) * dt_eff)
        self.W = max(0.0, self.W + f["dw"] * dt_eff)
        self.N = max(0.0, self.N * (1.0 - f["Z"] * dt_eff))
        self.n_excr_g += (f["tan"] + f["urea_n"]) * dt_eff
        self._w08_days += self.N * (self.W ** p.b_e) * dt_eff
        self.maint_kj += f["e_maint"] * dt_eff
        self.maint_ref_kj += f["e_maint_ref"] * dt_eff
        self.feed_eaten_g += f["eaten"] * dt_eff
        self.feed_ration_g += f["ration"] * dt_eff
        name = f.get("feed") or ""
        if name:
            self.eaten_by_feed[name] = self.eaten_by_feed.get(name, 0.0) + f["eaten"] * dt_eff
            self.ration_by_feed[name] = self.ration_by_feed.get(name, 0.0) + f["ration"] * dt_eff
        self.cp_last = float(f.get("cp", 0.0))
        k_p = max(1e-9, p.k_p)
        self._plateau_D += f["dw_energy"] * n_prev * p.PD_fish / k_p * dt_eff
        self._plateau_floc += f["DP_floc"] * dt_eff
        self._plateau_maint += f["p_maint"] * dt_eff
        if self.cp_last > 0.0:
            self._plateau_q += f["DP_pellet"] / self.cp_last * dt_eff
        self._cp_q += f["eaten"] * self.cp_last * dt_eff
        self._eaten_q += f["eaten"] * dt_eff
        self.grazed_ms_g += f["grazed_ms"] * dt_eff
        self.de_pellet_kj += f["de_pellet"] * dt_eff
        self.de_floc_kj += f["de_floc"] * dt_eff
        self.dead_g += f["dead_mass"] * dt_eff
        self.probiotic_saved += f.get("z_uia_avoided", 0.0) * n_prev * dt_eff

    @property
    def cp_plateau_mean(self) -> float:
        if self._plateau_q <= 1e-12:
            return 0.0
        cp_p = (self._plateau_D - self._plateau_floc + self._plateau_maint) / self._plateau_q
        return min(1.0, max(0.0, cp_p))

    @property
    def cp_feed_mean(self) -> float:
        if self._eaten_q <= 1e-12:
            return 0.0
        return self._cp_q / self._eaten_q


# Nawwab 1987 n'a rien mesuré sous 10,5 g : prolongée à 0,66 g, sa courbe donnerait 30 % du poids par
# jour. Début du raccord (5 g) : choix du projet, sans effet mesuré sur les essais (n° 51).
_RACCORD_APPETIT_G = (5.0, 10.5)


def appetit_max(p: FishParams, w_g: float) -> float:
    """Plus grand appétit d'un poisson de ce poids, sans aucun frein (g d'aliment par jour)."""
    base = p.a_F * w_g ** p.b_F
    bas, haut = _RACCORD_APPETIT_G
    part = min(1.0, max(0.0, (w_g - bas) / (haut - bas)))
    return base + part * max(0.0, p.a_F_petit * w_g ** p.b_F_petit - base)
