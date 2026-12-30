"""Fiches de suivi : définition unique, utilisée par le guide (aperçu) et par le classeur Excel.

La fiche « Journalière » est la première feuille du classeur et porte les libellés de
``terrain.MESURES`` : l'import de l'app la lit telle quelle.
"""
from __future__ import annotations

import io

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

from bftsim3 import terrain

JOUR = ("temp", "o2", "ph", "aliment", "morts", "carbone", "bicarbonate", "sel_kg", "purge_m3", "echange_m3",
        "tan", "no2", "no3", "po4", "alk", "salinite", "tss", "imhoff", "poids_moyen", "n_peses",
        "recolte_nombre", "recolte_kg")
UNITES = {m.libelle: m.unite for m in terrain.MESURES}

# nom, moment, aide, colonnes, lignes déjà écrites, lignes vides à l'impression
FICHES: list[dict[str, object]] = [
    {"n": "Journalière", "q": "Chaque jour",
     "a": "Une ligne par bassin et par jour. L’oxygène se note le matin, avant l’aération renforcée. "
          "Laissez vide ce qui n’est pas mesuré : un zéro serait lu comme une vraie mesure.",
     "c": ["Date", "Bassin", *(terrain.PAR_CLE[k].libelle for k in JOUR), "Remarque"], "l": []},
    {"n": "Semaine à afficher", "q": "Chaque jour, sur papier",
     "a": "Une feuille par bassin et par semaine, accrochée sur place. On la recopie ensuite dans la fiche « Journalière ». "
          "Laissez vide ce qui n’est pas mesuré.",
     "c": ["Bassin et date :", "Lun.", "Mar.", "Mer.", "Jeu.", "Ven.", "Sam.", "Dim."],
     "l": [[x + (f" ({UNITES[x]})" if UNITES.get(x) and UNITES[x] != "nombre" else ""), *[""] * 7]
           for x in [terrain.PAR_CLE[k].libelle for k in JOUR[:-2]] + ["Remarque", "Fait par"]]},
    {"n": "Tour de bassin", "q": "Matin et soir",
     "a": "Cinq minutes par bassin. Cochez, et notez l’heure et votre nom.",
     "c": ["Contrôle", "Matin", "Soir", "Que faire si non"],
     "l": [["Les poissons nagent normalement", "", "", "Mesurer l’oxygène tout de suite"],
           ["Toutes les sorties d’air fonctionnent", "", "", "Air de secours, puis réparation"],
           ["Le brassage n’a pas de zone morte", "", "", "Déplacer un diffuseur"],
           ["L’aliment du repas précédent est fini", "", "", "Réduire le repas et chercher la cause"],
           ["Couleur, mousse et odeur habituelles", "", "", "Mesurer TAN, nitrite et MES"],
           ["Les morts sont retirés et comptés", "", "", "Les retirer, noter le nombre et l’aspect"],
           ["Niveau d’eau correct", "", "", "Chercher une fuite, puis faire l’appoint"],
           ["Le téléphone d’alarme est chargé", "", "", "Le charger avant de partir"]]},
    {"n": "Hebdomadaire", "q": "Chaque semaine",
     "a": "Toujours le même jour, avant le repas. Relevez les compteurs à la même heure.",
     "c": ["Semaine", "Date", "Bassin", "TAN (mg N/L)", "Nitrite (mg N/L)", "Nitrate (mg N/L)",
           "Alcalinité (mg CaCO₃/L)", "MES (mg/L)", "Imhoff (mL/L)", "Compteur électrique (kWh)",
           "Compteur d’eau (m³)", "Aliment de la semaine (kg)", "Morts de la semaine", "Décision prise"], "l": []},
    {"n": "Pesée", "q": "Tous les 14 jours",
     "a": "30 poissons ou plus, à jeun, pris à plusieurs endroits du bassin.",
     "c": ["Poisson n°", "Poids (g)", "Aspect ou blessure"], "l": [[i + 1, "", ""] for i in range(30)]},
    {"n": "Bilan mensuel", "q": "Chaque mois",
     "a": "Remplissez les cases de saisie. Dans Excel, les résultats se calculent seuls.",
     "c": ["Donnée", "Valeur", "Unité"], "l": []},
    {"n": "Avant la mise en eau", "q": "Une fois par cycle",
     "a": "Rien ne démarre tant qu’une ligne reste vide.",
     "c": ["Point à vérifier", "Valeur ou oui / non", "Date", "Personne"],
     "l": [[x, "", "", ""] for x in (
         "Volume réel du bassin (m³)", "Analyse de l’eau du forage saisie dans « Mon eau »",
         "Puissance de l’aérateur mesurée (k_La)", "Groupe de secours essayé en charge",
         "Sondes étalonnées", "Étiquette de l’aliment : protéines, lipides, cendres",
         "Origine, nombre et poids moyen des alevins", "Certificat sanitaire des alevins",
         "Scénario enregistré dans l’app (nom et version)", "TAN et nitrite avant l’arrivée des poissons",
         "Critère de réussite écrit et daté", "Deux numéros d’appel en cas d’alarme")]},
    {"n": "Étalonnage des sondes", "q": "Chaque semaine",
     "a": "Une sonde sale ment sans prévenir. Notez la valeur avant de corriger.",
     "c": ["Date", "Bassin", "Sonde", "Valeur de référence", "Lue avant réglage", "Lue après réglage",
           "Nettoyée (oui / non)", "Personne"], "l": []},
    {"n": "Automate et énergie", "q": "Chaque semaine",
     "a": "Pour savoir si les consignes sont suivies, et ce qu’elles coûtent.",
     "c": ["Date", "Bassin", "O₂ visé (mg/L)", "O₂ minimum relevé (mg/L)", "Heures d’air au maximum",
           "Énergie (kWh)", "Alarmes reçues", "Secours essayé (oui / non)", "Consigne changée", "Validé par"], "l": []},
    {"n": "Incident", "q": "Dès qu’il arrive",
     "a": "À remplir le jour même. Un incident bien décrit évite le suivant.",
     "c": ["Question", "Réponse"],
     "l": [[x, ""] for x in (
         "Date, heure et bassin", "Ce qui a été vu en premier", "O₂, température et pH à ce moment",
         "TAN et nitrite dans les deux heures", "Durée sans air (minutes)", "Nombre de morts et aspect",
         "Aliment et produits des trois derniers jours", "Ce qui a été fait, et à quelle heure",
         "Vétérinaire appelé (nom, heure)", "Cause probable", "Changement décidé")]},
    {"n": "Récolte", "q": "Fin de cycle",
     "a": "Comptez et pesez tout. C’est la fiche qui sert le plus au réglage du modèle.",
     "c": ["Donnée", "Valeur", "Unité"], "l": []},
]
# Fiches calculées : (libellé, unité, formule) ; {n} = ligne Excel, None = à saisir.
_MOIS = [("Poissons au début du mois", "nombre", None), ("Poids moyen au début", "g", None),
         ("Poissons à la fin du mois", "nombre", None), ("Poids moyen à la fin", "g", None),
         ("Aliment distribué", "kg", None), ("Prix de l’aliment", "DA/kg", None),
         ("Électricité", "kWh", None), ("Prix de l’électricité", "DA/kWh", None),
         ("Eau ajoutée", "m³", None), ("Autres dépenses du mois", "DA", None),
         ("Gain de biomasse", "kg", "=IF(COUNT(B2:B5)=4,(B4*B5-B2*B3)/1000,\"\")"),
         ("Aliment par kg gagné", "kg/kg", "=IF(AND(ISNUMBER(B12),B6>0),IF(B12>0,B6/B12,\"\"),\"\")"),
         ("Électricité par kg gagné", "kWh/kg", "=IF(AND(ISNUMBER(B12),B8>0),IF(B12>0,B8/B12,\"\"),\"\")"),
         ("Poissons perdus", "%", "=IF(AND(ISNUMBER(B4),B2>0),100*(1-B4/B2),\"\")"),
         ("Dépenses du mois", "DA", "=IF(B6>0,B6*B7+B8*B9+B11,\"\")"),
         ("Dépense par kg gagné", "DA/kg", "=IF(AND(ISNUMBER(B12),ISNUMBER(B16)),IF(B12>0,B16/B12,\"\"),\"\")")]
_RECOLTE = [("Poissons mis à l’eau", "nombre", None), ("Poids moyen au départ", "g", None),
            ("Durée du cycle", "jours", None), ("Volume du bassin", "m³", None),
            ("Poissons récoltés, comptés", "nombre", None), ("Biomasse récoltée", "kg", None),
            ("Aliment total du cycle", "kg", None), ("Électricité totale", "kWh", None),
            ("Eau totale", "m³", None), ("Dépenses totales", "DA", None), ("Vente totale", "DA", None),
            ("Survie", "%", "=IF(AND(B2>0,ISNUMBER(B6)),100*B6/B2,\"\")"),
            ("Poids moyen à la récolte", "g", "=IF(AND(B6>0,B7>0),1000*B7/B6,\"\")"),
            ("Indice de conversion", "kg/kg", "=IF(AND(COUNT(B2:B3)=2,B7>0,B8>0),IF(B7>B2*B3/1000,B8/(B7-B2*B3/1000),\"\"),\"\")"),
            ("Récolte par m³", "kg/m³", "=IF(AND(B5>0,B7>0),B7/B5,\"\")"),
            ("Électricité par kg récolté", "kWh/kg", "=IF(AND(B7>0,B9>0),B9/B7,\"\")"),
            ("Eau par kg récolté", "m³/kg", "=IF(AND(B7>0,B10>0),B10/B7,\"\")"),
            ("Marge du cycle", "DA", "=IF(AND(ISNUMBER(B11),ISNUMBER(B12)),B12-B11,\"\")"),
            ("Marge par kg", "DA/kg", "=IF(AND(ISNUMBER(B19),B7>0),B19/B7,\"\")")]
CALCULS = {"Bilan mensuel": _MOIS, "Récolte": _RECOLTE}
for f in FICHES:
    if f["n"] in CALCULS:
        f["l"] = [[a, "calculé dans Excel" if x else "", u] for a, u, x in CALCULS[f["n"]]]


def apercu() -> list[dict[str, object]]:
    """Fiches pour le guide : les colonnes de la fiche journalière portent leur unité."""
    out = []
    for f in FICHES:
        c = [x + (f" ({UNITES[x]})" if UNITES.get(x) and UNITES[x] != "nombre" else "") for x in f["c"]]
        out.append({**f, "c": c})
    # Sur papier, la semaine à afficher est plus lisible : elle passe en premier dans le guide.
    return [out[1], out[0], *out[2:]]


def classeur() -> bytes:
    wb = Workbook()
    wb.remove(wb.active)
    trait = Border(*(Side(style="thin", color="B8B4A6"),) * 4)
    tete, saisie, calc = (PatternFill("solid", fgColor=c) for c in ("1F4E4A", "FAF9F5", "BCD1CA"))
    for f in FICHES:
        ws = wb.create_sheet(f["n"])
        cols, calcule = f["c"], CALCULS.get(f["n"])
        for i, c in enumerate(cols, 1):
            k = ws.cell(1, i, c)
            k.font, k.fill, k.border = Font(bold=True, color="FFFFFF"), tete, trait
            k.alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[1].height = 48
        lignes = [[a, x, u] for a, u, x in calcule] if calcule else f["l"]
        n = len(lignes) or (400 if f["n"] == "Journalière" else 60)
        for r in range(n):
            for i in range(len(cols)):
                v = lignes[r][i] if lignes else None
                k = ws.cell(r + 2, i + 1, v if v != "" else None)
                k.border, k.fill = trait, saisie
                k.alignment = Alignment(wrap_text=True, vertical="top")
                if calcule and i == 1:
                    k.number_format = "#,##0.00" if calcule[r][2] else "General"
                    k.fill = calc if calcule[r][2] else saisie
                if cols[i] == "Date":
                    k.number_format = "dd/mm/yyyy"
        for i, c in enumerate(cols, 1):
            large = max([len(str(x[i - 1])) for x in lignes if not str(x[i - 1]).startswith("=")] or [0])
            ws.column_dimensions[L(i)].width = min(46, max(13, large + 2, len(c) * .62))
        ws.freeze_panes = "C2" if f["n"] == "Journalière" else "A2"
        ws.page_setup.orientation = "landscape" if len(cols) > 5 else "portrait"
        ws.page_setup.paperSize, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 9, 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_title_rows = "1:1"
        ws.oddHeader.center.text = f"BFTSim : {f['n']}"
        ws.oddFooter.center.text = "Page &P sur &N"
        if f["n"] == "Journalière":
            for i, k in enumerate(JOUR, 3):
                m = terrain.PAR_CLE[k]
                dv = DataValidation(type="decimal", operator="between", formula1=str(m.mini), formula2=str(m.maxi),
                                    allow_blank=True, showErrorMessage=True, showInputMessage=True)
                dv.promptTitle = f"{m.libelle}"[:32]
                dv.prompt = f"En {m.unite}. {m.aide}"[:250] if m.unite else (m.aide or "Sans unité")[:250]
                dv.errorTitle, dv.error = "Valeur à vérifier", f"Attendu : de {m.mini:g} à {m.maxi:g} {m.unite}."
                ws.add_data_validation(dv)
                dv.add(f"{L(i)}2:{L(i)}401")
        if f["n"] == "Pesée":
            for r, (a, x) in enumerate((("Poissons pesés", "=COUNT(B2:B31)"),
                                        ("Poids moyen (g)", '=IF(COUNT(B2:B31)>0,AVERAGE(B2:B31),"")'),
                                        ("Écart entre poissons (%)", '=IF(COUNT(B2:B31)>1,100*STDEV(B2:B31)/AVERAGE(B2:B31),"")'),
                                        ("Poissons dans le bassin", None),
                                        ("Biomasse (kg)", '=IF(AND(ISNUMBER(F3),F5>0),F3*F5/1000,"")'),
                                        ("Ration (% de la biomasse)", None),
                                        ("Aliment par jour (kg)", '=IF(AND(ISNUMBER(F6),F7>0),F6*F7/100,"")')), 2):
                ws.cell(r, 5, a).border = trait
                k = ws.cell(r, 6, x)
                k.border, k.fill, k.number_format = trait, calc if x else saisie, "#,##0.0" if r > 2 else "0"
            ws.column_dimensions["E"].width, ws.column_dimensions["F"].width = 28, 14
    note = wb.create_sheet("Mode d’emploi")
    for i, x in enumerate((
            "Fiches de suivi BFTSim", "1. Remplissez les cases ivoire. Les cases vertes se calculent seules.",
            "2. Ne changez pas les titres de la feuille « Journalière » : l’app les reconnaît.",
            "3. Laissez vide une mesure non faite. N’écrivez zéro que si vous avez mesuré zéro.",
            "4. TAN, nitrite et nitrate en azote (N) ; phosphate en phosphore (P). Conversions : annexe D du guide.",
            "5. Pour importer : app, page « Saisie terrain », onglet « Import CSV / Excel », puis ce fichier.",
            "6. Gardez la feuille « Journalière » en première position."), 1):
        note.cell(i, 1, x).font = Font(bold=i == 1, size=14 if i == 1 else 11)
        note.cell(i, 1).alignment = Alignment(wrap_text=True)
    note.column_dimensions["A"].width = 100
    b = io.BytesIO()
    wb.save(b)
    return b.getvalue()
