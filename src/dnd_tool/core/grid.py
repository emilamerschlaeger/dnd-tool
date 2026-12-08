"""Quadratraster (E-013) und Kalibrierung über zwei Eckpunkte (K3). Ohne Qt.

Weltkoordinaten sind Bildpixel der Karte. Das Grid ist eine Transformation:
Ursprung und Zellgröße in Pixeln.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# Ab dieser relativen Abweichung zwischen waagerechter und senkrechter
# Zellgröße wird gewarnt (z. B. verzerrt exportierte Karte).
DEVIATION_WARNING = 0.01
# Kleinste Zelle der Kalibrierung in Kartenpixeln (E-152): Die Fog-Maske hat 4 px je Punkt,
# darunter hätte eine Zelle weniger als 2 x 2 Punkte
MIN_CELL_PX = 8.0
# Waagerechter Abstand der Ecken unter diesem Anteil des senkrechten: Warnung, die zweite
# Ecke liegt fast senkrecht über oder unter der ersten (E-152, B-22 der Analyse 2b)
STEEP_RATIO = 0.2


@dataclass(frozen=True, slots=True)
class Grid:
    origin_x: float
    origin_y: float
    cell_size: float

    def __post_init__(self) -> None:
        if not all(math.isfinite(v) for v in (self.origin_x, self.origin_y, self.cell_size)):
            raise ValueError("Grid-Werte müssen endliche Zahlen sein.")
        if not self.cell_size > 0:
            raise ValueError("Zellgröße muss positiv sein.")

    def cell_at(self, x: float, y: float) -> tuple[int, int]:
        """Spalte und Zeile des Felds, in dem der Punkt liegt."""
        return (
            math.floor((x - self.origin_x) / self.cell_size),
            math.floor((y - self.origin_y) / self.cell_size),
        )

    def cell_center(self, col: int, row: int) -> tuple[float, float]:
        return (
            self.origin_x + (col + 0.5) * self.cell_size,
            self.origin_y + (row + 0.5) * self.cell_size,
        )

    def snap(self, x: float, y: float, size_cells: float) -> tuple[float, float]:
        """Einrasten (T5): gerade Größen (2, 4) auf den Kreuzungspunkt, sonst Feldmitte."""
        if size_cells >= 2 and size_cells == int(size_cells) and int(size_cells) % 2 == 0:
            col = round((x - self.origin_x) / self.cell_size)
            row = round((y - self.origin_y) / self.cell_size)
            return (self.origin_x + col * self.cell_size, self.origin_y + row * self.cell_size)
        return self.cell_center(*self.cell_at(x, y))


Line = tuple[float, float, float, float]


def grid_lines(
    origin_x: float, origin_y: float, cell_size: float, width: float, height: float
) -> list[Line]:
    """Rasterlinien (x1, y1, x2, y2), die eine Karte der Größe width × height abdecken (K4)."""
    if not cell_size > 0:
        raise ValueError("Zellgröße muss positiv sein.")
    lines: list[Line] = []
    x = origin_x % cell_size
    while x <= width:
        lines.append((x, 0.0, x, float(height)))
        x += cell_size
    y = origin_y % cell_size
    while y <= height:
        lines.append((0.0, y, float(width), y))
        y += cell_size
    return lines


@dataclass(frozen=True, slots=True)
class Calibration:
    """Ergebnis der Kalibrierung."""

    grid: Grid
    cells_x: int
    cells_y: int
    deviation: float  # relative Abweichung waagerecht/senkrecht, 0.0 = exakt quadratisch
    steep: bool = False  # zweite Ecke fast senkrecht über oder unter der ersten (E-152)

    @property
    def is_suspicious(self) -> bool:
        return self.deviation > DEVIATION_WARNING


def grid_from_corners(a: tuple[float, float], b: tuple[float, float], cells_x: int) -> Calibration:
    """Grid aus zwei Rasterecken und der Zahl der Felder waagerecht dazwischen.

    Die senkrechte Feldzahl wird aus der waagerechten Zellgröße gerundet. Die
    Zellgröße ist danach der Mittelwert über beide Strecken. Der Ursprung wird
    so verschoben, dass das Raster die ganze Karte abdeckt.
    """
    if cells_x < 1:
        raise ValueError("Mindestens ein Feld waagerecht.")
    dx = abs(b[0] - a[0])
    dy = abs(b[1] - a[1])
    if dx == 0:
        raise ValueError("Die Ecken dürfen nicht übereinander liegen.")
    size_x = dx / cells_x
    cells_y = round(dy / size_x)
    if cells_y >= 1:
        size_y = dy / cells_y
        cell = (dx + dy) / (cells_x + cells_y)
        deviation = abs(size_x - size_y) / cell
    else:
        cell = size_x
        deviation = 0.0
    if cell < MIN_CELL_PX:
        # Fehlklick fast senkrecht unter der ersten Ecke ergäbe eine winzige Zelle, das
        # Gitter hinge beim Zeichnen (B-22 der Analyse 2b)
        raise ValueError(
            f"Zelle {cell:.2f} px, mindestens {MIN_CELL_PX:.0f} px. Ecken oder Feldzahl prüfen."
        )
    # Ursprung aus der Mitte zwischen beiden Ecken: Die Klickfehler beider Ecken
    # mitteln sich, statt dass der Fehler der ersten Ecke voll durchschlägt.
    mid_x = (a[0] + b[0]) / 2
    mid_y = (a[1] + b[1]) / 2
    start_x = mid_x - cells_x * cell / 2
    start_y = mid_y - cells_y * cell / 2 if cells_y >= 1 else min(a[1], b[1])
    grid = Grid(origin_x=start_x % cell, origin_y=start_y % cell, cell_size=cell)
    return Calibration(
        grid=grid,
        cells_x=cells_x,
        cells_y=cells_y,
        deviation=deviation,
        steep=dx < STEEP_RATIO * dy,
    )
