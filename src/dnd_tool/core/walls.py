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
