"""Sicht aller Spielerfiguren (F2, F4, E-062 bis E-074). Nur ``core`` und numpy.

``VisionCache`` gehört zu genau einer Szene. Er hält:
- die Vorbereitung der Wände pro Form (Schlüssel aus Lage, Art und Kartengröße),
- die Maske "nah an einer sperrenden Strecke" pro Form und Türzustand,
- pro Figur Status, Ursprung und Sichtmaske. Schlüssel: Position der Sichtberechnung,
  Durchmesser in Kartenpixeln, Sichtbarkeit, Form der Wände, Türzustand (E-073, M4).
Neu gerechnet wird nur, was sich geändert hat. Alle ausgegebenen Masken sind
schreibgeschützt. Status und Ursprung sind DM-Daten und kommen nie in den Snapshot.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np

from dnd_tool.core.scene import (
    DEFAULT_FEET_PER_CELL,
    LIGHT_BRIGHT,
    LIGHT_DIM,
    LIGHT_LEVELS,
    LIGHT_STATUS_SHINES,
    MASK_SCALE,
    valid_feet_per_cell,
)
from dnd_tool.core.walls import Wall
from dnd_tool.vision.footprint import (
    ORIGIN_CLEARANCE,
    SEES,
    Placement,
    _point_distances,
    locate,
)
from dnd_tool.vision.polygon import visibility_polygon
from dnd_tool.vision.raster import (
    mask_shape,
    near_wall_mask,
    polygon_mask,
    polygon_mask_window,
)
from dnd_tool.vision.segments import Prepared, prepare, shape_key


@dataclass(frozen=True)
class Figure:
    """Eine Spielerfigur, wie die Sicht sie braucht."""

    id: str
    x: float  # beim Ziehen die Startposition (E-067)
    y: float
    diameter: float  # Kartenpixel
    visible: bool
    # Sichtweiten in Fuß bei dämmrig und dunkel, None unbegrenzt (F5, E-109 bis E-113).
    # Ohne Standardwert: Wer sie nicht durchreicht, bekommt einen Fehler statt still
    # voller Sicht (Prüfbefund M4 zu Plan 31)
    sight_dim: int | None
    sight_dark: int | None


@dataclass(frozen=True, kw_only=True)
class LightInput:
    """Eine Lichtquelle, wie die Sicht sie braucht (F6), mit aufgelösten Werten aus
    ``Scene.vision_lights`` (H4 der Prüfung zu Plan 33). Frei: Punkt, Durchmesser 0.
    Getragen: Position, Durchmesser und Sichtbarkeit des Trägers."""

    id: str
    x: float
    y: float
    diameter: float
    visible: bool
    carried: bool
    bright: int  # Fuß
    dim: int  # Fuß dahinter
    on: bool


# Status einer Lichtquelle (DM-Daten, nie im Snapshot)
LIGHT_SHINES = LIGHT_STATUS_SHINES  # aus core, gemeinsam mit der Anzeige (N6)
LIGHT_OFF = "aus"
LIGHT_AT_WALL = "wirkt nicht: an Wand oder Tür"
LIGHT_HIDDEN = "wirkt nicht: Träger versteckt"
LIGHT_NO_CARRIER_ORIGIN = "wirkt nicht: Träger ohne Ursprung"

# Stufen der Lichtkarte
DARK, DIM, BRIGHT = 0, 1, 2
AMBIENT_LEVEL = {"dunkel": DARK, "dämmrig": DIM, "hell": BRIGHT}


@dataclass(frozen=True)
class LightStatus:
    status: str
    origin: tuple[float, float] | None


@dataclass(frozen=True, kw_only=True)
class Light:
    """Licht für die Sicht (F5): Grundhelligkeit der Szene, Feldgröße in Kartenpixeln
    (None ohne Grid: ein Feld zählt dann so viel wie der Durchmesser der Figur, E-111) und
    Fuß pro Feld (E-113). Nur mit Schlüsselwörtern, ohne Standardwerte (Prüfbefund M2 zu
    Plan 31b: Feldgröße und Fuß pro Feld dürfen nicht vertauschbar sein).
    F6 ersetzt die Grundhelligkeit später durch eine Lichtkarte je Maskenpunkt:
    sichtbar = Vereinigung über Figuren f von Sichtfeld_f geschnitten mit
    (hell oder dämmrig mit Bereich_dämmrig,f oder dunkel mit Bereich_dunkel,f). Die
    Bereiche kennen nur Pixel (``reach_px``, ``sight_area``, N6)."""

    ambient: str
    cell: float | None
    feet_per_cell: int
    # Lichtquellen (F6, E-116 bis E-118), ohne Standardwert wie M4: Wer sie nicht
    # durchreicht, bekommt einen Fehler statt still einer Szene ohne Licht
    sources: tuple[LightInput, ...]

    def __post_init__(self) -> None:
        if self.ambient not in LIGHT_LEVELS:
            raise ValueError(f"Unbekannte Lichtstufe: {self.ambient!r}")
        if not valid_feet_per_cell(self.feet_per_cell):
            raise ValueError(f"Unbekannte Angabe Fuß pro Feld: {self.feet_per_cell!r}")
        cell = self.cell
        if cell is not None and (
            isinstance(cell, bool) or not isinstance(cell, (int, float)) or cell <= 0
        ):
            raise ValueError(f"Unbekannte Feldgröße: {cell!r}")
        if not isinstance(self.sources, tuple) or not all(
            isinstance(s, LightInput) for s in self.sources
        ):
            raise ValueError("Lichtquellen als Tupel von LightInput")

    def feet_px(self, feet: int) -> float:
        """Reichweite einer Lichtquelle in Kartenpixeln (nur mit Grid, E-117)."""
        if self.cell is None:
            raise ValueError("Lichtquellen brauchen das Grid (E-117).")
        return feet / self.feet_per_cell * self.cell

    def reach_feet(self, figure: Figure) -> int | None:
        """Wirksame Sichtweite in Fuß, None unbegrenzt."""
        if self.ambient == LIGHT_BRIGHT:
            return None
        return figure.sight_dim if self.ambient == LIGHT_DIM else figure.sight_dark

    def reach_px(self, figure: Figure) -> float | None:
        """Wirksame Sichtweite in Kartenpixeln, None unbegrenzt. Einzige Stelle der
        Umrechnung Fuß → Felder → Pixel (N6): R = Fuß / Fuß pro Feld × Feldgröße, ohne Grid
        zählt ein Feld so viel wie der Durchmesser der Figur (E-111)."""
        feet = self.reach_feet(figure)
        if feet is None:
            return None
        field = self.cell if self.cell is not None else figure.diameter
        return feet / self.feet_per_cell * field


# Für Tests ohne Licht
BRIGHT_NO_GRID = Light(
    ambient=LIGHT_BRIGHT, cell=None, feet_per_cell=DEFAULT_FEET_PER_CELL, sources=()
)


@dataclass(frozen=True)
class FigureVision:
    status: str
    origin: tuple[float, float] | None


@dataclass(frozen=True)
class PartyVision:
    mask: np.ndarray  # schreibgeschützt, Form wie die Fog-Maske
    figures: dict[str, FigureVision]
    # Status je Lichtquelle (F6, M6: auch bei hell und ohne Spielerfiguren). DM-Daten
    lights: dict[str, LightStatus]


def _frozen(array: np.ndarray) -> np.ndarray:
    array.setflags(write=False)
    return array


class VisionCache:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self._shape: tuple | None = None
        self._prepared: Prepared | None = None
        self._doors: tuple | None = None
        self._blocking: np.ndarray | None = None
        self._near: np.ndarray | None = None
        self._figures: dict[tuple, tuple[FigureVision, np.ndarray, Placement]] = {}
        # Bereich der Sichtweite je Figur (Prüfbefund M5 zu Plan 31b): Schlüssel Position,
        # Durchmesser, Reichweite in Pixeln, Maskenform
        self._areas: dict[tuple, tuple[int, int, int, int, np.ndarray]] = {}
        self.computed = 0  # Zahl der neu gerechneten Figuren (für Tests)
        self.areas_computed = 0  # Zahl der neu gerechneten Bereiche (für Tests)
        # Lichtquellen (F6, M5 der zweiten Prüfung zu Plan 33): Standort getragener
        # Quellen je Träger, Lichtpolygon je Ursprung, Beitrag zur Lichtkarte je Quelle.
        # Bei Wand- oder Türwechsel geleert, sonst nur Einträge aktueller Quellen (N5)
        self._light_places: dict[tuple, Placement] = {}
        self._light_polygons: dict[tuple[float, float], np.ndarray] = {}
        self._light_values: dict[tuple, tuple[tuple[int, int, int, int], np.ndarray]] = {}
        self.light_polygons_computed = 0  # für Tests
        self.light_values_computed = 0

    def _update_walls(self, walls: list[Wall]) -> None:
        shape = shape_key(walls, self.width, self.height)
        if shape != self._shape:
            self._shape = shape
            self._prepared = prepare(walls, self.width, self.height)
            self._doors = None
        doors = tuple(sorted(w.id for w in walls if w.is_door and w.open))
        if doors != self._doors:
            self._doors = doors
            prepared = self._prepared
            self._blocking = prepared.blocking(doors)
            walls_only = self._blocking & ~prepared.is_border
            self._near = _frozen(
                near_wall_mask(
                    prepared.a[walls_only], prepared.b[walls_only], self.width, self.height
                )
            )
            self._figures.clear()  # andere Wände oder Türen: alle Figuren neu
            self._light_places.clear()  # und alle Lichter (H4 der Prüfung zu Plan 33)
            self._light_polygons.clear()
            self._light_values.clear()

    def blocking_segments(self) -> tuple[np.ndarray, np.ndarray]:
        """Sperrende Strecken ohne Kartenrand (für Ursprung und Teile)."""
        prepared = self._prepared
        keep = self._blocking & ~prepared.is_border
        return prepared.a[keep], prepared.b[keep]

    @property
    def near(self) -> np.ndarray:
        return self._near

    def locate(self, x: float, y: float, diameter: float, visible: bool = True) -> Placement:
        """Standort und Ursprung im aktuellen Wandstand (Spielerfiguren, Tests)."""
        a, b = self.blocking_segments()
        return locate(x, y, diameter, visible, a, b, self._near, self.width, self.height)

    def compute(
        self, walls: Iterable[Wall], figures: Iterable[Figure], light: Light
    ) -> PartyVision:
        """Sicht aller Figuren. Licht ohne Standardwert (wie M4). Im Zwischenspeicher
        liegt die unbeschnittene Maske je Figur, der Bereich der Sichtweite wird danach
        angewendet: Ein Lichtwechsel rechnet kein Sichtpolygon neu (Prüfbefund M3)."""
        self._update_walls(list(walls))
        prepared = self._prepared
        figures = list(figures)
        union = np.zeros(mask_shape(self.width, self.height), dtype=bool)
        result: dict[str, FigureVision] = {}
        keep: dict[tuple, tuple[FigureVision, np.ndarray, Placement]] = {}
        keep_areas: dict[tuple, tuple[int, int, int, int, np.ndarray]] = {}
        # Status jeder Quelle immer (M6), die Lichtkarte nur, wenn sie etwas ändern kann:
        # nicht bei hell und nicht ohne Spielerfiguren (M5, N8)
        statuses = self._light_statuses(light.sources)
        level = None
        if light.ambient != LIGHT_BRIGHT and figures:
            if any(s.status == LIGHT_SHINES for s in statuses.values()):
                level = self._light_level(light, statuses, union.shape)
        else:
            # Keine Lichtkarte: auch keine alten Polygone und Beiträge halten (N7)
            self._light_values = {}
            self._light_polygons = {}
        for figure in figures:
            key = (figure.x, figure.y, figure.diameter, figure.visible)
            cached = self._figures.get(key)
            if cached is None:
                cached = self._compute_figure(figure, prepared)
                self.computed += 1
            keep[key] = cached
            vision, mask, _ = cached
            result[figure.id] = vision
            if level is not None:
                union |= mask & self._allowed(figure, light, level, keep_areas)
                continue
            reach = light.reach_px(figure)
            if reach is None:
                union |= mask
            else:
                r0, r1, c0, c1, inside = self._area(figure, reach, mask.shape, keep_areas)
                union[r0:r1, c0:c1] |= mask[r0:r1, c0:c1] & inside
        self._figures = keep
        self._areas = keep_areas
        return PartyVision(mask=_frozen(union), figures=result, lights=statuses)

    def _area(self, figure: Figure, reach: float, shape, keep_areas: dict):
        """Bereich der Sichtweite einer Figur, zwischengespeichert (M5 zu Plan 31b)."""
        area_key = (figure.x, figure.y, figure.diameter, reach, shape)
        area = self._areas.get(area_key)
        if area is None:
            area = sight_area(figure.x, figure.y, figure.diameter, reach, shape)
            self.areas_computed += 1
        keep_areas[area_key] = area
        return area

    def _allowed(self, figure: Figure, light: Light, level: np.ndarray, keep_areas) -> np.ndarray:
        """Wo die Figur nach Licht sehen darf (Formel aus 31b, E-109): hell überall,
        dämmrig im Bereich ihrer Sichtweite dämmrig, dunkel im Bereich ihrer Sichtweite
        dunkel (None: unbegrenzt)."""
        allowed = level == BRIGHT
        field = light.cell if light.cell is not None else figure.diameter
        for stage, feet in ((DIM, figure.sight_dim), (DARK, figure.sight_dark)):
            selected = level == stage
            if feet is None:
                allowed |= selected
                continue
            reach = feet / light.feet_per_cell * field
            r0, r1, c0, c1, inside = self._area(figure, reach, level.shape, keep_areas)
            allowed[r0:r1, c0:c1] |= selected[r0:r1, c0:c1] & inside
        return allowed

    def _light_statuses(self, sources: tuple[LightInput, ...]) -> dict[str, LightStatus]:
        """Status und Ursprung jeder Quelle (H2, H3 der Prüfung zu Plan 33). Frei: Ursprung
        ist ihr Punkt, wirkt nicht näher als ORIGIN_CLEARANCE an einer sperrenden Strecke
        im aktuellen Türzustand (gegen ``blocking_segments`` mit Verbindungsstücken, N1)
        oder außerhalb der Karte. Getragen: Ursprung wie bei Figuren über ``locate`` des
        Trägers, wirkt nicht bei verstecktem Träger oder ohne Ursprung."""
        a, b = self.blocking_segments()
        statuses: dict[str, LightStatus] = {}
        keep_places: dict[tuple, Placement] = {}
        for source in sources:
            # Ursprung auch für ausgeschaltete Lichter und versteckte Träger: "Licht ablegen"
            # legt die Quelle dort ab (M1 der Prüfung nach dem Bau 33). Leuchten tut nur, was
            # an ist und einen Ursprung hat
            if source.carried:
                place_key = (source.x, source.y, source.diameter)
                placement = self._light_places.get(place_key)
                if placement is None:
                    placement = self.locate(source.x, source.y, source.diameter, True)
                keep_places[place_key] = placement
                origin = placement.origin if placement.status == SEES else None
                if not source.on:
                    status = LIGHT_OFF
                elif not source.visible:
                    status = LIGHT_HIDDEN
                elif origin is None:
                    status = LIGHT_NO_CARRIER_ORIGIN
                else:
                    status = LIGHT_SHINES
            else:
                inside = 0 <= source.x < self.width and 0 <= source.y < self.height
                point = np.array([[source.x, source.y]], dtype=float)
                at_wall = not inside or _point_distances(point, a, b)[0] < ORIGIN_CLEARANCE
                origin = None if at_wall else (source.x, source.y)
                if not source.on:
                    status = LIGHT_OFF
                elif at_wall:
                    status = LIGHT_AT_WALL
                else:
                    status = LIGHT_SHINES
            statuses[source.id] = LightStatus(status, origin)
        self._light_places = keep_places
        return statuses

    def _light_level(self, light: Light, statuses: dict[str, LightStatus], shape) -> np.ndarray:
        """Lichtkarte je Maskenpunkt: Grundhelligkeit als Untergrenze, je leuchtende Quelle
        hell bis R_hell und dämmrig bis R_hell + R_dämmrig im Lichtpolygon, an jeder Stelle
        das hellste Licht (E-116, E-117)."""
        level = np.full(shape, AMBIENT_LEVEL[light.ambient], dtype=np.uint8)
        keep_polygons: dict[tuple[float, float], np.ndarray] = {}
        keep_values: dict[tuple, tuple[tuple[int, int, int, int], np.ndarray]] = {}
        for source in light.sources:
            status = statuses[source.id]
            if status.status != LIGHT_SHINES:
                continue
            origin = status.origin
            diameter = source.diameter if source.carried else 0.0
            r_bright = light.feet_px(source.bright)
            r_dim = light.feet_px(source.bright + source.dim)
            window = light_rect(source.x, source.y, diameter, r_dim, shape)
            if window is None:
                continue
            polygon = self._light_polygons.get(origin)
            if polygon is None:
                polygon = visibility_polygon(origin, self._prepared, self._blocking)
                self.light_polygons_computed += 1
            keep_polygons[origin] = polygon
            values_key = (origin, source.x, source.y, diameter, r_bright, r_dim, window)
            values = self._light_values.get(values_key)
            if values is None:
                r0, r1, c0, c1 = window
                lit = polygon_mask_window(polygon, self.width, self.height, window)
                lit &= ~self._near[r0:r1, c0:c1]
                dim_area = light_area_window(source.x, source.y, diameter, r_dim, window)
                bright_area = light_area_window(source.x, source.y, diameter, r_bright, window)
                stage = np.where(lit & bright_area, BRIGHT, np.where(lit & dim_area, DIM, DARK))
                values = (window, _frozen(stage.astype(np.uint8)))
                self.light_values_computed += 1
            keep_values[values_key] = values
            (r0, r1, c0, c1), stage = values
            np.maximum(level[r0:r1, c0:c1], stage, out=level[r0:r1, c0:c1])
        self._light_polygons = keep_polygons
        self._light_values = keep_values
        return level

    def _compute_figure(self, figure: Figure, prepared: Prepared):
        placement = self.locate(figure.x, figure.y, figure.diameter, figure.visible)
        empty = _frozen(np.zeros(mask_shape(self.width, self.height), dtype=bool))
        if placement.status != SEES or placement.origin is None:
            return FigureVision(placement.status, placement.origin), empty, placement
        polygon = visibility_polygon(placement.origin, prepared, self._blocking)
        mask = polygon_mask(polygon, self.width, self.height) & ~self._near
        return FigureVision(SEES, placement.origin), _frozen(mask), placement


def light_rect(
    x: float, y: float, diameter: float, reach: float, shape: tuple[int, int]
) -> tuple[int, int, int, int] | None:
    """Umschließendes Rechteck (r0, r1, c0, c1) eines Lichtbereichs, auf die Maske
    geklemmt. None, wenn der Bereich leer ist (Reichweite 0 oder außerhalb)."""
    if reach <= 0:
        return None
    rows, cols = shape
    s = MASK_SCALE
    half = diameter / 2
    c0 = max(0, math.ceil((x - half - reach) / s - 0.5))
    c1 = min(cols, math.ceil((x + half + reach) / s - 0.5) + 1)
    r0 = max(0, math.ceil((y - half - reach) / s - 0.5))
    r1 = min(rows, math.ceil((y + half + reach) / s - 0.5) + 1)
    if c0 >= c1 or r0 >= r1:
        return None
    return r0, r1, c0, c1


def light_area_window(
    x: float, y: float, diameter: float, reach: float, window: tuple[int, int, int, int]
) -> np.ndarray:
    """Lichtbereich im Fenster (H5 der Prüfung zu Plan 33): Punktmitte im Fußabdruck des
    Trägers (halboffen, frei: kein Fußabdruck) oder Abstand kleiner ``reach`` (E-113).
    Reichweite 0 heißt nichts, kein Rückfall auf einen Punkt (anders als ``sight_area``)."""
    r0, r1, c0, c1 = window
    if reach <= 0:
        return np.zeros((r1 - r0, c1 - c0), dtype=bool)
    s = MASK_SCALE
    half = diameter / 2
    in_x, dx = _axis_distance((np.arange(c0, c1) + 0.5) * s, x - half, x + half)
    in_y, dy = _axis_distance((np.arange(r0, r1) + 0.5) * s, y - half, y + half)
    return (in_y[:, None] & in_x[None, :]) | (dy[:, None] ** 2 + dx[None, :] ** 2 < reach * reach)


def _axis_distance(centres: np.ndarray, low: float, high: float) -> tuple[np.ndarray, np.ndarray]:
    """Je Punktmitte: liegt sie im halboffenen Intervall [low, high), und ihr Abstand zum
    Intervall (0 innen, sonst bis zur nächsten Kante)."""
    inside = (centres >= low) & (centres < high)
    distance = np.where(centres < low, low - centres, np.maximum(centres - high, 0.0))
    return inside, distance


def sight_area(
    x: float, y: float, diameter: float, reach: float, shape: tuple[int, int]
) -> tuple[int, int, int, int, np.ndarray]:
    """Bereich der Sichtweite (E-112, E-113), nur in Kartenpixeln (Vorbereitung F6, N6).

    Ein Maskenpunkt zählt, wenn seine Mitte im Fußabdruck der Figur liegt (Quadrat in
    Figurengröße um die Mitte, nicht um den Ursprung, halboffen wie die Token-Regel
    ``Scene.token_seen``) oder ihr Abstand zum Fußabdruck kleiner als ``reach`` ist. Ein
    Punkt genau auf der Grenze zählt nicht (M1 zu Plan 31b): So sieht eine Figur bei 0 Fuß
    genau ihr eigenes Feld. Ohne Punkt im Bereich der Punkt unter der Mitte.

    Rückgabe (r0, r1, c0, c1, Maske): die Maske gilt für Zeilen r0..r1 und Spalten c0..c1
    der Sichtmaske, auf die Karte geklemmt (M-b). Gerechnet wird nur im umschließenden
    Rechteck, Abstände getrennt je Achse, Vergleich der Quadrate ohne Wurzel (M5)."""
    rows, cols = shape
    s = MASK_SCALE
    half = diameter / 2
    low_x, high_x, low_y, high_y = x - half, x + half, y - half, y + half
    c0 = max(0, math.ceil((low_x - reach) / s - 0.5))
    c1 = min(cols, math.ceil((high_x + reach) / s - 0.5) + 1)
    r0 = max(0, math.ceil((low_y - reach) / s - 0.5))
    r1 = min(rows, math.ceil((high_y + reach) / s - 0.5) + 1)
    if c0 < c1 and r0 < r1:
        # Punktmitten mit Versatz des Ausschnitts (Prüfbefund M3 zu Plan 31b)
        in_x, dx = _axis_distance((np.arange(c0, c1) + 0.5) * s, low_x, high_x)
        in_y, dy = _axis_distance((np.arange(r0, r1) + 0.5) * s, low_y, high_y)
        inside = (in_y[:, None] & in_x[None, :]) | (
            dy[:, None] ** 2 + dx[None, :] ** 2 < reach * reach
        )
        if inside.any():
            return r0, r1, c0, c1, _frozen(inside)
    mx, my = math.floor(x / s), math.floor(y / s)
    if 0 <= mx < cols and 0 <= my < rows:
        return my, my + 1, mx, mx + 1, _frozen(np.ones((1, 1), dtype=bool))
    return 0, 0, 0, 0, _frozen(np.zeros((0, 0), dtype=bool))
