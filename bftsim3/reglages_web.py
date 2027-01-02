"""Réglages d'un scénario, décrits pour le formulaire du tableau de bord web.

Mêmes réglages, mêmes bornes et mêmes aides que la barre latérale de Streamlit
(``dashboard_advanced._sidebar``) ; un test compare les deux. Le navigateur affiche cette
description et renvoie des valeurs, que ``verifier`` contrôle avant tout calcul.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

import pandas as pd

from bftsim3.libelles import SOURCES_CARBONE

BOUE_TOTALE, BOUE_ORGANIQUE = "Total MS (g MS/m²)", "Organique seul (g COD/m²)"
MAX_PANNES = 50
# Plafond du floc mangé, en % de la ration : plage publiée (catalogue.PLAGES_LITTERATURE,
# REFERENCES.md n° 52). 0 voudrait dire « sans plafond » dans le moteur : jamais proposé.
PLAFONDS_FLOC = tuple(range(15, 61))
PROTEINES_FLOC = tuple(range(22, 35))      # % de la matière sèche, plage mesurée (REFERENCES.md n° 54)
AIDE_PLAFOND_FLOC = (
    "Floc mangé au maximum, en % de la ration complète de la table (f_floc_diet_max) : donner moins "
    "d'aliment ne le réduit pas. C'est lui qui limite le broutage dans le modèle. Plage : 15 à 60 %, calculée à partir des publications ; aucune ne "
    "soutient plus de 56 %. Valeur du modèle : 24 %. Plus haut = plus de poids et un meilleur indice dans le calcul, sans preuve "
    "pour votre bassin : à caler avec les pesées. Choix du chercheur ou de l'administrateur.")
AIDE_PROTEINE_FLOC = (
    "Protéines du floc mangé, en % de sa matière sèche (prot_floc_max), avec 35 % de cendres. Mesuré dans "
    "les publications : 22 à 34 % selon le milieu, environ 30 % en grossissement. Valeur du modèle : "
    "34 %, le haut de la plage. Plus haut = plus de poids et un meilleur indice dans le calcul. Mettez la "
    "valeur de votre laboratoire si vous l'avez. Choix du chercheur ou de l'administrateur.")
# Réglages du floc : choix proposés, et le nom du 0, accepté seulement s'il vient du scénario.
CHOIX_FLOC = {"floc_cap": (PLAFONDS_FLOC, "Sans plafond"), "floc_prot": (PROTEINES_FLOC, "Sans limite")}


@dataclass(frozen=True)
class Champ:
    """``genre`` : nombre, entier, choix, oui_non ou pannes. ``si`` : conditions d'affichage,
    chacune (clé, valeurs qui conviennent…) ; sinon le réglage est sans effet."""
    cle: str
    libelle: str
    unite: str
    genre: str
    aide: str
    mini: float = 0.0
    maxi: float = 0.0
    pas: float = 0.0
    choix: tuple[tuple[Any, str], ...] = ()
    si: tuple[tuple[Any, ...], ...] = ()


@dataclass(frozen=True)
class Section:
    cle: str
    titre: str
    resume: tuple[str, ...]            # réglages rappelés quand la section est repliée
    champs: tuple[Champ, ...]


def _paires(*valeurs: Any) -> tuple[tuple[Any, str], ...]:
    return tuple((v, str(v)) for v in valeurs)


SECTIONS: tuple[Section, ...] = (
    Section("bassin", "Bassin et poissons", ("duration", "n_fish", "volume", "t_c"), (
        Champ("duration", "Durée", "jours", "choix",
              "Nombre de jours d'élevage simulés, de la mise en charge à la récolte.",
              choix=_paires(10, 30, 60, 90, 120, 150, 180)),
        Champ("n_fish", "Poissons", "alevins", "nombre",
              "Nombre d'alevins mis dans le bassin au départ.",
              mini=100.0, maxi=20000.0, pas=100.0),
        Champ("w0", "Poids initial", "g", "nombre",
              "Poids moyen d'un alevin le jour de la mise en charge.",
              mini=1.0, maxi=200.0, pas=1.0),
        Champ("volume", "Volume", "m³", "nombre",
              "Volume d'eau du bassin.",
              mini=1.0, maxi=2000.0, pas=1.0),
        Champ("depth", "Profondeur", "m", "nombre",
              "Hauteur d'eau. Elle sert à calculer la surface du fond, où la boue se dépose.",
              mini=0.3, maxi=4.0, pas=0.1),
        Champ("t_c", "Température", "°C", "nombre",
              "Température moyenne de l'eau. Le tilapia grandit le mieux vers 28-30 °C.",
              mini=23.0, maxi=32.0, pas=0.5),
        Champ("temp_amp", "Écart jour-nuit", "°C", "nombre",
              "Écart de température entre le jour et la nuit. 0 = eau à température fixe (bassin "
              "chauffé ou couvert) ; 2 à 4 °C = serre ou plein air.",
              mini=0.0, maxi=6.0, pas=0.5),
    )),
    Section("pilote", "Pilotage automatique", ("pilot_on", "ration", "do"), (
        Champ("pilot_on", "Pilote automatique", "", "oui_non",
              "Un « éleveur automatique » qui surveille l'eau pendant le cycle : il baisse la "
              "ration quand l'O₂, l'ammoniac, le nitrite, le H₂S ou les MES (au-delà de 500) "
              "deviennent dangereux, freine le carbone quand la purge ne suffit plus à tenir la MES"
              " visée et augmente l'O₂ visé quand la biomasse grossit. Décoché : ration fixe, "
              "carbone sans frein."),
        Champ("ration", "Ration", "de la table", "nombre",
              "Quantité d'aliment donnée, en part de la table d'alimentation (1,00 = toute la "
              "table, 0,82 = 82 %). Le pilote ne donne jamais plus ; il donne moins seulement quand"
              " l'eau devient dangereuse ou que le floc nourrit déjà les poissons. Plage publiée en "
              "biofloc : réduire de 0 à 25 % (1,00 à 0,75) ; au-delà, la croissance baisse.",
              mini=0.75, maxi=1.0, pas=0.01),
        Champ("do", "Oxygène visé", "mg/L", "nombre",
              "En dessous de cette valeur, l'aération est renforcée. Ce n'est ni l'O₂ réel de "
              "l'eau ni un minimum garanti : l'aération de base (k_La) tourne toujours, même "
              "au-dessus. Plus haut = plus de sécurité, mais plus d'électricité. 5 mg/L est un "
              "bon repère.",
              mini=3.0, maxi=7.0, pas=0.25),
        Champ("ff_min", "Ration plancher", "", "nombre",
              "Ration de base la plus basse que le pilote accepte : si votre ration est plus basse,"
              " il la remonte à ce niveau. En cas de danger (O₂ très bas, ammoniac…), il peut "
              "couper en dessous.",
              mini=0.4, maxi=0.8, pas=0.01,
              si=(("pilot_on", True),)),
        Champ("hypoxia", "Seuil d'oxygène bas", "mg/L", "nombre",
              "Oxygène en dessous duquel le pilote réduit la ration : un poisson qui manque d'air "
              "digère mal et l'aliment pollue l'eau.",
              mini=1.5, maxi=5.0, pas=0.1,
              si=(("pilot_on", True),)),
        Champ("uia_alert", "Seuil d'ammoniac toxique (NH₃)", "mg N/L", "nombre",
              "Ammoniac toxique (NH₃) au-dessus duquel le pilote réduit la ration.",
              mini=0.02, maxi=0.3, pas=0.01,
              si=(("pilot_on", True),)),
        Champ("fcr_max", "FCR à ne pas dépasser", "", "nombre",
              "Indice de consommation à ne pas dépasser (kg d'aliment pour 1 kg de poisson gagné). "
              "Il ne change pas le calcul : s'il est dépassé à la fin, une recommandation « revoir "
              "la ration » s'affiche.",
              mini=1.1, maxi=1.6, pas=0.01),
    )),
    Section("carbone", "Source de carbone", ("carbon", "ratio_cn", "carbon_mode"), (
        Champ("carbon", "Produit", "", "choix",
              "Produit sucré ou amylacé ajouté pour nourrir les bactéries du floc, qui transforment"
              " l'ammoniac en floc (mélasse, farine, son…).",
              choix=tuple(SOURCES_CARBONE.items())),
        Champ("ratio_cn", "Ratio C:N", "g COD/g N", "nombre",
              "Quantité de carbone donnée pour chaque gramme d'ammoniac à traiter. 15 à 20 est la "
              "valeur classique du biofloc ; plus haut = plus de floc et plus de besoin en oxygène.",
              mini=8.0, maxi=25.0, pas=0.1),
        Champ("carbon_mode", "Apport", "", "choix",
              "Continu : un peu de carbone en permanence, selon l'ammoniac rejeté par les poissons "
              "; le pilote le réduit quand l'oxygène baisse. Une fois par jour : méthode classique "
              "d'Avnimelech, un apport à l'heure choisie, dosé sur l'ammoniac rejeté depuis la "
              "veille. Quand le TAN dépasse le seuil : le TAN est contrôlé chaque jour à l'heure "
              "choisie ; au-dessus du seuil, un apport dosé sur le TAN présent dans l'eau, sinon "
              "rien.",
              choix=(("continu", "En continu, réglé par le pilote"),
                ("quotidien", "Une fois par jour (Avnimelech)"),
                ("tan", "Seulement si le TAN dépasse le seuil"))),
        Champ("carbon_heure", "Heure de l'apport", "h", "entier",
              "Modes « une fois par jour » et « quand le TAN dépasse le seuil » : heure de "
              "l'apport, ou du contrôle du TAN. Sans effet en continu.",
              mini=0, maxi=23, pas=1,
              si=(("carbon_mode", "quotidien", "tan"),)),
        Champ("carbon_seuil", "Seuil de TAN", "mg N/L", "nombre",
              "Mode « quand le TAN dépasse le seuil » seulement.",
              mini=0.5, maxi=5.0, pas=0.1,
              si=(("carbon_mode", "tan"),)),
    )),
    Section("purge", "Purge du floc", ("purge_on", "tss"), (
        Champ("purge_on", "Purge", "", "oui_non",
              "Purge selon les MES (TSS) : à chaque intervalle de purge, si les matières en "
              "suspension (floc + matière minérale) dépassent la cible, on retire juste assez d'eau"
              " chargée de floc pour revenir à la cible. Le même volume d'eau claire est remis "
              "aussitôt. Le volume purgé est donné dans la Synthèse et dans l'onglet Actions."),
        Champ("tss", "Floc visé (TSS)", "g MS/m³", "entier",
              "Quantité de floc en suspension (MES) au-delà de laquelle on purge le décanteur. Trop"
              " de floc gêne les branchies et consomme l'oxygène. 450 g/m³ ≈ 45 mL/L au cône "
              "Imhoff.",
              mini=250, maxi=650, pas=10),
        Champ("c_conc", "Concentration du floc purgé", "×", "nombre",
              "Combien de fois l'eau purgée est plus chargée que l'eau du bassin (le floc décanté "
              "sort épais). Plus c'est haut, moins on jette d'eau pour sortir le même floc.",
              mini=1.0, maxi=20.0, pas=0.5,
              si=(("purge_on", True),)),
        Champ("interval", "Vérifier tous les", "jours", "nombre",
              "Tous les combien de jours on vérifie les MES et on purge si besoin.",
              mini=1.0, maxi=7.0, pas=1.0,
              si=(("purge_on", True),)),
    )),
    Section("boue", "Curage de la boue", ("drain_on",), (
        Champ("drain_on", "Curage du fond", "", "oui_non",
              "Retire la boue déposée au fond (vanne ou pompe du fond). La purge ne retire que le "
              "floc en suspension : sans curage, la boue s'accumule, pourrit et gâte l'eau."),
        Champ("drain_mode", "Critère", "", "choix",
              "Mesure de la boue qui déclenche le curage : toute la boue (organique + minérale) ou "
              "seulement la partie organique.",
              choix=((BOUE_TOTALE, "Boue totale"), (BOUE_ORGANIQUE, "Boue organique seule")),
              si=(("drain_on", True),)),
        Champ("drain_load_ms", "Boue totale visée", "g MS/m²", "entier",
              "Quantité de boue au fond (en grammes sec par m² de fond) au-delà de laquelle on "
              "cure. 200 g/m² est une couche mince.",
              mini=50, maxi=400, pas=10,
              si=(("drain_on", True), ("drain_mode", BOUE_TOTALE),)),
        Champ("drain_load_cod", "Boue organique visée", "g COD/m²", "entier",
              "Quantité de boue organique au fond au-delà de laquelle on cure.",
              mini=20, maxi=150, pas=5,
              si=(("drain_on", True), ("drain_mode", BOUE_ORGANIQUE),)),
        Champ("drain_int", "Vérifier tous les", "jours", "nombre",
              "Tous les combien de jours on vérifie la boue et on cure si besoin. 1 = chaque jour, "
              "comme une vidange quotidienne du cône central.",
              mini=1.0, maxi=14.0, pas=1.0,
              si=(("drain_on", True),)),
    )),
    Section("eau", "Eau, sel, alcalinité et phosphate", ("exch_on", "salt_on", "alk_on", "po4_on"), (
        Champ("exch_on", "Échange d'eau sur nitrates", "", "oui_non",
              "Remplace une partie de l'eau par de l'eau claire quand les nitrates (NO₃) dépassent "
              "la cible."),
        Champ("exch_no3", "Nitrates visés", "g N/m³", "entier",
              "Niveau de nitrates au-delà duquel on change de l'eau.",
              mini=50, maxi=250, pas=10,
              si=(("exch_on", True),)),
        Champ("exch_int", "Vérifier tous les", "jours", "nombre",
              "Tous les combien de jours on vérifie les nitrates.",
              mini=1.0, maxi=14.0, pas=1.0,
              si=(("exch_on", True),)),
        Champ("salt_on", "Sel automatique contre le nitrite", "", "oui_non",
              "Ajoute du sel quand le nitrite (NO₂) monte : le chlorure du sel empêche le nitrite "
              "d'entrer dans le sang des poissons."),
        Champ("salt_ratio", "Ratio Cl⁻ / NO₂⁻", "", "nombre",
              "Quantité de chlorure visée pour chaque gramme de nitrite. 6 et plus protège bien les"
              " poissons.",
              mini=4.0, maxi=12.0, pas=0.5,
              si=(("salt_on", True),)),
        Champ("alk_on", "Alcalinité minimum", "", "oui_non",
              "Ajoute du bicarbonate dès que l'alcalinité passe sous le minimum choisi. Le produit "
              "est compté dans les coûts. Sans ce réglage, le bicarbonate suit seulement le pH."),
        Champ("alk_min", "Minimum d'alcalinité", "mg CaCO₃/L", "nombre",
              "Niveau d'alcalinité à garder. Chaque dose remonte 20 mg/L au-dessus.",
              mini=40.0, maxi=200.0, pas=10.0,
              si=(("alk_on", True),)),
        Champ("po4_on", "Maintien du phosphate", "", "oui_non",
              "Ajoute du phosphore si l'eau en manque : sans phosphore, les bactéries du floc "
              "poussent mal."),
        Champ("po4_min", "Seuil de phosphate", "mg P/L", "nombre",
              "Niveau de phosphate en dessous duquel on en ajoute.",
              mini=0.02, maxi=0.2, pas=0.01,
              si=(("po4_on", True),)),
    )),
    Section("probiotique", "Probiotique", ("probiotic",), (
        Champ("probiotic", "Probiotique entretenu", "", "oui_non",
              "L'effet du probiotique est maintenu tout le cycle, comme le fait l'éleveur avec son "
              "produit habituel : pas de dose à saisir. Effets modélisés : meilleure digestion de "
              "l'aliment, moins de stress (appétit et survie quand l'O₂ baisse ou que NH₃ et NO₂ "
              "montent), eau meilleure (bactéries hétérotrophes +24 %, nitrification +20 %). Pas "
              "d'effet sur la mortalité de fond. Les réglages qui suivent en fixent l'ampleur."),
        Champ("prob_dig", "Digestion améliorée", "%", "entier",
              "Gain de digestibilité de l'aliment (protéine, lipides, glucides, énergie). Les "
              "essais Bacillus chez le tilapia trouvent des enzymes plus actives et un FCR plus bas"
              " ; en biofloc l'effet est plus faible. 4 % par défaut, prudent.",
              mini=0, maxi=15, pas=1,
              si=(("probiotic", True),)),
        Champ("prob_stress", "Protection contre le stress", "%", "entier",
              "Part de la perte d'appétit (O₂ bas, NH₃, NO₂) et de la mortalité due à l'O₂ bas et "
              "au NO₂ évitée par le probiotique. 30 % par défaut.",
              mini=0, maxi=100, pas=5,
              si=(("probiotic", True),)),
        Champ("prob_prot", "Protection contre NH₃", "%", "entier",
              "Baisse de la mortalité due au NH₃ libre, à pleine dose. 65 % = Liao et al. 2023 "
              "(mortalité au challenge NH₃ aigu 25 % → 8,75 %). Ne joue que si le NH₃ libre dépasse"
              " le seuil de mortalité (0,15 mg N/L).",
              mini=0, maxi=100, pas=5,
              si=(("probiotic", True),)),
        Champ("prob_g_m3", "Dose de produit", "g/m³", "nombre",
              "Grammes de produit commercial par m³ d'eau à chaque apport. 3 g/m³ pour un produit à"
              " ~1e9 UFC/g (dose du fabricant dans un essai en bassins de 50 m³, 2025) ; 0,1 g/m³ "
              "pour un produit à 2,5e10 UFC/g (MDPI 2025). Sert au coût ; le prix au kg est avec "
              "les autres prix.",
              mini=0.0, maxi=100.0, pas=0.1,
              si=(("probiotic", True),)),
        Champ("prob_int_j", "Un apport tous les", "jours", "nombre",
              "Intervalle entre deux apports de produit. Coût = dose × volume × nombre d'apports × "
              "prix au kg, compté seulement si le probiotique est coché.",
              mini=1.0, maxi=30.0, pas=1.0,
              si=(("probiotic", True),)),
    )),
    Section("systeme", "Aération et aliment", ("kla", "floc_cap"), (
        Champ("kla", "Aération k_La à 20 °C", "1/h", "nombre",
              "Vitesse à laquelle l'oxygène de l'air passe dans l'eau propre à 20 °C. Ce n'est "
              "pas une puissance : elle dépend de l'aérateur, du volume et du brassage. "
              "Puissance de base (kW) = k_La × 9,09 × volume (m³) ÷ 1000 ÷ rendement de "
              "l'aérateur. L'onglet Oxygène du résultat donne le besoin du bassin.",
              mini=1.0, maxi=15.0, pas=0.5),
        Champ("sae", "Rendement de l'aérateur", "kg O₂/kWh", "nombre",
              "Oxygène transféré dans l'eau propre pour 1 kWh (SAE, sur la fiche du fabricant). "
              "Il change l'électricité et son coût, pas l'oxygène de l'eau ni les poissons. 1,6 "
              "est une hypothèse : un aérateur ancien peut être sous 1, un très bon vers 2.",
              mini=0.5, maxi=4.0, pas=0.1),
        Champ("alpha", "α eau chargée / eau propre", "", "nombre",
              "Perte d'efficacité de l'aération en eau chargée de floc par rapport à l'eau propre "
              "(1 = aucune perte, 0,6 = 40 % de perte).",
              mini=0.3, maxi=1.0, pas=0.01),
        Champ("alpha_tss", "α : perte par TSS", "m³/g MS", "nombre",
              "Combien l'aération perd d'efficacité pour chaque gramme de floc en plus. Réglage de "
              "spécialiste : laisser la valeur par défaut.",
              mini=0.0, maxi=0.0005, pas=1e-05),
        Champ("cp_scale", "Échelle des protéines (table FAO)", "", "nombre",
              "Multiplie la protéine de tous les aliments : ceux du programme par tranche et la "
              "table FAO. 1,0 = aliment tel quel ; 0,85 = 15 % de protéine en moins (28 % devient "
              "23,8 %). Le prix ne change pas.",
              mini=0.85, maxi=1.15, pas=0.01),
        Champ("floc_cap", "Floc mangé au maximum (% ration complète)", "", "choix",
              AIDE_PLAFOND_FLOC, choix=tuple((x, f"{x} %") for x in PLAFONDS_FLOC)),
        Champ("floc_prot", "Protéines du floc (% matière sèche)", "", "choix",
              AIDE_PROTEINE_FLOC, choix=tuple((x, f"{x} %") for x in PROTEINES_FLOC)),
        Champ("ration_ft", "Ration selon la température", "", "oui_non",
              "Coché : les poissons mangent moins quand l'eau est froide ou trop chaude. Décoché : "
              "la table est suivie quelle que soit la température."),
        Champ("ration_app", "Arrêter de nourrir quand ils ne mangent plus", "", "oui_non",
              "Coché : la ration ne dépasse pas ce que les poissons peuvent manger (eau froide, trop "
              "chaude, ou bassin très chargé) : moins d'aliment perdu, eau plus propre, mais croissance "
              "plus lente, car l'aliment perdu nourrit aussi le floc. Décoché : la table est donnée "
              "en entier."),
        Champ("ed_inc", "Énergie du gain", "kJ/g", "choix",
              "Énergie stockée par gramme de poisson gagné (ed_inc_const). Plage de la littérature "
              ": 6,0 (Xie et al. 1997) à 6,8 (Lupatsch et al. 2010) ; défaut 6,3. Le contrôle "
              "interne du modèle (composition corporelle) attend 6,31. « Ancienne droite » = a_ED +"
              " 2·b_ED·W, sans source, qui monte à 10,6 kJ/g en fin de cycle.",
              choix=((0.0, "Ancienne droite (sans source)"),
                *((x, f"{x:.1f}".replace(".", ",")) for x in (round(6.0 + 0.1 * i, 1) for i in range(9))))),
        Champ("ne_on", "Énergie nette (NE)", "", "oui_non",
              "À utiliser avec une énergie du gain fixe : avec l'ancienne droite, NE seule donne "
              "FCR 1,339."),
    )),
    Section("pannes", "Pannes d'aération", ("outages",), (
        Champ("outages", "Pannes", "", "pannes",
              "Coupures d'aération à simuler : jour de début, jour de fin, et part de l'air qui "
              "reste (0 = arrêt complet)."),
    )),
    Section("calcul", "Précision du calcul", ("precision",), (
        Champ("precision", "Précision", "", "choix",
              "Rapide ≈ 5× plus vite que Référence, écart < 0,01 % sur poids, FCR, O₂ min et NO₃ "
              "(validé sur 180 j). Référence = ancien réglage.",
              choix=_paires("Rapide", "Standard", "Référence")),
        Champ("dt_max", "Pas de calcul", "min", "choix",
              "Pas de calcul. Plus petit = plus précis mais plus lent. Laisser 15 min.",
              choix=_paires(5, 15, 30)),
        Champ("record", "Pas d'enregistrement", "min", "choix",
              "Tous les combien de minutes les valeurs sont gardées pour les graphiques.",
              choix=_paires(30, 60, 120)),
    )),
)
CHAMPS: dict[str, Champ] = {c.cle: c for s in SECTIONS for c in s.champs}


def valeurs_web(v: Mapping[str, Any]) -> dict[str, Any]:
    """Valeurs du formulaire web depuis celles des curseurs (``_widget_defaults``)."""
    out = {k: v[k] for k in CHAMPS}
    out["drain_load_ms"] = v["drain_load_ms_def"]
    out["drain_load_cod"] = v["drain_load_cod_def"]
    out["outages"] = [[float(x) for x in r] for r in v["outages"].itertuples(index=False)]
    return out


def sections(v: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Description du formulaire pour ce scénario. Les réglages du floc gardent la valeur du
    scénario même hors de la plage."""
    out = [asdict(s) for s in SECTIONS]
    for c in (c for s in out for c in s["champs"] if c["cle"] in CHOIX_FLOC):
        permis, zero = CHOIX_FLOC[c["cle"]]
        c["choix"] = [(x, zero if x == 0 else f"{x} %") for x in sorted({*permis, v[c["cle"]]})]
    return out


def _nombre(x: Any, nom: str, mini: float, maxi: float) -> float:
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{nom} : nombre attendu")
    if not mini <= x <= maxi:
        raise ValueError(f"{nom} : entre {mini:g} et {maxi:g}")
    return float(x)


def _pannes(lignes: Any) -> pd.DataFrame:
    if not isinstance(lignes, Sequence) or isinstance(lignes, str) or len(lignes) > MAX_PANNES:
        raise ValueError(f"Pannes : {MAX_PANNES} lignes au plus")
    out = []
    for i, r in enumerate(lignes, start=1):
        if not isinstance(r, Sequence) or isinstance(r, str) or len(r) != 3:
            raise ValueError(f"Panne {i} : début, fin et air restant attendus")
        debut = _nombre(r[0], f"Panne {i}, début", 0.0, 3650.0)
        fin = _nombre(r[1], f"Panne {i}, fin", 0.0, 3650.0)
        if fin <= debut:
            raise ValueError(f"Panne {i} : la fin doit venir après le début")
        out.append((debut, fin, _nombre(r[2], f"Panne {i}, air restant", 0.0, 1.0)))
    return pd.DataFrame(out, columns=["debut_j", "fin_j", "aer_mult"], dtype=float)


def verifier(valeurs: Mapping[str, Any], actuelles: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Valeurs reçues du navigateur → valeurs des curseurs ; ``ValueError`` si l'une ne convient
    pas (réglage inconnu, hors bornes, choix absent de la liste). ``actuelles`` : valeurs
    du scénario ; celles du floc sont acceptées telles quelles même hors de la plage."""
    out: dict[str, Any] = {}
    for cle, x in valeurs.items():
        c = CHAMPS.get(cle)
        if c is None:
            raise ValueError(f"réglage inconnu : {cle[:40]}")
        if cle in CHOIX_FLOC and actuelles is not None and not isinstance(x, bool) \
                and x == actuelles[cle]:
            out[cle] = actuelles[cle]
        elif c.genre == "oui_non":
            if not isinstance(x, bool):
                raise ValueError(f"{c.libelle} : oui ou non attendu")
            out[cle] = x
        elif c.genre == "choix":
            retenu: Any | None = next((v for v, _ in c.choix
                                          if not isinstance(x, bool) and v == x), None)
            if retenu is None:
                raise ValueError(f"{c.libelle} : choix inconnu")
            out[cle] = retenu
        elif c.genre == "pannes":
            out[cle] = _pannes(x)
        else:
            n = _nombre(x, c.libelle, c.mini, c.maxi)
            if c.genre == "entier" and n != int(n):
                raise ValueError(f"{c.libelle} : nombre entier attendu")
            out[cle] = int(n) if c.genre == "entier" else n
    return out
