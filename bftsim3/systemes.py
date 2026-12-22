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

# (bas, central, haut) ; unité dans le libellé. Sources : REFERENTIEL_RAS_ETANG.md.
Plage = tuple[float, float, float]


@dataclass
class Hypotheses:
    # Densité permise à la récolte
    dens_ras_aere: Plage = (30.0, 40.0, 60.0)          # kg/m³
    dens_ras_non_aere: Plage = (10.0, 15.0, 20.0)      # kg/m³
    rdt_etang_aere: Plage = (8.0, 9.6, 12.0)           # t/ha
    rdt_etang_non_aere: Plage = (4.0, 6.5, 7.0)        # t/ha
    profondeur_etang: Plage = (1.2, 1.2, 1.2)          # m (hypothèse fixe)
    # Survie
    surv_ras_aere: Plage = (0.85, 0.90, 0.95)
    surv_ras_non_aere: Plage = (0.85, 0.90, 0.97)
    surv_etang_aere: Plage = (0.80, 0.85, 0.90)
    surv_etang_non_aere: Plage = (0.70, 0.80, 0.85)
    # Aliment : aliment par kg de poisson, rapporté à celui du biofloc (le floc mangé en moins,
    # le gaspillage et l'eau plus froide la nuit en étang en plus, la nourriture naturelle en moins)
    fcr_rel_ras: Plage = (1.05, 1.10, 1.20)
    fcr_rel_etang_aere: Plage = (1.10, 1.25, 1.50)
    fcr_rel_etang_non_aere: Plage = (1.10, 1.30, 1.60)
    # Électricité RAS
    renouvellements_h: Plage = (0.5, 1.0, 2.0)         # volume du bassin pompé par heure
    hauteur_pompe_m: Plage = (2.0, 3.0, 5.0)
    rendement_pompe: Plage = (0.70, 0.65, 0.55)        # bas = meilleur rendement (moins de kWh)
    o2_par_kg_aliment: Plage = (0.4, 0.5, 0.6)         # kg O₂ par kg d'aliment (poissons + biofiltre)
    kg_o2_par_kwh: Plage = (2.0, 1.5, 1.0)             # efficacité de l'aération ou de l'oxygénation
    # Électricité étang
    aerateur_kw_ha: Plage = (4.0, 6.0, 8.0)
    aerateur_h_j: Plage = (6.0, 8.0, 12.0)
    hauteur_pompage_etang_m: Plage = (3.0, 5.0, 10.0)
    # Eau
    eau_neuve_ras: Plage = (0.02, 0.05, 0.10)          # part du volume par jour
    evaporation_mm_j: Plage = (3.0, 5.0, 7.0)          # évaporation nette (moins la pluie)
    infiltration_mm_j: Plage = (0.5, 2.0, 5.0)
    renouvellement_etang: Plage = (0.0, 0.01, 0.03)    # part du volume par jour

    def valeurs(self, k: int) -> dict[str, float]:
        """k = 0 bas, 1 central, 2 haut."""
        return {nom: v[k] for nom, v in self.__dict__.items()}


LIBELLES_HYP = {
    "dens_ras_aere": "RAS aéré : densité à la récolte (kg/m³)",
    "dens_ras_non_aere": "RAS non aéré : densité à la récolte (kg/m³)",
    "rdt_etang_aere": "Étang aéré : rendement (t/ha)",
    "rdt_etang_non_aere": "Étang non aéré : rendement (t/ha)",
    "profondeur_etang": "Étang : profondeur moyenne (m)",
    "surv_ras_aere": "RAS aéré : survie",
    "surv_ras_non_aere": "RAS non aéré : survie",
    "surv_etang_aere": "Étang aéré : survie",
    "surv_etang_non_aere": "Étang non aéré : survie",
    "fcr_rel_ras": "RAS : aliment par kg, par rapport au biofloc (×)",
    "fcr_rel_etang_aere": "Étang aéré : aliment par kg, par rapport au biofloc (×)",
    "fcr_rel_etang_non_aere": "Étang non aéré : aliment par kg, par rapport au biofloc (×)",
    "renouvellements_h": "RAS : volume du bassin pompé par heure",
    "hauteur_pompe_m": "RAS : hauteur de pompage (m)",
    "rendement_pompe": "Rendement des pompes",
    "o2_par_kg_aliment": "RAS aéré : oxygène à fournir (kg O₂ par kg d'aliment)",
    "kg_o2_par_kwh": "RAS aéré : oxygène apporté par kWh (kg O₂/kWh)",
    "aerateur_kw_ha": "Étang aéré : puissance des aérateurs (kW/ha)",
    "aerateur_h_j": "Étang aéré : heures d'aération par jour",
    "hauteur_pompage_etang_m": "Étang : hauteur de pompage de l'eau (m)",
    "eau_neuve_ras": "RAS : eau neuve par jour (part du volume)",
    "evaporation_mm_j": "Étang : évaporation nette (mm/jour)",
    "infiltration_mm_j": "Étang : infiltration (mm/jour)",
    "renouvellement_etang": "Étang : renouvellement d'eau (part du volume par jour)",
}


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
        survie=float(n[-1] / max(1e-9, n[0])))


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


def _ras(ref: Reference, h: dict[str, float], aere: bool) -> Resultat:
    dens = h["dens_ras_aere" if aere else "dens_ras_non_aere"]
    surv = h["surv_ras_aere" if aere else "surv_ras_non_aere"]
    poissons = dens / (ref.poids_final_g / 1000.0) / surv
    gain = dens - poissons * ref.poids_initial_g / 1000.0
    fcr = ref.fcr * h["fcr_rel_ras"]
    aliment = gain * fcr
    # Pompage : P (kW) = ρ g Q H / η, pour 1 m³ de bassin
    q_m3_s = h["renouvellements_h"] / 3600.0
    kw_pompe = G * q_m3_s * h["hauteur_pompe_m"] / h["rendement_pompe"]
    kwh_pompe = kw_pompe * 24.0 * ref.duree_j
    kwh_o2 = aliment * h["o2_par_kg_aliment"] / h["kg_o2_par_kwh"] if aere else 0.0
    eau = 1.0 + h["eau_neuve_ras"] * ref.duree_j
    return Resultat(dens, poissons, surv, aliment, kwh_pompe + kwh_o2, eau,
                    details={"kwh_pompage": kwh_pompe, "kwh_oxygene": kwh_o2, "fcr": fcr})


def _etang(ref: Reference, h: dict[str, float], aere: bool) -> Resultat:
    rdt = h["rdt_etang_aere" if aere else "rdt_etang_non_aere"]
    surv = h["surv_etang_aere" if aere else "surv_etang_non_aere"]
    prof = h["profondeur_etang"]
    dens = rdt * 1000.0 / (M3_PAR_HA * prof)              # kg/m³
    poissons = dens / (ref.poids_final_g / 1000.0) / surv
    gain = dens - poissons * ref.poids_initial_g / 1000.0
    fcr = ref.fcr * h["fcr_rel_etang_aere" if aere else "fcr_rel_etang_non_aere"]
    aliment = gain * fcr
    pertes_m_j = (h["evaporation_mm_j"] + h["infiltration_mm_j"]) / 1000.0
    eau = 1.0 + (pertes_m_j / prof + h["renouvellement_etang"]) * ref.duree_j
    kwh_pompage = eau * G * h["hauteur_pompage_etang_m"] / h["rendement_pompe"] / 3600.0
    kwh_aer = 0.0
    if aere:
        kwh_aer = h["aerateur_kw_ha"] / (M3_PAR_HA * prof) * h["aerateur_h_j"] * ref.duree_j
    return Resultat(dens, poissons, surv, aliment, kwh_pompage + kwh_aer, eau, rendement_t_ha=rdt,
                    details={"kwh_pompage": kwh_pompage, "kwh_aerateurs": kwh_aer, "fcr": fcr})


def _biofloc(ref: Reference) -> Resultat:
    v = max(1e-9, ref.volume_m3)
    return Resultat(ref.biomasse_finale_kg / v,
                    ref.biomasse_initiale_kg / (ref.poids_initial_g / 1000.0) / v,
                    ref.survie, ref.aliment_kg / v, ref.kwh / v, ref.eau_m3 / v,
                    details={"fcr": ref.fcr})


def calculer(ref: Reference, hyp: Hypotheses | None = None, k: int = 1) -> dict[str, Resultat]:
    h = (hyp or Hypotheses()).valeurs(k)
    return {
        "biofloc": _biofloc(ref),
        "ras_aere": _ras(ref, h, True),
        "ras_non_aere": _ras(ref, h, False),
        "etang_aere": _etang(ref, h, True),
        "etang_non_aere": _etang(ref, h, False),
    }


LIGNES = (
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
LIGNES_MEME_PRODUCTION = LIGNES[7:]


def tableau(ref: Reference, hyp: Hypotheses | None = None) -> dict[str, dict[str, tuple]]:
    """{ligne: {système: (central, min, max)}} ; min et max viennent des valeurs basses et hautes."""
    runs = [calculer(ref, hyp, k) for k in (0, 1, 2)]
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
        "l'oxygène quand il fait chaud et en fin de cycle."),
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
    "Ce tableau est une **aide à la décision**, pas une simulation : chaque système est rempli à sa "
    "densité permise tirée de la littérature, avec les mêmes poissons au départ, le même poids "
    "final et la même durée que le scénario biofloc. Les écarts entre systèmes comptent plus que "
    "les chiffres exacts. Ne sont pas comptés : coûts, investissement, chauffage, maladies, "
    "climat mois par mois, pluie. Les rendements d'étang publiés viennent d'essais de 100 à "
    "150 jours. Sources et statut de chaque valeur : REFERENTIEL_RAS_ETANG.md.")
