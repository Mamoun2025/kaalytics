#!/usr/bin/env python3
"""Contrôle avant mise en ligne : un fichier de /assets modifié doit changer de numéro de version (?v=) dans les pages.

/assets est servi « immutable » pendant un an (vercel.json) : un style modifié sous le même ?v= reste invisible pour
les visiteurs déjà venus (oubli du hero v5, 06/12/2026, corrigé le 07/12/2026).

Usage : python3 scripts/design/versions_cache.py [base]   (base par défaut : origin/main)
Sortie 0 si tout va bien, 1 avec la liste des fichiers fautifs sinon.
"""
import re
import subprocess
import sys


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def versions(texte: str, chemin: str) -> set[str]:
    return set(re.findall(re.escape(chemin) + r"\?v=([\w.-]+)", texte))


def main() -> int:
    base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    changes = git("diff", "--name-only", f"{base}...HEAD").split()
    changes += git("diff", "--name-only").split()
    actifs = sorted({f for f in changes if re.match(r"(assets|components)/.+\.(css|js)$", f)})
    pages = sorted({f for f in git("ls-files", "*.html").split()})
    fautifs = []
    for actif in actifs:
        chemin = "/" + actif if actif.startswith("assets/") else actif
        avant, apres = set(), set()
        for page in pages:
            try:
                ancien = git("show", f"{base}:{page}")
            except subprocess.CalledProcessError:
                ancien = ""
            with open(page, encoding="utf-8") as f:
                nouveau = f.read()
            avant |= versions(ancien, chemin)
            apres |= versions(nouveau, chemin)
        if apres and apres <= avant:
            fautifs.append(f"{actif} : modifié, version inchangée ({', '.join(sorted(apres))})")
    for ligne in fautifs:
        print(ligne)
    if not fautifs:
        print(f"versions de cache à jour ({len(actifs)} fichier(s) d'assets modifié(s))")
    return 1 if fautifs else 0


if __name__ == "__main__":
    sys.exit(main())
