"""Fonds des sections de l'accueil en pleine définition (Mamoun, 09/12/2026 : « HD partout, Ultra HD même »).

Usage : python3 -m scripts.design.fonds_hd [--sources DIR]
- Sources : originaux du Studio (2688 px) étalonnés comme le site, gardés dans ~/VI.Studio/projets/20261209-hd-kaalytics/
  sources/fonds/<nom>.png. Exportés par webp_hd.py (qualité 94, sharp_yuv) dans assets/images/accueil/fonds/<nom>.webp.
- Les sections font jusqu'à 2400 px de haut : l'image les couvre par la hauteur, d'où une seule taille, la plus grande.
- Met à jour l'accueil FR et EN (adresse versionnée, largeur et hauteur réelles) et la nappe des pages intérieures.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from scripts.design.tour import RACINE
from scripts.design.webp_hd import exporter

DOSSIER = RACINE / "assets/images/accueil/fonds"
SOURCES = Path.home() / "VI.Studio/projets/20261209-hd-kaalytics/sources/fonds"
VERSION = "hd1"  # /assets est en cache un an : à changer à chaque réexport
PAGES = ["index.html", "en/index.html"]
FEUILLES = ["assets/css/theme/visuels.css"]


def dimensions(nom: str) -> tuple[int, int]:
    from PIL import Image

    with Image.open(DOSSIER / f"{nom}.webp") as image:
        return image.size


def brancher(texte: str, noms: list[str]) -> str:
    for nom in noms:
        largeur, hauteur = dimensions(nom)
        motif = re.compile(rf'(/assets/images/accueil/fonds/{nom}\.webp)(?:\?v=[\w.]+)?("[^>]*?width=")\d+(" height=")\d+')
        texte = motif.sub(rf'\1?v={VERSION}\g<2>{largeur}\g<3>{hauteur}', texte)
        texte = re.sub(rf"(/assets/images/accueil/fonds/{nom}\.webp)(?:\?v=[\w.]+)?(['\)])", rf"\1?v={VERSION}\2", texte)
    return texte


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__)
    analyse.add_argument("--sources", type=Path, default=SOURCES)
    options = analyse.parse_args()
    noms = sorted(p.stem for p in options.sources.glob("*.png"))
    for nom in noms:
        exporter(options.sources / f"{nom}.png", DOSSIER / f"{nom}.webp")
    for chemin in PAGES + FEUILLES:
        fichier = RACINE / chemin
        avant = fichier.read_text(encoding="utf-8")
        apres = brancher(avant, noms)
        if apres != avant:
            fichier.write_text(apres, encoding="utf-8")
            print(f"mis à jour : {chemin}")
    print(f"{len(noms)} fonds exportés : {', '.join(noms)}")


if __name__ == "__main__":
    main()
