"""Bibliotheken speichern und laden (T4 Einheit 30, gemeinsamer Teil seit 34a, E-124). Ohne
Qt.

Token-Bibliothek: Datei ``bibliothek/vorlagen.json`` im Projektordner, eine für alle Szenen,
nicht in Git, in der Sicherung S1 enthalten (ganzer Projektordner). Bilder als Verweis wie in
Szenen (Pfad relativ zum Projektordner, sha256). Geschrieben wird sicher wie eine Szene. Eine
Datei, die sich nicht lesen lässt, wirft ``ValueError``: Der Aufrufer darf sie dann nicht
überschreiben (größtes Risiko des Plans: Verlust der Bibliothek).

Der gemeinsame Teil (``read_library_json``, ``write_library_text``, ``library_fingerprint``,
``LibraryFile``) gilt für jede Bibliotheksdatei. ``atomic_write_text`` wird über den
Namensraum dieses Moduls aufgerufen (Tests ersetzen es hier).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from dnd_tool.core.library import TokenLibrary, TokenTemplate, clean_name
from dnd_tool.storage.scene_file import (
    COLOR_PATTERN,
    ENCODING,
    atomic_write_text,
    map_reference,
    plain_absolute,
    resolve_map,
)

LIBRARY_DIR = "bibliothek"
LIBRARY_FILE = "vorlagen.json"
LIBRARY_FORMAT = 1


# --- Gemeinsamer Teil für jede Bibliotheksdatei ---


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


def read_library_json(file: Path) -> tuple[Any, str | None]:
    """Inhalt als JSON und Prüfsumme der gelesenen Bytes. Fehlt die Datei: (None, None).
    Jeder andere Fehler wirft ``ValueError`` mit Grund. Direkt gelesen, nicht über
    ``is_file``: Das liefert bei jedem Zugriffsfehler False (Prüfbefund M2 nach 30)."""
    try:
        raw = file.read_bytes()
    except FileNotFoundError:
        return None, None
    except OSError as error:
        raise ValueError(f"Bibliothek nicht lesbar: {error}") from error
    try:
        data = json.loads(raw.decode(ENCODING))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Bibliothek nicht lesbar: {error}") from error
    except RecursionError as error:  # zu tief verschachtelt: sperren statt abstürzen (B-04)
        raise ValueError("Bibliothek nicht lesbar: zu tief verschachtelt.") from error
    return data, hashlib.sha256(raw).hexdigest()


def write_library_text(file: Path, text: str) -> str:
    """Sicher schreiben und die Prüfsumme der geschriebenen Bytes liefern (N7 der zweiten
    Prüfung des Plans 34: nicht neu lesen). Fehler als ``ValueError`` oder ``OSError``."""
    file.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(file, text)  # schreibt genau text.encode(ENCODING)
    return hashlib.sha256(text.encode(ENCODING)).hexdigest()


class LibraryFile[L]:
    """Eine Bibliotheksdatei mit Inhalt, Prüfsumme beim Laden und Sperre (E-124). Lässt sich
    die Datei beim Start nicht lesen, bleibt sie unangetastet und die Bibliothek für diese
    Sitzung gesperrt. Jede Bibliothek hat ihr eigenes Exemplar, Sperren sind unabhängig.

    ``load(path)`` liefert (Inhalt, Prüfsumme) oder wirft ``ValueError``, ``save(path,
    inhalt)`` schreibt und liefert die Prüfsumme der geschriebenen Bytes. ``empty()`` ist der
    Inhalt bei Sperre."""

    def __init__(
        self,
        path: Path,
        title: str,
        load: Callable[[Path], tuple[L, str | None]],
        save: Callable[[Path, L], str],
        empty: Callable[[], L],
    ) -> None:
        self.path = path
        self.title = title
        self._save = save
        self.error: str | None = None
        self._sha: str | None = None  # Prüfsumme beim Laden (M3 nach 30)
        try:
            self.content, self._sha = load(path)
        except ValueError as error:
            self.content = empty()
            self.error = f"{title} gesperrt, die Datei bleibt unverändert: {error}"

    def write(self, new: L | None = None) -> str | None:
        """Neuen Stand schreiben und erst nach Erfolg übernehmen, damit Menü und Datei nie
        auseinanderlaufen (Prüfbefund H1 nach 30). Fehlertext oder None. Nie bei Sperre
        (vor dem Vergleich der Prüfsumme, die Meldung bleibt die ursprüngliche). Hat jemand
        die Datei seit dem Laden geändert (zweites Programmfenster, Hand), wird gesperrt statt
        überschrieben (M3). Ein Schreibfehler sperrt nicht."""
        if self.error is not None:
            return self.error
        new = new if new is not None else self.content
        try:
            current = library_fingerprint(self.path)
        except ValueError as error:
            return f"{self.title} nicht gespeichert: {error}"
        if current != self._sha:
            self.error = (
                f"{self.title} gesperrt: Die Datei wurde außerhalb dieses Fensters geändert "
                "und bleibt unverändert. Bitte das Tool neu starten."
            )
            return self.error
        try:
            self._sha = self._save(self.path, new)
        except (OSError, ValueError) as error:  # atomic_write_text meldet ValueError
            return f"{self.title} nicht gespeichert: {error}"
        self.content = new
        return None


# --- Token-Bibliothek (T4) ---


def library_file(base_dir: Path) -> Path:
    return base_dir / LIBRARY_DIR / LIBRARY_FILE


def library_text(library: TokenLibrary, base_dir: Path) -> str:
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
    return text + "\n"


def write_library(file: Path, library: TokenLibrary, base_dir: Path) -> str:
    """Schreibt die Token-Bibliothek, liefert die Prüfsumme der geschriebenen Bytes."""
    return write_library_text(file, library_text(library, base_dir))


def save_library(file: Path, library: TokenLibrary, base_dir: Path) -> None:
    write_library(file, library, base_dir)


def load_library(file: Path, base_dir: Path) -> TokenLibrary:
    return load_library_file(file, base_dir)[0]


def load_library_file(file: Path, base_dir: Path) -> tuple[TokenLibrary, str | None]:
    """Liest die Bibliothek und die Prüfsumme der gelesenen Bytes. Fehlt die Datei: leere
    Bibliothek und None. Jeder andere Fehler wirft ``ValueError`` mit Grund."""
    data, sha = read_library_json(file)
    if sha is None:
        return TokenLibrary(), None
    return _parse(data, base_dir), sha


def token_library_file(base_dir: Path) -> LibraryFile[TokenLibrary]:
    """Die Token-Bibliothek als ``LibraryFile`` (Einheit 34a)."""
    return LibraryFile(
        library_file(base_dir),
        "Token-Bibliothek",
        load=lambda f: load_library_file(f, base_dir),
        save=lambda f, lib: write_library(f, lib, base_dir),
        empty=TokenLibrary,
    )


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
            # nicht durch Verknüpfungen auflösen, sonst wird der Pfad absolut (E-168)
            image_path = plain_absolute(resolve_map(image["path"], base_dir)).as_posix()
        try:
            template = TokenTemplate(clean_name(name), float(size), color, visible, image_path, sha)
            if template.name in library:
                raise ValueError(f"Name doppelt: {template.name}")
            library.put(template)
        except (ValueError, OverflowError) as error:
            # OverflowError: riesige ganze Zahl als Größe (M1 der Prüfung zu 45, Plan 53a).
            # Wie jeder andere Lesefehler sperrt sie die Bibliothek, statt den Start abzubrechen
            raise ValueError(f"{where}{error}") from error
    return library
