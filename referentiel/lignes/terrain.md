## `terrain.py`

| Ligne | N° | Fonction | Code |
|---|---|---|---|
| 45 | O1 | `(module)` | `MESURES: tuple[Mesure, ...] = ( Mesure("temp", "Température", "°C", 5.0, 45.0, "Eau", 0.1, "temp"), Mesure("o2", "Oxygène dissous", "mg/L", 0.0, 25.0, "Eau", 0.1, "o2", aide="Mesure du matin avant aération renforcée = la plus basse de la journée."), Mesure("ph", "pH", "", 3.0, 11.0, "Eau", 0.01, "ph"), Mesure("tan", "Azote ammoniacal total (TAN)", "mg N/L", 0.0, 100.0, "Azote", 0.01, "tan", aide="NH₄⁺ + NH₃ exprimé en azote. Un résultat en mg NH₄⁺/L se divise par 1,29."), Mesure("no2", "Nitrite", "mg N/L", 0.0, 100.0, "Azote", 0.01, "no2", aide="En azote. Un résultat en mg NO₂⁻/L se divise par` |
| 114 | O1 | `(module)` | `REPERES = { "o2": ("<", 3.0, "hypoxie (seuil du pilote)"), "no2": (">", 2.0, "nitrite chronique (seuil du pilote)"), "tss": (">", 500.0, "branchies gênées et appétit en baisse : purger (haut de la plage conseillée)"), "imhoff": (">", 50.0, "floc trop chargé : purger (audit terrain)"), "alk": ("<", 1.6 * MG_CACO3_PAR_EQ, "alcalinité basse : tamponner (seuil du pilote)"), "po4": ("<", 0.05, "phosphore limitant (seuil du pilote)"), "co2": (">", 20.0, "CO₂ élevé : gêne respiratoire, renforcez l'aération ou le dégazage"), "nh3_libre": (">", 0.08, "NH₃ libre toxique (seuil du pilote)"), # Tilapia du` |
| 208 | O2 | `nh3_libre` | `return tan / (1.0 + 10.0 ** (pka_nh4(temp) - ph))` |
| 249 | O3 | `sauts` | `jours = [k for k in avant if j - recul <= k < j and avant[k].get(cle) is not None]` |
| 252 | O3 | `sauts` | `p = float(avant[max(jours)][cle])` |
| 255 | O3 | `sauts` | `etrange = max(v, p) >= mini and (v > f * p or p > f * v)` |
| 257 | O3 | `sauts` | `etrange = abs(v - p) > float(regle[1:])` |
| 259 | O3 | `sauts` | `etrange = v < p * (1.0 + float(regle[:-1]) / 100.0)` |
| 262 | O3 | `sauts` | `out.append(f"{m.libelle} : {v:g} contre {p:g} au jour {max(jours)}")` |
| 300 | O4 | `note_le` | `age = max(0.0, float(age_s)) if age_s is not None and math.isfinite(float(age_s)) else 0.0` |
| 301 | O4 | `note_le` | `return (datetime.now(timezone.utc) - timedelta(seconds=min(age, 400 * 86400.0)) ).isoformat(timespec="seconds")` |
| 397 | O4 | `observations_calage` | `t_d = float((r["jour"] - debut).days)` |
| 403 | O4 | `observations_calage` | `obs[m.cle_calage] = float(r[m.cle]) * m.facteur_calage` |
| 460 | O4 | `lire_fichier` | `lignes = [i + 2 for i in df.index[df["jour"].isna()]]` |
| 477 | O4 | `importer` | `try:` |
| 480 | O4 | `importer` | `erreurs.append(f"ligne {i + 2} : {exc}")` |
| 486 | O4 | `importer` | `n = sum(enregistrer(b, j, v, par=par, source="import", remarque=rem, path=path) for b, j, v, rem in lots)` |
