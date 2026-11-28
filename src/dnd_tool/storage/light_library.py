"""Lichtbibliothek speichern und laden (F6, Einheit 34b, E-123 bis E-125). Ohne Qt.

Datei ``bibliothek/licht.json`` neben der Token-Bibliothek, eine für alle Szenen, nicht in
Git. Sicher geschrieben über den gemeinsamen Baustein (``storage/library.py``). Fehlt die
Datei, gilt die Vorbelegung nach E-116, nur im Speicher: Die Datei entsteht erst beim ersten
Schreiben (M6). Eine beschädigte oder nicht lesbare Datei wirft ``ValueError``, sie wird nie
vorbelegt und nie überschrieben.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from dnd_tool.core.light_library import LightLibrary, LightTemplate, default_light_library
from dnd_tool.core.names import clean_name
from dnd_tool.storage.library import (
    LIBRARY_DIR,
    LibraryFile,
    read_library_json,
    write_library_text,
)

LIGHT_LIBRARY_FILE = "licht.json"
LIGHT_LIBRARY_FORMAT = 1
TEMPLATE_KEYS = {"name", "kind", "bright", "dim"}


def light_library_path(base_dir: Path) -> Path:
    return base_dir / LIBRARY_DIR / LIGHT_LIBRARY_FILE


def light_library_text(library: LightLibrary) -> str:
    templates = [
        {"name": t.name, "kind": t.kind, "bright": t.bright, "dim": t.dim}
        for t in library.templates()
    ]
    text = json.dumps(
        {"format": LIGHT_LIBRARY_FORMAT, "templates": templates}, ensure_ascii=False, indent=2
    )
    return text + "\n"


def write_light_library(file: Path, library: LightLibrary) -> str:
    """Schreibt die Lichtbibliothek, liefert die Prüfsumme der geschriebenen Bytes."""
    return write_library_text(file, light_library_text(library))


def load_light_library_file(file: Path) -> tuple[LightLibrary, str | None]:
    """Lichtbibliothek und Prüfsumme der gelesenen Bytes. Fehlt die Datei: Vorbelegung und
    None. Eine vorhandene Datei, auch mit leerer Liste, wird nie vorbelegt."""
    data, sha = read_library_json(file)
    if sha is None:
        return default_light_library(), None
    return _parse(data), sha


def light_library_file(base_dir: Path) -> LibraryFile[LightLibrary]:
    """Die Lichtbibliothek als ``LibraryFile``, eigenes Exemplar mit eigener Sperre (M1).
    Bei Sperre ist der Inhalt leer, das Menü zeigt dann die Vorgaben (E-125)."""
    return LibraryFile(
        light_library_path(base_dir),
        "Lichtbibliothek",
        load=load_light_library_file,
        save=write_light_library,
        empty=LightLibrary,
    )


def _parse(data: Any) -> LightLibrary:
    if not isinstance(data, dict) or data.get("format") != LIGHT_LIBRARY_FORMAT:
        raise ValueError("Lichtbibliothek hat ein unbekanntes Format.")
    if set(data) != {"format", "templates"} or not isinstance(data["templates"], list):
        raise ValueError("Lichtbibliothek: Liste der Vorlagen fehlt.")
    library = LightLibrary()
    for index, entry in enumerate(data["templates"]):
        where = f"Lichtvorlage {index + 1}: "
        if not isinstance(entry, dict) or set(entry) != TEMPLATE_KEYS:
            raise ValueError(f"{where}falscher Aufbau")
        name, kind = entry["name"], entry["kind"]
        if not isinstance(name, str) or not isinstance(kind, str):
            raise ValueError(f"{where}Name oder Art fehlt")
        try:
            if clean_name(name) != name:
                raise ValueError(f"Name nicht bereinigt: {name!r}")
            if name in library:
                raise ValueError(f"Name doppelt: {name}")
            library.put(LightTemplate(name, kind, entry["bright"], entry["dim"]))
        except ValueError as error:
            raise ValueError(f"{where}{error}") from error
    return library
