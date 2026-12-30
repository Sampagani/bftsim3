## `aliments.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 82 | P1 | `_egal` | `return abs(float(x) - float(y)) < 1e-9` |
| 89 | P1 | `egal` | `return (x is None and y is None) or ( x is not None and y is not None and abs(float(x) - float(y)) < 1e-4)` |
| 103 | P2 | `energie_digestible` | `return 23.6 * 0.88 * a["cp"] + 39.5 * 0.90 * a["fat"] + 17.2 * 0.73 * nfe` |
| 121 | P3 | `controler` | `total = sum(float(a[k]) for k in COMPOSANTS)` |
| 122 | P3 | `controler` | `if total > 1.0 + 1e-9:` |
| 123 | P3 | `controler` | `out.append(f"{nom} : protéine, lipides, cendres, fibres et humidité dépassent " f"100 % ({100 * total:.0f} %)")` |
