"""Vorbereitung der Wände für die Sicht (F2, E-071 bis E-073). Nur ``core`` und numpy.

Einmal pro Form der Wände (nicht pro Türzustand):
- alle Wände und Türen als Strecken, dazu der Kartenrand,
- Verbindungsstücke: von jedem Endpunkt zu jeder Strecke (und zum Kartenrand), die
  höchstens GAP_CLOSE entfernt ist und den Endpunkt nicht teilt. Ein Verbindungsstück
  sperrt, wenn mindestens eine seiner beiden Strecken sperrt (E-073),
- Strahlziele: alle Endpunkte und alle Schnittpunkte von Strecken.

Der Türzustand wählt beim Rechnen nur aus, welche Strecken sperren (``blocking``).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from dnd_tool.core.walls import GAP_CLOSE, LENGTH_EPS, Wall

# Kennung "keine Tür": Diese Seite sperrt immer (Wand oder Kartenrand)
ALWAYS = -1
# Toleranz für Treffer und Vorzeichen (E-073), Kartenpixel
EPS = 1e-9


@dataclass(frozen=True)
class Prepared:
    """Ergebnis der Vorbereitung. Alle Felder schreibgeschützt (numpy ``writeable=False``)."""

    a: np.ndarray  # (S, 2) Startpunkte
    b: np.ndarray  # (S, 2) Endpunkte
    door1: np.ndarray  # (S,) Index der Tür in ``door_ids`` oder ALWAYS
    door2: np.ndarray  # (S,) zweite Seite (nur Verbindungsstücke), sonst gleich door1
    door_ids: tuple[str, ...]
    targets: np.ndarray  # (T, 2) Strahlziele
    is_border: np.ndarray  # (S,) Kartenrand: begrenzt Strahlen, zählt sonst nicht als Wand
    width: int
    height: int

    def blocking(self, open_doors: Iterable[str]) -> np.ndarray:
        """Welche Strecken sperren im Türzustand ``open_doors``? Eine Strecke sperrt,
        wenn mindestens eine ihrer Seiten sperrt."""
        is_open = np.zeros(len(self.door_ids) + 1, dtype=bool)  # letzter Platz: ALWAYS
        index = {door_id: i for i, door_id in enumerate(self.door_ids)}
        for door_id in open_doors:
            if door_id in index:
                is_open[index[door_id]] = True
        side1 = is_open[self.door1]
        side2 = is_open[self.door2]
        return ~(side1 & side2)


def shape_key(walls: Iterable[Wall], width: int, height: int) -> tuple:
    """Schlüssel für die Form der Wände: Lage und Art, nicht der Türzustand (E-073)."""
    return (
        width,
        height,
        tuple(sorted((w.id, w.x1, w.y1, w.x2, w.y2, w.kind) for w in walls)),
    )


def _frozen(array: np.ndarray) -> np.ndarray:
    array.setflags(write=False)
    return array


def _point_segment(points: np.ndarray, a: np.ndarray, b: np.ndarray):
    """Abstände aller Punkte (P, 2) zu allen Strecken (S, 2) und die Lotfußpunkte."""
    d = b - a  # (S, 2)
    length2 = np.einsum("ij,ij->i", d, d)
    rel = points[:, None, :] - a[None, :, :]  # (P, S, 2)
    t = np.einsum("psk,sk->ps", rel, d) / np.maximum(length2, 1e-300)[None, :]
    t = np.clip(np.where(length2[None, :] > 0, t, 0.0), 0.0, 1.0)
    foot = a[None, :, :] + t[:, :, None] * d[None, :, :]
    dist = np.hypot(*(foot - points[:, None, :]).transpose(2, 0, 1))
    return dist, foot


def _connectors(a, b, door, width, height):
    """Verbindungsstücke (E-072, E-073). Rückgabe: Liste (Start, Ziel, Tür Start, Tür Ziel)."""
    count = len(a)
    if count == 0:
        return []
    ends = np.concatenate([a, b])  # Endpunkt i gehört zu Strecke i % count
    owner = np.concatenate([np.arange(count), np.arange(count)])
    result = []
    chunk = 256
    for start in range(0, len(ends), chunk):
        points = ends[start : start + chunk]
        dist, foot = _point_segment(points, a, b)
        # Strecken, die den Endpunkt teilen, zählen nicht
        shares = np.all(np.abs(a[None, :, :] - points[:, None, :]) <= LENGTH_EPS, axis=2) | np.all(
            np.abs(b[None, :, :] - points[:, None, :]) <= LENGTH_EPS, axis=2
        )
        near = (dist <= GAP_CLOSE) & ~shares
        for p_index, s_index in zip(*np.nonzero(near), strict=True):
            if dist[p_index, s_index] <= EPS:
                continue  # Länge null (E-073, N1)
            p = points[p_index]
            q = foot[p_index, s_index]
            result.append((p, q, door[owner[start + p_index]], door[s_index]))
    # Kartenrand als Ziel (E-073, M3)
    for p, own in zip(ends, owner, strict=True):
        x, y = float(p[0]), float(p[1])
        for qx, qy, gap in (
            (0.0, y, x),
            (float(width), y, width - x),
            (x, 0.0, y),
            (x, float(height), height - y),
        ):
            if EPS < gap <= GAP_CLOSE:
                result.append((p, np.array([qx, qy]), door[own], ALWAYS))
    return result


# Querstriche der Mikro-Verbindungsstücke ragen so weit über Endpunkt und Strecke hinaus,
# damit die Rundung des Lotfußpunkts die Lücke nicht offen lässt (Kartenpixel)
MICRO_REACH = LENGTH_EPS


def micro_closures(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Nur für die Beschriftung der Lichtbereiche (E-140, M1 der Prüfung nach 36c): Strecken,
    die Lücken schließen, die ``_connectors`` als Länge null überspringt und die Sicht über
    ihre Toleranz als geschlossen behandelt. Die exakte Regel der Beschriftung sähe dort
    sonst eine echte Lücke.

    - Endpunkt bis LENGTH_EPS neben einem fremden Endpunkt, aber nicht gleich (Ecke): die
      Strecke genau zwischen beiden.
    - Endpunkt bis EPS vor einer Strecke, deren Endpunkte er nicht teilt (T-Stoß): ein
      Querstrich senkrecht zur Strecke durch den Lotfußpunkt, nach beiden Seiten um
      MICRO_REACH länger als der Abstand.

    ``a``, ``b``: nur die Wände und Türen (ohne Kartenrand und Verbindungsstücke)."""
    count = len(a)
    empty = np.zeros((0, 2))
    if count < 2:
        return empty, empty
    ends = np.concatenate([a, b])  # Endpunkt i gehört zu Strecke i % count
    owner = np.concatenate([np.arange(count), np.arange(count)])
    out_a, out_b = [], []
    # Ecken: Endpunktpaare verschiedener Strecken, nahe, aber nicht gleich. Nach x sortiert:
    # Paare mit Abstand k in der Sortierung, bis bei einem k kein Paar mehr nahe genug ist
    order = np.argsort(ends[:, 0], kind="stable")
    xs = ends[order, 0]
    for k in range(1, len(ends)):
        close = xs[k:] - xs[:-k] <= LENGTH_EPS
        if not close.any():
            break
        i, e = order[:-k][close], order[k:][close]
        diff = np.abs(ends[i] - ends[e]).max(axis=1)
        keep = (diff <= LENGTH_EPS) & (diff > 0) & (owner[i] != owner[e])
        out_a.extend(ends[i[keep]])
        out_b.extend(ends[e[keep]])
    lo = np.minimum(a, b) - LENGTH_EPS
    hi = np.maximum(a, b) + LENGTH_EPS
    chunk = 512
    for start in range(0, len(ends), chunk):
        points = ends[start : start + chunk]
        idx = np.arange(start, start + len(points))
        # T-Stöße: zuerst grob über den Rahmen der Strecke, dann genau
        x, y = points[:, 0:1], points[:, 1:2]
        inside = (x >= lo[:, 0]) & (x <= hi[:, 0]) & (y >= lo[:, 1]) & (y <= hi[:, 1])
        inside &= owner[idx][:, None] != np.arange(count)[None, :]
        rows, segs = np.nonzero(inside)
        if len(rows) == 0:
            continue
        p = points[rows]
        sa, sb = a[segs], b[segs]
        shares = np.all(np.abs(sa - p) <= LENGTH_EPS, axis=1) | np.all(
            np.abs(sb - p) <= LENGTH_EPS, axis=1
        )
        d = sb - sa
        length = np.hypot(d[:, 0], d[:, 1])
        ok = ~shares & (length > 0)
        p, sa, sb, d, length = p[ok], sa[ok], sb[ok], d[ok], length[ok]
        t = np.clip(np.einsum("ij,ij->i", p - sa, d) / length**2, 0.0, 1.0)
        foot = sa + t[:, None] * d
        dist = np.hypot(*(foot - p).T)
        close = dist <= EPS
        # Liegt der Endpunkt exakt auf der Strecke, gibt es keine Lücke: kein Querstrich,
        # er sperrte sonst Verbindungen, die die Strecke nur berühren
        for n in np.flatnonzero(close):
            px, py, ax, ay, bx, by = (Fraction(float(v)) for v in (*p[n], *sa[n], *sb[n]))
            if (bx - ax) * (py - ay) - (by - ay) * (px - ax) == 0:
                close[n] = False
        if not close.any():
            continue
        normal = np.stack([-d[close, 1], d[close, 0]], axis=1) / length[close, None]
        reach = (dist[close] + MICRO_REACH)[:, None]
        out_a.extend(foot[close] - normal * reach)
        out_b.extend(foot[close] + normal * reach)
    if not out_a:
        return empty, empty
    return np.array(out_a, dtype=float), np.array(out_b, dtype=float)


def _intersections(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Schnittpunkte aller Streckenpaare (auch an Endpunkten), als (K, 2)."""
    count = len(a)
    found = []
    chunk = 256
    d = b - a
    for start in range(0, count, chunk):
        a1, d1 = a[start : start + chunk, None, :], d[start : start + chunk, None, :]
        a2, d2 = a[None, :, :], d[None, :, :]
        denom = d1[..., 0] * d2[..., 1] - d1[..., 1] * d2[..., 0]
        diff = a2 - a1
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (diff[..., 0] * d2[..., 1] - diff[..., 1] * d2[..., 0]) / denom
            u = (diff[..., 0] * d1[..., 1] - diff[..., 1] * d1[..., 0]) / denom
        ok = (np.abs(denom) > 1e-12) & (t >= 0) & (t <= 1) & (u >= 0) & (u <= 1)
        rows, cols = np.nonzero(ok)
        if len(rows):
            points = a1[rows, 0, :] + t[rows, cols][:, None] * d1[rows, 0, :]
            found.append(points)
    if not found:
        return np.zeros((0, 2))
    return np.concatenate(found)


def prepare(walls: Iterable[Wall], width: int, height: int) -> Prepared:
    """Vorbereitung einmal pro Form der Wände (Kosten: Grenze 300 ms bei 1500 Stücken)."""
    walls = list(walls)
    door_ids = tuple(w.id for w in walls if w.is_door)
    door_index = {door_id: i for i, door_id in enumerate(door_ids)}
    a = np.array([(w.x1, w.y1) for w in walls], dtype=float).reshape(-1, 2)
    b = np.array([(w.x2, w.y2) for w in walls], dtype=float).reshape(-1, 2)
    door = np.array([door_index.get(w.id, ALWAYS) for w in walls], dtype=int)

    connectors = _connectors(a, b, door, width, height)
    border = np.array(
        [
            (0, 0, width, 0),
            (width, 0, width, height),
            (width, height, 0, height),
            (0, height, 0, 0),
        ],
        dtype=float,
    )
    parts_a = [a, border[:, :2]]
    parts_b = [b, border[:, 2:]]
    door1 = [door, np.full(4, ALWAYS)]
    door2 = [door, np.full(4, ALWAYS)]
    if connectors:
        parts_a.append(np.array([c[0] for c in connectors]))
        parts_b.append(np.array([c[1] for c in connectors]))
        door1.append(np.array([c[2] for c in connectors]))
        door2.append(np.array([c[3] for c in connectors]))
    all_a = np.concatenate(parts_a)
    all_b = np.concatenate(parts_b)
    is_border = np.zeros(len(all_a), dtype=bool)
    is_border[len(a) : len(a) + 4] = True

    points = np.concatenate([all_a, all_b, _intersections(all_a, all_b)])
    inside = (
        (points[:, 0] >= 0)
        & (points[:, 0] <= width)
        & (points[:, 1] >= 0)
        & (points[:, 1] <= height)
    )
    targets = np.unique(np.round(points[inside], 9), axis=0)
    return Prepared(
        a=_frozen(all_a),
        b=_frozen(all_b),
        door1=_frozen(np.concatenate(door1)),
        door2=_frozen(np.concatenate(door2)),
        door_ids=door_ids,
        targets=_frozen(targets),
        is_border=_frozen(is_border),
        width=width,
        height=height,
    )
