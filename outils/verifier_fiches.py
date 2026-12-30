# -*- coding: utf-8 -*-
"""Contrôle les fiches de `REFERENTIEL_PARAMETRES.md` contre le code et contre elles-mêmes.

Ne lance aucune simulation : les fichiers sont lus, pas exécutés.

    python outils/verifier_fiches.py            # la liste des écarts
    python outils/verifier_fiches.py --tout     # avec les fiches sans écart
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PAQUET = RACINE / "bftsim3"
FICHES = RACINE / "REFERENTIEL_PARAMETRES.md"

STATUTS = {"✅": "dans la plage publiée", "🟡": "proche, ou preuve partielle",
           "❌": "hors de la plage publiée", "⬜": "aucune valeur publiée trouvée",
           "⚙️": "réglage de calcul", "📐": "constante physique"}
# Une source peut être citée sous deux intitulés.
LIGNES_SOURCE = ("Référence", "Référentiel du projet", "Livre, thèses et article lus",
                 "Articles lus")
# Un texte qui dit qu'il n'y a pas de source n'en est pas une.
PAS_UNE_SOURCE = re.compile(r"^(Hypothèse|Mêmes valeurs|Aucune|—|-)", re.I)


# Le préfixe d'une fiche dit dans quelle classe chercher le champ.
CLASSES = {"bio": "BioParams", "env": "EnvParams", "fish": "FishParams", "eco": "EcoParams",
           "pilot": "PilotConfig", "racine": "ScenarioConfig", "systemes": "Hypotheses",
           "feeds": "FeedSpec", "ferme": "FarmCheckInput"}


def defauts_du_code() -> dict[str, str]:
    """Nom du champ → sa valeur par défaut, telle qu'elle est écrite dans le code.

    Les clés sont « Classe.champ », et « champ » seul quand il n'existe que dans une classe.
    """
    out: dict[str, str] = {}
    vus: dict[str, int] = {}
    for chemin in sorted(PAQUET.glob("*.py")):
        try:
            arbre = ast.parse(chemin.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for classe in [n for n in ast.walk(arbre) if isinstance(n, ast.ClassDef)]:
            for st in classe.body:
                if isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name) and st.value:
                    out[f"{classe.name}.{st.target.id}"] = ast.unparse(st.value)
                    vus[st.target.id] = vus.get(st.target.id, 0) + 1
                    out.setdefault(st.target.id, ast.unparse(st.value))
                    out[f"ligne:{classe.name}.{st.target.id}"] = f"{chemin.name}:{st.lineno}"
    # Un nom porté par deux classes ne peut pas être cherché sans son préfixe.
    for nom, n in vus.items():
        if n > 1:
            out.pop(nom, None)
    return out


def fiches() -> list[dict[str, str]]:
    texte = FICHES.read_text(encoding="utf-8")
    out = []
    for bloc in re.split(r"(?m)^#### ", texte)[1:]:
        tete = re.match(r"`([^`]+)` (\S+)", bloc)
        if not tete:
            continue
        champs = dict(re.findall(r"(?m)^- \*\*([^*]+?)\s?:\*\* (.+)$", bloc))
        out.append({"nom": tete.group(1), "statut": tete.group(2), **champs})
    return out


MULTIPLES = {"million": 1e6, "millions": 1e6, "milliard": 1e9, "milliards": 1e9}


def _nombres(texte: str) -> list[float]:
    """Les nombres d'un texte français : virgule décimale, signe moins typographique,
    espaces de milliers, « 1 million », « 3 × 10⁶ »."""
    propre = texte.replace("\u202f", "").replace("\u00a0", "").replace(" ", "")
    propre = propre.replace("\u2212", "-").replace("\u2013", "-")
    for mot, k in MULTIPLES.items():
        propre = re.sub(rf"(\d+(?:,\d+)?){mot}",
                        lambda m, k=k: f"{float(m.group(1).replace(',', '.')) * k:g}", propre)
    exposants = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
    propre = re.sub(r"(\d+(?:,\d+)?)[x×]10([⁰-⁹]+)",
                    lambda m: f"{float(m.group(1).replace(',', '.')) * 10 ** int(m.group(2).translate(exposants)):g}",
                    propre)
    return [float(x.replace(",", ".")) for x in re.findall(r"-?\d+(?:,\d+)?(?:[eE][-+]?\d+)?", propre)]


def _valeur_python(ecrit: str | None) -> float | None:
    """La valeur par défaut du code, en nombre, si c'en est un."""
    if not ecrit:
        return None
    try:
        v = ast.literal_eval(ecrit)
    except (ValueError, SyntaxError):
        return None
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _valeur_app(fiche: dict[str, str]) -> float | None:
    brut = fiche.get("Valeur dans l'app", "").split(";")[0]
    n = _nombres(brut)
    return n[0] if n else None


def controles() -> list[tuple[str, str, str]]:
    """(nom de la fiche, nature de l'écart, détail)."""
    code = defauts_du_code()
    out = []
    for f in fiches():
        nom, statut = f["nom"], f["statut"]
        court = nom.rsplit(".", 1)[-1]
        prefixe = nom.rsplit(".", 1)[0] if "." in nom else ""
        qualifie = f"{CLASSES[prefixe]}.{court}" if prefixe in CLASSES else ""
        if statut not in STATUTS:
            out.append((nom, "statut inconnu", statut))
        # 1. La fiche dit-elle la même valeur que le code ?
        ecrit = code.get(qualifie) or code.get(court)
        val = _valeur_app(f)
        reel = _valeur_python(ecrit)
        if reel is not None and val is not None:
            if abs(reel - val) > max(1e-9, abs(reel) * 1e-4):
                out.append((nom, "valeur différente du code",
                            f"fiche {val:g} ≠ code {reel:g}"))
        # 2. Une fiche ✅ doit porter une référence ; une fiche ❌ n'en a pas.
        ref = next((f[c].strip() for c in LIGNES_SOURCE if f.get(c, "").strip()), "")
        a_source = bool(ref) and not PAS_UNE_SOURCE.match(ref)
        if statut in ("✅", "🟡", "❌") and not a_source:
            out.append((nom, "statut qui suppose une source, mais aucune n'est citée", statut))
        # ⬜ veut dire « aucune valeur publiée » : une source peut être citée pour le phénomène
        # sans donner de chiffre. L'écart n'existe que si une plage chiffrée est là aussi.
        if statut == "⬜" and a_source and _nombres(f.get("Plage publiée", "")):
            out.append((nom, "donné pour sans valeur publiée, mais une plage est citée", ref[:60]))
        # 3. Une fiche ✅ doit avoir sa valeur dans la plage publiée.
        plage = f.get("Plage publiée", "")
        if statut == "✅" and val is not None and re.fullmatch(
                r"[^A-Za-zÀ-ÿ]*\d[^A-Za-zÀ-ÿ]*(à|-|–)[^A-Za-zÀ-ÿ]*\d[^A-Za-zÀ-ÿ]*%?", plage.strip()):
            # Seules les plages écrites « 3 à 7 » sont comparables : une plage en toutes lettres
            # (« essais de 24 semaines ») ne se compare pas à un nombre.
            n = _nombres(plage)
            x = val * 100.0 if ("%" in plage and val <= 1.0 and max(n) > 1.5) else val
            if len(n) >= 2 and not (min(n) - 1e-9 <= x <= max(n) + 1e-9):
                out.append((nom, "valeur hors de la plage publiée",
                            f"{x:g} hors de {min(n):g} à {max(n):g}"))
        # 4. Une fiche doit dire où elle est dans le code, et le dire juste.
        place = f.get("Place dans le code", "")
        if not place:
            out.append((nom, "place dans le code non dite", ""))
        else:
            vrai = code.get(f"ligne:{qualifie}") if qualifie else None
            dit = re.search(r"défini `([\w.]+\.py):(\d+)`", place)
            if vrai and dit and f"{dit.group(1)}:{dit.group(2)}" != vrai:
                out.append((nom, "ligne de définition dépassée",
                            f"fiche {dit.group(1)}:{dit.group(2)} ≠ code {vrai}"))
    return out


def main() -> None:
    liste = fiches()
    ecarts = controles()
    print(f"{len(liste)} fiches lues, {len(ecarts)} écarts\n")
    par_nature: dict[str, list[tuple[str, str, str]]] = {}
    for nom, nature, detail in ecarts:
        par_nature.setdefault(nature, []).append((nom, nature, detail))
    for nature, v in sorted(par_nature.items(), key=lambda kv: -len(kv[1])):
        print(f"## {nature} : {len(v)}")
        for nom, _, detail in (v if "--tout" in sys.argv else v[:15]):
            print(f"  {nom:<46}{detail}")
        if "--tout" not in sys.argv and len(v) > 15:
            print(f"  … et {len(v) - 15} autres")
        print()


if __name__ == "__main__":
    main()
