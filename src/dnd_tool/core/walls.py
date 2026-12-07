"""Wände und Türen (W1, W2) als Strecken in Kartenpixeln. Ohne Qt.

Wände sperren nur die Sicht, keine Bewegung. Eine Tür ist eine Strecke der Art
``door`` mit Zustand ``open``.

Bereinigung (E-065, Prüfbefund H4), als reine Funktion ``normalize_walls``:
- Strecken der Länge null fallen weg.
- Überlappen sich Wände auf derselben Linie, werden sie zusammengeführt.
  Berühren sie sich nur in einem Punkt, bleiben sie getrennt (Stoß oder Ecke).
- Eine Wand über einer Tür wird an der Tür geteilt, die Tür bleibt.
- Eine Tür, die eine andere Tür überlappt, wird abgelehnt (die spätere fällt weg).
- Wände, die nichts davon betrifft, bleiben unverändert (gleiche ID, gleiche Punkte).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace

import numpy as np

WALL = "wall"
DOOR = "door"
WALL_KINDS = (WALL, DOOR)

# Kürzer als das gilt eine Strecke als Länge null, so weit auseinander liegende
# parallele Linien gelten als verschieden (Kartenpixel)
LENGTH_EPS = 1e-6
LINE_EPS = 1e-6
# Gleiche Richtung, wenn sich die Einheitsvektoren um weniger unterscheiden
DIRECTION_EPS = 1e-9


@dataclass(frozen=True)
class Wall:
    id: str
    x1: float
    y1: float
    x2: float
    y2: float
    kind: str = WALL
    open: bool = False  # nur für Türen, Wände sind nie offen

    @property
    def is_door(self) -> bool:
        return self.kind == DOOR

    @property
    def blocks_sight(self) -> bool:
        """Sperrt die Sicht: jede Wand und jede geschlossene Tür."""
        return not (self.is_door and self.open)

    @property
    def length(self) -> float:
        return math.hypot(self.x2 - self.x1, self.y2 - self.y1)


def check_wall(wall: Wall) -> None:
    """Strukturprüfung: endliche Zahlen, bekannte Art, ID vorhanden. Wirft ValueError."""
    if not isinstance(wall.id, str) or not wall.id:
        raise ValueError("Wand ohne ID.")
    for value in (wall.x1, wall.y1, wall.x2, wall.y2):
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError(f"Wand {wall.id}: Koordinate ist keine endliche Zahl.")
    if wall.kind not in WALL_KINDS:
        raise ValueError(f"Wand {wall.id}: unbekannte Art {wall.kind!r}.")
    if not isinstance(wall.open, bool):
        raise ValueError(f"Wand {wall.id}: Zustand ist kein Wahrheitswert.")
    if wall.kind == WALL and wall.open:
        raise ValueError(f"Wand {wall.id}: nur Türen können offen sein.")


# --- Bereinigung ---


@dataclass(frozen=True)
class _Line:
    """Trägerlinie: Einheitsrichtung (ux, uy) mit ux > 0 oder ux == 0 und uy > 0."""

    ux: float
    uy: float
    offset: float  # Abstand der Linie vom Ursprung, senkrecht zur Richtung


def _line_of(wall: Wall) -> _Line:
    dx, dy = wall.x2 - wall.x1, wall.y2 - wall.y1
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    if ux < 0 or (ux == 0 and uy < 0):
        ux, uy = -ux, -uy
    return _Line(ux, uy, -uy * wall.x1 + ux * wall.y1)


def _same_line(a: _Line, b: _Line) -> bool:
    return (
        abs(a.ux - b.ux) <= DIRECTION_EPS
        and abs(a.uy - b.uy) <= DIRECTION_EPS
        and abs(a.offset - b.offset) <= LINE_EPS
    )


@dataclass
class _Piece:
    """Strecke auf einer Trägerlinie als Intervall [t0, t1] mit den Originalpunkten."""

    index: int  # Position in der Eingabe (für die Reihenfolge)
    wall: Wall
    t0: float
    p0: tuple[float, float]
    t1: float
    p1: tuple[float, float]


def _piece(index: int, wall: Wall, line: _Line) -> _Piece:
    a, b = (wall.x1, wall.y1), (wall.x2, wall.y2)
    ta = line.ux * a[0] + line.uy * a[1]
    tb = line.ux * b[0] + line.uy * b[1]
    if ta <= tb:
        return _Piece(index, wall, ta, a, tb, b)
    return _Piece(index, wall, tb, b, ta, a)


def _overlap(a: _Piece, b: _Piece) -> bool:
    """Überlappung mit echter Länge (bloße Berührung in einem Punkt zählt nicht)."""
    return min(a.t1, b.t1) - max(a.t0, b.t0) > LENGTH_EPS


def normalize_walls(
    walls: Iterable[Wall], new_id: Callable[[], str]
) -> tuple[list[Wall], list[str]]:
    """Bereinigte Wandliste und Meldungen (deutsch) zu jeder Änderung.

    ``new_id`` liefert IDs für Stücke, die beim Teilen an einer Tür entstehen.
    Die Reihenfolge der Eingabe bleibt erhalten, neue Stücke folgen ihrer Wand.
    """
    problems: list[str] = []
    kept: list[tuple[int, Wall]] = []
    for index, wall in enumerate(walls):
        check_wall(wall)
        if wall.length <= LENGTH_EPS:
            problems.append(f"Wand {wall.id} hat die Länge null und wurde entfernt.")
            continue
        kept.append((index, wall))

    # Nach Trägerlinien gruppieren. Fächer nach ganzzahligem Abstand, Nachbarfächer
    # mitprüfen, damit 1500 Wände nicht paarweise verglichen werden
    groups: list[tuple[_Line, list[_Piece]]] = []
    bins: dict[int, list[int]] = {}
    for index, wall in kept:
        line = _line_of(wall)
        key = math.floor(line.offset)
        found = next(
            (
                g
                for k in (key - 1, key, key + 1)
                for g in bins.get(k, ())
                if _same_line(groups[g][0], line)
            ),
            None,
        )
        if found is None:
            bins.setdefault(key, []).append(len(groups))
            groups.append((line, [_piece(index, wall, line)]))
        else:
            groups[found][1].append(_piece(index, wall, groups[found][0]))

    result: list[tuple[int, float, Wall]] = []
    for line, pieces in groups:
        result.extend(_normalize_line(line, pieces, new_id, problems))
    result.sort(key=lambda entry: (entry[0], entry[1]))
    return [wall for _, _, wall in result], problems


def _normalize_line(
    line: _Line,
    pieces: list[_Piece],
    new_id: Callable[[], str],
    problems: list[str],
) -> list[tuple[int, float, Wall]]:
    doors: list[_Piece] = []
    for piece in sorted((p for p in pieces if p.wall.is_door), key=lambda p: p.index):
        clash = next((d for d in doors if _overlap(d, piece)), None)
        if clash is not None:
            problems.append(
                f"Tür {piece.wall.id} liegt auf Tür {clash.wall.id} und wurde entfernt."
            )
            continue
        doors.append(piece)

    # Wände zusammenführen: überlappende Intervalle zu einem verbinden
    merged: list[list[_Piece]] = []
    reach = -math.inf  # Ende des aktuellen Verbunds
    for piece in sorted((p for p in pieces if not p.wall.is_door), key=lambda p: p.t0):
        if merged and reach - piece.t0 > LENGTH_EPS:
            merged[-1].append(piece)
            reach = max(reach, piece.t1)
        else:
            merged.append([piece])
            reach = piece.t1

    out: list[tuple[int, float, Wall]] = [(d.index, d.t0, d.wall) for d in doors]
    for cluster in merged:
        first = min(cluster, key=lambda p: p.index)
        if len(cluster) > 1:
            ids = ", ".join(p.wall.id for p in sorted(cluster, key=lambda p: p.index))
            problems.append(f"Wände {ids} überlappen sich und wurden zusammengeführt.")
        low = min(cluster, key=lambda p: p.t0)
        high = max(cluster, key=lambda p: p.t1)
        spans = [(low.t0, low.p0, high.t1, high.p1)]
        cut_by: list[str] = []
        for door in sorted(doors, key=lambda d: d.t0):
            next_spans = []
            for t0, p0, t1, p1 in spans:
                if min(t1, door.t1) - max(t0, door.t0) <= LENGTH_EPS:
                    next_spans.append((t0, p0, t1, p1))
                    continue
                cut_by.append(door.wall.id)
                if door.t0 - t0 > LENGTH_EPS:
                    next_spans.append((t0, p0, door.t0, door.p0))
                if t1 - door.t1 > LENGTH_EPS:
                    next_spans.append((door.t1, door.p1, t1, p1))
            spans = next_spans
        if cut_by:
            what = "dort geteilt" if spans else "entfernt"
            problems.append(
                f"Wand {first.wall.id} lag über Tür {', '.join(dict.fromkeys(cut_by))} "
                f"und wurde {what}."
            )
        if len(cluster) == 1 and not cut_by:
            out.append((first.index, first.t0, first.wall))  # unverändert
            continue
        for number, (t0, p0, _t1, p1) in enumerate(spans):
            wall_id = first.wall.id if number == 0 else new_id()
            piece = replace(first.wall, id=wall_id, x1=p0[0], y1=p0[1], x2=p1[0], y2=p1[1])
            out.append((first.index, t0, piece))
    return out


# --- Editor: Einrasten, Treffer, Teilen (W1b, E-068) ---

# So nah an einer Strecke gilt ein Punkt als "auf der Wand" (Teilen beim T-Stoß)
ON_WALL_EPS = 1e-6
# Spalten bis zu dieser Breite schließt die Sicht rechnerisch (E-071, Kartenpixel).
# Ein Endpunkt so nah an einer anderen Wand gilt deshalb auch nicht als offenes Ende.
GAP_CLOSE = 1.0

SNAP_ENDPOINT = "endpoint"
SNAP_WALL = "wall"
SNAP_FREE = "free"


class WallIndex:
    """Wände als numpy-Felder für schnelle Abfragen bei jeder Mausbewegung.

    Einmal pro Wandstand bauen (``Scene.walls_version``), dann nur lesen.
    """

    def __init__(self, walls: Iterable[Wall]) -> None:
        self.walls = list(walls)
        count = len(self.walls)
        self.ids = [w.id for w in self.walls]
        self.a = np.array([(w.x1, w.y1) for w in self.walls], dtype=float).reshape(count, 2)
        self.b = np.array([(w.x2, w.y2) for w in self.walls], dtype=float).reshape(count, 2)
        self.is_door = np.array([w.is_door for w in self.walls], dtype=bool)

    def _distances(self, x: float, y: float) -> tuple[np.ndarray, np.ndarray]:
        """Abstand jedes Wandstücks zum Punkt und der nächste Punkt darauf."""
        p = np.array([x, y])
        d = self.b - self.a
        length2 = np.einsum("ij,ij->i", d, d)
        along = np.einsum("ij,ij->i", p - self.a, d)
        t = np.clip(np.where(length2 > 0, along / np.maximum(length2, 1e-300), 0.0), 0.0, 1.0)
        nearest = self.a + d * t[:, None]
        return np.hypot(*(nearest - p).T), nearest

    def nearest_endpoint(
        self,
        x: float,
        y: float,
        radius: float,
        exclude: tuple[float, float] | None = None,
    ) -> tuple[float, float] | None:
        """Nächster Endpunkt innerhalb ``radius``, ohne den Punkt ``exclude``."""
        if not self.walls:
            return None
        points = np.concatenate([self.a, self.b])
        if exclude is not None:
            keep = ~np.all(np.isclose(points, exclude, rtol=0, atol=LENGTH_EPS), axis=1)
            points = points[keep]
            if len(points) == 0:
                return None
        dist = np.hypot(points[:, 0] - x, points[:, 1] - y)
        best = int(np.argmin(dist))
        if dist[best] > radius:
            return None
        return (float(points[best, 0]), float(points[best, 1]))

    def nearest_wall(
        self,
        x: float,
        y: float,
        radius: float,
        exclude_ids: Iterable[str] = (),
        walls_only: bool = False,
        doors_only: bool = False,
    ) -> tuple[str, tuple[float, float]] | None:
        """Nächstes Wandstück innerhalb ``radius`` und der nächste Punkt darauf."""
        if not self.walls:
            return None
        dist, nearest = self._distances(x, y)
        skip = set(exclude_ids)
        mask = np.array([i not in skip for i in self.ids], dtype=bool)
        if walls_only:
            mask &= ~self.is_door
        if doors_only:
            mask &= self.is_door
        dist = np.where(mask, dist, np.inf)
        best = int(np.argmin(dist))
        if dist[best] > radius:
            return None
        return self.ids[best], (float(nearest[best, 0]), float(nearest[best, 1]))

    def axis_crossing(
        self, x: float, y: float, horizontal: bool, radius: float
    ) -> tuple[float, float] | None:
        """Schnittpunkt der waagerechten (oder senkrechten) Linie durch (x, y) mit einer
        Wand, höchstens ``radius`` von (x, y) entfernt (Strg-Sperre, E-071).

        Die gesperrte Koordinate bleibt exakt. Türen zählen nicht: Sie werden nicht geteilt.
        Wände parallel zur Linie haben keinen einzelnen Schnittpunkt und zählen nicht.
        """
        if not self.walls:
            return None
        fixed = 1 if horizontal else 0  # gesperrte Koordinate
        free = 1 - fixed
        a, b = self.a, self.b
        da = b[:, fixed] - a[:, fixed]
        value = y if horizontal else x
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (value - a[:, fixed]) / da
        cross = a[:, free] + t * (b[:, free] - a[:, free])
        target = x if horizontal else y
        ok = (da != 0) & (t >= 0) & (t <= 1) & ~self.is_door
        dist = np.where(ok, np.abs(cross - target), np.inf)
        best = int(np.argmin(dist))
        if not math.isfinite(dist[best]) or dist[best] > radius:
            return None
        hit = float(cross[best])
        return (hit, y) if horizontal else (x, hit)

    def snap(
        self,
        x: float,
        y: float,
        radius: float,
        exclude_point: tuple[float, float] | None = None,
        exclude_ids: Iterable[str] = (),
    ) -> tuple[float, float, str]:
        """Einrasten ohne Gitter (E-068): bestehender Endpunkt vor Wand vor freiem Punkt.

        Auf Türen wird nicht eingerastet, nur auf ihren Endpunkten: Türen werden
        nicht geteilt.
        """
        endpoint = self.nearest_endpoint(x, y, radius, exclude_point)
        if endpoint is not None:
            return (*endpoint, SNAP_ENDPOINT)
        hit = self.nearest_wall(x, y, radius, exclude_ids, walls_only=True)
        if hit is not None:
            return (*hit[1], SNAP_WALL)
        return (x, y, SNAP_FREE)


# --- Kartenrand beim Zeichnen (W1 Nachtrag, E-144) ---


def inside_map(x: float, y: float, width: float, height: float) -> bool:
    """Liegt der Punkt auf der Karte (Rand eingeschlossen)?"""
    return 0.0 <= x <= width and 0.0 <= y <= height


def clamp_to_map(x: float, y: float, width: float, height: float) -> tuple[float, float]:
    """Punkt in die Karte geklemmt, jede Koordinate für sich."""
    return (min(max(x, 0.0), float(width)), min(max(y, 0.0), float(height)))


def cut_at_border(
    start: tuple[float, float], end: tuple[float, float], width: float, height: float
) -> tuple[float, float]:
    """Ende der Strecke ``start`` → ``end``, am Kartenrand abgeschnitten, wenn ``end``
    außerhalb liegt. Die Richtung bleibt, die Randkoordinate wird exakt gesetzt. Liegt
    ``start`` selbst außerhalb, wird ``end`` nur geklemmt."""
    ex, ey = end
    if inside_map(ex, ey, width, height):
        return end
    sx, sy = start
    if not inside_map(sx, sy, width, height):
        return clamp_to_map(ex, ey, width, height)
    dx, dy = ex - sx, ey - sy
    t, cut = 1.0, None
    for delta, origin, bound, axis in (
        (dx, sx, 0.0, 0),
        (dx, sx, float(width), 0),
        (dy, sy, 0.0, 1),
        (dy, sy, float(height), 1),
    ):
        # nur der Rand, auf den die Strecke zuläuft
        if (bound == 0.0 and delta >= 0) or (bound != 0.0 and delta <= 0):
            continue
        s = (bound - origin) / delta
        if 0.0 <= s < t:
            t, cut = s, (axis, bound)
    x, y = sx + t * dx, sy + t * dy
    if cut is not None:  # Randkoordinate exakt, die andere in die Karte geklemmt
        x, y = (cut[1], y) if cut[0] == 0 else (x, cut[1])
    return clamp_to_map(x, y, width, height)


def snap_to_border(
    x: float, y: float, width: float, height: float, radius: float
) -> tuple[float, float]:
    """Koordinaten in Fangweite des Kartenrands auf den Rand (jede für sich, an den Ecken
    beide)."""
    if abs(x) <= radius:
        x = 0.0
    elif abs(x - width) <= radius:
        x = float(width)
    if abs(y) <= radius:
        y = 0.0
    elif abs(y - height) <= radius:
        y = float(height)
    return (x, y)


def project(wall: Wall, x: float, y: float) -> float:
    """Lage des Lotfußpunkts auf der Strecke: 0 am Anfang, 1 am Ende (begrenzt)."""
    dx, dy = wall.x2 - wall.x1, wall.y2 - wall.y1
    length2 = dx * dx + dy * dy
    if length2 <= 0:
        return 0.0
    return min(1.0, max(0.0, ((x - wall.x1) * dx + (y - wall.y1) * dy) / length2))


def point_at(wall: Wall, t: float) -> tuple[float, float]:
    return (wall.x1 + t * (wall.x2 - wall.x1), wall.y1 + t * (wall.y2 - wall.y1))


def door_span(wall: Wall, t_center: float, length: float) -> tuple[float, float]:
    """Tür von ``length`` Kartenpixeln mittig bei ``t_center``, auf die Wand begrenzt.
    Ist die Wand kürzer, wird die ganze Wand zur Tür (W2)."""
    if wall.length <= length:
        return (0.0, 1.0)
    half = length / 2 / wall.length
    t0 = min(max(t_center - half, 0.0), 1.0 - 2 * half)
    return (t0, t0 + 2 * half)


def _interior_contains(wall: Wall, x: float, y: float) -> bool:
    """Liegt der Punkt im Inneren der Strecke (nicht an einem Endpunkt)?"""
    dx, dy = wall.x2 - wall.x1, wall.y2 - wall.y1
    length2 = dx * dx + dy * dy
    if length2 <= LENGTH_EPS * LENGTH_EPS:
        return False
    t = ((x - wall.x1) * dx + (y - wall.y1) * dy) / length2
    nx, ny = wall.x1 + t * dx, wall.y1 + t * dy
    if math.hypot(x - nx, y - ny) > ON_WALL_EPS:
        return False
    return (
        math.hypot(x - wall.x1, y - wall.y1) > LENGTH_EPS
        and math.hypot(x - wall.x2, y - wall.y2) > LENGTH_EPS
        and 0.0 < t < 1.0
    )


def split_at_points(
    walls: Iterable[Wall], points: Iterable[tuple[float, float]], new_id: Callable[[], str]
) -> list[Wall]:
    """Teilt jede Wand (keine Tür), in deren Innerem einer der Punkte liegt.

    So teilen ein T-Stoß und ein Endpunkt auf einer Wand einen gemeinsamen Punkt
    (keine Lichtlecks). Die Reihenfolge bleibt erhalten, Teile folgen ihrer Wand.
    """
    result = list(walls)
    for x, y in points:
        next_result: list[Wall] = []
        for wall in result:
            if wall.is_door or not _interior_contains(wall, x, y):
                next_result.append(wall)
                continue
            next_result.append(replace(wall, x2=x, y2=y))
            next_result.append(replace(wall, id=new_id(), x1=x, y1=y))
        result = next_result
    return result


def open_ends(
    walls: Iterable[Wall], width: float | None = None, height: float | None = None
) -> list[tuple[float, float]]:
    """Endpunkte, an denen keine andere Wand oder Tür ansetzt (E-071).

    Verbunden ist ein Endpunkt, den eine zweite Strecke teilt, oder der höchstens
    GAP_CLOSE von einer anderen Strecke entfernt liegt (T-Stoß, winziger Spalt, den
    die Sicht ohnehin schließt). Mit Kartengröße zählt auch der Kartenrand (E-073).
    """
    walls = list(walls)
    if not walls:
        return []
    # Schlüssel je Endpunkt auf dem Raster LENGTH_EPS, mit numpy statt round() je Punkt
    # (B21 der Analyse 1, Plan 47c). np.round rundet wie round() halb auf gerade,
    # np.unique legt -0.0 und 0.0 zusammen wie die Ganzzahl von round(). Reihenfolge je
    # Wand erst (x1, y1), dann (x2, y2)
    ends = np.array([(w.x1, w.y1, w.x2, w.y2) for w in walls], dtype=float).reshape(-1, 2)
    keys = np.round(ends / LENGTH_EPS)
    _, inverse, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    shared = counts[inverse.ravel()] > 1
    index = WallIndex(walls)
    result: list[tuple[float, float]] = []
    for k in np.flatnonzero(~shared):
        w = walls[k // 2]
        point = (w.x1, w.y1) if k % 2 == 0 else (w.x2, w.y2)
        if width is not None and height is not None:
            x, y = point
            if min(x, y, width - x, height - y) <= GAP_CLOSE:
                continue  # am Kartenrand: die Sicht schließt den Spalt
        dist, _ = index._distances(*point)
        dist[k // 2] = np.inf  # die eigene Wand zählt nicht
        if float(dist.min()) > GAP_CLOSE:
            result.append(point)
    return result


def move_point(
    walls: Iterable[Wall], old: tuple[float, float], new: tuple[float, float]
) -> list[Wall]:
    """Verschiebt jeden Endpunkt, der auf ``old`` liegt, nach ``new`` (alle
    angeschlossenen Wände gehen mit, B3)."""
    ox, oy = old

    def same(x: float, y: float) -> bool:
        return abs(x - ox) <= LENGTH_EPS and abs(y - oy) <= LENGTH_EPS

    result = []
    for wall in walls:
        if same(wall.x1, wall.y1):
            wall = replace(wall, x1=new[0], y1=new[1])
        if same(wall.x2, wall.y2):
            wall = replace(wall, x2=new[0], y2=new[1])
        result.append(wall)
    return result
