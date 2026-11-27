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
    MASK_SCALE,
    valid_feet_per_cell,
)
from dnd_tool.core.walls import Wall
from dnd_tool.vision.footprint import SEES, Placement, locate
from dnd_tool.vision.polygon import visibility_polygon
from dnd_tool.vision.raster import mask_shape, near_wall_mask, polygon_mask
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
BRIGHT_NO_GRID = Light(ambient=LIGHT_BRIGHT, cell=None, feet_per_cell=DEFAULT_FEET_PER_CELL)


@dataclass(frozen=True)
class FigureVision:
    status: str
    origin: tuple[float, float] | None


@dataclass(frozen=True)
class PartyVision:
    mask: np.ndarray  # schreibgeschützt, Form wie die Fog-Maske
    figures: dict[str, FigureVision]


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
        union = np.zeros(mask_shape(self.width, self.height), dtype=bool)
        result: dict[str, FigureVision] = {}
        keep: dict[tuple, tuple[FigureVision, np.ndarray, Placement]] = {}
        keep_areas: dict[tuple, tuple[int, int, int, int, np.ndarray]] = {}
        for figure in figures:
            key = (figure.x, figure.y, figure.diameter, figure.visible)
            cached = self._figures.get(key)
            if cached is None:
                cached = self._compute_figure(figure, prepared)
                self.computed += 1
            keep[key] = cached
            vision, mask, _ = cached
            result[figure.id] = vision
            reach = light.reach_px(figure)
            if reach is None:
                union |= mask
            else:
                area_key = (figure.x, figure.y, figure.diameter, reach, mask.shape)
                area = self._areas.get(area_key)
                if area is None:
                    area = sight_area(figure.x, figure.y, figure.diameter, reach, mask.shape)
                    self.areas_computed += 1
                keep_areas[area_key] = area
                r0, r1, c0, c1, inside = area
                union[r0:r1, c0:c1] |= mask[r0:r1, c0:c1] & inside
        self._figures = keep
        self._areas = keep_areas
        return PartyVision(mask=_frozen(union), figures=result)

    def _compute_figure(self, figure: Figure, prepared: Prepared):
        placement = self.locate(figure.x, figure.y, figure.diameter, figure.visible)
        empty = _frozen(np.zeros(mask_shape(self.width, self.height), dtype=bool))
        if placement.status != SEES or placement.origin is None:
            return FigureVision(placement.status, placement.origin), empty, placement
        polygon = visibility_polygon(placement.origin, prepared, self._blocking)
        mask = polygon_mask(polygon, self.width, self.height) & ~self._near
        return FigureVision(SEES, placement.origin), _frozen(mask), placement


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
