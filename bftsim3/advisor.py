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
    tss_cible: float = 400.0          # g MS/m³ ; 200 à 500 conseillés : Hargreaves 2013, SRAC 4503
    carbon_tss_cutoff: float = 1.00    # le carbone baisse au-delà de cette part de tss_cible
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
    graz_bonus: float = 0.0           # baisse de ration si le floc est riche (0 : à 0,07 la
                                      # croissance chutait sans gain de FCR)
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
    tss_gill_alert: float = 500.0     # g MS/m³ (haut de la plage conseillée : Hargreaves 2013). Le pilote
                                      # n'agit qu'à 1,2 × la MES cible au moins : sinon ration coupée en continu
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
        if tss > (mes_max := max(cfg.tss_gill_alert, 1.2 * cfg.tss_cible)):
            stress_cut = min(stress_cut, max(0.5, 1.0 - (tss - mes_max) / 300.0))

        floc_rich = (y[S.XH] + y[S.XALG] + y[S.XEPS]) * self.bio_p.conv_COD_VSS
        feed_frac = cfg.feed_frac_base
        if cfg.smart_feed_on:
            bonus_graz = cfg.graz_bonus if floc_rich > cfg.floc_rich_threshold else 0.0
            nominal = max(cfg.feed_frac_min, cfg.feed_frac_base - bonus_graz)
            feed_frac = nominal * stress_cut

        # 2. Carbone adaptatif : la purge tient déjà la MES autour de sa cible ; le carbone
        # n'est réduit qu'au-delà (la purge ne suit plus), jusqu'à 0 à l'alerte branchies.
        # Couper dès 90 % de la cible privait le floc de carbone presque tout le cycle
        # (-80 g/poisson sur 180 j avec le bonus de broutage et l'alerte à 550).
        debut = cfg.carbon_tss_cutoff * max(1.0, cfg.tss_cible)
        fin = max(debut + 1.0, mes_max)
        if tss <= debut:
            carbon_scale = 1.0
        elif tss >= fin:
            carbon_scale = 0.0
        else:
            carbon_scale = (fin - tss) / (fin - debut)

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
            "maint_ref_kj_kg08_d",               # ramené à 28 °C, comme les repères
            fish_stats.get("fhp_kj_kg08_d", 0.0) if ne_on
            else fish_stats.get("maint_kj_kg08_d", 0.0),
        )
        maint_bas = 25.0 if ne_on else 56.0
        maint_haut = 60.0 if ne_on else 89.0
        if ed_inc > 8.5 or 0.0 < maint < maint_bas:
            recs.append(
                f"Dette modèle connue (pas un défaut de conduite) : énergie du gain "
                f"{ed_inc:.1f} kJ/g contre 4-8 en littérature, entretien {maint:.0f} "
                f"kJ/kg^0.8/j à 28 °C contre {maint_bas:.0f}-{maint_haut:.0f}. Corriger ed_inc avec "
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

