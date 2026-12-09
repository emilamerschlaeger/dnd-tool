"""Kürzel des DM-Fensters (B2, E-052): eine zentrale Liste.

Aus dieser Liste entstehen die Tastenbelegung, die Tooltips der Knöpfe und die
Übersicht unter F1. Grundsatz: Was den Spielern etwas zeigt oder verdeckt, nur mit
Strg+Umschalt. Kürzel wirken nur bei aktivem DM-Fenster.
"""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence

# Modi des DM-Fensters
NORMAL = "normal"
BRUSH = "brush"  # Fog-Pinsel (F1)
PICK = "pick"  # Grid kalibrieren (K3)
WALL_DRAW = "wall_draw"  # Wände zeichnen (W1b)
WALL_SELECT = "wall_select"  # Wände auswählen (W1b)
DOOR_PLACE = "door_place"  # Türen setzen (W2)
LIGHT_AREA = "light_area"  # Lichtbereiche füllen (F6, Einheit 36b)

WALL_MODES = frozenset({WALL_DRAW, WALL_SELECT, DOOR_PLACE})
ALL_MODES = frozenset({NORMAL, BRUSH, PICK, LIGHT_AREA}) | WALL_MODES
NORMAL_ONLY = frozenset({NORMAL})
NORMAL_AND_BRUSH = frozenset({NORMAL, BRUSH})
# Werkzeugwechsel direkt zwischen Pinsel, Wand-Werkzeugen und Lichtbereich (nicht beim
# Kalibrieren)
TOOLS = NORMAL_AND_BRUSH | WALL_MODES | {LIGHT_AREA}


@dataclass(frozen=True, slots=True)
class Shortcut:
    name: str
    keys: tuple[str, ...]  # Qt-Schreibweise, angezeigt in Tooltip und Übersicht
    description: str
    group: str
    modes: frozenset[str] = NORMAL_ONLY
    target: str | None = None  # Knopf im DM-Fenster, dessen Tooltip das Kürzel zeigt
    # Weitere Tasten mit derselben Wirkung, nicht angezeigt (z. B. Ziffernblock,
    # deutsche Belegung: Umschalt+Plus kommt dort als "*")
    extra_keys: tuple[str, ...] = ()
    in_view: bool = False  # von der Kartenansicht selbst behandelt (Esc)

    @property
    def all_keys(self) -> tuple[str, ...]:
        return self.keys + self.extra_keys


TOKEN = "Tokens"
FOG = "Fog"
GRID = "Grid"
WALLS = "Wände"
VIEW = "Ansicht"
PLAYERS = "Spieler"
FILE = "Datei"
GENERAL = "Allgemein"

SHORTCUTS: tuple[Shortcut, ...] = (
    # Tokens
    Shortcut(
        "toggle_visibility",
        ("Ctrl+Shift+H",),
        "Markierte Tokens für Spieler zeigen oder verbergen",
        TOKEN,
        target="action_toggle",
    ),
    Shortcut(
        "delete",
        ("Del",),
        "Markierte Tokens löschen (im Wand-Auswählen: gewählte Wand)",
        TOKEN,
        modes=NORMAL_ONLY | {WALL_SELECT},
    ),
    Shortcut("duplicate", ("Ctrl+D",), "Markierte Tokens duplizieren (Kopie versteckt)", TOKEN),
    Shortcut("notes", ("N",), "Notiz bearbeiten (genau ein Token markiert)", TOKEN),
    Shortcut("move_left", ("Left",), "Markierte Tokens ein Feld nach links", TOKEN),
    Shortcut("move_right", ("Right",), "Markierte Tokens ein Feld nach rechts", TOKEN),
    Shortcut("move_up", ("Up",), "Markierte Tokens ein Feld nach oben", TOKEN),
    Shortcut("move_down", ("Down",), "Markierte Tokens ein Feld nach unten", TOKEN),
    # Fog
    Shortcut("brush", ("F",), "Fog-Pinsel an/aus", FOG, modes=TOOLS, target="action_brush"),
    Shortcut(
        "brush_smaller",
        ("[", "PgDown"),
        "Pinsel kleiner",
        FOG,
        modes=NORMAL_AND_BRUSH,
        target="brush_size_button",
        extra_keys=("Ctrl+Alt+[",),  # AltGr+8 auf deutscher Tastatur
    ),
    Shortcut(
        "brush_bigger",
        ("]", "PgUp"),
        "Pinsel größer",
        FOG,
        modes=NORMAL_AND_BRUSH,
        target="brush_size_button",
        extra_keys=("Ctrl+Alt+]",),  # AltGr+9 auf deutscher Tastatur
    ),
    # Im Wand-Werkzeug nehmen dieselben Tasten Wandänderungen zurück (E-064), im
    # Lichtbereich-Werkzeug nur Bereiche, nie den Fog (E-134)
    Shortcut(
        "undo_fog",
        ("Ctrl+Z",),
        "Fog: Schritt zurück (im Wand-Werkzeug: Wände, im Lichtbereich: Bereiche)",
        FOG,
        modes=TOOLS,
    ),
    Shortcut(
        "redo_fog",
        ("Ctrl+Y",),
        "Fog: Schritt vor (im Wand-Werkzeug: Wände, im Lichtbereich ohne Wirkung)",
        FOG,
        modes=TOOLS - {LIGHT_AREA},
    ),
    Shortcut("reveal_all", ("Ctrl+Shift+A",), "Alles aufdecken", FOG, target="action_reveal"),
    Shortcut("cover_all", ("Ctrl+Shift+V",), "Alles zudecken", FOG, target="action_cover"),
    # Grid
    Shortcut("grid_dm", ("G",), "Grid im DM-Fenster an/aus", GRID, target="action_grid_dm"),
    Shortcut(
        "grid_player",
        ("Shift+G",),
        "Grid bei den Spielern an/aus",
        GRID,
        target="action_grid_player",
    ),
    Shortcut("calibrate", ("K",), "Grid kalibrieren", GRID, target="action_grid"),
    # Wände (W1b)
    Shortcut(
        "walls_draw",
        ("W",),
        "Wände zeichnen an/aus (Strg: waagerecht/senkrecht, Alt: Gitter)",
        WALLS,
        modes=TOOLS,
        target="action_walls_draw",
    ),
    Shortcut(
        "walls_select",
        ("Shift+W",),
        "Wände auswählen an/aus",
        WALLS,
        modes=TOOLS,
        target="action_walls_select",
    ),
    Shortcut(
        "doors",
        ("T",),
        "Türen setzen an/aus (Klick auf eine Wand: ein Feld, Ziehen: frei)",
        WALLS,
        modes=TOOLS,
        target="action_doors",
    ),
    Shortcut(
        "light_areas",
        ("L",),
        "Lichtbereich an/aus (Klick: Vorschau, zweiter Klick: übernehmen)",
        WALLS,
        modes=TOOLS,
        target="action_light_areas",
    ),
    Shortcut(
        "vision_preview",
        ("V",),
        "Sicht-Vorschau der Spielerfiguren an/aus (nur DM-Fenster)",
        WALLS,
        modes=TOOLS,
        target="action_vision",
    ),
    # Ansicht
    Shortcut(
        "dm_zoom_in",
        ("+",),
        "DM-Fenster hineinzoomen",
        VIEW,
        modes=ALL_MODES,
        extra_keys=("Num++",),
    ),
    Shortcut(
        "dm_zoom_out",
        ("-",),
        "DM-Fenster herauszoomen",
        VIEW,
        modes=ALL_MODES,
        extra_keys=("Num+-",),
    ),
    # Spieler
    Shortcut(
        "player_zoom_in",
        ("Shift++",),
        "Spieler hineinzoomen",
        PLAYERS,
        extra_keys=("Shift+*", "Shift+Num++"),
    ),
    Shortcut(
        "player_zoom_out",
        ("Shift+-",),
        "Spieler herauszoomen",
        PLAYERS,
        extra_keys=("Shift+_", "Shift+Num+-"),
    ),
    Shortcut(
        "player_here",
        ("S",),
        "Spieler-Ausschnitt auf die Mitte des DM-Fensters",
        PLAYERS,
        target="action_player_here",
    ),
    Shortcut(
        "player_all", ("Shift+S",), "Spieler: ganze Karte", PLAYERS, target="action_player_all"
    ),
    Shortcut(
        "player_fullscreen",
        ("F11",),
        "Spielerfenster Vollbild an/aus",
        PLAYERS,
        target="action_player_fullscreen",
    ),
    Shortcut(
        "auto_vision",
        ("Ctrl+Shift+U",),
        "Automatische Sicht für die Spieler an/aus (aus sperrt bis Szene zeigen)",
        PLAYERS,
        target="action_auto_vision",
    ),
    Shortcut(
        "release",
        ("Ctrl+Shift+Return",),
        "Szene den Spielern zeigen",
        PLAYERS,
        target="action_release",
    ),
    Shortcut(
        "lock_players",
        ("Ctrl+Shift+P",),
        "Spieler ausblenden bis Szene zeigen (Fog, Sicht und Tokens bleiben)",
        PLAYERS,
        modes=ALL_MODES,  # Ausblenden verrät nie etwas, auch mitten im Pinseln
        target="action_lock_players",
    ),
    # Datei
    Shortcut("save", ("Ctrl+S",), "Szene speichern", FILE, target="action_save"),
    # Kein Kürzel für "Speichern unter" (Wunsch Emil, Abnahme M1b): nur über den Knopf
    Shortcut("open_map", ("Ctrl+O",), "Karte öffnen", FILE, target="action_open"),
    Shortcut("load", ("Ctrl+L",), "Szene laden", FILE, target="action_load"),
    # Allgemein
    Shortcut(
        "escape",
        ("Esc",),
        "Pinsel, Kalibrieren, Wand-Werkzeug oder Lichtbereich beenden (zuerst Linienzug "
        "oder Vorschau)",
        GENERAL,
        modes=ALL_MODES,
        in_view=True,
    ),
    Shortcut("help", ("F1",), "Diese Übersicht", GENERAL, modes=ALL_MODES),
)

BY_NAME: dict[str, Shortcut] = {s.name: s for s in SHORTCUTS}

_KEY_NAMES: dict[Qt.Key, str] = {
    Qt.Key.Key_Return: "Eingabe",
    Qt.Key.Key_Delete: "Entf",
    Qt.Key.Key_PageDown: "Bild ab",
    Qt.Key.Key_PageUp: "Bild auf",
    Qt.Key.Key_Escape: "Esc",
    Qt.Key.Key_Left: "Pfeil links",
    Qt.Key.Key_Right: "Pfeil rechts",
    Qt.Key.Key_Up: "Pfeil hoch",
    Qt.Key.Key_Down: "Pfeil runter",
    Qt.Key.Key_Plus: "Plus",
    Qt.Key.Key_Minus: "Minus",
}

_MODIFIER_NAMES = (
    (Qt.KeyboardModifier.ControlModifier, "Strg"),
    (Qt.KeyboardModifier.AltModifier, "Alt"),
    (Qt.KeyboardModifier.ShiftModifier, "Umschalt"),
)


def normalized(key: str) -> str:
    """Einheitliche Schreibweise, z. B. für den Test auf doppelte Kürzel."""
    return QKeySequence(key).toString(QKeySequence.SequenceFormat.PortableText)


def display(key: str) -> str:
    """Deutsche Anzeige, z. B. "Ctrl+Shift+Return" -> "Strg+Umschalt+Eingabe"."""
    combination = QKeySequence(key)[0]
    modifiers = combination.keyboardModifiers()
    parts = [name for flag, name in _MODIFIER_NAMES if modifiers & flag]
    qt_key = combination.key()
    name = _KEY_NAMES.get(qt_key)
    if name is None:
        name = QKeySequence(qt_key).toString(QKeySequence.SequenceFormat.PortableText)
    return "+".join([*parts, name])


def keys_text(name: str) -> str:
    """Angezeigte Tasten eines Kürzels, z. B. "[ / Bild ab"."""
    return " / ".join(display(k) for k in BY_NAME[name].keys)


def overview_rows() -> list[tuple[str, str, str]]:
    """Zeilen der Übersicht (F1): Gruppe, Tasten, Beschreibung, in Listenreihenfolge."""
    return [(s.group, keys_text(s.name), s.description) for s in SHORTCUTS]
