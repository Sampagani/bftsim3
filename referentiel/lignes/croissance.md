## `croissance.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 248 | N21 | `valeur_scenario` | `return (etudes.valeur_base(params, "racine.n_fish") / etudes.valeur_base(params, "racine.volume_m3"))` |
| 260 | N21 | `controler` | `elif not (math.isfinite(x) and v.bas - 1e-9 <= x <= v.haut + 1e-9):` |
| 279 | N21 | `changements` | `out["racine.n_fish"] = float(round(x * etudes.valeur_base(params, "racine.volume_m3")))` |
