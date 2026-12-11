"""Miniatures du blog : la version de cache suit le contenu de chaque image (aucun numéro à changer à la main)."""
from pathlib import Path

from PIL import Image

from scripts.design import blog_index


def _image(dossier: Path, cle: str, teinte: int) -> None:
    for nom in (f"{cle}.webp", f"{cle}-640.webp", f"{cle}-1280.webp"):
        Image.new("RGB", (64, 36), (teinte, 40, 40)).save(dossier / nom, "WEBP")


def test_version_suit_le_contenu(tmp_path, monkeypatch):
    monkeypatch.setattr(blog_index, "DOSSIER", tmp_path)
    _image(tmp_path, "a", 10)
    _image(tmp_path, "b", 10)
    avant_a, avant_b = blog_index.vignette("a"), blog_index.vignette("b")
    assert avant_a.replace("blog/a", "blog/b") == avant_b  # même contenu, même version
    _image(tmp_path, "a", 200)
    assert blog_index.vignette("a") != avant_a  # image refaite : nouvelle adresse
    assert blog_index.vignette("b") == avant_b  # les autres ne bougent pas


def test_vignette_absente(tmp_path, monkeypatch):
    monkeypatch.setattr(blog_index, "DOSSIER", tmp_path)
    assert "blog-card__vignette--vide" in blog_index.vignette("inconnue")
