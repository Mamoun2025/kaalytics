"""Index du blog complet, avec miniatures (demande de Mamoun du 10/12/2026 : « miniatures pour la section qui est vide »).

Usage : python3 -m scripts.design.blog_index [--miniatures DIR]
- Reconstruit la grille de blog/index.html et en/blog/index.html à partir des articles eux-mêmes (titre h1, description,
  date article:published_time), triés du plus récent au plus ancien : avant, l'index n'en montrait que 5 sur 16.
- --miniatures : dossier des PNG du Studio (<article>.png, 16:9) ; exportés par webp_hd.py en 2560, 1280 et 640 px dans
  assets/images/blog/. Une carte sans miniature garde un bandeau sobre à la place de l'image.
- Rubriques (filtres de la page) : table RUBRIQUES. Idempotent.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import re
from datetime import date
from pathlib import Path

from scripts.design.tour import RACINE
from scripts.design.webp_hd import exporter

DOSSIER = RACINE / "assets/images/blog"
TAILLES = (640, 1280)
RUBRIQUES = {
    "reduire-couts-flotte-ia": "ai", "maintenance-predictive-guide": "ai", "automatiser-relances-clients": "ai",
    "cout-projet-ia-pme": "ai", "deployer-ia-entreprise": "ai", "securite-donnees-ia-entreprise": "ai",
    "gps-tracking-erreurs": "digital", "digitalisation-flotte-btp": "digital", "connecteurs-cegid-sage-sap": "digital",
    "erp-maroc-comparatif": "digital", "erreurs-migration-erp": "digital", "facturation-electronique-erp": "digital",
    "odoo-pme-bon-choix": "digital", "premier-erp-pme": "digital", "tableau-de-bord-erp": "digital",
    "roi-gestion-flotte": "news",
}
ETIQUETTES = {
    "fr": {"ai": "IA", "digital": "Transformation Digitale", "cases": "Cas Clients", "news": "Actualités", "lire": "Lire"},
    "en": {"ai": "AI", "digital": "Digital Transformation", "cases": "Case Studies", "news": "News", "lire": "Read"},
}
MOIS = {"fr": "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split(),
        "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()}
FLECHE = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
          'aria-hidden="true"><path d="M5 12h14M12 5l7 7-7 7"/></svg>')
FILTRES = ["", "ai", "digital", "cases", "news"]  # ordre des boutons de la page (Tous, IA, Digital, Cas, Actualités)
STYLE = '<link rel="stylesheet" href="/assets/css/sections/blog-cartes.css?v=1">'
SCRIPT = '<script defer src="/assets/js/sections/blog-filtres.js?v=1"></script>'
_BOUTON = re.compile(r'<button class="filter-btn([^"]*)"(?: data-filtre="[^"]*")?>')
_GRILLE = re.compile(r'(<div class="blog__grid">)(.*?)(\n            </div>\n        </div>\n    </section>)', re.S)


def texte(motif: str, source: str) -> str:
    trouve = re.search(motif, source, re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", trouve.group(1))).strip() if trouve else ""


def lire(article: Path) -> dict:
    source = article.read_text(encoding="utf-8")
    jour = texte(r'article:published_time" content="([^"]+)"', source)
    return {
        "cle": article.stem,
        "titre": re.sub(r"\s+", " ", texte(r"<h1[^>]*>(.*?)</h1>", source)),
        "resume": texte(r'<meta name="description" content="([^"]*)"', source),
        "date": date.fromisoformat(jour[:10]) if jour else date(2026, 1, 1),
    }


def jolie_date(jour: date, langue: str) -> str:
    mois = MOIS[langue][jour.month - 1]
    return f"{jour.day} {mois} {jour.year}" if langue == "fr" else f"{mois} {jour.day}, {jour.year}"


def empreinte(cle: str) -> str:
    """Version de cache tirée du contenu des trois fichiers : /assets est en cache un an, une image refaite change
    d'adresse seule (leçon du 11/12/2026 : numéro commun à changer à la main, toutes les images retéléchargées)."""
    calcul = hashlib.sha256()
    for nom in (f"{cle}.webp", *(f"{cle}-{t}.webp" for t in TAILLES)):
        calcul.update((DOSSIER / nom).read_bytes())
    return calcul.hexdigest()[:10]


def vignette(cle: str) -> str:
    plein = DOSSIER / f"{cle}.webp"
    if not plein.exists():
        return '<span class="blog-card__vignette blog-card__vignette--vide" aria-hidden="true"></span>'
    from PIL import Image

    with Image.open(plein) as image:
        largeur, hauteur = image.size
    base, version = f"/assets/images/blog/{cle}", empreinte(cle)
    jeu = ", ".join([f"{base}-{t}.webp?v={version} {t}w" for t in TAILLES] + [f"{base}.webp?v={version} {largeur}w"])
    return (f'<span class="blog-card__vignette"><img src="{base}-1280.webp?v={version}" srcset="{jeu}" '
            'sizes="(max-width: 700px) 92vw, (max-width: 1100px) 46vw, 380px" alt="" '
            f'width="{largeur}" height="{hauteur}" loading="lazy" decoding="async"></span>')


def carte(a: dict, langue: str) -> str:
    rubrique = RUBRIQUES.get(a["cle"], "news")
    e = ETIQUETTES[langue]
    esc = html.escape
    return (f'                <a href="{a["cle"]}" class="blog-card" data-category="{rubrique}">\n'
            f'                    {vignette(a["cle"])}\n'
            f'                    <span class="blog-card__date">{jolie_date(a["date"], langue)}</span>\n'
            f'                    <h3 class="blog-card__title">{esc(a["titre"])}</h3>\n'
            f'                    <p class="blog-card__desc">{esc(a["resume"])}</p>\n'
            f'                    <div class="blog-card__meta">\n'
            f'                        <span class="blog-card__tag">{e[rubrique]}</span>\n'
            f'                        <span class="blog-card__read">{e["lire"]} {FLECHE}</span>\n'
            f'                    </div>\n                </a>')


def brancher(source: str) -> str:
    """Boutons de rubrique reliés au script de filtre ; feuille et script de la page branchés une fois."""
    rang = iter(FILTRES)
    source = _BOUTON.sub(lambda m: f'<button class="filter-btn{m.group(1)}" data-filtre="{next(rang, "")}">', source)
    source = re.sub(r'<link rel="stylesheet" href="/assets/css/sections/blog-cartes\.css\?v=\w+">', STYLE, source)
    if STYLE not in source:
        source = source.replace("</head>", f"    {STYLE}\n</head>", 1)
    source = re.sub(r'<script defer src="/assets/js/sections/blog-filtres\.js\?v=\w+"></script>', SCRIPT, source)
    if SCRIPT not in source:
        source = source.replace("</body>", f"    {SCRIPT}\n</body>", 1)
    return source


def reconstruire(index: Path, langue: str) -> bool:
    articles = sorted((lire(p) for p in index.parent.glob("*.html") if p.name != "index.html"),
                      key=lambda a: a["date"], reverse=True)
    source = brancher(index.read_text(encoding="utf-8"))
    grille = "\n" + "\n\n".join(carte(a, langue) for a in articles)
    nouveau, n = _GRILLE.subn(lambda m: m.group(1) + grille + m.group(3), source)
    if n != 1:
        raise SystemExit(f"{index} : grille du blog introuvable")
    if nouveau != source:
        index.write_text(nouveau, encoding="utf-8")
    print(f"{index.relative_to(RACINE)} : {len(articles)} articles")
    return nouveau != source


def exporter_miniatures(dossier: Path) -> int:
    nombre = 0
    for png in sorted(dossier.glob("*.png")):
        if png.stem not in RUBRIQUES:
            continue
        exporter(png, DOSSIER / f"{png.stem}.webp")
        for taille in TAILLES:
            exporter(png, DOSSIER / f"{png.stem}-{taille}.webp", taille)
        nombre += 1
    return nombre


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__)
    analyse.add_argument("--miniatures", type=Path)
    options = analyse.parse_args()
    if options.miniatures:
        print(f"{exporter_miniatures(options.miniatures)} miniatures exportées")
    for index, langue in ((RACINE / "blog/index.html", "fr"), (RACINE / "en/blog/index.html", "en")):
        reconstruire(index, langue)


if __name__ == "__main__":
    main()
