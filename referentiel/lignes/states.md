## `states.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 13 | B1 | `(module)` | `UREA_C_PER_N: float = 12.011 / 28.02` |
| 87 | B2 | `(module)` | `_set_comp(S.TAN, N=1.0, charge=1.0 / 14.0)` |
| 88 | B2 | `(module)` | `_set_comp(S.NO2, N=1.0, COD=-48.0 / 14.0, charge=-1.0 / 14.0)` |
| 89 | B2 | `(module)` | `_set_comp(S.NO3, N=1.0, COD=-64.0 / 14.0, charge=-1.0 / 14.0)` |
| 101 | B2 | `(module)` | `_set_comp(S.N2, N=1.0, COD=-24.0 / 14.0)` |
| 105 | B2 | `(module)` | `_set_comp(S.SO4, S=1.0, COD=0.0, charge=-2.0 / 32.065)` |
| 106 | B2 | `(module)` | `_set_comp(S.H2S, S=1.0, COD=64.0 / 32.065, charge=0.0)` |
| 144 | B3 | `compile_reaction` | `nu[int(st)] -= res / c` |
| 148 | B3 | `compile_reaction` | `bad = [(ELEMENTS[i], float(residuals[i])) for i in range(len(ELEMENTS)) if abs(residuals[i]) > CLOSURE_TOL]` |
| 167 | B5 | `tss_gMS_m3` | `def tss_gMS_m3(y, conv_vss: float = 1.0 / 1.42, conv_ms: float = 0.873, xmin_on: bool = True) -> float:` |
| 176 | B4 | `tss_gMS_m3` | `cod = sum([x for x in (float(v[i]) for i in _PART_IDX) if x > 0.0])` |
| 179 | B4 | `tss_gMS_m3` | `return conv_vss * cod + (xm if xm > 0.0 else 0.0)` |
| 180 | B4 | `tss_gMS_m3` | `return conv_ms * cod` |
