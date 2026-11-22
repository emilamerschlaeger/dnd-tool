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

from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np

from dnd_tool.core.walls import Wall
from dnd_tool.vision.footprint import SEES, Placement, field_points, locate, token_visible
from dnd_tool.vision.polygon import visibility_polygon
from dnd_tool.vision.raster import mask_shape, near_wall_mask, polygon_mask
from dnd_tool.vision.segments import Prepared, prepare, shape_key

# Höchstzahl gespeicherter Token-Standorte, danach wird der Speicher geleert
TOKEN_CACHE_LIMIT = 2000


@dataclass(frozen=True)
class Figure:
    """Eine Spielerfigur, wie die Sicht sie braucht."""

    id: str
    x: float  # beim Ziehen die Startposition (E-067)
    y: float
    diameter: float  # Kartenpixel
    visible: bool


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
        # Token-Regel (E-078): nur die Punkte des Felds pro Token, nie "sichtbar ja/nein" (H1)
        self._tokens: dict[tuple, tuple[np.ndarray, np.ndarray]] = {}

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
            self._tokens.clear()  # Felder der Tokens ebenso (Prüfbefund H1 zu 25a)

    def blocking_segments(self) -> tuple[np.ndarray, np.ndarray]:
        """Sperrende Strecken ohne Kartenrand (für Ursprung, Teile, Token-Regel)."""
        prepared = self._prepared
        keep = self._blocking & ~prepared.is_border
        return prepared.a[keep], prepared.b[keep]

    @property
    def near(self) -> np.ndarray:
        return self._near

    def locate(self, x: float, y: float, diameter: float, visible: bool = True) -> Placement:
        """Standort eines Tokens im aktuellen Wandstand (Token-Regel)."""
        a, b = self.blocking_segments()
        return locate(x, y, diameter, visible, a, b, self._near, self.width, self.height)

    def visible_tokens(
        self, walls: Iterable[Wall], tokens: Iterable[tuple[str, float, float, float]], vision
    ) -> frozenset[str]:
        """Token-Regel für die Spieler (E-078): IDs der Tokens, deren Feld mindestens zur
        Hälfte in der aktuellen Sicht liegt. Gerechnet mit der aktuellen Position, auch
        beim Ziehen (Prüfbefund H2 zu 25a). Zwischengespeichert werden nur die Punkte des
        Felds (sie hängen an den Wänden, H1), die Prüfung gegen die Sicht läuft jedes Mal
        neu."""
        self._update_walls(list(walls))
        mask = vision.mask
        result = set()
        for token_id, x, y, diameter in tokens:
            key = (x, y, diameter)
            points = self._tokens.get(key)
            if points is None:
                points = field_points(x, y, diameter, self._near, self.width, self.height)
                self._tokens[key] = points
            if token_visible(points, mask):
                result.add(token_id)
        if len(self._tokens) > TOKEN_CACHE_LIMIT:
            self._tokens.clear()  # Ziehen erzeugt viele Zwischenstände
        return frozenset(result)

    def compute(self, walls: Iterable[Wall], figures: Iterable[Figure]) -> PartyVision:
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
            union |= mask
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
