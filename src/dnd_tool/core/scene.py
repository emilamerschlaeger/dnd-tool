"""Szenenmodell ohne Qt: Karte, Tokens, Fog.

Das Modell ist die einzige Wahrheit (E-034). Änderungen laufen nur über die
Methoden von ``Scene``. Danach werden alle Listener ohne Argumente benachrichtigt.
Die Spielersicht entsteht daraus nur über ``project()`` (E-039).
"""

from __future__ import annotations

import hashlib
import math
import traceback
import zlib
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

import numpy as np

from dnd_tool.core.grid import Grid
from dnd_tool.core.names import clean_name
from dnd_tool.core.walls import (
    DOOR,
    LENGTH_EPS,
    WALL,
    Wall,
    move_point,
    normalize_walls,
    split_at_points,
)

if TYPE_CHECKING:  # nur für die Typangabe, library importiert scene (T4)
    from dnd_tool.core.library import TokenTemplate

Listener = Callable[[], None]
# Rechenfunktion der Sicht, vom Startpunkt gesetzt (E-075). Rückgabe: Ergebnis von vision
VisionProvider = Callable[["Scene"], object]
# Beschriftung der Lichtbereiche (E-135): Wände der Szene → Bereichsnummer je Maskenpunkt.
# Liegt in ``vision``, die App reicht sie herein (H4 der Prüfung des Plans 36)
AreaLabeler = Callable[[Iterable["Wall"]], np.ndarray]

# Ereignisse, bei denen Gedächtnis entsteht (E-067): nur diese, nur hier gemeldet
EVENT_DROP = "ablegen"
EVENT_DOOR = "tür"
EVENT_SWITCH_ON = "sicht einschalten"
EVENT_RELEASE = "szene zeigen"
MEMORY_EVENTS = frozenset({EVENT_DROP, EVENT_DOOR, EVENT_SWITCH_ON, EVENT_RELEASE})

# D&D-Größen in Feldern (T2): Winzig, Mittel, Groß, Riesig, Gigantisch
TOKEN_SIZES: dict[float, str] = {
    0.5: "Winzig",
    1.0: "Mittel",
    2.0: "Groß",
    3.0: "Riesig",
    4.0: "Gigantisch",
}

# Lichtstufen und Sichtweiten (F5, E-109 bis E-113). Sichtweiten in Fuß (E-112, E-113),
# None heißt unbegrenzt. Nur ganze Zahlen, kein bool (Prüfbefund M-c)
LIGHT_BRIGHT = "hell"
LIGHT_DIM = "dämmrig"
LIGHT_DARK = "dunkel"
LIGHT_LEVELS = (LIGHT_BRIGHT, LIGHT_DIM, LIGHT_DARK)
SIGHT_RANGES = (0, 30, 60, 90, 120)
# Sichtweiten neuer Tokens (E-143): dämmrig unbegrenzt (nach D&D sieht jeder im Dämmrigen),
# dunkel 0 Fuß (ohne Dunkelsicht nichts). Das Feld im Datenmodell bleibt unbegrenzt, damit
# geladene Szenen ohne Sicht unbegrenzt bleiben
NEW_TOKEN_SIGHT_DIM: int | None = None
NEW_TOKEN_SIGHT_DARK: int | None = 0
# Fuß pro Gridfeld je Szene (E-113): 5, 10, 20 bis 100, Standard 5
FEET_PER_CELL_CHOICES = (5, *range(10, 101, 10))
DEFAULT_FEET_PER_CELL = 5


def valid_sight(value: object) -> bool:
    """Erlaubte Sichtweite: None oder eine ganze Zahl aus SIGHT_RANGES (kein bool, kein
    float)."""
    return value is None or (type(value) is int and value in SIGHT_RANGES)


def valid_feet_per_cell(value: object) -> bool:
    """Erlaubte Fuß pro Feld: ganze Zahl aus FEET_PER_CELL_CHOICES (kein bool, kein float)."""
    return type(value) is int and value in FEET_PER_CELL_CHOICES


# Lichtquellen (F6, E-116 bis E-118, E-123 bis E-125). Art als feste Kennung (N2 zur
# Prüfung des Plans 33) mit Anzeigename. Die Liste ist geschlossen: Jede neue Art bricht
# ältere Stände (H1 der Prüfung des Plans 34), deshalb Magie schon jetzt (M7)
LIGHT_KINDS: dict[str, str] = {
    "candle": "Kerze",
    "lamp": "Lampe",
    "lantern_hooded": "Laterne mit Kapuze",
    "lantern_hood_down": "Laterne, Kapuze unten",
    "torch": "Fackel",
    "fire": "Feuer",
    "magic": "Magie",
    "other": "Sonstiges",
}
# Vorgaben nach den freien Regeln D&D 5e 2024 (E-116): hell in Fuß, dämmrig in Fuß dahinter.
# Nur die fünf Regelarten. Feuer, Magie und Sonstiges haben keinen Regelwert, ihre Werte gibt
# der DM in einer eigenen Vorlage an (E-124). Keine Blendlaterne (Kegel, Merkposten)
LIGHT_DEFAULTS: dict[str, tuple[int, int]] = {
    "candle": (5, 5),
    "lamp": (15, 30),
    "lantern_hooded": (30, 30),
    "lantern_hood_down": (0, 5),
    "torch": (20, 20),
}
LIGHT_NAME_SUBJECT = "Der Lichtname"  # Fehlertext von clean_name (N5 der zweiten Prüfung)
# Lichtbereiche (F6, E-132 bis E-135): ein Wert je Maskenpunkt. Einzige Umrechnungstabelle
# (N1 der Prüfung des Plans 36): 0 heißt Grundhelligkeit, sonst die Stufe
LIGHT_AREA_NONE = 0
LIGHT_AREA_CODES: dict[str, int] = {LIGHT_BRIGHT: 1, LIGHT_DIM: 2, LIGHT_DARK: 3}
LIGHT_AREA_LEVELS: dict[int, str] = {code: level for level, code in LIGHT_AREA_CODES.items()}
LIGHT_AREA_UNDO_STEPS = 20  # wie der Fog, eigener Verlauf (M3 der Prüfung des Plans 36)
# Status "leuchtet" einer Lichtquelle: hier, damit ui_dm ihn ohne vision kennt (Regel: ui_dm
# importiert nur core und ui_common). Die Sicht setzt die Status, die Anzeige liest sie
LIGHT_STATUS_SHINES = "leuchtet"
LIGHT_RANGE_MAX = 120
LIGHT_RANGE_STEP = 5
# Freie Quellen bleiben so weit vom Kartenrand entfernt (H1 der zweiten Prüfung, E-118):
# Auf dem Rand oder in der Ecke versagt die Schattenrechnung
LIGHT_EDGE_MARGIN = 2.0


def valid_light_range(value: object) -> bool:
    """Reichweite einer Lichtquelle in Fuß: ganze Zahl 0 bis 120 in 5er-Schritten."""
    return type(value) is int and 0 <= value <= LIGHT_RANGE_MAX and value % LIGHT_RANGE_STEP == 0


def valid_light_values(bright: object, dim: object) -> bool:
    """Hell und dämmrig gültig und nicht beide 0 (E-117)."""
    return valid_light_range(bright) and valid_light_range(dim) and (bright, dim) != (0, 0)


# Feste Palette bis T1 (eigene Bilder)
TOKEN_COLORS: dict[str, str] = {
    "Rot": "#d03030",
    "Blau": "#3050d0",
    "Grün": "#30a040",
    "Gelb": "#e0c020",
    "Orange": "#e07020",
    "Lila": "#8040c0",
    "Weiß": "#f0f0f0",
    "Schwarz": "#202020",
}


@dataclass
class Token:
    """Token in der Szene. Position in Bildpixeln der Karte (Mittelpunkt).

    Die Größe zählt in Feldern (``size_cells``). ``diameter`` in Pixeln gilt nur,
    solange die Szene kein Grid hat.
    """

    id: str
    x: float
    y: float
    color: str
    visible_to_players: bool = True
    diameter: float = 100.0
    size_cells: float = 1.0
    # T1 (E-048): DM-Felder, nie im Snapshot. Pfad absolut mit "/", Prüfsumme sha256
    image_path: str | None = None
    image_sha256: str | None = None
    # T6 (E-032): Notiz an der Token-Instanz. DM-Feld, nie im Snapshot
    notes: str = ""
    # F2 (E-062, E-075): Spielerfigur, nur sie erzeugt Sicht. Im Snapshot nur als
    # Kennzeichen "player" an Tokens, die die Spieler ohnehin sehen (F8)
    gives_vision: bool = False
    # F5 (E-109 bis E-111): Sichtweite in Feldern bei dämmrig und dunkel, None unbegrenzt.
    # DM-Felder, nie im Snapshot, wirken nur über die Sichtmaske
    sight_dim: int | None = None
    sight_dark: int | None = None


@dataclass
class LightSource:
    """Lichtquelle (F6, E-116 bis E-118). DM-Daten, nie im Snapshot. Entweder frei mit
    Position in Kartenpixeln (ohne Einrasten) oder von einem Token getragen (``token_id``,
    höchstens eine je Token). ``bright`` hell in Fuß, ``dim`` dämmrig in Fuß dahinter.
    ``name`` ist der Anzeigename aus der Vorlage, leer heißt Name der Art (E-123). Letztes
    Feld, damit positionelle Aufrufe gültig bleiben (M4 der zweiten Prüfung)."""

    id: str
    kind: str
    bright: int
    dim: int
    on: bool = True
    x: float | None = None
    y: float | None = None
    token_id: str | None = None
    name: str = ""


def light_name(kind: str, name: str) -> str:
    """Anzeigename für ein Licht: bereinigt, "" wenn er genau dem Namen der Art entspricht
    (dann ist der Roundtrip gleich, M4 der zweiten Prüfung). "" bleibt "". ValueError bei
    unbekannter Art, Namen nur aus Leerraum oder zu langem Namen."""
    if kind not in LIGHT_KINDS:
        raise ValueError(f"Unbekannte Lichtart: {kind!r}")
    if name == "":
        return ""
    cleaned = clean_name(name, LIGHT_NAME_SUBJECT)
    return "" if cleaned == LIGHT_KINDS[kind] else cleaned


def light_label(light: LightSource) -> str:
    """Name zur Anzeige: eigener Name oder Name der Art (M4, M1 der zweiten Prüfung)."""
    return light.name or LIGHT_KINDS.get(light.kind, light.kind)


def normalize_notes(text: str) -> str:
    """Leerraum am Ende abschneiden (Prüfbefund N1). Leer heißt keine Notiz."""
    return text.rstrip()


# Ziel für Fehler, die hinter einem ersten zurückstehen (B4, E-157). Die App setzt den
# zentralen Fehlerfang ein, ohne ihn bleibt die Konsole. core kennt dabei kein Qt
error_sink: Callable[[BaseException], None] | None = None


def _print_error(error: BaseException | None) -> None:
    """Fehler eines Listeners, der hinter einem anderen zurücksteht: an den Fehlerfang,
    sonst oder wenn der selbst scheitert auf die Konsole."""
    if error is None:
        return
    sink = error_sink
    if sink is not None:
        try:
            sink(error)
            return
        except Exception:  # noqa: BLE001 - dann wenigstens die Konsole
            pass
    traceback.print_exception(error)


def _sign(value: int) -> int:
    return (value > 0) - (value < 0)


# Suchreihenfolge um ein Feld (T7): rechts, unten, links, oben, danach Diagonalen
_DIRECTION_ORDER = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}


def _ring_offsets(ring: int) -> list[tuple[int, int]]:
    """Alle Feldversätze mit Abstand ``ring``, gerade Nachbarn vor Diagonalen."""
    offsets = [
        (dx, dy)
        for dx in range(-ring, ring + 1)
        for dy in range(-ring, ring + 1)
        if max(abs(dx), abs(dy)) == ring
    ]

    def priority(offset: tuple[int, int]) -> tuple[int, int]:
        dx, dy = offset
        return (abs(dx) + abs(dy), _DIRECTION_ORDER.get((_sign(dx), _sign(dy)), 4))

    return sorted(offsets, key=priority)


# Rückgängig für Fog (F7, E-046): so viele Schritte werden behalten
FOG_UNDO_STEPS = 20
# Rückgängig im Wand-Werkzeug (W1b, E-064)
WALL_UNDO_STEPS = 20

# Höchstlänge einer Token-Notiz in Zeichen (T6, Prüfbefund H3). Gezählt wird wie in
# Python (ein Emoji ist ein Zeichen).
NOTES_MAX = 2000


# Auflösung der Fog-Maske: ein Maskenpunkt deckt MASK_SCALE × MASK_SCALE Kartenpixel (E-044)
MASK_SCALE = 4


class Fog:
    """Fog der Spielersicht als Bitmaske (F1, E-044).

    ``True`` in der Maske heißt aufgedeckt. Startzustand ist immer vollständig
    zugedeckt (E-040). Punkte außerhalb der Karte gelten als zugedeckt.
    ``version`` steigt bei jeder echten Änderung.
    """

    def __init__(self, map_width: int, map_height: int) -> None:
        self.scale = MASK_SCALE
        self.mask_width = math.ceil(map_width / MASK_SCALE)
        self.mask_height = math.ceil(map_height / MASK_SCALE)
        self._revealed = np.zeros((self.mask_height, self.mask_width), dtype=bool)
        self.version = 0
        self._count = 0  # Zahl der aufgedeckten Maskenpunkte

    @property
    def size(self) -> int:
        return self.mask_width * self.mask_height

    @property
    def all_covered(self) -> bool:
        return self._count == 0

    @property
    def all_revealed(self) -> bool:
        return self._count == self.size

    def is_covered(self, x: float, y: float) -> bool:
        mx = math.floor(x / MASK_SCALE)
        my = math.floor(y / MASK_SCALE)
        if not (0 <= mx < self.mask_width and 0 <= my < self.mask_height):
            return True
        return not bool(self._revealed[my, mx])

    def mask_copy(self) -> np.ndarray:
        return self._revealed.copy()

    def _commit(self) -> None:
        self._count = int(np.count_nonzero(self._revealed))
        self.version += 1

    def _set(self, covered: bool) -> bool:
        if (covered and self.all_covered) or (not covered and self.all_revealed):
            return False
        self._revealed[:] = not covered
        self._commit()
        return True

    def reveal_mask(self, mask: np.ndarray) -> bool:
        """Alle Punkte der Maske aufdecken (Gedächtnis, 25a). True bei echter Änderung."""
        if mask.shape != self._revealed.shape:
            return False
        new = self._revealed | mask
        if np.array_equal(new, self._revealed):
            return False
        self._revealed[:] = new
        self._commit()
        return True

    def set_mask(self, revealed: np.ndarray) -> bool:
        """Ganze Maske setzen (z. B. beim Laden). Form muss passen."""
        if revealed.shape != self._revealed.shape:
            raise ValueError(
                f"Fog-Maske hat {revealed.shape[1]} × {revealed.shape[0]} Punkte, "
                f"erwartet {self.mask_width} × {self.mask_height}."
            )
        new = revealed.astype(bool)
        if np.array_equal(new, self._revealed):
            return False
        self._revealed[:] = new
        self._commit()
        return True

    def paint_circle(self, x: float, y: float, radius: float, reveal: bool) -> bool:
        """Kreis auf- oder zudecken. Betroffen sind alle Maskenpunkte, deren
        Mittelpunkt im Kreis liegt. Bearbeitet nur den Ausschnitt um den Kreis."""
        changed = self._paint(x, y, radius, reveal)
        if changed:
            self._commit()
        return changed

    def paint_circles(self, points: list[tuple[float, float]], radius: float, reveal: bool) -> bool:
        """Mehrere Kreise als eine Änderung (ein Strichabschnitt des Pinsels)."""
        changed = False
        for x, y in points:
            changed = self._paint(x, y, radius, reveal) or changed
        if changed:
            self._commit()
        return changed

    def _paint(self, x: float, y: float, radius: float, reveal: bool) -> bool:
        if radius <= 0:
            return False
        s = MASK_SCALE
        x0 = max(0, math.floor((x - radius) / s))
        x1 = min(self.mask_width, math.ceil((x + radius) / s) + 1)
        y0 = max(0, math.floor((y - radius) / s))
        y1 = min(self.mask_height, math.ceil((y + radius) / s) + 1)
        if x0 >= x1 or y0 >= y1:
            return False
        cx = (np.arange(x0, x1) + 0.5) * s
        cy = (np.arange(y0, y1) + 0.5) * s
        inside = (cx[np.newaxis, :] - x) ** 2 + (cy[:, np.newaxis] - y) ** 2 <= radius**2
        region = self._revealed[y0:y1, x0:x1]
        new = region | inside if reveal else region & ~inside
        if np.array_equal(new, region):
            return False
        self._revealed[y0:y1, x0:x1] = new
        return True


class Scene:
    """Karte mit Tokens und Fog. Meldet jede Änderung an die Listener."""

    def __init__(self, map_width: int, map_height: int) -> None:
        if map_width <= 0 or map_height <= 0:
            raise ValueError("Kartengröße muss positiv sein.")
        self.map_width = map_width
        self.map_height = map_height
        self.tokens: dict[str, Token] = {}
        self.fog = Fog(map_width, map_height)
        self.grid: Grid | None = None  # erst nach Kalibrierung (K3)
        self.player_grid_visible = False  # Grid-Overlay im Spielerfenster (K4)
        self._listeners: list[Listener] = []
        self._next_token_number = 1
        # Bilddaten der Tokens (T1): sha256 -> Dateiinhalt. DM-Daten.
        self.images: dict[str, bytes] = {}
        # Spielerfenster bleibt schwarz, bis ausdrücklich freigegeben (E-042, Prüfung H1).
        # Standard ist bewusst False: Wer vergisst freizugeben, zeigt zu wenig, nie zu viel.
        self.players_released = False
        # Änderungszähler für "ungespeicherte Änderungen" (Prüfung H2) und Autosave (6b)
        self.revision = 0
        self.saved_revision = 0
        # Fog-Verlauf (F7): Masken vor jedem Schritt. Nicht gespeichert, gilt pro Szene.
        # Schritte als (geänderte Punkte, Werte danach), bitweise gepackt (25b)
        self._fog_undo: list[tuple[bytes, bytes]] = []
        self._fog_redo: list[tuple[bytes, bytes]] = []
        self._fog_step: list | None = None  # offen: [geändert, Maske danach, Maske davor]
        self._stroke_open = False
        # Wände und Türen (W1, W2): DM-Daten, nie im Snapshot. Version für den
        # Fingerabdruck der Sicht und das Neuzeichnen (N2, E-065)
        self.walls: dict[str, Wall] = {}
        self.walls_version = 0
        self._next_wall_number = 1
        # Einmal Format 3, immer Format 3 (E-064): Eine alte Programmfassung würde
        # beim Speichern sonst die Wände verlieren
        self.keeps_format3 = False
        # Grundhelligkeit (F5, E-109 bis E-111): richtet die Sichtweiten der Spielerfiguren
        # aus. In jedem Szenenformat gespeichert (H1 der Prüfung), Standard hell
        self.ambient_light = LIGHT_BRIGHT
        # Fuß pro Gridfeld (E-112, E-113): rechnet die Sichtweiten in Felder um. ``known``
        # ist False, wenn eine geladene Datei den Wert nicht enthielt: Das Tool fragt dann
        # einmal nach (Prüfbefund H1 zu Plan 31b)
        self.feet_per_cell = DEFAULT_FEET_PER_CELL
        self.feet_per_cell_known = True
        # Rückgängig im Wand-Werkzeug (E-064): ganze Wandstände, nicht gespeichert
        self._wall_undo: list[dict[str, Wall]] = []
        self._wall_redo: list[dict[str, Wall]] = []
        # Sicht (F2, E-075): Die Rechenfunktion reicht der Startpunkt herein, damit
        # ``core`` ``vision`` nicht importiert. Ergebnis und Status sind DM-Daten.
        self._vision_provider: VisionProvider | None = None
        self._vision_key: tuple | None = None
        self.vision: object | None = None
        self._failing_vision = False
        # Bewegung durch den DM (E-065, E-067): Startpositionen der bewegten Tokens.
        # Solange etwas bewegt wird, rechnet die Sicht mit diesen Positionen.
        self.moving: dict[str, tuple[float, float]] | None = None
        # Lichtquellen (F6, E-116 bis E-118): DM-Daten, in jedem Format gespeichert.
        # Beim Ziehen freier Quellen rechnet das Licht bis zum Loslassen mit der
        # Startposition (wie E-067, M1 und M2 der Prüfungen zu Plan 33)
        self.lights: dict[str, LightSource] = {}
        self._next_light_number = 1
        self.light_moving: dict[str, tuple[float, float]] | None = None
        # Lichtbereiche (F6, E-132 bis E-135): Wert je Maskenpunkt (LIGHT_AREA_CODES), DM-Daten,
        # nie im Snapshot. Die Zählung steht im Licht-Teil des Sichtschlüssels (M1). Eigener
        # Verlauf als Differenzen (Rechteck, alte Werte komprimiert, N2, M-c). Die
        # Beschriftung der Bereiche reicht die App herein (H4, wie die Sicht)
        self._light_areas = np.zeros((self.fog.mask_height, self.fog.mask_width), dtype=np.uint8)
        self._light_areas.setflags(write=False)
        self.light_areas_version = 0
        self._area_undo: list[tuple[int, int, int, int, bytes]] = []
        self._area_labeler: AreaLabeler | None = None
        # Automatische Sicht (F3, 25a): Standard aus. Gespeichert erst ab 25b (E-076)
        self.auto_vision = False
        # Zwischenspeicher der Spielerstufen (levels), nach Fog-Version und Sicht
        self._levels_key: tuple | None = None
        self._levels: np.ndarray | None = None
        self._levels_bytes: tuple | None = None
        self._seen: tuple | None = None  # (Stufen, Stufe 2) für die Token-Regel

    # --- Benachrichtigung ---

    def subscribe(self, listener: Listener) -> None:
        self._listeners.append(listener)

    def _notify(self, event: str | None = None) -> None:
        """Einziger Weg zu den Listenern (Prüfbefund H3 zu 25a). Reihenfolge: Sicht neu,
        dann bei einem gemeldeten Ereignis Gedächtnis schreiben, dann Listener (E-065).

        Im Zweifel zu (M2 der Prüfung nach dem Bau zu 43b): Jeder Listener wird erreicht,
        auch wenn ein früherer oder das Gedächtnis scheitert. Sonst bliebe das
        Spielerfenster auf einem älteren, offeneren Stand. Danach geht der erste Fehler
        weiter. Scheitert die Sicht, meldet ``_refresh_vision`` selbst (H1 zu 41)."""
        self._refresh_vision()
        try:
            if event is not None:
                self._remember(event)
        except BaseException:
            _print_error(self._call_listeners())  # der Fehler des Gedächtnisses geht vor
            raise
        error = self._call_listeners()
        if error is not None:
            raise error

    def _call_listeners(self) -> Exception | None:
        """Ruft alle Listener auf, auch nach einem Fehler. Gibt den ersten Fehler zurück,
        weitere gehen an den zentralen Fehlerfang (``error_sink``, B4)."""
        first: Exception | None = None
        for listener in list(self._listeners):
            try:
                listener()
            except Exception as error:
                if first is None:
                    first = error
                else:
                    _print_error(error)
        return first

    # --- Automatische Sicht und Gedächtnis (F3, E-062 bis E-067, 25a) ---

    def set_auto_vision(self, on: bool) -> None:
        """Schalter "Automatische Sicht". Ausschalten sperrt das Spielerbild bis "Szene
        zeigen" (E-064). Einschalten hebt keine Sperre auf (E-067) und ist ein Ereignis."""
        if self.auto_vision == on:
            return
        self.auto_vision = on
        if on:
            self.keeps_format3 = True  # der Schalter wird in Format 3 gespeichert (25b, E-063)
        else:
            self.players_released = False
        self.revision += 1
        self._notify(EVENT_SWITCH_ON if on else None)

    def forget_explored(self) -> bool:
        """Gedächtnis auf die aktuelle Sicht reduzieren (E-066, Einheit 27b): Aufgedeckt
        bleibt nur, was die Spielerfiguren gerade sehen, alles andere wird zugedeckt, auch
        mit dem Pinsel Aufgedecktes. Nur bei eingeschalteter Sicht. Ein Fog-Schritt, Strg+Z
        stellt den Stand wieder her. Rückgabe: True bei echter Änderung."""
        if not self.auto_vision:
            return False
        mask = getattr(self.vision, "mask", None)
        target = np.zeros_like(self.fog.mask_copy())
        if mask is not None and mask.shape == target.shape:
            target |= mask  # keine Figur sieht etwas: alles zu
        before = self.fog.version
        self._fog_change(lambda: self.fog.set_mask(target))
        return self.fog.version != before

    def _remember(self, event: str) -> None:
        """Aktuelle Sicht ins Gedächtnis (die Fog-Maske "bekannt", E-063). Nur bei Sicht
        an und freigegebener Szene (E-067). Neues Gedächtnis ist eine Inhaltsänderung,
        damit Speichern und Sicherung es erfassen (Prüfbefund M3 zu 25a)."""
        if event not in MEMORY_EVENTS or not (self.auto_vision and self.players_released):
            return
        mask = getattr(self.vision, "mask", None)
        if mask is None or not mask.any():
            return
        if self.fog.reveal_mask(mask):
            self.revision += 1

    def player_levels(self) -> np.ndarray:
        """Stufen für die Spieler (25a): 0 unbekannt, 1 erkundet, 2 sichtbar.

        Sicht aus: alles Bekannte 2, wie heute hell (E-063). Sicht an: 2 in der aktuellen
        Sicht, 1 im Gedächtnis außerhalb, 0 sonst. Sicht an ohne fertige Sicht: nur das
        Gedächtnis, abgedunkelt (sicherer Rückfall, Prüfbefund M2 zu 25a).
        """
        vision_mask = getattr(self.vision, "mask", None) if self.auto_vision else None
        source = (self.fog.version, self.auto_vision, vision_mask)
        cached = self._levels_key
        if (
            cached is not None
            and cached[0] == source[0]
            and cached[1] == source[1]
            and cached[2] is source[2]
        ):
            return self._levels
        known = self.fog.mask_copy()
        if not self.auto_vision:
            levels = known.astype(np.uint8) * 2
        elif vision_mask is None or vision_mask.shape != known.shape:
            levels = known.astype(np.uint8)
        else:
            levels = np.where(vision_mask, np.uint8(2), known.astype(np.uint8))
        levels.setflags(write=False)
        self._levels_key = source
        self._levels = levels
        self._levels_bytes = None
        return levels

    def player_level_bytes(self) -> tuple[bytes, bytes, bool, bool]:
        """Für den Snapshot, zwischengespeichert wie die Stufen: Maske (1 = gesehen),
        Stufen, alles zugedeckt, alles sichtbar."""
        levels = self.player_levels()
        if self._levels_bytes is None:
            seen = levels > 0
            self._levels_bytes = (
                seen.astype(np.uint8).tobytes(),
                levels.tobytes(),
                not bool(seen.any()),
                bool((levels == 2).all()),
            )
        return self._levels_bytes

    def player_seen(self) -> np.ndarray:
        """Was die Spieler gerade sehen (Stufe 2), zwischengespeichert wie die Stufen.
        Sicht aus: das Aufgedeckte. Sicht an: die aktuelle Sicht (E-081)."""
        levels = self.player_levels()
        if self._seen is None or self._seen[0] is not levels:
            seen = levels == 2
            seen.setflags(write=False)
            self._seen = (levels, seen)
        return self._seen[1]

    def token_seen(self, token: Token) -> bool:
        """Token-Regel (E-081, ersetzt E-040 und E-078): Ein Token ist für die Spieler zu
        sehen, sobald mindestens ein Punkt seines Felds gesehen wird, in beiden Modi. Das
        Spielerfenster zeigt davon nur den gesehenen Teil (F8).

        Feld: Quadrat in Token-Größe um die Mitte, halboffen, nach Punktmitten. Hat ein
        sehr kleines Token keinen Punkt, zählt der Punkt unter seiner Mitte."""
        seen = self.player_seen()
        rows, cols = seen.shape
        s = MASK_SCALE
        half = self.token_diameter(token) / 2
        c0 = max(0, math.ceil((token.x - half) / s - 0.5))
        c1 = min(cols, math.ceil((token.x + half) / s - 0.5))
        r0 = max(0, math.ceil((token.y - half) / s - 0.5))
        r1 = min(rows, math.ceil((token.y + half) / s - 0.5))
        if c0 < c1 and r0 < r1:
            return bool(seen[r0:r1, c0:c1].any())
        mx, my = math.floor(token.x / s), math.floor(token.y / s)
        return 0 <= mx < cols and 0 <= my < rows and bool(seen[my, mx])

    # --- Sicht (F2, E-075) ---

    def set_vision_provider(self, provider: VisionProvider | None) -> None:
        self._vision_provider = provider
        self._vision_key = None
        self.vision = None
        self._refresh_vision()

    def vision_figures(self) -> list[dict[str, object]]:
        """Spielerfiguren für die Sicht, je Figur mit Namen (Prüfbefund N4 nach dem Bau 31:
        die beiden Sichtweiten dürfen nicht über die Reihenfolge vertauschbar sein): ID,
        x, y, Durchmesser, sichtbar, Sichtweiten dämmrig und dunkel in Fuß. Bewegte Figuren
        mit ihrer Startposition (E-067)."""
        moving = self.moving or {}
        figures = []
        for token in self.tokens.values():
            if not token.gives_vision:
                continue
            x, y = moving.get(token.id, (token.x, token.y))
            figures.append(
                {
                    "id": token.id,
                    "x": x,
                    "y": y,
                    "diameter": self.token_diameter(token),
                    "visible": token.visible_to_players,
                    "sight_dim": token.sight_dim,
                    "sight_dark": token.sight_dark,
                }
            )
        return figures

    def vision_light(self) -> dict[str, object]:
        """Licht für die Sicht mit Namen (Prüfbefund M2 zu Plan 31b: Feldgröße und Fuß pro
        Feld sind beide Zahlen und dürfen nicht über die Reihenfolge vertauschbar sein):
        Grundhelligkeit, Feldgröße in Kartenpixeln (None ohne Grid), Fuß pro Feld."""
        return {
            "ambient": self.ambient_light,
            "cell": self.grid.cell_size if self.grid is not None else None,
            "feet_per_cell": self.feet_per_cell,
            "sources": tuple(self.vision_lights()),
            # Lichtbereiche (E-132): Maske nur lesbar, im Schlüssel steht nur die Zählung (M1)
            "areas": self._light_areas,
            "areas_version": self.light_areas_version,
        }

    def vision_lights(self) -> list[dict[str, object]]:
        """Lichtquellen für die Sicht mit aufgelösten Werten und Namen (H4 der Prüfung zu
        Plan 33): Position (beim Ziehen die Startposition, bei getragenen die des Trägers
        samt Startposition), Durchmesser und Sichtbarkeit des Trägers (frei: 0 und wahr),
        hell und dämmrig in Fuß, an oder aus. Sortiert nach ID."""
        moving = self.moving or {}
        light_moving = self.light_moving or {}
        sources = []
        for light in sorted(self.lights.values(), key=lambda li: li.id):
            if light.token_id is not None:
                token = self.tokens[light.token_id]
                x, y = moving.get(token.id, (token.x, token.y))
                diameter = self.token_diameter(token)
                visible = token.visible_to_players
            else:
                x, y = light_moving.get(light.id, (light.x, light.y))
                diameter, visible = 0.0, True
            sources.append(
                {
                    "id": light.id,
                    "x": x,
                    "y": y,
                    "diameter": diameter,
                    "visible": visible,
                    "carried": light.token_id is not None,
                    "bright": light.bright,
                    "dim": light.dim,
                    "on": light.on,
                }
            )
        return sources

    def _refresh_vision(self) -> None:
        """Nur bei Änderungen, die die Sicht betreffen (billiger Vergleich vorab). Licht,
        Feldgröße und Fuß pro Feld stehen ausdrücklich im Schlüssel (Prüfbefund H-b zu
        Plan 31, E-113)."""
        if self._vision_provider is None:
            return
        light_values = self.vision_light()
        light_values.pop("areas")  # die Maske nie vergleichen, die Zählung steht im Schlüssel
        sources = tuple(tuple(source.items()) for source in light_values.pop("sources"))
        light = (tuple(sorted(light_values.items())), sources)
        figures = tuple(tuple(figure.items()) for figure in self.vision_figures())
        # Teil 1 sind die Spielerfiguren: end_move unterscheidet daran Ablegen einer Figur
        # (Gedächtnis) von reinem Lichtwechsel (H1 der Prüfung zu Plan 33)
        key = (self.walls_version, figures, light)
        if key == self._vision_key:
            return
        try:
            vision = self._vision_provider(self)
        except BaseException:
            # Im Zweifel zu (B-18 der Analyse): keine Sicht statt der alten, offeneren, und
            # der Schlüssel gilt nicht als gerechnet, die nächste Benachrichtigung rechnet neu
            self.vision = None
            self._vision_key = None
            self._notify_failed_vision()
            raise
        self._vision_key = key
        self.vision = vision

    def _notify_failed_vision(self) -> None:
        """Gescheiterte Sichtrechnung (H1 der Prüfung nach dem Bau zu 41): Alle Listener
        erfahren "keine Sicht", damit das Spielerfenster nicht den alten, offeneren Stand
        behält. Kein Gedächtnis. Fehler der Listener weichen dem ursprünglichen Fehler,
        den der Aufrufer weitergibt. Kein erneuter Eintritt, falls ein Listener wieder
        eine Benachrichtigung auslöst."""
        if self._failing_vision:
            return
        self._failing_vision = True
        try:
            # Der ursprüngliche Fehler geht vor. Fehler der Listener gehen an error_sink, im
            # Betrieb an den zentralen Fehlerfang (E-157), sonst auf die Konsole
            _print_error(self._call_listeners())
        finally:
            self._failing_vision = False

    def begin_move(self, token_ids: list[str]) -> None:
        """DM beginnt eine Bewegung (Ziehen, Gleiten, Pfeiltasten). Die Sicht rechnet
        bis ``end_move`` mit den Startpositionen."""
        if self.moving is None:
            self.moving = {}
        for token_id in token_ids:
            token = self.tokens.get(token_id)
            if token is not None and token_id not in self.moving:
                self.moving[token_id] = (token.x, token.y)

    def end_move(self) -> None:
        """Bewegung beendet (Loslassen, Ende des Gleitens, Moduswechsel): Sicht neu.
        Benachrichtigt nur, wenn sich die Sicht dadurch ändert. Gedächtnis nur, wenn sich
        eine Spielerfigur bewegt hat (E-065): Ändert sich nur das Licht eines getragenen
        Lichts, etwa beim Ablegen eines Monsters mit Fackel, kommt die Benachrichtigung
        ohne Ereignis (H1 und M1 der Prüfungen zu Plan 33)."""
        if self.moving is None:
            return
        self.moving = None
        before = self._vision_key
        self._refresh_vision()
        after = self._vision_key
        if after == before:
            return
        figures_changed = before is None or after is None or before[1] != after[1]
        if figures_changed:
            self._notify(EVENT_DROP)  # Ablegen: Ereignis für das Gedächtnis (H3)
        else:
            self._notify()

    def set_gives_vision(self, token_id: str, gives_vision: bool) -> None:
        """Token als Spielerfigur markieren (E-062). Eine Szene mit Spielerfigur bleibt
        Format 3 (E-064)."""
        token = self.tokens[token_id]
        if token.gives_vision == gives_vision:
            return
        token.gives_vision = gives_vision
        if gives_vision:
            self.keeps_format3 = True
        self._changed()

    def set_token_sight(self, token_id: str, dim: int | None, dark: int | None) -> None:
        """Sichtweiten einer Figur in Fuß (F5, E-113). Kein Ereignis: nur die aktuelle Sicht
        rechnet neu, Gedächtnis erst beim nächsten Ereignis (E-109, wie E-065)."""
        if not (valid_sight(dim) and valid_sight(dark)):
            raise ValueError(f"Unbekannte Sichtweite: {dim!r}, {dark!r}")
        token = self.tokens[token_id]
        if (token.sight_dim, token.sight_dark) == (dim, dark):
            return
        token.sight_dim, token.sight_dark = dim, dark
        self._changed()

    def set_ambient_light(self, level: str) -> None:
        """Grundhelligkeit (F5). Kein Ereignis, wie ``set_token_sight``."""
        if level not in LIGHT_LEVELS:
            raise ValueError(f"Unbekannte Lichtstufe: {level!r}")
        if self.ambient_light == level:
            return
        self.ambient_light = level
        self._changed()

    def set_feet_per_cell(self, feet: int) -> None:
        """Fuß pro Gridfeld (E-113). Kein Ereignis, wie ``set_ambient_light``. Bestätigt
        den Wert: Auch derselbe Wert gilt als Änderung, solange er unbekannt war (H1), damit
        er beim nächsten Speichern in die Datei kommt."""
        if not valid_feet_per_cell(feet):
            raise ValueError(f"Unbekannte Angabe Fuß pro Feld: {feet!r}")
        if self.feet_per_cell == feet and self.feet_per_cell_known:
            return
        self.feet_per_cell = feet
        self.feet_per_cell_known = True
        self._changed()

    # --- Lichtquellen (F6, E-116 bis E-118) ---
    # Alle Änderungen ohne Ereignis: nur die aktuelle Sicht rechnet neu, das Gedächtnis
    # entsteht beim nächsten Ereignis (E-109, E-117)

    @property
    def next_light_number(self) -> int:
        return self._next_light_number

    def set_next_light_number(self, number: int) -> None:
        """Für das Laden: IDs neuer Lichter setzen nach dem gespeicherten Stand fort."""
        if number < 1:
            raise ValueError("Licht-Zähler muss mindestens 1 sein.")
        self._next_light_number = number

    def clamp_light_position(self, x: float, y: float) -> tuple[float, float]:
        """Freie Quellen 2 px vom Kartenrand entfernt (E-118)."""
        m = LIGHT_EDGE_MARGIN
        return (
            min(max(float(x), m), self.map_width - m),
            min(max(float(y), m), self.map_height - m),
        )

    def _new_light_id(self) -> str:
        while f"l{self._next_light_number}" in self.lights:
            self._next_light_number += 1
        light_id = f"l{self._next_light_number}"
        self._next_light_number += 1
        return light_id

    def _check_light(
        self, kind: str, bright: int | None, dim: int | None, name: str
    ) -> tuple[int, int, str]:
        """Art, Werte und Name prüfen (E-124). Ohne Werte gilt die Vorgabe der Art, eine Art
        ohne Vorgabe braucht Werte. Nur einer der beiden Werte bricht ab (N1)."""
        if self.grid is None:
            raise ValueError("Lichter erst nach dem Kalibrieren des Grids (E-117).")
        if kind not in LIGHT_KINDS:
            raise ValueError(f"Unbekannte Lichtart: {kind!r}")
        if (bright is None) != (dim is None):
            raise ValueError("Hell und dämmrig nur zusammen angeben.")
        if bright is None or dim is None:
            if kind not in LIGHT_DEFAULTS:
                raise ValueError(f"Die Art {LIGHT_KINDS[kind]} hat keine Vorgabe.")
            bright, dim = LIGHT_DEFAULTS[kind]
        if not valid_light_values(bright, dim):
            raise ValueError(f"Unbekannte Lichtwerte: {bright!r}, {dim!r}")
        return bright, dim, light_name(kind, name)

    def add_light(
        self,
        kind: str,
        x: float,
        y: float,
        bright: int | None = None,
        dim: int | None = None,
        name: str = "",
    ) -> LightSource:
        """Freie Lichtquelle setzen, nur mit Grid, Position frei ohne Einrasten (E-117).
        Werte und Name aus einer Vorlage (E-124), ohne Werte die Vorgabe der Art."""
        bright, dim, name = self._check_light(kind, bright, dim, name)
        x, y = self.clamp_light_position(x, y)
        light = LightSource(self._new_light_id(), kind, bright, dim, True, x, y, None, name)
        self.lights[light.id] = light
        self._changed()
        return light

    def carried_light(self, token_id: str) -> LightSource | None:
        """Lichtquelle, die das Token trägt (höchstens eine)."""
        return next((li for li in self.lights.values() if li.token_id == token_id), None)

    def carry_light(
        self,
        token_id: str,
        kind: str,
        replace: bool = False,
        bright: int | None = None,
        dim: int | None = None,
        name: str = "",
    ) -> LightSource:
        """Token trägt eine Lichtquelle. Trägt es schon eine, nur mit ``replace`` (die
        Oberfläche fragt vorher, E-118). Werte und Name wie bei ``add_light``."""
        if token_id not in self.tokens:
            raise KeyError(token_id)
        bright, dim, name = self._check_light(kind, bright, dim, name)
        old = self.carried_light(token_id)
        if old is not None and not replace:
            raise ValueError("Das Token trägt schon ein Licht.")
        if old is not None:
            del self.lights[old.id]
        light = LightSource(
            self._new_light_id(), kind, bright, dim, True, None, None, token_id, name
        )
        self.lights[light.id] = light
        self._changed()
        return light

    def remove_light(self, light_id: str) -> None:
        """Lichtquelle löschen, auch "Licht abnehmen" (E-117)."""
        if self.lights.pop(light_id, None) is not None:
            if self.light_moving is not None:
                self.light_moving.pop(light_id, None)
            self._changed()

    def drop_light(self, light_id: str) -> None:
        """ "Licht ablegen" (E-117, M4): Die getragene Quelle bleibt frei am Licht-Ursprung
        des Trägers liegen, ohne Ursprung an seiner Mitte (die Sicht meldet dann den
        Status)."""
        light = self.lights[light_id]
        if light.token_id is None:
            return
        token = self.tokens[light.token_id]
        x, y = token.x, token.y
        status = getattr(self.vision, "lights", {}).get(light_id)
        origin = getattr(status, "origin", None)
        if origin is not None:
            x, y = origin
        light.x, light.y = self.clamp_light_position(x, y)
        light.token_id = None
        self._changed()

    def set_light_values(self, light_id: str, bright: int, dim: int) -> None:
        """Hell und dämmrig in Fuß, abweichend von der Art erlaubt (E-116)."""
        if not valid_light_values(bright, dim):
            raise ValueError(f"Unbekannte Lichtwerte: {bright!r}, {dim!r}")
        light = self.lights[light_id]
        if (light.bright, light.dim) == (bright, dim):
            return
        light.bright, light.dim = bright, dim
        self._changed()

    def set_light_on(self, light_id: str, on: bool) -> None:
        light = self.lights[light_id]
        if light.on == on:
            return
        light.on = on
        self._changed()

    # --- Lichtbereiche (F6, E-132 bis E-135) ---
    # Kein Ereignis: Bereiche ändern nur die aktuelle Sicht, das Gedächtnis entsteht bei den
    # bisherigen Ereignissen (E-122). Jede Zelle gehört zur Seite ihrer Mitte (E-135)

    @property
    def light_areas(self) -> np.ndarray:
        """Bereichsmaske (nur lesbar), Werte aus LIGHT_AREA_CODES, 0 Grundhelligkeit."""
        return self._light_areas

    @property
    def has_light_areas(self) -> bool:
        return bool(self._light_areas.any())

    def set_area_labeler(self, labeler: AreaLabeler | None) -> None:
        """Beschriftung der Bereiche aus ``vision``, von der App hereingereicht (H4)."""
        self._area_labeler = labeler

    def area_region(self, x: float, y: float) -> np.ndarray | None:
        """Maske des Bereichs um den Punkt (x, y): alle Zellen, die ohne Wand oder Tür (auch
        offen) mit der Zelle des Punkts verbunden sind. None ohne Beschriftung oder außerhalb
        der Karte."""
        if self._area_labeler is None:
            return None
        if not (0 <= x < self.map_width and 0 <= y < self.map_height):
            return None
        labels = self._area_labeler(self.walls.values())
        row = min(int(y // MASK_SCALE), labels.shape[0] - 1)
        col = min(int(x // MASK_SCALE), labels.shape[1] - 1)
        return labels == labels[row, col]

    def apply_light_area(self, region: np.ndarray, level: str | None) -> bool:
        """Stufe im Bereich setzen (hell, dämmrig, dunkel), None entfernt ihn (zurück auf
        Grundhelligkeit). Legt einen Schritt in den eigenen Verlauf. False, wenn sich nichts
        ändert."""
        if region.shape != self._light_areas.shape or region.dtype != bool:
            raise ValueError("Bereich passt nicht zur Maske.")
        if level is not None and level not in LIGHT_AREA_CODES:
            raise ValueError(f"Unbekannte Lichtstufe: {level!r}")
        code = LIGHT_AREA_NONE if level is None else LIGHT_AREA_CODES[level]
        changed = region & (self._light_areas != code)
        if not changed.any():
            return False
        rows = np.flatnonzero(changed.any(axis=1))
        cols = np.flatnonzero(changed.any(axis=0))
        r0, r1, c0, c1 = int(rows[0]), int(rows[-1]) + 1, int(cols[0]), int(cols[-1]) + 1
        old = self._light_areas[r0:r1, c0:c1]
        self._area_undo.append((r0, r1, c0, c1, zlib.compress(old.tobytes(), 6)))
        del self._area_undo[:-LIGHT_AREA_UNDO_STEPS]
        areas = self._light_areas.copy()
        areas[changed] = code
        self._set_areas(areas)
        return True

    def undo_light_area(self) -> bool:
        """Letzte Füllung zurück, nie der Fog (M3). False ohne Schritt."""
        if not self._area_undo:
            return False
        r0, r1, c0, c1, packed = self._area_undo.pop()
        old = np.frombuffer(zlib.decompress(packed), dtype=np.uint8).reshape(r1 - r0, c1 - c0)
        areas = self._light_areas.copy()
        areas[r0:r1, c0:c1] = old
        self._set_areas(areas)
        return True

    @property
    def can_undo_light_area(self) -> bool:
        return bool(self._area_undo)

    def light_level_at(self, x: float, y: float) -> str:
        """Helligkeit ohne Lichtquellen an der Stelle: Stufe des Bereichs, sonst die
        Grundhelligkeit (für Hinweise im DM-Fenster, M8 der Prüfung des Plans 36)."""
        rows, cols = self._light_areas.shape
        row = min(max(int(y // MASK_SCALE), 0), rows - 1)
        col = min(max(int(x // MASK_SCALE), 0), cols - 1)
        code = int(self._light_areas[row, col])
        return LIGHT_AREA_LEVELS.get(code, self.ambient_light)

    def set_light_areas_loaded(self, areas: np.ndarray) -> None:
        """Für das Laden: Maske setzen ohne Verlaufseintrag (M4) und ohne Speicherstand."""
        if areas.shape != self._light_areas.shape or areas.dtype != np.uint8:
            raise ValueError("Bereichsmaske passt nicht zur Karte.")
        if int(areas.max(initial=0)) > max(LIGHT_AREA_LEVELS):
            raise ValueError("Unbekannter Wert in der Bereichsmaske.")
        self._area_undo.clear()
        areas = areas.copy()
        areas.setflags(write=False)
        self._light_areas = areas
        self.light_areas_version += 1

    def _set_areas(self, areas: np.ndarray) -> None:
        areas.setflags(write=False)
        self._light_areas = areas
        self.light_areas_version += 1
        self._changed()

    def begin_light_move(self, light_ids: list[str]) -> None:
        """DM beginnt, freie Lichter zu ziehen: Das Licht bleibt bis ``end_light_move`` an
        der Startposition (E-117)."""
        if self.light_moving is None:
            self.light_moving = {}
        for light_id in light_ids:
            light = self.lights.get(light_id)
            if light is not None and light.token_id is None and light_id not in self.light_moving:
                self.light_moving[light_id] = (light.x, light.y)

    def move_light(self, light_id: str, x: float, y: float) -> None:
        """Freie Quelle verschieben (ohne Einrasten, geklemmt)."""
        light = self.lights[light_id]
        if light.token_id is not None:
            raise ValueError("Getragene Lichter wandern mit ihrem Token.")
        x, y = self.clamp_light_position(x, y)
        if (light.x, light.y) == (x, y):
            return
        light.x, light.y = x, y
        self._changed()

    def end_light_move(self) -> None:
        """Ziehen der Lichter beendet (Loslassen, Moduswechsel, Szenenwechsel,
        Fokusverlust): Licht neu, ohne Ereignis."""
        if self.light_moving is None:
            return
        self.light_moving = None
        before = self._vision_key
        self._refresh_vision()
        if self._vision_key != before:
            self._notify()

    def effective_light_levels(self) -> list[str]:
        """Wirksame Stufen ohne Lichtquellen: die Grundhelligkeit, wo kein Bereich liegt, und
        jede Stufe in den Bereichen (M-E der Prüfung des Plans 36c). Reihenfolge dunkel,
        dämmrig, hell."""
        codes = set(np.unique(self._light_areas).tolist())
        levels = {LIGHT_AREA_LEVELS[code] for code in codes if code in LIGHT_AREA_LEVELS}
        if LIGHT_AREA_NONE in codes:
            levels.add(self.ambient_light)
        return [level for level in reversed(LIGHT_LEVELS) if level in levels]

    def figures_unlimited_in(self, level: str) -> list[str]:
        """Spielerfiguren, die in dieser Lichtstufe unbegrenzt sehen (Hinweis N-e)."""
        if level == LIGHT_BRIGHT:
            return []
        field = "sight_dim" if level == LIGHT_DIM else "sight_dark"
        return [t.id for t in self.tokens.values() if t.gives_vision and getattr(t, field) is None]

    def _changed(self) -> None:
        """Inhalt geändert: Zähler erhöhen und benachrichtigen."""
        self.revision += 1
        self._notify()

    # --- Freigabe und Speicherstand ---

    def release_to_players(self) -> None:
        """Spielerfenster zeigt ab jetzt die Spielersicht ("Szene zeigen", E-042).

        Keine inhaltliche Änderung, deshalb kein neuer Speicherstand.
        """
        if self.players_released:
            return
        self.players_released = True
        self._notify(EVENT_RELEASE)  # bei Sicht an: Gedächtnis (E-067)

    def lock_players(self) -> None:
        """Spieler ausblenden (Nachtrag K7, V3-01): Spielerfenster einfarbig wie nach dem
        Laden, bis "Szene zeigen". Fog, Sicht, Lichter, Tokens und Schalter bleiben. Kein
        neuer Speicherstand, die Sperre wird nicht gespeichert (E-042). Gesperrt entsteht
        kein Gedächtnis (E-067)."""
        if not self.players_released:
            return
        self.players_released = False
        self._notify()

    @property
    def has_unsaved_changes(self) -> bool:
        return self.revision != self.saved_revision

    def mark_saved(self) -> None:
        self.saved_revision = self.revision

    def mark_unsaved(self) -> None:
        """Z. B. nach dem Wiederherstellen einer automatischen Sicherung (6b)."""
        self.saved_revision = self.revision - 1

    @property
    def next_token_number(self) -> int:
        return self._next_token_number

    def set_next_token_number(self, number: int) -> None:
        """Für das Laden (K7): IDs neuer Tokens setzen nach dem gespeicherten Stand fort."""
        if number < 1:
            raise ValueError("Token-Zähler muss mindestens 1 sein.")
        self._next_token_number = number

    # --- Tokens ---

    def add_token(self, token: Token) -> None:
        if token.id in self.tokens:
            raise ValueError(f"Token-ID existiert bereits: {token.id}")
        self.tokens[token.id] = token
        self._changed()

    def create_token(self, x: float, y: float, color: str, size_cells: float = 1.0) -> Token:
        """Neues Token (T3). Immer zuerst nur für den DM sichtbar (Entscheidung Emil)."""
        if size_cells not in TOKEN_SIZES:
            raise ValueError(f"Unbekannte Token-Größe: {size_cells}")
        x, y = self.snapped(x, y, size_cells)
        token = Token(
            id=self._new_token_id(),
            x=x,
            y=y,
            color=color,
            visible_to_players=False,
            size_cells=size_cells,
            sight_dim=NEW_TOKEN_SIGHT_DIM,
            sight_dark=NEW_TOKEN_SIGHT_DARK,
        )
        self.add_token(token)
        return token

    def create_from_template(
        self, x: float, y: float, template: TokenTemplate, image_data: bytes | None
    ) -> Token:
        """Token aus einer Vorlage der Bibliothek (T4): wie ``create_token`` (Einrasten,
        neue ID), dazu Größe, Farbe, Sichtbarkeit und Bild der Vorlage. ``image_data`` None
        bei Vorlage mit Bild: Datei fehlt, der Verweis bleibt (wie beim Laden, H2). Keine
        Notiz, nie Spielerfigur. Eine einzige Änderung, also nur eine Benachrichtigung wie
        beim Duplizieren (Prüfbefund N1 nach 30)."""
        if template.size_cells not in TOKEN_SIZES:
            raise ValueError(f"Unbekannte Token-Größe: {template.size_cells}")
        x, y = self.snapped(x, y, template.size_cells)
        sha = None
        if template.image_path is not None:
            sha = template.image_sha256
            if image_data is not None:
                data = bytes(image_data)
                sha = hashlib.sha256(data).hexdigest()
                self.images[sha] = data
        token = Token(
            id=self._new_token_id(),
            x=x,
            y=y,
            color=template.color,
            visible_to_players=template.visible_to_players,
            size_cells=template.size_cells,
            image_path=template.image_path,
            image_sha256=sha,
            sight_dim=NEW_TOKEN_SIGHT_DIM,
            sight_dark=NEW_TOKEN_SIGHT_DARK,
        )
        self.add_token(token)
        return token

    def _new_token_id(self) -> str:
        while f"t{self._next_token_number}" in self.tokens:
            self._next_token_number += 1
        token_id = f"t{self._next_token_number}"
        self._next_token_number += 1
        return token_id

    def duplicate_token(self, token_id: str) -> Token:
        """Kopie mit Größe, Farbe und Bild im nächsten freien Feld (T7).

        Kopien sind immer zuerst versteckt, wie neue Tokens (Wunsch Emil, 2026-11-16).
        Eine einzige Änderung, also nur eine Benachrichtigung.
        """
        source = self.tokens[token_id]
        x, y = self._free_spot_near(source)
        copy = Token(
            id=self._new_token_id(),
            x=x,
            y=y,
            color=source.color,
            visible_to_players=False,
            diameter=source.diameter,
            size_cells=source.size_cells,
            image_path=source.image_path,
            image_sha256=source.image_sha256,
            notes=source.notes,  # Kopie übernimmt die Notiz (Emil, 2026-11-16)
            # Sichtweiten wie Größe und Farbe (E-110), die Kopie ist keine Spielerfigur
            sight_dim=source.sight_dim,
            sight_dark=source.sight_dark,
        )
        self.add_token(copy)
        return copy

    def _free_spot_near(self, source: Token) -> tuple[float, float]:
        """Nächstes freies Nachbarfeld, ringförmig gesucht (rechts, unten, links, oben,
        dann Diagonalen, bis 3 Ringe). Frei heißt: kein Token-Mittelpunkt im Feld."""
        grid = self.grid
        if grid is None:
            return (source.x + self.token_diameter(source), source.y)
        step = grid.cell_size * max(1.0, source.size_cells)
        occupied = {grid.cell_at(t.x, t.y) for t in self.tokens.values()}
        for ring in range(1, 4):
            for dx, dy in _ring_offsets(ring):
                x, y = self.snapped(source.x + dx * step, source.y + dy * step, source.size_cells)
                if not (0 <= x < self.map_width and 0 <= y < self.map_height):
                    continue
                if grid.cell_at(x, y) not in occupied:
                    return (x, y)
        return self.snapped(source.x + step, source.y, source.size_cells)

    def set_token_notes(self, token_id: str, text: str) -> None:
        """Notiz setzen (T6). Leerraum am Ende wird entfernt, leer heißt keine Notiz.
        Zu lange Notizen werden abgelehnt, nicht still gekürzt."""
        token = self.tokens[token_id]
        cleaned = normalize_notes(text)
        if len(cleaned) > NOTES_MAX:
            raise ValueError(f"Notiz zu lang: {len(cleaned)} von höchstens {NOTES_MAX} Zeichen.")
        if token.notes == cleaned:
            return
        token.notes = cleaned
        self._changed()

    def remove_token(self, token_id: str) -> None:
        if self.tokens.pop(token_id, None) is not None:
            # Getragene Lichtquelle in derselben Änderung löschen (E-117, M8): nie ein
            # Zwischenstand mit verwaister token_id
            for light_id in [lid for lid, li in self.lights.items() if li.token_id == token_id]:
                del self.lights[light_id]
            self._drop_unused_images()
            self._changed()

    def set_token_size(self, token_id: str, size_cells: float) -> None:
        if size_cells not in TOKEN_SIZES:
            raise ValueError(f"Unbekannte Token-Größe: {size_cells}")
        token = self.tokens[token_id]
        if token.size_cells == size_cells:
            return
        token.size_cells = size_cells
        # Gerade und ungerade Größen rasten an verschiedenen Punkten ein
        token.x, token.y = self.snapped(token.x, token.y, size_cells)
        self._changed()

    def set_token_color(self, token_id: str, color: str) -> None:
        token = self.tokens[token_id]
        if token.color == color:
            return
        token.color = color
        self._changed()

    # --- Token-Bilder (T1, E-048) ---

    def set_token_image(self, token_id: str, path: str, data: bytes | bytearray | None) -> None:
        """Bild setzen. ``data`` None heißt: Datei fehlt, der Verweis bleibt trotzdem (H2).

        Die Bilddaten werden immer als unveränderliche ``bytes`` abgelegt (N1).
        """
        token = self.tokens[token_id]
        sha = None
        if data is not None:
            data = bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            self.images[sha] = data
        self._set_image_ref(token, path, sha)

    def set_token_image_ref(self, token_id: str, path: str, sha256: str | None) -> None:
        """Nur den Verweis setzen, ohne Bilddaten (Laden mit fehlender Datei)."""
        self._set_image_ref(self.tokens[token_id], path, sha256)

    def _set_image_ref(self, token: Token, path: str, sha: str | None) -> None:
        if (token.image_path, token.image_sha256) == (path, sha):
            return
        token.image_path = path
        token.image_sha256 = sha
        self._drop_unused_images()
        self._changed()

    def clear_token_image(self, token_id: str) -> None:
        token = self.tokens[token_id]
        if token.image_path is None and token.image_sha256 is None:
            return
        token.image_path = None
        token.image_sha256 = None
        self._drop_unused_images()
        self._changed()

    def image_data(self, token: Token) -> bytes | None:
        """Bilddaten des Tokens oder None (kein Bild oder Datei fehlt)."""
        if token.image_sha256 is None:
            return None
        return self.images.get(token.image_sha256)

    def _drop_unused_images(self) -> None:
        """Verwaiste Bilddaten entfernen (N2)."""
        used = {t.image_sha256 for t in self.tokens.values() if t.image_sha256}
        for sha in [s for s in self.images if s not in used]:
            del self.images[sha]

    def token_diameter(self, token: Token) -> float:
        """Durchmesser in Kartenpixeln: Felder mal Zellgröße, ohne Grid der Pixelwert."""
        if self.grid is None:
            return token.diameter
        return token.size_cells * self.grid.cell_size

    def snapped(self, x: float, y: float, size_cells: float) -> tuple[float, float]:
        """Position nach dem Einrasten (T5). Ohne Grid unverändert."""
        if self.grid is None:
            return (x, y)
        return self.grid.snap(x, y, size_cells)

    def place_token(self, token_id: str, x: float, y: float) -> None:
        """Token absetzen: einrasten und bewegen (Ende eines Ziehvorgangs)."""
        token = self.tokens[token_id]
        self.move_token(token_id, *self.snapped(x, y, token.size_cells))

    def move_token(self, token_id: str, x: float, y: float) -> None:
        token = self.tokens[token_id]
        if (token.x, token.y) == (x, y):
            return
        token.x, token.y = x, y
        self._changed()

    def set_visibility(self, token_id: str, visible: bool) -> None:
        token = self.tokens[token_id]
        if token.visible_to_players == visible:
            return
        token.visible_to_players = visible
        self._changed()

    def toggle_visibility(self, token_id: str) -> None:
        token = self.tokens[token_id]
        self.set_visibility(token_id, not token.visible_to_players)

    # --- Grid ---

    def set_grid(self, grid: Grid | None) -> None:
        if self.grid == grid:
            return
        if grid is None and self.lights:
            # Lichter brauchen das Grid für ihre Reichweite, eine Szene mit Lichtern ohne Grid
            # wäre nicht mehr ladbar (N3 der zweiten Prüfung, E-118)
            raise ValueError("Das Grid kann nicht entfernt werden, solange es Lichter gibt.")
        self.grid = grid
        self._changed()

    def set_player_grid_visible(self, visible: bool) -> None:
        if self.player_grid_visible == visible:
            return
        self.player_grid_visible = visible
        self._changed()

    # --- Wände und Türen (W1, W2) ---

    @property
    def next_wall_number(self) -> int:
        return self._next_wall_number

    def set_next_wall_number(self, number: int) -> None:
        """Für das Laden: IDs neuer Wände setzen nach dem gespeicherten Stand fort."""
        if number < 1:
            raise ValueError("Wand-Zähler muss mindestens 1 sein.")
        self._next_wall_number = number

    def set_walls(self, walls: list[Wall]) -> list[str]:
        """Ganze Wandliste setzen, bereinigt (E-065). Rückgabe: Meldungen der Bereinigung.

        Strukturfehler (doppelte ID, keine endliche Zahl, unbekannte Art) werfen
        ValueError, die Szene bleibt dann unverändert.
        """
        ids = [wall.id for wall in walls]
        if len(set(ids)) != len(ids):
            raise ValueError("Doppelte Wand-ID.")
        taken = set(ids)

        def new_id() -> str:
            while f"w{self._next_wall_number}" in taken:
                self._next_wall_number += 1
            wall_id = f"w{self._next_wall_number}"
            self._next_wall_number += 1
            taken.add(wall_id)
            return wall_id

        cleaned, problems = normalize_walls(walls, new_id)
        self._replace_walls({wall.id: wall for wall in cleaned})
        return problems

    def _replace_walls(self, new: dict[str, Wall], event: str | None = None) -> bool:
        if new == self.walls:
            return False
        self.walls = new
        if new:
            self.keeps_format3 = True  # nie zurück zu Format 2 (E-064)
        self.walls_version += 1
        self.revision += 1
        self._notify(event)
        return True

    def _new_wall_id(self) -> str:
        while f"w{self._next_wall_number}" in self.walls:
            self._next_wall_number += 1
        wall_id = f"w{self._next_wall_number}"
        self._next_wall_number += 1
        return wall_id

    def _edit_walls(self, walls: list[Wall]) -> list[str]:
        """Eine Änderung im Wand-Editor: bereinigen, übernehmen, ein Rückgängig-Schritt."""
        before = self.walls
        problems = self.set_walls(walls)
        if self.walls != before:
            self._wall_undo.append(before)
            del self._wall_undo[:-WALL_UNDO_STEPS]
            self._wall_redo.clear()
        return problems

    def add_wall_segments(
        self, segments: list[tuple[float, float, float, float]], kind: str = WALL
    ) -> list[str]:
        """Neue Wandstücke (W1b). Endpunkte im Inneren bestehender Wände teilen diese,
        damit ein T-Stoß einen gemeinsamen Punkt hat. Stücke der Länge null entfallen."""
        added = [
            Wall(self._new_wall_id(), x1, y1, x2, y2, kind)
            for x1, y1, x2, y2 in segments
            if math.hypot(x2 - x1, y2 - y1) > LENGTH_EPS
        ]
        if not added:
            return []
        points = [(w.x1, w.y1) for w in added] + [(w.x2, w.y2) for w in added]
        existing = split_at_points(self.walls.values(), points, self._new_wall_id)
        return self._edit_walls(existing + added)

    def add_door(self, x1: float, y1: float, x2: float, y2: float) -> bool:
        """Tür auf eine Wand legen (W2). Die Bereinigung teilt die Wand in Wand, Tür,
        Wand. False, wenn keine Tür entsteht (Länge null oder Tür auf Tür)."""
        if math.hypot(x2 - x1, y2 - y1) <= LENGTH_EPS:
            return False
        # Probelauf ohne Änderung: Lehnt die Bereinigung die Tür ab (Tür auf Tür)?
        probe = Wall("_probe", x1, y1, x2, y2, DOOR)
        spare = iter(range(10**9))
        kept, _ = normalize_walls([*self.walls.values(), probe], lambda: f"_p{next(spare)}")
        if all(w.id != "_probe" for w in kept):
            return False
        # Die Bereinigung teilt die Wand unter der Tür (Wand, Tür, Wand)
        self._edit_walls([*self.walls.values(), replace(probe, id=self._new_wall_id())])
        return True

    def toggle_door(self, wall_id: str) -> bool:
        """Tür öffnen oder schließen (W3). Kein Rückgängig: ein zweiter Klick schließt
        (E-064). Rückgabe: neuer Zustand offen."""
        wall = self.walls[wall_id]
        if not wall.is_door:
            raise ValueError(f"{wall_id} ist keine Tür.")
        changed = replace(wall, open=not wall.open)
        # Nur hier ist das Umschalten ein Ereignis für das Gedächtnis, nicht beim
        # Wand-Rückgängig (Prüfbefund H3 zu 25a). Die Verzögerung kommt in 25b.
        new = {k: changed if k == wall_id else v for k, v in self.walls.items()}
        self._replace_walls(new, EVENT_DOOR)
        return changed.open

    def remove_wall(self, wall_id: str) -> None:
        """Wand löschen. Eine Tür wird wieder zur Wand, die Teilung bleibt (W2, E-064)."""
        wall = self.walls.get(wall_id)
        if wall is None:
            return
        if wall.is_door:
            rest = [
                replace(w, kind=WALL, open=False) if w.id == wall_id else w
                for w in self.walls.values()
            ]
        else:
            rest = [w for w in self.walls.values() if w.id != wall_id]
        self._edit_walls(rest)

    def move_wall_point(self, old: tuple[float, float], new: tuple[float, float]) -> list[str]:
        """Endpunkt verschieben, alle dort angeschlossenen Wände gehen mit (B3). Landet
        er im Inneren einer anderen Wand, wird diese dort geteilt."""
        moved = move_point(self.walls.values(), old, new)
        if moved == list(self.walls.values()):
            return []
        return self._edit_walls(split_at_points(moved, [new], self._new_wall_id))

    @property
    def can_undo_walls(self) -> bool:
        return bool(self._wall_undo)

    def undo_walls(self) -> bool:
        """Letzte Wandänderung zurück (nur im Wand-Werkzeug, E-064)."""
        if not self._wall_undo:
            return False
        self._wall_redo.append(self.walls)
        self._replace_walls(self._with_current_doors(self._wall_undo.pop()))
        return True

    def redo_walls(self) -> bool:
        if not self._wall_redo:
            return False
        self._wall_undo.append(self.walls)
        self._replace_walls(self._with_current_doors(self._wall_redo.pop()))
        return True

    def _with_current_doors(self, state: dict[str, Wall]) -> dict[str, Wall]:
        """Wandstand aus dem Verlauf mit dem aktuellen Türzustand (E-151, B-01): Rückgängig
        ändert die Form, nie, ob eine Tür offen ist. Eine Tür, die es jetzt nicht als Tür
        gibt, kommt geschlossen zurück (im Zweifel zu)."""
        result = {}
        for wall_id, wall in state.items():
            if wall.is_door:
                current = self.walls.get(wall_id)
                is_open = current is not None and current.is_door and current.open
                if wall.open != is_open:
                    wall = replace(wall, open=is_open)
            result[wall_id] = wall
        return result

    # --- Fog ---

    # --- Fog-Verlauf (F7) ---

    # Ein Schritt im Verlauf (25b, E-065, E-067): welche Punkte er geändert hat und welchen
    # Wert sie danach hatten, bitweise gepackt. Zurückgesetzt wird nur, was seitdem
    # unverändert ist: Gedächtnis seit dem Strich bleibt erhalten.

    def begin_fog_step(self) -> None:
        """Beginn eines Fog-Schritts (z. B. Pinselstrich): alle Tupfer bis
        ``end_fog_step`` sind ein Schritt."""
        self._finish_fog_step()
        self._stroke_open = True

    def end_fog_step(self) -> None:
        self._finish_fog_step()
        self._stroke_open = False

    def clear_fog_history(self) -> None:
        """Verlauf leeren, z. B. nach dem Laden: Der geladene Stand ist der Anfang."""
        self._fog_undo.clear()
        self._fog_redo.clear()
        self._fog_step = None
        self._stroke_open = False

    def _pack(self, mask: np.ndarray) -> bytes:
        return np.packbits(mask, axis=None).tobytes()

    def _unpack(self, data: bytes) -> np.ndarray:
        bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8), count=self.fog.size)
        return bits.reshape(self.fog.mask_height, self.fog.mask_width).astype(bool)

    def _apply_fog(self, change) -> bool:
        """Führt eine Fog-Änderung aus und sammelt die geänderten Punkte im offenen Schritt."""
        before = self.fog.mask_copy()
        if not change():
            return False
        after = self.fog.mask_copy()
        diff = before != after
        if self._fog_step is None:
            # Maske vom Schrittbeginn merken: Punkte, die im Strich hin und zurück gehen,
            # fallen beim Abschluss weg (Prüfbefund H1 zu 25b)
            self._fog_step = [diff, after, before]
        else:
            self._fog_step[0] |= diff
            self._fog_step[1] = after
        return True

    def _finish_fog_step(self) -> None:
        """Offenen Schritt in den Verlauf legen (höchstens FOG_UNDO_STEPS)."""
        if self._fog_step is None:
            return
        changed, after, start = self._fog_step
        self._fog_step = None
        # Nur Punkte, die der Schritt selbst geändert hat und die am Ende anders sind als
        # am Anfang. Schnittmenge statt nur start != after: Gedächtnis mitten im Strich
        # gehört nicht zum Schritt (H1 und N1 zu 25b).
        changed &= start != after
        if not changed.any():
            return
        self._fog_undo.append((self._pack(changed), self._pack(after & changed)))
        del self._fog_undo[:-FOG_UNDO_STEPS]
        self._fog_redo.clear()

    def _fog_change(self, change) -> None:
        """Eine Fog-Änderung als eigener Schritt, oder als Teil des offenen Strichs."""
        if self._apply_fog(change):
            if not self._stroke_open:
                self._finish_fog_step()
            self._changed()

    @property
    def can_undo_fog(self) -> bool:
        return bool(self._fog_undo) or self._fog_step is not None

    @property
    def can_redo_fog(self) -> bool:
        return bool(self._fog_redo)

    def _revert(self, entry: tuple[bytes, bytes]) -> tuple[bytes, bytes] | None:
        """Setzt die Punkte des Schritts zurück, die noch den Wert danach haben. Rückgabe:
        der Gegenschritt (für Wiederholen bzw. Rückgängig), oder None ohne Änderung."""
        changed = self._unpack(entry[0])
        after = self._unpack(entry[1])
        current = self.fog.mask_copy()
        unchanged = changed & (current == after)
        if not unchanged.any():
            return None
        new = current.copy()
        new[unchanged] = ~after[unchanged]
        self.fog.set_mask(new)
        return (self._pack(unchanged), self._pack(new & unchanged))

    def undo_fog(self) -> bool:
        # Ein offener Strich bleibt offen: Der Rest des Zugs wird ein Schritt, nicht
        # ein Schritt pro Mausbewegung (Prüfbefund N4 zu 25b)
        self._finish_fog_step()
        while self._fog_undo:
            counter = self._revert(self._fog_undo.pop())
            if counter is not None:
                self._fog_redo.append(counter)
                self._changed()
                return True
        return False

    def redo_fog(self) -> bool:
        self._finish_fog_step()  # offener Strich bleibt offen (N4 zu 25b)
        while self._fog_redo:
            counter = self._revert(self._fog_redo.pop())
            if counter is not None:
                self._fog_undo.append(counter)
                self._changed()
                return True
        return False

    # --- Fog ---

    def cover_all(self) -> None:
        self._fog_change(lambda: self.fog._set(True))

    def reveal_all(self) -> None:
        self._fog_change(lambda: self.fog._set(False))

    def reveal_circle(self, x: float, y: float, radius: float) -> None:
        """Fog-Pinsel aufdecken (F1)."""
        if self.fog.paint_circle(x, y, radius, reveal=True):
            self._changed()

    def paint_circles(self, points: list[tuple[float, float]], radius: float, reveal: bool) -> None:
        """Fog-Pinsel: mehrere Tupfer als eine Änderung (F1). Innerhalb eines mit
        ``begin_fog_step`` begonnenen Strichs entsteht nur ein Schritt im Verlauf."""
        self._fog_change(lambda: self.fog.paint_circles(points, radius, reveal))

    def cover_circle(self, x: float, y: float, radius: float) -> None:
        """Fog-Pinsel zudecken (F1)."""
        if self.fog.paint_circle(x, y, radius, reveal=False):
            self._changed()
