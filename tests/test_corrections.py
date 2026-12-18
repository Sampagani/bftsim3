"""Tests de non-régression des corrections (voir « BFTSim v3 — problèmes et solutions »)."""

from __future__ import annotations

import math

import pytest

from bftsim3 import run_v2
from bftsim3.states import S


@pytest.fixture(scope="module")
def run_court():
    """Run de 3 j au réglage par défaut, partagé par plusieurs tests."""
    return run_v2(duration_d=3.0)


def test_bug1_diagnostic_limites_pilote_desactive():
    from bftsim3.advisor import PilotConfig
    res = run_v2(duration_d=2.0, pilot_cfg=PilotConfig(enabled=False))
    diag = res.diagnostic
    assert diag is not None
    assert diag.dominant_limit != "indéterminé"
    assert math.isclose(sum(diag.limit_shares_pct.values()), 100.0, rel_tol=1e-9)
