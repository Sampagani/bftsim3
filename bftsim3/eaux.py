"""Analyse de l'eau claire (« Mon eau ») : saisie, contrôle et passage au moteur (sans Streamlit).

* **Eau claire** : l'eau du puits, du forage ou du réseau. Elle remplit le bassin, puis remplace
  l'eau retirée (purge, renouvellement, curage) ou évaporée.
* Une analyse se saisit **comme sur le bulletin du laboratoire** (nitrate en mg NO₃/L, sulfate en
  mg SO₄/L…) ; la conversion en azote, phosphore et soufre se fait ici.
* Seules l'alcalinité et le nom sont obligatoires. Une valeur non mesurée reste ``None`` : le
  moteur garde alors sa valeur par défaut, rien n'est inventé.
* Le pH ne sert qu'avec l'alcalinité : ensemble, ils donnent le carbone minéral de l'eau.
* La dureté et le fer sont gardés pour information : aucune équation du modèle ne les utilise.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from bftsim3.chemistry import MOLAR_MASS_P, alk_modele, dic_depuis_alcalinite

NON_ANALYSEE = "Eau non analysée"
NOM_MAX = 60
MG_CACO3_PAR_EQ = 50.04
O2_EAU_NEUVE = 7.0             # mg/L : même valeur que l'eau neuve par défaut du moteur
CL_PAR_SEL = 0.55              # part du chlorure dans la salinité (``fish.cl_from_sal_frac``)
T_ANALYSE_C = 25.0             # température de référence des laboratoires

# Masse de l'élément suivi par le modèle dans 1 g de l'ion mesuré (masses molaires).
N_PAR_NH4 = 14.007 / 18.039
N_PAR_NO2 = 14.007 / 46.005
N_PAR_NO3 = 14.007 / 62.004
P_PAR_PO4 = MOLAR_MASS_P / 94.971
S_PAR_SO4 = 32.065 / 96.06


@dataclass(frozen=True)
class Champ:
    """``mini`` et ``maxi`` arrêtent les fautes de frappe : ce ne sont pas des limites d'élevage."""
    cle: str
    libelle: str
    unite: str
    mini: float
    maxi: float
    pas: float
    aide: str
    utilise: bool = True            # faux : gardé pour information, sans effet sur le calcul


CHAMPS: tuple[Champ, ...] = (
    Champ("alcalinite", "Alcalinité (TAC)", "mg CaCO₃/L", 0.0, 1000.0, 5.0,
          "Obligatoire. Un résultat en degrés français (°f) se multiplie par 10. Un résultat en "
          "bicarbonate (mg HCO₃/L) se divise par 1,22."),
    Champ("ph", "pH", "", 5.0, 11.0, 0.1,
          "Avec l'alcalinité, il donne le carbone minéral de l'eau. Sans pH, tout est compté comme "
          "bicarbonate."),
    Champ("chlorure", "Chlorure", "mg Cl/L", 0.0, 25000.0, 5.0,
          "Il protège les poissons contre le nitrite."),
    Champ("salinite", "Salinité", "g/L", 0.0, 45.0, 0.1,
          "Sels dissous totaux. Un résultat en mg/L se divise par 1000."),
    Champ("ammonium", "Ammonium", "mg NH₄/L", 0.0, 100.0, 0.1,
          "Un résultat en azote (mg N/L) se multiplie par 1,29."),
    Champ("nitrite", "Nitrite", "mg NO₂/L", 0.0, 100.0, 0.01,
          "Un résultat en azote (mg N/L) se multiplie par 3,28."),
    Champ("nitrate", "Nitrate", "mg NO₃/L", 0.0, 440.0, 1.0,
          "Un résultat en azote (mg N/L) se multiplie par 4,43."),
    Champ("phosphate", "Phosphate", "mg PO₄/L", 0.0, 100.0, 0.1,
          "Un résultat en phosphore (mg P/L) se multiplie par 3,07."),
    Champ("sulfate", "Sulfate", "mg SO₄/L", 0.0, 5000.0, 5.0,
          "Dans la boue sans oxygène, il peut donner du H₂S, toxique."),
    Champ("durete", "Dureté totale", "mg CaCO₃/L", 0.0, 10000.0, 5.0,
          "Pour information : le modèle ne l'utilise pas. 1 °f = 10 mg CaCO₃/L.", utilise=False),
    Champ("fer", "Fer", "mg Fe/L", 0.0, 100.0, 0.1,
          "Pour information : le modèle ne l'utilise pas.", utilise=False),
)
PAR_CLE = {c.cle: c for c in CHAMPS}

# États que la biologie ne consomme presque pas : le bassin rempli avec cette eau les contient dès
# le premier jour, même si le floc y est déjà mûr.
IONS_DU_DEPART = ("SAL", "CL", "SO4")


def _nombre(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def nettoyer(eau: Mapping[str, Any]) -> dict[str, Any]:
    """Analyse à garder : nom sans espaces en trop, nombres, ``None`` pour ce qui manque."""
    return {"nom": " ".join(str(eau.get("nom") or "").split()),
            **{c.cle: _nombre(eau.get(c.cle)) for c in CHAMPS}}


def _texte(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def controler(eau: Mapping[str, Any]) -> list[str]:
    """Problèmes d'une analyse (liste vide si elle convient)."""
    out = []
    nom = " ".join(str(eau.get("nom") or "").split())
    if not nom:
        out.append("donnez un nom à cette eau")
    elif len(nom) > NOM_MAX:
        out.append(f"nom : {NOM_MAX} caractères au plus")
    elif nom.casefold() == NON_ANALYSEE.casefold():
        out.append(f"« {nom} » est réservé : choisissez un autre nom")
    for c in CHAMPS:
        brut = eau.get(c.cle)
        if brut is None:
            if c.cle == "alcalinite":
                out.append("alcalinité obligatoire : sans elle, l'analyse ne peut pas servir")
            continue
        x = _nombre(brut)
        if x is None:
            out.append(f"{c.libelle} : valeur illisible")
        elif not c.mini <= x <= c.maxi:
            out.append(f"{c.libelle} = {_texte(x)} {c.unite}".rstrip()
                       + f" : hors de {_texte(c.mini)} à {_texte(c.maxi)}, vérifiez l'unité")
    cl, sel = _nombre(eau.get("chlorure")), _nombre(eau.get("salinite"))
    if cl is not None and sel is not None and cl > 1000.0 * sel:
        out.append(f"chlorure ({_texte(cl)} mg/L) plus grand que la salinité totale "
                   f"({_texte(sel)} g/L) : l'une des deux est fausse")
    return out


def controler_nitrate_vise(eau: Mapping[str, Any] | None, vise_mg_n_l: float | None) -> str:
    """Texte si le renouvellement d'eau vise moins de nitrate que l'eau claire n'en contient."""
    x = _nombre((eau or {}).get("nitrate"))
    if x is None or vise_mg_n_l is None or x * N_PAR_NO3 <= float(vise_mg_n_l):
        return ""
    return (f"L'eau « {(eau or {}).get('nom')} » contient déjà {_texte(round(x * N_PAR_NO3, 1))} mg "
            f"N/L de nitrate : la renouveler ne peut pas descendre à {_texte(float(vise_mg_n_l))}. "
            "Montez le « NO₃ cible » ou décochez l'échange d'eau.")


def vers_moteur(eau: Mapping[str, Any]) -> dict[str, float]:
    """États du moteur (par leur nom) pour cette eau. Ce qui n'est pas mesuré n'y est pas, sauf le
    carbone, l'oxygène, et le chlorure d'une eau dont seule la salinité est connue."""
    v = nettoyer(eau)
    erreurs = controler(v)
    if erreurs:
        raise ValueError("Analyse de l'eau à corriger : " + " ; ".join(erreurs))
    out: dict[str, float] = {"O2": O2_EAU_NEUVE}
    for cle, etat, facteur in (("salinite", "SAL", 1000.0), ("chlorure", "CL", 1.0),
                               ("ammonium", "TAN", N_PAR_NH4), ("nitrite", "NO2", N_PAR_NO2),
                               ("nitrate", "NO3", N_PAR_NO3), ("phosphate", "PO4", P_PAR_PO4),
                               ("sulfate", "SO4", S_PAR_SO4)):
        if v[cle] is not None:
            out[etat] = float(v[cle]) * facteur
    if "CL" not in out and "SAL" in out:
        out["CL"] = CL_PAR_SEL * out["SAL"]
    po4, sal_ppt = out.get("PO4", 0.0), out.get("SAL", 0.0) / 1000.0
    out["ALK"] = alk_modele(float(v["alcalinite"]) / MG_CACO3_PAR_EQ, po4)
    out["DIC"] = dic_depuis_alcalinite(out["ALK"], v["ph"], T_ANALYSE_C, sal_ppt, po4)
    return out


def lignes(eau: Mapping[str, Any]) -> list[tuple[str, str]]:
    """Valeurs mesurées, en clair : (libellé, « 12 mg/L »)."""
    v = nettoyer(eau)
    return [(c.libelle, f"{_texte(v[c.cle])} {c.unite}".rstrip()
             + ("" if c.utilise else " (pour information)"))
            for c in CHAMPS if v[c.cle] is not None]


def resume(eau: Mapping[str, Any] | None) -> str:
    """L'analyse en une ligne, pour comparer deux scénarios."""
    if not eau:
        return NON_ANALYSEE
    return f"{eau.get('nom')} ({', '.join(f'{lib} {x}' for lib, x in lignes(eau))})"


def memes_valeurs(a: Mapping[str, Any] | None, b: Mapping[str, Any] | None) -> bool:
    if not a or not b:
        return not a and not b
    x, y = nettoyer(a), nettoyer(b)
    return all(x[c.cle] == y[c.cle] for c in CHAMPS)


def proposees(miennes: Mapping[str, Mapping[str, Any]],
              actuelle: Mapping[str, Any] | None) -> dict[str, dict[str, Any] | None]:
    """Eaux au choix : non analysée, celles du compte, et celle du scénario si elle n'est plus
    (ou plus à l'identique) dans le compte."""
    out: dict[str, dict[str, Any] | None] = {NON_ANALYSEE: None}
    out.update({n: dict(e) for n, e in miennes.items()})
    if actuelle and nom_affiche(miennes, actuelle) not in out:
        out[nom_affiche(miennes, actuelle)] = dict(actuelle)
    return out


def nom_affiche(miennes: Mapping[str, Mapping[str, Any]], eau: Mapping[str, Any] | None) -> str:
    """Nom de l'eau en cours dans la liste ; « (du scénario) » si le compte ne l'a pas telle quelle."""
    if not eau:
        return NON_ANALYSEE
    nom = str(eau.get("nom") or "")
    return nom if memes_valeurs(miennes.get(nom), eau) else f"{nom} (du scénario)"
