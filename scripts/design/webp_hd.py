"""Export WebP haute définition commun aux images du site (Mamoun, 09/12/2026 : « HD partout, Ultra HD même »).

cwebp avec -sharp_yuv (couleurs nettes sur les bords émeraude) et qualité 94 par défaut : à 85, les dégradés sombres
(aurore, nappe) montraient des aplats et des pavés une fois agrandis. Repli sur Pillow si cwebp manque.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

QUALITE = 94


def exporter(source: Path, cible: Path, largeur: int | None = None, qualite: int = QUALITE) -> Path:
    """Écrit `cible` en WebP depuis `source`, réduit à `largeur` si donnée (jamais agrandi)."""
    cible.parent.mkdir(parents=True, exist_ok=True)
    if shutil.which("cwebp"):
        commande = ["cwebp", "-quiet", "-q", str(qualite), "-m", "6", "-sharp_yuv", "-preset", "photo", "-metadata", "none"]
        if largeur:
            commande += ["-resize", str(largeur), "0"]
        subprocess.run(commande + [str(source), "-o", str(cible)], check=True)
        return cible
    from PIL import Image

    with Image.open(source) as image:
        image = image.convert("RGB")
        if largeur:
            image.thumbnail((largeur, largeur * 10))
        image.save(cible, quality=qualite, method=6)
    return cible


def largeur_de(source: Path) -> int:
    from PIL import Image

    with Image.open(source) as image:
        return image.width
