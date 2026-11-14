"""Szenen speichern und laden (K7). Ohne Qt, nur ``core``.

Format: JSON, UTF-8, eingerückt, für Menschen lesbar und per Git vergleichbar.

Regeln (Prüfung in frischer Sitzung, M2, M4):
- Neue optionale Felder erhöhen ``format`` nicht. Die Version steigt nur, wenn
  ein altes Programm eine neue Datei falsch lesen würde. Alte Versionen zu lesen
  bleibt Pflicht (``tests/data/scene_format1.json``).
- Pfade werden mit ``/`` gespeichert, relativ zum Basisordner, wenn die Datei
  darin liegt, sonst absolut.
- Nach außen gibt es nur ``ValueError`` mit verständlicher Meldung.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dnd_tool.core.grid import Grid
from dnd_tool.core.scene import TOKEN_SIZES, Scene, Token

FORMAT_VERSION = 1
ENCODING = "utf-8"  # ausdrücklich: Standard ist UTF-8 erst ab Python 3.15

# Vollständigkeit (Prüfung M1): Jedes Feld ist entweder gespeichert oder bewusst nicht.
TOKEN_SAVED = {"id", "x", "y", "color", "visible_to_players", "size_cells"}
TOKEN_NOT_SAVED = {"diameter"}  # Überbleibsel ohne Grid, Tokens gibt es nur mit Grid
SCENE_SAVED = {
    "map_width",
    "map_height",
    "tokens",
    "fog",
    "grid",
    "player_grid_visible",
    "_next_token_number",
}
SCENE_NOT_SAVED = {
    "_listeners",
    "players_released",  # nach dem Laden immer gesperrt (E-042)
    "revision",
    "saved_revision",
}

REPLACE_ATTEMPTS = 5
REPLACE_DELAY_S = 0.2


@dataclass(frozen=True)
class LoadedScene:
    scene: Scene
    map_path: Path
    map_file_size: int | None


# --- Pfade ---


def map_reference(map_path: Path, base_dir: Path) -> str:
    """Kartenpfad für die Datei: relativ zu ``base_dir``, wenn darin, sonst absolut."""
    resolved = map_path.resolve()
    try:
        return resolved.relative_to(base_dir.resolve()).as_posix()
    except ValueError:
        return resolved.as_posix()


def resolve_map(reference: str, base_dir: Path) -> Path:
    # Windows versteht "/" als Trenner. Nicht über PurePosixPath zerlegen: Das macht
    # aus "C:/..." einen laufwerksrelativen Pfad "C:Users/..." (Fehler im Test gefunden).
    path = Path(reference)
    return path if path.is_absolute() else base_dir / path


# --- Speichern ---


def scene_to_dict(scene: Scene, map_path: Path, base_dir: Path) -> dict[str, Any]:
    map_size: int | None
    try:
        map_size = map_path.stat().st_size
    except OSError:
        map_size = None
    grid = scene.grid
    return {
        "format": FORMAT_VERSION,
        "map": {
            "path": map_reference(map_path, base_dir),
            "width": scene.map_width,
            "height": scene.map_height,
            "file_size": map_size,
        },
        "grid": None
        if grid is None
        else {"origin_x": grid.origin_x, "origin_y": grid.origin_y, "cell_size": grid.cell_size},
        "player_grid_visible": scene.player_grid_visible,
        # Bis Format 2 (7a2): teilweise Maske wird als zugedeckt gespeichert (sichere Richtung)
        "fog": {"all_covered": not scene.fog.all_revealed},
        "tokens": [
            {
                "id": t.id,
                "x": t.x,
                "y": t.y,
                "color": t.color,
                "visible_to_players": t.visible_to_players,
                "size_cells": t.size_cells,
            }
            for t in sorted(scene.tokens.values(), key=lambda t: t.id)  # ruhige Git-Diffs
        ],
        "next_token_number": scene.next_token_number,
    }


def atomic_write_text(file: Path, text: str) -> None:
    """Sicheres Schreiben (Prüfung H3): erst komplett serialisiert, dann ``.tmp``
    schreiben, auf die Platte zwingen und ersetzen. Bei kurzer Windows-Sperre
    (Defender, Suche) mehrere Versuche. Die alte Datei bleibt bei Fehlern erhalten.
    """
    data = text.encode(ENCODING)
    tmp = file.with_name(file.name + ".tmp")
    try:
        file.parent.mkdir(parents=True, exist_ok=True)
        with open(tmp, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        for attempt in range(REPLACE_ATTEMPTS):
            try:
                os.replace(tmp, file)
                return
            except PermissionError:
                if attempt == REPLACE_ATTEMPTS - 1:
                    raise
                time.sleep(REPLACE_DELAY_S)
    except OSError as error:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        raise ValueError(f"Speichern fehlgeschlagen ({file.name}): {error}") from error


def save_scene(scene: Scene, map_path: Path, file: Path, base_dir: Path) -> None:
    """Schreibt die Szene nach ``file``. Markiert sie nicht als gespeichert, das
    entscheidet der Aufrufer (Autosave ist keine Speicherung des DM)."""
    text = json.dumps(scene_to_dict(scene, map_path, base_dir), ensure_ascii=False, indent=2)
    atomic_write_text(file, text + "\n")


# --- Laden ---


def _require(data: dict[str, Any], key: str, kind: type | tuple[type, ...], where: str) -> Any:
    if key not in data:
        raise ValueError(f"Feld fehlt: {where}{key}")
    value = data[key]
    # bool ist in Python auch int: für Zahlen ausdrücklich ausschließen
    if isinstance(value, bool) and bool not in (kind if isinstance(kind, tuple) else (kind,)):
        raise ValueError(f"Falscher Typ: {where}{key}")
    if not isinstance(value, kind):
        raise ValueError(f"Falscher Typ: {where}{key}")
    return value


NUMBER = (int, float)


def scene_from_dict(data: Any, base_dir: Path) -> LoadedScene:
    if not isinstance(data, dict):
        raise ValueError("Keine Szenendatei.")
    version = data.get("format")
    if version != FORMAT_VERSION:
        raise ValueError(f"Unbekannte Formatversion: {version!r}")

    map_data = _require(data, "map", dict, "")
    reference = _require(map_data, "path", str, "map.")
    width = _require(map_data, "width", int, "map.")
    height = _require(map_data, "height", int, "map.")
    file_size = map_data.get("file_size")
    if file_size is not None and (isinstance(file_size, bool) or not isinstance(file_size, int)):
        raise ValueError("Falscher Typ: map.file_size")
    if width <= 0 or height <= 0:
        raise ValueError("Kartengröße muss positiv sein.")
    scene = Scene(width, height)

    grid_data = data.get("grid")
    if grid_data is not None:
        if not isinstance(grid_data, dict):
            raise ValueError("Falscher Typ: grid")
        scene.set_grid(
            Grid(
                origin_x=float(_require(grid_data, "origin_x", NUMBER, "grid.")),
                origin_y=float(_require(grid_data, "origin_y", NUMBER, "grid.")),
                cell_size=float(_require(grid_data, "cell_size", NUMBER, "grid.")),
            )
        )
    scene.set_player_grid_visible(_require(data, "player_grid_visible", bool, ""))

    fog_data = _require(data, "fog", dict, "")
    if not _require(fog_data, "all_covered", bool, "fog."):
        scene.reveal_all()

    for index, token_data in enumerate(_require(data, "tokens", list, "")):
        where = f"tokens[{index}]."
        if not isinstance(token_data, dict):
            raise ValueError(f"Falscher Typ: tokens[{index}]")
        token_id = _require(token_data, "id", str, where)
        if not token_id or token_id in scene.tokens:
            raise ValueError(f"Leere oder doppelte Token-ID: {token_id!r}")
        size = float(_require(token_data, "size_cells", NUMBER, where))
        if size not in TOKEN_SIZES:
            raise ValueError(f"Unbekannte Token-Größe: {size}")
        scene.add_token(
            Token(
                id=token_id,
                x=float(_require(token_data, "x", NUMBER, where)),
                y=float(_require(token_data, "y", NUMBER, where)),
                color=_require(token_data, "color", str, where),
                visible_to_players=_require(token_data, "visible_to_players", bool, where),
                size_cells=size,
            )
        )
    scene.set_next_token_number(_require(data, "next_token_number", int, ""))

    # Geladener Stand gilt als gespeichert. players_released bleibt False (E-042).
    scene.mark_saved()
    return LoadedScene(
        scene=scene, map_path=resolve_map(reference, base_dir), map_file_size=file_size
    )


def load_scene(file: Path, base_dir: Path) -> LoadedScene:
    """Liest eine Szenendatei. Jeder Fehler kommt als ``ValueError`` an (Prüfung N2)."""
    try:
        data = json.loads(file.read_text(encoding=ENCODING))
        return scene_from_dict(data, base_dir)
    except ValueError as error:
        if isinstance(error, json.JSONDecodeError):
            raise ValueError(f"Szenendatei ist beschädigt ({file.name}): {error}") from error
        raise
    except (OSError, TypeError, KeyError, AttributeError) as error:
        raise ValueError(f"Szene konnte nicht geladen werden ({file.name}): {error}") from error


# --- Szenenordner (E-043) ---

SCENE_FILE_NAME = "scene.json"
AUTOSAVE_FILE_NAME = "autosave.json"
# Autosave für Szenen ohne Namen (Entscheidung Emil, Variante a). Kein gültiger Szenenname.
UNSAVED_SCENE_DIR = "_ungespeichert"
_FORBIDDEN_NAME_CHARS = set(r'<>:"/\|?*')
_RESERVED_NAMES = (
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(1, 10)}
    | {f"LPT{i}" for i in range(1, 10)}
)


def check_scene_name(name: str) -> str:
    """Prüft einen Szenennamen als Windows-Ordnernamen. Gibt ihn bereinigt zurück."""
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("Der Name ist leer.")
    if any(c in _FORBIDDEN_NAME_CHARS or ord(c) < 32 for c in cleaned):
        raise ValueError(r'Der Name darf keines dieser Zeichen enthalten: < > : " / \ | ? *')
    if cleaned.endswith(".") or cleaned.upper().split(".")[0] in _RESERVED_NAMES:
        raise ValueError(f"Windows erlaubt diesen Namen nicht: {cleaned}")
    if cleaned.casefold() == UNSAVED_SCENE_DIR:
        raise ValueError(f"Der Name {cleaned} ist für die automatische Sicherung reserviert.")
    return cleaned


def scene_file(scenes_dir: Path, name: str) -> Path:
    return scenes_dir / check_scene_name(name) / SCENE_FILE_NAME


def list_scenes(scenes_dir: Path) -> list[str]:
    """Namen aller gespeicherten Szenen, alphabetisch."""
    if not scenes_dir.is_dir():
        return []
    return sorted(
        (p.name for p in scenes_dir.iterdir() if (p / SCENE_FILE_NAME).is_file()),
        key=str.casefold,
    )


def autosave_file(scenes_dir: Path, name: str | None) -> Path:
    """Ziel des Autosave: Ordner der Szene, ohne Namen ``_ungespeichert`` (6b)."""
    folder = UNSAVED_SCENE_DIR if name is None else check_scene_name(name)
    return scenes_dir / folder / AUTOSAVE_FILE_NAME


def remove_file(file: Path) -> None:
    """Löscht eine Datei, falls vorhanden. Fehler sind hier nicht kritisch."""
    try:
        file.unlink(missing_ok=True)
    except OSError:
        pass
