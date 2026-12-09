"""Visuel d'en-tête de chaque page : une image du Studio (étalonnée émeraude) fondue derrière le titre.

Usage : python3 -m scripts.design.visuels [--sources DIR]
- --sources : dossier des images étalonnées (`studio etalonner --marque kaalytics`) ; exportées en WebP pleine définition
  (largeur de la source) et en 1280 et 1920 px (webp_hd.py : qualité 94, sharp_yuv), dans assets/images/visuels/ ; chaque écran choisit sa taille
  (srcset). Sans --sources, seules les pages sont mises à jour. Sources gardées : ~/VI.Studio/projets/20261209-hd-kaalytics.
- HD (Mamoun, 09/12/2026 : « HD partout, Ultra HD même ») : avant, export 1600 px qualité 70, flou agrandi x1,2 à x1,8.
- Le visuel est inséré en premier enfant du premier bloc d'en-tête de la page. Idempotent.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from scripts.design.tour import RACINE, pages_du_site

DOSSIER = "assets/images/visuels"
MARQUE = 'class="visuel-page"'
SANS_VISUEL = {"index.html", "404.html", "merci.html", "faq.html", "products/daedalia.html"}

PAR_PREFIXE = {"legal/": None}
PAR_PAGE = {
    "industries/btp.html": "btp-chantier-grue", "industries/mines.html": "mines-maintenance-pneu",
    "industries/transport.html": "transport-quai", "industries/distribution.html": "distribution-entrepot",
    "industries/industrie.html": "industrie-ligne", "industries/location.html": "location-parc-engins",
    "industries/index.html": "transport-autoroute-nuit",
    "modules/sales-intelligence.html": "module-sales-intelligence", "modules/marketing-automation.html": "module-marketing-auto",
    "modules/financial-operations.html": "module-financial-ops", "modules/supply-chain.html": "module-supply-chain",
    "modules/fleetops.html": "module-fleetops", "modules/erp-connect.html": "module-erp-connect",
    "modules/digital-platform.html": "module-digital-platform", "modules/ai-engine.html": "module-ai-engine",
    "modules/index.html": "scene-reseau-agents", "products/index.html": "scene-reseau-agents",
    "products/fleetops.html": "module-fleetops", "integrations.html": "module-erp-connect",
    "case-studies/index.html": "scene-usine-donnees", "case-studies/terrafleet.html": "scenario-btp-flotte",
    "case-studies/locamat.html": "location-parc-engins", "case-studies/transmaroc.html": "scenario-transport-logistique",
    "realisations.html": "scene-usine-donnees", "about.html": "services-reunion-direction",
    "methodologie.html": "scene-diagnostic", "alternatives.html": "scene-diagnostic", "pricing.html": "scene-equipe-commerciale",
    "contact.html": "scene-partage-reseaux", "support.html": "scene-partage-reseaux", "demo.html": "module-digital-platform",
    "portail-client/index.html": "module-digital-platform", "resources/index.html": "scene-reseau-agents",
    "ou-nous-intervenons.html": "zones-globe", "canada.html": "francophonie-globe",
    "guides/index.html": "scene-diagnostic", "guides/checklist-maintenance.html": "mines-maintenance-pneu",
    "guides/comparatif-fleet-management.html": "scene-flotte-nuit", "guides/guide-flotte-btp.html": "btp-chantier-grue",
    "blog/index.html": "scene-reseau-agents",
    "blog/automatiser-relances-clients.html": "module-marketing-auto", "blog/connecteurs-cegid-sage-sap.html": "module-erp-connect",
    "blog/cout-projet-ia-pme.html": "scene-diagnostic", "blog/deployer-ia-entreprise.html": "scene-reseau-agents",
    "blog/digitalisation-flotte-btp.html": "btp-chantier-grue", "blog/erp-maroc-comparatif.html": "module-erp-connect",
    "blog/erreurs-migration-erp.html": "scene-usine-donnees", "blog/facturation-electronique-erp.html": "module-financial-ops",
    "blog/gps-tracking-erreurs.html": "scene-flotte-nuit", "blog/maintenance-predictive-guide.html": "mines-maintenance-pneu",
    "blog/odoo-pme-bon-choix.html": "module-erp-connect", "blog/premier-erp-pme.html": "scene-equipe-commerciale",
    "blog/reduire-couts-flotte-ia.html": "transport-autoroute-nuit", "blog/roi-gestion-flotte.html": "module-fleetops",
    "blog/securite-donnees-ia-entreprise.html": "module-ai-engine", "blog/tableau-de-bord-erp.html": "module-sales-intelligence",
}
_EN_TETE = re.compile(r'<(section|header|div)\b[^>]*class="[^"]*(?:hero|header|page-top)[^"]*"[^>]*>', re.I)
_SECTION = re.compile(r"<section\b[^>]*>", re.I)
_ANCIEN = re.compile(r'\s*<div class="visuel-page"[^>]*>.*?</div>', re.S)


def visuel_de(page: str) -> str | None:
    chemin = page.removeprefix("en/")
    if chemin in SANS_VISUEL or any(chemin.startswith(p) for p in PAR_PREFIXE):
        return None
    return PAR_PAGE.get(chemin)


TAILLES = (1280, 1920)
VERSION = "hd3"  # /assets est en cache un an (vercel.json) : à changer à chaque réexport
UHD = Path.home() / "VI.Studio/projets/20261209-hd-kaalytics/uhd/visuels"
GRAND = 3840  # tiré de la version x2 du Studio (Ultra HD), pour les grands écrans et les écrans fins
_DIMENSIONS: dict[str, tuple[int, int]] = {}


def dimensions(cle: str) -> tuple[int, int]:
    """Largeur et hauteur du fichier pleine définition (lues une fois)."""
    if cle not in _DIMENSIONS:
        from PIL import Image

        with Image.open(RACINE / DOSSIER / f"{cle}.webp") as image:
            _DIMENSIONS[cle] = image.size
    return _DIMENSIONS[cle]


def bloc(cle: str) -> str:
    largeur, hauteur = dimensions(cle)
    jeu = ", ".join([f"/{DOSSIER}/{cle}-{t}.webp?v={VERSION} {t}w" for t in TAILLES if t < largeur]
                    + [f"/{DOSSIER}/{cle}.webp?v={VERSION} {largeur}w"]
                    + ([f"/{DOSSIER}/{cle}-{GRAND}.webp?v={VERSION} {GRAND}w"] if (RACINE / DOSSIER / f"{cle}-{GRAND}.webp").exists() else []))
    # Téléphone : l'en-tête (borné à 820 px) est plus haut que large, l'image couvre par la hauteur
    return (f'<div class="visuel-page" aria-hidden="true"><img src="/{DOSSIER}/{cle}.webp?v={VERSION}" srcset="{jeu}" '
            f'sizes="(max-width: 700px) 180vw, 100vw" alt="" width="{largeur}" height="{hauteur}" '
            'fetchpriority="high" decoding="async"></div>')


def inserer(html: str, cle: str | None) -> str:
    """Retire l'ancien visuel puis place le nouveau dans le premier en-tête (ou la première section)."""
    corps = html.find("<body")
    if corps < 0:
        return html
    tete, reste = html[:corps], _ANCIEN.sub("", html[corps:])
    if cle is None:
        return tete + reste
    ouverture = _EN_TETE.search(reste) or _SECTION.search(reste)
    if not ouverture:
        return tete + reste
    fin = ouverture.end()
    return tete + reste[:fin] + "\n        " + bloc(cle) + reste[fin:]


def exporter(sources: Path) -> int:
    from scripts.design.webp_hd import exporter as webp, largeur_de

    cible = RACINE / DOSSIER
    nombre = 0
    for cle in sorted(set(PAR_PAGE.values())):
        source = sources / f"{cle}-kaalytics.jpg"
        if not source.exists():
            print(f"source absente, visuel gardé tel quel : {cle}")
            continue
        webp(source, cible / f"{cle}.webp")
        for taille in TAILLES:
            if taille < largeur_de(source):
                webp(source, cible / f"{cle}-{taille}.webp", taille)
        if (UHD / f"{cle}-kaalytics.png").exists():
            webp(UHD / f"{cle}-kaalytics.png", cible / f"{cle}-{GRAND}.webp", GRAND)
        nombre += 1
    return nombre


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__)
    analyse.add_argument("--sources", type=Path)
    options = analyse.parse_args()
    if options.sources:
        print(f"{exporter(options.sources)} visuels exportés")
    modifiees = 0
    for page in pages_du_site():
        fichier = RACINE / page
        avant = fichier.read_text(encoding="utf-8")
        apres = inserer(avant, visuel_de(page))
        if apres != avant:
            fichier.write_text(apres, encoding="utf-8")
            modifiees += 1
    print(f"{modifiees} pages mises à jour")


if __name__ == "__main__":
    main()
