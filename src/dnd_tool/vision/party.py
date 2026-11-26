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

from dnd_tool.core.scene import LIGHT_BRIGHT, LIGHT_DIM, LIGHT_LEVELS, MASK_SCALE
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
    # Sichtweiten in Feldern bei dämmrig und dunkel, None unbegrenzt (F5, E-109 bis
    # E-111). Ohne Standardwert: Wer sie nicht durchreicht, bekommt einen Fehler statt
    # still voller Sicht (Prüfbefund M4 zu Plan 31)
    sight_dim: int | None
    sight_dark: int | None


@dataclass(frozen=True)
class Light:
    """Licht für die Sicht (F5): Grundhelligkeit der Szene und Feldgröße in Kartenpixeln
    (None ohne Grid: ein Feld zählt dann so viel wie der Durchmesser der Figur, E-111).
    F6 ersetzt die Grundhelligkeit später durch eine Lichtkarte je Maskenpunkt:
    sichtbar = Vereinigung über Figuren f von Sichtfeld_f geschnitten mit
    (hell oder dämmrig mit Bereich_dämmrig,f oder dunkel mit Bereich_dunkel,f)."""

    ambient: str
    cell: float | None

    def __post_init__(self) -> None:
        if self.ambient not in LIGHT_LEVELS:
            raise ValueError(f"Unbekannte Lichtstufe: {self.ambient!r}")

    def reach(self, figure: Figure) -> int | None:
        """Wirksame Sichtweite in Feldern, None unbegrenzt."""
        if self.ambient == LIGHT_BRIGHT:
            return None
        return figure.sight_dim if self.ambient == LIGHT_DIM else figure.sight_dark


BRIGHT_NO_GRID = Light(LIGHT_BRIGHT, None)  # für Tests ohne Licht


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
        self.computed = 0  # Zahl der neu gerechneten Figuren (für Tests)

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
        for figure in figures:
            key = (figure.x, figure.y, figure.diameter, figure.visible)
            cached = self._figures.get(key)
            if cached is None:
                cached = self._compute_figure(figure, prepared)
                self.computed += 1
            keep[key] = cached
            vision, mask, _ = cached
            result[figure.id] = vision
            reach = light.reach(figure)
            if reach is None:
                union |= mask
            else:
                r0, r1, c0, c1 = sight_area(figure, reach, light.cell, mask.shape)
                union[r0:r1, c0:c1] |= mask[r0:r1, c0:c1]
        self._figures = keep
        return PartyVision(mask=_frozen(union), figures=result)

    def _compute_figure(self, figure: Figure, prepared: Prepared):
        placement = self.locate(figure.x, figure.y, figure.diameter, figure.visible)
        empty = _frozen(np.zeros(mask_shape(self.width, self.height), dtype=bool))
        if placement.status != SEES or placement.origin is None:
            return FigureVision(placement.status, placement.origin), empty, placement
        polygon = visibility_polygon(placement.origin, prepared, self._blocking)
        mask = polygon_mask(polygon, self.width, self.height) & ~self._near
        return FigureVision(SEES, placement.origin), _frozen(mask), placement


def sight_area(
    figure: Figure, reach: int, cell: float | None, shape: tuple[int, int]
) -> tuple[int, int, int, int]:
    """Bereich der Sichtweite als Maskenzeilen und -spalten (r0, r1, c0, c1), halboffen:
    Quadrat nach D&D-Rasterregel (E-110), Fußabdruck der Figur (Quadrat in Figurengröße um
    die Mitte, nicht um den Ursprung) um ``reach`` Felder in jede Richtung erweitert. Ein
    Maskenpunkt zählt, wenn seine Mitte im Quadrat liegt, mit derselben Formel wie die
    Token-Regel (``Scene.token_seen``, N-f). Ohne Punkt im Quadrat der Punkt unter der
    Mitte. Indizes auf die Maske geklemmt (M-b)."""
    rows, cols = shape
    s = MASK_SCALE
    field = cell if cell is not None else figure.diameter  # ohne Grid (E-111)
    half = figure.diameter / 2 + reach * field
    c0 = max(0, math.ceil((figure.x - half) / s - 0.5))
    c1 = min(cols, math.ceil((figure.x + half) / s - 0.5))
    r0 = max(0, math.ceil((figure.y - half) / s - 0.5))
    r1 = min(rows, math.ceil((figure.y + half) / s - 0.5))
    if c0 < c1 and r0 < r1:
        return r0, r1, c0, c1
    mx, my = math.floor(figure.x / s), math.floor(figure.y / s)
    if 0 <= mx < cols and 0 <= my < rows:
        return my, my + 1, mx, mx + 1
    return 0, 0, 0, 0
