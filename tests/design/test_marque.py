"""Nom Kaalytics : même rendu partout (remarque de Mamoun du 29/11/2026, pied de page écrit autrement que la barre)."""
from __future__ import annotations

import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
EXCLUS = {"TRASH", "docs", "evolve", "node_modules", "tests"}
NOM_A_LA_MAIN = re.compile(r'<span style="[^"]*">Kaal<span')


def pages() -> list[Path]:
    return [p for p in RACINE.rglob("*.html") if not EXCLUS & set(p.relative_to(RACINE).parts)]


def test_le_nom_passe_toujours_par_la_classe_de_marque():
    fautifs = [str(p.relative_to(RACINE)) for p in pages() if NOM_A_LA_MAIN.search(p.read_text(encoding="utf-8"))]
    assert not fautifs, f"nom écrit à la main au lieu de .navbar__logo-text / .footer__logo-text : {fautifs[:5]}"
