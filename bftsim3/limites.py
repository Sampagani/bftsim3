"""« Ce que le modèle ne sait pas » : une seule liste, lue par le tableau de bord et copiée dans
l'app mobile (``app-mobile/outils/cas_alertes.py`` écrit ``src/lib/limites.json``)."""
from __future__ import annotations

import math
import re

LIMITES: tuple[tuple[str, str], ...] = (
    ("Pas encore vérifié sur un vrai bassin",
     "Les réglages viennent de publications. Aucun cycle réel n'a encore servi à les vérifier. Le poids "
     "final et le bénéfice annoncés sont des ordres de grandeur, pas une promesse."),
    ("Les maladies",
     "Le modèle ne connaît ni bactérie, ni virus, ni parasite. Une maladie peut tuer une grande partie "
     "du bassin alors que le plan annonce 96 % de survie."),
    ("Les coupures de courant",
     "Un plan suppose que l'aération ne s'arrête jamais. En fin de cycle, quelques minutes sans air "
     "suffisent à mettre les poissons en danger. La mortalité sans oxygène est réglée sur d'autres "
     "espèces de tilapia : c'est un ordre de grandeur."),
    ("Les pertes des premiers jours",
     "Transport, tri et adaptation ne sont pas prévus. Indiquez vos pertes habituelles dans la fiche."),
    ("Les séquelles d'un stress",
     "Après un manque d'oxygène ou un pic de nitrite, le modèle fait repartir le poisson comme avant. "
     "En réalité il reste affaibli. Et deux stress en même temps sont pires que leur simple somme."),
    ("L'eau au-dessus de 30 °C",
     "Le poids calculé est probablement trop bas. Dans le modèle, la ration ne suit pas la température "
     "et tout manque d'énergie devient une perte de poids ; dans l'essai de Wageningen, le tilapia à "
     "32 °C perd surtout du gras. Rien n'a été trouvé à cette température au-dessus de 140 g."),
    ("Le nitrate",
     "Le modèle ne freine pas la croissance quand le nitrate s'accumule. Restez sous 300 mg/L si "
     "possible, et jamais au-dessus de 500."),
    ("Les tailles différentes",
     "Tous les poissons ont le même poids. Dans un vrai bassin il y a des petits et des gros : triez, "
     "et comptez les invendables dans la fiche."),
    ("Un seul prix de vente",
     "Le même prix est appliqué à tous les poissons, quelle que soit leur taille."),
    ("L'eau neuve",
     "L'installation des bactéries est simulée, mais sa durée réelle varie beaucoup d'une ferme à "
     "l'autre. Seules vos mesures d'ammoniac et de nitrite disent quand l'eau est prête."),
    ("La pluie et les fuites",
     "Seule l'évaporation indiquée dans la fiche est comptée. L'eau neuve est supposée sans ammoniac, "
     "sans fer et sans polluant."),
    ("Les morts laissés dans l'eau",
     "Le modèle suppose que les poissons morts sont retirés tout de suite. Sinon ils libèrent de "
     "l'ammoniac."),
    ("L'électricité",
     "Seule l'aération est comptée, à partir du rendement indiqué. Les pompes et la lumière ne le sont "
     "pas. Votre compteur est plus juste."),
    ("Les cas extrêmes",
     "Au-delà d'environ 40 kg de poisson par m³, ou si le tilapia grossit plus vite que dans les "
     "meilleurs essais publiés (de 79 à 814 g en 24 semaines), ne vous fiez pas aux résultats."),
    ("Les seuils d'alerte",
     "Ce sont des repères prudents. Ceux de l'oxygène et des morts du jour sont des choix de "
     "terrain, pas des limites démontrées."),
)

EAU_CHAUDE_C = 30.0          # au-dessus, le poids calculé est probablement trop bas (REFERENCES.md n° 33)
_RATION_REPERE = 0.82        # ration par défaut, celle du calcul ci-dessous


def ration_eau_chaude(t_c: float) -> float:
    """Part de la table de ration qui rend, à cette température, l'énergie de croissance de 28 °C.

    Ordre de grandeur calculé, PAS une valeur publiée : l'entretien (Q10 de 1,8) monte de 27 % à
    32 °C, soit 11 à 15 % d'aliment en plus de 50 à 400 g ; 13 % retenus à 32 °C."""
    hausse = 1.8 ** ((min(t_c, 32.0) - 28.0) / 10.0) - 1.0
    return _RATION_REPERE * (1.0 + 0.13 * max(0.0, hausse) / (1.8 ** 0.4 - 1.0))


def texte_eau_chaude(t_c: float, ration: float | None = None) -> str | None:
    """Avertissement au-dessus de 30 °C, avec un conseil de ration si elle est plus basse ; sinon None."""
    if not (math.isfinite(t_c) and t_c > EAU_CHAUDE_C):
        return None
    texte = (f"Eau à {t_c:.1f} °C : le poids calculé est probablement trop bas. Le modèle garde la même "
             "ration quand l'eau chauffe, alors que le poisson dépense plus d'énergie.")
    conseil = ration_eau_chaude(t_c)
    if ration is not None and ration < conseil - 0.005:
        texte += (f" Pour garder la croissance de 28 °C, il faudrait donner environ "
                  f"{100 * conseil:.0f} % de la table de ration au lieu de {100 * ration:.0f} % (notre calcul, pas une valeur publiée). "
                  "N'augmentez que si l'oxygène reste bon et si les poissons mangent tout.")
    return re.sub(r"(?<=\d)\.(?=\d)", ",", texte)          # virgule décimale
