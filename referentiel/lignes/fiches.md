## `fiches.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 120 | K19 | `empreinte_modele` | `h.update((racine / nom).read_bytes())` |
| 266 | K19 | `exporter_yaml` | `sections.setdefault(groupe, {})[nom] = round(float(v), 6)` |
| 273 | K19 | `exporter_yaml` | `return entete + yaml.safe_dump(sections, allow_unicode=True, sort_keys=True)` |
| 289 | K19 | `_reussi` | `return all(rmse_fiche[k] <= (1.0 + TOLERANCE_CONTROLE) * reference.get(k, math.inf) for k in cles)` |
