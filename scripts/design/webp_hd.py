"""Export WebP haute définition commun aux images du site (Mamoun, 09/12/2026 : « HD partout, Ultra HD même »).

cwebp avec -sharp_yuv (couleurs nettes sur les bords émeraude) et qualité 94 par défaut : à 85, les dégradés sombres
(aurore, nappe) montraient des aplats et des pavés une fois agrandis. Repli sur Pillow si cwebp manque.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

QUALITE = 94


def avec_fondu(source: Path, fondu: float) -> Path:
    """Copie PNG de `source` dont le haut et le bas deviennent transparents sur `fondu` de la hauteur (courbe douce).
    Les fonds de section glissent au défilement : un fondu vers le noir laisse un bord sur le dégradé de la page,
    un fondu en transparence n'en laisse aucun."""
    import tempfile

    import numpy as np
    from PIL import Image

    with Image.open(source) as image:
        rgb = np.asarray(image.convert("RGB"))
    hauteur = rgb.shape[0]
    t = np.clip(np.minimum(np.arange(hauteur), hauteur - 1 - np.arange(hauteur)) / (fondu * hauteur), 0, 1)
    alpha = (t * t * (3 - 2 * t) * 255).astype(np.uint8)
    rgba = np.dstack([rgb, np.repeat(alpha[:, None], rgb.shape[1], 1)])
    temporaire = Path(tempfile.mkstemp(suffix=".png")[1])
    Image.fromarray(rgba, "RGBA").save(temporaire)
    return temporaire


def exporter(source: Path, cible: Path, largeur: int | None = None, qualite: int = QUALITE, fondu: float = 0) -> Path:
    """Écrit `cible` en WebP depuis `source`, réduit à `largeur` si donnée (jamais agrandi) ;
    `fondu` > 0 : haut et bas transparents sur cette part de la hauteur."""
    cible.parent.mkdir(parents=True, exist_ok=True)
    if fondu:
        temporaire = avec_fondu(source, fondu)
        try:
            return exporter(temporaire, cible, largeur, qualite)
        finally:
            temporaire.unlink(missing_ok=True)
    if shutil.which("cwebp"):
        commande = ["cwebp", "-quiet", "-q", str(qualite), "-alpha_q", "100", "-m", "6", "-sharp_yuv", "-preset", "photo", "-metadata", "none"]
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
