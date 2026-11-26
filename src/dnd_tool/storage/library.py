"""Token-Bibliothek speichern und laden (T4, Einheit 30). Ohne Qt.

Datei ``bibliothek/vorlagen.json`` im Projektordner, eine für alle Szenen, nicht in Git,
in der Sicherung S1 enthalten (ganzer Projektordner). Bilder als Verweis wie in Szenen
(Pfad relativ zum Projektordner, sha256). Geschrieben wird sicher wie eine Szene. Eine
Datei, die sich nicht lesen lässt, wirft ``ValueError``: Der Aufrufer darf sie dann nicht
überschreiben (größtes Risiko des Plans: Verlust der Bibliothek).
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from dnd_tool.core.library import TokenLibrary, TokenTemplate, clean_name
from dnd_tool.storage.scene_file import ENCODING, atomic_write_text, map_reference, resolve_map

LIBRARY_DIR = "bibliothek"
LIBRARY_FILE = "vorlagen.json"
LIBRARY_FORMAT = 1
COLOR_PATTERN = re.compile(r"#[0-9a-fA-F]{6}")


def library_file(base_dir: Path) -> Path:
    return base_dir / LIBRARY_DIR / LIBRARY_FILE


def save_library(file: Path, library: TokenLibrary, base_dir: Path) -> None:
    templates = []
    for t in library.templates():
        entry: dict[str, Any] = {
            "name": t.name,
            "size_cells": t.size_cells,
            "color": t.color,
            "visible_to_players": t.visible_to_players,
        }
        if t.image_path is not None:
            entry["image"] = {
                "path": map_reference(Path(t.image_path), base_dir),
                "sha256": t.image_sha256,
            }
        templates.append(entry)
    text = json.dumps(
        {"format": LIBRARY_FORMAT, "templates": templates}, ensure_ascii=False, indent=2
    )
    file.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(file, text + "\n")


def library_fingerprint(file: Path) -> str | None:
    """Prüfsumme der Datei, None wenn sie fehlt. Jeder andere Lesefehler wirft
    ``ValueError`` (Prüfbefund M2 nach 30: nie "fehlt" annehmen, wenn sie nur nicht lesbar
    ist)."""
    try:
        return hashlib.sha256(file.read_bytes()).hexdigest()
    except FileNotFoundError:
        return None
    except OSError as error:
        raise ValueError(f"Bibliothek nicht lesbar: {error}") from error


def load_library(file: Path, base_dir: Path) -> TokenLibrary:
    return load_library_file(file, base_dir)[0]


def load_library_file(file: Path, base_dir: Path) -> tuple[TokenLibrary, str | None]:
    """Liest die Bibliothek und die Prüfsumme der gelesenen Bytes. Fehlt die Datei: leere
    Bibliothek und None. Jeder andere Fehler wirft ``ValueError`` mit Grund. Direkt gelesen,
    nicht über ``is_file``: Das liefert bei jedem Zugriffsfehler False (Prüfbefund M2)."""
    try:
        raw = file.read_bytes()
    except FileNotFoundError:
        return TokenLibrary(), None
    except OSError as error:
        raise ValueError(f"Bibliothek nicht lesbar: {error}") from error
    try:
        data = json.loads(raw.decode(ENCODING))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Bibliothek nicht lesbar: {error}") from error
    return _parse(data, base_dir), hashlib.sha256(raw).hexdigest()


def _parse(data: Any, base_dir: Path) -> TokenLibrary:
    if not isinstance(data, dict) or data.get("format") != LIBRARY_FORMAT:
        raise ValueError("Bibliothek hat ein unbekanntes Format.")
    entries = data.get("templates")
    if not isinstance(entries, list):
        raise ValueError("Bibliothek: Liste der Vorlagen fehlt.")
    library = TokenLibrary()
    for index, entry in enumerate(entries):
        where = f"Vorlage {index + 1}: "
        if not isinstance(entry, dict):
            raise ValueError(f"{where}falscher Typ")
        name = entry.get("name")
        size = entry.get("size_cells")
        color = entry.get("color")
        visible = entry.get("visible_to_players")
        if not isinstance(name, str) or not isinstance(color, str):
            raise ValueError(f"{where}Name oder Farbe fehlt")
        if not COLOR_PATTERN.fullmatch(color):  # Prüfbefund N6 nach 30
            raise ValueError(f"{where}Farbe ungültig: {color}")
        if isinstance(size, bool) or not isinstance(size, (int, float)):
            raise ValueError(f"{where}Größe fehlt")
        if not isinstance(visible, bool):
            raise ValueError(f"{where}Sichtbarkeit fehlt")
        image_path = sha = None
        image = entry.get("image")
        if image is not None:
            if not isinstance(image, dict) or not isinstance(image.get("path"), str):
                raise ValueError(f"{where}Bildverweis fehlerhaft")
            sha = image.get("sha256")
            if sha is not None and not isinstance(sha, str):
                raise ValueError(f"{where}Prüfsumme fehlerhaft")
            image_path = resolve_map(image["path"], base_dir).resolve().as_posix()
        try:
            template = TokenTemplate(clean_name(name), float(size), color, visible, image_path, sha)
            if template.name in library:
                raise ValueError(f"Name doppelt: {template.name}")
            library.put(template)
        except ValueError as error:
            raise ValueError(f"{where}{error}") from error
    return library
