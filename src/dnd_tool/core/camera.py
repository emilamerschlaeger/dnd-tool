"""Kamera des Spielerfensters (B2, E-050, E-051). Ohne Qt.

Die Kamera ist ein Zielbereich in Kartenpixeln: "mindestens dieser Bereich ist
sichtbar". Sie ist kein Szeneninhalt (E-022), wird nicht gespeichert und zählt nicht
als ungespeicherte Änderung.

Ein Schreiber: Nur das DM-Fenster ändert die Kamera. Das Spielerfenster meldet nur
seine Größe. Den tatsächlich sichtbaren Bereich berechnet ``visible_region`` für beide
Fenster gleich, so stimmen Spielerbild und Rahmen im DM-Fenster überein.
"""

from __future__ import annotations

from collections.abc import Callable

Rect = tuple[float, float, float, float]  # x, y, Breite, Höhe in Kartenpixeln
Listener = Callable[[], None]

# Mindestgröße des Zielbereichs ohne Grid: Anteil der Kartenbreite und -höhe (N4)
MIN_FRACTION_WITHOUT_GRID = 1 / 32


def visible_region(target: Rect, view_width: int, view_height: int) -> Rect:
    """Sichtbarer Bereich: Zielbereich mittig, auf das Seitenverhältnis der Ansicht erweitert."""
    x, y, w, h = target
    cx, cy = x + w / 2, y + h / 2
    view_ratio = view_width / view_height
    if w / h < view_ratio:
        w = h * view_ratio
    else:
        h = w / view_ratio
    return (cx - w / 2, cy - h / 2, w, h)


def _inside(start: float, length: float, limit: float) -> float:
    """Lage auf einer Achse: ganz innerhalb der Karte, wenn der Bereich hineinpasst,
    sonst mittig (Wunsch Emil, 2026-11-16: Rahmen nie über den Kartenrand beim Zoomen)."""
    if length <= limit:
        return min(max(start, 0.0), limit - length)
    return (limit - length) / 2


class PlayerCamera:
    """Zielbereich des Spielerfensters mit Grenzen und Benachrichtigung."""

    def __init__(self, map_width: int, map_height: int) -> None:
        self._listeners: list[Listener] = []
        self.view_size: tuple[int, int] | None = None
        self.cell_size: float | None = None
        self.map_width = map_width
        self.map_height = map_height
        self.target: Rect = (0.0, 0.0, float(map_width), float(map_height))

    # --- Benachrichtigung ---

    def subscribe(self, listener: Listener) -> None:
        self._listeners.append(listener)

    def unsubscribe(self, listener: Listener) -> None:
        if listener in self._listeners:
            self._listeners.remove(listener)

    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()

    # --- Zustand ---

    def visible(self) -> Rect | None:
        """Tatsächlich sichtbarer Bereich, sobald das Spielerfenster seine Größe gemeldet hat."""
        if self.view_size is None:
            return None
        x, y, w, h = visible_region(self.target, *self.view_size)
        return (
            _inside(x, w, float(self.map_width)),
            _inside(y, h, float(self.map_height)),
            w,
            h,
        )

    def set_view_size(self, width: int, height: int) -> None:
        """Rückkanal des Spielerfensters: nur die Größe, nie ein Ausschnitt (E-050)."""
        if width <= 0 or height <= 0:
            return
        if self.view_size == (width, height):
            return
        self.view_size = (width, height)
        self._notify()

    def reset(self, map_width: int, map_height: int, cell_size: float | None = None) -> None:
        """Neue Karte: ganze Karte zeigen (Kartenwechsel, Laden)."""
        self.map_width = map_width
        self.map_height = map_height
        self.cell_size = cell_size
        self.target = (0.0, 0.0, float(map_width), float(map_height))
        self._notify()

    def set_cell_size(self, cell_size: float | None) -> None:
        """Grid geändert: Mindestgröße neu, Zielbereich neu begrenzen."""
        if self.cell_size == cell_size:
            return
        self.cell_size = cell_size
        self._set(self.target)

    # --- Befehle des DM ---

    def show_all(self) -> None:
        self._set((0.0, 0.0, float(self.map_width), float(self.map_height)))

    def center_on(self, x: float, y: float) -> None:
        _, _, w, h = self.target
        self._set((x - w / 2, y - h / 2, w, h))

    def move_by(self, dx: float, dy: float) -> None:
        x, y, w, h = self.target
        self._set((x + dx, y + dy, w, h))

    def zoom(self, factor: float) -> None:
        """factor > 1 zoomt hinein (kleinerer Zielbereich), um die Mitte des Bereichs."""
        if factor <= 0:
            return
        x, y, w, h = self.target
        cx, cy = x + w / 2, y + h / 2
        w, h = w / factor, h / factor
        self._set((cx - w / 2, cy - h / 2, w, h))

    # --- Grenzen ---

    def _min_size(self) -> tuple[float, float]:
        if self.cell_size:
            return (self.cell_size, self.cell_size)
        return (
            self.map_width * MIN_FRACTION_WITHOUT_GRID,
            self.map_height * MIN_FRACTION_WITHOUT_GRID,
        )

    def _set(self, rect: Rect) -> None:
        x, y, w, h = rect
        cx, cy = x + w / 2, y + h / 2
        # Größe: gleichmäßig skaliert, höchstens die ganze Karte, mindestens 1 Feld
        scale = min(1.0, self.map_width / w, self.map_height / h)
        min_w, min_h = self._min_size()
        scale = max(scale, min_w / w, min_h / h)
        w, h = w * scale, h * scale
        # Lage: Zielbereich ganz auf der Karte (P8, Wunsch Emil nach dem Praxischeck)
        x = _inside(cx - w / 2, w, float(self.map_width))
        y = _inside(cy - h / 2, h, float(self.map_height))
        new = (x, y, w, h)
        if new == self.target:
            return
        self.target = new
        self._notify()
