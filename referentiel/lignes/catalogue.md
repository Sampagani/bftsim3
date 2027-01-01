## `catalogue.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 62 | P4 | `_plage_exploratoire` | `return val - 5.0, val + 5.0, "exploratoire ±5 °C (non validée)"` |
| 64 | P4 | `_plage_exploratoire` | `return val - 0.5, val + 0.5, "exploratoire ±0,5 pH (non validée)"` |
| 67 | P4 | `_plage_exploratoire` | `lo, hi = val * 0.5, val * 1.5` |
| 69 | P4 | `_plage_exploratoire` | `hi = min(hi, 1.0)` |
| 753 | P5 | `entrees` | `y0 = run_v2(duration_d=1.0 / 24.0, record_min=60.0, n_fish=0).y[0]` |
