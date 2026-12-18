## `__init__.py`

```python
"""BFTSim v3 (copie optimisée de bftsim2) — noyau vectorisé, chimie Newton, bioénergétique corrigée."""

from bftsim3.engine import RunResult, run_v2
from bftsim3.states import ELEMENTS, S

__all__ = ["ELEMENTS", "S", "RunResult", "run_v2"]
```

## `advisor.py`

```python
"""Couche d'intelligence v2 : co-pilotage adaptatif, diagnostic causal et audit terrain."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

import numpy as np

from bftsim3.biology import BioParams
from bftsim3.chemistry import MOLAR_MASS_C, MOLAR_MASS_CO2, alk_titree, pka_h2s, pka_nh4, speciate_newton
from bftsim3.fish import CohortsL0
from bftsim3.states import S, tss_gMS_m3

# Seuil d'alerte du diagnostic (mg N/L) : toxicité chronique 0,07-0,14 (Aquaculture 2004).
# Le pilote garde son propre seuil d'action, PilotConfig.uia_alert = 0,08 (déclenchement plus tôt).
UIA_ALERT_DIAG_MG_N_L = 0.10
_CO2_C_TO_MG_L = MOLAR_MASS_CO2 / MOLAR_MASS_C  # ~3.664 g CO2 / g C


@dataclass
class PilotConfig:
    enabled: bool = True
    # Aération prédictive : cible O2 + anticipation de la demande
    target_do: float = 5.0
    do_margin_ff: float = 0.8
    # Carbone adaptatif : réduit sous hypoxie ou à l'approche de TSS_cible
    tss_cible: float = 500.0
    carbon_tss_cutoff: float = 0.90
    # Co-pilotage ration × broutage
    smart_feed_on: bool = True
    feed_frac_base: float = 0.82
    feed_frac_min: float = 0.65
    fcr_target_max: float = 1.30
    # Seuils de pilotage (configurables par scénario)
    o2_hypoxia: float = 3.0
    uia_alert: float = 0.08
    dens_limit_frac: float = 0.35
    floc_rich_threshold: float = 250.0
    # Seuils de stress et de diagnostic (ex-magic numbers)
    uia_cut_floor: float = 0.3        # plancher de ration sous stress UIA
    uia_cut_slope: float = 0.15       # mg N/L au-dessus de uia_alert : pente du stress
    graz_bonus: float = 0.07          # bonus de ration si le floc est riche
    ff_boost: float = 0.5             # amplitude de l'anticipation DO
    bio_ref_kg_m3: float = 25.0       # biomasse de saturation de l'anticipation DO
    uia_alert_diag: float = UIA_ALERT_DIAG_MG_N_L
    no3_alert: float = 100.0          # g N/m³
    bed_load_alert: float = 60.0      # g COD/m² (organique seul, historique)
    bed_load_ms_alert: float = 200.0  # g MS/m² (organique + minéral)
    # Seuils physico-chimiques étendus
    no2_alert: float = 2.0            # mg N/L (alerte nitrite chronique)
    no2_cut_thresh: float = 5.0       # mg N/L (coupure ration sous pic NO2 aigu)
    cl_no2_min_ratio: float = 6.0     # ratio massique Cl- / NO2- protecteur
    h2s_free_alert: float = 0.015     # mg S/L H2S non ionisé
    po4_min_alert: float = 0.05       # mg P/L (risque blocage hétérotrophes/nit.)
    alk_min_alert: float = 1.6        # eq/m³ d'alcalinité TITRÉE (~80 mg CaCO3/L), comparable au terrain
    co2_free_alert_mg_l: float = 20.0 # mg CO2/L
    tss_gill_alert: float = 550.0     # g MS/m³ (approche colmatage branchial)
    ph_min_alert: float = 6.5
    ph_max_alert: float = 8.5
    ph_swing_alert: float = 0.6       # amplitude pH max
    temp_min_alert: float = 23.0      # °C
    temp_max_alert: float = 31.5      # °C
    algae_share_alert: float = 0.45   # fraction XALG du floc particulaire


@dataclass(frozen=True)
class CycleDiagnostic:
    dominant_limit: str
    limit_shares_pct: Mapping[str, float]
    max_uia_mgN_L: float
    max_no2_mgN_L: float
    min_o2_mg_L: float
    max_h2s_mgS_L: float                  # H2S total (nom conservé pour compatibilité)
    recommendations: tuple[str, ...]
    max_h2s_free_mgS_L: float = 0.0       # H2S libre, fraction toxique
    min_alk_titree_eq_m3: float = float("nan")  # alcalinité titrée minimale (meq/L)


@dataclass
class FarmCheckInput:
    """Saisies terrain hors modèle (fiches quotidienne / hebdomadaire / mensuelle)."""
    # Matériel, énergie & eau brute
    blower_pressure_high: bool = False
    dead_zones_observed: bool = False
    generator_ats_ok: bool = True
    backup_o2_ok: bool = True
    probes_calibrated_ok: bool = True
    raw_water_chlorine_mg_l: float = 0.0
    liner_leak_suspected: bool = False
    # Floc physique & microscopie
    imhoff_ml_l: float | None = None
    floc_color: str = "brown"          # "brown", "green", "dark_grey"
    rotten_egg_odor: bool = False
    heavy_white_foam: bool = False
    filamentous_bulking: bool = False
    # Santé, pathologie & biosécurité
    daily_mortality_pct: float = 0.0
    abnormal_swimming_or_piping: bool = False
    exophthalmia_or_ulcers: bool = False
    pale_or_brown_gills: bool = False
    parasites_on_smear: bool = False
    biosecurity_breach: bool = False
    # Nutrition, stock & récolte
    feed_refusal_observed: bool = False
    feed_mold_or_rancid: bool = False
    size_cv_pct: float | None = None
    off_flavor_geosmin: bool = False
    extra_notes: tuple[str, ...] = field(default_factory=tuple)


class AdaptivePilot:
    """Superviseur temps réel : ajuste aération, carbone et ration sur état courant."""

    def __init__(self, cfg: PilotConfig, bio_p: BioParams) -> None:
        self.cfg = cfg
        self.bio_p = bio_p
        self.limit_counts: dict[str, int] = {"protein": 0, "energy": 0, "do": 0, "uia": 0, "density": 0}
        self.reset()

    def reset(self) -> None:
        """Réinitialise les accumulateurs (pilote réutilisable entre runs)."""
        self.limit_counts = {"protein": 0, "energy": 0, "do": 0, "uia": 0, "density": 0}
        self.min_o2 = float("inf")
        self.max_uia = 0.0
        self.max_no2 = 0.0
        self.max_h2s = 0.0
        self.max_h2s_free = 0.0
        self.min_po4 = float("inf")
        self.min_alk = float("inf")
        self.max_co2_mg_l = 0.0
        self.max_tss = 0.0
        self.min_ph = float("inf")
        self.max_ph = 0.0
        self.min_temp = float("inf")
        self.max_temp = -float("inf")
        self.min_cl_no2_ratio = float("inf")
        self.max_alg_share = 0.0
        self.outage_steps = 0

    def step_advice(self, y: np.ndarray, fish: CohortsL0 | None, volume: float) -> dict[str, float]:
        v = y.tolist()
        o2 = max(0.0, v[S.O2])
        no2 = max(0.0, v[S.NO2])
        po4 = max(0.0, v[S.PO4])
        alk = max(0.0, v[S.ALK])
        h2s_tot = max(0.0, v[S.H2S])
        tc = v[S.TEMP]
        sal = max(0.0, v[S.SAL]) * 1e-3

        carb = speciate_newton(alk, v[S.DIC], tc, sal_ppt=sal, po4_gP_m3=po4)
        uia = max(0.0, v[S.TAN]) / (1.0 + 10.0 ** (pka_nh4(tc, sal) - carb.ph))
        h2s_free = h2s_tot / (1.0 + 10.0 ** (carb.ph - pka_h2s(tc, sal)))
        co2_mg_l = max(0.0, carb.co2_free_gC_m3) * _CO2_C_TO_MG_L
        tss = tss_gMS_m3(v, self.bio_p.conv_COD_VSS, self.bio_p.conv_COD_MS, self.bio_p.xmin_on)

        self.min_o2 = min(self.min_o2, o2)
        self.max_uia = max(self.max_uia, uia)
        self.max_no2 = max(self.max_no2, no2)
        self.max_h2s = max(self.max_h2s, h2s_tot)
        self.max_h2s_free = max(self.max_h2s_free, h2s_free)
        self.min_po4 = min(self.min_po4, po4)
        # Alerte sur l'alcalinité titrée (TA = ALK modèle - P total), seule mesurable au terrain
        self.min_alk = min(self.min_alk, alk_titree(alk, po4))
        self.max_co2_mg_l = max(self.max_co2_mg_l, co2_mg_l)
        self.max_tss = max(self.max_tss, tss)
        self.min_ph = min(self.min_ph, carb.ph)
        self.max_ph = max(self.max_ph, carb.ph)
        self.min_temp = min(self.min_temp, tc)
        self.max_temp = max(self.max_temp, tc)

        if v[S.AER_MULT] < 0.5:
            self.outage_steps += 1

        cfg = self.cfg
        if no2 > cfg.no2_alert:
            cl_eff = v[S.CL] if v[S.CL] > 0.0 else 0.55 * max(0.0, v[S.SAL])
            self.min_cl_no2_ratio = min(self.min_cl_no2_ratio, cl_eff / no2)

        org_cod = max(0.0, float(y[S.XH] + y[S.XALG] + y[S.XEPS] + y[S.XS]))
        if tss > 150.0 and org_cod > 1e-6:
            self.max_alg_share = max(self.max_alg_share, max(0.0, v[S.XALG]) / org_cod)

        # Suivi des limitations réelles : actif que le pilote agisse ou non (sinon le
        # diagnostic restait « indéterminé » avec le pilote désactivé).
        bio_kg_m3 = 0.0
        if fish is not None:
            bio_kg_m3 = (fish.N * fish.W) / (1000.0 * max(1e-9, volume))
            self._track_limits(o2, uia, bio_kg_m3, fish)

        if not cfg.enabled or fish is None:
            return {"feed_frac": cfg.feed_frac_base, "carbon_scale": 1.0, "do_cible": self.bio_p.DO_cible}

        # 1. Co-pilotage ration × qualité floc × multi-stress
        stress_cut = 1.0
        if o2 < cfg.o2_hypoxia:
            half = max(1e-9, 0.5 * cfg.o2_hypoxia)
            stress_cut = min(stress_cut, max(0.0, (o2 - half) / half))
        if uia > cfg.uia_alert:
            stress_cut = min(stress_cut, max(cfg.uia_cut_floor, 1.0 - (uia - cfg.uia_alert) / cfg.uia_cut_slope))
        if no2 > cfg.no2_cut_thresh:
            stress_cut = min(stress_cut, max(0.3, 1.0 - (no2 - cfg.no2_cut_thresh) / 10.0))
        if h2s_free > cfg.h2s_free_alert:
            stress_cut = min(stress_cut, 0.3)
        if tss > cfg.tss_gill_alert:
            stress_cut = min(stress_cut, max(0.5, 1.0 - (tss - cfg.tss_gill_alert) / 300.0))

        floc_rich = (y[S.XH] + y[S.XALG] + y[S.XEPS]) * self.bio_p.conv_COD_VSS
        feed_frac = cfg.feed_frac_base
        if cfg.smart_feed_on:
            bonus_graz = cfg.graz_bonus if floc_rich > cfg.floc_rich_threshold else 0.0
            nominal = max(cfg.feed_frac_min, cfg.feed_frac_base - bonus_graz)
            feed_frac = nominal * stress_cut

        # 2. Carbone adaptatif : baisse quand TSS approche la cible de purge
        tss_ratio = tss / max(1.0, cfg.tss_cible)
        if tss_ratio >= 1.0:
            carbon_scale = 0.0
        elif tss_ratio > cfg.carbon_tss_cutoff:
            carbon_scale = (1.0 - tss_ratio) / max(1e-6, 1.0 - cfg.carbon_tss_cutoff)
        else:
            carbon_scale = 1.0

        # 3. Aération prédictive
        ff_boost = cfg.ff_boost * min(1.0, bio_kg_m3 / cfg.bio_ref_kg_m3)
        do_cible = cfg.target_do + ff_boost
        if h2s_free > cfg.h2s_free_alert or co2_mg_l > cfg.co2_free_alert_mg_l:
            do_cible = max(do_cible, cfg.target_do + cfg.do_margin_ff)

        return {"feed_frac": feed_frac, "carbon_scale": carbon_scale, "do_cible": do_cible}

    def _track_limits(self, o2: float, uia: float, bio_kg_m3: float, fish: CohortsL0) -> None:
        """Compte le facteur qui limite la croissance à ce pas (O2, UIA, densité, protéines, énergie)."""
        cfg = self.cfg
        dens_lim = (bio_kg_m3 / max(1e-6, fish.p.DENS_50)) ** fish.p.DENS_n
        if o2 < cfg.o2_hypoxia:
            self.limit_counts["do"] += 1
        elif uia > cfg.uia_alert:
            self.limit_counts["uia"] += 1
        elif dens_lim > cfg.dens_limit_frac:
            self.limit_counts["density"] += 1
        elif fish._last_flux:
            lim = fish._last_flux.get("limiting")
            if lim in ("protein", "energy"):
                self.limit_counts[lim] += 1
            else:
                dw_p = fish._last_flux.get("dw_protein", 0.0)
                dw_e = fish._last_flux.get("dw_energy", 0.0)
                self.limit_counts["protein" if dw_p <= dw_e else "energy"] += 1

    def summarize(
        self,
        fish_stats: Mapping[str, float],
        final_y: np.ndarray,
        farm_checks: FarmCheckInput | None = None,
    ) -> CycleDiagnostic:
        n_tot = sum(self.limit_counts.values())
        tot = max(1, n_tot)
        shares = {k: 100.0 * v / tot for k, v in self.limit_counts.items()}
        dom = max(shares, key=shares.get) if n_tot > 0 else "indéterminé"
        cfg = self.cfg
        recs: list[str] = []

        if self.min_o2 < cfg.o2_hypoxia:
            recs.append(f"O2 min bas ({self.min_o2:.2f} mg/L) : augmenter k_La_20 ou activer smart_feed.")
        if self.outage_steps > 0:
            recs.append(f"Panne/chute d'aération détectée ({self.outage_steps} pas) : vérifier ATS/groupe et O2 secours.")
        if self.max_uia > cfg.uia_alert_diag:
            recs.append(f"UIA max élevé ({self.max_uia:.3f} mg N/L) : abaisser pH_cible (~7.1) ou doser carbone.")
        if self.max_no2 > cfg.no2_alert:
            msg = f"NO2 max élevé ({self.max_no2:.2f} mg N/L)"
            if self.min_cl_no2_ratio < cfg.cl_no2_min_ratio:
                msg += f" avec ratio Cl-/NO2- insuffisant ({self.min_cl_no2_ratio:.1f} < {cfg.cl_no2_min_ratio:.0f}) : ajouter NaCl."
            else:
                msg += " : vérifier NOB, O2 (> 4 mg/L) et ne pas sur-purger."
            recs.append(msg)
        if float(final_y[S.NO3]) > cfg.no3_alert:
            recs.append(f"Accumulation NO3 ({final_y[S.NO3]:.1f} mg N/L) : activer clarifier_on=True ou exchange_no3_cible.")
        if self.max_h2s_free > cfg.h2s_free_alert:
            recs.append(f"H2S libre toxique ({self.max_h2s_free:.3f} mg S/L) : purger cône central, aérer et éviter pH acide.")

        if self.min_alk < cfg.alk_min_alert:
            recs.append(f"Alcalinité titrée basse ({self.min_alk:.2f} meq/L = {50.04 * self.min_alk:.0f} mg CaCO3/L < {cfg.alk_min_alert:.1f}) : tamponner au NaHCO3/CaCO3.")
        if self.min_ph < cfg.ph_min_alert or self.max_ph > cfg.ph_max_alert:
            recs.append(f"pH hors plage [{cfg.ph_min_alert:.1f}, {cfg.ph_max_alert:.1f}] ({self.min_ph:.2f}-{self.max_ph:.2f}) : corriger tampon/dégazage.")
        elif np.isfinite(self.min_ph) and (self.max_ph - self.min_ph) > cfg.ph_swing_alert:
            recs.append(f"Amplitude pH élevée ({self.max_ph - self.min_ph:.2f} unités) : renforcer KH et surveiller bloom algal.")
        if self.max_co2_mg_l > cfg.co2_free_alert_mg_l:
            recs.append(f"CO2 dissous élevé ({self.max_co2_mg_l:.1f} mg/L > {cfg.co2_free_alert_mg_l:.0f}) : améliorer dégazage.")
        if self.min_po4 < cfg.po4_min_alert:
            recs.append(f"Épuisement PO4 ({self.min_po4:.3f} mg P/L) : risque de blocage biofloc/nitrification.")
        if np.isfinite(self.min_temp) and (self.min_temp < cfg.temp_min_alert or self.max_temp > cfg.temp_max_alert):
            recs.append(f"Température hors confort tilapia ({self.min_temp:.1f}-{self.max_temp:.1f} °C) : adapter ration / thermie.")

        if self.max_tss > cfg.tss_gill_alert:
            recs.append(f"TSS élevé ({self.max_tss:.0f} g MS/m3 > {cfg.tss_gill_alert:.0f}) : risque colmatage branchial, purger progressivement.")
        if self.max_alg_share > cfg.algae_share_alert:
            recs.append(f"Dominance algale ({100*self.max_alg_share:.0f}% du floc) : risque chute O2 nocturne, ombrager ou ajuster C:N.")

        depth_fin = max(0.05, float(final_y[S.DEPTH]))
        conv_org = self.bio_p.conv_COD_VSS if self.bio_p.xmin_on else self.bio_p.conv_COD_MS
        bed_cod_m2 = float(final_y[S.XSED]) * depth_fin
        bed_ms_m2 = (conv_org * float(final_y[S.XSED]) + float(final_y[S.XSED_MIN])) * depth_fin
        if bed_cod_m2 > cfg.bed_load_alert:
            recs.append(
                f"Charge benthique organique élevée ({bed_cod_m2:.0f} > {cfg.bed_load_alert:.0f} g COD/m2) : "
                "activer sludge_drain régulier."
            )
        if bed_ms_m2 > cfg.bed_load_ms_alert:
            recs.append(
                f"Envasement total élevé ({bed_ms_m2:.0f} > {cfg.bed_load_ms_alert:.0f} g MS/m2, "
                f"dont minéral {float(final_y[S.XSED_MIN]) * depth_fin:.0f} g/m2) : "
                "activer sludge_target_ms_gMS_m2."
            )

        if fish_stats.get("fcr_eaten", 0.0) > cfg.fcr_target_max:
            recs.append(
                f"FCR > {cfg.fcr_target_max:.2f} : revoir la ration et le broutage du biofloc."
            )
        cp_f = fish_stats.get("cp_feed_mean_pct", fish_stats.get("cp_feed_pct", 0.0))
        cp_p = fish_stats.get("cp_plateau_pct", 0.0)
        if cp_p > 0.0 and cp_f + 1.0 < cp_p:
            recs.append(
                f"Carence protéique : aliment {cp_f:.0f} % < plateau {cp_p:.0f} % "
                "(la croissance est bridée par les protéines)."
            )
        elif cp_p > 0.0 and cp_f > cp_p + 3.0:
            recs.append(
                f"Excès protéique : aliment {cp_f:.0f} % > plateau {cp_p:.0f} % "
                "(azote et coût sans gain de croissance)."
            )

        w = fish_stats.get("w_mean_g", 0.0)
        dp_de = fish_stats.get("dp_de_g_mj", 0.0)
        de = fish_stats.get("de_mj_kg", 0.0)
        if w >= 100.0 and dp_de > 0.0 and not 17.0 <= dp_de <= 21.5:
            recs.append(
                f"DP/DE {dp_de:.1f} g/MJ hors bande 17-21,5 (gros poisson) : "
                "ajuster protéines ou énergie (Koch 2017, AFST 2019)."
            )
        if de > 15.0:
            recs.append(
                f"Énergie aliment {de:.1f} MJ/kg > 15 : aucun gain au-delà de 14 MJ/kg, "
                "risque de gras (Meurer 2006, Goncalves 2009, JAI 2007)."
            )
        if w >= 10.0 and 0.0 < fish_stats.get("fcr_eaten", 0.0) < 0.95:
            recs.append(
                f"FCR ingéré {fish_stats['fcr_eaten']:.2f} sous la littérature (0,99-1,6) : "
                "crédit de floc probablement excessif, vérifier V_filt_max et f_floc_diet_max."
            )
        ed_inc = fish_stats.get("ed_inc_kj_g", 0.0)
        ne_on = fish_stats.get("ne_on", 0.0) >= 0.5
        maint = fish_stats.get(
            "maint_real_kj_kg08_d",
            fish_stats.get("fhp_kj_kg08_d", 0.0) if ne_on
            else fish_stats.get("maint_kj_kg08_d", 0.0),
        )
        maint_bas = 25.0 if ne_on else 45.0
        maint_haut = 60.0 if ne_on else 83.0
        if ed_inc > 8.5 or 0.0 < maint < maint_bas:
            recs.append(
                f"Dette modèle connue (pas un défaut de conduite) : énergie du gain "
                f"{ed_inc:.1f} kJ/g contre 4-8 en littérature, entretien {maint:.0f} "
                f"kJ/kg^0.8/j contre {maint_bas:.0f}-{maint_haut:.0f}. Corriger ed_inc avec "
                "le crédit de floc et la ration, après E2 (voir NE_FORMULATION.md)."
            )

        if farm_checks is not None:
            recs.extend(audit_farm_observations(farm_checks))

        if not recs:
            recs.append("Conduite équilibrée : paramètres sanitaires et FCR dans la cible BFT.")
        return CycleDiagnostic(
            dominant_limit=dom,
            limit_shares_pct=shares,
            max_uia_mgN_L=self.max_uia,
            max_no2_mgN_L=self.max_no2,
            min_o2_mg_L=self.min_o2,
            max_h2s_mgS_L=self.max_h2s,
            recommendations=tuple(recs),
            max_h2s_free_mgS_L=self.max_h2s_free,
            min_alk_titree_eq_m3=self.min_alk if np.isfinite(self.min_alk) else float("nan"),
        )


def audit_farm_observations(obs: FarmCheckInput) -> list[str]:
    """Traduit les contrôles terrain (matériel, floc, pathologie, stocks) en alertes concrètes."""
    alerts: list[str] = []
    if obs.blower_pressure_high or obs.dead_zones_observed:
        alerts.append("[TERRAIN/AIR] Pression soufflante élevée ou zones mortes : inspecter/détartrer diffuseurs et réseau d'air.")
    if not obs.generator_ats_ok or not obs.backup_o2_ok:
        alerts.append("[TERRAIN/SECOURS] Groupe électrogène/ATS ou O2 de secours non conforme : risque mortalité totale en coupure secteur.")
    if not obs.probes_calibrated_ok:
        alerts.append("[TERRAIN/MÉTROLOGIE] Sondes non étalonnées : nettoyer têtes immergées et recalibrer pH/O2 avant toute décision.")
    if obs.raw_water_chlorine_mg_l > 0.01:
        alerts.append(f"[TERRAIN/EAU BRUTE] Chlore détecté ({obs.raw_water_chlorine_mg_l:.2f} mg/L) : déchlorer impérativement avant appoint.")
    if obs.liner_leak_suspected:
        alerts.append("[TERRAIN/INFRA] Fuite géomembrane suspectée : inspecter passe-parois, vannes de purge et niveau réel.")

    if obs.imhoff_ml_l is not None and obs.imhoff_ml_l > 50.0:
        alerts.append(f"[TERRAIN/FLOC] Imhoff élevé ({obs.imhoff_ml_l:.0f} mL/L) : purger via décanteur et réduire source carbonée.")
    if obs.floc_color == "dark_grey" or obs.rotten_egg_odor:
        alerts.append("[TERRAIN/ANERO] Floc gris/noir ou odeur d'œuf pourri (H2S) : purger boues de fond doucement et aérer au maximum.")
    if obs.heavy_white_foam:
        alerts.append("[TERRAIN/FLOC] Mousse blanche épaisse : réduire dosage carbone, vérifier mortalité bactérienne et qualité protéique.")
    if obs.filamentous_bulking:
        alerts.append("[TERRAIN/MICRO] Bulking filamenteux observé : corriger O2/C:N et purger les écumes/boues flottantes.")

    if obs.daily_mortality_pct > 0.3 or obs.abnormal_swimming_or_piping:
        alerts.append("[TERRAIN/URGENCE SANTÉ] Mortalité aiguë ou nage anormale : jeûne immédiat, vérifier O2/UIA/NO2 et réaliser frottis/nécropsie.")
    if obs.exophthalmia_or_ulcers:
        alerts.append("[TERRAIN/BACTÉRIE] Exophtalmie/ulcères (suspicion Streptococcus/Aeromonas/TiLV) : isoler bassin, baisser T° si possible, avis vétérinaire.")
    if obs.pale_or_brown_gills:
        alerts.append("[TERRAIN/BRANCHIES] Branchies pâles ou brunes : vérifier NO2 (sel d'urgence), anémie ou parasites branchiaux.")
    if obs.parasites_on_smear:
        alerts.append("[TERRAIN/PARASITES] Parasites au frottis : identifier espèce (Trichodina/monogènes) avant traitement ciblé (attention impact biofloc).")
    if obs.biosecurity_breach:
        alerts.append("[TERRAIN/BIOSÉCURITÉ] Écart biosécurité : renouveler pédiluves, dédier épuisettes par bassin et éliminer cadavres hors site.")

    if obs.feed_refusal_observed:
        alerts.append("[TERRAIN/ALIMENT] Refus alimentaires observés : stopper distribution immédiatement et contrôler chimie de l'eau.")
    if obs.feed_mold_or_rancid:
        alerts.append("[TERRAIN/STOCK] Aliment moisi ou rance détecté : écarter le lot immédiatement (risque aflatoxines/entérite).")
    if obs.size_cv_pct is not None and obs.size_cv_pct > 30.0:
        alerts.append(f"[TERRAIN/CHEPTEL] Forte hétérogénéité (CV={obs.size_cv_pct:.0f}% > 30%) : planifier calibrage/tri des poissons.")
    if obs.off_flavor_geosmin:
        alerts.append("[TERRAIN/RÉCOLTE] Goût de vase (géosmine/MIB) détecté : prévoir dégorgement en eau claire aérée 24-72 h avant vente.")

    return alerts
```

## `app.py`

```python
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
```

## `biology.py`

```python
"""Processus biologiques et physico-chimiques vectorisés (avec cycle EPS/biofloc)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from bftsim3.chemistry import (
    co2_sat_weiss, n2_sat_he, o2_sat_bk, pka_hno2, pka_nh4, speciate_newton,
)
from bftsim3.states import COMP, S, CompiledReaction, compile_reaction, tss_gMS_m3


@dataclass(frozen=True)
class CarbonSource:
    """Source carbonée : pouvoir oxydant (COD) et voie d'entrée dans le modèle."""
    key: str
    label: str
    g_cod_per_g: float
    route: str           # "SMEL" = soluble ; "XS" = particulaire (hydrolyse préalable)
    note: str


CARBON_SOURCES: dict[str, CarbonSource] = {
    "molasses": CarbonSource("molasses", "Mélasse de canne", 0.70, "SMEL",
                             "sucres ~50 % ; soluble, assimilable immédiatement"),
    "wheat_flour": CarbonSource("wheat_flour", "Farine de blé", 1.05, "XS",
                                "amidon ~70 % ; Soliman & Abdel-Tawwab 2022 (doi 10.2478/aoas-2022-0025) : meilleur floc que la mélasse"),
    "wheat_bran": CarbonSource("wheat_bran", "Son de blé", 0.95, "XS",
                               "amidon 15-20 %, fibres ~40 % ; hydrolyse plus lente"),
    "rice_bran": CarbonSource("rice_bran", "Son de riz", 1.15, "XS",
                              "amidon 30-35 %, lipides 15-20 %"),
}


def carbon_source(key: str) -> CarbonSource:
    """Source par clé ; erreur explicite plutôt que repli silencieux sur la mélasse."""
    try:
        return CARBON_SOURCES[key]
    except KeyError:
        raise ValueError(
            f"source de carbone inconnue : {key!r} ; choisir parmi {sorted(CARBON_SOURCES)}"
        ) from None


@dataclass
class BioParams:
    # Aération & gaz
    k_La_20: float = 6.0
    theta_aer: float = 1.024
    alpha_aer: float = 0.85
    alpha_tss_k: float = 7.71e-5
    P_atm_kPa: float = 101.325       # niveau de la mer ; altitude du site via `altitude_m` du scénario
    co2_ppm: float = 425.0
    DO_cible: float = 4.5
    kla_boost_max: float = 2.0
    f_CO2_O2: float = 0.88
    f_N2_O2: float = 0.95
    k_NH3_20: float = 0.0566
    theta_NH3: float = 1.1388
    # Hétérotrophes + matrice EPS
    mu_max_H: float = 4.80
    K_S: float = 8.0
    K_O2_H: float = 0.20
    K_NH4_H: float = 0.15
    K_PO4_het: float = 0.01
    Y_H: float = 0.63
    Y_H_mel: float = 0.708
    f_EPS: float = 0.25
    probiotic_cfu_ml: float = 1.0e6
    probiotic_ref_cfu: float = 1.0e6
    k_probiotic: float = 0.12
    probiotic_interval_d: float = 0.0
    probiotic_dose_cfu_ml: float = 1.0e8
    probiotic_half_life_d: float = 7.0
    floc_seed_startup_d: float = 7.0
    T_min_bact: float = 5.0
    T_opt_bact: float = 30.0
    T_max_bact: float = 42.0
    b_T_bact: float = 4.0
    b_H: float = 0.15
    b_EPS: float = 0.15
    k_H: float = 5.20
    k_H_XF: float = 5.20             # 1/j : hydrolyse de XF ; = k_H (cinétique historique), à calibrer (0,3-1 plausible pour la fibre)
    K_X: float = 1.00
    q_den: float = 0.10
    K_NO3: float = 0.50
    K_O2_den: float = 0.20
    k_urea: float = 1.0
    f_XI: float = 0.10
    f_lysis_XS: float = 0.70
    # Nitrification
    mu_max_AOB: float = 0.85
    K_NH4_AOB: float = 0.70
    K_O2_AOB: float = 0.90
    Y_AOB: float = 0.15
    b_AOB: float = 0.08
    mu_max_NOB: float = 0.75
    K_NO2_NOB: float = 0.50
    K_O2_NOB: float = 1.20
    Y_NOB: float = 0.06
    b_NOB: float = 0.07
    K_ALK: float = 0.50
    K_PO4_nit: float = 0.01
    theta_nit: float = 1.08
    theta_nit_NOB: float = 1.06
    T_ref_nit: float = 20.0
    T_opt_nit_hi: float = 34.0       # au-delà de 34 °C, freinage thermique (neutre <= 34 °C)
    T_max_nit: float = 42.0          # arrêt total de nitrification à 42 °C
    K_I_FA_AOB: float = 35.0
    K_I_FA_NOB: float = 0.35
    K_I_FNA: float = 0.030
    pH_lo_nit: float = 6.5
    pH_hi_nit: float = 9.0
    # Algues (Beer-Lambert actif)
    mu_max_ALG: float = 1.50
    K_N_ALG: float = 0.50
    K_CO2_ALG: float = 0.50
    K_I_ALG: float = 100.0
    K_PO4_alg: float = 0.02
    Q_10_ALG: float = 2.0
    T_opt_alg_hi: float = 35.0      # au-delà de 35 °C, frein thermique propre aux algues
    T_max_alg: float = 40.0         # arrêt total de la croissance algale à 40 °C
    b_ALG: float = 0.10
    k_light_bg: float = 0.50
    k_light_tss: float = 0.005
    # Contrôle alcalinité & carbone
    pH_cible: float = 7.3
    gain_alk_ph: float = 2.0
    tau_dose: float = 1.0 / 24.0
    C_per_eq: float = 12.011
    # g DCO de carbone / g N de TAN. 16,14 = 1/(0,0875 x Y_H_mel) ignore les EPS (moins riches en N) :
    # l'assimilation complète demanderait ~18,7 (voir carbon_ratio_assimilation_totale). Avec 16,14,
    # ~14 % du TAN est volontairement laissé à la nitrification (choix du calage, non modifié).
    carbon_ratio: float = 16.14
    carbon_source: str = "molasses"
    DO_min_carbone: float = 2.5
    ramp_o2_carbone: float = 0.5
    ramp_o2_dmin: float = 0.01
    n_hill_fa: float = 2.0
    # Solides
    conv_COD_VSS: float = 1.0 / 1.42
    conv_COD_MS: float = 0.873
    xmin_on: bool = True


def pression_altitude_kpa(altitude_m: float) -> float:
    """Pression atmosphérique standard (kPa) à une altitude donnée (atmosphère normalisée OACI)."""
    return 101.325 * (1.0 - 2.25577e-5 * float(altitude_m)) ** 5.25588


def carbon_ratio_assimilation_totale(p: BioParams) -> float:
    """Ratio DCO/N qui ferait assimiler tout le TAN par les hétérotrophes (XH + EPS) sur mélasse."""
    from bftsim3.states import COMP, ELEMENTS
    i_n = ELEMENTS.index("N")
    n_xh = float(COMP[i_n, int(S.XH)])
    n_eps = float(COMP[i_n, int(S.XEPS)])
    return 1.0 / (p.Y_H_mel * ((1.0 - p.f_EPS) * n_xh + p.f_EPS * n_eps))


def _monod(c: float, k: float) -> float:
    return c / (k + c) if c > 0.0 else 0.0


class BioSystem:
    """Assembleur vectorisé sans allocation de dict à l'exécution."""

    def __init__(self, params: BioParams) -> None:
        self.p = params
        p = params
        if p.C_per_eq > 0.0 and p.pH_cible > 8.15:
            raise ValueError(f"pH_cible={p.pH_cible} inatteignable avec NaHCO3 (C_per_eq>0)")
        if p.T_max_nit <= p.T_opt_nit_hi:
            raise ValueError(f"T_max_nit ({p.T_max_nit}) doit être > T_opt_nit_hi ({p.T_opt_nit_hi})")
        if p.T_max_alg <= p.T_opt_alg_hi:
            raise ValueError(f"T_max_alg ({p.T_max_alg}) doit être > T_opt_alg_hi ({p.T_opt_alg_hi})")

        self._src_key = p.carbon_source
        self._route_xs = 1.0 if carbon_source(p.carbon_source).route == "XS" else 0.0
        ph_opt = 0.5 * (p.pH_lo_nit + p.pH_hi_nit)
        self._norm_ph = 1.0 / (1.0 + 10.0 ** (p.pH_lo_nit - ph_opt) + 10.0 ** (ph_opt - p.pH_hi_nit))

        i_n_xb = float(COMP[0, int(S.XH)])
        c_urea = float(COMP[1, int(S.UREA)])
        closes_bio = {"N": S.TAN, "COD": S.O2, "charge": S.ALK, "C": S.DIC, "P": S.PO4}
        closes_den = {"COD": S.SS, "N": S.TAN, "C": S.DIC, "charge": S.ALK, "P": S.PO4}

        specs: list[tuple[str, CompiledReaction]] = [
            ("het_growth_ss", compile_reaction(
                "het_growth_ss", {S.SS: -1.0 / p.Y_H, S.XH: 1.0 - p.f_EPS, S.XEPS: p.f_EPS},
                closes_bio, (S.SS, S.TAN, S.O2, S.PO4, S.ALK))),
            ("het_growth_mel", compile_reaction(
                "het_growth_mel", {S.SMEL: -1.0 / p.Y_H_mel, S.XH: 1.0 - p.f_EPS, S.XEPS: p.f_EPS},
                closes_bio, (S.SMEL, S.TAN, S.O2, S.PO4, S.ALK))),
            ("het_decay_min", compile_reaction(
                "het_decay_min", {S.XH: -1.0}, closes_bio, (S.XH, S.O2))),
            ("het_decay_xs", compile_reaction(
                "het_decay_xs", {S.XH: -1.0, S.XS: 1.0}, closes_bio, (S.XH,))),
            ("het_decay_xi", compile_reaction(
                "het_decay_xi", {S.XH: -1.0, S.XI: 1.0}, {}, (S.XH,))),
            ("eps_decay_min", compile_reaction(
                "eps_decay_min", {S.XEPS: -1.0}, closes_bio, (S.XEPS, S.O2))),
            ("hydrolysis", compile_reaction(
                "hydrolysis", {S.XS: -1.0, S.SS: 1.0}, {}, (S.XS, S.XH))),
            ("hydrolysis_xf", compile_reaction(
                "hydrolysis_xf", {S.XF: -1.0, S.SS: 1.0},
                {"N": S.TAN, "P": S.PO4, "charge": S.ALK}, (S.XF, S.XH, S.TAN, S.PO4, S.ALK))),
            ("urea_hyd", compile_reaction(
                "urea_hyd", {S.UREA: -1.0, S.DIC: c_urea},
                {"N": S.TAN, "charge": S.ALK}, (S.UREA,))),
            ("denit", compile_reaction(
                "denit", {S.NO3: -1.0, S.N2: 1.0}, closes_den, (S.NO3, S.XH, S.SS))),
            ("aob_growth", compile_reaction(
                "aob_growth",
                {S.TAN: -1.0 / p.Y_AOB, S.NO2: 1.0 / p.Y_AOB - i_n_xb, S.XAOB: 1.0},
                {"COD": S.O2, "charge": S.ALK, "C": S.DIC, "P": S.PO4},
                (S.TAN, S.O2, S.XAOB, S.PO4, S.ALK, S.DIC))),
            ("nob_growth", compile_reaction(
                "nob_growth",
                {S.NO2: -1.0 / p.Y_NOB, S.NO3: 1.0 / p.Y_NOB - i_n_xb, S.XNOB: 1.0},
                {"COD": S.O2, "charge": S.ALK, "C": S.DIC, "P": S.PO4},
                (S.NO2, S.O2, S.XNOB, S.PO4, S.DIC))),
            ("aob_decay_min", compile_reaction(
                "aob_decay_min", {S.XAOB: -1.0}, closes_bio, (S.XAOB, S.O2))),
            ("aob_decay_xs", compile_reaction(
                "aob_decay_xs", {S.XAOB: -1.0, S.XS: 1.0}, closes_bio, (S.XAOB,))),
            ("aob_decay_xi", compile_reaction(
                "aob_decay_xi", {S.XAOB: -1.0, S.XI: 1.0}, {}, (S.XAOB,))),
            ("nob_decay_min", compile_reaction(
                "nob_decay_min", {S.XNOB: -1.0}, closes_bio, (S.XNOB, S.O2))),
            ("nob_decay_xs", compile_reaction(
                "nob_decay_xs", {S.XNOB: -1.0, S.XS: 1.0}, closes_bio, (S.XNOB,))),
            ("nob_decay_xi", compile_reaction(
                "nob_decay_xi", {S.XNOB: -1.0, S.XI: 1.0}, {}, (S.XNOB,))),
            ("alg_photo_nh4", compile_reaction(
                "alg_photo_nh4", {S.XALG: 1.0},
                {"N": S.TAN, "COD": S.O2, "C": S.DIC, "charge": S.ALK, "P": S.PO4},
                (S.XALG, S.TAN, S.ALK, S.DIC, S.PO4))),
            ("alg_photo_no3", compile_reaction(
                "alg_photo_no3", {S.XALG: 1.0},
                {"N": S.NO3, "COD": S.O2, "C": S.DIC, "charge": S.ALK, "P": S.PO4},
                (S.XALG, S.NO3, S.DIC, S.PO4))),
            ("alg_decay_min", compile_reaction(
                "alg_decay_min", {S.XALG: -1.0}, closes_bio, (S.XALG, S.O2))),
            ("alg_decay_xs", compile_reaction(
                "alg_decay_xs", {S.XALG: -1.0, S.XS: 1.0}, closes_bio, (S.XALG,))),
            # Processus externes
            ("otr", compile_reaction("otr", {S.O2: 1.0}, {}, (), external=True)),
            ("o2_degas", compile_reaction("o2_degas", {S.O2: -1.0}, {}, (S.O2,), external=True)),
            ("co2_strip", compile_reaction("co2_strip", {S.DIC: -1.0}, {}, (S.DIC,), external=True)),
            ("co2_absorb", compile_reaction("co2_absorb", {S.DIC: 1.0}, {}, (), external=True)),
            ("n2_degas", compile_reaction("n2_degas", {S.N2: -1.0}, {}, (S.N2,), external=True)),
            ("nh3_vol", compile_reaction(
                "nh3_vol", {S.TAN: -1.0, S.ALK: -1.0 / 14.0}, {}, (S.TAN, S.ALK), external=True)),
            ("alk_dose", compile_reaction(
                "alk_dose", {S.ALK: 1.0, S.DIC: p.C_per_eq}, {}, (), external=True)),
            ("carbon_dose", compile_reaction(
                "carbon_dose", {S.SMEL: 1.0}, {}, (), external=True)),
            ("carbon_dose_xs", compile_reaction(
                "carbon_dose_xs", {S.XS: 1.0}, {}, (), external=True)),
        ]

        self.names = tuple(n for n, _ in specs)
        self.compiled = tuple(c for _, c in specs)
        self.nu_T = np.column_stack([c.nu for c in self.compiled])
        self.ext_mask = np.array([c.external for c in self.compiled], dtype=bool)
        self.nu_ext_T = self.nu_T[:, self.ext_mask]
        self._tan_load_macro: float = 0.0
        self._cache: list[tuple[bytes, np.ndarray]] = []

    def clear_cache(self) -> None:
        self._cache.clear()

    def set_fish_tan_load(self, tan_load_gN_m3_d: float) -> None:
        self._tan_load_macro = max(0.0, float(tan_load_gN_m3_d))

    def carbon_pulse(self, y: np.ndarray, tan_load_gN_m3_d: float,
                     interval_d: float) -> tuple[np.ndarray, float]:
        p = self.p
        o2 = max(0.0, float(y[S.O2]))
        f_o2_c = min(1.0, max(0.0, (o2 - p.DO_min_carbone) / p.ramp_o2_carbone)) if p.DO_min_carbone > 0.0 else 1.0
        cod = p.carbon_ratio * max(0.0, float(tan_load_gN_m3_d)) * interval_d * f_o2_c
        dvec = np.zeros(S.N_STATES, dtype=float)
        if p.carbon_source != self._src_key:
            self._src_key = p.carbon_source
            self._route_xs = 1.0 if carbon_source(p.carbon_source).route == "XS" else 0.0
        dvec[int(S.XS if self._route_xs > 0.5 else S.SMEL)] = cod
        return dvec, cod

    def rates(self, y: np.ndarray) -> np.ndarray:
        key = y.tobytes()
        for yr, rr in self._cache:
            if key == yr:
                return rr
        v = y.tolist()
        p = self.p
        tan = max(0.0, v[S.TAN])
        no2 = max(0.0, v[S.NO2])
        no3 = max(0.0, v[S.NO3])
        o2 = max(0.0, v[S.O2])
        alk = max(0.0, v[S.ALK])
        dic = max(0.0, v[S.DIC])
        ss = max(0.0, v[S.SS])
        smel = max(0.0, v[S.SMEL])
        xh = max(0.0, v[S.XH])
        xs = max(0.0, v[S.XS])
        xeps = max(0.0, v[S.XEPS])
        xalg = max(0.0, v[S.XALG])
        xaob = max(0.0, v[S.XAOB])
        xnob = max(0.0, v[S.XNOB])
        n2 = max(0.0, v[S.N2])
        urea = max(0.0, v[S.UREA])
        po4 = max(0.0, v[S.PO4])
        sal_ppt = max(0.0, v[S.SAL]) * 1e-3
        depth = max(0.05, v[S.DEPTH])
        tc = v[S.TEMP]
        par = max(0.0, v[S.PAR])

        carb = speciate_newton(alk, dic, tc, sal_ppt=sal_ppt, po4_gP_m3=po4, borate=True)
        ph = carb.ph
        f_nh3 = 1.0 / (1.0 + 10.0 ** (pka_nh4(tc, sal_ppt) - ph))
        fa = tan * f_nh3
        fna = no2 / (1.0 + (10.0 ** (-pka_hno2(tc, sal_ppt))) * (10.0 ** ph))
        tss = tss_gMS_m3(v, p.conv_COD_VSS, p.conv_COD_MS, p.xmin_on)

        # Hétérotrophes + EPS
        if tc <= p.T_min_bact or tc >= p.T_max_bact:
            ft_h = 0.0
        else:
            v_t = ((tc - p.T_min_bact) / (p.T_opt_bact - p.T_min_bact) if tc < p.T_opt_bact
                   else (p.T_max_bact - tc) / (p.T_max_bact - p.T_opt_bact))
            ft_h = (v_t ** p.b_T_bact) * math.exp(p.b_T_bact * (1.0 - v_t))
        if p.probiotic_cfu_ml > p.probiotic_ref_cfu:
            f_prob = 1.0 + p.k_probiotic * math.log10(p.probiotic_cfu_ml / max(1.0, p.probiotic_ref_cfu))
        else:
            f_prob = 1.0
        den_s = p.K_S + ss + smel
        lim_h = (ft_h * f_prob * p.mu_max_H * _monod(tan, p.K_NH4_H) * _monod(o2, p.K_O2_H)
                 * _monod(po4, p.K_PO4_het) * xh)
        r_het_ss = lim_h * (ss / den_s) if (ss > 0.0 and alk > 0.0) else 0.0
        r_het_mel = lim_h * (smel / den_s) if (smel > 0.0 and alk > 0.0) else 0.0
        r_het_dec = ft_h * p.b_H * xh
        f_ox = min(1.0, o2 / p.ramp_o2_dmin)
        r_het_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_het_dec * f_ox if xh > 0.0 else 0.0
        r_het_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_het_dec if xh > 0.0 else 0.0
        r_het_dxi = p.f_XI * r_het_dec if xh > 0.0 else 0.0
        r_eps_dmin = ft_h * p.b_EPS * xeps * f_ox if xeps > 0.0 else 0.0
        r_hyd = ft_h * p.k_H * (xs / (p.K_X * xh + xs)) * xh if (xs > 0.0 and xh > 0.0) else 0.0
        xf = max(0.0, v[S.XF])
        r_hyd_xf = (ft_h * p.k_H_XF * (xf / (p.K_X * xh + xf)) * xh
                    * _monod(tan, p.K_NH4_H) * _monod(po4, p.K_PO4_het)
                    if (xf > 0.0 and xh > 0.0 and tan > 0.0 and po4 > 0.0 and alk > 0.0) else 0.0)
        r_urea = ft_h * p.k_urea * urea if urea > 0.0 else 0.0
        r_denit = (ft_h * p.q_den * _monod(no3, p.K_NO3) * (p.K_O2_den / (p.K_O2_den + o2))
                   * _monod(ss, p.K_S) * _monod(po4, p.K_PO4_het) * xh) if (no3 > 0.0 and xh > 0.0 and ss > 0.0) else 0.0

        # Nitrification (frein haute température au-dessus de T_opt_nit_hi)
        ft_n = p.theta_nit ** (tc - p.T_ref_nit)
        ft_n_nob = p.theta_nit_NOB ** (tc - p.T_ref_nit)
        f_nit_hi = (1.0 if tc <= p.T_opt_nit_hi
                    else (max(0.0, (p.T_max_nit - tc) / (p.T_max_nit - p.T_opt_nit_hi)) ** 2))
        f_alg_hi = (1.0 if tc <= p.T_opt_alg_hi
                    else (max(0.0, (p.T_max_alg - tc) / (p.T_max_alg - p.T_opt_alg_hi)) ** 2))
        f_ph_nit = min(1.0, (1.0 / (1.0 + 10.0 ** (p.pH_lo_nit - ph) + 10.0 ** (ph - p.pH_hi_nit))) / self._norm_ph)
        r_aob = (p.mu_max_AOB * ft_n * f_nit_hi * f_ph_nit / (1.0 + (fa / p.K_I_FA_AOB) ** p.n_hill_fa)
                 * _monod(tan, p.K_NH4_AOB) * _monod(o2, p.K_O2_AOB) * _monod(alk, p.K_ALK)
                 * _monod(po4, p.K_PO4_nit) * xaob) if (tan > 0.0 and o2 > 0.0 and xaob > 0.0 and po4 > 0.0 and alk > 0.0 and dic > 0.0 and f_nit_hi > 0.0) else 0.0
        r_nob = (p.mu_max_NOB * ft_n_nob * f_nit_hi * f_ph_nit / ((1.0 + fa / p.K_I_FA_NOB) * (1.0 + fna / p.K_I_FNA))
                 * _monod(no2, p.K_NO2_NOB) * _monod(o2, p.K_O2_NOB)
                 * _monod(po4, p.K_PO4_nit) * xnob) if (no2 > 0.0 and o2 > 0.0 and xnob > 0.0 and po4 > 0.0 and dic > 0.0 and f_nit_hi > 0.0) else 0.0

        r_aob_dec = ft_n * p.b_AOB * xaob
        r_aob_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_aob_dec * f_ox if xaob > 0.0 else 0.0
        r_aob_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_aob_dec if xaob > 0.0 else 0.0
        r_aob_dxi = p.f_XI * r_aob_dec if xaob > 0.0 else 0.0
        r_nob_dec = ft_n_nob * p.b_NOB * xnob
        r_nob_dmin = (1.0 - p.f_XI) * (1.0 - p.f_lysis_XS) * r_nob_dec * f_ox if xnob > 0.0 else 0.0
        r_nob_dxs = (1.0 - p.f_XI) * p.f_lysis_XS * r_nob_dec if xnob > 0.0 else 0.0
        r_nob_dxi = p.f_XI * r_nob_dec if xnob > 0.0 else 0.0

        # Algues + Beer-Lambert + frein thermique propre > 35 °C
        n_tot = tan + no3
        if xalg > 0.0 and par > 0.0 and n_tot > 0.0 and dic > 0.0 and po4 > 0.0 and f_alg_hi > 0.0:
            tau = (p.k_light_bg + p.k_light_tss * tss) * depth
            par_eff = par * (-math.expm1(-tau) / tau) if tau > 1e-6 else par
            mu_alg = (p.mu_max_ALG * f_alg_hi * _monod(n_tot, p.K_N_ALG) * _monod(carb.co2_free_gC_m3, p.K_CO2_ALG)
                      * _monod(par_eff, p.K_I_ALG) * (p.Q_10_ALG ** ((tc - 20.0) / 10.0))
                      * _monod(po4, p.K_PO4_alg) * xalg)
            r_alg_nh4 = mu_alg * (tan / n_tot) if (tan > 0.0 and alk > 0.0) else 0.0
            r_alg_no3 = mu_alg * (no3 / n_tot) if no3 > 0.0 else 0.0
        else:
            r_alg_nh4 = r_alg_no3 = 0.0
        r_alg_dmin = (1.0 - p.f_lysis_XS) * p.b_ALG * xalg * f_ox if xalg > 0.0 else 0.0
        r_alg_dxs = p.f_lysis_XS * p.b_ALG * xalg if xalg > 0.0 else 0.0

        # Aération, dégazage, volatilisation NH3, dosages
        aer_mult = max(0.0, v[S.AER_MULT])
        kla_boost = 1.0 + p.kla_boost_max * max(0.0, 1.0 - o2 / p.DO_cible) if p.DO_cible > 0.0 else 1.0
        alpha_eff = p.alpha_aer * math.exp(-p.alpha_tss_k * tss)
        kla = 24.0 * p.k_La_20 * (p.theta_aer ** (tc - 20.0)) * alpha_eff * kla_boost * aer_mult

        o2_sat = o2_sat_bk(tc, sal_ppt, p.P_atm_kPa)
        r_otr = kla * max(0.0, o2_sat - o2)
        r_o2_deg = kla * max(0.0, o2 - o2_sat) if o2 > 0.0 else 0.0

        co2_sat = co2_sat_weiss(tc, sal_ppt, p.P_atm_kPa, p.co2_ppm)
        kla_co2 = p.f_CO2_O2 * kla
        r_co2_str = kla_co2 * max(0.0, carb.co2_free_gC_m3 - co2_sat) if dic > 0.0 else 0.0
        r_co2_abs = kla_co2 * max(0.0, co2_sat - carb.co2_free_gC_m3)

        n2_sat = n2_sat_he(tc, sal_ppt, p.P_atm_kPa)
        r_n2_deg = p.f_N2_O2 * kla * max(0.0, n2 - n2_sat) if n2 > 0.0 else 0.0
        r_nh3_vol = ((p.k_NH3_20 / depth) * (p.theta_NH3 ** (tc - 20.0)) * fa
                     if (tan > 0.0 and alk > 0.0) else 0.0)

        r_alk_dose = max(0.0, p.pH_cible - ph) * p.gain_alk_ph / p.tau_dose
        f_o2_c = min(1.0, max(0.0, (o2 - p.DO_min_carbone) / p.ramp_o2_carbone)) if p.DO_min_carbone > 0.0 else 1.0
        r_carb_dose = p.carbon_ratio * self._tan_load_macro * f_o2_c
        if p.carbon_source != self._src_key:
            self._src_key = p.carbon_source
            self._route_xs = 1.0 if carbon_source(p.carbon_source).route == "XS" else 0.0
        r_carb_dose_xs = r_carb_dose * self._route_xs
        r_carb_dose *= 1.0 - self._route_xs

        out = np.array([
            r_het_ss, r_het_mel, r_het_dmin, r_het_dxs, r_het_dxi, r_eps_dmin, r_hyd, r_hyd_xf, r_urea, r_denit,
            r_aob, r_nob, r_aob_dmin, r_aob_dxs, r_aob_dxi, r_nob_dmin, r_nob_dxs, r_nob_dxi,
            r_alg_nh4, r_alg_no3, r_alg_dmin, r_alg_dxs,
            r_otr, r_o2_deg, r_co2_str, r_co2_abs, r_n2_deg, r_nh3_vol, r_alk_dose, r_carb_dose,
            r_carb_dose_xs,
        ], dtype=float)
        self._cache = (self._cache + [(key, out)])[-4:]
        return out

    def rhs(self, y: np.ndarray) -> np.ndarray:
        return self.nu_T @ self.rates(y)

    def external_flux(self, rho: np.ndarray) -> np.ndarray:
        return self.nu_ext_T @ rho[self.ext_mask]
```

## `calib.py`

```python
"""Calibration rapide Hooke–Jeeves en mémoire (corrige span, greedy break, poids et I/O)."""

from __future__ import annotations

import math
from typing import Callable, Mapping

import numpy as np

from bftsim3.chemistry import alk_titree
from bftsim3.engine import RunResult
from bftsim3.states import S, tss_gMS_m3

_DEFAULT_SCALES: Mapping[str, float] = {
    "o2": 1.0, "tan": 0.5, "no2": 1.0, "no3": 20.0,
    "ph": 0.3, "w_mean_g": 20.0, "tss": 50.0, "temp": 1.0,
}

_OBS_TO_STATE: Mapping[str, S] = {
    "o2": S.O2, "tan": S.TAN, "no2": S.NO2, "no3": S.NO3,
    "alk": S.ALK, "po4": S.PO4, "temp": S.TEMP, "h2s": S.H2S,
}


def _interp_strict(ts: np.ndarray, ys: np.ndarray, t_obs: float) -> float:
    if t_obs < ts[0] - 1e-9 or t_obs > ts[-1] + 1e-9:
        raise ValueError(f"Observation t={t_obs} hors simulation [{ts[0]}, {ts[-1]}]")
    if t_obs <= ts[0]:
        return float(ys[0])
    if t_obs >= ts[-1]:
        return float(ys[-1])
    i = int(np.searchsorted(ts, t_obs))
    w = (t_obs - ts[i - 1]) / (ts[i] - ts[i - 1])
    return float((1.0 - w) * ys[i - 1] + w * ys[i])


def evaluate_observations(
    res: RunResult,
    obs_rows: list[dict[str, float]],
    conv_vss: float = 1.0 / 1.42,
    conv_ms: float = 0.873,
    xmin_on: bool = True,
    robust: bool = False,
) -> tuple[float, dict[str, float]]:
    """Calcule un coût équilibré (moyenne des MSE normalisés par observable) + RMSE."""
    if not obs_rows:
        raise ValueError("obs_rows vide")
    if res.nan_count > 0:
        return 1e12, {}

    sq_err: dict[str, list[float]] = {}
    known = set(_OBS_TO_STATE) | {"t_d", "ph", "tss", "w_mean_g"}
    for row in obs_rows:
        unknown = set(row) - known
        if unknown:
            raise ValueError(f"Colonnes d'observation inconnues : {sorted(unknown)}")
        t_obs = float(row["t_d"])
        for k, obs_v in row.items():
            if k == "t_d":
                continue
            if not math.isfinite(obs_v):
                raise ValueError(f"Observation non finie pour {k} à t={t_obs}")
            if k == "ph":
                mod_v = _interp_strict(res.t, res.ph, t_obs)
            elif k == "w_mean_g":
                if res.w_mean_ts is None:
                    raise ValueError("Observation w_mean_g sans population poisson")
                mod_v = _interp_strict(res.t, res.w_mean_ts, t_obs)
            elif k == "alk":
                # Alcalinité de terrain = titrée : on compare à ALK modèle - P total (cf. point 7)
                alk_m = _interp_strict(res.t, res.y[:, int(S.ALK)], t_obs)
                po4_m = _interp_strict(res.t, res.y[:, int(S.PO4)], t_obs)
                mod_v = alk_titree(alk_m, po4_m)
            elif k == "tss":
                st = np.array([_interp_strict(res.t, res.y[:, i], t_obs) for i in range(S.N_STATES)])
                mod_v = tss_gMS_m3(st, conv_vss, conv_ms, xmin_on)
            else:
                mod_v = _interp_strict(res.t, res.y[:, int(_OBS_TO_STATE[k])], t_obs)
            err = mod_v - obs_v
            sq_err.setdefault(k, []).append(err * err)

    _agg = (lambda v: float(np.median(v))) if robust else (lambda v: float(np.mean(v)))
    rmse = {k: math.sqrt(_agg(v)) for k, v in sq_err.items()}
    # Pondération équitable : chaque observable pèse autant indépendamment de sa fréquence
    cost = float(np.mean([_agg(v) / (_DEFAULT_SCALES.get(k, 1.0) ** 2) for k, v in sq_err.items()]))
    return cost, rmse


def hooke_jeeves_bounded(
    fun: Callable[[np.ndarray], float],
    x0: np.ndarray,
    lo: np.ndarray,
    hi: np.ndarray,
    max_eval: int = 80,
) -> tuple[np.ndarray, float, int]:
    """Recherche Hooke–Jeeves bornée : suivi global du meilleur point + saut de motif."""
    lo_a, hi_a = np.asarray(lo, dtype=float), np.asarray(hi, dtype=float)
    if np.any(hi_a <= lo_a):
        raise ValueError("Bornes invalides (hi <= lo)")
    span = hi_a - lo_a
    step = 0.10 * span
    x = np.clip(np.asarray(x0, dtype=float), lo_a, hi_a)
    best = fun(x)
    best_x, best_f = x.copy(), best
    n_eval = 1

    def _eval_track(vec: np.ndarray) -> float:
        nonlocal n_eval, best_x, best_f
        val = fun(vec)
        n_eval += 1
        if val < best_f:
            best_x, best_f = vec.copy(), val
        return val

    def _explore(base: np.ndarray, base_val: float) -> tuple[np.ndarray, float]:
        cur, cur_val = base.copy(), base_val
        for i in range(len(cur)):
            if n_eval >= max_eval:
                break
            for sign in (1.0, -1.0):
                if n_eval >= max_eval:
                    break
                cand = cur.copy()
                cand[i] = min(hi_a[i], max(lo_a[i], cur[i] + sign * step[i]))
                if cand[i] == cur[i]:
                    continue
                val = _eval_track(cand)
                if val < cur_val:
                    cur, cur_val = cand, val
                    break
        return cur, cur_val

    while n_eval < max_eval:
        x_new, f_new = _explore(x, best)
        if f_new < best:
            while n_eval < max_eval:
                pat = np.clip(2.0 * x_new - x, lo_a, hi_a)
                if np.allclose(pat, x_new):
                    x, best = x_new, f_new
                    break
                f_pat = _eval_track(pat)
                x_p2, f_p2 = _explore(pat, f_pat) if f_pat < f_new else (x_new, f_new)
                x, best = x_new, f_new
                if f_p2 < best:
                    x_new, f_new = x_p2, f_p2
                else:
                    break
        else:
            step *= 0.5
            if np.all(step <= 1e-6 * span):
                break
    return best_x, best_f, n_eval


def calibrate_v2(
    runner_from_vec: Callable[[np.ndarray], RunResult],
    obs_rows: list[dict[str, float]],
    x0: np.ndarray,
    lo: np.ndarray,
    hi: np.ndarray,
    *,
    max_eval: int = 80,
    eval_kwargs: Mapping[str, float | bool] | None = None,
) -> dict:
    """Calibre un vecteur de paramètres en mémoire sans recharger le disque.

    eval_kwargs : conv_vss / conv_ms / xmin_on / robust transmis à evaluate_observations
    (sinon les TSS observés sont comparés avec les conversions par défaut, même si le
    scénario calibré en utilise d'autres).
    """
    ek = dict(eval_kwargs or {})
    _, rmse_0 = evaluate_observations(runner_from_vec(np.asarray(x0, dtype=float)), obs_rows, **ek)

    def _cost(vec: np.ndarray) -> float:
        res = runner_from_vec(vec)
        c, _ = evaluate_observations(res, obs_rows, **ek)
        return c

    x_fit, best_cost, n_eval = hooke_jeeves_bounded(_cost, x0, lo, hi, max_eval=max_eval)
    _, rmse_fit = evaluate_observations(runner_from_vec(x_fit), obs_rows, **ek)
    return {
        "x0": np.asarray(x0, dtype=float),
        "x_fit": x_fit,
        "cost": best_cost,
        "n_eval": n_eval,
        "rmse_x0": rmse_0,
        "rmse_fit": rmse_fit,
    }



GROWTH_PARAMS: tuple[str, ...] = ("a_ED", "b_ED", "V_filt_max", "f_floc_diet_max")


def make_fish_runner(cfg, names: tuple[str, ...] = GROWTH_PARAMS) -> Callable[[np.ndarray], RunResult]:
    """Runner pour calibrate_v2 : vec -> run du scénario `cfg` avec ces champs de FishParams.

    Usage type (point 8, recalage énergie du gain + crédit de floc sur pesées) :
        runner = make_fish_runner(cfg)
        x0 = np.array([getattr(cfg.fish, n) for n in GROWTH_PARAMS])
        calibrate_v2(runner, [{"t_d": 30, "w_mean_g": 112.0}, ...], x0, lo, hi)
    Il faut au moins 4 pesées étalées sur le cycle et l'aliment réellement distribué
    (sinon a_ED et le crédit de floc se compensent et ne sont pas identifiables).
    """
    from dataclasses import replace

    from bftsim3.economics import run_from_config

    for n in names:
        if not hasattr(cfg.fish, n):
            raise ValueError(f"FishParams n'a pas de champ {n!r}")

    def _run(vec: np.ndarray) -> RunResult:
        fish = replace(cfg.fish, **{n: float(v) for n, v in zip(names, vec)})
        return run_from_config(replace(cfg, fish=fish))

    return _run
```

## `chemistry.py`

```python
"""Chimie carbonate (Newton sécurisé + warm-start + cache), équilibres acido-basiques et gaz."""

from __future__ import annotations

import math
import threading
from dataclasses import dataclass
from functools import lru_cache

MOLAR_MASS_C: float = 12.011
MOLAR_MASS_CO2: float = 44.01
MOLAR_MASS_P: float = 30.973762
MOLAR_MASS_N2: float = 28.0134
_LN10: float = math.log(10.0)
_P_STD_KPA: float = 101.325
_BORON_MOL_KG_35: float = 432.6e-6  # Lee et al. (2010)

# Dernier pH convergé pour warm-start, isolé par thread (accélère la convergence sans changer la racine unique).
_TLS = threading.local()


def _last_ph() -> float:
    return getattr(_TLS, "ph", 7.5)


@dataclass(frozen=True)
class Carbonate:
    ph: float
    co2_free_gC_m3: float
    hco3_mol_m3: float
    co3_mol_m3: float


@lru_cache(maxsize=512)
def seawater_density_kg_L(t_c: float, sal_ppt: float = 0.0) -> float:
    """Masse volumique EOS-80 (Millero & Poisson 1981), en kg/L."""
    t = float(t_c)
    s = max(0.0, float(sal_ppt))
    rho0 = (999.842594 + 6.793952e-2 * t - 9.095290e-3 * t**2
            + 1.001685e-4 * t**3 - 1.120083e-6 * t**4 + 6.536332e-9 * t**5)
    if s <= 0.0:
        return rho0 * 1e-3
    a = 8.24493e-1 - 4.0899e-3 * t + 7.6438e-5 * t**2 - 8.2467e-7 * t**3 + 5.3875e-9 * t**4
    b = -5.72466e-3 + 1.0227e-4 * t - 1.6546e-6 * t**2
    c = 4.8314e-4
    return (rho0 + a * s + b * (s ** 1.5) + c * (s * s)) * 1e-3


@lru_cache(maxsize=512)
def carbonate_k(t_c: float, sal_ppt: float = 0.0) -> tuple[float, float, float]:
    """(K1, K2, KW) en mol/L — R2 (S=0) + décalage Millero (2010, 1995)."""
    tk = float(t_c) + 273.15
    s = max(0.0, float(sal_ppt))
    pk1 = 3404.71 / tk + 0.032786 * tk - 14.8435
    pk2 = 2902.39 / tk + 0.02379 * tk - 6.4980
    pkw = 4470.99 / tk - 6.0875 + 0.01706 * tk
    if s > 0.0:
        r = math.sqrt(s)
        ln_tk = math.log(tk)
        pk1 += (13.4051 * r + 0.03185 * s - 5.218e-5 * s * s
                + (-531.095 * r - 5.7789 * s) / tk - 2.0663 * r * ln_tk)
        pk2 += (21.5724 * r + 0.1212 * s - 3.714e-4 * s * s
                + (-798.292 * r - 18.951 * s) / tk - 3.403 * r * ln_tk)
        dln = (-5.977 + 118.67 / tk + 1.0495 * ln_tk) * r - 0.01615 * s
        pkw -= dln / _LN10
    return 10.0 ** (-pk1), 10.0 ** (-pk2), 10.0 ** (-pkw)


@lru_cache(maxsize=512)
def phosphate_k(t_c: float, sal_ppt: float = 0.0) -> tuple[float, float, float]:
    """(K1P, K2P, K3P) de H3PO4 — Dickson et al. (2007)."""
    tk = float(t_c) + 273.15
    s = max(0.0, float(sal_ppt))
    r = math.sqrt(s)
    ln_tk = math.log(tk)
    k1p = math.exp(-4576.752 / tk + 115.525 - 18.453 * ln_tk
                   + (-106.736 / tk + 0.69171) * r + (-0.65643 / tk - 0.01844) * s)
    k2p = math.exp(-8814.715 / tk + 172.0883 - 27.927 * ln_tk
                   + (-160.340 / tk + 1.3566) * r + (0.37335 / tk - 0.05778) * s)
    k3p = math.exp(-3070.75 / tk - 18.141
                   + (17.27039 / tk + 2.81197) * r + (-44.99486 / tk - 0.09984) * s)
    return k1p, k2p, k3p


@lru_cache(maxsize=512)
def borate_kb(t_c: float, sal_ppt: float = 0.0) -> float:
    """K_B de H3BO3 — Dickson (1990)."""
    tk = float(t_c) + 273.15
    s = max(0.0, float(sal_ppt))
    r = math.sqrt(s)
    ln_kb = ((-8966.9 - 2890.53 * r - 77.942 * s + 1.728 * s * r - 0.0996 * s * s) / tk
             + 148.0248 + 137.1942 * r + 1.62142 * s
             + (-24.4344 - 25.085 * r - 0.2474 * s) * math.log(tk) + 0.053105 * r * tk)
    return math.exp(ln_kb)


def _solve_newton_core(
    alk_eq_m3: float,
    dic_gC_m3: float,
    t_c: float,
    sal_ppt: float,
    po4_gP_m3: float,
    borate: bool,
    ph_init: float,
) -> Carbonate:
    alk = alk_eq_m3 * 1e-3
    dic = dic_gC_m3 / (MOLAR_MASS_C * 1000.0)
    k1, k2, kw = carbonate_k(t_c, sal_ppt)

    po4_mol = po4_gP_m3 / MOLAR_MASS_P * 1e-3 if po4_gP_m3 > 0.0 else 0.0
    if po4_mol > 0.0:
        kp1, kp2, kp3 = phosphate_k(t_c, sal_ppt)
        ap, bp, cp = kp1, kp1 * kp2, kp1 * kp2 * kp3
    else:
        ap = bp = cp = 0.0

    if borate and sal_ppt > 0.0:
        rho = seawater_density_kg_L(t_c, sal_ppt)
        tb = _BORON_MOL_KG_35 * (sal_ppt / 35.0) * rho
        kb = borate_kb(t_c, sal_ppt)
    else:
        tb = kb = 0.0

    lo, hi = 0.0, 16.0
    ph = ph_init if (0.1 < ph_init < 15.9) else 7.5
    k12 = k1 * k2
    for _ in range(24):
        h = math.exp(-_LN10 * ph)
        h2 = h * h
        den = h2 + k1 * h + k12
        f = dic * (k1 * h + 2.0 * k12) / den + kw / h - h - alk
        df_dh_neg = dic * (k1 * h2 + 4.0 * k12 * h + k1 * k12) / (den * den) + kw / h2 + 1.0

        if po4_mol > 0.0:
            h3 = h2 * h
            den_p = h3 + ap * h2 + bp * h + cp
            f += po4_mol * (ap * h2 + 2.0 * bp * h + 3.0 * cp) / den_p
            df_dh_neg += po4_mol * (ap * h2 * h2 + 4.0 * bp * h3 + (9.0 * cp + ap * bp) * h2
                                    + 4.0 * ap * cp * h + bp * cp) / (den_p * den_p)
        if tb > 0.0:
            hk = h + kb
            f += tb * kb / hk
            df_dh_neg += tb * kb / (hk * hk)

        df_dph = _LN10 * h * df_dh_neg
        # Sortie en espace-pH : garantit la précision même à faible alcalinité
        if df_dph > 0.0 and abs(f) / df_dph < 1e-13:
            break
        if f < 0.0:
            lo = ph
        else:
            hi = ph

        cand = ph - f / df_dph if df_dph > 1e-30 else 0.5 * (lo + hi)
        if lo < cand < hi:
            if abs(cand - ph) < 1e-12:
                ph = cand
                break
            ph = cand
        else:
            ph = 0.5 * (lo + hi)
            if hi - lo < 1e-12:
                break

    if 0.1 < ph < 15.9:
        _TLS.ph = ph

    h = math.exp(-_LN10 * ph)
    den = 1.0 + k1 / h + k12 / (h * h)
    co2_mol_l = dic / den
    return Carbonate(
        ph=ph,
        co2_free_gC_m3=co2_mol_l * 1000.0 * MOLAR_MASS_C,
        hco3_mol_m3=dic * (k1 / h) / den * 1000.0,
        co3_mol_m3=dic * (k12 / (h * h)) / den * 1000.0,
    )


@lru_cache(maxsize=1024)
def _speciate_cached(
    alk_eq_m3: float,
    dic_gC_m3: float,
    t_c: float,
    sal_ppt: float,
    po4_gP_m3: float,
    borate: bool,
) -> Carbonate:
    return _solve_newton_core(alk_eq_m3, dic_gC_m3, t_c, sal_ppt, po4_gP_m3, borate, _last_ph())


def speciate_newton(
    alk_eq_m3: float,
    dic_gC_m3: float,
    t_c: float,
    sal_ppt: float = 0.0,
    po4_gP_m3: float = 0.0,
    borate: bool = True,
    ph_guess: float | None = None,
) -> Carbonate:
    """Spéciation par Newton–Raphson sécurisé sur pH in [0, 16] (avec cache + warm-start)."""
    alk = max(0.0, float(alk_eq_m3))
    dic = max(0.0, float(dic_gC_m3))
    tc = float(t_c)
    sal = max(0.0, float(sal_ppt))
    po4 = max(0.0, float(po4_gP_m3))
    bor = bool(borate)
    if ph_guess is None:
        return _speciate_cached(alk, dic, tc, sal, po4, bor)
    g = float(ph_guess)
    ph_init = g if math.isfinite(g) else _last_ph()
    return _solve_newton_core(alk, dic, tc, sal, po4, bor, ph_init)


def alk_titree(alk_model_eq_m3: float, po4_gP_m3: float) -> float:
    """Alcalinité titrée (TA, eq/m³ = meq/L) à partir de l'ALK du modèle.

    Le solveur compte le phosphate à partir de H3PO4 : ALK_modèle = TA + P_total (mol/m³).
    La titration de terrain (pH 4,5) prend H2PO4- comme référence, d'où TA = ALK - P.
    """
    return float(alk_model_eq_m3) - max(0.0, float(po4_gP_m3)) / MOLAR_MASS_P


def alk_modele(alk_titree_eq_m3: float, po4_gP_m3: float) -> float:
    """Inverse de alk_titree : ALK du modèle à partir d'une alcalinité titrée mesurée."""
    return float(alk_titree_eq_m3) + max(0.0, float(po4_gP_m3)) / MOLAR_MASS_P


@lru_cache(maxsize=512)
def pka_nh4(t_c: float, sal_ppt: float = 0.0) -> float:
    pka = 0.09018 + 2729.92 / (t_c + 273.15)
    s = max(0.0, sal_ppt)
    if s <= 0.0:
        return pka
    ionic = 19.9273 * s / (1000.0 - 1.005109 * s)
    return pka + (0.1552 - 0.0003142 * t_c) * ionic


@lru_cache(maxsize=512)
def pka_hno2(t_c: float, sal_ppt: float = 0.0) -> float:
    pka = 2300.0 / ((t_c + 273.15) * _LN10)
    s = max(0.0, sal_ppt)
    return pka - 0.27 * (s / 35.0) if s > 0.0 else pka


@lru_cache(maxsize=512)
def pka_h2s(t_c: float, sal_ppt: float = 0.0) -> float:
    """pKa1(H2S / HS-) — Millero et al. (1988), source unique centralisée."""
    s = max(0.0, float(sal_ppt))
    return 7.04 - 0.012 * (float(t_c) - 25.0) - 0.15 * (s / 35.0)


def _pwv_atm(tk: float) -> float:
    return math.exp(11.8571 - 3840.70 / tk - 216961.0 / (tk * tk))


@lru_cache(maxsize=512)
def o2_sat_bk(t_c: float, sal_ppt: float = 0.0, p_atm_kpa: float = 93.76) -> float:
    """Saturation O2 (g/m³) Benson & Krause (1984) sans double comptage beta_sal."""
    tk = t_c + 273.15
    ln_c0 = (-139.34411 + 1.575701e5 / tk - 6.642308e7 / tk**2
             + 1.243800e10 / tk**3 - 8.621949e11 / tk**4)
    s = max(0.0, sal_ppt)
    ln_fs = -s * (0.017674 - 10.754 / tk + 2140.7 / tk**2)
    p_wv = _pwv_atm(tk)
    p_atm = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)
    theta = 0.000975 - 1.426e-5 * t_c + 6.436e-8 * t_c**2
    f_p = ((p_atm - p_wv) / (1.0 - p_wv)) * ((1.0 - theta * p_atm) / (1.0 - theta))
    return math.exp(ln_c0 + ln_fs) * f_p


@lru_cache(maxsize=512)
def co2_sat_weiss(t_c: float, sal_ppt: float = 0.0, p_atm_kpa: float = 93.76,
                  co2_ppm: float = 425.0) -> float:
    """CO2* dissous à l'équilibre atmosphérique (g C/m³) avec correction P_wv(T)."""
    tk = t_c + 273.15
    t100 = tk / 100.0
    s = max(0.0, sal_ppt)
    ln_k0 = (-58.0931 + 90.5069 / t100 + 22.2940 * math.log(t100)
             + s * (0.027766 - 0.025888 * t100 + 0.0050578 * t100**2))
    p_wv = _pwv_atm(tk)
    p_atm = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)
    p_co2_atm = (co2_ppm * 1e-6) * (p_atm - p_wv)
    return math.exp(ln_k0) * p_co2_atm * 1000.0 * MOLAR_MASS_C


@lru_cache(maxsize=512)
def n2_sat_he(t_c: float, sal_ppt: float = 0.0, p_atm_kpa: float = 93.76) -> float:
    """Solubilité N2 (g N/m³) Hamme & Emerson (2004) avec densité eau de mer."""
    tk = t_c + 273.15
    ts = math.log((298.15 - t_c) / tk)
    s = max(0.0, sal_ppt)
    ln_c = (6.42931 + 2.92704 * ts + 4.32531 * ts**2 + 4.69149 * ts**3
            + s * (-7.44129e-3 - 8.02566e-3 * ts - 1.46775e-2 * ts**2))
    p_wv = _pwv_atm(tk)
    p = max(p_wv + 1e-6, p_atm_kpa / _P_STD_KPA)
    f_p = (p - p_wv) / (1.0 - p_wv)
    rho = seawater_density_kg_L(t_c, s)
    return math.exp(ln_c) * rho * (MOLAR_MASS_N2 / 1000.0) * f_p
```

## `dashboard_advanced.py`

```python
r"""Tableau de bord BFTSim v2 : conduite, bilans exacts, diagnostic terrain et export.

Lancement (depuis la racine du dépôt) :
    .\.venv\Scripts\streamlit.exe run bftsim3\dashboard_advanced.py

Auto-vérification hors Streamlit :
    python -m bftsim3.dashboard_advanced --selftest
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime
from dataclasses import fields, is_dataclass, replace
from pathlib import Path
from typing import Any, Sequence

# `streamlit run bftsim3/...` n'ajoute que le dossier du script au sys.path :
# la racine du dépôt doit l'être pour importer le paquet bftsim3.
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import numpy as np
import pandas as pd
import streamlit as st
import yaml

from bftsim3.advisor import FarmCheckInput, audit_farm_observations
from bftsim3.biology import CARBON_SOURCES
from bftsim3.chemistry import MOLAR_MASS_P, co2_sat_weiss, o2_sat_bk, pka_h2s, pka_nh4, speciate_newton
from bftsim3.economics import compute_economics, run_from_config
from bftsim3.scenario import ScenarioConfig, load_scenario_v2
from bftsim3.states import PARTICULATE_COD, S, tss_gMS_m3

# Nom attendu du YAML de base ; l'ancien nom « (2) » reste reconnu (voir _find_default_yaml).
_DEFAULT_YAML_NAMES = ("scenario_bftsim.yaml", "scenario_bftsim (2).yaml")
# Tolérance du solveur -> (rtol, atol, secondes de calcul par jour simulé, mesurées sur 2 cœurs).
PRECISIONS: dict[str, tuple[float, float, float]] = {
    "Rapide": (1e-3, 1e-6, 0.07),
    "Standard": (1e-4, 1e-7, 0.15),
    "Référence": (1e-5, 1e-8, 0.40),
}


# --------------------------------------------------------------------------- scénarios enregistrés
SCENARIO_DIR = _ROOT / "scenarios"
SCENARIO_SCHEMA = "bftsim3-dashboard/1"
DRAIN_MODES = ["Total MS (g MS/m²)", "Organique seul (g COD/m²)"]


def _resolve_yaml(path: str) -> Path | None:
    """Fichier YAML existant : chemin tel quel, puis relatif à la racine du projet, puis à scenarios/."""
    if not str(path).strip():
        return None
    p = Path(path)
    for cand in ((p,) if p.is_absolute() else (p, _ROOT / p, SCENARIO_DIR / p)):
        if cand.is_file():
            return cand.resolve()
    return None


def _find_default_yaml() -> str:
    """Premier YAML de base trouvé (scenarios/, racine, dossier courant) ; sinon le nom attendu."""
    for name in _DEFAULT_YAML_NAMES:
        for base in (SCENARIO_DIR, _ROOT, Path.cwd()):
            if (base / name).is_file():
                return str((base / name).resolve())
    return _DEFAULT_YAML_NAMES[0]


def _yaml_signature(path: str) -> str:
    """Empreinte du contenu du YAML : le cache disque se renouvelle quand le fichier change."""
    p = _resolve_yaml(path)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p is not None else ""


DEFAULT_YAML = _find_default_yaml()


def _slug(name: str) -> str:
    """Nom de fichier sûr : lettres (accents compris), chiffres, espace, - et _."""
    clean = "".join(c if (c.isalnum() or c in " -_") else "_" for c in name.strip())
    clean = " ".join(clean.split())[:80].strip(" ._")
    if not clean:
        raise ValueError("Nom de scénario vide")
    return clean


def list_scenarios(folder: Path = SCENARIO_DIR) -> list[str]:
    """Noms des scénarios enregistrés (fichiers YAML au format du tableau de bord)."""
    if not folder.is_dir():
        return []
    names = []
    for f in sorted(folder.glob("*.yaml"), key=lambda x: x.stem.lower()):
        try:
            raw = yaml.safe_load(f.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            continue
        if isinstance(raw, dict) and raw.get("schema") == SCENARIO_SCHEMA:
            names.append(f.stem)
    return names


def save_scenario(name: str, params: dict[str, Any], folder: Path = SCENARIO_DIR) -> Path:
    """Écrit tous les réglages du tableau de bord ; renvoie le chemin du fichier."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{_slug(name)}.yaml"
    body = {"schema": SCENARIO_SCHEMA, "name": name.strip(),
            "saved_at": datetime.now().isoformat(timespec="seconds"),
            "params": _plain(params)}
    path.write_text(yaml.safe_dump(body, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return path


def load_scenario(name: str, folder: Path = SCENARIO_DIR) -> dict[str, Any]:
    """Relit un scénario enregistré et rétablit les types attendus par le moteur."""
    raw = yaml.safe_load((folder / f"{_slug(name)}.yaml").read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or raw.get("schema") != SCENARIO_SCHEMA:
        raise ValueError(f"{name} : ce n'est pas un scénario du tableau de bord")
    params = dict(raw["params"])
    for key in ("top", "sections", "engine_opts", "eco_opts"):
        params[key] = dict(params.get(key) or {})
    params["sections"] = {k: dict(v or {}) for k, v in params["sections"].items()}
    params["top"]["outages"] = tuple(tuple(float(x) for x in o)
                                     for o in params["top"].get("outages") or ())
    params["yaml"] = str(params.get("yaml") or "")
    return params


# --------------------------------------------------------------------------- config
def _base_config(path: str) -> ScenarioConfig:
    p = _resolve_yaml(path)
    if p is not None:
        return load_scenario_v2(p, force_smart_pilot=True)
    cfg = ScenarioConfig()
    if str(path).strip():
        cfg.warnings.append(
            f"Scénario YAML « {path} » introuvable (dossier courant, racine du projet, "
            f"{SCENARIO_DIR.name}/) : valeurs par défaut du moteur utilisées."
        )
    return cfg


def _apply(cfg: ScenarioConfig, params: dict[str, Any]) -> ScenarioConfig:
    """Applique {top: {...}, sections: {nom: {...}}} sans code par champ."""
    top = dict(params.get("top") or {})
    for sec, vals in (params.get("sections") or {}).items():
        top[sec] = replace(getattr(cfg, sec), **vals)
    return replace(cfg, **top)


def _plain(o: Any) -> Any:
    if is_dataclass(o):
        return {f.name: _plain(getattr(o, f.name)) for f in fields(o)}
    if isinstance(o, dict):
        return {str(k): _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o


def _clamp(val: float, lo: float, hi: float) -> float:
    return float(min(hi, max(lo, float(val))))


# --------------------------------------------------------------------------- moteur
def _simulate(params: dict[str, Any], yaml_path: str,
              yaml_sig: str = "") -> tuple[dict[str, Any], dict[str, Any]]:
    """Run complet, séries dérivées et tableau d'affichage. Sans appel Streamlit.

    yaml_sig ne sert qu'à la clé du cache (contenu du YAML, voir _yaml_signature).
    """
    cfg = _apply(_base_config(yaml_path), params)
    engine_opts = dict(params.get("engine_opts") or {})
    eco_opts = dict(params.get("eco_opts") or {})
    res = run_from_config(cfg, **engine_opts)
    eco = compute_economics(res, cfg, **eco_opts)
    bio = cfg.bio

    t = np.asarray(res.t, dtype=float)
    y = np.asarray(res.y, dtype=float)
    states = {S(i).name: y[:, i].copy() for i in range(S.N_STATES)}
    tss = np.array([tss_gMS_m3(row, bio.conv_COD_VSS, bio.conv_COD_MS, bio.xmin_on)
                    for row in y], dtype=float)
    sal = y[:, int(S.SAL)] * 1e-3
    temp = y[:, int(S.TEMP)]
    pka = np.array([pka_nh4(tc, s) for tc, s in zip(temp, sal)])
    uia = states["TAN"] / (1.0 + 10.0 ** (pka - res.ph))
    pka_s = np.array([pka_h2s(tc, s) for tc, s in zip(temp, sal)])
    h2s_free = states["H2S"] / (1.0 + 10.0 ** (res.ph - pka_s))
    o2sat = np.array([o2_sat_bk(tc, s, bio.P_atm_kPa) for tc, s in zip(temp, sal)])
    co2sat = np.array([co2_sat_weiss(tc, s, bio.P_atm_kPa, bio.co2_ppm)
                       for tc, s in zip(temp, sal)])
    co2free = np.array([
        speciate_newton(a, d, tc, s, po4_gP_m3=p, borate=True).co2_free_gC_m3
        for a, d, tc, s, p in zip(states["ALK"], states["DIC"], temp, sal, states["PO4"])
    ])
    tn = states["TAN"] + states["NO2"] + states["NO3"] + states["N2"] + states["UREA"]
    conv_org = bio.conv_COD_VSS if bio.xmin_on else bio.conv_COD_MS
    xsed_ms_m2 = (conv_org * states["XSED"] + states["XSED_MIN"]) * y[:, int(S.DEPTH)]

    w = np.asarray(res.w_mean_ts, dtype=float) if res.w_mean_ts is not None else None
    n = np.asarray(res.n_ts, dtype=float) if res.n_ts is not None else None
    feed_cum = np.asarray(res.feed_ts, dtype=float) / 1000.0 if res.feed_ts is not None else None
    biomass = fcr = feed_rate = density = survival = None
    if w is not None and n is not None and feed_cum is not None:
        biomass = n * w / 1000.0
        gain = biomass - biomass[0]
        fcr = np.full_like(gain, np.nan)
        np.divide(feed_cum, gain, out=fcr, where=gain > 1e-6)
        dt = np.diff(t, prepend=t[0] - (t[1] - t[0] if len(t) > 1 else 1.0))
        feed_rate = np.diff(feed_cum, prepend=feed_cum[0]) / np.maximum(dt, 1e-9)
        density = biomass / max(1e-9, cfg.volume_m3)
        survival = 100.0 * n / max(1e-9, n[0])

    frame = pd.DataFrame({
        "t": t, "ph": np.asarray(res.ph, dtype=float),
        "temp": temp, "o2": states["O2"], "o2sat": o2sat,
        "tan": states["TAN"], "no2": states["NO2"],
        "no3": states["NO3"], "nh3": uia, "tn": tn,
        "alk": states["ALK"], "dic": states["DIC"],
        # Alcalinité titrée (comparable au terrain) : ALK modèle - P total
        "alk_titree": states["ALK"] - states["PO4"] / MOLAR_MASS_P,
        "alk_caco3": 50.04 * (states["ALK"] - states["PO4"] / MOLAR_MASS_P),
        "co2": co2free, "co2sat": co2sat, "po4": states["PO4"],
        "sal": sal, "cl": states["CL"], "tss": tss,
        "h2s_free": h2s_free, "xsed_ms_m2": xsed_ms_m2,
    })
    frame["o2pct"] = 100.0 * frame["o2"] / np.maximum(1e-9, o2sat)
    for key in ("XH", "XS", "XALG", "XEPS", "XI"):
        frame[key.lower()] = states[key]
    frame["xmin"] = states["XMIN"]
    frame["h2s"] = states["H2S"]
    frame["so4"] = states["SO4"]
    frame["xsed"] = states["XSED"]
    frame["xsedmin"] = states["XSED_MIN"]
    prob = (np.asarray(res.probiotic_ts, dtype=float)
            if getattr(res, "probiotic_ts", None) is not None else np.full(len(t), np.nan))
    frame["probiotic"] = prob
    for key, arr in (("w", w), ("biomass", biomass), ("n", n), ("density", density),
                     ("feed", feed_cum), ("fcr", fcr), ("feed_rate", feed_rate),
                     ("surv", survival)):
        if arr is not None:
            frame[key] = arr

    data = {
        "t": t, "frame": frame, "ph": frame["ph"], "w": w, "n": n,
        "biomass": biomass, "feed_kg": feed_cum, "fcr": fcr, "feed_rate": feed_rate,
        "density": density, "tss": tss, "uia": uia, "h2s_free": h2s_free,
        "xsed_ms_m2": xsed_ms_m2, "o2sat": o2sat, "co2sat": co2sat,
        "co2free": co2free, "tn": tn, "states": states,
        "stats": dict(res.fish_stats), "eco": eco, "inputs": dict(res.inputs_used),
        "diag": None if res.diagnostic is None else {
            "dominant": res.diagnostic.dominant_limit,
            "shares": dict(res.diagnostic.limit_shares_pct),
            "min_o2": res.diagnostic.min_o2_mg_L,
            "max_uia": res.diagnostic.max_uia_mgN_L,
            "max_no2": res.diagnostic.max_no2_mgN_L,
            "max_h2s": res.diagnostic.max_h2s_mgS_L,
            "max_h2s_free": res.diagnostic.max_h2s_free_mgS_L,
            "recs": list(res.diagnostic.recommendations),
        },
        "drift": dict(res.drift_max), "closure": dict(res.closure_residual),
        "clipped_fish_flux": dict(res.clipped_fish_flux),
        "solver": dict(res.solver_stats),
        "gas": {} if res.gas_flux is None else {k: np.asarray(v, dtype=float)
                                                for k, v in res.gas_flux.items()},
        "actions": [dict(a) for a in res.action_log],
        "probiotic": prob,
        "outages": [tuple(map(float, o)) for o in cfg.outages],
        "meta": {"elapsed_s": float(res.elapsed_s), "purges": int(res.n_purges),
                 "exchanges": int(res.n_exchanges), "drains": int(res.n_drains),
                 "nan": int(res.nan_count), "n_ts": int(len(t)),
                 "duration_d": float(cfg.duration_d)},
        "warnings": list(cfg.warnings),
    }
    return data, _plain(cfg)


_cached_simulate = st.cache_data(
    show_spinner="Simulation en cours…", max_entries=4, persist="disk"
)(_simulate)


def _bilans(d: dict[str, Any], cfgp: dict[str, Any]) -> dict[str, float | None]:
    """Bilans matière et intrants exacts du cycle (kg, kWh)."""
    s, ins = d["stats"], d["inputs"]
    vol = float(cfgp.get("volume_m3") or 0.0)
    gain = None
    if d["biomass"] is not None and len(d["biomass"]):
        gain = float(d["biomass"][-1] - d["biomass"][0])
    bio = cfgp.get("bio") or {}
    conv = (bio.get("conv_COD_VSS", 1.0 / 1.42) if bio.get("xmin_on", True)
            else bio.get("conv_COD_MS", 0.873))
    st_ = d["states"]

    def org(i: int) -> float:
        return conv * sum(float(st_[s.name][i]) for s in PARTICULATE_COD)

    floc_net = (org(-1) - org(0)) * vol / 1000.0
    purged = float(ins.get("purged_ms_kg", 0.0))
    drained = float(ins.get("drained_ms_kg", 0.0))
    grazed = s.get("grazed_ms_kg")
    de_p, de_f = s.get("de_pellet_mj"), s.get("de_floc_mj")
    share = None
    if de_p is not None and de_f is not None and (de_p + de_f) > 1e-9:
        share = de_f / (de_p + de_f)
    return {
        "Aliment distribué (kg)": s.get("feed_nominal_kg"),
        "Aliment ingéré (kg)": s.get("feed_kg"),
        "Floc produit (kg MS, approx.)": (None if grazed is None
                                          else grazed + floc_net + purged),
        "Floc ingéré (kg MS)": grazed,
        "Floc purgé (kg MS)": purged,
        "Boues curées (kg MS)": drained,
        "Variation du stock de floc (kg MS)": floc_net,
        "Croissance attribuée au floc (kg)": (None if gain is None or share is None
                                             else gain * share),
        "Part du floc dans l'énergie digestible (%)": (None if share is None
                                                       else 100.0 * share),
        "Source carbonée — produit (kg)": ins.get("carbon_product_g", 0.0) / 1000.0,
        "Source carbonée — COD (kg)": ins.get("smel_g", 0.0) / 1000.0,
        "Sel NaCl ajouté (kg)": ins.get("salt_added_kg", 0.0),
        "Énergie d'aération (kWh)": ins.get("kwh_aer"),
    }


# --------------------------------------------------------------------------- rendu
def _fmt(v: Any, unit: str = "", digits: int = 1) -> str:
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return "—"
    if not np.isfinite(fv):
        return "—"
    return f"{fv:,.{digits}f}{unit}".replace(",", " ")


def _line(df: pd.DataFrame, series: Sequence[tuple[str, str]], *, ylabel: str,
          ylabel2: str = "", axis2: Sequence[str] = (), area: bool = False,
          stack: bool = False, log: bool = False, thresholds: Sequence[tuple[float, str]] = (),
          bands: Sequence[tuple[float, float, str]] = (),
          windows: Sequence[tuple[float, float, str]] = (), zoom: bool = True,
          fmt: str = "%,.2f") -> dict[str, Any]:
    traces: list[dict[str, Any]] = []
    for label, col in series:
        trace: dict[str, Any] = {
            "name": label, "type": "line", "showSymbol": False, "connectNulls": True,
            "encode": {"x": "t", "y": col},
            "lineStyle": {"width": 2.0 if len(series) == 1 else 1.5},
        }
        if area or stack:
            trace["areaStyle"] = {"opacity": 0.5 if stack else 0.15}
        if stack:
            trace["stack"] = "total"
        if label in axis2:
            trace["yAxisIndex"] = 1
        traces.append(trace)

    if thresholds:
        traces[0]["markLine"] = {
            "symbol": "none", "silent": True,
            "lineStyle": {"type": "dashed", "width": 1, "color": "#DC2626"},
            "data": [{"yAxis": value,
                      "label": {"formatter": text, "position": "insideEndTop", "fontSize": 11}}
                     for value, text in thresholds],
        }
    areas = [[{"yAxis": y0, "itemStyle": {"color": "rgba(21,128,61,0.10)"},
               "label": {"formatter": text, "position": "insideTopLeft", "fontSize": 11}},
              {"yAxis": y1}] for y0, y1, text in bands]
    areas += [[{"xAxis": x0, "itemStyle": {"color": "rgba(100,116,139,0.18)"},
                "label": {"formatter": text, "position": "insideTop", "fontSize": 11}},
               {"xAxis": x1}] for x0, x1, text in windows]
    if areas:
        traces[0]["markArea"] = {"silent": True, "data": areas}

    yaxis: list[dict[str, Any]] = [{"type": "log" if log else "value", "name": ylabel,
                                    "nameLocation": "end", "nameGap": 10, "scale": True}]
    if axis2:
        yaxis.append({"type": "value", "name": ylabel2, "nameLocation": "end",
                      "nameGap": 10, "scale": True, "splitLine": {"show": False}})
    spec: dict[str, Any] = {
        "animation": False,
        "dataset": {"source": df},
        "tooltip": {"trigger": "axis", "valueFormatter": fmt,
                    "axisPointer": {"type": "line"}},
        "legend": {"top": 0, "type": "scroll", "itemWidth": 14, "itemHeight": 8},
        "grid": {"left": 12, "right": 18, "top": 36,
                 "bottom": 52 if zoom else 28, "containLabel": True},
        "xAxis": {"type": "value", "name": "jours", "nameLocation": "end", "min": 0},
        "yAxis": yaxis if axis2 else yaxis[0],
        "series": traces,
    }
    if zoom:
        spec["dataZoom"] = [{"type": "inside"},
                            {"type": "slider", "height": 16, "bottom": 6,
                             "borderColor": "transparent"}]
    return spec


def _bars(df: pd.DataFrame, cat: str, val: str, *, horizontal: bool = False,
          log: bool = False, fmt: str = "%,.2f") -> dict[str, Any]:
    category = {"type": "category", "data": df[cat].tolist(), "inverse": True,
                "axisLabel": {"width": 130, "overflow": "truncate"}}
    value = {"type": "log" if log else "value", "scale": not log}
    axis = {"xAxis": value, "yAxis": category} if horizontal else \
           {"xAxis": {**category, "inverse": False}, "yAxis": value}
    return {
        "animation": False,
        "dataset": {"source": df},
        "tooltip": {"trigger": "axis", "valueFormatter": fmt},
        "grid": {"left": 12, "right": 24, "top": 16, "bottom": 8, "containLabel": True},
        "series": [{"type": "bar", "encode": {"x": val, "y": cat} if horizontal
                    else {"x": cat, "y": val},
                    "label": {"show": True, "formatter": fmt, "fontSize": 11,
                              "position": "right" if horizontal else "top"}}],
        **axis,
    }


def _panel(title: str, caption: str | None = None):
    box = st.container(border=True)
    with box:
        st.markdown(f"**{title}**")
        if caption:
            st.caption(caption)
    return box


def _chart(df: pd.DataFrame, series: Sequence[tuple[str, str]], title: str, *,
           caption: str | None = None, height: int = 300, alt: str | None = None,
           **kwargs: Any) -> None:
    with _panel(title, caption):
        st.echarts_chart(_line(df, series, **kwargs), height=height,
                         alt=alt or title)


def _bar_chart(df: pd.DataFrame, cat: str, val: str, title: str, *,
               caption: str | None = None, height: int = 300,
               alt: str | None = None, **kwargs: Any) -> None:
    with _panel(title, caption):
        st.echarts_chart(_bars(df, cat, val, **kwargs), height=height,
                         alt=alt or title)


def _spark(arr: Any, points: int = 90) -> Any:
    a = np.asarray(arr, dtype=float)
    a = a[np.isfinite(a)]
    if a.size == 0:
        return None
    if a.size <= points:
        return a
    return a[:: max(1, a.size // points)]


def _metric(label: str, value: str, *, help: str | None = None, spark: Any = None) -> None:
    st.metric(label, value, help=help, border=True,
              chart_data=spark, chart_type="line")


# --------------------------------------------------------------------------- contrôles
DEFAULT_SCENARIO = "Défaut"


def _is_default_name(name: str) -> bool:
    try:
        return _slug(name).casefold() in {"défaut", "defaut", "default"}
    except ValueError:
        return False


def _widget_defaults(base: ScenarioConfig, saved: dict[str, Any] | None) -> dict[str, Any]:
    """Valeurs initiales de chaque curseur (mêmes types que ce que renvoient les widgets)."""
    eng = (saved or {}).get("engine_opts") or {}
    eco_o = (saved or {}).get("eco_opts") or {}
    dur_choices = [10, 30, 60, 90, 120, 150, 180]
    src_list = list(CARBON_SOURCES)
    drain_cod_only = (base.sludge_target_gCOD_m2 is not None
                      and base.sludge_target_ms_gMS_m2 is None)
    return {
        "duration": min(dur_choices, key=lambda x: abs(x - base.duration_d)),
        "n_fish": _clamp(base.n_fish, 100.0, 20000.0),
        "w0": _clamp(base.w0_g, 1.0, 200.0),
        "volume": _clamp(base.volume_m3, 1.0, 2000.0),
        "depth": _clamp(base.depth_m, 0.3, 4.0),
        "t_c": _clamp(base.t_c, 23.0, 32.0),
        "temp_amp": _clamp(eng.get("temp_amp_c") or 0.0, 0.0, 6.0),
        "ration": round(_clamp(base.pilot.feed_frac_base if base.pilot.enabled
                               else base.fish.feed_frac, 0.60, 1.00), 2),
        "do": _clamp(base.pilot.target_do, 3.0, 7.0),
        "purge_on": base.purge_tss_cible is not None,
        "tss": int(_clamp(base.purge_tss_cible or base.pilot.tss_cible, 300.0, 650.0) // 10 * 10),
        "c_conc": _clamp(base.purge_c_conc, 1.0, 20.0),
        "interval": _clamp(base.purge_interval_d, 1.0, 7.0),
        "carbon": base.bio.carbon_source if base.bio.carbon_source in src_list else src_list[0],
        "ratio_cn": _clamp(base.bio.carbon_ratio, 8.0, 25.0),
        "kla": _clamp(base.bio.k_La_20, 1.0, 15.0),
        "alpha": _clamp(base.bio.alpha_aer, 0.3, 1.0),
        "alpha_tss": _clamp(base.bio.alpha_tss_k, 0.0, 5e-4),
        "cp_scale": _clamp(base.fish.cp_scale, 0.85, 1.15),
        "floc_cap": int(round(100.0 * _clamp(base.fish.f_floc_diet_max, 0.0, 1.0) / 5.0) * 5),
        "ration_ft": bool(base.fish.ration_ft_on),
        "ne_on": bool(base.fish.ne_on),
        "f_price": float(base.eco.fish_per_kg),
        "fee_price": float(base.eco.feed_per_kg),
        "kwh_price": float(base.eco.kwh),
        "water_price": float(base.eco.water_per_m3),
        "fing_price": _clamp(eco_o.get("fingerling_price") or 0.0, 0.0, 2.0),
        "fixed_day": _clamp(eco_o.get("fixed_cost_per_d") or 0.0, 0.0, 200.0),
        "exch_on": base.exchange_no3_cible is not None,
        "exch_no3": int(_clamp(base.exchange_no3_cible or 150, 50, 250)),
        "exch_int": _clamp(base.exchange_interval_d, 1.0, 14.0),
        "salt_on": eng.get("salt_no2_cible_ratio") is not None,
        "salt_ratio": _clamp(eng.get("salt_no2_cible_ratio") or 8.0, 4.0, 12.0),
        "po4_on": eng.get("po4_min_cible") is not None,
        "po4_min": _clamp(eng.get("po4_min_cible") or 0.05, 0.02, 0.20),
        "drain_on": (base.sludge_target_gCOD_m2 is not None
                     or base.sludge_target_ms_gMS_m2 is not None),
        "drain_mode": DRAIN_MODES[1] if drain_cod_only else DRAIN_MODES[0],
        "drain_load_ms": None if drain_cod_only
        else int(_clamp(base.sludge_target_ms_gMS_m2 or 200, 50, 400)),
        "drain_load_cod": int(_clamp(base.sludge_target_gCOD_m2 or 60, 20, 150))
        if drain_cod_only else None,
        "drain_load_ms_def": int(_clamp(base.sludge_target_ms_gMS_m2 or 200, 50, 400)),
        "drain_load_cod_def": int(_clamp(base.sludge_target_gCOD_m2 or 60, 20, 150)),
        "drain_int": _clamp(base.sludge_interval_d, 1.0, 14.0),
        "outages": pd.DataFrame(list(base.outages),
                                columns=["debut_j", "fin_j", "aer_mult"], dtype=float),
        "probiotic": base.bio.probiotic_interval_d > 0.0,
        "prob_prot": int(round(100.0 * base.fish.probiotic_uia_protection)),
        "precision": next((k for k, v in PRECISIONS.items()
                           if v[0] == eng.get("solver_rtol")), "Standard"),
        "dt_max": int(base.dt_max_min) if base.dt_max_min in (5, 15, 30) else 15,
        "record": int(base.record_min) if base.record_min in (30, 60, 120) else 60,
        "pilot_on": bool(base.pilot.enabled),
        "ff_min": _clamp(base.pilot.feed_frac_min, 0.40, 0.80),
        "hypoxia": _clamp(base.pilot.o2_hypoxia, 1.5, 5.0),
        "uia_alert": _clamp(base.pilot.uia_alert, 0.02, 0.30),
        "fcr_max": _clamp(base.pilot.fcr_target_max, 1.10, 1.60),
    }


def _build_params(v: dict[str, Any], yaml_path: str, base: ScenarioConfig) -> dict[str, Any]:
    """Traduit les valeurs des curseurs en paramètres de simulation (format enregistré)."""
    drain_ms = v["drain_load_ms"] if v["drain_mode"] == DRAIN_MODES[0] else None
    drain_cod = v["drain_load_cod"] if v["drain_mode"] == DRAIN_MODES[1] else None
    return {
        "yaml": yaml_path,
        "top": {
            "duration_d": float(v["duration"]), "n_fish": float(v["n_fish"]),
            "w0_g": float(v["w0"]), "volume_m3": float(v["volume"]),
            "depth_m": float(v["depth"]), "t_c": float(v["t_c"]),
            "purge_tss_cible": float(v["tss"]) if v["purge_on"] else None,
            "purge_c_conc": float(v["c_conc"]), "purge_interval_d": float(v["interval"]),
            "exchange_no3_cible": float(v["exch_no3"]) if v["exch_on"] else None,
            "exchange_interval_d": float(v["exch_int"]),
            "sludge_target_gCOD_m2": float(drain_cod) if (v["drain_on"] and drain_cod is not None) else None,
            "sludge_target_ms_gMS_m2": float(drain_ms) if (v["drain_on"] and drain_ms is not None) else None,
            "sludge_interval_d": float(v["drain_int"]),
            "dt_max_min": float(v["dt_max"]),
            "record_min": float(max(v["record"], v["dt_max"])),
            "outages": tuple(
                (max(0.0, float(r.debut_j)), float(r.fin_j),
                 _clamp(float(r.aer_mult), 0.0, 1.0))
                for r in v["outages"].copy()
                .assign(aer_mult=lambda df: df["aer_mult"].fillna(0.0))
                .dropna(subset=["debut_j", "fin_j"]).itertuples()
                if float(r.fin_j) > max(0.0, float(r.debut_j))
            ),
        },
        "sections": {
            "bio": {"DO_cible": float(v["do"]), "k_La_20": float(v["kla"]),
                    "alpha_aer": float(v["alpha"]), "alpha_tss_k": float(v["alpha_tss"]),
                    "carbon_source": v["carbon"], "carbon_ratio": float(v["ratio_cn"]),
                    "probiotic_interval_d": 15.0 if v["probiotic"] else 0.0,
                    "probiotic_cfu_ml": float(base.bio.probiotic_cfu_ml
                                              if v["probiotic"] else base.bio.probiotic_ref_cfu)},
            "fish": {"feed_frac": float(v["ration"]), "cp_scale": float(v["cp_scale"]),
                     # Garder ed_inc_const du YAML s'il est renseigne ; 6,0 seulement
                     # pour le mode NE sans valeur explicite (limite : NE + formule
                     # allometrique ed_inc_const=0 reste impossible depuis l'interface).
                     "ne_on": bool(v["ne_on"]),
                     "ed_inc_const": ((float(base.fish.ed_inc_const)
                                       if base.fish.ed_inc_const > 0.0
                                       else 6.0) if v["ne_on"] else 0.0),
                     "ration_ft_on": bool(v["ration_ft"]),
                     "f_floc_diet_max": float(v["floc_cap"]) / 100.0,
                     # Sans probiotique, le niveau reste au fond (efficacité 0) : sans effet.
                     "probiotic_uia_protection": float(v["prob_prot"]) / 100.0},
            "pilot": {"enabled": bool(v["pilot_on"]), "target_do": float(v["do"]),
                      "tss_cible": float(v["tss"]), "feed_frac_base": float(v["ration"]),
                      "feed_frac_min": float(v["ff_min"]), "o2_hypoxia": float(v["hypoxia"]),
                      "uia_alert": float(v["uia_alert"]), "fcr_target_max": float(v["fcr_max"])},
            "eco": {"fish_per_kg": float(v["f_price"]), "feed_per_kg": float(v["fee_price"]),
                    "kwh": float(v["kwh_price"]), "water_per_m3": float(v["water_price"])},
        },
        "engine_opts": {
            "solver_rtol": PRECISIONS[v["precision"]][0],
            "solver_atol": PRECISIONS[v["precision"]][1],
            "temp_amp_c": float(v["temp_amp"]),
            "salt_no2_cible_ratio": float(v["salt_ratio"]) if v["salt_on"] else None,
            "po4_min_cible": float(v["po4_min"]) if v["po4_on"] else None,
        },
        "eco_opts": {
            "fingerling_price": float(v["fing_price"]),
            "fixed_cost_per_d": float(v["fixed_day"]),
        },
    }


def _sidebar() -> dict[str, Any] | None:
    with st.sidebar:
        st.header("Scénario", icon=":material/tune:")
        toast = st.session_state.pop("_toast", None)
        if toast:
            st.toast(toast, icon=":material/save:")
        if "_pending_choice" in st.session_state:
            st.session_state["scen_choice"] = st.session_state.pop("_pending_choice")
        saved_names = [n for n in list_scenarios() if not _is_default_name(n)]
        choice = st.selectbox("Scénario", [DEFAULT_SCENARIO] + saved_names, key="scen_choice",
                              help="« Défaut » = valeurs du moteur, toujours disponible et "
                                   f"jamais modifié. Les autres sont dans {SCENARIO_DIR}.")
        saved: dict[str, Any] | None = None
        if choice != DEFAULT_SCENARIO:
            try:
                saved = load_scenario(choice)
            except Exception as exc:  # fichier modifié à la main, YAML cassé...
                st.error(f"Impossible de lire « {choice} » : {exc}", icon=":material/error:")
        if saved is not None:
            yaml_path = saved["yaml"]
        else:
            with st.expander("YAML de base (avancé)", icon=":material/description:"):
                yaml_path = st.text_input("Fichier (vide = valeurs du moteur)", DEFAULT_YAML,
                                          key="yaml_default")
        if yaml_path.strip() and _resolve_yaml(yaml_path) is None:
            st.caption(f"`{yaml_path}` introuvable : valeurs par défaut du moteur.")
        base = _base_config(yaml_path)
        if saved is not None:
            try:
                base = _apply(base, saved)
            except Exception as exc:
                st.error(f"Réglages incompatibles dans « {choice} » : {exc}",
                         icon=":material/error:")
        dv = _widget_defaults(base, saved)
        reference = _build_params(dv, yaml_path, base)

        last = st.session_state.get("params_origin")
        if last and last["choice"] == choice and last["modified"]:
            st.info(f"Réglages modifiés par rapport à « {choice} », **non enregistrés**. "
                    "Donne-leur un nom en bas puis « Enregistrer et lancer ».",
                    icon=":material/edit_note:")

        v: dict[str, Any] = {}
        with st.form(f"scenario::{choice}", border=False):
            v["duration"] = st.select_slider("Durée (jours)", [10, 30, 60, 90, 120, 150, 180],
                                             dv["duration"])

            with st.expander("Conduite", expanded=True, icon=":material/water:"):
                c1, c2 = st.columns(2)
                v["n_fish"] = c1.number_input("Poissons", 100.0, 20000.0, dv["n_fish"], 100.0)
                v["w0"] = c2.number_input("Poids initial (g)", 1.0, 200.0, dv["w0"], 1.0)
                v["volume"] = c1.number_input("Volume (m³)", 1.0, 2000.0, dv["volume"], 1.0)
                v["depth"] = c2.number_input("Profondeur (m)", 0.3, 4.0, dv["depth"], 0.1)
                v["t_c"] = st.slider("Température (°C)", 23.0, 32.0, dv["t_c"], 0.5)
                v["temp_amp"] = st.slider("Amplitude thermique diurne (°C)", 0.0, 6.0,
                                          dv["temp_amp"], 0.5,
                                          help="0 = température fixe ; >0 = cycle jour/nuit en serre ou extérieur.")
                v["ration"] = st.slider("Ration nominale (pilote)", 0.60, 1.00, dv["ration"], 0.01,
                                        help="Écrit fish.feed_frac ET pilot.feed_frac_base.")
                v["do"] = st.slider("Consigne O₂ (mg/L)", 3.0, 7.0, dv["do"], 0.25)
                v["purge_on"] = st.checkbox("Purge active", dv["purge_on"])
                v["tss"] = st.slider("TSS cible de purge (g MS/m³)", 300, 650, dv["tss"], 10,
                                     help="450 ≈ 45 mL/L au cône Imhoff.")
                v["c_conc"] = st.slider("Concentration du floc purgé (×)", 1.0, 20.0, dv["c_conc"], 0.5)
                v["interval"] = st.slider("Intervalle de purge (j)", 1.0, 7.0, dv["interval"], 1.0)
                src_list = list(CARBON_SOURCES)
                v["carbon"] = st.selectbox("Source de carbone", src_list,
                                           index=src_list.index(dv["carbon"]),
                                           format_func=lambda k: CARBON_SOURCES[k].label)
                v["ratio_cn"] = st.slider("Ratio C:N du dosage (g COD/g N)", 8.0, 25.0,
                                          dv["ratio_cn"], 0.1)

            with st.expander("Système, aliment, économie", icon=":material/eco:"):
                v["kla"] = st.slider("k_La à 20 °C (1/h)", 1.0, 15.0, dv["kla"], 0.5)
                v["alpha"] = st.slider("α eau chargée / eau propre", 0.3, 1.0, dv["alpha"], 0.01)
                v["alpha_tss"] = st.number_input("α — atténuation par TSS (m³/g MS)",
                                                 0.0, 5e-4, dv["alpha_tss"], 1e-5, format="%.5f")
                v["cp_scale"] = st.slider("Échelle protéines aliment (table FAO)",
                                          0.85, 1.15, dv["cp_scale"], 0.01)
                v["floc_cap"] = st.slider(
                    "Plafond du floc dans la ration (%)", 0, 100, dv["floc_cap"], 5,
                    help="Floc mangé au maximum, en % de la ration de granulés (f_floc_diet_max). "
                         "C'est lui qui limite le broutage dans le modèle : il fixe presque seul "
                         "la part de floc dans l'énergie. Valeur du modèle : 40 %, non mesurée.")
                v["ration_ft"] = st.checkbox("Ration modulée par T° (ration_ft_on)", dv["ration_ft"])
                v["ne_on"] = st.checkbox("Énergie nette (NE + ed_inc 6,0)", dv["ne_on"],
                                         help="Les deux vont ensemble : NE seule donne FCR 1,339.")
                v["f_price"] = st.number_input("Prix poisson (u. éco./kg)", 0.0, 20.0, dv["f_price"], 0.05)
                v["fee_price"] = st.number_input("Prix aliment (u. éco./kg)", 0.0, 10.0, dv["fee_price"], 0.05)
                v["kwh_price"] = st.number_input("Prix électricité (u. éco./kWh)", 0.0, 1.0, dv["kwh_price"], 0.01)
                v["water_price"] = st.number_input("Prix eau (u. éco./m³)", 0.0, 5.0, dv["water_price"], 0.05)
                v["fing_price"] = st.number_input("Prix alevin (u. éco./poisson)", 0.0, 2.0,
                                                  dv["fing_price"], 0.01)
                v["fixed_day"] = st.number_input("Charges fixes / main-d'œuvre (u. éco./j)",
                                                 0.0, 200.0, dv["fixed_day"], 1.0)

            with st.expander("Eau, sel, PO₄, sédiment, pannes", icon=":material/valve:"):
                v["exch_on"] = st.checkbox("Échange d'eau sur NO₃", dv["exch_on"])
                v["exch_no3"] = st.slider("NO₃ cible (g N/m³)", 50, 250, dv["exch_no3"], 10)
                v["exch_int"] = st.slider("Intervalle d'échange (j)", 1.0, 14.0, dv["exch_int"], 1.0)
                v["salt_on"] = st.checkbox("Protection sel auto sur NO₂ (Cl⁻/NO₂⁻)", dv["salt_on"])
                v["salt_ratio"] = st.slider("Ratio Cl⁻ / NO₂⁻ cible", 4.0, 12.0, dv["salt_ratio"], 0.5)
                v["po4_on"] = st.checkbox("Maintien plancher PO₄ (mg P/L)", dv["po4_on"])
                v["po4_min"] = st.slider("Seuil déclenchement PO₄ (mg P/L)", 0.02, 0.20,
                                         dv["po4_min"], 0.01)
                v["drain_on"] = st.checkbox("Curage du sédiment", dv["drain_on"])
                v["drain_mode"] = st.radio("Critère de curage", DRAIN_MODES,
                                           index=DRAIN_MODES.index(dv["drain_mode"]),
                                           horizontal=True)
                if v["drain_mode"] == DRAIN_MODES[0]:
                    v["drain_load_ms"] = st.slider(
                        "Charge sédimentaire totale cible (g MS/m²)", 50, 400,
                        dv["drain_load_ms_def"], 10,
                        help="Plafonne le sédiment organique + minéral (XSED_MIN inclus).")
                    v["drain_load_cod"] = None
                else:
                    v["drain_load_cod"] = st.slider(
                        "Charge benthique organique cible (g COD/m²)", 20, 150,
                        dv["drain_load_cod_def"], 5)
                    v["drain_load_ms"] = None
                v["drain_int"] = st.slider("Intervalle de curage (j)", 1.0, 14.0, dv["drain_int"], 1.0)
                v["outages"] = st.data_editor(
                    dv["outages"], num_rows="dynamic", key=f"outages::{choice}",
                    column_config={
                        "debut_j": st.column_config.NumberColumn(
                            "Début (j)", min_value=0.0, format="%.2f"),
                        "fin_j": st.column_config.NumberColumn(
                            "Fin (j)", min_value=0.0, format="%.2f"),
                        "aer_mult": st.column_config.NumberColumn(
                            "Facteur air", min_value=0.0, max_value=1.0,
                            default=0.0, format="%.2f"),
                    },
                )
                v["probiotic"] = st.checkbox(
                    "Probiotique tous les 15 j", dv["probiotic"],
                    help="Effets modélisés : bactéries hétérotrophes plus rapides (max +24 %) et "
                         "mortalité due au NH₃ réduite. Pas d'effet sur la mortalité de fond, la "
                         "digestibilité ni le NO₂ (non significatif ou sans données).")
                v["prob_prot"] = st.slider(
                    "Protection NH₃ du probiotique (%)", 0, 100, dv["prob_prot"], 5,
                    help="Baisse de la mortalité due au NH₃ libre, à pleine dose. 65 % = Liao et "
                         "al. 2023 (mortalité au challenge NH₃ aigu 25 % → 8,75 %). Ne joue que si "
                         "le NH₃ libre dépasse le seuil de mortalité (0,15 mg N/L).")

            with st.expander("Expert", icon=":material/science:"):
                v["precision"] = st.select_slider(
                    "Précision du solveur", list(PRECISIONS), dv["precision"],
                    help="Rapide ≈ 5× plus vite que Référence, écart < 0,01 % sur poids, FCR, "
                         "O₂ min et NO₃ (validé sur 180 j). Référence = ancien réglage.")
                v["dt_max"] = st.select_slider("Pas macro (min)", [5, 15, 30], dv["dt_max"])
                v["record"] = st.select_slider("Pas d'enregistrement (min)", [30, 60, 120], dv["record"])
                v["pilot_on"] = st.checkbox("Pilote adaptatif", dv["pilot_on"])
                v["ff_min"] = st.slider("Ration plancher", 0.40, 0.80, dv["ff_min"], 0.01)
                v["hypoxia"] = st.slider("Seuil hypoxie (mg/L)", 1.5, 5.0, dv["hypoxia"], 0.1)
                v["uia_alert"] = st.slider("Seuil NH₃ libre du pilote (mg N/L)", 0.02, 0.30,
                                           dv["uia_alert"], 0.01)
                v["fcr_max"] = st.slider("FCR cible max", 1.10, 1.60, dv["fcr_max"], 0.01)

            submitted = st.form_submit_button("Lancer la simulation", type="primary",
                                              icon=":material/play_arrow:", width="stretch")
            st.divider()
            save_name = st.text_input(
                "Nom du nouveau scénario" if saved is None else "Nom du scénario",
                "" if saved is None else choice,
                placeholder="ex. Bassin 2 été 2027",
                help="« Défaut » ne peut pas être remplacé. Garder le nom d'un scénario "
                     "enregistré le met à jour ; un autre nom crée une copie.")
            save_clicked = st.form_submit_button("Enregistrer et lancer",
                                                 icon=":material/save:", width="stretch")
        st.caption(f"≈ {v['duration'] * PRECISIONS[v['precision']][2]:.0f} s estimées pour "
                   f"{v['duration']} j (précision {v['precision'].lower()}).")

    if save_clicked and not save_name.strip():
        st.sidebar.error("Donne un nom au scénario avant d'enregistrer.", icon=":material/error:")
        save_clicked = False
    if save_clicked and _is_default_name(save_name):
        st.sidebar.error("« Défaut » est protégé : choisis un autre nom.", icon=":material/lock:")
        save_clicked = False
    if submitted or save_clicked:
        params = _build_params(v, yaml_path, base)
        st.session_state["params"] = params
        st.session_state["params_origin"] = {
            "choice": choice, "modified": (params != reference) and not save_clicked}
        if save_clicked:
            existed = (SCENARIO_DIR / f"{_slug(save_name)}.yaml").is_file()
            path = save_scenario(save_name, params)
            st.session_state["_toast"] = f"Scénario {'mis à jour' if existed else 'enregistré'} : {path.stem}"
            st.session_state["params_origin"] = {"choice": path.stem, "modified": False}
            if path.stem != choice:
                st.session_state["_pending_choice"] = path.stem
            st.rerun()  # rafraîchit aussi la bannière « modifié » (même nom écrasé)
        else:
            st.rerun()  # rafraîchit le bandeau « modifié » de la barre latérale
    return st.session_state.get("params")


# --------------------------------------------------------------------------- vues
def _kpis(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    s, eco = d["stats"], d["eco"]
    frame = d["frame"]
    cols = st.columns(4)
    with cols[0]:
        _metric("Poids final", _fmt(s.get("w_mean_g"), " g"),
                help="Moyenne de cohorte à la fin du cycle",
                spark=_spark(frame.get("w")))
    with cols[1]:
        _metric("Biomasse", _fmt(s.get("biomass_kg"), " kg"),
                help="Effectif × poids moyen", spark=_spark(frame.get("biomass")))
    with cols[2]:
        _metric("FCR ingéré", _fmt(s.get("fcr_eaten"), "", 3),
                help="Aliment ingéré / gain de biomasse", spark=_spark(frame.get("fcr")))
    with cols[3]:
        _metric("Survie", _fmt(s.get("survival_pct"), " %"),
                help="Effectif final / effectif initial", spark=_spark(frame.get("surv")))

    m = d["meta"]
    st.caption(f"{m['duration_d']:.0f} j simulés · {m['n_ts']} points · "
               f"{m['elapsed_s']:.2f} s de calcul · {m['purges']} purges · "
               f"{m['exchanges']} échanges · {m['drains']} curages · "
               f"{eco.get('margin_label', 'marge').lower()} {_fmt(eco.get('net_margin'), '', 0)}")
    if m["nan"]:
        st.error(f"Simulation interrompue sur {m['nan']} valeur(s) non finie(s) : "
                 "résultats tronqués, ne pas conclure.")
    if d["solver"].get("fallback", 0):
        st.warning(f"{d['solver']['fallback']} repli(s) du solveur "
                   f"({d['solver'].get('fallback_lost_d', 0.0):.3f} j de temps perdu) : "
                   "dynamique localement dégradée.")
    for warning in d["warnings"]:
        st.warning(warning)


def _overview(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    frame = d["frame"]
    left, right = st.columns([3, 2])
    with left:
        if d["w"] is not None:
            _chart(frame, [("Poids moyen (g)", "w")], "Croissance et biomasse",
                   ylabel="g / poisson", height=320,
                   alt="Poids moyen par poisson, croissant sur le cycle")
        else:
            _chart(frame, [("TSS (g MS/m³)", "tss")], "Solides en suspension",
                   ylabel="g MS/m³", height=320)
    with right:
        diag = d["diag"]
        pilot_on = bool((cfgp.get("pilot") or {}).get("enabled", False))
        if diag and diag["shares"] and pilot_on:
            shares = pd.DataFrame({"Facteur": list(diag["shares"]),
                                   "Part": list(diag["shares"].values())})
            _bar_chart(shares, "Facteur", "Part", "Limite dominante",
                       caption=f"Facteur dominant : {diag['dominant']}",
                       horizontal=True, height=320,
                       alt=f"Temps passé sous chaque facteur limitant, dominant : "
                           f"{diag['dominant']}")
        else:
            with _panel("Limite dominante"):
                st.caption("Pilote adaptatif désactivé : diagnostic de limitation non affiché.")

    left, right = st.columns(2)
    with left:
        if d["feed_kg"] is not None:
            _chart(frame, [("Ingéré cumulé (kg)", "feed")], "Aliment distribué",
                   ylabel="kg cumulés", height=300,
                   alt="Aliment ingéré cumulé sur le cycle")
    with right:
        if d["fcr"] is not None:
            cible = float((cfgp.get("pilot") or {}).get("fcr_target_max", 1.30))
            _chart(frame, [("FCR cumulé (kg/kg)", "fcr")], "Évolution du FCR",
                   caption="Ingéré cumulé / gain de biomasse depuis le début.",
                   ylabel="kg aliment / kg gain",
                   thresholds=((cible, f"cible {cible:.2f}"),), height=300,
                   alt=f"FCR cumulé, comparé à la cible de {cible:.2f}")
    _bilans_block(d, cfgp)


def _bilans_block(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    b = _bilans(d, cfgp)
    with st.container(border=True):
        st.markdown("**Bilans matière et intrants**")
        rows = [
            ("Aliment distribué", _fmt(b["Aliment distribué (kg)"], " kg"),
             "Ration offerte sur le cycle"),
            ("Aliment ingéré", _fmt(b["Aliment ingéré (kg)"], " kg"),
             "Réellement consommé"),
            ("Floc produit (approx.)", _fmt(b["Floc produit (kg MS, approx.)"], " kg MS"),
             "Floc brouté + variation du floc organique + MS purgée (minéral compris)"),
            ("Floc purgé", _fmt(b["Floc purgé (kg MS)"], " kg MS"),
             "Masse sèche exportée par les purges TSS"),
            ("Boues curées", _fmt(b["Boues curées (kg MS)"], " kg MS"),
             "Masse sèche retirée du fond par les curages"),
            ("Énergie d'aération", _fmt(b["Énergie d'aération (kWh)"], " kWh"),
             "Cumul soufflante sur le cycle"),
        ]
        for start in (0, 3):
            for col, (label, value, tip) in zip(st.columns(3), rows[start:start + 3]):
                with col:
                    _metric(label, value, help=tip)

        eco = d["eco"]
        for col, (label, value, tip) in zip(st.columns(4), [
            (eco.get("margin_label", "Marge"), _fmt(eco.get("net_margin"), "", 0),
             "Revenu poisson − coûts" + ("" if eco.get("costs_complete") else
                                         " (sans alevins ni frais fixes)")),
            ("Coût / kg", _fmt(eco.get("cost_per_kg_fish"), "", 2), "Coût total / biomasse"),
            ("kWh / kg", _fmt(eco.get("kwh_per_kg_fish"), "", 2), "Énergie / biomasse"),
            ("Part du floc", _fmt(b["Part du floc dans l'énergie digestible (%)"], " %"),
             "Part de l'énergie digestible d'origine floc"),
        ]):
            with col:
                _metric(label, value, help=tip)

        with st.expander("Détail et définitions", icon=":material/menu_book:"):
            st.dataframe(pd.DataFrame({"Grandeur": list(b),
                                       "Valeur": [_fmt(v, "", 3) for v in b.values()]}),
                         hide_index=True, width="stretch",
                         alt="Bilans matière et intrants du cycle")
            st.caption(
                "**Distribué** = ration offerte, **ingéré** = réellement consommé. "
                "**Floc produit (approx.)** = floc consommé + variation du stock organique "
                "(PARTICULATE_COD) + masse sèche purgée (minéral compris). "
                "**Boues curées** = sédiment organique + minéral évacué du fond. "
                "**Croissance via le floc** = gain × (DE floc / DE total) : une estimation, pas une mesure.")


def _production(d: dict[str, Any]) -> None:
    frame, s = d["frame"], d["stats"]
    if d["w"] is None:
        st.caption("Run sans poisson : pas de série de production.")
        return
    left, right = st.columns(2)
    with left:
        _chart(frame, [("Poids moyen (g)", "w")], "Poids moyen par poisson",
               ylabel="g", height=300)
    with right:
        _chart(frame, [("Effectif", "n"), ("Densité (kg/m³)", "density")],
               "Effectif et densité", ylabel="poissons / kg/m³",
               axis2=["Densité (kg/m³)"], ylabel2="kg/m³", height=300)
    left, right = st.columns(2)
    with left:
        _chart(frame, [("Ingéré (kg/j)", "feed_rate")], "Ingéré journalier",
               ylabel="kg/j", area=True, height=300, fmt="%,.3f")
    with right:
        _chart(frame, [("FCR cumulé", "fcr")], "FCR cumulé", ylabel="kg/kg",
               thresholds=((s.get("fcr_eaten", float("nan")), "FCR final"),),
               height=300)

    left, right = st.columns([2, 3])
    with left:
        cp = pd.DataFrame({"Origine": ["Plateau (besoin)", "CP servi (cycle)"],
                           "CP (%)": [s.get("cp_plateau_pct", np.nan),
                                      s.get("cp_feed_mean_pct", np.nan)]})
        _bar_chart(cp, "Origine", "CP (%)", "Protéines : besoin vs servi",
                   height=300, alt="Besoin protéique du plateau comparé au CP servi")
    with right:
        rows = {"Poids final (g)": s.get("w_mean_g"), "Biomasse (kg)": s.get("biomass_kg"),
                "Ingéré nominal (kg)": s.get("feed_nominal_kg"),
                "Ingéré réel (kg)": s.get("feed_kg"),
                "Brouté (kg MS)": s.get("grazed_ms_kg"), "Morts (kg)": s.get("dead_kg"),
                "FCR bio": s.get("fcr_bio"), "FCR ingéré": s.get("fcr_eaten"),
                "FCR nominal": s.get("fcr_nominal")}
        with _panel("Indicateurs de production"):
            st.dataframe(pd.DataFrame({"Indicateur": list(rows),
                                       "Valeur": [_fmt(v, "", 3) for v in rows.values()]}),
                         hide_index=True, width="stretch",
                         alt="Indicateurs de production du cycle")
    gap = s.get("plateau_gap_pct")
    if gap is not None and np.isfinite(gap):
        verdict = ("protéine limitante sur ce cycle." if gap > 0
                   else "excès protéique : azote et coût sans gain.")
        st.caption(f"Écart plateau − servi : **{gap:+.1f} pt** — {verdict}")


def _oxygen(d: dict[str, Any]) -> None:
    frame, diag = d["frame"], d["diag"]
    _chart(frame, [("O₂ dissous (mg/L)", "o2"), ("Saturation (%)", "o2pct")],
           "Oxygène dissous et saturation", ylabel="mg/L",
           axis2=["Saturation (%)"], ylabel2="%", height=340,
           thresholds=((3.0, "hypoxie 3,0"), (1.2, "anoxie 1,2")),
           windows=[(o[0], o[1], "panne") for o in d["outages"]],
           alt="Oxygène dissous et taux de saturation, seuils d'hypoxie et d'anoxie")
    g = d["gas"]
    left, right = st.columns(2)
    with left:
        if g:
            with _panel("Flux d'oxygène"):
                flux = pd.DataFrame({"t": d["t"],
                                     "Produit": g.get("o2_prod"),
                                     "Consommé": g.get("o2_cons"),
                                     "Apporté": g.get("o2_aer")})
                st.echarts_chart(_line(flux, [("Produit", "Produit"),
                                              ("Consommé", "Consommé"),
                                              ("Apporté", "Apporté")],
                                       ylabel="g O₂/m³/j", zoom=False),
                                 height=300, alt="Flux d'oxygène produits et consommés")
        else:
            with _panel("Flux d'oxygène"):
                st.caption("Flux gazeux indisponibles.")
    with right:
        if g:
            with _panel("Carbone inorganique dissous"):
                dic = pd.DataFrame({"t": d["t"], "Produit": g.get("dic_prod"),
                                    "Consommé": g.get("dic_cons"),
                                    "Dégazé": g.get("dic_gas")})
                st.echarts_chart(_line(dic, [("Produit", "Produit"),
                                             ("Consommé", "Consommé"),
                                             ("Dégazé", "Dégazé")],
                                       ylabel="g C/m³/j", zoom=False),
                                 height=300, alt="Flux de carbone inorganique dissous")

    cols = st.columns(4)
    eco = d["eco"]
    with cols[0]:
        _metric("Énergie aération", _fmt(d["inputs"].get("kwh_aer"), " kWh"))
    with cols[1]:
        _metric("kWh / kg poisson", _fmt(eco.get("kwh_per_kg_fish"), "", 2))
    with cols[2]:
        _metric("O₂ minimum", _fmt(diag["min_o2"] if diag else None, "", 2))
    with cols[3]:
        _metric("O₂ moyen", _fmt(float(np.mean(frame["o2"])), "", 2))
    st.caption("L'énergie est comptée au débit nominal de la soufflante : c'est un "
               "majorant, pas une mesure.")


def _water(d: dict[str, Any]) -> None:
    frame = d["frame"]
    _chart(frame, [("TAN (mg N/L)", "tan"), ("NO₂ (mg N/L)", "no2"),
                   ("NH₃ libre (mg N/L)", "nh3")],
           "Azote ammoniacal et nitrite", ylabel="mg N/L (échelle log)", log=True,
           thresholds=((0.08, "alerte 0,08"), (0.15, "mortalité 0,15")), height=340,
           alt="TAN, nitrite et ammoniac libre en échelle logarithmique, seuils de toxicité")
    left, right = st.columns(2)
    with left:
        _chart(frame, [("NO₃ (g N/m³)", "no3"), ("N total (g N/m³)", "tn")],
               "Nitrate et azote total", ylabel="g N/m³",
               axis2=["N total (g N/m³)"], ylabel2="g N/m³", height=300)
    with right:
        _chart(frame, [("pH", "ph"), ("Température (°C)", "temp")], "pH et température",
               ylabel="pH", axis2=["Température (°C)"], ylabel2="°C",
               bands=((6.5, 9.0, "fenêtre nitrification"),), height=300)
    left, right = st.columns(2)
    with left:
        _chart(frame, [("CO₂ libre (g C/m³)", "co2"), ("CO₂ saturé (g C/m³)", "co2sat")],
               "CO₂ dissous", ylabel="g C/m³", height=300)
    with right:
        _chart(frame, [("Phosphate (g P/m³)", "po4"), ("Chlorures (g Cl/m³)", "cl")],
               "Phosphate et chlorures", ylabel="g P/m³",
               axis2=["Chlorures (g Cl/m³)"], ylabel2="g Cl/m³", height=300)
    _chart(frame, [("Alcalinité titrée (mg CaCO3/L)", "alk_caco3")],
           "Alcalinité titrée (comparable à une mesure de terrain)", ylabel="mg CaCO3/L",
           thresholds=((80.0, "alerte 80"),), height=280,
           alt="Alcalinité titrée du bassin, hors phosphate, avec le seuil d'alerte")


def _floc(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    frame = d["frame"]
    cible = cfgp.get("purge_tss_cible")
    _chart(frame, [("TSS (g MS/m³)", "tss")], "Solides en suspension",
           ylabel="g MS/m³",
           thresholds=tuple([(float(cible), f"cible {float(cible):.0f}")] if cible else [])
           + ((600.0, "colmatage 600"),), height=320,
           alt="TSS du bassin, cible de purge et seuil de colmatage")
    _chart(frame, [("Hétérotrophes", "xh"), ("Substrat", "xs"), ("Algues", "xalg"),
                   ("EPS", "xeps"), ("Inertes", "xi")],
           "Composition particulaire (COD)", ylabel="g COD/m³", stack=True,
           area=True, height=320,
           alt="Composition du floc : hétérotrophes, substrat, algues, EPS et inertes")
    left, right = st.columns(2)
    with left:
        _chart(frame, [("Minéraux (g/m³)", "xmin")], "Fraction minérale",
               ylabel="g/m³", height=280)
    with right:
        _chart(frame, [("H₂S total (g S/m³)", "h2s"), ("H₂S libre (mg S/L)", "h2s_free"),
                       ("Sulfate (g S/m³)", "so4")],
               "Soufre et H₂S libre", ylabel="g S/m³",
               axis2=["Sulfate (g S/m³)"], ylabel2="g S/m³", height=280)
    left, right = st.columns(2)
    with left:
        _chart(frame, [("Sédiment organique", "xsed"), ("Sédiment minéral", "xsedmin")],
               "Sédiment du fond (concentrations)", ylabel="g/m³", height=280)
    with right:
        cible_ms = cfgp.get("sludge_target_ms_gMS_m2")
        _chart(frame, [("Charge totale fond (g MS/m²)", "xsed_ms_m2")],
               "Charge sédimentaire surfacique", ylabel="g MS/m²",
               thresholds=((float(cible_ms), f"cible {float(cible_ms):.0f} g MS/m²"),) if cible_ms else (),
               height=280)


def _audit(d: dict[str, Any], cfgp: dict[str, Any]) -> None:
    s = d["stats"]
    left, right = st.columns(2)
    with left:
        energy = pd.DataFrame({"Énergie": ["GE", "DE calculée", "DE utilisée", "NE"],
                               "MJ/kg": [s.get("ge_mj_kg"), s.get("de_calc_mj_kg"),
                                         s.get("de_mj_kg"), s.get("ne_mj_kg")]})
        _bar_chart(energy, "Énergie", "MJ/kg", "Énergie de l'aliment", height=280,
                   alt="Énergie brute, digestible et nette de l'aliment")
    with right:
        dpde = pd.DataFrame({"Indicateur": ["DP/DE"], "g/MJ": [s.get("dp_de_g_mj")]})
        _bar_chart(dpde, "Indicateur", "g/MJ", "Protéines digestibles par MJ",
                   caption="Repères 17 et 22 g/MJ", height=280,
                   alt="Protéines digestibles par mégajoule d'énergie digestible")
    left, right = st.columns(2)
    with left:
        ne_on = bool(s.get("ne_on"))
        maint_val = s.get("maint_real_kj_kg08_d")
        if maint_val is None:
            maint_val = s.get("fhp_kj_kg08_d") if ne_on else s.get("maint_kj_kg08_d")
        maint = pd.DataFrame({"Indicateur": ["Entretien réel"],
                              "kJ/kg⁰·⁸/j": [maint_val]})
        _bar_chart(maint, "Indicateur", "kJ/kg⁰·⁸/j", "Entretien énergétique",
                   caption="Repères NE 25 et 60" if ne_on else "Repères DE 45 et 83",
                   height=260)
    with right:
        gain = pd.DataFrame({"Origine": ["ed_inc", "gain attendu"],
                             "kJ/g": [s.get("ed_inc_kj_g"), s.get("ed_gain_expected_kj_g")]})
        _bar_chart(gain, "Origine", "kJ/g", "Énergie du gain", height=260)

    cols = st.columns(5)
    for col, (label, value, tip) in zip(cols, [
        ("NE active", "oui" if s.get("ne_on") else "non", "Énergie nette du modèle"),
        ("Écart ed_inc", _fmt(s.get("ed_inc_gap_pct"), " %"), "vs composition corporelle"),
        ("Azote excrété", _fmt(s.get("n_excr_mg_kg08_d"), "", 1), "mg N/kg⁰·⁸/j"),
        ("CP ingéré", _fmt(s.get("cp_feed_mean_pct"), " %"), "Moyenne du cycle"),
        ("Plateau CP", _fmt(s.get("cp_plateau_pct"), " %"), "Besoin protéique"),
    ]):
        with col:
            _metric(label, value, help=tip)

    left, right = st.columns(2)
    with left:
        drift = pd.DataFrame({"Élément": list(d["drift"]),
                              "Drift": [max(float(v), 1e-18) for v in d["drift"].values()]})
        _bar_chart(drift, "Élément", "Drift", "Bilan élémentaire (drift)",
                   caption="Comptabilité interne, pas une preuve physique. ≤ 1e-11 attendu.",
                   log=True, height=280, fmt="scientific")
    with right:
        if d["actions"]:
            counts = (pd.DataFrame(d["actions"]).groupby("kind").size()
                      .reset_index(name="nombre").rename(columns={"kind": "Action"}))
            _bar_chart(counts, "Action", "nombre", "Actions du moteur",
                       horizontal=True, height=280, fmt="%,d")
        else:
            with _panel("Actions du moteur"):
                st.caption("Aucune action journalisée.")

    with st.container(border=True):
        st.markdown("**Solveur et résidus**")
        c1, c2 = st.columns(2)
        with c1:
            st.dataframe(pd.DataFrame({"Indicateur": list(d["solver"]),
                                       "Valeur": list(d["solver"].values())}),
                         hide_index=True, width="stretch",
                         alt="Statistiques du solveur")
        with c2:
            st.dataframe(pd.DataFrame({"Élément": list(d["closure"]),
                                       "Résidu final": [f"{v:.2e}"
                                                        for v in d["closure"].values()]}),
                         hide_index=True, width="stretch",
                         alt="Résidus de fermeture élémentaire")

    _probiotic_panel(d)

    if d["diag"] and d["diag"]["recs"]:
        with _panel("Recommandations du pilote"):
            for rec in d["diag"]["recs"]:
                st.markdown(f"- {rec}")

    eco = d["eco"]
    costs = {k: v for k, v in eco.get("costs", {}).items() if not k.startswith("feed:")}
    if costs:
        table = pd.DataFrame({"Poste": list(costs), "Coût": list(costs.values())})
        _bar_chart(table, "Poste", "Coût", "Postes de coût", horizontal=True,
                   height=60 + 30 * len(costs), fmt="%,.0f",
                   alt="Coût du cycle par poste")


def _probiotic_panel(d: dict[str, Any]) -> None:
    s = d["stats"]
    doses = [a for a in d["actions"] if a.get("kind") == "probiotic"]
    with st.container(border=True):
        st.markdown("**Probiotique**")
        if not doses:
            fond = float(d["probiotic"][0]) if len(d["probiotic"]) else float("nan")
            niveau = f"{fond:.0e} UFC/mL" if np.isfinite(fond) else "niveau de fond"
            st.caption(f"Aucune dose programmée (niveau initial : {niveau}).")
            return
        left, right = st.columns([3, 2])
        with left:
            st.echarts_chart(_line(d["frame"], [("Probiotique (UFC/mL)", "probiotic")],
                                   ylabel="UFC/mL (échelle log)", log=True, zoom=False,
                                   fmt="%.2e"),
                             height=240, alt="Niveau de probiotique dans l'eau au cours du cycle")
        with right:
            c1, c2 = st.columns(2)
            with c1:
                _metric("Doses", f"{len(doses)}", help="Une dose tous les 15 j, demi-vie 7 j")
                _metric("Poissons épargnés", _fmt(s.get("probiotic_saved_fish"), "", 0),
                        help="Mortalité due au NH₃ évitée grâce à la protection")
            with c2:
                _metric("Protection NH₃", _fmt(100.0 * float(s.get("probiotic_uia_protection") or 0.0), " %", 0),
                        help="À pleine dose ; baisse avec le niveau dans l'eau")
                _metric("Bactéries", "+24 % max", help="Vitesse de croissance des hétérotrophes à 10⁸ UFC/mL")
        st.caption("D'après la littérature (Liao 2023, Zabidi 2021, Oliveira 2025, Maas 2021) : pas d'effet "
                   "significatif sur la survie ni la croissance en biofloc stable, mais une meilleure "
                   "résistance aux crises (NH₃, pathogènes). Si « Poissons épargnés » vaut 0, le NH₃ "
                   "n'a jamais atteint le seuil de mortalité : c'est attendu dans un bassin bien conduit.")


def _field_checklist() -> None:
    """Onglet Check-list Terrain : relie les observations opérateur à advisor.py."""
    st.markdown("**Audit des observations terrain (hors capteurs du simulateur)**")
    st.caption("Cochez les anomalies constatées sur la ferme pour obtenir les actions correctives "
               "immédiates générées par `audit_farm_observations()`.")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown("**Matériel & Eau brute**")
        blower_hi = st.checkbox("Pression soufflante haute / colmatage")
        dead_zones = st.checkbox("Zones mortes visibles dans le bassin")
        gen_ok = st.checkbox("Groupe électrogène & ATS OK", True)
        o2_ok = st.checkbox("O₂ de secours disponible", True)
        probes_ok = st.checkbox("Sondes pH / O₂ étalonnées", True)
        cl_raw = st.number_input("Chlore eau brute (mg/L)", 0.0, 5.0, 0.0, 0.05)
        leak = st.checkbox("Fuite géomembrane suspectée")
    with c2:
        st.markdown("**Floc & Microscopie**")
        imhoff = st.number_input("Cône d'Imhoff (mL/L)", 0.0, 120.0, 25.0, 1.0)
        floc_col = st.selectbox("Couleur du floc", ["brown", "green", "dark_grey"],
                                format_func=lambda x: {"brown": "Brun/doré (sain)",
                                                       "green": "Vert (algues)",
                                                       "dark_grey": "Gris/noir (anoxie)"}[x])
        odor_h2s = st.checkbox("Odeur d'œuf pourri (H₂S)")
        foam = st.checkbox("Mousse blanche épaisse tenace")
        bulking = st.checkbox("Bulking filamenteux au microscope")
    with c3:
        st.markdown("**Santé & Biosécurité**")
        mort_pct = st.number_input("Mortalité du jour (%)", 0.0, 20.0, 0.0, 0.1)
        piping = st.checkbox("Pipage en surface / nage erratique")
        exopht = st.checkbox("Exophtalmie / ulcères cutanés")
        gills = st.checkbox("Branchies pâles ou brunes")
        parasites = st.checkbox("Parasites au frottis (Trichodina...)")
        biosec = st.checkbox("Écart biosécurité (pédiluve/matériel)")
    with c4:
        st.markdown("**Aliment & Récolte**")
        refusal = st.checkbox("Refus alimentaires observés")
        mold = st.checkbox("Aliment moisi ou rance")
        cv_pct = st.number_input("CV des tailles (%)", 0.0, 80.0, 15.0, 1.0)
        geosmin = st.checkbox("Goût de vase (géosmine) pré-récolte")

    obs = FarmCheckInput(
        blower_pressure_high=blower_hi, dead_zones_observed=dead_zones,
        generator_ats_ok=gen_ok, backup_o2_ok=o2_ok, probes_calibrated_ok=probes_ok,
        raw_water_chlorine_mg_l=cl_raw, liner_leak_suspected=leak,
        imhoff_ml_l=imhoff, floc_color=floc_col, rotten_egg_odor=odor_h2s,
        heavy_white_foam=foam, filamentous_bulking=bulking,
        daily_mortality_pct=mort_pct, abnormal_swimming_or_piping=piping,
        exophthalmia_or_ulcers=exopht, pale_or_brown_gills=gills,
        parasites_on_smear=parasites, biosecurity_breach=biosec,
        feed_refusal_observed=refusal, feed_mold_or_rancid=mold,
        size_cv_pct=cv_pct, off_flavor_geosmin=geosmin,
    )
    alerts = audit_farm_observations(obs)
    if alerts:
        for al in alerts:
            st.error(al, icon=":material/warning:")
    else:
        st.success("Contrôles terrain conformes : aucune anomalie signalée.", icon=":material/check_circle:")


def _export(d: dict[str, Any], cfgp: dict[str, Any], cfg_hash: str,
            params: dict[str, Any]) -> None:
    csv_b = _csv_bytes(d)
    json_b = _json_bytes(d, cfgp)
    yaml_txt = yaml.safe_dump(cfgp, allow_unicode=True, sort_keys=False)
    md_txt = _md_bytes(d, cfgp)

    left, right = st.columns(2)
    with left:
        st.download_button("Séries temporelles (CSV)", csv_b,
                           f"bftsim3_series_{cfg_hash}.csv", "text/csv",
                           icon=":material/table_view:", width="stretch")
        st.download_button("Rapport complet (JSON)", json_b,
                           f"bftsim3_rapport_{cfg_hash}.json", "application/json",
                           icon=":material/data_object:", width="stretch")
    with right:
        st.download_button("Scénario rechargeable (YAML)",
                           yaml.safe_dump({"schema": SCENARIO_SCHEMA, "name": f"export {cfg_hash}",
                                           "params": _plain(params)},
                                          allow_unicode=True, sort_keys=False).encode("utf-8"),
                           f"scenario_{cfg_hash}.yaml", "text/yaml",
                           icon=":material/save:", width="stretch",
                           help="À copier dans le dossier « scenarios » pour le retrouver dans la liste.")
        st.download_button("Configuration complète (lecture seule)",
                           yaml_txt.encode("utf-8"),
                           f"bftsim3_config_{cfg_hash}.yaml", "text/yaml",
                           icon=":material/settings:", width="stretch",
                           help="Tous les paramètres du moteur, pour archive. Pas rechargeable.")
        st.download_button("Synthèse (Markdown)", md_txt.encode("utf-8"),
                           f"bftsim3_synthese_{cfg_hash}.md", "text/markdown",
                           icon=":material/description:", width="stretch")

    st.caption("Le CSV contient les 40 états, les dérivés (TSS, NH₃ libre, H₂S libre, "
               "charge sédimentaire, saturation) et les séries de production.")
    with st.expander("Aperçu du CSV", icon=":material/table_view:"):
        st.dataframe(pd.DataFrame(_csv_columns(d)).head(8), width="stretch",
                     alt="Aperçu des huit premières lignes du CSV")
    with st.expander("Configuration complète (lecture seule)", icon=":material/settings:"):
        st.code(yaml_txt, language="yaml")


# --------------------------------------------------------------------------- exports
def _csv_columns(d: dict[str, Any]) -> dict[str, Any]:
    cols: dict[str, Any] = {"t_j": d["t"], "ph": d["ph"]}
    cols.update({f"state.{k}": v for k, v in d["states"].items()})
    cols.update({"tss_gMS_m3": d["tss"], "uia_mgN_L": d["uia"],
                 "h2s_free_mgS_L": d["h2s_free"],
                 "xsed_ms_m2": d["xsed_ms_m2"],
                 "o2_sat_mg_L": d["o2sat"], "co2_free_gC_m3": d["co2free"],
                 "co2_sat_gC_m3": d["co2sat"], "n_total_gN_m3": d["tn"]})
    for key, name in (("w", "poids_g"), ("biomass", "biomasse_kg"),
                      ("n", "effectif"), ("feed_kg", "ingere_kg_cum"),
                      ("fcr", "fcr_cum"), ("feed_rate", "ingere_kg_j"),
                      ("density", "densite_kg_m3")):
        if d[key] is not None:
            cols[name] = d[key]
    if d.get("probiotic") is not None:
        cols["probiotique_ufc_ml"] = d["probiotic"]
    return cols


def _csv_bytes(d: dict[str, Any]) -> bytes:
    return pd.DataFrame(_csv_columns(d)).to_csv(index=False).encode("utf-8")


def _json_bytes(d: dict[str, Any], cfgp: dict[str, Any]) -> bytes:
    payload = {
        "meta": d["meta"], "fish_stats": d["stats"], "economics": d["eco"],
        "inputs": d["inputs"], "diagnostic": d["diag"], "solver": d["solver"],
        "drift": d["drift"], "closure": d["closure"], "warnings": d["warnings"],
        "clipped_fish_flux": d.get("clipped_fish_flux", {}),
        "actions": d["actions"], "outages": d["outages"], "bilans": _bilans(d, cfgp),
        "config": cfgp,
    }
    return json.dumps(_plain(payload), ensure_ascii=False, indent=2).encode("utf-8")


def _md_bytes(d: dict[str, Any], cfgp: dict[str, Any]) -> str:
    s, eco, diag = d["stats"], d["eco"], d["diag"]
    lines = ["# BFTSim v2 — synthèse de run", "",
             f"- Durée : {d['meta']['duration_d']:.0f} j "
             f"({d['meta']['n_ts']} points, {d['meta']['elapsed_s']:.2f} s de calcul)",
             f"- Config : volume {cfgp.get('volume_m3')} m³, "
             f"{cfgp.get('n_fish'):.0f} poissons, poids initial {cfgp.get('w0_g')} g, "
             f"{cfgp.get('t_c')} °C",
             f"- Purge TSS : {cfgp.get('purge_tss_cible')} g MS/m³ "
             f"tous les {cfgp.get('purge_interval_d')} j",
             f"- Curage sédiment : COD={cfgp.get('sludge_target_gCOD_m2')} g COD/m², "
             f"MS={cfgp.get('sludge_target_ms_gMS_m2')} g MS/m² "
             f"tous les {cfgp.get('sludge_interval_d')} j", "",
             "## Production", "",
             "| Indicateur | Valeur |", "|---|---:|",
             f"| Poids final | {_fmt(s.get('w_mean_g'), ' g')} |",
             f"| Biomasse | {_fmt(s.get('biomass_kg'), ' kg')} |",
             f"| Survie | {_fmt(s.get('survival_pct'), ' %')} |",
             f"| FCR ingéré | {_fmt(s.get('fcr_eaten'), '', 3)} |",
             f"| CP servi / plateau | {_fmt(s.get('cp_feed_mean_pct'), ' %')} / "
             f"{_fmt(s.get('cp_plateau_pct'), ' %')} |", "",
             "## Eau", "",
             "| Indicateur | Valeur |", "|---|---:|",
             f"| O₂ min | {_fmt(diag['min_o2'] if diag else None, '', 2)} mg/L |",
             f"| NH₃ libre max | {_fmt(diag['max_uia'] if diag else None, '', 3)} mg N/L |",
             f"| NO₂ max | {_fmt(diag['max_no2'] if diag else None, '', 2)} mg N/L |",
             f"| H₂S total max | {_fmt(diag['max_h2s'] if diag else None, '', 3)} mg S/L |",
             f"| H₂S libre max | {_fmt(diag.get('max_h2s_free') if diag else None, '', 3)} mg S/L |",
             f"| TSS max | {_fmt(np.nanmax(d['tss']), '', 0)} g MS/m³ |", "",
             "## Bilans matière et intrants", "",
             "| Grandeur | Valeur |", "|---|---:|",
             *[f"| {k} | {_fmt(v, '', 3)} |" for k, v in _bilans(d, cfgp).items()], "",
             "La croissance attribuée au floc est une estimation (part de l'énergie "
             "digestible), pas une mesure.", "",
             "## Économie", "",
             f"- Chiffre d'affaires : {_fmt(eco.get('revenue'), '', 0)}",
             f"- Coût total : {_fmt(eco.get('total_cost'), '', 0)}",
             f"- {eco.get('margin_label', 'Marge')} : {_fmt(eco.get('net_margin'), '', 0)}",
             f"- kWh/kg : {_fmt(eco.get('kwh_per_kg_fish'), '', 2)}", "",
             "## Réserves", "",
             "Simulation, pas une mesure : une cohorte agrégée, oxygène dissous résultat "
             "et non consigne. Le drift est une comptabilité interne."]
    if d["warnings"]:
        lines += ["", "## Avertissements", ""] + [f"- {w}" for w in d["warnings"]]
    if diag and diag["recs"]:
        lines += ["", "## Recommandations du pilote", ""] + \
                 [f"- {r}" for r in diag["recs"]]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------- page
def _dashboard(d: dict[str, Any], cfgp: dict[str, Any], params: dict[str, Any]) -> None:
    _kpis(d, cfgp)
    tabs = st.tabs(["Synthèse", "Production", "Oxygène", "Eau & azote",
                    "Floc & solides", "Audit", "Terrain", "Export"],
                   key="vues", on_change="rerun")
    flags = [t.open for t in tabs]
    if all(f is None for f in flags):
        flags = [i == 0 for i in range(len(tabs))]
    for tab, is_open in zip(tabs, flags):
        if not is_open:
            continue
        with tab:
            if tab is tabs[0]:
                _overview(d, cfgp)
            elif tab is tabs[1]:
                _production(d)
            elif tab is tabs[2]:
                _oxygen(d)
            elif tab is tabs[3]:
                _water(d)
            elif tab is tabs[4]:
                _floc(d, cfgp)
            elif tab is tabs[5]:
                _audit(d, cfgp)
            elif tab is tabs[6]:
                _field_checklist()
            else:
                digest = hashlib.sha256(
                    json.dumps(_plain(params), sort_keys=True,
                               ensure_ascii=False).encode("utf-8")).hexdigest()[:10]
                _export(d, cfgp, digest, params)


def main() -> None:
    st.set_page_config(page_title="BFTSim v2 — tableau de bord",
                       page_icon=":material/water_drop:", layout="wide",
                       initial_sidebar_state="expanded")
    with st.container(horizontal=True, vertical_alignment="center"):
        st.title("BFTSim v2", icon=":material/water_drop:", anchor=False)
        st.badge("bassin à floc", icon=":material/science:", color="blue")
        st.badge("résultats simulés", icon=":material/query_stats:", color="gray")
    st.caption("Une cohorte agrégée, oxygène dissous en résultat : "
               "toutes les valeurs sortent du modèle, aucune n'est mesurée.")

    params = _sidebar()
    slot = st.container()
    if params is None:
        with slot:
            st.info("Choisis un scénario dans la barre latérale, puis "
                    "**Lancer la simulation**.", icon=":material/tune:")
        return

    try:
        with slot:
            with st.skeleton(height=420):
                data, cfgp = _cached_simulate(params, params["yaml"],
                                              _yaml_signature(params["yaml"]))
                _dashboard(data, cfgp, params)
    except Exception as exc:
        st.error(f"Échec de la simulation : {type(exc).__name__}: {exc}",
                 icon=":material/error:")
    st.caption("Modèle BFTSim v2 · une simulation n'est pas une mesure : "
               "valider sur pilote avant décision d'investissement.")


# --------------------------------------------------------------------------- test
def _selftest() -> int:
    """Chaîne complète hors Streamlit : run 2 j, curage MS, terrain, exports."""
    params = {
        "top": {
            "duration_d": 2.0, "n_fish": 500.0, "volume_m3": 20.0,
            "sludge_target_ms_gMS_m2": 0.2, "sludge_interval_d": 1.0,
        },
        "sections": {},
        "engine_opts": {"temp_amp_c": 1.0, "salt_no2_cible_ratio": 8.0, "po4_min_cible": 0.05},
        "eco_opts": {"fingerling_price": 0.05, "fixed_cost_per_d": 10.0},
    }
    data, cfgp = _simulate(params, DEFAULT_YAML)
    t = data["t"]
    assert len(t) >= 2, "run trop court"
    for name, arr in data["states"].items():
        assert len(arr) == len(t), f"série {name} désalignée"
    for key in ("tss", "uia", "h2s_free", "xsed_ms_m2", "o2sat", "co2free", "co2sat", "tn",
                "feed_kg", "fcr", "feed_rate", "w", "biomass"):
        assert len(data[key]) == len(t), f"série {key} désalignée"
    assert np.isfinite(data["tss"]).all(), "TSS non fini"
    assert max(data["drift"].values()) <= 1e-11, f"drift trop élevé : {data['drift']}"
    assert data["meta"]["drains"] >= 1, "curage MS non déclenché"
    assert data["inputs"]["drained_ms_kg"] > 0.0, "masse curée non comptabilisée"
    # B2/B14 : entretien réel exporté ; B9 : H2S libre exposé
    assert data["stats"].get("maint_real_kj_kg08_d", 0.0) > 0.0
    assert data["diag"] is not None and "max_h2s_free" in data["diag"]

    bil = _bilans(data, cfgp)
    assert abs(bil["Aliment distribué (kg)"] - data["stats"]["feed_nominal_kg"]) < 1e-9
    assert "Floc produit (kg MS, approx.)" in bil
    assert bil["Floc purgé (kg MS)"] >= 0.0
    assert audit_farm_observations(FarmCheckInput()) == []

    frame = data["frame"]
    spec = _line(frame, [("Poids", "w"), ("FCR", "fcr")], ylabel="g",
                 thresholds=((1.3, "cible"),), bands=((0.0, 1.0, "bande"),),
                 windows=((0.5, 1.0, "panne"),))
    assert len(spec["series"]) == 2 and "markArea" in spec["series"][0]
    assert spec["dataset"]["source"] is frame
    bars = _bars(pd.DataFrame({"a": ["x", "y"], "b": [1.0, 2.0]}), "a", "b")
    assert bars["series"][0]["type"] == "bar"
    assert _spark(np.arange(400, dtype=float)) is not None

    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        full = dict(params, yaml="", top=dict(params["top"], outages=((1.0, 1.25, 0.0),),
                                              purge_tss_cible=420.0, exchange_no3_cible=120.0),
                    sections={"bio": {"k_La_20": 9.0}, "pilot": {"target_do": 5.5}})
        save_scenario("Bassin 2 été", full, Path(tmp))
        assert list_scenarios(Path(tmp)) == ["Bassin 2 été"]
        back = load_scenario("Bassin 2 été", Path(tmp))
        assert back == full, f"aller-retour du scénario non fidèle : {back} != {full}"
        cfg_back = _apply(ScenarioConfig(), back)
        assert cfg_back.purge_tss_cible == 420.0 and cfg_back.exchange_no3_cible == 120.0
        assert cfg_back.outages == ((1.0, 1.25, 0.0),) and cfg_back.bio.k_La_20 == 9.0
        assert "/" not in _slug("../../etc/passwd") and "\\" not in _slug("a\\b")

    # Défaut -> enregistré -> rechargé : mêmes curseurs, donc « non modifié »
    base0 = ScenarioConfig()
    ref0 = _build_params(_widget_defaults(base0, None), "", base0)
    with tempfile.TemporaryDirectory() as tmp:
        save_scenario("Essai", ref0, Path(tmp))
        back = load_scenario("Essai", Path(tmp))
        base1 = _apply(ScenarioConfig(), back)
        assert _build_params(_widget_defaults(base1, back), "", base1) == ref0
    assert _is_default_name("défaut") and _is_default_name(" Default ") and not _is_default_name("Essai")
    outs2 = ((1.0, 1.1, 0.0), (1.5, 1.6, 0.5))
    cfg_multi = replace(ScenarioConfig(), outages=outs2)
    p_multi = _build_params(_widget_defaults(cfg_multi, None), "", cfg_multi)
    assert p_multi["top"]["outages"] == outs2

    csv_b, json_b = _csv_bytes(data), _json_bytes(data, cfgp)
    yaml_b = yaml.safe_dump(cfgp, allow_unicode=True, sort_keys=False).encode()
    md_b = _md_bytes(data, cfgp).encode()
    assert all(len(b) > 200 for b in (csv_b, json_b, yaml_b, md_b)), "export vide"
    assert b"tss_gMS_m3" in csv_b and b"xsed_ms_m2" in csv_b and b"h2s_free_mgS_L" in csv_b
    print(f"selftest OK : {len(t)} points, {len(frame.columns)} colonnes, "
          f"drains={data['meta']['drains']}, elapsed={data['meta']['elapsed_s']:.3f}s, "
          f"CSV {len(csv_b) / 1024:.1f} Ko")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(_selftest())
    main()
```

## `economics.py`

```python
"""Économie de cycle exacte (kWh, intrants, marge) et optimiseur de conduite."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

import numpy as np

from bftsim3.calib import hooke_jeeves_bounded
from bftsim3.engine import RunResult, run_v2
from bftsim3.scenario import EcoParams, ScenarioConfig

# Prix indicatifs relatifs si non précisés sur EcoParams (la mélasse garde eco.molasses_per_kg).
_DEFAULT_CARBON_PRICES: dict[str, float] = {
    "molasses": 0.45,
    "wheat_flour": 0.55,
    "wheat_bran": 0.32,
    "rice_bran": 0.35,
}


def compute_economics(
    res: RunResult,
    cfg: ScenarioConfig,
    *,
    fingerling_price: float = 0.0,
    fixed_cost_per_d: float = 0.0,
    salt_per_kg: float = 0.20,
) -> dict[str, Any]:
    """Calcule kWh soufflante, intrants exacts, chiffre d'affaires et marge nette."""
    eco: EcoParams = cfg.eco
    u = res.inputs_used

    feed_kg = float(res.fish_stats.get("feed_nominal_kg", 0.0))
    src_key = str(u.get("carbon_source", cfg.bio.carbon_source))
    carbon_kg = float(u.get("carbon_product_g", 0.0)) / 1000.0
    if src_key == "molasses":
        carbon_price = float(eco.molasses_per_kg)
    else:
        carbon_price = float(getattr(
            eco, f"{src_key}_per_kg", _DEFAULT_CARBON_PRICES.get(src_key, eco.molasses_per_kg)
        ))

    alk_kg = float(u.get("alk_eq", 0.0)) * (0.084007 if cfg.bio.C_per_eq > 0.0 else 0.037046)
    kwh_aer = float(u.get("kwh_aer", 0.0))
    water_m3 = float(u.get("water_m3", 0.0))
    salt_kg = float(u.get("salt_added_kg", 0.0))

    harvest_kg = float(res.fish_stats.get("biomass_kg", 0.0))
    revenue = harvest_kg * eco.fish_per_kg
    costs: dict[str, float] = {
        "feed": feed_kg * eco.feed_per_kg,
        "carbon": carbon_kg * carbon_price,
        "alk": alk_kg * eco.alk_per_kg,
        "electricity": kwh_aer * eco.kwh,
        "water": water_m3 * eco.water_per_m3,
    }
    if salt_kg > 0.0:
        costs["salt"] = salt_kg * float(getattr(eco, "salt_per_kg", salt_per_kg))
    if fingerling_price > 0.0 and cfg.n_fish > 0.0:
        costs["fingerlings"] = float(cfg.n_fish) * float(fingerling_price)
    if fixed_cost_per_d > 0.0:
        dur = float(res.t[-1]) if len(res.t) > 0 else float(cfg.duration_d)
        costs["fixed_labor"] = dur * float(fixed_cost_per_d)

    # Aliment acheté produit par produit : « feed » devient la somme des lignes.
    feed_lines = {k.split("::", 1)[1]: float(v) for k, v in u.items() if k.startswith("feed_kg::")}
    prices = {f.name: f.price_per_kg for f in cfg.fish.feeds}
    for name, kg in feed_lines.items():
        costs[f"feed:{name}"] = kg * prices.get(name, eco.feed_per_kg)
    if feed_lines:
        costs["feed"] = sum(v for k, v in costs.items() if k.startswith("feed:"))
    total_cost = sum(v for k, v in costs.items() if not k.startswith("feed:"))
    return {
        "inputs": {
            "feed_kg": feed_kg,
            "feed_by_product": feed_lines,
            "carbon_kg": carbon_kg,
            "molasses_kg": carbon_kg,  # alias de transition (ancien nom)
            "carbon_source": src_key,
            "carbon_unit_price": carbon_price,
            "alk_kg": alk_kg,
            "salt_kg": salt_kg,
            "electricity_kwh": kwh_aer,
            "water_m3": water_m3,
            "purged_ms_kg": float(u.get("purged_ms_kg", 0.0)),
            "drained_ms_kg": float(u.get("drained_ms_kg", 0.0)),
        },
        "costs": costs,
        "total_cost": total_cost,
        "revenue": revenue,
        # Clé conservée pour compatibilité ; ce n'est une vraie marge nette que si les alevins
        # et les frais fixes sont comptés (costs_complete). Afficher margin_label.
        "net_margin": revenue - total_cost,
        "costs_complete": "fingerlings" in costs and "fixed_labor" in costs,
        "margin_label": ("Marge nette" if ("fingerlings" in costs and "fixed_labor" in costs)
                         else "Marge sur coûts variables"),
        "kwh_per_kg_fish": kwh_aer / max(1e-6, harvest_kg),
        "cost_per_kg_fish": total_cost / max(1e-6, harvest_kg),
    }


def run_from_config(cfg: ScenarioConfig, **run_overrides: Any) -> RunResult:
    """Lance run_v2 directement depuis un ScenarioConfig (+ surcharges moteur optionnelles)."""
    kwargs: dict[str, Any] = {
        "duration_d": cfg.duration_d,
        "dt_max_min": cfg.dt_max_min,
        "record_min": cfg.record_min,
        "volume_m3": cfg.volume_m3,
        "depth_m": cfg.depth_m,
        "t_c": cfg.t_c,
        "t_min_c": cfg.t_min_c,
        "t_max_c": cfg.t_max_c,
        "sunrise_h": cfg.sunrise_h,
        "day_length_h": cfg.day_length_h,
        "par_max": cfg.par_max,
        "solar_max": cfg.solar_max,
        "init": cfg.init,
        "bio_params": replace(cfg.bio),
        "env_params": replace(cfg.env),
        "fish_params": replace(cfg.fish),
        "pilot_cfg": replace(cfg.pilot),
        "n_fish": cfg.n_fish,
        "w0_g": cfg.w0_g,
        "purge_tss_cible": cfg.purge_tss_cible,
        "purge_c_conc": cfg.purge_c_conc,
        "purge_interval_d": cfg.purge_interval_d,
        "exchange_no3_cible": cfg.exchange_no3_cible,
        "exchange_interval_d": cfg.exchange_interval_d,
        "sludge_target_gCOD_m2": cfg.sludge_target_gCOD_m2,
        "sludge_target_ms_gMS_m2": cfg.sludge_target_ms_gMS_m2,
        "sludge_interval_d": cfg.sludge_interval_d,
        "sludge_conc_gMS_m3": cfg.sludge_conc_gMS_m3,
        "makeup": cfg.makeup or None,
        "outages": cfg.outages,
        "farm_checks": replace(cfg.farm_checks) if cfg.farm_checks is not None else None,
        "sae_kgO2_kWh": cfg.eco.sae_kgO2_kWh,
        "temp_amp_c": cfg.temp_amp_c,
        "carbon_interval_d": cfg.carbon_interval_d,
        "salt_no2_cible_ratio": cfg.salt_no2_cible_ratio,
        "salt_no2_trigger": cfg.salt_no2_trigger,
        "po4_min_cible": cfg.po4_min_cible,
        "po4_dose_target": cfg.po4_dose_target,
    }
    kwargs.update(run_overrides)
    return run_v2(**kwargs)


def optimize_management(
    cfg: ScenarioConfig,
    *,
    max_eval: int = 30,
    min_o2_limit: float = 3.5,
    max_uia_limit: float = 0.08,
    max_no2_limit: float = 2.0,
    max_h2s_limit: float | None = None,
    max_density_kg_m3: float = 35.0,
) -> dict[str, Any]:
    """Optimise (feed_frac, target_do, purge_tss_cible) sous contraintes sanitaires strictes."""
    if max_h2s_limit is None:
        max_h2s_limit = cfg.pilot.h2s_free_alert
    base_tss = cfg.purge_tss_cible if cfg.purge_tss_cible is not None else cfg.pilot.tss_cible
    base_ff = cfg.pilot.feed_frac_base if cfg.pilot.enabled else cfg.fish.feed_frac
    x0 = np.array([base_ff, cfg.pilot.target_do, base_tss], dtype=float)
    lo = np.array([0.65, 3.5, 250.0], dtype=float)
    hi = np.array([1.00, 6.0, 650.0], dtype=float)
    cache: dict[tuple[float, float, float], tuple[float, RunResult, dict]] = {}

    def _eval(vec: np.ndarray) -> tuple[float, RunResult, dict]:
        key = (round(float(vec[0]), 6), round(float(vec[1]), 6), round(float(vec[2]), 6))
        if key in cache:
            return cache[key]
        purge_tgt = None if cfg.purge_tss_cible is None else float(vec[2])
        c2 = replace(
            cfg,
            bio=replace(cfg.bio, DO_cible=float(vec[1])),
            fish=replace(cfg.fish, feed_frac=float(vec[0])),
            pilot=replace(
                cfg.pilot,
                enabled=True,
                feed_frac_base=float(vec[0]),
                target_do=float(vec[1]),
                tss_cible=float(vec[2]),
            ),
            purge_tss_cible=purge_tgt,
        )
        res = run_from_config(c2)
        eco = compute_economics(res, c2)
        penalty = 0.0
        if res.diagnostic is not None:
            if res.diagnostic.min_o2_mg_L < min_o2_limit:
                penalty += 1e2 + 1e3 * (min_o2_limit - res.diagnostic.min_o2_mg_L)
            if res.diagnostic.max_uia_mgN_L > max_uia_limit:
                penalty += 1e2 + 1e3 * (res.diagnostic.max_uia_mgN_L - max_uia_limit)
            if res.diagnostic.max_no2_mgN_L > max_no2_limit:
                penalty += 1e2 + 5e2 * (res.diagnostic.max_no2_mgN_L - max_no2_limit)
            if res.diagnostic.max_h2s_free_mgS_L > max_h2s_limit:
                penalty += 1e2 + 2e3 * (res.diagnostic.max_h2s_free_mgS_L - max_h2s_limit)
        dens = float(res.fish_stats.get("biomass_kg", 0.0)) / max(1e-6, cfg.volume_m3)
        if dens > max_density_kg_m3:
            penalty += 1e2 + 2e2 * (dens - max_density_kg_m3)
        out = (-eco["net_margin"] + penalty, res, eco)
        cache[key] = out
        return out

    x_opt, _, n_eval = hooke_jeeves_bounded(lambda v: _eval(v)[0], x0, lo, hi, max_eval=max_eval)
    _, res_opt, eco_opt = _eval(x_opt)
    return {
        "feed_frac": float(x_opt[0]),
        "target_do": float(x_opt[1]),
        "tss_cible": float(x_opt[2]),
        "n_eval": n_eval,
        "result": res_opt,
        "economics": eco_opt,
    }
```

## `engine.py`

```python
"""Moteur unifié v2 : biologie + environnement + pilote adaptatif + compteurs exacts."""

from __future__ import annotations

import math
import time
import warnings
from dataclasses import dataclass, field, replace
from typing import Mapping

import numpy as np

from bftsim3.advisor import AdaptivePilot, CycleDiagnostic, FarmCheckInput, PilotConfig
from bftsim3.biology import BioParams, BioSystem, carbon_source
from bftsim3.chemistry import speciate_newton
from bftsim3.env import EnvParams, EnvSystem
from bftsim3.fish import CohortsL0, FishParams, nfe_by_difference
from bftsim3.solver import AdaptiveRK2
from bftsim3.states import (
    CLARIFIER_STATES, COMP, ELEMENTS, ENV_STATES, INTENSIVE_STATES,
    PARTICULATE_COD, SEDIMENT_STATES, S, tss_gMS_m3,
)

_EXEMPT_STATES: frozenset[int] = ENV_STATES | SEDIMENT_STATES | CLARIFIER_STATES | INTENSIVE_STATES
_PART_PURGE_STATES: frozenset[int] = {int(st) for st in PARTICULATE_COD if st != S.XALG} | {int(S.XMIN)}
_MOLAR_NA_OVER_CL: float = 22.98977 / 35.453


@dataclass(frozen=True)
class RunResult:
    t: np.ndarray
    y: np.ndarray
    ph: np.ndarray
    w_mean_ts: np.ndarray | None
    min_y: np.ndarray
    nan_count: int
    drift_max: Mapping[str, float]
    final_residual: Mapping[str, float]
    solver_stats: Mapping[str, int | float]
    fish_stats: Mapping[str, float]
    diagnostic: CycleDiagnostic | None
    n_purges: int
    n_exchanges: int
    n_drains: int
    elapsed_s: float
    inputs_used: Mapping[str, float | str] = field(default_factory=dict)
    closure_residual: Mapping[str, float] = field(default_factory=dict)
    action_log: tuple[dict[str, float | str], ...] = ()
    mass_injected: Mapping[str, float] = field(default_factory=dict)
    n_ts: np.ndarray | None = None       # effectif au pas de sortie
    feed_ts: np.ndarray | None = None    # aliment ingéré cumulé (g) au pas de sortie
    gas_flux: Mapping[str, np.ndarray] | None = None  # O2/DIC : prod, cons, transfert (g/m³/j)
    probiotic_ts: np.ndarray | None = None  # probiotique dans l'eau (UFC/mL) au pas de sortie
    clipped_fish_flux: Mapping[str, float] = field(default_factory=dict)  # flux poisson écrêté au plancher


def _apply_purge(
    y: np.ndarray,
    volume: float,
    tss_cible: float,
    c_conc: float,
    conv_vss: float,
    conv_ms: float,
    xmin_on: bool,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float, float]:
    tss = tss_gMS_m3(y, conv_vss, conv_ms, xmin_on)
    if tss <= tss_cible * (1.0 + 1e-12):
        return y, None, 0.0, 0.0
    # Volume purgé : le floc décanté sort concentré ×c_conc, les algues (en suspension) sortent
    # à la concentration du bassin. TSS_après = TSS_c·(1 − f·c) + TSS_alg·(1 − f) = cible.
    y_sans_alg = y.copy()
    y_sans_alg[int(S.XALG)] = 0.0
    tss_alg = max(0.0, tss - tss_gMS_m3(y_sans_alg, conv_vss, conv_ms, xmin_on))
    v_purge = volume * (tss - tss_cible) / (c_conc * (tss - tss_alg) + tss_alg)
    if v_purge <= 0.0:
        return y, None, 0.0, 0.0
    frac = v_purge / volume
    y2 = y.copy()
    # Les algues restent en suspension : elles quittent avec l'eau (facteur frac), pas
    # concentrées ×c_conc comme le floc décanté. Sinon la purge les lave à ~5× le débit.
    for i in range(S.N_STATES):
        if i in _EXEMPT_STATES:
            continue
        if i in _PART_PURGE_STATES:
            y2[i] = max(0.0, float(y[i]) * (1.0 - min(1.0, frac * c_conc)))
        else:
            y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))
    tss_after = tss_gMS_m3(y2, conv_vss, conv_ms, xmin_on)
    purged_ms_kg = max(0.0, (tss - tss_after) * volume / 1000.0)
    return y2, COMP @ ((y2 - y) * volume), v_purge, purged_ms_kg


def _apply_exchange(
    y: np.ndarray,
    volume: float,
    no3_cible: float,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float]:
    no3 = float(y[S.NO3])
    m_no3 = max(0.0, float(makeup.get(S.NO3, 0.0)))
    if no3 <= no3_cible or no3 <= m_no3:
        return y, None, 0.0
    if no3_cible < m_no3:
        raise ValueError(
            f"exchange.NO3_cible={no3_cible} < makeup NO3={m_no3} : cible inatteignable par dilution"
        )
    # Dilution vers le makeup : frac = (no3 - cible)/(no3 - makeup) tombe exactement sur la cible.
    frac = (no3 - no3_cible) / (no3 - m_no3)
    y2 = y.copy()
    for i in range(S.N_STATES):
        if i in _EXEMPT_STATES:
            continue
        y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))
    return y2, COMP @ ((y2 - y) * volume), frac * volume


def _apply_sludge_drain(
    y: np.ndarray,
    volume: float,
    target_gCOD_m2: float | None,
    target_ms_gMS_m2: float | None,
    sludge_conc_gMS_m3: float,
    conv_org: float,
    conv_vss: float,
    conv_ms: float,
    xmin_on: bool,
    makeup: Mapping[S, float],
) -> tuple[np.ndarray, np.ndarray | None, float, float]:
    depth = max(0.05, float(y[S.DEPTH]))
    xsed = float(y[S.XSED])
    xsed_min = float(y[S.XSED_MIN])

    frac_cod = 0.0
    if target_gCOD_m2 is not None and xsed > 0.0:
        load_cod_m2 = xsed * depth
        if load_cod_m2 > target_gCOD_m2 * (1.0 + 1e-12):
            frac_cod = (load_cod_m2 - target_gCOD_m2) / load_cod_m2

    frac_ms = 0.0
    if target_ms_gMS_m2 is not None:
        load_ms_m2 = (conv_org * xsed + xsed_min) * depth
        if load_ms_m2 > target_ms_gMS_m2 * (1.0 + 1e-12) and load_ms_m2 > 0.0:
            frac_ms = (load_ms_m2 - target_ms_gMS_m2) / load_ms_m2

    # La pompe/vanne aspire un mélange homogène : la fraction max satisfait les deux bornes
    frac_rem = min(1.0, max(frac_cod, frac_ms))
    if frac_rem <= 0.0:
        return y, None, 0.0, 0.0

    y2 = y.copy()
    y2[S.XSED] = max(0.0, xsed * (1.0 - frac_rem))
    y2[S.XSED_MIN] = max(0.0, xsed_min * (1.0 - frac_rem))
    cod_rem_g = (xsed - float(y2[S.XSED])) * volume
    min_rem_g = (xsed_min - float(y2[S.XSED_MIN])) * volume
    ms_rem_g = conv_org * cod_rem_g + min_rem_g

    v_drain = 0.0
    if sludge_conc_gMS_m3 > 0.0:
        v_drain = min(volume, ms_rem_g / sludge_conc_gMS_m3)
        frac = v_drain / volume
        for i in range(S.N_STATES):
            if i in _EXEMPT_STATES:
                continue
            y2[i] = max(0.0, float(y[i]) + frac * (float(makeup.get(S(i), 0.0)) - float(y[i])))

    tss_lost_g = max(
        0.0,
        tss_gMS_m3(y, conv_vss, conv_ms, xmin_on) - tss_gMS_m3(y2, conv_vss, conv_ms, xmin_on),
    ) * volume
    drained_ms_kg = (ms_rem_g + tss_lost_g) / 1000.0
    return y2, COMP @ ((y2 - y) * volume), v_drain, drained_ms_kg


def run_v2(
    *,
    duration_d: float = 180.0,
    dt_max_min: float = 15.0,
    record_min: float = 60.0,
    volume_m3: float = 100.0,
    depth_m: float = 1.2,
    t_c: float = 28.0,
    t_min_c: float = 23.0,
    t_max_c: float = 32.0,
    temp_amp_c: float = 0.0,         # amplitude diurne (°C) ; 0.0 = T° constante (historique)
    par_max: float = 150.0,
    solar_max: float = 650.0,        # W/m² : ensoleillement maximal (état S.SOLAR)
    sunrise_h: float = 6.0,          # heure civile du lever (S.HOUR reste l'heure civile)
    day_length_h: float = 12.0,
    init: Mapping[S, float] | None = None,
    bio_params: BioParams | None = None,
    env_params: EnvParams | None = None,
    fish_params: FishParams | None = None,
    pilot_cfg: PilotConfig | None = None,
    n_fish: float = 5600.0,            # défaut 5600 -> ~26 kg/m³ à 180 j (477 g, survie 96 %)
    w0_g: float = 10.0,                # défaut 10 g ; FCR >= 0.93 pour 10-100 g en 180 j
    purge_tss_cible: float | None = 550.0,
    purge_c_conc: float = 4.5,
    purge_interval_d: float = 1.0,
    exchange_no3_cible: float | None = None,
    exchange_interval_d: float = 7.0,
    sludge_target_gCOD_m2: float | None = None,  # cible organique historique (g COD/m²)
    sludge_target_ms_gMS_m2: float | None = None,  # cible totale organique + minéral (g MS/m²)
    sludge_interval_d: float = 7.0,
    sludge_conc_gMS_m3: float = 20000.0,
    makeup: Mapping[S, float] | None = None,
    outages: tuple[tuple[float, float, float], ...] = (),
    sae_kgO2_kWh: float = 1.60,
    floc_seed_on: bool = True,
    floc_seed_target: float = 500.0,
    floc_seed_threshold: float = 200.0,
    # 1e-4 / 1e-7 : 2,7x plus rapide que l'ancien 1e-5 / 1e-8, écart relatif <= 1,5e-5 sur
    # poids, FCR, survie, O2 min, NO3 et kWh (scénario standard 180 j). Le pas est limité par
    # SMEL (mélasse consommée en ~5 min) : une tolérance plus fine ne fait que multiplier les pas.
    solver_rtol: float = 1.0e-4,
    solver_atol: float = 1.0e-7,
    carbon_interval_d: float = 1.0,
    # Protections fermes réelles (neutres par défaut = rétrocompatibilité exacte)
    salt_no2_cible_ratio: float | None = None,  # ex. 8.0 -> maintient Cl-/NO2- >= 8 via NaCl
    salt_no2_trigger: float = 1.0,              # mg N/L : seuil NO2 déclenchant le salage
    po4_min_cible: float | None = None,         # ex. 0.05 mg P/L : seuil déclenchement apport P
    po4_dose_target: float = 0.30,              # mg P/L : cible de remontée après apport P
    farm_checks: FarmCheckInput | None = None,  # observations terrain à auditer dans le diagnostic
) -> RunResult:
    t0_wall = time.perf_counter()
    if duration_d <= 0.0 or dt_max_min <= 0.0 or record_min < dt_max_min or volume_m3 <= 0.0 or depth_m <= 0.0:
        raise ValueError("Paramètres géométriques ou temporels invalides")
    if not (0.0 <= sunrise_h < 24.0) or not (0.0 < day_length_h <= 24.0):
        raise ValueError("sunrise_h doit être dans [0, 24[ et day_length_h dans ]0, 24]")
    if t_min_c >= t_max_c:
        raise ValueError("t_min_c >= t_max_c")
    if not (t_min_c <= t_c <= t_max_c):
        raise ValueError(
            f"t_c={t_c:.1f}°C hors bornes du scénario [{t_min_c}, {t_max_c}] °C"
        )
    if temp_amp_c < 0.0:
        raise ValueError("temp_amp_c doit être >= 0")

    dt_split = dt_max_min / 1440.0
    record_d = record_min / 1440.0
    n_records = int(round(duration_d / record_d))
    if abs(n_records * record_d - duration_d) > 1e-9:
        raise ValueError(f"duration_d ({duration_d}) non multiple de record_min ({record_min})")
    n_split_per_rec = max(1, math.ceil(record_d / dt_split - 1e-12))
    dt_macro = record_d / n_split_per_rec

    bp = replace(bio_params) if bio_params is not None else BioParams()
    if env_params is None:
        ep = EnvParams(
            k_La_20=bp.k_La_20, theta_aer=bp.theta_aer, alpha_aer=bp.alpha_aer,
            alpha_tss_k=bp.alpha_tss_k, conv_COD_VSS=bp.conv_COD_VSS,
            conv_COD_MS=bp.conv_COD_MS, xmin_on=bp.xmin_on,
        )
    else:
        ep = replace(
            env_params,
            k_La_20=bp.k_La_20, theta_aer=bp.theta_aer, alpha_aer=bp.alpha_aer,
            alpha_tss_k=bp.alpha_tss_k, conv_COD_VSS=bp.conv_COD_VSS,
            conv_COD_MS=bp.conv_COD_MS, xmin_on=bp.xmin_on,
        )
    fp = replace(fish_params) if fish_params is not None else FishParams()
    if fp.xmin_on != bp.xmin_on:
        raise ValueError(f"xmin_on incohérent entre BioParams ({bp.xmin_on}) et FishParams ({fp.xmin_on})")

    bio = BioSystem(bp)
    env = EnvSystem(ep)
    idx_alk_dose = bio.names.index("alk_dose")
    idx_carb_dose = bio.names.index("carbon_dose")
    idx_carb_dose_xs = bio.names.index("carbon_dose_xs")
    idx_gas = np.array([bio.names.index(n) for n in
                        ("otr", "o2_degas", "co2_strip", "co2_absorb")])
    src = carbon_source(bp.carbon_source)

    fish = CohortsL0(fp, n_fish, w0_g, volume_m3) if n_fish > 0 else None
    # Même défaut que ScenarioConfig (CLI, tableau de bord) : pilote actif.
    pilot = AdaptivePilot(pilot_cfg if pilot_cfg is not None else PilotConfig(), bp)
    pilot.reset()

    y = np.zeros(S.N_STATES, dtype=float)
    defaults = {
        S.TAN: 0.5, S.NO2: 0.1, S.NO3: 5.0, S.O2: 6.0, S.ALK: 4.0, S.DIC: 48.0,
        S.XH: 425.0, S.XS: 110.0, S.XALG: 35.0, S.XAOB: 10.0, S.XNOB: 10.0, S.XEPS: 140.0, S.PO4: 1.0,
        S.SO4: 20.0 * (32.065 / 96.06), S.DFLOC: 200.0, S.DEPTH: depth_m,
        S.HOUR: 6.0, S.TEMP: t_c, S.TAIR: t_c - 2.0, S.WIND: 1.0, S.AER_MULT: 1.0,
    }
    for st, val in defaults.items():
        y[int(st)] = float(val)
    for st, val in (init or {}).items():
        y[int(st)] = float(val)
    seed0_ms_kg = 0.0
    org0_before = 0.0
    if floc_seed_on:
        conv0 = bp.conv_COD_VSS if bp.xmin_on else bp.conv_COD_MS
        org0 = conv0 * sum(max(0.0, float(y[int(s)])) for s in (S.XH, S.XS, S.XALG, S.XEPS))
        if org0 < floc_seed_target:
            y[int(S.XH)] = float(y[int(S.XH)]) + (floc_seed_target - org0) / max(1e-9, conv0)
            seed0_ms_kg = (floc_seed_target - org0) * volume_m3 / 1000.0
            org0_before = org0

    def _with_env(vec: np.ndarray, t_days: float) -> np.ndarray:
        out = vec.copy()
        hr = (6.0 + t_days * 24.0) % 24.0
        phase = (hr - sunrise_h) % 24.0
        out[S.DEPTH] = depth_m
        out[S.HOUR] = hr
        if temp_amp_c > 0.0:
            tc_now = t_c - 0.5 * temp_amp_c * math.cos(2.0 * math.pi * phase / 24.0)
            out[S.TEMP] = min(t_max_c, max(t_min_c, tc_now))
            out[S.TAIR] = out[S.TEMP] - 2.0 + 3.0 * math.sin(2.0 * math.pi * max(0.0, phase) / 24.0)
        else:
            out[S.TEMP] = t_c
        if 0.0 < phase < day_length_h:
            s_wave = math.sin(math.pi * phase / day_length_h)
            out[S.PAR] = par_max * s_wave
            out[S.SOLAR] = solar_max * s_wave
        else:
            out[S.PAR] = 0.0
            out[S.SOLAR] = 0.0
        mult = 1.0
        for s_d, e_d, m in outages:
            if s_d <= t_days < e_d:
                mult = min(mult, m)
        out[S.AER_MULT] = mult
        return out

    y = _with_env(y, 0.0)
    y0 = y.copy()
    inv0 = COMP @ (y0 * volume_m3)

    if purge_tss_cible is not None and purge_c_conc > 0.0:
        tss0 = tss_gMS_m3(y0, bp.conv_COD_VSS, bp.conv_COD_MS, bp.xmin_on)
        frac = max(0.0, 1.0 - purge_tss_cible / max(1e-9, tss0)) / purge_c_conc
        if frac >= 1.0:
            warnings.warn(
                f"purge_c_conc={purge_c_conc} : purge non conservatrice à TSS={tss0:.0f} "
                f"(cible={purge_tss_cible}, fraction={frac:.2f}). Augmenter purge_c_conc ou la cible.",
                RuntimeWarning, stacklevel=2,
            )

    ext_acc = np.zeros(len(ELEMENTS), dtype=float)
    pools_acc = np.zeros(len(ELEMENTS), dtype=float)
    closure_acc = np.zeros(len(ELEMENTS), dtype=float)
    aer_acc = np.zeros(len(ELEMENTS), dtype=float)
    clip_acc = np.zeros(len(ELEMENTS), dtype=float)
    ex_vec = np.zeros(S.N_STATES, dtype=float)

    alk_dose_eq = 0.0
    carb_dose_g = 0.0
    carb_pulse_g = 0.0
    kwh_aer = 0.0
    water_used_m3 = 0.0
    purged_water_m3 = 0.0
    exchanged_water_m3 = 0.0
    purged_ms_kg = 0.0
    drained_ms_kg = 0.0
    salt_added_kg = 0.0
    po4_added_gP = 0.0
    floc_added_ms_kg = seed0_ms_kg
    n_floc_added = int(seed0_ms_kg > 0.0)
    action_log: list[dict[str, float | str]] = []
    if seed0_ms_kg > 0.0:
        action_log.append({
            "t_d": 0.0, "kind": "floc_seed",
            "amount_ms": seed0_ms_kg,
            "floc_ms_before": org0_before,
        })
    carb_rec0 = 0.0
    tan_load_acc = 0.0
    next_carbon = carbon_interval_d if carbon_interval_d > 1.0 else 0.0
    next_probiotic = 0.0
    if bp.probiotic_interval_d > 0.0:
        bp.probiotic_cfu_ml = bp.probiotic_ref_cfu
    elif bp.probiotic_cfu_ml > bp.probiotic_ref_cfu:
        warnings.warn(
            f"probiotic_cfu_ml={bp.probiotic_cfu_ml:.0e} constant sans programme : "
            "effet probiotique permanent", RuntimeWarning, stacklevel=2)

    def _kla_eff_d(vec: np.ndarray) -> float:
        o2 = max(0.0, float(vec[S.O2]))
        tc_now = float(vec[S.TEMP])
        tss = tss_gMS_m3(vec, bp.conv_COD_VSS, bp.conv_COD_MS, bp.xmin_on)
        kla_boost = 1.0 + bp.kla_boost_max * max(0.0, 1.0 - o2 / bp.DO_cible) if bp.DO_cible > 0.0 else 1.0
        return (24.0 * bp.k_La_20 * (bp.theta_aer ** (tc_now - 20.0))
                * bp.alpha_aer * math.exp(-bp.alpha_tss_k * tss)
                * kla_boost * max(0.0, float(vec[S.AER_MULT])))

    def _aeration_kw(vec: np.ndarray) -> float:
        """Puissance soufflante en conditions standard (SOTR, 20 °C, eau claire, 9,09 mg/L).

        Majorant volontaire : ignore la température, alpha et l'effet des TSS.
        """
        mult = max(0.0, float(vec[S.AER_MULT]))
        if mult <= 0.0:
            return 0.0
        o2 = max(0.0, float(vec[S.O2]))
        kla_boost = 1.0 + bp.kla_boost_max * max(0.0, 1.0 - o2 / bp.DO_cible) if bp.DO_cible > 0.0 else 1.0
        sotr_kg_h = bp.k_La_20 * kla_boost * mult * 9.09 * volume_m3 * 1e-3
        return sotr_kg_h / max(1e-6, sae_kgO2_kWh)

    def _gas_flux(vec: np.ndarray, ex: np.ndarray) -> dict[str, float]:
        rb = bio.rates(vec)
        re = env.rates(vec, _kla_eff_d(vec))
        i_o2, i_dic = int(S.O2), int(S.DIC)
        c_o2 = bio.nu_T[i_o2] * rb
        c_dic = bio.nu_T[i_dic] * rb
        o2_aer = float(c_o2[idx_gas[:2]].sum())
        dic_gas = float(c_dic[idx_gas[2:]].sum())
        c_o2[idx_gas] = 0.0
        c_dic[idx_gas] = 0.0
        c_o2 = np.concatenate((c_o2, env.nu_T[i_o2] * re, [ex[i_o2]]))
        c_dic = np.concatenate((c_dic, env.nu_T[i_dic] * re, [ex[i_dic]]))
        return {
            "o2_prod": float(c_o2[c_o2 > 0.0].sum()),
            "o2_cons": float(-c_o2[c_o2 < 0.0].sum()),
            "o2_aer": o2_aer,
            "dic_prod": float(c_dic[c_dic > 0.0].sum()),
            "dic_cons": float(-c_dic[c_dic < 0.0].sum()),
            "dic_gas": dic_gas,
        }

    def _clip(yy: np.ndarray) -> np.ndarray:
        return np.where((ex_vec < 0.0) & (yy <= 1e-12), 0.0, ex_vec)

    def observe(yb: np.ndarray, yp: np.ndarray, dt: float) -> None:
        nonlocal aer_acc, alk_dose_eq, carb_dose_g, kwh_aer, clip_acc
        rb_b, rb_p = bio.rates(yb), bio.rates(yp)
        re_b, re_p = env.rates(yb, _kla_eff_d(yb)), env.rates(yp, _kla_eff_d(yp))
        eb = bio.external_flux(rb_b) + env.external_flux(re_b)
        ep_ = bio.external_flux(rb_p) + env.external_flux(re_p)
        aer_acc += COMP @ (0.5 * dt * (eb + ep_) * volume_m3)
        alk_dose_eq += 0.5 * dt * (float(rb_b[idx_alk_dose]) + float(rb_p[idx_alk_dose])) * volume_m3
        carb_dose_g += 0.5 * dt * (float(rb_b[idx_carb_dose]) + float(rb_p[idx_carb_dose])
                                   + float(rb_b[idx_carb_dose_xs]) + float(rb_p[idx_carb_dose_xs])) * volume_m3
        kwh_aer += 0.5 * (_aeration_kw(yb) + _aeration_kw(yp)) * dt * 24.0
        lost = 0.5 * ((ex_vec - _clip(yb)) + (ex_vec - _clip(yp)))
        clip_acc += COMP @ (lost * dt * volume_m3)

    def _rhs(yy: np.ndarray) -> np.ndarray:
        return bio.rhs(yy) + env.rhs(yy, _kla_eff_d(yy)) + _clip(yy)

    solver = AdaptiveRK2(
        _rhs,
        fallback=lambda yy, dt: (yy, 1.0),
        dt_max_d=dt_macro,
        rtol=solver_rtol,
        atol=solver_atol,
        observer=observe,
    )

    ts = [0.0]
    ys = [y.copy()]
    ex0 = fish.exchange(y, dt_macro).rates if fish is not None else np.zeros(S.N_STATES)
    gas_ts = {k: [v] for k, v in _gas_flux(y, ex0).items()}
    w_ts = [fish.W] if fish is not None else None
    n_ts = [fish.N] if fish is not None else None
    feed_ts = [fish.feed_eaten_g] if fish is not None else None
    prob_ts = [bp.probiotic_cfu_ml]
    min_y = y.copy()
    nan_count = 0
    drift_max = np.zeros(len(ELEMENTS), dtype=float)
    n_purges = n_exch = n_drains = 0
    next_purge = (purge_interval_d if purge_tss_cible is not None and purge_c_conc > 0.0
                  else float("inf"))
    next_exch = exchange_interval_d if exchange_no3_cible is not None else float("inf")
    drain_enabled = (sludge_target_gCOD_m2 is not None) or (sludge_target_ms_gMS_m2 is not None)
    next_drain = sludge_interval_d if drain_enabled else float("inf")
    mk = makeup or {S.ALK: 2.0, S.O2: 7.0, S.DIC: 10.0, S.NO3: 0.5, S.SO4: 0.0}
    conv_org = bp.conv_COD_VSS if bp.xmin_on else bp.conv_COD_MS

    step_idx = 0
    for rec in range(1, n_records + 1):
        for _ in range(n_split_per_rec):
            t_sub = step_idx * dt_macro
            step_idx += 1
            y = _with_env(y, t_sub)
            bio.clear_cache()
            env.clear_cache()

            advice = pilot.step_advice(y, fish, volume_m3)
            if pilot.cfg.enabled:
                fp.feed_frac = advice["feed_frac"]
                bp.DO_cible = advice["do_cible"]

            if bp.probiotic_interval_d > 0.0 and t_sub + 1e-12 >= next_probiotic:
                bp.probiotic_cfu_ml = bp.probiotic_dose_cfu_ml
                action_log.append({
                    "t_d": t_sub, "kind": "probiotic",
                    "amount_cfu_ml": bp.probiotic_dose_cfu_ml,
                })
                next_probiotic += bp.probiotic_interval_d
            if bp.probiotic_interval_d > 0.0:
                bp.probiotic_cfu_ml = max(
                    bp.probiotic_ref_cfu,
                    bp.probiotic_cfu_ml * 0.5 ** (dt_macro / max(1e-9, bp.probiotic_half_life_d)),
                )
            if fish is not None:
                # Efficacité 0..1 : log10 du niveau au-dessus du fond, rapporté à la dose pleine.
                span = math.log10(max(bp.probiotic_dose_cfu_ml, 10.0 * bp.probiotic_ref_cfu)
                                  / max(1.0, bp.probiotic_ref_cfu))
                fish.probiotic_eff = min(1.0, max(0.0, math.log10(
                    max(bp.probiotic_cfu_ml, 1.0) / max(1.0, bp.probiotic_ref_cfu)) / span))

            if fish is not None:
                fex = fish.exchange(y, dt_macro)
                ex_vec = fex.rates
                load = fex.tan_load_gN_m3_d * advice["carbon_scale"]
                bio.set_fish_tan_load(load if carbon_interval_d <= 1.0 else 0.0)
            else:
                fex = None
                ex_vec = np.zeros(S.N_STATES, dtype=float)
                bio.set_fish_tan_load(0.0)

            n_sub = 1
            if fish is not None:
                o2_now = float(y[S.O2])
                if o2_now > 0.0:
                    net_o2 = float(bio.rhs(y)[S.O2] + env.rhs(y, _kla_eff_d(y))[S.O2]
                                   + ex_vec[S.O2])
                    if net_o2 < -1e-12:
                        dt_safe = 0.5 * o2_now / (-net_o2)
                        n_sub = int(min(96, max(1, math.ceil(dt_macro / max(dt_safe, 1e-9)))))
            dt_sub = dt_macro / n_sub

            def fallback(yy: np.ndarray, dtt: float) -> tuple[np.ndarray, float]:
                nonlocal aer_acc, alk_dose_eq, carb_dose_g, kwh_aer, clip_acc
                rb = bio.rates(yy)
                re = env.rates(yy, _kla_eff_d(yy))
                eff_ex = _clip(yy)
                dydt = (bio.nu_T @ rb) + (env.nu_T @ re) + eff_ex
                cons = np.maximum(0.0, -dydt)
                alpha = 1.0
                for i, u in enumerate(cons):
                    if u > 0.0 and u * dtt > yy[i]:
                        alpha = min(alpha, yy[i] / (u * dtt))
                alpha = max(0.0, min(1.0, alpha))
                eflux = bio.external_flux(rb) + env.external_flux(re)
                aer_acc += COMP @ (alpha * dtt * eflux * volume_m3)
                clip_acc += COMP @ (alpha * dtt * (ex_vec - eff_ex) * volume_m3)
                alk_dose_eq += alpha * dtt * float(rb[idx_alk_dose]) * volume_m3
                carb_dose_g += alpha * dtt * (float(rb[idx_carb_dose])
                                              + float(rb[idx_carb_dose_xs])) * volume_m3
                kwh_aer += _aeration_kw(yy) * alpha * dtt * 24.0
                return np.maximum(yy + alpha * dtt * dydt, 0.0), alpha

            for _sub in range(n_sub):
                if _sub > 0:
                    y = _with_env(y, t_sub + _sub * dt_sub)
                bio.clear_cache()
                env.clear_cache()
                if fish is not None:
                    fex = fish.exchange(y, dt_sub)
                    ex_vec = fex.rates
                    if carbon_interval_d <= 1.0:
                        bio.set_fish_tan_load(fex.tan_load_gN_m3_d * advice["carbon_scale"])
                solver.fallback = fallback
                y = solver.advance(y, dt_sub)
                if not np.all(np.isfinite(y)):
                    nan_count += 1
                    break

                dt_eff = dt_sub * solver.last_frac
                if ep.evap_rate_d > 0.0:
                    water_used_m3 += ep.evap_rate_d * volume_m3 * dt_eff

                if fex is not None:
                    if carbon_interval_d > 1.0:
                        tan_load_acc += fex.tan_load_gN_m3_d * advice["carbon_scale"] * dt_eff
                    pools_acc += (fex.fish_body + fex.solids) * dt_eff
                    ext_acc += fex.feed_ext * dt_eff
                    closure_acc += fex.closure * dt_eff
                    fish.advance(dt_eff)

            if nan_count > 0:
                break

            t_next = step_idx * dt_macro
            if carbon_interval_d > 1.0 and t_next + 1e-12 >= next_carbon:
                dvec, cod = bio.carbon_pulse(y, tan_load_acc, 1.0)
                y = y + dvec
                ext_acc += COMP @ (dvec * volume_m3)
                carb_pulse_g += cod * volume_m3
                if cod > 0.0:
                    action_log.append({
                        "t_d": t_next, "kind": "carbon", "amount_gCOD": cod * volume_m3,
                        "source": src.key, "amount_product_g": cod * volume_m3 / src.g_cod_per_g,
                    })
                tan_load_acc = 0.0
                next_carbon += carbon_interval_d

            if purge_tss_cible is not None and t_next + 1e-12 >= next_purge:
                y, d_el, v_w, p_ms = _apply_purge(
                    y, volume_m3, purge_tss_cible, purge_c_conc,
                    bp.conv_COD_VSS, bp.conv_COD_MS, bp.xmin_on, mk,
                )
                if d_el is not None:
                    ext_acc += d_el
                    water_used_m3 += v_w
                    purged_water_m3 += v_w
                    purged_ms_kg += p_ms
                    n_purges += 1
                next_purge += purge_interval_d

            if exchange_no3_cible is not None and t_next + 1e-12 >= next_exch:
                y, d_el, v_w = _apply_exchange(y, volume_m3, exchange_no3_cible, mk)
                if d_el is not None:
                    ext_acc += d_el
                    water_used_m3 += v_w
                    exchanged_water_m3 += v_w
                    n_exch += 1
                next_exch += exchange_interval_d

            if drain_enabled and t_next + 1e-12 >= next_drain:
                y, d_el, v_w, d_ms = _apply_sludge_drain(
                    y, volume_m3, sludge_target_gCOD_m2, sludge_target_ms_gMS_m2,
                    sludge_conc_gMS_m3, conv_org, bp.conv_COD_VSS, bp.conv_COD_MS,
                    bp.xmin_on, mk,
                )
                if d_el is not None:
                    ext_acc += d_el
                    water_used_m3 += v_w
                    drained_ms_kg += d_ms
                    n_drains += 1
                next_drain += sludge_interval_d

            if salt_no2_cible_ratio is not None and float(y[S.NO2]) > salt_no2_trigger:
                cl_target = salt_no2_cible_ratio * float(y[S.NO2])
                cl_now = float(y[S.CL]) if float(y[S.CL]) > 0.0 else 0.55 * max(0.0, float(y[S.SAL]))
                if cl_target > cl_now:
                    d_cl = cl_target - cl_now
                    d_nacl_g_m3 = d_cl * (1.0 + _MOLAR_NA_OVER_CL)
                    # Repart du chlorure effectif (CL, ou 0,55 x SAL si CL n'est pas suivi) :
                    # sinon la part issue de la salinité était perdue au premier salage.
                    y[S.CL] = cl_now + d_cl
                    y[S.SAL] = float(y[S.SAL]) + d_nacl_g_m3
                    nacl_kg = d_nacl_g_m3 * volume_m3 / 1000.0
                    salt_added_kg += nacl_kg
                    action_log.append({"t_d": t_next, "kind": "salt", "amount_kg": nacl_kg})

            if po4_min_cible is not None and float(y[S.PO4]) < po4_min_cible:
                d_po4 = max(0.0, po4_dose_target - float(y[S.PO4]))
                if d_po4 > 0.0:
                    dvec_p = np.zeros(S.N_STATES, dtype=float)
                    dvec_p[S.PO4] = d_po4
                    y = y + dvec_p
                    ext_acc += COMP @ (dvec_p * volume_m3)
                    dp_g = d_po4 * volume_m3
                    po4_added_gP += dp_g
                    action_log.append({"t_d": t_next, "kind": "po4_dose", "amount_gP": dp_g})

            if floc_seed_on and t_next <= bp.floc_seed_startup_d:
                org_ms = conv_org * sum(
                    max(0.0, float(y[int(s)])) for s in (S.XH, S.XS, S.XALG, S.XEPS)
                )
                if org_ms < floc_seed_threshold:
                    d_cod = (floc_seed_target - org_ms) / max(1e-9, conv_org)
                    dvec = np.zeros(S.N_STATES, dtype=float)
                    dvec[S.XH] = d_cod
                    y = y + dvec
                    ext_acc += COMP @ (dvec * volume_m3)
                    floc_added_ms_kg += (floc_seed_target - org_ms) * volume_m3 / 1000.0
                    n_floc_added += 1
                    action_log.append({
                        "t_d": t_next, "kind": "floc_seed",
                        "amount_ms": (floc_seed_target - org_ms) * volume_m3 / 1000.0,
                        "floc_ms_before": org_ms,
                    })

            y = _with_env(y, t_next)
            min_y = np.minimum(min_y, y)
            water_change = COMP @ ((y - y0) * volume_m3)
            res_vec = water_change + pools_acc + closure_acc - aer_acc - ext_acc + clip_acc
            floor = np.maximum(np.maximum(np.abs(inv0), np.abs(aer_acc) + np.abs(ext_acc)), 1.0)
            drift_max = np.maximum(drift_max, np.abs(res_vec) / floor)

        if nan_count > 0:
            break
        if carbon_interval_d <= 1.0:
            carb_rec = carb_dose_g - carb_rec0
            if carb_rec > 1e-9:
                action_log.append({
                    "t_d": rec * record_d, "kind": "carbon", "amount_gCOD": carb_rec,
                    "source": src.key, "amount_product_g": carb_rec / src.g_cod_per_g,
                })
            carb_rec0 = carb_dose_g
        ts.append(rec * record_d)
        ys.append(y.copy())
        prob_ts.append(bp.probiotic_cfu_ml)
        for k, v in _gas_flux(y, ex_vec).items():
            gas_ts[k].append(v)
        if w_ts is not None and fish is not None:
            w_ts.append(fish.W)
            n_ts.append(fish.N)
            feed_ts.append(fish.feed_eaten_g)

    y_arr = np.asarray(ys, dtype=float)
    ph_arr = np.array([
        speciate_newton(yk[S.ALK], yk[S.DIC], yk[S.TEMP],
                        sal_ppt=yk[S.SAL] * 1e-3, po4_gP_m3=yk[S.PO4], borate=True).ph
        for yk in y_arr
    ])
    water_change = COMP @ ((y - y0) * volume_m3)
    final_res = water_change + pools_acc + closure_acc - aer_acc - ext_acc + clip_acc

    fish_stats: dict[str, float] = {}
    if fish is not None:
        bio_kg = fish.N * fish.W / 1000.0
        gain_kg = (fish.N * fish.W - fish.N0 * fish.W0) / 1000.0
        dead_kg = fish.dead_g / 1000.0
        bio_gain_kg = gain_kg + dead_kg
        feed_kg = fish.feed_eaten_g / 1000.0
        ration_kg = fish.feed_ration_g / 1000.0
        fp = fish.p
        feed_last = fish.feed_last
        if feed_last is not None:
            ge_kj = feed_last.ge_kj_g()
            de_calc_kj = feed_last.de_calc_kj_g()
            ne_kj = feed_last.ne_kj_g(fp)
            de_stored = feed_last.DE
        else:
            fat_p, carb_p = fp.fat_pellet, fp.carb_pellet
            cp_p = fish.cp_last
            if carb_p < 0.0:
                carb_p = nfe_by_difference(cp_p, fat_p, fp.f_ash_feed,
                                           fp.fiber_pellet, fp.moisture_pellet)
            ge_kj = 23.6 * cp_p + 39.5 * fat_p + 17.2 * carb_p
            de_calc_kj = (23.6 * fp.ADC_P_pellet * cp_p
                          + 39.5 * fp.ADC_Fat_pellet * fat_p
                          + 17.2 * fp.ADC_Carb_pellet * carb_p)
            starch_p = fp.starch_frac_nfe * carb_p
            ne_kj = (fp.ne_cp * fp.ADC_P_pellet * cp_p
                     + fp.ne_fat * fp.ADC_Fat_pellet * fat_p
                     + fp.ne_starch * fp.ADC_Starch * starch_p
                     + fp.ne_nsp * fp.ADC_NSP * (carb_p - starch_p))
            de_stored = fp.DE_pellet_sp
        de_eff = de_calc_kj if fp.ne_on else de_stored
        adc_p_eff = feed_last.ADC_P if feed_last is not None else fp.ADC_P_pellet
        dp_de = 1000.0 * fish.cp_last * adc_p_eff / max(1e-9, de_eff)
        ed_inc_fin = fp.ed_inc_const if fp.ed_inc_const > 0.0 else fp.a_ED + 2.0 * fp.b_ED * fish.W
        ed_gain_kj = 23.6 * fp.PD_fish + 39.5 * fp.PL_fish
        fish_stats = {
            "n_fish": fish.N,
            "w_mean_g": fish.W,
            "biomass_kg": bio_kg,
            "survival_pct": 100.0 * fish.N / fish.N0,
            "feed_kg": feed_kg,
            "feed_nominal_kg": ration_kg,
            "grazed_ms_kg": fish.grazed_ms_g / 1000.0,
            "de_pellet_mj": fish.de_pellet_kj / 1000.0,
            "de_floc_mj": fish.de_floc_kj / 1000.0,
            "dead_kg": dead_kg,
            "fcr_bio": feed_kg / bio_gain_kg if bio_gain_kg > 1e-9 else float("nan"),
            "fcr_eaten": feed_kg / gain_kg if gain_kg > 1e-9 else float("nan"),
            "fcr_nominal": ration_kg / gain_kg if gain_kg > 1e-9 else float("nan"),
            "cp_feed_pct": 100.0 * fish.cp_last,
            "cp_feed_mean_pct": 100.0 * fish.cp_feed_mean,
            "cp_plateau_pct": 100.0 * fish.cp_plateau_mean,
            "plateau_gap_pct": 100.0 * (fish.cp_plateau_mean - fish.cp_feed_mean),
            "de_mj_kg": de_eff,
            "dp_de_g_mj": dp_de,
            "ed_inc_kj_g": ed_inc_fin,
            "n_excr_mg_kg08_d": (1000.0 * fish.n_excr_g / max(1e-9, fish._w08_days)
                                 * 1000.0 ** fp.b_e),
            "ed_gain_expected_kj_g": ed_gain_kj,
            "ed_inc_gap_pct": 100.0 * (ed_inc_fin / ed_gain_kj - 1.0),
            "maint_kj_kg08_d": (1000.0 ** fp.b_e) * fp.a_E,
            "maint_real_kj_kg08_d": (fish.maint_kj / max(1e-9, fish._w08_days)
                                     * 1000.0 ** fp.b_e),
            "ge_mj_kg": ge_kj,
            "de_calc_mj_kg": de_calc_kj,
            "ne_mj_kg": ne_kj,
            "fhp_kj_kg08_d": fp.fhp_ref,
            "ne_on": float(fp.ne_on),
            "probiotic_saved_fish": fish.probiotic_saved,
            "probiotic_uia_protection": fp.probiotic_uia_protection,
        }

    diag = pilot.summarize(fish_stats, y, farm_checks) if fish is not None else None
    inputs: dict[str, float | str] = {
        "smel_g": max(0.0, carb_dose_g + carb_pulse_g),
        "carbon_product_g": max(0.0, carb_dose_g + carb_pulse_g) / src.g_cod_per_g,
        "carbon_source": src.key,
        "alk_eq": max(0.0, alk_dose_eq),
        "kwh_aer": kwh_aer,
        "water_m3": water_used_m3,
        "purged_water_m3": purged_water_m3,
        "exchanged_water_m3": exchanged_water_m3,
        "purged_ms_kg": purged_ms_kg,
        "drained_ms_kg": drained_ms_kg,
        "salt_added_kg": salt_added_kg,
        "po4_added_gP": po4_added_gP,
        "floc_added_ms_kg": floc_added_ms_kg,
        "n_floc_added": float(n_floc_added),
    }
    if fish is not None:
        for name, g in fish.ration_by_feed.items():
            inputs[f"feed_kg::{name}"] = g / 1000.0
        for name, g in fish.eaten_by_feed.items():
            inputs[f"feed_eaten_kg::{name}"] = g / 1000.0
    return RunResult(
        t=np.asarray(ts, dtype=float),
        y=y_arr,
        ph=ph_arr,
        w_mean_ts=np.asarray(w_ts, dtype=float) if w_ts is not None else None,
        min_y=min_y,
        nan_count=nan_count,
        drift_max={e: float(drift_max[i]) for i, e in enumerate(ELEMENTS)},
        final_residual={e: float(final_res[i]) for i, e in enumerate(ELEMENTS)},
        solver_stats=dict(solver.stats),
        fish_stats=fish_stats,
        diagnostic=diag,
        n_purges=n_purges,
        n_exchanges=n_exch,
        n_drains=n_drains,
        elapsed_s=time.perf_counter() - t0_wall,
        inputs_used=inputs,
        closure_residual={e: float(closure_acc[i]) for i, e in enumerate(ELEMENTS)},
        action_log=tuple(action_log),
        mass_injected={e: float(ext_acc[i]) for i, e in enumerate(ELEMENTS)},
        n_ts=np.asarray(n_ts, dtype=float) if n_ts is not None else None,
        feed_ts=np.asarray(feed_ts, dtype=float) if feed_ts is not None else None,
        gas_flux={k: np.asarray(v, dtype=float) for k, v in gas_ts.items()},
        probiotic_ts=np.asarray(prob_ts, dtype=float),
        clipped_fish_flux={e: float(clip_acc[i]) for i, e in enumerate(ELEMENTS)},
    )
```

## `env.py`

```python
"""Modules environnementaux v2 : sédimentation/H2S, décanteur, évaporation (T_eau fixe)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from bftsim3.chemistry import pka_h2s, speciate_newton
from bftsim3.states import S, CompiledReaction, compile_reaction, tss_gMS_m3


@dataclass
class EnvParams:
    # Sédimentation & diagenèse benthique
    sedimentation_on: bool = True
    v_settle_m_d: float = 0.25       # chute nette en bassin brassé (floc maintenu en suspension)
    r_settle_min: float = 1.5
    beta_min: float = 0.5
    k_sed_min: float = 0.05
    K_O2_sed: float = 0.50
    theta_sed: float = 1.07
    T_ref_sed: float = 28.0
    L_aer_gCOD_m2: float = 60.0
    k_sed_denit: float = 0.05
    f_sed_denit: float = 0.35         # facteur empirique de la dénitrification benthique (ex-magic number)
    K_NO3_sed: float = 0.50
    k_sed_ferm: float = 0.02
    k_resusp: float = 0.10
    k_La_crit: float = 3.0            # 1/h
    # Cycle du soufre (H2S)
    h2s_dyn_on: bool = True
    k_sed_so4: float = 0.04
    K_SO4_sed: float = 5.0
    k_h2s_ox: float = 10.0
    K_O2_h2s: float = 0.20
    f_H2S_O2: float = 0.85
    # Décanteur couplé (clarifier)
    clarifier_on: bool = False
    k_clar_d: float = 2.0
    eta_trap: float = 0.65
    k_ras_d: float = 0.50
    q_clar_den: float = 0.15
    K_NO3_clar: float = 0.50
    K_S_clar: float = 20.0
    b_clar: float = 0.25
    f_XI_clar: float = 0.20
    # Évaporation & appoint constant (sans thermique)
    evap_rate_d: float = 0.0
    makeup_sal: float = 0.0
    makeup_cl: float = 0.0
    makeup_alk: float = 0.0
    makeup_no3: float = 0.0
    makeup_dic: float = 0.0
    makeup_o2: float = 0.0
    makeup_po4: float = 0.0
    # Partage TSS/aération
    k_La_20: float = 4.5
    theta_aer: float = 1.024
    alpha_aer: float = 0.85
    alpha_tss_k: float = 7.71e-5
    conv_COD_VSS: float = 1.0 / 1.42
    conv_COD_MS: float = 0.873
    xmin_on: bool = True


class EnvSystem:
    """Système environnemental vectorisé, fermé à 1e-12 sur les 6 éléments."""

    def __init__(self, params: EnvParams) -> None:
        self.p = params
        closes_min = {"N": S.TAN, "COD": S.O2, "charge": S.ALK, "C": S.DIC, "P": S.PO4}
        closes_sed_den = {"COD": S.XSED, "N": S.TAN, "C": S.DIC, "charge": S.ALK, "P": S.PO4}
        closes_clar_den = {"COD": S.CXS, "N": S.TAN, "C": S.DIC, "charge": S.ALK, "P": S.PO4}

        specs: list[tuple[str, CompiledReaction]] = [
            # Sédimentation / resuspension
            ("sed_settle_xs", compile_reaction("sed_settle_xs", {S.XS: -1.0, S.XSED: 1.0}, {}, (S.XS,))),
            ("sed_settle_xmin", compile_reaction("sed_settle_xmin", {S.XMIN: -1.0, S.XSED_MIN: 1.0}, {}, (S.XMIN,))),
            ("sed_resusp_xs", compile_reaction("sed_resusp_xs", {S.XSED: -1.0, S.XS: 1.0}, {}, (S.XSED,))),
            ("sed_resusp_xmin", compile_reaction("sed_resusp_xmin", {S.XSED_MIN: -1.0, S.XMIN: 1.0}, {}, (S.XSED_MIN,))),
            # Diagenèse benthique & soufre
            ("sed_sod", compile_reaction("sed_sod", {S.XSED: -1.0}, closes_min, (S.XSED, S.O2))),
            ("sed_denit", compile_reaction("sed_denit", {S.NO3: -1.0, S.N2: 1.0}, closes_sed_den, (S.NO3, S.XSED))),
            ("sed_ferm", compile_reaction("sed_ferm", {S.XSED: -1.0, S.SS: 1.0}, {}, (S.XSED,))),
            ("sed_so4_red", compile_reaction("sed_so4_red", {S.SO4: -1.0, S.H2S: 1.0}, closes_sed_den, (S.SO4, S.XSED))),
            ("h2s_ox", compile_reaction("h2s_ox", {S.H2S: -1.0, S.SO4: 1.0}, {"COD": S.O2, "charge": S.ALK}, (S.H2S, S.O2, S.ALK))),
            ("h2s_vol", compile_reaction("h2s_vol", {S.H2S: -1.0}, {}, (S.H2S,), external=True)),
            # Décanteur couplé
            ("clar_trap_h", compile_reaction("clar_trap_h", {S.XH: -1.0, S.CXH: 1.0}, {}, (S.XH,))),
            ("clar_trap_s", compile_reaction("clar_trap_s", {S.XS: -1.0, S.CXS: 1.0}, {}, (S.XS,))),
            ("clar_trap_alg", compile_reaction("clar_trap_alg", {S.XALG: -1.0, S.CXALG: 1.0}, {}, (S.XALG,))),
            ("clar_trap_i", compile_reaction("clar_trap_i", {S.XI: -1.0, S.CXI: 1.0}, {}, (S.XI,))),
            ("clar_trap_min", compile_reaction("clar_trap_min", {S.XMIN: -1.0, S.CXMIN: 1.0}, {}, (S.XMIN,))),
            ("clar_ras_h", compile_reaction("clar_ras_h", {S.CXH: -1.0, S.XH: 1.0}, {}, (S.CXH,))),
            ("clar_ras_s", compile_reaction("clar_ras_s", {S.CXS: -1.0, S.XS: 1.0}, {}, (S.CXS,))),
            ("clar_ras_alg", compile_reaction("clar_ras_alg", {S.CXALG: -1.0, S.XALG: 1.0}, {}, (S.CXALG,))),
            ("clar_ras_i", compile_reaction("clar_ras_i", {S.CXI: -1.0, S.XI: 1.0}, {}, (S.CXI,))),
            ("clar_ras_min", compile_reaction("clar_ras_min", {S.CXMIN: -1.0, S.XMIN: 1.0}, {}, (S.CXMIN,))),
            ("clar_denit", compile_reaction("clar_denit", {S.NO3: -1.0, S.N2: 1.0}, closes_clar_den, (S.NO3, S.CXS, S.CXH))),
            ("clar_h_dxs", compile_reaction("clar_h_dxs", {S.CXH: -1.0, S.CXS: 1.0}, closes_min, (S.CXH,))),
            ("clar_h_dxi", compile_reaction("clar_h_dxi", {S.CXH: -1.0, S.CXI: 1.0}, {}, (S.CXH,))),
            ("clar_alg_dxs", compile_reaction("clar_alg_dxs", {S.CXALG: -1.0, S.CXS: 1.0}, closes_min, (S.CXALG,))),
            ("clar_alg_dxi", compile_reaction("clar_alg_dxi", {S.CXALG: -1.0, S.CXI: 1.0}, closes_min, (S.CXALG, S.PO4))),
            # Évaporation & appoint constant (externes)
            ("evap_sal", compile_reaction("evap_sal", {S.SAL: 1.0}, {}, (), external=True)),
            ("evap_cl", compile_reaction("evap_cl", {S.CL: 1.0}, {}, (), external=True)),
            ("evap_alk", compile_reaction("evap_alk", {S.ALK: 1.0}, {}, (), external=True)),
            ("evap_no3", compile_reaction("evap_no3", {S.NO3: 1.0}, {}, (), external=True)),
            ("evap_dic", compile_reaction("evap_dic", {S.DIC: 1.0}, {}, (), external=True)),
            ("evap_o2", compile_reaction("evap_o2", {S.O2: 1.0}, {}, (), external=True)),
            ("evap_po4", compile_reaction("evap_po4", {S.PO4: 1.0}, {}, (), external=True)),
        ]
        self.names = tuple(n for n, _ in specs)
        self.compiled = tuple(c for _, c in specs)
        self.nu_T = np.column_stack([c.nu for c in self.compiled])
        self.ext_mask = np.array([c.external for c in self.compiled], dtype=bool)
        self.nu_ext_T = self.nu_T[:, self.ext_mask]
        self._cache: list[tuple[bytes, float | None, np.ndarray]] = []

    def clear_cache(self) -> None:
        self._cache.clear()

    def rates(self, y: np.ndarray, kla_effective_d: float | None = None) -> np.ndarray:
        key = (y.tobytes(), kla_effective_d)
        for yr, kr, rr in self._cache:
            if key[0] == yr and key[1] == kr:
                return rr
        v = y.tolist()
        p = self.p
        depth = max(0.05, v[S.DEPTH])
        tc = v[S.TEMP]
        o2 = max(0.0, v[S.O2])
        no3 = max(0.0, v[S.NO3])
        alk = max(0.0, v[S.ALK])
        dic = max(0.0, v[S.DIC])
        xs = max(0.0, v[S.XS])
        xh = max(0.0, v[S.XH])
        xalg = max(0.0, v[S.XALG])
        xi = max(0.0, v[S.XI])
        xmin = max(0.0, v[S.XMIN])
        xsed = max(0.0, v[S.XSED])
        xsed_min = max(0.0, v[S.XSED_MIN])
        so4 = max(0.0, v[S.SO4])
        h2s = max(0.0, v[S.H2S])
        sal_ppt = max(0.0, v[S.SAL]) * 1e-3

        tss = tss_gMS_m3(v, p.conv_COD_VSS, p.conv_COD_MS, p.xmin_on)
        if kla_effective_d is None:
            alpha_eff = p.alpha_aer * math.exp(-p.alpha_tss_k * tss)
            kla_h = p.k_La_20 * (p.theta_aer ** (tc - 20.0)) * alpha_eff * max(0.0, v[S.AER_MULT])
            kla_d = 24.0 * kla_h
        else:
            kla_d = max(0.0, kla_effective_d)
            kla_h = kla_d / 24.0

        r_set_xs = r_set_min = r_res_xs = r_res_min = 0.0
        r_sod = r_sden = r_sferm = r_so4 = r_h2s_ox = r_h2s_vol = 0.0
        if p.sedimentation_on:
            dens_boost = 1.0 + p.beta_min * (xmin / max(1e-6, tss)) if tss > 0.0 else 1.0
            v_eff = p.v_settle_m_d * dens_boost
            if xs > 0.0:
                r_set_xs = (v_eff / depth) * xs
            if xmin > 0.0 and p.xmin_on:
                r_set_min = (p.r_settle_min * v_eff / depth) * xmin
            if p.k_resusp > 0.0 and kla_h > p.k_La_crit:
                fac_res = p.k_resusp * (kla_h / p.k_La_crit - 1.0)
                r_res_xs = fac_res * xsed
                r_res_min = fac_res * xsed_min

            ft_s = p.theta_sed ** (tc - p.T_ref_sed)
            if xsed > 0.0:
                load_sed = xsed * depth
                f_aer = min(1.0, p.L_aer_gCOD_m2 / load_sed) if (p.L_aer_gCOD_m2 > 0.0 and load_sed > 0.0) else 1.0
                xsed_aer = xsed * f_aer
                xsed_anox = max(0.0, xsed - xsed_aer)
                if o2 > 0.0:
                    r_sod = p.k_sed_min * ft_s * (o2 / (p.K_O2_sed + o2)) * xsed_aer
                anox_pool = xsed_anox + xsed_aer * (p.K_O2_sed / (p.K_O2_sed + o2))
                if no3 > 0.0 and p.k_sed_denit > 0.0:
                    r_sden = p.f_sed_denit * p.k_sed_denit * ft_s * (no3 / (p.K_NO3_sed + no3)) * anox_pool
                if p.k_sed_ferm > 0.0:
                    f_no3_blk = p.K_NO3_sed / (p.K_NO3_sed + no3)
                    r_sferm = p.k_sed_ferm * ft_s * f_no3_blk * anox_pool
                if p.h2s_dyn_on and so4 > 0.0 and p.k_sed_so4 > 0.0:
                    f_no3_blk = p.K_NO3_sed / (p.K_NO3_sed + no3)
                    r_so4 = (32.065 / 64.0) * p.k_sed_so4 * ft_s * f_no3_blk * (so4 / (p.K_SO4_sed + so4)) * anox_pool

        if p.h2s_dyn_on and h2s > 0.0:
            if o2 > 0.0 and alk > 0.0:
                r_h2s_ox = p.k_h2s_ox * (o2 / (p.K_O2_h2s + o2)) * h2s
            ph = speciate_newton(alk, dic, tc, sal_ppt=sal_ppt, po4_gP_m3=v[S.PO4], borate=True).ph
            f_h2s = 1.0 / (1.0 + 10.0 ** (ph - pka_h2s(tc, sal_ppt)))
            r_h2s_vol = p.f_H2S_O2 * kla_d * f_h2s * h2s

        r_th = r_ts = r_ta = r_ti = r_tm = 0.0
        r_rh = r_rs = r_ra = r_ri = r_rm = 0.0
        r_cden = r_ch_xs = r_ch_xi = r_ca_xs = r_ca_xi = 0.0
        if p.clarifier_on:
            cap = p.k_clar_d * p.eta_trap
            r_th, r_ts, r_ta, r_ti = cap * xh, cap * xs, cap * xalg, cap * xi
            r_tm = cap * xmin if p.xmin_on else 0.0
            cxh, cxs, cxa, cxi, cxm = (max(0.0, v[s]) for s in (S.CXH, S.CXS, S.CXALG, S.CXI, S.CXMIN))
            r_rh, r_rs, r_ra, r_ri, r_rm = p.k_ras_d * cxh, p.k_ras_d * cxs, p.k_ras_d * cxa, p.k_ras_d * cxi, p.k_ras_d * cxm
            if no3 > 0.0 and cxs > 0.0 and cxh > 0.0:
                r_cden = p.q_clar_den * (no3 / (p.K_NO3_clar + no3)) * (cxs / (p.K_S_clar + cxs)) * cxh
            r_ch_xs = (1.0 - p.f_XI_clar) * p.b_clar * cxh
            r_ch_xi = p.f_XI_clar * p.b_clar * cxh
            r_ca_xs = (1.0 - p.f_XI_clar) * p.b_clar * cxa
            r_ca_xi = p.f_XI_clar * p.b_clar * cxa if v[S.PO4] > 0.0 else 0.0

        ev = max(0.0, p.evap_rate_d)
        r_ev = (
            ev * p.makeup_sal, ev * p.makeup_cl, ev * p.makeup_alk,
            ev * p.makeup_no3, ev * p.makeup_dic, ev * p.makeup_o2, ev * p.makeup_po4,
        )

        out = np.array([
            r_set_xs, r_set_min, r_res_xs, r_res_min,
            r_sod, r_sden, r_sferm, r_so4, r_h2s_ox, r_h2s_vol,
            r_th, r_ts, r_ta, r_ti, r_tm, r_rh, r_rs, r_ra, r_ri, r_rm,
            r_cden, r_ch_xs, r_ch_xi, r_ca_xs, r_ca_xi,
            *r_ev,
        ], dtype=float)
        self._cache = (self._cache + [(key[0], key[1], out)])[-4:]
        return out

    def rhs(self, y: np.ndarray, kla_effective_d: float | None = None) -> np.ndarray:
        return self.nu_T @ self.rates(y, kla_effective_d)

    def external_flux(self, rho: np.ndarray) -> np.ndarray:
        return self.nu_ext_T @ rho[self.ext_mask]
```

## `fish.py`

```python
"""Population poissons L0 v2 : broutage réaliste (EPS + NPN), repas discrets & stress sanitaires."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from bftsim3.chemistry import MOLAR_MASS_C, MOLAR_MASS_P, pka_h2s, pka_nh4, speciate_newton
from bftsim3.states import COMP, S, UREA_C_PER_N

_RATE_TABLE = ((0.1, 0.30), (1.0, 0.10), (5.0, 0.06), (20.0, 0.04),
               (100.0, 0.03), (250.0, 0.02), (500.0, 0.015), (2000.0, 0.012))
_CP_TABLE = ((0.1, 0.44), (1.0, 0.44), (5.0, 0.40), (20.0, 0.36),
             (100.0, 0.31), (250.0, 0.28), (2000.0, 0.28))

# Repas discrets à heures fixes, 2 à 5 fois par jour (aucun nourrissage continu).
_MEAL_SCHEDULES: dict[int, tuple[float, ...]] = {
    2: (8.0, 16.0),
    3: (8.0, 12.5, 17.0),
    4: (7.0, 11.0, 15.0, 19.0),
    5: (6.0, 10.0, 13.0, 16.0, 19.0),
}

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

    def carb_g_g(self) -> float:
        if self.carb >= 0.0:
            return self.carb
        return nfe_by_difference(self.cp, self.fat, self.f_ash, self.fiber, self.moisture)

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
    feed_frac: float = 0.82
    f_waste: float = 0.03
    f_waste_dens: float = 0.03
    DENS_50: float = 35.0
    DENS_n: float = 2.0
    beta_COD_feed: float = 1.35
    beta_COD_feces: float = 1.15
    ADC_DM_feed: float = 0.78
    ADC_P_pellet: float = 0.88
    ADC_phos: float = 0.75           # digestibilité du phosphore de l'aliment (P fécal = (1 - ADC) x P)
    P_excr_alk_eq_mol: float = 1.0   # eq ALK par mol de P dissous libéré : H2PO4- compensé par un cation
                                     # (0 = libéré comme H3PO4, comportement v3 d'origine qui acidifie l'eau)
    DE_pellet_sp: float = 14.2
    Q_ox: float = 13.56
    RQ: float = 0.83
    a_E: float = 0.20
    b_e: float = 0.80
    c_pump_maint: float = 0.10
    a_P: float = 0.00485
    b_p: float = 0.70
    k_g: float = 0.64
    k_p: float = 0.54
    a_ED: float = 5.37
    b_ED: float = 0.0055
    PD_fish: float = 0.149
    PL_fish: float = 0.07
    P_feed: float = 0.010
    P_body: float = 0.0045
    f_ash_feed: float = 0.09
    f_C_feed: float = 0.506
    # Seuils thermiques & sanitaires
    T_min: float = 16.0
    T_opt: float = 28.5
    T_max: float = 38.0
    b_T: float = 4.0
    b_T_high: float = 4.0
    ration_ft_on: bool = False       # False = ration table fixe (historique) ; True = modulée par f_T
    q10_maint: float = 1.0
    t_ref_maint: float = 28.0
    e_maint_ft_on: bool = False
    ed_inc_const: float = 0.0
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
    TSS_gill_crit: float = 600.0     # g MS/m³
    TSS_gill_scale: float = 500.0
    n_hill_tox: float = 2.0
    # Mortalité basale + stress
    Z_0: float = 0.0015
    b_Z: float = 0.42
    Z_o2_max: float = 0.50
    Z_tox_max: float = 0.15
    # Probiotique : réduction relative de la mortalité due au NH3 (UIA) à pleine efficacité.
    # 0,65 = Liao et al. 2023 (Anim Nutr 15:375, doi:10.1016/j.aninu.2023.05.016) :
    # mortalité au challenge NH3 aigu 25 % -> 8,75 % à la dose efficace. 0 = aucun effet.
    # Aucun effet sur Z_0, la digestibilité ni le NO2 : non significatif ou pas de données.
    probiotic_uia_protection: float = 0.0
    Z_temp_max: float = 0.25         # d^-1 choc thermique hors [T_min, T_max]
    UIA_crit_mort: float = 0.15
    NO2_crit_mort: float = 10.0
    H2S_crit_mort: float = 0.03
    f_uree_basal: float = 0.12
    f_uree_max: float = 0.23
    UIA_50: float = 1.45
    # Repas discrets & transit digestif
    discrete_meals_on: bool = True
    meals_per_day: int = 3
    meal_hours: tuple[float, ...] = (8.0, 12.5, 17.0)
    meal_dur_h: float = 0.5
    k_gut_d: float = 4.0
    q10_gut: float = 1.9
    t_ref_gut: float = 28.0
    # Broutage M2-BIS réaliste
    V_filt_max: float = 0.08
    b_pump: float = 0.78
    a_ES: float = 124.0
    b_ES: float = 0.20
    k_sieving: float = 0.035
    d_floc_um: float = 400.0
    eta_mucus: float = 0.28
    eta_max_vis: float = 0.50
    W_vis: float = 100.0
    R_stom_max: float = 0.06
    f_floc_diet_max: float = 0.40
    edibilite_ALG: float = 0.7
    K_refuge_ALG: float = 10.0
    k_comp_grazing: float = 3.0
    GE_floc: float = 20.2
    f_prot_floc: float = 0.90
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
        self.de_pellet_kj = 0.0
        self.de_floc_kj = 0.0
        self.dead_g = 0.0
        self.n_excr_g = 0.0
        self._w08_days = 0.0
        self._last_flux: dict = {}
        self.probiotic_eff = 0.0          # 0..1, fixé par le moteur selon le niveau UFC/mL
        self.probiotic_saved = 0.0        # poissons épargnés (mortalité NH3 évitée), cumul
        if not 2 <= int(p.meals_per_day) <= 5:
            raise ValueError(f"meals_per_day={p.meals_per_day} : 2 à 5 repas/j uniquement")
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
        f_tss_app = (1.0 / (1.0 + ((tss_tot - p.TSS_gill_crit) / p.TSS_gill_scale) ** p.n_hill_tox)
                     if (tss_tot > p.TSS_gill_crit and p.TSS_gill_scale > 0.0) else 1.0)
        f_t = self._f_T(tc)
        B = self.N * self.W
        dens_kg_m3 = B / (1000.0 * max(1e-9, self.V))
        f_dens = 1.0 / (1.0 + (dens_kg_m3 / p.DENS_50) ** p.DENS_n) if p.DENS_50 > 0.0 else 1.0

        feed: FeedSpec | None = None
        for cand in p.feeds:
            if self.W <= cand.w_max_g:
                feed = cand
                break
        if feed is None and p.feeds:
            feed = p.feeds[-1]
        self.feed_last = feed

        r_phys = self.N * p.a_F * (self.W ** p.b_F) * f_t * f_do * f_uia * f_no2 * f_h2s * f_tss_app
        appetite = r_phys * f_dens
        if p.feed_plan_on:
            ration_table = _log_interp(_RATE_TABLE, self.W) * B * p.feed_frac
            cp = _log_interp(_CP_TABLE, self.W) * p.cp_scale
        else:
            ration_table = p.ration_const * B * p.feed_frac
            cp = p.cp_const * p.cp_scale
        if p.ration_ft_on:
            ration_table *= f_t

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
        if p.ne_on:
            de_sp = (23.6 * adc_p_pellet * cp + 39.5 * adc_fat * fat_feed
                     + 17.2 * adc_carb * carb_feed)

        f_waste_eff = min(0.25, p.f_waste + p.f_waste_dens * (1.0 - f_dens))
        k_gut_t = p.k_gut_d * p.q10_gut ** ((tc - p.t_ref_gut) / 10.0)
        k_gut_eff = min(k_gut_t, 0.9 / max(1e-9, dt_macro))
        if p.discrete_meals_on:
            meal_hours = (p.meal_hours if len(p.meal_hours) == int(p.meals_per_day)
                          else _MEAL_SCHEDULES.get(int(p.meals_per_day), p.meal_hours))
            mm = _meal_mult(hr, dt_macro, meal_hours, p.meal_dur_h)
            if mm > 0.0 and o2 > p.DO_crit:
                ration = ration_table * mm
                gut_cap_rate = max(0.0, self.N * p.R_stom_max * self.W - self.gut_feed_g) / max(1e-9, dt_macro)
                eaten = min(appetite * mm, ration * (1.0 - f_waste_eff), gut_cap_rate)
            else:
                ration = eaten = 0.0
            uneaten = max(0.0, ration - eaten)
            dig = k_gut_eff * self.gut_feed_g
            n_dig = k_gut_eff * self.gut_n_g
            n_in_meal = eaten * (cp / 6.25)
        else:
            ration = min(ration_table, appetite / (1.0 - f_waste_eff)) if o2 > p.DO_crit else 0.0
            eaten = min(appetite, ration * (1.0 - f_waste_eff))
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
                ref_daily = ration_table / max(1e-9, self.N)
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
            dE_net = ne_pellet + ne_floc - e_maint
        else:
            f_maint_t = p.q10_maint ** ((tc - p.t_ref_maint) / 10.0)
            f_maint_ft = f_t if p.e_maint_ft_on else 1.0
            e_maint = self.N * p.a_E * (self.W ** p.b_e) * f_maint_ft * f_maint_t * (1.0 + p.c_pump_maint * deficit)
            dE_net = DE - e_maint
        ed_body = p.a_ED + p.b_ED * self.W
        ed_inc = p.ed_inc_const if p.ed_inc_const > 0.0 else p.a_ED + 2.0 * p.b_ED * self.W

        can_catab = p.fasting_catab_on and (o2 > 0.05)
        k_energy = 1.0 if p.ne_on else p.k_g
        if not can_catab or dE_net >= 0.0:
            dw_energy = (k_energy * max(0.0, dE_net)) / (max(1e-9, self.N) * ed_inc)
        else:
            dw_energy = dE_net / (max(1e-9, self.N) * ed_inc * 0.85)

        DP_pellet = 6.25 * n_dig * adc_p_pellet
        if cod_grazed > 0.0:
            dp_floc_raw = 6.25 * p.f_prot_floc * cod_grazed * (
                p.ADC_P_H * I_N_XH * fh + p.ADC_P_S * I_N_XS * fs
                + p.ADC_P_ALG * I_N_XALG * falg + p.ADC_P_EPS * I_N_XEPS * feps
            )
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
        if o2 < p.DO_crit:
            z_stress += p.Z_o2_max * ((p.DO_crit - o2) / p.DO_crit) ** 2
        z_uia_avoided = 0.0
        if uia > p.UIA_crit_mort:
            z_uia = p.Z_tox_max * ((uia - p.UIA_crit_mort) / (p.UIA_crit_mort + uia)) ** 2
            z_uia_avoided = z_uia * min(1.0, max(0.0, p.probiotic_uia_protection * self.probiotic_eff))
            z_stress += z_uia - z_uia_avoided
        no2_crit_eff = p.NO2_crit_mort * cl_prot
        if no2 > no2_crit_eff:
            z_stress += p.Z_tox_max * ((no2 - no2_crit_eff) / (no2_crit_eff + no2)) ** 2
        if h2s_free > p.H2S_crit_mort:
            z_stress += p.Z_tox_max * ((h2s_free - p.H2S_crit_mort) / (p.H2S_crit_mort + h2s_free)) ** 2
        if p.Z_temp_max > 0.0:
            if tc > p.T_max:
                z_stress += p.Z_temp_max * min(4.0, ((tc - p.T_max) / 4.0) ** 2)
            elif tc < p.T_min:
                z_stress += p.Z_temp_max * min(4.0, ((p.T_min - tc) / 4.0) ** 2)
        Z = min(1.0, z_base + z_stress)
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
            "feed": feed.name if feed is not None else "",
            "cp": cp,
            "DP_pellet": DP_pellet,
            "DP_floc": DP_floc,
            "p_maint": p_maint,
            "e_maint": e_maint,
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
```

## `scenario.py`

```python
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


@dataclass
class ScenarioConfig:
    duration_d: float = 180.0          # défaut: 180 j (10 g -> 477 g, FCR_eaten 1.218 mesuré)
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
    n_fish: float = 5600.0            # défaut 5600 -> ~26 kg/m³ à 180 j (477 g, survie 96 %)
    w0_g: float = 10.0                # défaut: 10 g (juvénile) ; FCR_eaten 1.218 en 180 j
    init: dict[S, float] = field(default_factory=dict)
    bio: BioParams = field(default_factory=BioParams)
    env: EnvParams = field(default_factory=EnvParams)
    fish: FishParams = field(default_factory=FishParams)
    pilot: PilotConfig = field(default_factory=PilotConfig)
    eco: EcoParams = field(default_factory=EcoParams)
    purge_tss_cible: float | None = 550.0
    purge_c_conc: float = 4.5
    purge_interval_d: float = 1.0
    exchange_no3_cible: float | None = None
    exchange_interval_d: float = 7.0
    sludge_target_gCOD_m2: float | None = None    # cible organique historique (g COD/m²)
    sludge_target_ms_gMS_m2: float | None = None  # cible totale organique + minéral (g MS/m²)
    sludge_interval_d: float = 7.0
    sludge_conc_gMS_m3: float = 20000.0
    makeup: dict[S, float] = field(default_factory=dict)
    outages: tuple[tuple[float, float, float], ...] = ()
    farm_checks: FarmCheckInput | None = None
    # Réglages moteur (mêmes défauts que run_v2) : lisibles depuis le YAML racine
    temp_amp_c: float = 0.0                     # amplitude thermique diurne (°C)
    carbon_interval_d: float = 1.0              # <= 1 : dosage continu ; > 1 : impulsions
    salt_no2_cible_ratio: float | None = None   # ex. 8.0 : maintient Cl-/NO2- via NaCl
    salt_no2_trigger: float = 1.0               # mg N/L déclenchant le salage
    po4_min_cible: float | None = None          # mg P/L déclenchant un apport P
    po4_dose_target: float = 0.30               # mg P/L visé après apport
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
        cfg.purge_tss_cible = _pos_finite(pov.get("TSS_cible", 550.0), "TSS_cible")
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
    if drain.get("enabled", False):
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
```

## `solver.py`

```python
"""Solveur AdaptiveRK2 v2 (Heun/SSPRK2) : préservation de dt et récupération post-repli."""

from __future__ import annotations

import math
from typing import Callable

import numpy as np

Rhs = Callable[[np.ndarray], np.ndarray]
POS_FLOOR: float = 1e-13


def heun_step(rhs: Rhs, y: np.ndarray, dt: float) -> tuple[np.ndarray, np.ndarray]:
    """Un pas de Heun + estimation d'erreur locale (ordre 2)."""
    k1 = np.asarray(rhs(y), dtype=float)
    y_p = y + dt * k1
    k2 = np.asarray(rhs(y_p), dtype=float)
    y_new = y + 0.5 * dt * (k1 + k2)
    err = 0.5 * dt * (k2 - k1)
    return y_new, err


def rk4_step(rhs: Rhs, y: np.ndarray, dt: float) -> np.ndarray:
    """RK4 classique (référence pour les tests de convergence)."""
    k1 = np.asarray(rhs(y), dtype=float)
    k2 = np.asarray(rhs(y + 0.5 * dt * k1), dtype=float)
    k3 = np.asarray(rhs(y + 0.5 * dt * k2), dtype=float)
    k4 = np.asarray(rhs(y + dt * k3), dtype=float)
    return y + dt * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0


def fixed_dt_integrate(rhs: Rhs, y0: np.ndarray, dt: float, t_end: float) -> np.ndarray:
    """Intégration de Heun à pas fixe (tests de convergence)."""
    n = int(round(t_end / dt))
    y = np.asarray(y0, dtype=float).copy()
    for _ in range(n):
        y, _ = heun_step(rhs, y, dt)
    return y


class AdaptiveRK2:
    """Heun à pas adaptatif, positivité, et récupération de dt après repli."""

    def __init__(
        self,
        rhs: Rhs,
        fallback: Callable[[np.ndarray, float], tuple[np.ndarray, float]],
        *,
        rtol: float = 1.0e-7,
        atol: float = 1.0e-11,
        dt_max_d: float = 5.0 / 1440.0,
        dt_floor_d: float = 1.0e-9,
        observer: Callable[[np.ndarray, np.ndarray, float], None] | None = None,
    ) -> None:
        if rtol <= 0.0 or atol <= 0.0 or dt_max_d <= 0.0 or dt_floor_d <= 0.0:
            raise ValueError("Paramètres de solveur invalides (doivent être > 0)")
        self.rhs = rhs
        self.fallback = fallback
        self.rtol = float(rtol)
        self.atol = float(atol)
        self.dt_max = float(dt_max_d)
        self.dt_min = float(dt_floor_d)
        self.observer = observer
        self.dt = max(self.dt_min, self.dt_max * 0.25)
        self.last_frac = 1.0
        self.stats: dict[str, int | float] = {
            "accepted": 0,
            "rejected": 0,
            "fallback": 0,
            "fallback_lost_d": 0.0,
        }

    def advance(self, y: np.ndarray, dt_total: float) -> np.ndarray:
        """Avance l'état `y` sur `dt_total` jours."""
        if dt_total <= 0.0:
            self.last_frac = 1.0
            return np.asarray(y, dtype=float).copy()

        y = np.asarray(y, dtype=float)
        t = 0.0
        lost = 0.0
        while dt_total - t > 1e-12:
            rem = dt_total - t
            clamped_to_end = rem < self.dt
            dt = rem if clamped_to_end else self.dt

            k1 = np.asarray(self.rhs(y), dtype=float)
            y_p = y + dt * k1
            k2 = np.asarray(self.rhs(y_p), dtype=float)
            y_new = y + 0.5 * dt * (k1 + k2)
            err = 0.5 * dt * (k2 - k1)

            scale = self.atol + self.rtol * np.maximum(np.abs(y), np.abs(y_new))
            en = float(np.max(np.abs(err) / scale))
            ok = (
                math.isfinite(en)
                and en <= 1.0
                and bool(np.all(np.isfinite(y_new)))
                and float(np.min(y_new)) >= -POS_FLOOR
            )
            if ok:
                y_clean = np.maximum(y_new, 0.0)
                if self.observer is not None:
                    self.observer(y, y_p, dt)
                y = y_clean
                t += dt
                self.stats["accepted"] += 1
                # Préserve self.dt si le pas n'a été réduit que pour aligner la fin du macro-pas
                if not clamped_to_end:
                    fac = 2.0 if en <= 1e-30 else min(2.0, max(0.2, 0.9 * (en ** -0.5)))
                    self.dt = max(self.dt_min, min(self.dt_max, dt * fac))
            else:
                self.stats["rejected"] += 1
                self.dt = dt * 0.5
                if self.dt < self.dt_min:
                    y, frac = self.fallback(y, rem)
                    lost += (1.0 - frac) * rem
                    t = dt_total
                    self.stats["fallback"] += 1
                    # Réinitialise dt pour éviter le blocage au macro-pas suivant
                    self.dt = max(self.dt_min * 16.0, self.dt_max * 0.25)

        self.stats["fallback_lost_d"] += lost
        self.last_frac = max(0.0, min(1.0, 1.0 - lost / dt_total))
        return y
```

## `states.py`

```python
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
```

## `tests/test_corrections.py`

```python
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


def test_bug2_salage_garde_le_chlorure_de_la_salinite():
    sal, no2, ratio = 20.0, 2.0, 8.0           # 0,55 x 20 = 11 mg Cl/L ; cible 16
    # Sans nitrifiants, le NO2 reste stable et le salage se déclenche au premier pas.
    res = run_v2(duration_d=1.0 / 24.0, dt_max_min=15.0, record_min=15.0, n_fish=0,
                 init={S.SAL: sal, S.NO2: no2, S.XNOB: 0.0, S.XAOB: 0.0}, salt_no2_cible_ratio=ratio)
    salts = [a for a in res.action_log if a["kind"] == "salt"]
    assert salts, "le salage aurait dû se déclencher"
    i = 1                                      # premier enregistrement (fin du premier pas)
    cl = res.y[i, S.CL]
    # Le chlorure enregistré ne peut pas être inférieur à celui apporté par la salinité initiale
    assert cl >= 0.55 * sal - 1e-9
    # NO2 au moment du salage = NO2 de fin de pas (salage appliqué après l'intégration)
    assert cl >= ratio * res.y[i, S.NO2] - 1e-9


def test_point3_meme_defaut_run_v2_et_scenarioconfig():
    import numpy as np
    from bftsim3.economics import run_from_config
    from bftsim3.scenario import ScenarioConfig
    cfg = ScenarioConfig(duration_d=2.0)
    a = run_v2(duration_d=2.0)
    b = run_from_config(cfg)
    assert np.allclose(a.y, b.y, rtol=1e-9, atol=1e-9)
    assert a.fish_stats["w_mean_g"] == pytest.approx(b.fish_stats["w_mean_g"], rel=1e-12)


def test_point4_reglages_lus_depuis_le_yaml(tmp_path):
    from bftsim3.economics import run_from_config
    from bftsim3.scenario import load_scenario_v2
    f = tmp_path / "sc.yaml"
    f.write_text(
        "duration_d: 1.0\n"
        "n_fish: 0\n"
        "temp_amp_c: 2.0\n"
        "carbon_interval_d: 2.0\n"
        "salt_dosing: {enabled: true, cl_no2_ratio: 10.0, no2_trigger: 0.5}\n"
        "po4_dosing: {enabled: true, min: 0.1, target: 0.4}\n"
        "init: {water.po4: 0.0, water.no2: 3.0, water.x_nob: 0.0, water.x_aob: 0.0}\n",
        encoding="utf-8",
    )
    cfg = load_scenario_v2(f)
    assert (cfg.temp_amp_c, cfg.carbon_interval_d) == (2.0, 2.0)
    assert (cfg.salt_no2_cible_ratio, cfg.salt_no2_trigger) == (10.0, 0.5)
    assert (cfg.po4_min_cible, cfg.po4_dose_target) == (0.1, 0.4)
    res = run_from_config(cfg)
    kinds = {a["kind"] for a in res.action_log}
    assert {"salt", "po4_dose"} <= kinds
    temp = res.y[:, S.TEMP]
    assert temp.max() - temp.min() > 1.0          # amplitude thermique bien appliquée


def test_point5_yaml_introuvable_signale_et_chemin_relatif_racine(tmp_path, monkeypatch):
    pytest.importorskip("streamlit")
    from bftsim3 import dashboard_advanced as dash
    cfg = dash._base_config("n_existe_pas.yaml")
    assert any("introuvable" in w for w in cfg.warnings)
    # Un chemin relatif à la racine du projet est trouvé même depuis un autre dossier courant
    monkeypatch.chdir(tmp_path)
    assert dash._resolve_yaml("bftsim3/__init__.py") is not None
    assert dash._yaml_signature("n_existe_pas.yaml") == ""


@pytest.mark.parametrize("cp", [0.28, 0.44])
def test_point6_azote_fecal_suit_la_digestibilite(cp):
    from bftsim3.fish import I_N_XS, CohortsL0, FeedSpec, FishParams
    feed = FeedSpec("essai", cp=cp, ADC_P=0.88, P=0.010)
    fp = FishParams(feeds=(feed,))
    fish = CohortsL0(fp, 1000.0, 50.0, 10.0)
    fish.gut_feed_g = 500.0                      # intestin plein : digestion en cours
    fish.gut_n_g = 500.0 * cp / 6.25
    y = run_v2(duration_d=1.0 / 24.0, record_min=60.0, n_fish=0).y[0].copy()
    y[S.HOUR] = 3.0                              # hors repas : seules les fèces comptent
    f = fish._fluxes(y, 15.0 / 1440.0)
    assert f["n_dig"] > 0.0
    n_fec_attendu = f["n_dig"] * (1.0 - feed.ADC_P)
    n_fec_particulaire = I_N_XS * f["cod_fec_xs"]
    assert n_fec_particulaire <= n_fec_attendu + 1e-12
    assert f["cod_fec_xs"] + f["cod_fec_xf"] == pytest.approx(f["cod_fec"], rel=1e-12)
    assert f["cod_fec_xf"] > 0.0                 # la DCO sans azote part en XF


def test_point6_bilans_fermes_avec_aliment_pauvre_en_proteines():
    from bftsim3.fish import FeedSpec, FishParams
    fp = FishParams(feeds=(FeedSpec("g28", cp=0.28, P=0.008),))
    res = run_v2(duration_d=3.0, fish_params=fp)
    assert max(res.drift_max.values()) < 1e-11
    assert res.y[-1, S.XF] > 0.0


def test_point7_conversion_alcalinite_titree():
    from bftsim3.chemistry import MOLAR_MASS_P, alk_modele, alk_titree
    assert alk_titree(alk_modele(2.0, 31.0), 31.0) == pytest.approx(2.0)
    assert alk_modele(2.0, 31.0) == pytest.approx(2.0 + 31.0 / MOLAR_MASS_P)


def test_point7_alcalinite_de_terrain_convertie_a_l_entree(tmp_path):
    from bftsim3.chemistry import MOLAR_MASS_P
    from bftsim3.scenario import load_scenario_v2
    f = tmp_path / "sc.yaml"
    f.write_text("duration_d: 1.0\ninit: {water.alk_mg_caco3: 100.0, water.po4: 31.0}\n",
                 encoding="utf-8")
    cfg = load_scenario_v2(f)
    assert cfg.init[S.ALK] == pytest.approx(100.0 / 50.04 + 31.0 / MOLAR_MASS_P)
    assert not any("inconnu" in w for w in cfg.warnings)


def test_point7_alerte_sur_l_alcalinite_titree():
    from bftsim3.advisor import PilotConfig
    from bftsim3.chemistry import MOLAR_MASS_P
    # ALK modèle 2,5 eq/m³ mais 40 mg P/L : alcalinité titrée ~1,2 meq/L, sous le seuil de 1,6
    res = run_v2(duration_d=1.0 / 24.0, record_min=15.0,
                 init={S.ALK: 2.5, S.PO4: 40.0}, pilot_cfg=PilotConfig(enabled=False))
    ta = res.y[:, S.ALK] - res.y[:, S.PO4] / MOLAR_MASS_P
    assert res.diagnostic.min_alk_titree_eq_m3 == pytest.approx(ta.min(), abs=0.05)
    assert any("Alcalinité titrée basse" in r for r in res.diagnostic.recommendations)


def test_point7_phosphore_excrete_compense():
    from bftsim3.chemistry import MOLAR_MASS_P
    from bftsim3.fish import ALK_PER_N, CohortsL0, FishParams
    y = run_v2(duration_d=1.0 / 24.0, record_min=60.0, n_fish=0).y[0].copy()
    for eq, attendu_p in ((1.0, 1.0), (0.0, 0.0)):
        fish = CohortsL0(FishParams(P_excr_alk_eq_mol=eq), 1000.0, 50.0, 10.0)
        ex = fish.exchange(y, 15.0 / 1440.0)
        f = fish._last_flux
        assert f["p_diss"] > 0.0
        alk_attendu = (f["tan"] * ALK_PER_N + attendu_p * f["p_diss"] / MOLAR_MASS_P) / fish.V
        assert ex.rates[S.ALK] == pytest.approx(alk_attendu, rel=1e-12)


def test_point7_calibration_compare_l_alcalinite_titree(run_court):
    from bftsim3.calib import evaluate_observations
    from bftsim3.chemistry import alk_titree
    t = float(run_court.t[-1])
    ta = alk_titree(run_court.y[-1, S.ALK], run_court.y[-1, S.PO4])
    _, rmse = evaluate_observations(run_court, [{"t_d": t, "alk": ta}])
    assert rmse["alk"] == pytest.approx(0.0, abs=1e-9)


def test_point8_runner_de_calage_croissance():
    import numpy as np

    from bftsim3.calib import GROWTH_PARAMS, make_fish_runner
    from bftsim3.scenario import ScenarioConfig
    cfg = ScenarioConfig(duration_d=2.0)
    runner = make_fish_runner(cfg)
    x0 = np.array([getattr(cfg.fish, n) for n in GROWTH_PARAMS])
    w_ref = runner(x0).w_mean_ts[-1]
    x1 = x0.copy()
    x1[0] *= 1.3                                   # a_ED plus élevé -> gain plus coûteux
    assert runner(x1).w_mean_ts[-1] < w_ref


def test_point9_purge_atteint_la_cible_avec_des_algues(run_court):
    from bftsim3.biology import BioParams
    from bftsim3.engine import _apply_purge
    from bftsim3.states import tss_gMS_m3
    bp = BioParams()
    y = run_court.y[-1].copy()
    y[S.XALG] = 150.0                              # beaucoup d'algues en suspension
    args = (bp.conv_COD_VSS, bp.conv_COD_MS, bp.xmin_on)
    tss = tss_gMS_m3(y, *args)
    cible = 0.9 * tss
    y2, _, v_purge, _ = _apply_purge(y, 100.0, cible, 4.5, *args, makeup={})
    assert v_purge > 0.0
    assert tss_gMS_m3(y2, *args) == pytest.approx(cible, rel=1e-9)


def test_point9_altitude_et_pression(tmp_path):
    from bftsim3.biology import BioParams
    from bftsim3.scenario import load_scenario_v2
    assert BioParams().P_atm_kPa == pytest.approx(101.325)
    f = tmp_path / "sc.yaml"
    f.write_text("duration_d: 1.0\naltitude_m: 650\n", encoding="utf-8")
    assert load_scenario_v2(f).bio.P_atm_kPa == pytest.approx(93.76, abs=0.01)


def test_point9_libelle_de_marge_et_parametres_morts():
    from bftsim3.biology import BioParams, carbon_ratio_assimilation_totale
    from bftsim3.economics import compute_economics, run_from_config
    from bftsim3.scenario import ScenarioConfig
    bp = BioParams()
    for nom in ("theta_H", "T_ref_H", "TAN_seuil"):
        assert not hasattr(bp, nom)
    assert carbon_ratio_assimilation_totale(bp) == pytest.approx(18.68, abs=0.01)
    cfg = ScenarioConfig(duration_d=1.0)
    res = run_from_config(cfg)
    assert "fcr_economic" not in res.fish_stats
    assert compute_economics(res, cfg)["margin_label"] == "Marge sur coûts variables"
    eco = compute_economics(res, cfg, fingerling_price=0.05, fixed_cost_per_d=10.0)
    assert eco["margin_label"] == "Marge nette" and eco["costs_complete"]
```

## `.github/workflows/tests.yml`

```yaml
name: tests

on:
  push:
  pull_request:

jobs:
  pytest:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt
      - run: python -m pytest -q tests
      - run: python bftsim3/dashboard_advanced.py --selftest
```

## `requirements.txt`

```text
numpy>=1.26
pyyaml>=6.0
pandas>=2.0
streamlit>=1.30
pytest>=8.0
```
