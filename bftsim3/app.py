"""Interface légère bftsim3 : tableau de bord Streamlit + mode CLI autonome."""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path

# `streamlit run bftsim3/app.py` n'ajoute que le dossier du script au sys.path.
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from bftsim3.biology import CARBON_SOURCES
from bftsim3.economics import compute_economics, optimize_management, run_from_config
from bftsim3.scenario import load_scenario_v2
from bftsim3.states import S


_PRECISION = {"rapide": (1e-3, 1e-6), "standard": (1e-4, 1e-7), "reference": (1e-5, 1e-8)}


def _run_cli() -> None:
    ap = argparse.ArgumentParser(description="BFTSim v2 — Simulateur rapide & pilote BFT")
    ap.add_argument("scenario", help="Chemin du scénario YAML (format v1 ou v2)")
    ap.add_argument("--pilot", action="store_true", help="Activer le pilote adaptatif v2")
    ap.add_argument("--optimize", action="store_true", help="Optimiser feed_frac / DO / TSS")
    ap.add_argument("--max-eval", type=int, default=25, help="Budget d'évaluations optimiseur")
    ap.add_argument("--precision", default="standard", choices=sorted(_PRECISION),
                    help="Tolérance du solveur : rapide (1e-3), standard (1e-4), reference (1e-5)")
    ap.add_argument("--carbon", default=None, choices=sorted(CARBON_SOURCES),
                    help="Source carbonée (défaut : celle du scénario YAML)")
    args = ap.parse_args()

    cfg = load_scenario_v2(args.scenario, force_smart_pilot=args.pilot)
    if args.carbon is not None:
        cfg.bio = replace(cfg.bio, carbon_source=args.carbon)
    for w in cfg.warnings:
        print(f"[AVIS] {w}")

    rtol, atol = _PRECISION[args.precision]
    res = run_from_config(cfg, solver_rtol=rtol, solver_atol=atol)
    eco = compute_economics(res, cfg)
    fs = res.fish_stats
    print(f"\n=== Simulation ({res.elapsed_s:.3f} s) ===")
    print(f"Biomasse finale : {fs['biomass_kg']:.1f} kg (W={fs['w_mean_g']:.1f} g, survie={fs['survival_pct']:.1f}%)")
    print(f"FCR (ingere)    : {fs['fcr_eaten']:.3f} | FCR (distribue) : {fs['fcr_nominal']:.3f}")
    print(f"Floc broute     : {fs['grazed_ms_kg']:.1f} kg MS | Purges={res.n_purges}")
    print(f"NO3 final       : {res.y[-1, S.NO3]:.1f} mg N/L | pH final={res.ph[-1]:.2f}")
    print(f"{eco['margin_label']:<16}: {eco['net_margin']:.2f} (revenu={eco['revenue']:.2f}, cout={eco['total_cost']:.2f}, {eco['inputs']['electricity_kwh']:.0f} kWh)")
    print(f"Drift max       : {max(res.drift_max.values()):.2e}")
    if res.diagnostic:
        print(f"Limitation dom. : {res.diagnostic.dominant_limit}")
        for rec in res.diagnostic.recommendations:
            print(f"  -> {rec}")

    if res.action_log:
        from collections import Counter
        kinds = Counter(str(a["kind"]) for a in res.action_log)
        print(f"Actions correctives : {dict(kinds)}")

    if args.optimize:
        print("\n=== Optimisation de conduite ===")
        opt = optimize_management(cfg, max_eval=args.max_eval)
        ro, eo = opt["result"], opt["economics"]
        print(f"Optimum ({opt['n_eval']} evals) : feed_frac={opt['feed_frac']:.3f}, "
              f"DO_cible={opt['target_do']:.2f}, TSS_cible={opt['tss_cible']:.0f}")
        print(f"FCR optimise={ro.fish_stats['fcr_eaten']:.3f} | Biomasse={ro.fish_stats['biomass_kg']:.1f} kg | "
              f"{eo['margin_label']}={eo['net_margin']:.2f}")


def _run_streamlit() -> None:
    from bftsim3.dashboard_advanced import main as _dashboard_main  # bftsim3.dashboard n'existe pas

    _dashboard_main()


if __name__ == "__main__":
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        in_st = get_script_run_ctx() is not None
    except Exception:
        in_st = False

    if in_st:
        _run_streamlit()
    else:
        _run_cli()

