"""Szenen speichern und laden (K7). Ohne Qt, nur ``core``.

Format: JSON, UTF-8, eingerückt, für Menschen lesbar und per Git vergleichbar.

Regeln (Prüfung in frischer Sitzung, M2, M4, neu gefasst nach E-065, M8):
- Neue optionale Felder erhöhen ``format`` nicht. Die Version steigt, wenn eine
  alte Programmfassung die Datei falsch lesen oder beim erneuten Speichern Daten
  verlieren würde. Alte Versionen zu lesen bleibt Pflicht
  (``tests/data/scene_format1.json``).
- Format 3 (Wände und Türen, W1, W2) wird nur geschrieben, wenn die Szene Wände
  hat oder schon einmal hatte (``keeps_format3``, E-064). Sonst bleibt es bei
  Format 2, damit der Stand ``m1b`` die Datei öffnet (E-063).
- Wandliste beim Laden (E-065): Strukturfehler brechen ab, Regelverstöße
  (Länge null, Überlappung) werden bereinigt und als Warnung gemeldet.
- Pfade werden mit ``/`` gespeichert, relativ zum Basisordner, wenn die Datei
  darin liegt, sonst absolut.
- Nach außen gibt es nur ``ValueError`` mit verständlicher Meldung.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import math
import os
import re
import time
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from dnd_tool.core.grid import MIN_CELL_PX, Grid
from dnd_tool.core.scene import (
    DEFAULT_FEET_PER_CELL,
    LIGHT_AREA_LEVELS,
    LIGHT_BRIGHT,
    LIGHT_EDGE_MARGIN,
    LIGHT_KINDS,
    LIGHT_LEVELS,
    MASK_SCALE,
    NOTES_MAX,
    TOKEN_COLORS,
    TOKEN_SIZES,
    LightSource,
    Scene,
    Token,
    light_name,
    normalize_notes,
    valid_feet_per_cell,
    valid_light_values,
    valid_sight,
)
from dnd_tool.core.walls import DOOR, Wall, check_wall

# Getrennte Konstanten (H2 der Prüfung des Plans 36): "Datei hat Wände" ist nicht "höchste
# geschriebene Version"
FORMAT_WITH_LIGHT_AREAS = 4  # 4: Lichtbereiche (F6, E-133), nur wenn es einen Bereich gibt
FORMAT_WITH_WALLS = 3  # 3: Wände und Türen (W1, W2), auch jede Datei in Format 4
FORMAT_WITHOUT_WALLS = 2  # 2: Fog-Maske in scene.json (F1, E-045). Format 1 lädt weiter.
FORMAT_VERSION = FORMAT_WITH_LIGHT_AREAS  # höchste geschriebene Version
READABLE_VERSIONS = {1, 2, 3, 4}
FOG_ENCODING = "bits+zlib+base64"
FOG_LEVEL = 6  # zlib-Stufe beim Speichern (B10)
LIGHT_AREAS_ENCODING = "bytes+zlib+base64"  # ein Byte je Maskenpunkt, Werte 0 bis 3
ENCODING = "utf-8"  # ausdrücklich: Standard ist UTF-8 erst ab Python 3.15
# Größte Kartenseite beim Laden (E-162, B-13 der Analyse): Die Maße belegen Speicher für
# Fog und Lichtbereiche, bevor das Kartenbild verglichen wird
MAX_MAP_SIDE = 20_000
# Token-Farben in Dateien und Bibliothek (Prüfbefund N6 nach 30)
COLOR_PATTERN = re.compile(r"#[0-9a-fA-F]{6}")
# Ersatz für eine fremde Token-Farbe beim Laden (E-163)
DEFAULT_TOKEN_COLOR = TOKEN_COLORS["Rot"]

# Vollständigkeit (Prüfung M1): Jedes Feld ist entweder gespeichert oder bewusst nicht.
TOKEN_SAVED = {
    "id",
    "x",
    "y",
    "color",
    "visible_to_players",
    "size_cells",
    "image_path",
    "image_sha256",
    "notes",
    "gives_vision",  # nur wenn gesetzt, macht die Szene zu Format 3
    "sight_dim",  # F5: als "sight" mit beiden Schlüsseln, nur wenn nicht unbegrenzt
    "sight_dark",
}
TOKEN_NOT_SAVED = {"diameter"}  # Überbleibsel ohne Grid, Tokens gibt es nur mit Grid
SCENE_SAVED = {
    "map_width",
    "map_height",
    "tokens",
    "fog",
    "grid",
    "player_grid_visible",
    "_next_token_number",
    "walls",  # Format 3
    "_next_wall_number",  # Format 3
    "keeps_format3",  # als Formatversion 3 gespeichert
    "auto_vision",  # Format 3, optional (25b, E-076): nur wenn an
    "ambient_light",  # F5: in jedem Format, nur wenn nicht hell (H1 zu Plan 31)
    "feet_per_cell",  # F5: in jedem Format, sobald bestätigt (E-113, E-114)
    "lights",  # F6: in jedem Format, nur wenn es Lichter gibt (E-117)
    "_next_light_number",  # F6: mit den Lichtern
    "_light_areas",  # F6 Lichtbereiche: Format 4, nur wenn es einen Bereich gibt (E-133)
}
# F6 (E-117): Jedes Feld einer Lichtquelle, token_id als "token", name nur bei eigenem Namen
# (E-124)
LIGHT_SAVED = {"id", "kind", "bright", "dim", "on", "x", "y", "token_id", "name"}
SCENE_NOT_SAVED = {
    "_listeners",
    "players_released",  # nach dem Laden immer gesperrt (E-042)
    "revision",
    "saved_revision",
    "images",  # Bilddaten liegen als eigene Dateien vor, gespeichert wird der Verweis
    "_fog_undo",  # Fog-Verlauf (F7) gilt nur bis zum Schließen
    "_fog_redo",
    "_fog_step",
    "_stroke_open",
    "walls_version",  # Zähler nur für Neuzeichnen und Sicht
    "_wall_undo",  # Wand-Verlauf (W1b) gilt nur bis zum Schließen
    "_wall_redo",
    "_vision_provider",  # Sicht (E-075): vom Startpunkt gesetzt, neu berechnet
    "_vision_key",
    "vision",
    "_failing_vision",  # Sperre während der Meldung einer gescheiterten Sicht (H1, Plan 43)
    "moving",  # laufende Bewegung des DM
    "_seen",  # Zwischenspeicher der Token-Regel (E-081)
    "_levels_key",  # Zwischenspeicher der Spielerstufen
    "_levels",
    "_levels_bytes",
    "feet_per_cell_known",  # über feet_per_cell: fehlt es in der Datei, unbestätigt (H1)
    "light_moving",  # laufendes Ziehen von Lichtern (F6)
    "light_areas_version",  # Zähler nur für den Sichtschlüssel (M1 zu Plan 36)
    "_area_undo",  # Verlauf der Lichtbereiche gilt nur bis zum Schließen, nie geladen (M4)
    "_area_labeler",  # Beschriftung der Bereiche: von der App gesetzt (H4)
}

REPLACE_ATTEMPTS = 5
REPLACE_DELAY_S = 0.2


@dataclass(frozen=True)
class LoadedScene:
    scene: Scene
    map_path: Path
    map_file_size: int | None
    warnings: list[str] = field(default_factory=list)  # z. B. kaputte Fog-Maske (E-045)


# --- Fog-Maske (Format 2) ---


def encode_fog(scene: Scene) -> dict[str, Any]:
    """Maske auf Bits packen, komprimieren, als Text kodieren (eine Zeile in der JSON)."""
    mask = scene.fog.mask_copy()
    packed = np.packbits(mask, axis=None)
    return {
        "scale": MASK_SCALE,
        "width": scene.fog.mask_width,
        "height": scene.fog.mask_height,
        "encoding": FOG_ENCODING,
        # Stufe 6 wie die Lichtbereiche (B10, Plan 49a): je nach Maske deutlich schneller als
        # Stufe 9 (bei fast voller Maske mit Rauschen bis etwa zwölfmal, bei großen Flächen
        # beides unter 1 ms), Datei kaum größer. Ältere Dateien mit Stufe 9 lesen sich gleich
        "data": base64.b64encode(zlib.compress(packed.tobytes(), FOG_LEVEL)).decode("ascii"),
    }


def decode_fog(fog_data: Any, scene: Scene) -> np.ndarray:
    """Liest die Maske. Wirft ValueError bei jedem Fehler. Der Aufrufer lädt dann
    vollständig zugedeckt (E-045), nie aufgedeckt."""
    if not isinstance(fog_data, dict):
        raise ValueError("Fog-Eintrag fehlt oder hat den falschen Typ.")
    if fog_data.get("encoding") != FOG_ENCODING:
        raise ValueError(f"Unbekannte Kodierung der Fog-Maske: {fog_data.get('encoding')!r}")
    if fog_data.get("scale") != MASK_SCALE:
        raise ValueError(
            f"Fog-Maske hat Skalierung {fog_data.get('scale')!r}, erwartet {MASK_SCALE}."
        )
    width, height = fog_data.get("width"), fog_data.get("height")
    # Nur echte ganze Zahlen (N2 der Prüfung zu 45, Plan 53a): 250.0 und True bestünden den
    # Vergleich und brächen später die ganze Szene ab statt zugedeckt zu laden (E-045)
    if type(width) is not int or type(height) is not int:
        raise ValueError(f"Fog-Maske hat Maße {width!r} × {height!r}, keine ganzen Zahlen.")
    if (width, height) != (scene.fog.mask_width, scene.fog.mask_height):
        raise ValueError(
            f"Fog-Maske hat {width!r} × {height!r} Punkte, zur Karte passen "
            f"{scene.fog.mask_width} × {scene.fog.mask_height}."
        )
    data = fog_data.get("data")
    if not isinstance(data, str):
        raise ValueError("Fog-Maske: Daten fehlen.")
    count = width * height
    expected = (count + 7) // 8
    try:
        # Mit Obergrenze wie die Lichtbereiche (B-06 der Analyse): Eine beschädigte Datei darf
        # nicht beliebig anwachsen
        unpacker = zlib.decompressobj()
        raw = unpacker.decompress(base64.b64decode(data, validate=True), expected + 1)
        rest = unpacker.unconsumed_tail or not unpacker.eof or unpacker.unused_data
    except (binascii.Error, zlib.error) as error:
        raise ValueError(f"Fog-Maske ist beschädigt: {error}") from error
    if len(raw) != expected or rest:  # Länge prüfen (Risiko Bitverschiebung)
        raise ValueError("Fog-Maske hat die falsche Länge.")
    bits = np.unpackbits(np.frombuffer(raw, dtype=np.uint8), count=count)
    return bits.reshape(height, width).astype(bool)


def _format_for(scene: Scene) -> int:
    """Format 4 nur mit Lichtbereich (E-133), sonst 3 mit Wänden, sonst 2 (H2 zu Plan 36)."""
    if scene.has_light_areas:
        return FORMAT_WITH_LIGHT_AREAS
    return FORMAT_WITH_WALLS if scene.keeps_format3 else FORMAT_WITHOUT_WALLS


# --- Lichtbereiche (Format 4, F6, E-132 bis E-135) ---
# Eigene Kodierung und eigene Prüfung: Anders als beim Fog bricht jeder Fehler das Laden ab,
# eine Szene ohne ihre Bereiche wäre ein Leck (M7 und M-d der Prüfungen des Plans 36)
LIGHT_AREAS_KEYS = {"scale", "width", "height", "encoding", "data"}


def encode_light_areas(scene: Scene) -> dict[str, Any]:
    areas = scene.light_areas
    return {
        "scale": MASK_SCALE,
        "width": int(areas.shape[1]),
        "height": int(areas.shape[0]),
        "encoding": LIGHT_AREAS_ENCODING,
        # Stufe 6: bei verrauschten Masken ein Siebtel der Zeit von Stufe 9 (gemessen 36a)
        "data": base64.b64encode(zlib.compress(areas.tobytes(), 6)).decode("ascii"),
    }


def decode_light_areas(value: Any, scene: Scene) -> np.ndarray:
    """Liest die Bereichsmaske streng: genaue Schlüssel, Skalierung, Größe der Karte,
    Kodierung, Länge, Werte 0 bis 3, mindestens ein Bereich. Jeder Fehler wirft
    ValueError und bricht das Laden ab."""
    if not isinstance(value, dict) or set(value) != LIGHT_AREAS_KEYS:
        raise ValueError("Falscher Aufbau: light_areas")
    if value["encoding"] != LIGHT_AREAS_ENCODING:
        raise ValueError(f"Unbekannte Kodierung der Lichtbereiche: {value['encoding']!r}")
    # Ganze Zahlen (kein bool, kein float wie 4.0), N-B der Prüfung des Plans 36c
    if type(value["scale"]) is not int or value["scale"] != MASK_SCALE:
        raise ValueError(
            f"Lichtbereiche haben Skalierung {value['scale']!r}, erwartet {MASK_SCALE}."
        )
    width, height = value["width"], value["height"]
    expected = (scene.fog.mask_width, scene.fog.mask_height)
    if type(width) is not int or type(height) is not int or (width, height) != expected:
        raise ValueError(
            f"Lichtbereiche haben {width!r} × {height!r} Punkte, zur Karte passen "
            f"{expected[0]} × {expected[1]}."
        )
    data = value["data"]
    if not isinstance(data, str):
        raise ValueError("Lichtbereiche: Daten fehlen.")
    count = width * height
    try:
        # Mit Obergrenze: Eine beschädigte Datei darf nicht beliebig anwachsen (N-B)
        unpacker = zlib.decompressobj()
        raw = unpacker.decompress(base64.b64decode(data, validate=True), count + 1)
        # Rest: nicht verbraucht, Strom nicht zu Ende oder Bytes hinter dem Ende (N3 nach 36c)
        rest = unpacker.unconsumed_tail or not unpacker.eof or unpacker.unused_data
    except (binascii.Error, zlib.error) as error:
        raise ValueError(f"Lichtbereiche sind beschädigt: {error}") from error
    if len(raw) != count or rest:
        raise ValueError("Lichtbereiche haben die falsche Länge.")
    areas = np.frombuffer(raw, dtype=np.uint8).reshape(height, width).copy()
    if int(areas.max(initial=0)) > max(LIGHT_AREA_LEVELS):
        raise ValueError("Unbekannter Wert in den Lichtbereichen.")
    if not areas.any():
        raise ValueError("Format 4 ohne Lichtbereich: Datei fehlerhaft.")
    return areas


# --- Pfade ---


def plain_absolute(path: Path) -> Path:
    """Absoluter, normalisierter Pfad, ohne Verknüpfungen aufzulösen (E-168). ``resolve()``
    folgt einer Junction bis an ihr Ziel, etwa in den OneDrive-Ordner."""
    return Path(os.path.normpath(path.absolute()))


def project_relative(path: Path, base_dir: Path) -> Path | None:
    """Pfad relativ zum Projektordner, sonst None. Zuerst ohne Auflösen: Liegt ``assets``
    hinter einer Verknüpfung nach OneDrive (E-168), bleibt der Pfad trotzdem relativ. Danach
    wie bisher mit ``resolve()`` (etwa ein Pfad über eine Verknüpfung ins Projekt)."""
    try:
        return plain_absolute(path).relative_to(plain_absolute(base_dir))
    except ValueError:
        pass
    try:
        return path.resolve().relative_to(base_dir.resolve())
    except ValueError, OSError:
        return None


def map_reference(map_path: Path, base_dir: Path) -> str:
    """Kartenpfad für die Datei: relativ zu ``base_dir``, wenn darin, sonst absolut."""
    relative = project_relative(map_path, base_dir)
    if relative is not None:
        return relative.as_posix()
    return map_path.resolve().as_posix()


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
    data: dict[str, Any] = {
        "format": _format_for(scene),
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
        "fog": encode_fog(scene),
        "tokens": [
            _token_to_dict(t, base_dir)
            for t in sorted(scene.tokens.values(), key=lambda t: t.id)  # ruhige Git-Diffs
        ],
        "next_token_number": scene.next_token_number,
    }
    if scene.ambient_light != LIGHT_BRIGHT:
        # In jedem Format, nicht nur in Format 3: Sonst ginge "dunkel" in einer Szene ohne
        # Wände beim Neuladen verloren (Leck, Prüfbefund H1 zu Plan 31). Ältere Stände
        # ignorieren das Feld (E-110)
        data["ambient_light"] = scene.ambient_light
    # In jedem Format wie die Grundhelligkeit (E-113, N4 zu Plan 31b), sobald bestätigt, auch
    # bei 5 (E-114): Nur bei Abweichung geschrieben, fragte eine bestätigte 5 bei jedem
    # Laden erneut. Ein unbestätigter Wert (Abbrechen im Ladedialog, M3 nach dem Bau) wird
    # nicht geschrieben, das nächste Laden fragt wieder
    if scene.feet_per_cell_known:
        data["feet_per_cell"] = scene.feet_per_cell
    if scene.lights:
        # In jedem Format (E-117). Ältere Stände ignorieren das Feld und verlieren die
        # Lichter beim Speichern (E-110): wird dunkler, kein Leck
        data["lights"] = [
            _light_to_dict(li) for li in sorted(scene.lights.values(), key=lambda li: li.id)
        ]
        data["next_light_number"] = scene.next_light_number
    if scene.has_light_areas:
        # Format 4 nur mit Bereich (E-133), sonst bleibt das bisherige Format
        data["light_areas"] = encode_light_areas(scene)
    if scene.keeps_format3 or scene.has_light_areas:  # Format 4 enthält immer Wände
        data["walls"] = [_wall_to_dict(w) for w in scene.walls.values()]
        data["next_wall_number"] = scene.next_wall_number
        if scene.auto_vision:  # optionales Feld: der Spielstand ignoriert es (E-076)
            data["auto_vision"] = True
    return data


def _wall_to_dict(wall: Wall) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": wall.id,
        "x1": wall.x1,
        "y1": wall.y1,
        "x2": wall.x2,
        "y2": wall.y2,
        "kind": wall.kind,
    }
    if wall.is_door:
        data["open"] = wall.open
    return data


def _walls_from_list(items: list[Any]) -> list[Wall]:
    """Strukturprüfung der Wandliste (E-065). Jeder Fehler nennt die Wandnummer."""
    walls: list[Wall] = []
    for index, item in enumerate(items):
        where = f"walls[{index}]."
        try:
            if not isinstance(item, dict):
                raise ValueError("kein Eintrag mit Feldern")
            kind = _require(item, "kind", str, where)
            is_door = kind == DOOR
            wall = Wall(
                id=_require(item, "id", str, where),
                x1=_require(item, "x1", NUMBER, where),
                y1=_require(item, "y1", NUMBER, where),
                x2=_require(item, "x2", NUMBER, where),
                y2=_require(item, "y2", NUMBER, where),
                kind=kind,
                open=_require(item, "open", bool, where) if is_door else False,
            )
            if not is_door and "open" in item:
                raise ValueError(f"Feld {where}open gibt es nur bei Türen")
            check_wall(wall)
        except ValueError as error:
            reason = str(error).rstrip(".")
            raise ValueError(
                f"Wandliste beschädigt bei Wand Nr. {index + 1}: {reason}. Die Szene wurde nicht "
                "geladen, die Datei ist unverändert. Eine ältere Fassung liegt in der "
                "OneDrive-Sicherung."
            ) from error
        walls.append(wall)
    return walls


def _token_to_dict(t: Token, base_dir: Path) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": t.id,
        "x": t.x,
        "y": t.y,
        "color": t.color,
        "visible_to_players": t.visible_to_players,
        "size_cells": t.size_cells,
    }
    if t.notes:  # optionales Feld (T6), Format bleibt 2 (Regel M2)
        data["notes"] = t.notes
    if t.gives_vision:  # Spielerfigur (E-062), nur in Format 3 (keeps_format3)
        data["gives_vision"] = True
    if t.sight_dim is not None or t.sight_dark is not None:
        # F5: immer beide Schlüssel, null heißt unbegrenzt (Prüfbefund H2 zu Plan 31)
        data["sight"] = {"dim": t.sight_dim, "dark": t.sight_dark}
    if t.image_path is not None:  # optionales Feld, Format bleibt 2 (Regel M2)
        data["image"] = {
            "path": map_reference(Path(t.image_path), base_dir),
            "sha256": t.image_sha256,
        }
    return data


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
    if isinstance(value, (int, float)) and not isinstance(value, bool) and not _finite(value):
        # NaN, Unendlich und ganze Zahlen jenseits von float (B-03 der Analyse, E-162)
        raise ValueError(f"Keine endliche Zahl: {where}{key}")
    return value


def _finite(value: float) -> bool:
    try:
        return math.isfinite(value)
    except OverflowError:  # ganze Zahl zu groß für float
        return False


NUMBER = (int, float)


def scene_from_dict(data: Any, base_dir: Path) -> LoadedScene:
    if not isinstance(data, dict):
        raise ValueError("Keine Szenendatei.")
    version = data.get("format")
    if isinstance(version, bool) or version not in READABLE_VERSIONS:
        raise ValueError(f"Unbekannte Formatversion: {version!r}")
    warnings: list[str] = []

    map_data = _require(data, "map", dict, "")
    reference = _require(map_data, "path", str, "map.")
    width = _require(map_data, "width", int, "map.")
    height = _require(map_data, "height", int, "map.")
    file_size = map_data.get("file_size")
    if file_size is not None and (isinstance(file_size, bool) or not isinstance(file_size, int)):
        raise ValueError("Falscher Typ: map.file_size")
    if width <= 0 or height <= 0:
        raise ValueError("Kartengröße muss positiv sein.")
    if max(width, height) > MAX_MAP_SIDE:
        raise ValueError(
            f"Kartengröße {width} × {height} px, höchstens {MAX_MAP_SIDE} px je Seite."
        )
    scene = Scene(width, height)

    grid_data = data.get("grid")
    if grid_data is not None:
        if not isinstance(grid_data, dict):
            raise ValueError("Falscher Typ: grid")
        cell_size = float(_require(grid_data, "cell_size", NUMBER, "grid."))
        if not MIN_CELL_PX <= cell_size <= max(width, height):
            # E-162: wie die Kalibrierung (E-152), höchstens eine Zelle über die ganze Karte
            raise ValueError(
                f"Zellgröße {cell_size:g} px, erlaubt {MIN_CELL_PX:g} bis {max(width, height)} px."
            )
        # Ursprung auf eine Zelle zurückführen wie beim Speichern (N3 der Prüfung zu 45,
        # Plan 53c): Ein riesiger Ursprung aus einer bearbeiteten Datei raste sonst ungenau
        scene.set_grid(
            Grid(
                origin_x=float(_require(grid_data, "origin_x", NUMBER, "grid.")) % cell_size,
                origin_y=float(_require(grid_data, "origin_y", NUMBER, "grid.")) % cell_size,
                cell_size=cell_size,
            )
        )
    scene.set_player_grid_visible(_require(data, "player_grid_visible", bool, ""))

    if version == 1:
        fog_data = _require(data, "fog", dict, "")
        if not _require(fog_data, "all_covered", bool, "fog."):
            scene.reveal_all()
    else:
        try:
            scene.fog.set_mask(decode_fog(data.get("fog"), scene))
        except ValueError as error:
            # Fehlende oder kaputte Maske: vollständig zugedeckt laden, nie aufgedeckt (E-045)
            warnings.append(
                f"{error} Die Szene wurde vollständig zugedeckt geladen, "
                "Tokens und Grid sind erhalten."
            )

    for index, token_data in enumerate(_require(data, "tokens", list, "")):
        where = f"tokens[{index}]."
        if not isinstance(token_data, dict):
            raise ValueError(f"Falscher Typ: tokens[{index}]")
        token_id = _require(token_data, "id", str, where)
        if not token_id or token_id in scene.tokens:
            raise ValueError(f"Leere oder doppelte Token-ID: {token_id!r}")
        size = float(_require(token_data, "size_cells", NUMBER, where))
        notes = token_data.get("notes", "")
        if not isinstance(notes, str):
            raise ValueError(f"Falscher Typ: {where}notes")
        notes = normalize_notes(notes)
        if len(notes) > NOTES_MAX:
            # voller Text bleibt erhalten, Laden geht weiter (Prüfbefund H3)
            warnings.append(
                f"Notiz von Token {token_id} ist mit {len(notes)} Zeichen länger als "
                f"{NOTES_MAX}. Sie bleibt vollständig erhalten, kürze sie beim nächsten Bearbeiten."
            )
        if size not in TOKEN_SIZES:
            raise ValueError(f"Unbekannte Token-Größe: {size}")
        gives_vision = token_data.get("gives_vision", False)
        if not isinstance(gives_vision, bool):
            raise ValueError(f"Falscher Typ: {where}gives_vision")
        sight_dim, sight_dark = _sight_from(token_data, where)
        color = _require(token_data, "color", str, where)
        if not COLOR_PATTERN.fullmatch(color):
            # Fremde Farbe (z. B. "red" aus einer von Hand bearbeiteten Datei): Standardfarbe,
            # sonst sperrte sie als Vorlage die ganze Token-Bibliothek (E-163, B-28)
            warnings.append(
                f"Token {token_id} hatte die unbekannte Farbe {color[:20]!r}, jetzt Rot."
            )
            color = DEFAULT_TOKEN_COLOR
        scene.add_token(
            Token(
                id=token_id,
                x=float(_require(token_data, "x", NUMBER, where)),
                y=float(_require(token_data, "y", NUMBER, where)),
                color=color,
                visible_to_players=_require(token_data, "visible_to_players", bool, where),
                size_cells=size,
                notes=notes,
                gives_vision=gives_vision,
                sight_dim=sight_dim,
                sight_dark=sight_dark,
            )
        )
        if gives_vision:
            scene.keeps_format3 = True  # Spielerfigur: nie zurück zu Format 2
        if "image" in token_data:
            _load_token_image(scene, token_id, token_data["image"], where, base_dir, warnings)
    scene.set_next_token_number(_require(data, "next_token_number", int, ""))

    if version >= FORMAT_WITH_WALLS:
        walls = _walls_from_list(_require(data, "walls", list, ""))
        scene.set_next_wall_number(_require(data, "next_wall_number", int, ""))
        try:
            problems = scene.set_walls(walls)
        except ValueError as error:  # z. B. doppelte ID
            reason = str(error).rstrip(".")
            raise ValueError(
                f"Wandliste beschädigt: {reason}. Die Szene wurde nicht geladen, die Datei "
                "ist unverändert. Eine ältere Fassung liegt in der OneDrive-Sicherung."
            ) from error
        warnings.extend(f"Wandliste bereinigt: {problem}" for problem in problems)
        scene.keeps_format3 = True
        auto_vision = data.get("auto_vision", False)
        if not isinstance(auto_vision, bool):
            raise ValueError("Falscher Typ: auto_vision")
        # Direkt setzen, kein Ereignis: Laden schreibt kein Gedächtnis (E-067). Die Szene
        # ist nach dem Laden ohnehin gesperrt (E-042).
        scene.auto_vision = auto_vision

    # Grundhelligkeit in jedem Format (H1 zu Plan 31), streng geprüft (H2). Direkt gesetzt,
    # kein Ereignis, der geladene Stand gilt ohnehin als gespeichert
    ambient = data.get("ambient_light", LIGHT_BRIGHT)
    if ambient not in LIGHT_LEVELS:
        raise ValueError(f"Unbekannte Lichtstufe: {ambient!r}")
    scene.ambient_light = ambient

    # Fuß pro Feld in jedem Format (E-113), streng geprüft (N4 zu Plan 31b). Fehlt das
    # Feld: 5, aber unbestätigt, das Tool fragt nach dem Laden einmal nach (H1)
    if "feet_per_cell" in data:
        feet = data["feet_per_cell"]
        if not valid_feet_per_cell(feet):
            raise ValueError(f"Unbekannte Angabe Fuß pro Feld: {feet!r}")
        scene.feet_per_cell = feet
        scene.feet_per_cell_known = True
    else:
        scene.feet_per_cell = DEFAULT_FEET_PER_CELL
        scene.feet_per_cell_known = False

    # Lichtquellen in jedem Format, nach Grid und Tokens (N3 der zweiten Prüfung zu Plan
    # 33), streng geprüft (M4 der Prüfung)
    if "lights" in data or "next_light_number" in data:  # Zähler allein auch geprüft (N5)
        _lights_from(data, scene)

    # Lichtbereiche (E-133, M7): in Format 4 Pflicht, in Format 1 bis 3 ein Fehler. Gesetzt
    # ohne Verlaufseintrag, Strg+Z nach dem Laden ändert sie nicht (M4)
    if version >= FORMAT_WITH_LIGHT_AREAS:
        if "light_areas" not in data:
            raise ValueError("Format 4 ohne Lichtbereiche: Datei fehlerhaft.")
        scene.set_light_areas_loaded(decode_light_areas(data["light_areas"], scene))
    elif "light_areas" in data:
        raise ValueError(f"Lichtbereiche in Format {version}: Datei fehlerhaft.")

    # Geladener Stand gilt als gespeichert. players_released bleibt False (E-042).
    scene.clear_fog_history()  # Strg+Z nach dem Laden darf nicht hinter den Stand zurück
    scene.mark_saved()
    return LoadedScene(
        scene=scene,
        map_path=resolve_map(reference, base_dir),
        map_file_size=file_size,
        warnings=warnings,
    )


LIGHT_FREE_KEYS = {"id", "kind", "bright", "dim", "on", "x", "y"}
LIGHT_CARRIED_KEYS = {"id", "kind", "bright", "dim", "on", "token"}
LIGHT_OPTIONAL_KEYS = {"name"}  # Anzeigename (E-124), nur wenn er von der Art abweicht


def _light_to_dict(light: LightSource) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": light.id,
        "kind": light.kind,
        "bright": light.bright,
        "dim": light.dim,
        "on": light.on,
    }
    if light.token_id is not None:
        data["token"] = light.token_id
    else:
        data["x"], data["y"] = light.x, light.y
    if light.name and light.name != LIGHT_KINDS.get(light.kind):
        # Nur ein eigener Name, nie leer: So öffnet der Stand 33 Szenen mit den bisherigen
        # Arten weiter (H1 der Prüfung des Plans 34, E-124)
        data["name"] = light.name
    return data


def _lights_from(data: dict, scene: Scene) -> None:
    """Lichtquellen (F6, E-117, E-118, M4 der Prüfung zu Plan 33). Alles, was nicht genau
    passt, bricht das Laden ab, nie still ein anderes Licht."""
    items = _require(data, "lights", list, "") if "lights" in data else []
    if items and scene.grid is None:
        raise ValueError("Lichter ohne Grid: Die Reichweite braucht das Grid (E-117).")
    carriers: set[str] = set()
    margin = LIGHT_EDGE_MARGIN
    for index, item in enumerate(items):
        where = f"lights[{index}]."
        # Pflicht ⊆ Schlüssel ⊆ Pflicht ∪ {name} (N10 der Prüfung des Plans 34)
        if not isinstance(item, dict) or set(item) - LIGHT_OPTIONAL_KEYS not in (
            LIGHT_FREE_KEYS,
            LIGHT_CARRIED_KEYS,
        ):
            raise ValueError(f"Falscher Aufbau: {where[:-1]}")
        light_id = _require(item, "id", str, where)
        if not light_id or light_id in scene.lights:
            raise ValueError(f"Leere oder doppelte Licht-ID: {light_id!r}")
        kind = _require(item, "kind", str, where)
        if kind not in LIGHT_KINDS:
            raise ValueError(f"Unbekannte Lichtart: {where}kind {kind!r}")
        bright, dim = item["bright"], item["dim"]
        if not valid_light_values(bright, dim):
            raise ValueError(f"Unbekannte Lichtwerte: {where} {bright!r}, {dim!r}")
        on = _require(item, "on", bool, where)
        name = _light_name_from(item, kind, where)
        if "token" in item:
            token_id = _require(item, "token", str, where)
            if token_id not in scene.tokens:
                raise ValueError(f"Licht an unbekanntem Token: {where}token {token_id!r}")
            if token_id in carriers:
                raise ValueError(f"Mehr als ein Licht an Token {token_id!r}")
            carriers.add(token_id)
            light = LightSource(light_id, kind, bright, dim, on, None, None, token_id, name)
        else:
            x = _require(item, "x", NUMBER, where)
            y = _require(item, "y", NUMBER, where)
            if not all(math.isfinite(v) for v in (x, y)) or not (
                margin <= x <= scene.map_width - margin and margin <= y <= scene.map_height - margin
            ):
                raise ValueError(f"Licht außerhalb der Karte: {where} {x!r}, {y!r}")
            light = LightSource(light_id, kind, bright, dim, on, float(x), float(y), None, name)
        scene.lights[light_id] = light
    scene.set_next_light_number(_require(data, "next_light_number", int, ""))


def _light_name_from(item: dict, kind: str, where: str) -> str:
    """Anzeigename eines Lichts (E-124, M4 und N10 der Prüfungen des Plans 34). Fehlt er:
    Name der Art. Sonst Text, nicht leer, bereits bereinigt, höchstens 60 Zeichen, alles
    andere bricht ab. Gleich dem Namen der Art: auf "" normalisiert (nicht kaputt)."""
    if "name" not in item:
        return ""
    name = item["name"]
    if not isinstance(name, str) or not name:
        raise ValueError(f"Falscher Lichtname: {where}name {name!r}")
    try:
        cleaned = light_name(kind, name)
    except ValueError as error:
        raise ValueError(f"Falscher Lichtname: {where}name: {error}") from error
    if (cleaned or LIGHT_KINDS[kind]) != name:
        raise ValueError(f"Lichtname nicht bereinigt: {where}name {name!r}")
    return cleaned


def _sight_from(token_data: dict, where: str) -> tuple[int | None, int | None]:
    """Sichtweiten eines Tokens (F5). Fehlt "sight": unbegrenzt. Sonst ein Objekt mit genau
    den Schlüsseln "dim" und "dark", Werte ganze Zahlen aus SIGHT_RANGES oder null. Alles
    andere bricht das Laden ab, nie still unbegrenzt (Prüfbefunde H2, M-c zu Plan 31)."""
    if "sight" not in token_data:
        return None, None
    sight = token_data["sight"]
    if not isinstance(sight, dict) or set(sight) != {"dim", "dark"}:
        raise ValueError(f"Falscher Aufbau: {where}sight braucht genau dim und dark")
    dim, dark = sight["dim"], sight["dark"]
    if not (valid_sight(dim) and valid_sight(dark)):
        raise ValueError(
            f"Unbekannte Sichtweite: {where}sight {dim!r}, {dark!r}. Sichtweiten stehen in "
            "Fuß (0, 30, 60, 90, 120), ältere Angaben in Feldern gelten nicht mehr (E-113)"
        )
    return dim, dark


def _load_token_image(
    scene: Scene,
    token_id: str,
    image: Any,
    where: str,
    base_dir: Path,
    warnings: list[str],
) -> None:
    """Bildverweis eines Tokens laden (T1, E-048).

    Fehlt die Datei, bleibt der Verweis erhalten (Prüfung H2). Weicht die Prüfsumme
    ab, wird das neue Bild geladen und gewarnt (M4). Ob die Datei ein Bild ist,
    prüft erst die Qt-Seite (M1).
    """
    if not isinstance(image, dict):
        raise ValueError(f"Falscher Typ: {where}image")
    reference = _require(image, "path", str, f"{where}image.")
    sha = image.get("sha256")
    if sha is not None and not isinstance(sha, str):
        raise ValueError(f"Falscher Typ: {where}image.sha256")
    path = resolve_map(reference, base_dir)
    path_text = plain_absolute(path).as_posix()  # nicht durch Verknüpfungen (E-168)
    try:
        data = path.read_bytes()
    except OSError:
        warnings.append(
            f"Token-Bild nicht gefunden: {path.name}. Das Token wird als Farbkreis gezeigt, "
            "der Verweis bleibt beim Speichern erhalten."
        )
        scene.set_token_image_ref(token_id, path_text, sha)
        return
    if sha is not None and hashlib.sha256(data).hexdigest() != sha:
        warnings.append(f"Token-Bild {path.name} wurde seit dem Speichern geändert.")
    scene.set_token_image(token_id, path_text, data)


def load_scene(file: Path, base_dir: Path) -> LoadedScene:
    """Liest eine Szenendatei. Jeder Fehler kommt als ``ValueError`` an (Prüfung N2)."""
    try:
        data = json.loads(file.read_text(encoding=ENCODING))
        return scene_from_dict(data, base_dir)
    except ValueError as error:
        if isinstance(error, json.JSONDecodeError):
            raise ValueError(f"Szenendatei ist beschädigt ({file.name}): {error}") from error
        raise
    except RecursionError as error:  # zu tief verschachtelt (B-04 der Analyse)
        raise ValueError(
            f"Szenendatei ist beschädigt ({file.name}): zu tief verschachtelt."
        ) from error
    except (OSError, TypeError, KeyError, AttributeError, OverflowError) as error:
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


def scenes_for_map(scenes_dir: Path, base_dir: Path, map_path: Path) -> list[str]:
    """Gespeicherte Szenen zu dieser Karte, zuletzt gespeicherte zuerst (Nachtrag K7).

    Zuordnung (Entscheidung Emil, Variante a): gleicher Pfad oder gleicher Dateiname mit
    gleicher Dateigröße. So werden Szenen auch nach dem Verschieben einer Karte gefunden.
    Unlesbare Szenendateien werden übersprungen.
    """
    try:
        target = map_path.resolve()
        size = map_path.stat().st_size
    except OSError:
        return []
    found: list[tuple[float, str]] = []
    for name in list_scenes(scenes_dir):
        file = scenes_dir / name / SCENE_FILE_NAME
        try:
            data = json.loads(file.read_text(encoding=ENCODING))
            map_data = data["map"]
            reference = map_data["path"]
            stored = resolve_map(reference, base_dir).resolve()
            same_path = stored == target
            same_file = Path(reference).name == map_path.name and map_data.get("file_size") == size
            if same_path or same_file:
                found.append((file.stat().st_mtime, name))
        except OSError, ValueError, KeyError, TypeError, RecursionError:  # B-04
            continue
    return [name for _, name in sorted(found, reverse=True)]
