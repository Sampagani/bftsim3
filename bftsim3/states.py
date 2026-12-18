"""Variables d'état vectorisées (40 états) et vérificateur élémentaire (6 éléments)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import IntEnum
from typing import Mapping

import numpy as np

ELEMENTS: tuple[str, ...] = ("N", "C", "COD", "P", "S", "charge")
UREA_C_PER_N: float = 12.011 / 28.02
CLOSURE_TOL: float = 1e-12


class S(IntEnum):
    # Eau & biomasse en suspension
    TAN = 0
    NO2 = 1
    NO3 = 2
    O2 = 3
    ALK = 4
    DIC = 5
    SS = 6
    SMEL = 7
    XH = 8
    XS = 9
    XALG = 10
    XAOB = 11
    XNOB = 12
    XI = 13
    N2 = 14
    UREA = 15
    PO4 = 16
    SAL = 17
    CL = 18
    XMIN = 19
    # Forçages environnementaux
    DEPTH = 20
    HOUR = 21
    TEMP = 22
    PAR = 23
    # Sédiment, soufre, floc/EPS, décanteur, météo (Étape 2)
    XSED = 24
    XSED_MIN = 25
    SO4 = 26
    H2S = 27
    XEPS = 28
    DFLOC = 29    # RÉSERVÉ : diamètre de floc, initialisé mais lu par aucun processus
    CXH = 30
    CXS = 31
    CXALG = 32
    CXI = 33
    CXMIN = 34
    TAIR = 35     # RÉSERVÉ : forcé (cycle jour/nuit) mais lu par aucun processus
    SOLAR = 36    # RÉSERVÉ : forcé mais lu par aucun processus (les algues n'en dépendent pas)
    WIND = 37     # RÉSERVÉ : forcé mais lu par aucun processus
    AER_MULT = 38
    # Organique particulaire sans N ni P : fibre et fraction non digestible des fèces et de
    # l'aliment perdu (N et P réels de ces apports suivent la digestibilité, pas XS).
    XF = 39
    N_STATES = 40


PARTICULATE_COD: tuple[S, ...] = (S.XH, S.XS, S.XALG, S.XAOB, S.XNOB, S.XI, S.XEPS, S.XF)
GRAZABLE_COD: tuple[S, ...] = (S.XH, S.XS, S.XALG, S.XEPS)
ENV_STATES: frozenset[int] = frozenset({
    int(S.DEPTH), int(S.HOUR), int(S.TEMP), int(S.PAR),
    int(S.TAIR), int(S.SOLAR), int(S.WIND), int(S.AER_MULT),
})
SEDIMENT_STATES: frozenset[int] = frozenset({int(S.XSED), int(S.XSED_MIN)})
CLARIFIER_STATES: frozenset[int] = frozenset({
    int(S.CXH), int(S.CXS), int(S.CXALG), int(S.CXI), int(S.CXMIN),
})
INTENSIVE_STATES: frozenset[int] = frozenset({int(S.DFLOC)})

COMP: np.ndarray = np.zeros((len(ELEMENTS), S.N_STATES), dtype=float)
_E = {e: i for i, e in enumerate(ELEMENTS)}


def _set_comp(st: S, **elems: float) -> None:
    for e, v in elems.items():
        COMP[_E[e], int(st)] = float(v)


_set_comp(S.TAN,      N=1.0, charge=1.0 / 14.0)
_set_comp(S.NO2,      N=1.0, COD=-48.0 / 14.0, charge=-1.0 / 14.0)
_set_comp(S.NO3,      N=1.0, COD=-64.0 / 14.0, charge=-1.0 / 14.0)
_set_comp(S.O2,       COD=-1.0)
_set_comp(S.ALK,      charge=-1.0)
_set_comp(S.DIC,      C=1.0)
_set_comp(S.SS,       COD=1.0, N=0.04, C=0.375, P=0.01)
_set_comp(S.SMEL,     COD=1.0, C=0.375)
_set_comp(S.XH,       COD=1.0, N=0.0875, C=0.375, P=0.02)
_set_comp(S.XS,       COD=1.0, N=0.04, C=0.375, P=0.01)
_set_comp(S.XALG,     COD=1.0, N=0.10, C=0.375, P=0.0138)
_set_comp(S.XAOB,     COD=1.0, N=0.0875, C=0.375, P=0.02)
_set_comp(S.XNOB,     COD=1.0, N=0.0875, C=0.375, P=0.02)
_set_comp(S.XI,       COD=1.0, N=0.0875, C=0.375, P=0.02)
_set_comp(S.N2,       N=1.0, COD=-24.0 / 14.0)
_set_comp(S.UREA,     N=1.0, C=UREA_C_PER_N)
_set_comp(S.PO4,      P=1.0)
_set_comp(S.XSED,     COD=1.0, N=0.04, C=0.375, P=0.01)
_set_comp(S.SO4,      S=1.0, COD=0.0, charge=-2.0 / 32.065)
_set_comp(S.H2S,      S=1.0, COD=64.0 / 32.065, charge=0.0)
_set_comp(S.XEPS,     COD=1.0, N=0.04, C=0.375, P=0.005)
_set_comp(S.CXH,      COD=1.0, N=0.0875, C=0.375, P=0.02)
_set_comp(S.CXS,      COD=1.0, N=0.04, C=0.375, P=0.01)
_set_comp(S.CXALG,    COD=1.0, N=0.10, C=0.375, P=0.0138)
_set_comp(S.CXI,      COD=1.0, N=0.0875, C=0.375, P=0.02)
_set_comp(S.XF,       COD=1.0, C=0.375)


@dataclass(frozen=True)
class CompiledReaction:
    name: str
    nu: np.ndarray
    gates: tuple[int, ...]
    external: bool
    residuals: np.ndarray


def compile_reaction(
    name: str,
    stoich: Mapping[S, float],
    closes: Mapping[str, S],
    gates: tuple[S, ...],
    external: bool = False,
) -> CompiledReaction:
    """Ferme la stœchiométrie, vérifie ELEMENTS <= 1e-12 et l'invariant des gates."""
    nu = np.zeros(S.N_STATES, dtype=float)
    for st, v in stoich.items():
        if not math.isfinite(v):
            raise ValueError(f"{name}: coefficient non fini pour {st.name}")
        nu[int(st)] = float(v)

    for elem, st in closes.items():
        ei = _E[elem]
        c = COMP[ei, int(st)]
        if c == 0.0:
            raise ValueError(f"{name}: {st.name} ne porte pas {elem}")
        res = float(COMP[ei, :] @ nu)
        nu[int(st)] -= res / c

    residuals = np.zeros(len(ELEMENTS), dtype=float) if external else (COMP @ nu)
    if not external:
        bad = [(ELEMENTS[i], float(residuals[i])) for i in range(len(ELEMENTS))
               if abs(residuals[i]) > CLOSURE_TOL]
        if bad:
            raise ValueError(f"{name}: fermeture non respectée {bad}")

    gate_idx = tuple(int(g) for g in gates)
    for i, coeff in enumerate(nu):
        if coeff < -CLOSURE_TOL and i not in gate_idx:
            raise ValueError(f"{name}: consomme {S(i).name} (nu={coeff:.4g}) sans gate")

    return CompiledReaction(
        name=name, nu=nu, gates=gate_idx, external=external, residuals=residuals,
    )


_PART_IDX: tuple[int, ...] = tuple(int(st) for st in PARTICULATE_COD)
_XMIN_IDX: int = int(S.XMIN)


def tss_gMS_m3(y, conv_vss: float = 1.0 / 1.42,
               conv_ms: float = 0.873, xmin_on: bool = True) -> float:
    """TSS du bassin (exclut XSED et CLARIFIER_STATES). Accepte un ndarray ou une liste.

    Même ordre d'addition que la version d'origine (résultat identique au bit près),
    sans accès numpy élément par élément.
    """
    v = y.tolist() if isinstance(y, np.ndarray) else y
    # sum() (sommation compensée en Python >= 3.12) : même résultat que l'original.
    cod = sum([x for x in (float(v[i]) for i in _PART_IDX) if x > 0.0])
    if xmin_on:
        xm = float(v[_XMIN_IDX])
        return conv_vss * cod + (xm if xm > 0.0 else 0.0)
    return conv_ms * cod

