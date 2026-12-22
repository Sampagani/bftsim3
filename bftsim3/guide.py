"""Guide d'utilisation : lecture de GUIDE.md et export en page HTML autonome."""
from __future__ import annotations

import html
import re
from pathlib import Path

CHEMIN = Path(__file__).with_name("GUIDE.md")


def texte() -> str:
    return CHEMIN.read_text(encoding="utf-8")


def sections(md: str | None = None) -> list[tuple[str, str]]:
    """Découpe le guide en (titre de niveau 2, contenu)."""
    md = texte() if md is None else md
    out: list[tuple[str, str]] = []
    for bloc in re.split(r"^## ", md, flags=re.M)[1:]:
        titre, _, corps = bloc.partition("\n")
        out.append((titre.strip(), corps.strip()))
    return out


def _en_ligne(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def _ancre(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def en_html(md: str | None = None) -> str:
    """Convertit le guide (titres, paragraphes, listes, tableaux) en page HTML autonome."""
    md = texte() if md is None else md
    lignes = md.splitlines()
    corps: list[str] = []
    sommaire: list[str] = []
    i = 0
    while i < len(lignes):
        ln = lignes[i]
        if not ln.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,3}) (.*)", ln)
        if m:
            n, t = len(m.group(1)), m.group(2).strip()
            if n == 2:
                sommaire.append(f'<li><a href="#{_ancre(t)}">{_en_ligne(t)}</a></li>')
            corps.append(f'<h{n} id="{_ancre(t)}">{_en_ligne(t)}</h{n}>')
            i += 1
        elif ln.startswith("|"):
            rangs = []
            while i < len(lignes) and lignes[i].startswith("|"):
                if not re.match(r"^\|[\s:|-]+\|$", lignes[i]):
                    rangs.append([c.strip() for c in lignes[i].strip("|").split("|")])
                i += 1
            tete = "".join(f"<th>{_en_ligne(c)}</th>" for c in rangs[0])
            rest = "".join("<tr>" + "".join(f"<td>{_en_ligne(c)}</td>" for c in r) + "</tr>"
                           for r in rangs[1:])
            corps.append(f"<table><thead><tr>{tete}</tr></thead><tbody>{rest}</tbody></table>")
        elif re.match(r"^(- |\d+\. )", ln):
            ordonnee = bool(re.match(r"^\d+\. ", ln))
            items: list[str] = []
            while i < len(lignes) and (re.match(r"^(- |\d+\. )", lignes[i])
                                       or lignes[i].startswith("  ")):
                if lignes[i].startswith("  ") and items:
                    items[-1] += " " + lignes[i].strip()
                else:
                    items.append(re.sub(r"^(- |\d+\. )", "", lignes[i]))
                i += 1
            tag = "ol" if ordonnee else "ul"
            corps.append(f"<{tag}>" + "".join(f"<li>{_en_ligne(x)}</li>" for x in items)
                         + f"</{tag}>")
        else:
            para = []
            while i < len(lignes) and lignes[i].strip() and not re.match(
                    r"^(#|\||- |\d+\. )", lignes[i]):
                para.append(lignes[i].strip())
                i += 1
            corps.append(f"<p>{_en_ligne(' '.join(para))}</p>")
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Guide d'utilisation de BFTSim</title>
<style>
body{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;max-width:52rem;margin:0 auto;
padding:1.5rem;line-height:1.55;color:#1f2933}}
h1{{font-size:1.8rem}} h2{{margin-top:2.2rem;border-bottom:2px solid #d9e2ec;padding-bottom:.3rem}}
h3{{margin-top:1.5rem;color:#243b53}}
table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.95rem}}
th,td{{border:1px solid #d9e2ec;padding:.45rem .6rem;text-align:left;vertical-align:top}}
th{{background:#f0f4f8}} nav{{background:#f0f4f8;padding:.6rem 1.2rem;border-radius:.5rem}}
@media print{{nav{{display:none}} h2{{page-break-before:auto}}}}
</style></head><body>
<nav><strong>Sommaire</strong><ol>{''.join(sommaire)}</ol></nav>
{chr(10).join(corps)}
</body></html>
"""
