"""Calculs de la feuille de route pisciculture d'eau douce, Algérie.

Lancer depuis la racine du dépôt :  python3 etudes/algerie/calcul.py

Les entrées par kg viennent de bftsim3/systemes.py (indices et formules publiés)
appliqués au scénario biofloc par défaut (180 jours, 10 → 651 g). Les chiffres
nationaux (objectifs, prix) sont repris d'annonces publiques citées dans
FEUILLE_DE_ROUTE_ALGERIE.md ; ceux marqués « hypothèse » sont à remplacer
par des valeurs officielles.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bftsim3 import systemes as S  # noqa: E402

# Scénario biofloc par défaut du simulateur (résultat enregistré, non recalculé ici).
REF = S.Reference(volume_m3=100.0, duree_j=180.0, poids_initial_g=10.0,
                  poids_final_g=651.44, biomasse_initiale_kg=56.0,
                  biomasse_finale_kg=3514.03, aliment_kg=3617.43,
                  kwh=15398.61, eau_m3=232.74, survie=0.963)

# --- Chiffres nationaux (sources dans la feuille de route) -------------------
PRODUCTION_ACTUELLE_T = 7_000      # tilapia 2023 selon le ministère (chiffres divergents : 250 à 7 000 t)
OBJECTIF_2027_T = 20_000           # poisson d'élevage, toutes espèces (APS, mai 2026)
OBJECTIF_2030_T = 40_000           # aquaculture d'eau douce et continentale (ministre, oct. 2024)
PRIX_VENTE_DA_KG = 650             # 600 à 700 DA/kg annoncés par le ministère (2024)
PRIME_DA_KG = 50                   # prime à la production de tilapia (depuis janvier 2024)
PRIX_ALIMENT_DA_KG = 170           # aliment local, article ancien : HYPOTHÈSE à actualiser
PRIX_KWH_DA = 4.68                 # tarif « entreprises », source non officielle : HYPOTHÈSE
CAPACITE_USINE_ALIMENT_T = 6_000   # usine d'Aïn Oussara annoncée à 6 000 t/an
CYCLES_PAR_AN = {"biofloc": 2, "ras_aere": 2, "etang_aere": 1}  # HYPOTHÈSE (cycle de 180 j)

SYSTEMES = ("biofloc", "ras_aere", "etang_aere")
NOMS = {"biofloc": "Biofloc sous serre", "ras_aere": "RAS aéré",
        "etang_aere": "Étang ou bassin agricole aéré"}

# Trois stratégies possibles pour la production ajoutée (parts en %).
MIXES = {
    "A. Étangs et bassins agricoles d'abord": {"etang_aere": 70, "biofloc": 20, "ras_aere": 10},
    "B. Équilibré": {"etang_aere": 50, "biofloc": 30, "ras_aere": 20},
    "C. Intensif (bassins fermés)": {"etang_aere": 20, "biofloc": 40, "ras_aere": 40},
}


def par_kg(k: int = 1) -> dict[str, dict[str, float]]:
    """Entrées par kg produit pour chaque système (k : 0 bas, 1 central, 2 haut)."""
    res = S.calculer(REF, k=k)
    out = {}
    for s in SYSTEMES:
        r = res[s]
        d = r.densite_kg_m3
        out[s] = {
            "aliment": r.aliment_kg_m3 / d,
            "kwh": r.kwh_m3 / d,
            "eau": r.eau_m3_m3 / d,
            "kg_m3_cycle": d,
            "survie": r.survie,
            "fcr": r.details.get("fcr", 0.0),
        }
    return out


def besoins(tonnes: float, mix: dict[str, float], k: int = 1) -> dict[str, float]:
    """Besoins annuels pour produire `tonnes` par an avec la répartition `mix`."""
    u = par_kg(k)
    poids_kg = REF.poids_final_g / 1000.0
    t = {"aliment_t": 0.0, "gwh": 0.0, "eau_mm3": 0.0, "volume_m3": 0.0,
         "surface_ha": 0.0, "alevins_m": 0.0}
    for s, part in mix.items():
        kg = tonnes * 1000.0 * part / 100.0
        t["aliment_t"] += kg * u[s]["aliment"] / 1000.0
        t["gwh"] += kg * u[s]["kwh"] / 1e6
        t["eau_mm3"] += kg * u[s]["eau"] / 1e6
        vol = kg / u[s]["kg_m3_cycle"] / CYCLES_PAR_AN[s]
        if s == "etang_aere":
            t["surface_ha"] += vol / (S.Hypotheses().profondeur_etang[k] * 10_000)
        else:
            t["volume_m3"] += vol
        t["alevins_m"] += kg / poids_kg / u[s]["survie"] / 1e6
    t["usines_aliment"] = t["aliment_t"] / CAPACITE_USINE_ALIMENT_T
    cout_aliment = t["aliment_t"] * 1000 * PRIX_ALIMENT_DA_KG
    cout_elec = t["gwh"] * 1e6 * PRIX_KWH_DA
    t["cout_aliment_mda"] = cout_aliment / 1e9
    t["cout_elec_mda"] = cout_elec / 1e9
    t["ventes_mda"] = tonnes * 1000 * PRIX_VENTE_DA_KG / 1e9
    t["prime_mda"] = tonnes * 1000 * PRIME_DA_KG / 1e9
    t["marge_da_kg"] = PRIX_VENTE_DA_KG - (cout_aliment + cout_elec) / (tonnes * 1000)
    return t


def v(x: float, n: int = 1) -> str:
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",")


def main() -> None:
    print("## Entrées par kg de poisson produit (bas / central / haut)\n")
    print("| Système | Indice de conversion | Aliment kg/kg | kWh/kg | Eau m³/kg | Coût aliment + électricité DA/kg |")
    print("|---|---|---|---|---|---|")
    us = [par_kg(k) for k in (0, 1, 2)]
    for s in SYSTEMES:
        a = [u[s]["aliment"] for u in us]; e = [u[s]["kwh"] for u in us]; w = [u[s]["eau"] for u in us]
        c = [u[s]["aliment"] * PRIX_ALIMENT_DA_KG + u[s]["kwh"] * PRIX_KWH_DA for u in us]
        print(f"| {NOMS[s]} | {v(us[1][s]['fcr'],2)} | {v(a[1],2)} ({v(a[0],2)} à {v(a[2],2)}) "
              f"| {v(e[1],2)} ({v(e[0],2)} à {v(e[2],2)}) | {v(w[1],2)} ({v(w[0],2)} à {v(w[2],2)}) "
              f"| {v(c[1],0)} ({v(c[0],0)} à {v(c[2],0)}) |")
    ajout = OBJECTIF_2030_T - PRODUCTION_ACTUELLE_T
    for annee, tonnes in (("2027", OBJECTIF_2027_T - PRODUCTION_ACTUELLE_T), ("2030", ajout)):
        print(f"\n## Production à ajouter d'ici {annee} : {v(tonnes,0)} t/an (valeurs centrales)\n")
        print("| Besoin par an | " + " | ".join(MIXES) + " |")
        print("|---|" + "---|" * len(MIXES))
        rs = {m: besoins(tonnes, mix) for m, mix in MIXES.items()}
        lignes = [
            ("Aliment (t)", "aliment_t", 0), ("Usines d'aliment de 6 000 t", "usines_aliment", 1),
            ("Électricité (GWh)", "gwh", 1), ("Eau (millions de m³)", "eau_mm3", 1),
            ("Surface d'étangs (ha)", "surface_ha", 0), ("Volume de bassins fermés (m³)", "volume_m3", 0),
            ("Alevins (millions)", "alevins_m", 1), ("Coût de l'aliment (milliards DA)", "cout_aliment_mda", 2),
            ("Coût de l'électricité (milliards DA)", "cout_elec_mda", 2),
            ("Ventes à 650 DA/kg (milliards DA)", "ventes_mda", 2),
            ("Prime de 50 DA/kg (milliards DA)", "prime_mda", 2),
            ("Reste par kg après aliment et électricité (DA)", "marge_da_kg", 0),
        ]
        for nom, cle, n in lignes:
            print(f"| {nom} | " + " | ".join(v(rs[m][cle], n) for m in MIXES) + " |")
    print("\n## Sensibilité, mix B en 2030 : bas / central / haut\n")
    print("| Besoin | Bas | Central | Haut |\n|---|---|---|---|")
    r3 = [besoins(ajout, MIXES["B. Équilibré"], k) for k in (0, 1, 2)]
    for nom, cle, n in (("Aliment (t)", "aliment_t", 0), ("Électricité (GWh)", "gwh", 1),
                        ("Eau (millions de m³)", "eau_mm3", 1), ("Reste par kg (DA)", "marge_da_kg", 0)):
        print(f"| {nom} | " + " | ".join(v(r[cle], n) for r in r3) + " |")

    print("\n## Aliment selon l'étude publiée retenue, mix B en 2030\n")
    fam = {"biofloc": None, "ras_aere": "ras", "etang_aere": "etang_aere"}
    bf = par_kg()["biofloc"]["fcr"]
    lo = {s: (min(i.fcr for i in S.INDICES if i.systeme == f) if f else bf) for s, f in fam.items()}
    hi = {s: (max(i.fcr for i in S.INDICES if i.systeme == f) if f else bf) for s, f in fam.items()}
    mix = MIXES["B. Équilibré"]
    for nom, d in (("Indices publiés les plus bas", lo), ("Indices publiés les plus hauts", hi)):
        t = sum(ajout * mix[s] / 100 * d[s] for s in SYSTEMES)
        print(f"- {nom} : {v(t, 0)} t d'aliment par an, soit {v(t / CAPACITE_USINE_ALIMENT_T, 1)} usines de 6 000 t "
              f"({', '.join(f'{NOMS[s]} {v(d[s], 2)}' for s in SYSTEMES)})")


if __name__ == "__main__":
    main()
