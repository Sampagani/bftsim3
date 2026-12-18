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

