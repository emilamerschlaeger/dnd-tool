"""Kartendateien finden. Ohne Qt."""

from __future__ import annotations

from pathlib import Path

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def find_first_map(assets_dir: Path) -> Path:
    """Erste Bilddatei im Ordner, alphabetisch sortiert."""
    images = sorted(
        p for p in assets_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES
    )
    if not images:
        raise FileNotFoundError(f"Keine Kartendatei in {assets_dir} gefunden.")
    return images[0]
