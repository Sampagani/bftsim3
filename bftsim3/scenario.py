"""Chargeur de scénarios v1/v2 avec validation stricte et détection d'incohérences."""

from __future__ import annotations

import math
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any, Mapping

import yaml

from bftsim3.advisor import FarmCheckInput, PilotConfig
from bftsim3.biology import BioParams, pression_altitude_kpa
from bftsim3.chemistry import alk_modele
from bftsim3.env import EnvParams
from bftsim3.fish import FeedSpec, FishParams
from bftsim3.states import S

# Alcalinité mesurée au terrain (titration à pH 4,5), convertie en ALK du modèle par alk_modele().
# Valeur = facteur vers meq/L.
ALK_FIELD_KEYS: Mapping[str, float] = {
    "water.alk_titree": 1.0,                 # meq/L (= eq/m³)
    "water.alk_mg_caco3": 1.0 / 50.04,       # mg CaCO3/L
}
PO4_INIT_DEFAULT = 1.0  # g P/m³, PO4 initial par défaut de engine.run_v2 (si l'init n'en donne pas)

STATE_NAME_TO_S: Mapping[str, S] = {
    "water.tan": S.TAN,
    "water.no2": S.NO2,
    "water.no3": S.NO3,
    "water.o2": S.O2,
    "water.alk": S.ALK,
    "water.co2": S.DIC,
    "water.s_s": S.SS,
    "water.s_mel": S.SMEL,
    "water.x_h": S.XH,
    "water.x_s": S.XS,
    "water.x_alg": S.XALG,
    "water.x_aob": S.XAOB,
    "water.x_nob": S.XNOB,
    "water.x_i": S.XI,
    "water.n2": S.N2,
    "water.urea": S.UREA,
    "water.po4": S.PO4,
    "water.sal": S.SAL,
    "water.cl": S.CL,
    "water.x_min": S.XMIN,
    "env.depth_m": S.DEPTH,
    "env.hour": S.HOUR,
    "env.temp_c": S.TEMP,
    "env.par": S.PAR,
    "water.x_sed": S.XSED,
    "water.x_sed_min": S.XSED_MIN,
    "water.so4": S.SO4,
    "water.h2s": S.H2S,
    "water.x_eps": S.XEPS,
    "water.d_floc": S.DFLOC,
    "clarifier.x_h": S.CXH,
    "clarifier.x_s": S.CXS,
    "clarifier.x_alg": S.CXALG,
    "clarifier.x_i": S.CXI,
    "clarifier.x_min": S.CXMIN,
    "env.air_temp_c": S.TAIR,
    "env.solar_w_m2": S.SOLAR,
    "env.wind_m_s": S.WIND,
    "env.aer_mult": S.AER_MULT,
    "water.x_f": S.XF,
}


@dataclass
class EcoParams:
    fish_per_kg: float = 2.80
    feed_per_kg: float = 1.15
    molasses_per_kg: float = 0.45
    wheat_flour_per_kg: float = 0.55
    wheat_bran_per_kg: float = 0.32
    rice_bran_per_kg: float = 0.35
    alk_per_kg: float = 0.80
    kwh: float = 0.10
    water_per_m3: float = 0.30
    sae_kgO2_kWh: float = 1.60
    salt_per_kg: float = 0.20
    # Phosphore ajouté pour tenir le plancher PO4, au kg de P (pas de produit). Prix : à saisir.
    phosphorus_per_kg: float = 0.0
    # Probiotique (produit commercial) : prix au kg, dose de produit et intervalle entre deux
    # apports. Compté seulement si le scénario utilise un probiotique. Dose par défaut : 3 g/m³
    # tous les 3 jours d'un produit à ~1e9 UFC/g, selon le fabricant (essai en bassins de 50 m³,
    # Aquaculture Science and Management 2025, doi 10.1186/s44365-025-00008-4). Prix : à saisir.
    probiotic_per_kg: float = 0.0
    probiotic_g_m3: float = 3.0
    probiotic_interval_j: float = 3.0


@dataclass
class ScenarioConfig:
    duration_d: float = 180.0          # défaut: 180 j (10 g -> 430 g, FCR 1,26 avec l'aliment du modèle)
    dt_max_min: float = 15.0
    record_min: float = 60.0
    volume_m3: float = 100.0
    depth_m: float = 1.2
    t_c: float = 28.0
    t_min_c: float = 23.0             # domaine du scénario (pas l'optimum biologique)
    t_max_c: float = 32.0
    par_max: float = 150.0
    solar_max: float = 650.0          # W/m² : ensoleillement maximal
    sunrise_h: float = 6.0            # lever du jour (heure civile) ; défaut = 12 h jour / 12 h nuit
    day_length_h: float = 12.0
    n_fish: float = 5600.0            # défaut 5600 -> ~23 kg/m³ à 180 j (430 g avec l'aliment du modèle, survie 96 %)
    w0_g: float = 10.0                # défaut: 10 g (juvénile)
    init: dict[S, float] = field(default_factory=dict)
    bio: BioParams = field(default_factory=BioParams)
    env: EnvParams = field(default_factory=EnvParams)
    fish: FishParams = field(default_factory=FishParams)
    pilot: PilotConfig = field(default_factory=PilotConfig)
    eco: EcoParams = field(default_factory=EcoParams)
    purge_tss_cible: float | None = 400.0       # g MS/m³ ; 200 à 500 : Hargreaves 2013
    purge_c_conc: float = 4.5
    purge_interval_d: float = 1.0
    exchange_no3_cible: float | None = None
    exchange_interval_d: float = 7.0
    sludge_target_gCOD_m2: float | None = None    # cible organique historique (g COD/m²)
    # Curage du fond actif par défaut : sans lui, le sédiment s'accumule (≈ 1,8 kg MS/m² en
    # 180 j au scénario par défaut) ; la purge ne retire que les MES en suspension.
    sludge_target_ms_gMS_m2: float | None = 200.0  # cible totale organique + minéral (g MS/m²)
    sludge_interval_d: float = 1.0
    sludge_conc_gMS_m3: float = 20000.0
    makeup: dict[S, float] = field(default_factory=dict)
    outages: tuple[tuple[float, float, float], ...] = ()
    farm_checks: FarmCheckInput | None = None
    # Réglages moteur (mêmes défauts que run_v2) : lisibles depuis le YAML racine
    temp_amp_c: float = 0.0                     # amplitude thermique diurne (°C)
    carbon_interval_d: float = 1.0              # <= 1 : dosage continu ; > 1 : impulsions
    # Défaut « tan » (au besoin) : carbone seulement si le TAN dépasse le seuil ; un bassin mûr
    # s'en passe (Hargreaves 2013, SRAC 4503). « continu » = contrôle tout hétérotrophe (0,57 kg
    # de mélasse par kg d'aliment au scénario par défaut).
    carbon_mode: str = "tan"                    # continu (pilote) | quotidien (Avnimelech) | tan
    carbon_heure_h: float = 13.0                # quotidien / tan : heure de l'apport ou du contrôle
    carbon_tan_seuil: float = 2.0               # tan : mg N/L déclenchant un apport
    salt_no2_cible_ratio: float | None = None   # ex. 8.0 : maintient Cl-/NO2- via NaCl
    salt_no2_trigger: float = 1.0               # mg N/L déclenchant le salage
    po4_min_cible: float | None = None          # mg P/L déclenchant un apport P
    po4_dose_target: float = 0.30               # mg P/L visé après apport
    alk_min_cible: float | None = None          # mg CaCO3/L (titrée) : plancher tenu au bicarbonate
    alk_dose_pas: float = 20.0                  # mg CaCO3/L au-dessus du plancher après un apport
    warnings: list[str] = field(default_factory=list)


def _pos_finite(val: Any, name: str, *, allow_zero: bool = False) -> float:
    v = float(val)
    if not math.isfinite(v) or (v < 0.0 if allow_zero else v <= 0.0):
        raise ValueError(f"{name} invalide : {val!r}")
    return v


# Champs utilisés comme diviseurs : 0 y provoquerait une division par zéro en cours de run.
_MUST_BE_POSITIVE = frozenset({"n_hill_tox", "ramp_o2_carbone", "ramp_o2_dmin", "uia_cut_slope"})


def _apply_matching_fields(dc_obj: Any, overrides: Mapping[str, Any],
                           warnings: list[str] | None = None, label: str = "") -> None:
    valid = {f.name: f.type for f in fields(dc_obj)}
    for k, v in overrides.items():
        if k in valid:
            cur = getattr(dc_obj, k)
            if isinstance(cur, bool):
                setattr(dc_obj, k, bool(float(v) >= 0.5) if not isinstance(v, bool) else v)
            elif isinstance(cur, float):
                if k == "carb_pellet":
                    # <0 = sentinelle « NFE par différence » : tout négatif (y compris -inf) vaut -1.
                    fv = float(v)
                    setattr(dc_obj, k, -1.0 if fv < 0.0 else _pos_finite(fv, k, allow_zero=True))
                else:
                    setattr(dc_obj, k, _pos_finite(v, k, allow_zero=k not in _MUST_BE_POSITIVE))
            else:
                setattr(dc_obj, k, v)
        elif warnings is not None:
            warnings.append(f"Cle ignoree dans {label or type(dc_obj).__name__}: {k!r}")


def _map_state_dict(raw_map: Mapping[str, Any], label: str,
                    warnings: list[str] | None = None) -> dict[S, float]:
    out: dict[S, float] = {}
    ta_field: float | None = None
    for k, v in raw_map.items():
        if k in ALK_FIELD_KEYS:
            ta_field = _pos_finite(v, f"{label}.{k}", allow_zero=True) * ALK_FIELD_KEYS[k]
            continue
        if k not in STATE_NAME_TO_S:
            if warnings is not None:
                warnings.append(f"Etat inconnu ignore dans {label}: {k!r}")
            continue
        val = _pos_finite(v, f"{label}.{k}", allow_zero=True)
        out[STATE_NAME_TO_S[k]] = val
        if STATE_NAME_TO_S[k] == S.SAL and 0.0 < val <= 60.0 and warnings is not None:
            warnings.append(
                f"{label}.{k}={val} est interprete en g/m3 (= {val*1e-3:.3f} ppt). "
                "Multiplier par 1000 si la valeur est en ppt."
            )
    if ta_field is not None:
        # Alcalinité de terrain (titrée) -> ALK du modèle (référence H3PO4) : ALK = TA + P total.
        if S.ALK in out and warnings is not None:
            warnings.append(f"{label}: water.alk et une alcalinité titrée sont donnés ; la valeur titrée est retenue.")
        out[S.ALK] = alk_modele(ta_field, out.get(S.PO4, PO4_INIT_DEFAULT))
    return out


def _parse_farm_checks(raw_fc: Mapping[str, Any], warnings: list[str]) -> FarmCheckInput:
    fc = FarmCheckInput()
    valid = {f.name for f in fields(fc)}
    for k, v in raw_fc.items():
        if k not in valid:
            warnings.append(f"Cle ignoree dans farm_checks: {k!r}")
            continue
        if k in ("imhoff_ml_l", "size_cv_pct"):
            setattr(fc, k, None if v is None
                    else _pos_finite(v, f"farm_checks.{k}", allow_zero=True))
        elif k == "extra_notes":
            if isinstance(v, str):
                fc.extra_notes = (v,) if v else ()
            else:
                fc.extra_notes = tuple(str(x) for x in (v or ()))
        elif k == "floc_color":
            color = str(v)
            if color in {"brown", "green", "dark_grey"}:
                fc.floc_color = color
            else:
                warnings.append(
                    f"farm_checks.floc_color inconnu: {v!r} (attendu brown/green/dark_grey) ; brown retenu"
                )
        elif isinstance(getattr(fc, k), bool):
            setattr(fc, k, v if isinstance(v, bool) else bool(float(v) >= 0.5))
        elif isinstance(getattr(fc, k), float):
            setattr(fc, k, _pos_finite(v, f"farm_checks.{k}", allow_zero=True))
        else:
            setattr(fc, k, str(v))
    return fc


def resolve_under(root: Path, rel: str | Path) -> Path:
    """Résout un chemin relatif en bloquant toute traversée hors de `root`."""
    p = Path(rel)
    if p.is_absolute():
        raise ValueError(f"Chemin absolu interdit : {rel!r}")
    resolved = (root.resolve() / p).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError(f"Traversée de chemin refusée : {rel!r}")
    return resolved


def load_scenario_v2(path: str | Path, *, force_smart_pilot: bool = False) -> ScenarioConfig:
    """Charge un scénario YAML v1 (`plugins`/`populations`) ou v2 natif."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"{path} : dictionnaire YAML attendu")

    dt_max_def = _pos_finite(raw.get("dt_max_min", 15.0), "dt_max_min")
    duration_min = _pos_finite(raw.get("duration_d", 180.0), "duration_d") * 1440.0
    rec_def = max(60.0, dt_max_def)
    if duration_min < rec_def or abs(round(duration_min / rec_def) * rec_def - duration_min) > 1e-6:
        rec_def = dt_max_def  # mini-scénarios / durées non alignées : pas de changement de résolution
    cfg = ScenarioConfig(
        duration_d=_pos_finite(raw.get("duration_d", 180.0), "duration_d"),
        dt_max_min=_pos_finite(raw.get("dt_max_min", 15.0), "dt_max_min"),
        record_min=_pos_finite(raw.get("record_min", rec_def), "record_min"),
        volume_m3=_pos_finite(raw.get("volume_m3", 100.0), "volume_m3"),
        depth_m=_pos_finite(raw.get("depth_m", 1.2), "depth_m"),
        t_min_c=_pos_finite(raw.get("t_min_c", 23.0), "t_min_c"),
        t_max_c=_pos_finite(raw.get("t_max_c", 32.0), "t_max_c"),
        sunrise_h=_pos_finite(raw.get("sunrise_h", 6.0), "sunrise_h", allow_zero=True),
        day_length_h=_pos_finite(raw.get("day_length_h", 12.0), "day_length_h"),
        solar_max=_pos_finite(raw.get("solar_max", 650.0), "solar_max", allow_zero=True),
        par_max=_pos_finite(raw.get("par_max", 150.0), "par_max", allow_zero=True),
    )
    if cfg.record_min < cfg.dt_max_min:
        raise ValueError("record_min < dt_max_min")
    if not (0.0 <= cfg.sunrise_h < 24.0) or not (0.0 < cfg.day_length_h <= 24.0):
        raise ValueError("sunrise_h doit être dans [0, 24[ et day_length_h dans ]0, 24]")
    if cfg.t_min_c >= cfg.t_max_c:
        raise ValueError("t_min_c >= t_max_c")
    _record_d = cfg.record_min / 1440.0
    _n_rec = cfg.duration_d / _record_d
    if abs(round(_n_rec) - _n_rec) > 1e-9:
        raise ValueError(
            f"duration_d ({cfg.duration_d}) non multiple de record_min ({cfg.record_min} min)"
        )

    if isinstance(raw.get("init"), Mapping):
        cfg.init = _map_state_dict(raw["init"], "init", warnings=cfg.warnings)

    # Programme d'aliment (racine `feeds:`) : bandes de poids croissantes.
    if raw.get("feeds"):
        rows = raw["feeds"]
        if not isinstance(rows, list):
            raise ValueError("feeds doit être une liste d'aliments")
        specs: list[FeedSpec] = []
        prev_w = 0.0
        for i, row in enumerate(rows):
            if not isinstance(row, Mapping) or "name" not in row or "cp" not in row:
                raise ValueError(f"feeds[{i}] : 'name' et 'cp' obligatoires")
            spec = FeedSpec(
                name=str(row["name"]),
                cp=_pos_finite(row["cp"], f"feeds[{i}].cp"),
                DE=_pos_finite(row.get("DE", 14.2), f"feeds[{i}].DE"),
                P=float(row.get("P", 0.010)),
                f_C=float(row.get("f_C", 0.506)),
                f_ash=float(row.get("f_ash", 0.09)),
                ADC_DM=float(row.get("ADC_DM", 0.78)),
                ADC_P=float(row.get("ADC_P", 0.88)),
                price_per_kg=float(row.get("price_per_kg", 1.15)),
                w_max_g=float(row.get("w_max_g", float("inf"))),
                fat=float(row.get("fat", 0.06)),
                carb=float(row.get("carb", -1.0)),
                fiber=float(row.get("fiber", 0.05)),
                moisture=float(row.get("moisture", 0.10)),
                ADC_Fat=float(row.get("ADC_Fat", 0.90)),
                ADC_Carb=float(row.get("ADC_Carb", 0.73)),
            )
            if spec.cp > 1.0:
                raise ValueError(f"feeds[{i}].cp = {spec.cp} : attendu une fraction (0,36), pas un pourcentage")
            if spec.w_max_g <= prev_w:
                raise ValueError(f"feeds[{i}].w_max_g doit être strictement croissant")
            prev_w = spec.w_max_g
            specs.append(spec)
        if not math.isinf(specs[-1].w_max_g):
            raise ValueError("feeds : le dernier aliment doit omettre w_max_g (bande ouverte)")
        cfg.fish.feeds = tuple(specs)

    # Format v2 natif (par défaut : seuls `plugins`/`populations` signalent un v1)
    if "plugins" not in raw and "populations" not in raw:
        _apply_matching_fields(cfg.bio, raw.get("bio") or {}, warnings=cfg.warnings, label="bio")
        _apply_matching_fields(cfg.env, raw.get("env") or {}, warnings=cfg.warnings, label="env")
        _apply_matching_fields(cfg.fish, raw.get("fish") or {}, warnings=cfg.warnings, label="fish")
        _apply_matching_fields(cfg.pilot, raw.get("pilot") or {}, warnings=cfg.warnings, label="pilot")
        _apply_matching_fields(cfg.eco, raw.get("eco") or {}, warnings=cfg.warnings, label="eco")
        cfg.n_fish = _pos_finite(raw.get("n_fish", cfg.n_fish), "n_fish", allow_zero=True)
        cfg.w0_g = _pos_finite(raw.get("w0_g", cfg.w0_g), "w0_g")
        cfg.t_c = _pos_finite(raw.get("t_c", 28.0), "t_c")
    else:
        plug_map = {p["id"]: (p.get("overrides") or {}) for p in raw.get("plugins", [])}
        if "control.carbon_dose" not in plug_map:
            cfg.bio.carbon_ratio = 0.0
        if "env.sedimentation_l0" not in plug_map:
            cfg.env.sedimentation_on = False
            cfg.env.h2s_dyn_on = False
        if "env.clarifier_l0" not in plug_map:
            cfg.env.clarifier_on = False

        t_overrides: set[float] = set()
        for pid, ov in plug_map.items():
            if "T_C" in ov:
                t_overrides.add(float(ov["T_C"]))
            _apply_matching_fields(cfg.bio, ov)
            _apply_matching_fields(cfg.env, ov)
            if pid == "bact.algae_l0" and "I_lum" in ov:
                cfg.par_max = _pos_finite(ov["I_lum"], "I_lum", allow_zero=True)
            if pid == "control.carbon_dose" and "ratio" in ov:
                cfg.bio.carbon_ratio = _pos_finite(ov["ratio"], "ratio", allow_zero=True)
            if pid == "air.aeration" and "SAE_kgO2_kWh" in ov:
                cfg.eco.sae_kgO2_kWh = _pos_finite(ov["SAE_kgO2_kWh"], "SAE_kgO2_kWh")

        if S.TEMP in cfg.init and not (raw.get("forcing") or {}).get("enabled", False):
            t_init = cfg.init[S.TEMP]
            t_cfg = next(iter(t_overrides)) if len(t_overrides) == 1 else 28.0
            if abs(t_init - t_cfg) > 0.1:
                cfg.warnings.append(
                    f"init['env.temp_c']={t_init:.1f}°C differe de T_C={t_cfg:.1f}°C (v1 l'ecrasait silencieusement) ; "
                    f"v2 applique t_c={t_init:.1f}°C."
                )
                cfg.t_c = t_init
            else:
                cfg.t_c = t_cfg
        elif len(t_overrides) == 1:
            cfg.t_c = next(iter(t_overrides))

        pops = raw.get("populations") or []
        if pops:
            pop0 = pops[0]
            pinit = pop0.get("init") or {}
            pov = pop0.get("overrides") or {}
            cfg.n_fish = _pos_finite(pinit.get("n_total", 3000.0), "n_total", allow_zero=True)
            cfg.w0_g = _pos_finite(pinit.get("w_mean_g", 100.0), "w_mean_g")
            _apply_matching_fields(cfg.fish, pov)
            if float(pov.get("feed_plan_on", 1.0)) >= 0.5 and ("ration" in pinit or "CP_pellet" in pov):
                cfg.warnings.append(
                    "ration / CP_pellet dans le YAML v1 etaient ignores par feed_plan_on=1 (table FAO)."
                )
        else:
            cfg.n_fish = 0.0

        if not force_smart_pilot:
            cfg.pilot.enabled = False
            if "air.aeration" in plug_map and "DO_cible" not in plug_map["air.aeration"]:
                cfg.bio.DO_cible = 0.0
            if pops and "DENS_50" not in (pops[0].get("overrides") or {}):
                cfg.fish.DENS_50 = 35.0

    if not (cfg.t_min_c <= cfg.t_c <= cfg.t_max_c):
        raise ValueError(
            f"t_c={cfg.t_c:.1f} hors bornes du scénario [{cfg.t_min_c}, {cfg.t_max_c}] °C"
        )

    # Blocs discrets & contraintes communes
    purge = raw.get("purge") or {}
    if purge.get("enabled", False):
        pov = purge.get("overrides") or {}
        cfg.purge_tss_cible = _pos_finite(pov.get("TSS_cible", 400.0), "TSS_cible")
        cfg.purge_c_conc = _pos_finite(pov.get("c_conc", 4.5), "c_conc")
        cfg.purge_interval_d = _pos_finite(pov.get("interval_d", 1.0), "interval_d")
        cfg.pilot.tss_cible = cfg.purge_tss_cible
        if isinstance(purge.get("makeup"), Mapping):
            cfg.makeup.update(_map_state_dict(purge["makeup"], "purge.makeup", warnings=cfg.warnings))
    elif "purge" in raw and not purge.get("enabled", False):
        cfg.purge_tss_cible = None

    exch = raw.get("exchange") or {}
    if exch.get("enabled", False):
        cfg.exchange_no3_cible = _pos_finite(exch["NO3_cible"], "exchange.NO3_cible", allow_zero=True)
        cfg.exchange_interval_d = _pos_finite(exch["interval_d"], "exchange.interval_d")
        if isinstance(exch.get("makeup"), Mapping):
            cfg.makeup.update(_map_state_dict(exch["makeup"], "exchange.makeup", warnings=cfg.warnings))

    drain = raw.get("sludge_drain") or {}
    if "sludge_drain" in raw and not drain.get("enabled", False):
        cfg.sludge_target_gCOD_m2 = cfg.sludge_target_ms_gMS_m2 = None   # curage coupé
    if drain.get("enabled", False):
        cfg.sludge_target_gCOD_m2 = cfg.sludge_target_ms_gMS_m2 = None  # cibles du YAML seules
        if drain.get("target_gCOD_m2") is not None:
            cfg.sludge_target_gCOD_m2 = _pos_finite(
                drain["target_gCOD_m2"], "sludge_drain.target_gCOD_m2", allow_zero=True
            )
        if drain.get("target_ms_gMS_m2") is not None:
            cfg.sludge_target_ms_gMS_m2 = _pos_finite(
                drain["target_ms_gMS_m2"], "sludge_drain.target_ms_gMS_m2", allow_zero=True
            )
        if cfg.sludge_target_gCOD_m2 is None and cfg.sludge_target_ms_gMS_m2 is None:
            raise ValueError("sludge_drain activé : fournir target_gCOD_m2 ou target_ms_gMS_m2")
        cfg.sludge_interval_d = _pos_finite(
            drain.get("interval_d", cfg.sludge_interval_d), "sludge_drain.interval_d"
        )
        cfg.sludge_conc_gMS_m3 = _pos_finite(
            drain.get("sludge_conc_gMS_m3", 20000.0), "sludge_conc_gMS_m3", allow_zero=True
        )

    outs = []
    for item in raw.get("outages") or []:
        s_d = _pos_finite(item["start_d"], "outages.start_d", allow_zero=True)
        e_d = _pos_finite(item["end_d"], "outages.end_d")
        m = _pos_finite(item.get("aer_mult", 0.0), "outages.aer_mult", allow_zero=True)
        outs.append((s_d, e_d, m))
    cfg.outages = tuple(outs)

    if isinstance(raw.get("farm_checks"), Mapping):
        cfg.farm_checks = _parse_farm_checks(raw["farm_checks"], cfg.warnings)
    elif raw.get("farm_checks") is not None:
        cfg.warnings.append("farm_checks ignore : dictionnaire attendu")

    cfg.temp_amp_c = _pos_finite(raw.get("temp_amp_c", cfg.temp_amp_c), "temp_amp_c", allow_zero=True)
    # Altitude du site -> pression atmosphérique (saturation O2/CO2/N2), sauf si bio.P_atm_kPa est donné.
    if raw.get("altitude_m") is not None:
        alt = _pos_finite(raw["altitude_m"], "altitude_m", allow_zero=True)
        if "P_atm_kPa" in (raw.get("bio") or {}):
            cfg.warnings.append("altitude_m ignorée : bio.P_atm_kPa est donné explicitement.")
        else:
            cfg.bio.P_atm_kPa = pression_altitude_kpa(alt)
    cfg.carbon_interval_d = _pos_finite(raw.get("carbon_interval_d", cfg.carbon_interval_d), "carbon_interval_d")
    carb = raw.get("carbon_dosing") or {}
    mode = str(carb.get("mode", cfg.carbon_mode)).strip().lower()
    if mode not in ("continu", "quotidien", "tan"):
        raise ValueError(f"carbon_dosing.mode invalide : {mode!r} (continu, quotidien ou tan)")
    cfg.carbon_mode = mode
    cfg.carbon_heure_h = _pos_finite(carb.get("heure_h", cfg.carbon_heure_h), "carbon_dosing.heure_h",
                                     allow_zero=True)
    if cfg.carbon_heure_h >= 24.0:
        raise ValueError("carbon_dosing.heure_h doit être < 24")
    cfg.carbon_tan_seuil = _pos_finite(carb.get("tan_seuil", cfg.carbon_tan_seuil),
                                       "carbon_dosing.tan_seuil")
    salt = raw.get("salt_dosing") or {}
    if salt.get("enabled", False):
        cfg.salt_no2_cible_ratio = _pos_finite(salt.get("cl_no2_ratio", 8.0), "salt_dosing.cl_no2_ratio")
        cfg.salt_no2_trigger = _pos_finite(salt.get("no2_trigger", 1.0), "salt_dosing.no2_trigger", allow_zero=True)
    po4 = raw.get("po4_dosing") or {}
    if po4.get("enabled", False):
        cfg.po4_min_cible = _pos_finite(po4.get("min", 0.05), "po4_dosing.min")
        cfg.po4_dose_target = _pos_finite(po4.get("target", 0.30), "po4_dosing.target")
        if cfg.po4_dose_target <= cfg.po4_min_cible:
            raise ValueError("po4_dosing.target doit être > po4_dosing.min")
    alk = raw.get("alk_dosing") or {}
    if alk.get("enabled", False):
        cfg.alk_min_cible = _pos_finite(alk.get("min", 100.0), "alk_dosing.min")
        cfg.alk_dose_pas = _pos_finite(alk.get("pas", 20.0), "alk_dosing.pas")

    if isinstance(raw.get("economics"), Mapping):
        _apply_matching_fields(cfg.eco, raw["economics"], warnings=cfg.warnings, label="economics")

    if force_smart_pilot:
        cfg.pilot.enabled = True
        if cfg.bio.carbon_ratio <= 0.0:
            cfg.bio.carbon_ratio = 16.14
        if cfg.bio.DO_cible <= 0.0:
            cfg.bio.DO_cible = cfg.pilot.target_do

    if cfg.pilot.enabled and abs(cfg.fish.feed_frac - cfg.pilot.feed_frac_base) > 1e-9:
        cfg.warnings.append(
            f"fish.feed_frac={cfg.fish.feed_frac:g} ignore : pilote actif, la ration vient de "
            f"pilot.feed_frac_base={cfg.pilot.feed_frac_base:g}."
        )

    return cfg

