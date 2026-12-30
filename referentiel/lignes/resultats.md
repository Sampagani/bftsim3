## `resultats.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 79 | gestion | `_emballer` | `cols.append([str(c), len(tableaux) - 1])` |
| 83 | gestion | `_emballer` | `return {"__se__": len(tableaux) - 1, "nom": None if obj.name is None else str(obj.name)}` |
| 88 | gestion | `_emballer` | `return {"__nd__": len(tableaux) - 1}` |
| 149 | gestion | `cle` | `txt = json.dumps(_plain(params), sort_keys=True, default=str) + "\|" + empreinte` |
| 151 | gestion | `cle` | `txt += "\|" + par` |
| 191 | gestion | `enregistrer` | `sid = con.execute( "INSERT INTO simulations (nom, cle, cree_le, cree_par, duree_d, empreinte_modele, " "version_code, indicateurs, params, taille, tableaux, reste) " "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (" ".join(nom.split())[:120] or "Simulation", k, _maintenant(), par, float(data["meta"]["duration_d"]), empreinte, admin.version_code(), json.dumps(_plain(ind), allow_nan=True), json.dumps(_plain(params), default=str), len(tab) + len(reste), tab, reste)).lastrowid` |
