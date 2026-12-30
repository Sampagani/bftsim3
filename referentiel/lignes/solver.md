## `solver.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 17 | G3 | `heun_step` | `y_p = y + dt * k1` |
| 19 | G3 | `heun_step` | `y_new = y + 0.5 * dt * (k1 + k2)` |
| 20 | G3 | `heun_step` | `err = 0.5 * dt * (k2 - k1)` |
| 27 | G2 | `rk4_step` | `k2 = np.asarray(rhs(y + 0.5 * dt * k1), dtype=float)` |
| 28 | G2 | `rk4_step` | `k3 = np.asarray(rhs(y + 0.5 * dt * k2), dtype=float)` |
| 29 | G2 | `rk4_step` | `k4 = np.asarray(rhs(y + dt * k3), dtype=float)` |
| 30 | G2 | `rk4_step` | `return y + dt * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0` |
| 35 | G2 | `fixed_dt_integrate` | `n = int(round(t_end / dt))` |
| 45 | G4 | `__init__` | `def __init__( self, rhs: Rhs, fallback: Callable[[np.ndarray, float], tuple[np.ndarray, float]], *, rtol: float = 1.0e-7, atol: float = 1.0e-11, dt_max_d: float = 5.0 / 1440.0, dt_floor_d: float = 1.0e-9, observer: Callable[[np.ndarray, np.ndarray, float], None] \| None = None, ) -> None:` |
| 65 | G3 | `__init__` | `self.dt = max(self.dt_min, self.dt_max * 0.25)` |
| 83 | G3 | `advance` | `while dt_total - t > 1e-12:` |
| 84 | G3 | `advance` | `rem = dt_total - t` |
| 89 | G3 | `advance` | `y_p = y + dt * k1` |
| 91 | G3 | `advance` | `y_new = y + 0.5 * dt * (k1 + k2)` |
| 92 | G3 | `advance` | `err = 0.5 * dt * (k2 - k1)` |
| 94 | G3 | `advance` | `scale = self.atol + self.rtol * np.maximum(np.abs(y), np.abs(y_new))` |
| 95 | G3 | `advance` | `en = float(np.max(np.abs(err) / scale))` |
| 107 | G3 | `advance` | `t += dt` |
| 108 | G3 | `advance` | `self.stats["accepted"] += 1` |
| 111 | G3 | `advance` | `fac = 2.0 if en <= 1e-30 else min(2.0, max(0.2, 0.9 * (en ** -0.5)))` |
| 112 | G3 | `advance` | `self.dt = max(self.dt_min, min(self.dt_max, dt * fac))` |
| 114 | G3 | `advance` | `self.stats["rejected"] += 1` |
| 115 | G3 | `advance` | `self.dt = dt * 0.5` |
| 118 | G3 | `advance` | `lost += (1.0 - frac) * rem` |
| 120 | G3 | `advance` | `self.stats["fallback"] += 1` |
| 122 | G3 | `advance` | `self.dt = max(self.dt_min * 16.0, self.dt_max * 0.25)` |
| 124 | G3 | `advance` | `self.stats["fallback_lost_d"] += lost` |
| 125 | G3 | `advance` | `self.last_frac = max(0.0, min(1.0, 1.0 - lost / dt_total))` |
