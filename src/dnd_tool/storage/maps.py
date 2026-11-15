"""Kartendateien finden. Ohne Qt."""

from __future__ import annotations

import re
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


# "DM" als eigenes Wort im Dateinamen, z. B. "Cragmaw Hideout_DM", nicht "Admiral"
_DM_WORD = re.compile(r"(?<![a-z])dm(?![a-z])", re.IGNORECASE)


def looks_like_dm_version(path: Path) -> bool:
    """Dateiname deutet auf eine DM-Fassung mit Beschriftungen hin (Nachtrag K1)."""
    return bool(_DM_WORD.search(path.stem))
