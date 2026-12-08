"""Rastern in Fog-Auflösung (F2, E-065, E-072, E-073). Nur ``core`` und numpy.

Ein Maskenpunkt ist sichtbar, wenn seine Mitte echt im Sichtpolygon liegt und mehr als
ON_WALL (0,5 px) von jeder sperrenden Strecke entfernt ist. Das Polygon wird zeilenweise
gefüllt (nur im Umriss der Sichtfläche), die Strecken werden selbst in eine Maske
gezeichnet (``near_wall_mask``, einmal pro Wandstand und Türzustand).
"""

from __future__ import annotations

import math

import numpy as np

from dnd_tool.core.scene import MASK_SCALE

# Punkte so nah an einer sperrenden Strecke gelten als "auf der Wand" (E-072)
ON_WALL = 0.5


def mask_shape(width: int, height: int) -> tuple[int, int]:
    return (math.ceil(height / MASK_SCALE), math.ceil(width / MASK_SCALE))


def polygon_mask(polygon: np.ndarray, width: int, height: int) -> np.ndarray:
    """Maskenpunkte, deren Mitte echt im Polygon liegt (gerade-ungerade-Regel)."""
    rows, cols = mask_shape(width, height)
    mask = np.zeros((rows, cols), dtype=bool)
    if len(polygon) < 3:
        return mask
    s = MASK_SCALE
    x1, y1 = polygon[:, 0], polygon[:, 1]
    x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
    # Jede Kante kreuzt nur ihre eigenen Zeilen: Zeilenmitte yc mit min <= yc < max
    # (gleiche Regel wie (y1 <= yc) != (y2 <= yc), waagerechte Kanten kreuzen nie)
    low, high = np.minimum(y1, y2), np.maximum(y1, y2)
    r_lo = np.maximum(np.ceil(low / s - 0.5), 0).astype(np.int64)
    r_hi = np.minimum(np.ceil(high / s - 0.5) - 1, rows - 1).astype(np.int64)
    counts = np.maximum(r_hi - r_lo + 1, 0)
    total = int(counts.sum())
    if total == 0:
        return mask
    edge = np.repeat(np.arange(len(x1)), counts)
    offset = np.arange(total) - np.repeat(np.cumsum(counts) - counts, counts)
    row = r_lo[edge] + offset
    yc = (row + 0.5) * s
    ex1, ey1, ex2, ey2 = x1[edge], y1[edge], x2[edge], y2[edge]
    xs = ex1 + (yc - ey1) * (ex2 - ex1) / (ey2 - ey1)
    order = np.lexsort((xs, row))
    row, xs = row[order], xs[order]
    # Je Zeile gerade viele Schnittpunkte, paarweise von links: innen liegt dazwischen
    xa, xb, pair_row = xs[0::2], xs[1::2], row[0::2]
    # erste Spalte mit Mitte echt rechts von xa, letzte mit Mitte echt links von xb
    c0 = np.clip(np.floor(xa / s - 0.5).astype(np.int64) + 1, 0, cols)
    c1 = np.clip(np.ceil(xb / s - 0.5).astype(np.int64) - 1, -1, cols - 1)
    good = c1 >= c0
    if not good.any():
        return mask
    # Differenzen und Summe nur im Rahmen der betroffenen Zeilen und Spalten (B7 der
    # Analyse 1, Plan 48d). Außerhalb ist jede Differenz 0, die Summe dort also auch
    pr, a0, a1 = pair_row[good], c0[good], c1[good]
    rr0, rr1 = int(pr.min()), int(pr.max()) + 1
    cc0, cc1 = int(a0.min()), int(a1.max()) + 1
    diff = np.zeros((rr1 - rr0, cc1 - cc0 + 1), dtype=np.int32)
    np.add.at(diff, (pr - rr0, a0 - cc0), 1)
    np.add.at(diff, (pr - rr0, a1 + 1 - cc0), -1)
    mask[rr0:rr1, cc0:cc1] = np.cumsum(diff, axis=1)[:, : cc1 - cc0] > 0
    return mask


def polygon_mask_window(
    polygon: np.ndarray, width: int, height: int, window: tuple[int, int, int, int]
) -> np.ndarray:
    """Wie ``polygon_mask``, aber nur im Fenster (r0, r1, c0, c1) der Maske gerechnet
    (F6, M5 der Prüfung zu Plan 33). Gleich ``polygon_mask(...)[r0:r1, c0:c1]`` (N2)."""
    r0, r1, c0, c1 = window
    mask = np.zeros((r1 - r0, c1 - c0), dtype=bool)
    if len(polygon) < 3 or r1 <= r0 or c1 <= c0:
        return mask
    s = MASK_SCALE
    x1, y1 = polygon[:, 0], polygon[:, 1]
    x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
    low, high = np.minimum(y1, y2), np.maximum(y1, y2)
    # Zeilen wie in polygon_mask, auf das Fenster begrenzt (Zeilenregel je Kante gleich)
    r_lo = np.maximum(np.ceil(low / s - 0.5), r0).astype(np.int64)
    r_hi = np.minimum(np.ceil(high / s - 0.5) - 1, r1 - 1).astype(np.int64)
    counts = np.maximum(r_hi - r_lo + 1, 0)
    total = int(counts.sum())
    if total == 0:
        return mask
    edge = np.repeat(np.arange(len(x1)), counts)
    offset = np.arange(total) - np.repeat(np.cumsum(counts) - counts, counts)
    row = r_lo[edge] + offset
    yc = (row + 0.5) * s
    ex1, ey1, ex2, ey2 = x1[edge], y1[edge], x2[edge], y2[edge]
    xs = ex1 + (yc - ey1) * (ex2 - ex1) / (ey2 - ey1)
    order = np.lexsort((xs, row))
    row, xs = row[order], xs[order]
    xa, xb, pair_row = xs[0::2], xs[1::2], row[0::2]
    # Spalten wie in polygon_mask, dann auf das Fenster geklemmt und verschoben
    first = np.floor(xa / s - 0.5).astype(np.int64) + 1
    last = np.ceil(xb / s - 0.5).astype(np.int64) - 1
    first = np.clip(first, c0, c1)
    last = np.clip(last, c0 - 1, c1 - 1)
    good = last >= first
    diff = np.zeros((r1 - r0, c1 - c0 + 1), dtype=np.int32)
    np.add.at(diff, (pair_row[good] - r0, first[good] - c0), 1)
    np.add.at(diff, (pair_row[good] - r0, last[good] - c0 + 1), -1)
    return np.cumsum(diff, axis=1)[:, : c1 - c0] > 0


def near_wall_mask(a: np.ndarray, b: np.ndarray, width: int, height: int) -> np.ndarray:
    """Maskenpunkte, deren Mitte höchstens ON_WALL von einer der Strecken entfernt ist."""
    rows, cols = mask_shape(width, height)
    mask = np.zeros((rows, cols), dtype=bool)
    s = MASK_SCALE
    for (ax, ay), (bx, by) in zip(a, b, strict=True):
        c0 = max(0, math.floor((min(ax, bx) - ON_WALL) / s - 0.5))
        c1 = min(cols - 1, math.ceil((max(ax, bx) + ON_WALL) / s - 0.5))
        r0 = max(0, math.floor((min(ay, by) - ON_WALL) / s - 0.5))
        r1 = min(rows - 1, math.ceil((max(ay, by) + ON_WALL) / s - 0.5))
        if c0 > c1 or r0 > r1:
            continue
        cx = (np.arange(c0, c1 + 1) + 0.5) * s
        cy = (np.arange(r0, r1 + 1) + 0.5) * s
        dx, dy = bx - ax, by - ay
        length2 = dx * dx + dy * dy
        px = cx[None, :] - ax
        py = cy[:, None] - ay
        if length2 > 0:
            t = np.clip((px * dx + py * dy) / length2, 0.0, 1.0)
        else:
            t = np.zeros((len(cy), len(cx)))
        dist = np.hypot(px - t * dx, py - t * dy)
        mask[r0 : r1 + 1, c0 : c1 + 1] |= dist <= ON_WALL
    return mask
