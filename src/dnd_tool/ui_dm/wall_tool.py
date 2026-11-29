"""Wand-Editor (W1b, E-068, E-069): Zeichnen und Auswählen.

Die Kartenansicht gibt Mausereignisse in Kartenkoordinaten weiter, dazu, ob Alt
gedrückt ist, und wie viele Kartenpixel ein Bildschirmpixel ist (``px``). Alle
Änderungen laufen über die Methoden der Szene, ein Klick ist ein Rückgängig-Schritt.

Einrasten:
- Linienzug: frei, an bestehenden Endpunkten und auf bestehenden Wänden. Mit Alt
  an Gitterecken (E-068).
- Rechteck-Raum: Ecken an Gitterecken, mit Alt frei wie ein Linienzug (E-069).
- Kartenrand (E-144): Kein Wandpunkt liegt außerhalb der Karte. In Fangweite rastet er auf
  dem Rand ein (Vorrang Endpunkt, Rand, Wand). Mit Vorgänger wird er in Richtung der Linie
  am Rand abgeschnitten, sonst geklemmt.
"""

from __future__ import annotations

import math

from dnd_tool.core.walls import (
    LENGTH_EPS,
    ON_WALL_EPS,
    SNAP_FREE,
    Wall,
    WallIndex,
    clamp_to_map,
    cut_at_border,
    door_span,
    inside_map,
    point_at,
    project,
    snap_to_border,
)
from dnd_tool.ui_dm.renderer import DmRenderer
from dnd_tool.ui_dm.shortcuts import DOOR_PLACE, WALL_DRAW, WALL_SELECT

# Bildschirmpixel
SNAP_PX = 10  # Fangradius für Endpunkte und Wände
HIT_PX = 6  # Trefferbreite beim Auswählen einer Wand
CLICK_PX = 4  # weniger Mausweg zählt als Klick, nicht als Ziehen (wie beim Tür-Klick)

DRAW_HINT = (
    "Wände zeichnen: Klick setzt Punkte, Doppelklick oder Eingabe beendet, Ziehen zeichnet "
    "einen Raum. Strg: waagerecht/senkrecht. Alt: Gitter (beim Raum: frei). Esc beendet."
)
SELECT_HINT = (
    "Wände auswählen: Klick wählt, Entf löscht, Endpunkt ziehen verschiebt. Alt: Gitter. "
    "Esc beendet."
)
DOOR_HINT = (
    "Türen setzen: Klick auf eine Wand setzt eine Tür von einem Feld, Ziehen entlang der "
    "Wand eine freie Länge. Alt: ohne Gitter. Esc beendet."
)
DOOR_REJECTED = "Keine Tür gesetzt: zu kurz oder hier liegt schon eine Tür."

Point = tuple[float, float]


class WallTool:
    """Zustand eines Wand-Werkzeugs. ``mode`` ist WALL_DRAW oder WALL_SELECT."""

    def __init__(self, renderer: DmRenderer, mode: str) -> None:
        if mode not in (WALL_DRAW, WALL_SELECT, DOOR_PLACE):
            raise ValueError(f"Unbekanntes Wand-Werkzeug: {mode}")
        self.renderer = renderer
        self.mode = mode
        self.message: str | None = None  # Meldung für die Statusleiste (z. B. Tür abgelehnt)
        self._door_wall: Wall | None = None  # Wand, auf der die Tür entsteht
        self.points: list[Point] = []  # aktiver Linienzug (Zeichnen)
        self._press: Point | None = None
        self._dragging = False  # Mausweg über CLICK_PX seit dem Drücken
        self._drag_point: Point | None = None  # Endpunkt, der verschoben wird (Auswählen)
        self._drag_target: Point | None = None

    @property
    def hint(self) -> str:
        return {WALL_DRAW: DRAW_HINT, WALL_SELECT: SELECT_HINT, DOOR_PLACE: DOOR_HINT}[self.mode]

    @property
    def model(self):
        return self.renderer.model

    @property
    def index(self) -> WallIndex:
        return self.renderer.wall_index()

    # --- Einrasten ---

    def _grid_corner(self, x: float, y: float) -> Point:
        grid = self.model.grid
        if grid is None:
            return (x, y)
        return grid.snap(x, y, 2.0)  # gerade Größe: Kreuzungspunkt (T5)

    # --- Kartenrand (W1 Nachtrag, E-144): kein Wandpunkt außerhalb der Karte ---

    def _size(self) -> tuple[float, float]:
        return float(self.model.map_width), float(self.model.map_height)

    def _keep_inside(self, point: Point, previous: Point | None = None) -> Point:
        """Mit Vorgänger in Richtung der Linie am Rand abgeschnitten, sonst geklemmt."""
        if previous is not None:
            return cut_at_border(previous, point, *self._size())
        return clamp_to_map(*point, *self._size())

    def _endpoint_inside(
        self, x: float, y: float, radius: float, exclude: Point | None = None
    ) -> Point | None:
        """Nächster Endpunkt in Fangweite, nur wenn er auf der Karte liegt (alte Wände
        außerhalb fangen nicht)."""
        endpoint = self.index.nearest_endpoint(x, y, radius, exclude)
        if endpoint is None or not inside_map(*endpoint, *self._size()):
            return None
        return endpoint

    def _on_border(self, point: Point) -> bool:
        width, height = self._size()
        return point[0] in (0.0, width) or point[1] in (0.0, height)

    def snap_line_point(
        self,
        x: float,
        y: float,
        alt: bool,
        px: float,
        previous: Point | None = None,
        exclude_point: Point | None = None,
        exclude_ids: tuple[str, ...] | list[str] = (),
    ) -> Point:
        """Linienpunkt: Vorrang Endpunkt, Kartenrand, Wand, frei (E-068, E-144). Mit Alt die
        Gitterecke. Nie außerhalb der Karte."""
        x, y = self._keep_inside((x, y), previous)
        if alt:
            return self._keep_inside(self._grid_corner(x, y), previous)
        radius = SNAP_PX * px
        endpoint = self._endpoint_inside(x, y, radius, exclude_point)
        if endpoint is not None:
            return endpoint
        border = snap_to_border(x, y, *self._size(), radius)
        if border != (x, y):
            return border
        hit = self.index.nearest_wall(x, y, radius, exclude_ids, walls_only=True)
        if hit is not None:
            return clamp_to_map(*hit[1], *self._size())
        return (x, y)

    def locked_point(self, x: float, y: float, alt: bool, px: float) -> Point:
        """Strg-Sperre (E-070): Stück vom letzten Punkt genau waagerecht oder senkrecht.

        Die Achse folgt der größeren Mausbewegung seit dem letzten Punkt. Die Sperre geht
        dem Einrasten vor. Mit Alt springt die freie Koordinate auf die nächste
        Gitterlinie. Ein Endpunkt, der genau auf der gesperrten Linie liegt, fängt den
        Punkt trotzdem (z. B. der Startpunkt beim Schließen eines Raums). Sonst fängt der
        Schnittpunkt der Linie mit einer nahen Wand (E-071), damit keine Lücke bleibt.
        """
        lx, ly = self.points[-1]
        horizontal = abs(x - lx) >= abs(y - ly)
        grid = self.model.grid
        if alt and grid is not None:
            gx, gy = grid.snap(x, y, 2.0)
            x, y = gx, gy
        width, height = self._size()
        point = clamp_to_map(*((x, ly) if horizontal else (lx, y)), width, height)
        radius = SNAP_PX * px
        endpoint = self._endpoint_inside(*point, radius)
        if endpoint is not None:
            fixed = 1 if horizontal else 0  # gesperrte Koordinate
            if abs(endpoint[fixed] - point[fixed]) <= LENGTH_EPS:
                return endpoint
        # Kartenrand vor Wand (E-144): nur die freie Koordinate rastet ein
        bx, by = snap_to_border(*point, width, height, radius)
        border = (bx, ly) if horizontal else (lx, by)
        if border != point:
            return border
        crossing = self.index.axis_crossing(*point, horizontal, radius)
        return clamp_to_map(*crossing, width, height) if crossing is not None else point

    def line_point(self, x: float, y: float, alt: bool, px: float, ctrl: bool) -> Point:
        """Nächster Punkt des Linienzugs: gesperrt mit Strg, sonst eingerastet."""
        if ctrl and self.points:
            return self.locked_point(x, y, alt, px)
        previous = self.points[-1] if self.points else None
        return self.snap_line_point(x, y, alt, px, previous=previous)

    def snap_room_corner(self, x: float, y: float, alt: bool, px: float) -> Point:
        """Rechteck-Ecke: bestehender Endpunkt im Fangradius, dann Kartenrand, sonst Gitter
        (E-069, E-071, E-144). Mit Alt frei wie ein Linienzug. Nie außerhalb der Karte."""
        if alt:
            return self.snap_line_point(x, y, False, px)
        width, height = self._size()
        x, y = clamp_to_map(x, y, width, height)
        radius = SNAP_PX * px
        endpoint = self._endpoint_inside(x, y, radius)
        if endpoint is not None:
            return endpoint
        gx, gy = clamp_to_map(*self._grid_corner(x, y), width, height)
        bx, by = snap_to_border(x, y, width, height, radius)
        return (bx if bx != x else gx, by if by != y else gy)

    def _is_snapped(self, x: float, y: float, px: float) -> bool:
        return self.index.snap(x, y, SNAP_PX * px)[2] != SNAP_FREE

    # --- Mausereignisse ---

    def press(self, x: float, y: float, alt: bool, px: float) -> None:
        self._press = (x, y)
        self._dragging = False
        self.message = None
        if self.mode == WALL_SELECT:
            self._select_press(x, y, px)
        elif self.mode == DOOR_PLACE:
            hit = self.index.nearest_wall(x, y, SNAP_PX * px, walls_only=True)
            self._door_wall = self.model.walls[hit[0]] if hit else None

    def move(
        self, x: float, y: float, alt: bool, px: float, button: bool, ctrl: bool = False
    ) -> None:
        if button and self._press is not None and not self._dragging:
            px0, py0 = self._press
            self._dragging = math.hypot(x - px0, y - py0) > CLICK_PX * px
        if self.mode == WALL_DRAW:
            self._draw_move(x, y, alt, px, button, ctrl)
        elif self.mode == WALL_SELECT:
            self._select_move(x, y, alt, px, button)
        else:
            self._door_move(x, y, alt, px, button)

    def release(self, x: float, y: float, alt: bool, px: float, ctrl: bool = False) -> None:
        if self._press is None:
            return  # z. B. das Loslassen nach einem Doppelklick
        if self.mode == WALL_DRAW:
            self._draw_release(x, y, alt, px, ctrl)
        elif self.mode == WALL_SELECT:
            self._select_release()
        else:
            self._door_release(x, y, alt)
        self._press = None
        self._dragging = False

    def double_click(self, x: float, y: float, alt: bool, px: float) -> None:
        """Doppelklick beendet den Linienzug. Qt schickt danach noch ein Loslassen,
        das ohne vorheriges Drücken nichts bewirkt."""
        self._press = None
        self.finish()

    def finish(self) -> bool:
        """Linienzug beenden (Eingabe, Esc, Doppelklick). True, wenn einer aktiv war."""
        active = bool(self.points) or self._drag_point is not None
        self.points = []
        self._drag_point = None
        self._drag_target = None
        self.renderer.show_wall_preview([])
        return active

    # --- Zeichnen ---

    def _draw_move(
        self, x: float, y: float, alt: bool, px: float, button: bool, ctrl: bool = False
    ) -> None:
        if self._dragging and not self.points and self._press is not None:
            a = self.snap_room_corner(*self._press, alt, px)
            b = self.snap_room_corner(x, y, alt, px)
            self.renderer.show_wall_preview(_rectangle(a, b))
            self.renderer.show_snap_mark(b)
            return
        point = self.line_point(x, y, alt, px, ctrl)
        if ctrl and self.points:
            # Kreis, wenn der gesperrte Punkt auf einem Endpunkt oder einer Wand liegt
            snapped = alt or self.index.nearest_wall(*point, ON_WALL_EPS) is not None
        else:
            snapped = alt or self._is_snapped(x, y, px) or self._on_border(point)
        self.renderer.show_snap_mark(point if snapped else None)
        if self.points:
            lx, ly = self.points[-1]
            self.renderer.show_wall_preview([(lx, ly, *point)])

    def _draw_release(self, x: float, y: float, alt: bool, px: float, ctrl: bool = False) -> None:
        if self._dragging and not self.points and self._press is not None:
            a = self.snap_room_corner(*self._press, alt, px)
            b = self.snap_room_corner(x, y, alt, px)
            self.renderer.show_wall_preview([])
            if abs(a[0] - b[0]) > 0 and abs(a[1] - b[1]) > 0:
                self.model.add_wall_segments(_rectangle(a, b))
            return
        point = self.line_point(x, y, alt, px, ctrl)
        if not self.points:
            self.points = [point]
            return
        last = self.points[-1]
        if point == last:
            return
        self.model.add_wall_segments([(*last, *point)])
        if len(self.points) >= 2 and point == self.points[0]:
            self.finish()  # Klick auf den Startpunkt schließt den Linienzug
            return
        self.points.append(point)
        self.renderer.show_wall_preview([])

    # --- Auswählen und Endpunkt verschieben ---

    def _select_press(self, x: float, y: float, px: float) -> None:
        self._drag_point = self.index.nearest_endpoint(x, y, SNAP_PX * px)
        self._drag_target = None
        # Am Endpunkt die dort angeschlossene Wand wählen, sonst schmale Trefferbreite
        radius = (SNAP_PX if self._drag_point is not None else HIT_PX) * px
        hit = self.index.nearest_wall(x, y, radius)
        self.renderer.select_wall(hit[0] if hit else None)

    def _attached(self, point: Point) -> list:
        """Wände mit einem Endpunkt auf ``point``, mit derselben Toleranz wie
        ``move_point`` (Prüfbefund N2)."""
        return [
            w for w in self.model.walls.values() if _at(w.x1, w.y1, point) or _at(w.x2, w.y2, point)
        ]

    def _select_move(self, x: float, y: float, alt: bool, px: float, button: bool) -> None:
        if not (button and self._dragging and self._drag_point is not None):
            return
        attached = self._attached(self._drag_point)
        target = (
            clamp_to_map(*self._grid_corner(x, y), *self._size())
            if alt
            else self.snap_line_point(
                x,
                y,
                False,
                px,
                exclude_point=self._drag_point,
                exclude_ids=[w.id for w in attached],
            )
        )
        self._drag_target = target
        preview = []
        for w in attached:
            a = target if _at(w.x1, w.y1, self._drag_point) else (w.x1, w.y1)
            b = target if _at(w.x2, w.y2, self._drag_point) else (w.x2, w.y2)
            preview.append((*a, *b))
        self.renderer.show_wall_preview(preview)
        self.renderer.show_snap_mark(target)

    def _select_release(self) -> None:
        if self._dragging and self._drag_point is not None and self._drag_target is not None:
            self.model.move_wall_point(self._drag_point, self._drag_target)
        self._drag_point = None
        self._drag_target = None
        self.renderer.show_wall_preview([])
        self.renderer.show_snap_mark(None)

    # --- Türen setzen (W2) ---

    def _snap_t(self, wall: Wall, t: float, alt: bool) -> float:
        """Türpunkt am Gitter einrasten, wenn die Gitterecke genau auf der Wand liegt
        (Wände auf Gitterlinien). Organische Wände und Alt: frei."""
        grid = self.model.grid
        if alt or grid is None:
            return t
        cx, cy = grid.snap(*point_at(wall, t), 2.0)
        tc = project(wall, cx, cy)
        px, py = point_at(wall, tc)
        if math.hypot(px - cx, py - cy) > ON_WALL_EPS:
            return t
        return tc

    def _door_points(self, x: float, y: float, alt: bool) -> list[Point] | None:
        wall = self._door_wall
        if wall is None or self._press is None or self.model.grid is None:
            return None
        if self._dragging:
            t0 = project(wall, *self._press)
            t1 = project(wall, x, y)
        else:  # Klick: eine Tür von einem Feld Länge
            t0, t1 = door_span(wall, project(wall, *self._press), self.model.grid.cell_size)
        t0, t1 = sorted((self._snap_t(wall, t0, alt), self._snap_t(wall, t1, alt)))
        a, b = point_at(wall, t0), point_at(wall, t1)
        # Exakte Wandendpunkte statt gerechneter, damit keine Lücke entsteht
        a = (wall.x1, wall.y1) if t0 == 0.0 else a
        b = (wall.x2, wall.y2) if t1 == 1.0 else b
        if math.hypot(b[0] - a[0], b[1] - a[1]) <= LENGTH_EPS:
            return None
        return [a, b]

    def _door_move(self, x: float, y: float, alt: bool, px: float, button: bool) -> None:
        if not (button and self._dragging):
            hit = self.index.nearest_wall(x, y, SNAP_PX * px, walls_only=True)
            self.renderer.show_snap_mark(hit[1] if hit else None)
            return
        points = self._door_points(x, y, alt)
        self.renderer.show_wall_preview([(*points[0], *points[1])] if points else [])

    def _door_release(self, x: float, y: float, alt: bool) -> None:
        points = self._door_points(x, y, alt)
        self.renderer.show_wall_preview([])
        self._door_wall = None
        if points is None:
            return
        if not self.model.add_door(*points[0], *points[1]):
            self.message = DOOR_REJECTED

    def delete_selected(self) -> bool:
        wall_id = self.renderer.selected_wall
        if wall_id is None:
            return False
        self.model.remove_wall(wall_id)
        self.renderer.select_wall(None)
        return True


def _at(x: float, y: float, point: Point) -> bool:
    return abs(x - point[0]) <= LENGTH_EPS and abs(y - point[1]) <= LENGTH_EPS


def _rectangle(a: Point, b: Point) -> list[tuple[float, float, float, float]]:
    (x1, y1), (x2, y2) = a, b
    return [(x1, y1, x2, y1), (x2, y1, x2, y2), (x2, y2, x1, y2), (x1, y2, x1, y1)]
