"""Fußabdruck, Teile, Standort und Ursprung (E-071 bis E-073). Nur ``core`` und numpy.

Eine Funktion (``locate``) für Spielerfiguren, die Token-Regel und die Testreferenz:
- Fußabdruck: Quadrat mit der Seite des Durchmessers um die Mitte, halboffen, gezählt
  nach Mitten der Maskenpunkte, nur Punkte in der Karte.
- Punkte höchstens ON_WALL von einer sperrenden Strecke gehören zu keinem Teil.
- Teile: Vierer-Nachbarschaft. Schneidet oder berührt (ON_WALL) die Verbindung zweier
  Mitten eine sperrende Strecke, trennt sie.
- Standort: Liegt die Mitte höchstens ON_WALL vor einer Wand, der größte Teil; sind die
  zwei größten höchstens 2 Punkte oder 5 % des größeren auseinander: halbiert. Sonst der
  Teil des nächsten Punkts, den die Mitte ohne Schneiden oder Berühren erreicht.
- Ursprung: Punkt im Standort mit mindestens ORIGIN_CLEARANCE Abstand zu jeder
  sperrenden Strecke, der Mitte am nächsten. Gleichstand: kleineres y, dann kleineres x.
- Der Kartenrand ist hier keine Wand (E-072, N1): Aufrufer übergeben ihn nicht.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

import numpy as np

from dnd_tool.core.scene import MASK_SCALE
from dnd_tool.vision.raster import ON_WALL, mask_shape

ORIGIN_CLEARANCE = 2.0  # Kartenpixel (E-071)
HALF_POINTS = 2
HALF_SHARE = 0.05

# Status mit Vorrang in dieser Reihenfolge (E-073, N3)
HIDDEN = "versteckt"
OUTSIDE = "Mitte außerhalb der Karte"
HALVED = "halbiert"
NO_ORIGIN = "kein Ursprung"
SEES = "sieht"


@dataclass(frozen=True)
class Placement:
    status: str
    part: np.ndarray | None = None  # (K, 2) Zeile, Spalte der Maskenpunkte des Standorts
    origin: tuple[float, float] | None = None  # Kartenkoordinaten


def _segment_distances(p: np.ndarray, q: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Kleinster Abstand jeder Strecke p-q (E, 2) zu jeder Strecke a-b (S, 2), als (E, S).
    Null, wenn sie sich schneiden."""
    if len(p) == 0 or len(a) == 0:
        return np.full((len(p), len(a)), np.inf)

    def point_seg(pt, s0, s1):  # Felder (E, 1, 2) und (1, S, 2), Ergebnis (E, S)
        d = s1 - s0
        length2 = np.sum(d * d, axis=-1)
        t = np.sum((pt - s0) * d, axis=-1) / np.maximum(length2, 1e-300)
        t = np.clip(np.where(length2 > 0, t, 0.0), 0.0, 1.0)
        foot = s0 + t[..., None] * d
        diff = pt - foot
        return np.hypot(diff[..., 0], diff[..., 1])

    P, Q = p[:, None, :], q[:, None, :]
    A, B = a[None, :, :], b[None, :, :]
    d1 = np.minimum(point_seg(P, A, B), point_seg(Q, A, B))
    d2 = np.minimum(point_seg(A, P, Q), point_seg(B, P, Q))
    dist = np.minimum(d1, d2)

    def cross(o, u, v):
        return (u[..., 0] - o[..., 0]) * (v[..., 1] - o[..., 1]) - (u[..., 1] - o[..., 1]) * (
            v[..., 0] - o[..., 0]
        )

    c1, c2 = cross(P, Q, A), cross(P, Q, B)
    c3, c4 = cross(A, B, P), cross(A, B, Q)
    proper = (c1 * c2 < 0) & (c3 * c4 < 0)
    return np.where(proper, 0.0, dist)


def _cuts(p: np.ndarray, q: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Schneidet oder berührt (ON_WALL) die Verbindung p-q eine der Strecken? (E,)"""
    if len(a) == 0:
        return np.zeros(len(p), dtype=bool)
    return (_segment_distances(p, q, a, b) <= ON_WALL).any(axis=1)


def _point_distances(points: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Abstand jedes Punkts (P, 2) zur nächsten Strecke."""
    if len(a) == 0:
        return np.full(len(points), np.inf)
    d = b - a
    length2 = np.einsum("ij,ij->i", d, d)
    rel = points[:, None, :] - a[None, :, :]
    t = np.einsum("psk,sk->ps", rel, d) / np.maximum(length2, 1e-300)[None, :]
    t = np.clip(np.where(length2[None, :] > 0, t, 0.0), 0.0, 1.0)
    foot = a[None, :, :] + t[:, :, None] * d[None, :, :]
    return np.hypot(*(points[:, None, :] - foot).transpose(2, 0, 1)).min(axis=1)


def _nearby(a: np.ndarray, b: np.ndarray, box: tuple[float, float, float, float]):
    """Nur Strecken, deren Umriss den Kasten (mit Rand) berührt."""
    x0, y0, x1, y1 = box
    margin = ORIGIN_CLEARANCE + 1.0
    keep = (
        (np.maximum(a[:, 0], b[:, 0]) >= x0 - margin)
        & (np.minimum(a[:, 0], b[:, 0]) <= x1 + margin)
        & (np.maximum(a[:, 1], b[:, 1]) >= y0 - margin)
        & (np.minimum(a[:, 1], b[:, 1]) <= y1 + margin)
    )
    return a[keep], b[keep]


def _order(points: np.ndarray, cx: float, cy: float) -> np.ndarray:
    """Reihenfolge: kleiner Abstand zur Mitte, dann kleineres y, dann kleineres x (N2)."""
    dist = np.hypot(points[:, 0] - cx, points[:, 1] - cy)
    return np.lexsort((points[:, 0], points[:, 1], dist))


def locate(
    cx: float,
    cy: float,
    diameter: float,
    visible: bool,
    a: np.ndarray,
    b: np.ndarray,
    near: np.ndarray,
    width: int,
    height: int,
) -> Placement:
    """Standort und Ursprung einer Figur oder eines Tokens.

    ``a``, ``b``: sperrende Strecken im aktuellen Türzustand, ohne Kartenrand.
    ``near``: Maske der Punkte höchstens ON_WALL vor einer sperrenden Strecke.
    """
    if not visible:
        return Placement(HIDDEN)
    if not (0 <= cx < width and 0 <= cy < height):
        return Placement(OUTSIDE)
    s = MASK_SCALE
    rows, cols = mask_shape(width, height)
    half = diameter / 2
    c0 = max(0, math.ceil((cx - half) / s - 0.5))
    c1 = min(cols, math.ceil((cx + half) / s - 0.5))
    r0 = max(0, math.ceil((cy - half) / s - 0.5))
    r1 = min(rows, math.ceil((cy + half) / s - 0.5))
    a, b = _nearby(a, b, (cx - half, cy - half, cx + half, cy + half))

    grid_r, grid_c = np.mgrid[r0:r1, c0:c1]
    free = ~near[r0:r1, c0:c1]
    # Punkte im Kartenbereich: Mitte kleiner als Breite und Höhe
    centers_x = (grid_c + 0.5) * s
    centers_y = (grid_r + 0.5) * s
    free &= (centers_x < width) & (centers_y < height)
    labels = np.full(free.shape, -1, dtype=int)
    if free.any():
        _label_parts(free, centers_x, centers_y, a, b, labels)
    sizes = np.bincount(labels[labels >= 0]) if (labels >= 0).any() else np.zeros(0, dtype=int)

    on_wall = len(a) > 0 and _point_distances(np.array([[cx, cy]]), a, b)[0] <= ON_WALL
    if on_wall:
        if len(sizes) == 0:
            return Placement(NO_ORIGIN)
        order = np.argsort(-sizes, kind="stable")
        if len(sizes) >= 2:
            big, second = sizes[order[0]], sizes[order[1]]
            if big - second <= max(HALF_POINTS, HALF_SHARE * big):
                return Placement(HALVED)
        part_label = int(order[0])
    else:
        idx = np.argwhere(labels >= 0)
        if len(idx) == 0:
            return Placement(NO_ORIGIN)
        pts = np.stack([centers_x[idx[:, 0], idx[:, 1]], centers_y[idx[:, 0], idx[:, 1]]], axis=1)
        order = _order(pts, cx, cy)
        part_label = None
        center = np.array([[cx, cy]])
        # Blockweise prüfen: meist ist schon der nächste Punkt erreichbar
        for start in range(0, len(order), 64):
            chunk = order[start : start + 64]
            blocked = _cuts(np.repeat(center, len(chunk), axis=0), pts[chunk], a, b)
            free_hits = chunk[~blocked]
            if len(free_hits):
                first = idx[free_hits[0]]
                part_label = int(labels[first[0], first[1]])
                break
        if part_label is None:
            return Placement(NO_ORIGIN)

    in_part = np.argwhere(labels == part_label)
    part_pts = np.stack(
        [centers_x[in_part[:, 0], in_part[:, 1]], centers_y[in_part[:, 0], in_part[:, 1]]], axis=1
    )
    clear = _point_distances(part_pts, a, b) >= ORIGIN_CLEARANCE
    part = np.stack([in_part[:, 0] + r0, in_part[:, 1] + c0], axis=1)
    if not clear.any():
        return Placement(NO_ORIGIN, part=part)
    candidates = part_pts[clear]
    best = candidates[_order(candidates, cx, cy)[0]]
    return Placement(SEES, part=part, origin=(float(best[0]), float(best[1])))


def _label_parts(free, centers_x, centers_y, a, b, labels) -> None:
    """Teile über Vierer-Nachbarschaft, getrennt durch Schneiden oder Berühren."""
    h, w = free.shape
    right = free[:, :-1] & free[:, 1:]
    down = free[:-1, :] & free[1:, :]
    link_right = np.zeros_like(right)
    link_down = np.zeros_like(down)
    if right.any():
        r, c = np.nonzero(right)
        p = np.stack([centers_x[r, c], centers_y[r, c]], axis=1)
        q = np.stack([centers_x[r, c + 1], centers_y[r, c + 1]], axis=1)
        link_right[r, c] = ~_cuts(p, q, a, b)
    if down.any():
        r, c = np.nonzero(down)
        p = np.stack([centers_x[r, c], centers_y[r, c]], axis=1)
        q = np.stack([centers_x[r + 1, c], centers_y[r + 1, c]], axis=1)
        link_down[r, c] = ~_cuts(p, q, a, b)
    current = 0
    for r0, c0 in zip(*np.nonzero(free), strict=True):
        if labels[r0, c0] >= 0:
            continue
        labels[r0, c0] = current
        queue = deque([(r0, c0)])
        while queue:
            r, c = queue.popleft()
            for nr, nc, linked in (
                (r, c + 1, c + 1 < w and link_right[r, c]),
                (r, c - 1, c > 0 and link_right[r, c - 1]),
                (r + 1, c, r + 1 < h and link_down[r, c]),
                (r - 1, c, r > 0 and link_down[r - 1, c]),
            ):
                if linked and labels[nr, nc] < 0:
                    labels[nr, nc] = current
                    queue.append((nr, nc))
        current += 1


def field_points(
    cx: float, cy: float, diameter: float, near: np.ndarray, width: int, height: int
) -> tuple[np.ndarray, np.ndarray]:
    """Punkte des Felds eines Tokens (E-078): Quadrat in Token-Größe um die Mitte,
    halboffen, nach Punktmitten, nur in der Karte und nicht auf einer Wand."""
    s = MASK_SCALE
    rows, cols = mask_shape(width, height)
    half = diameter / 2
    c0 = max(0, math.ceil((cx - half) / s - 0.5))
    c1 = min(cols, math.ceil((cx + half) / s - 0.5))
    r0 = max(0, math.ceil((cy - half) / s - 0.5))
    r1 = min(rows, math.ceil((cy + half) / s - 0.5))
    if c0 >= c1 or r0 >= r1:
        return np.zeros(0, dtype=int), np.zeros(0, dtype=int)
    grid_r, grid_c = np.mgrid[r0:r1, c0:c1]
    keep = ~near[r0:r1, c0:c1]
    keep &= ((grid_c + 0.5) * s < width) & ((grid_r + 0.5) * s < height)
    return grid_r[keep], grid_c[keep]


# Halbe-Felder-Regel (E-078): mindestens so viel des Felds muss sichtbar sein
VISIBLE_SHARE = 0.5


def token_visible(points: tuple[np.ndarray, np.ndarray], vision: np.ndarray) -> bool:
    """Token-Regel (E-078, ersetzt die Standort-Regel aus E-071 und E-072): sichtbar, wenn
    mindestens die Hälfte der Punkte seines Felds in der aktuellen Sicht liegt. Ein Feld
    ohne Punkte ist nicht sichtbar."""
    rows, cols = points
    if len(rows) == 0:
        return False
    return int(vision[rows, cols].sum()) >= VISIBLE_SHARE * len(rows)
