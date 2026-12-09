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
# Rand der Begrenzungsrahmen im Vorfilter (Plan 47a), Kartenpixel. Weit über dem
# Rundungsfehler der Lotfußpunkte (etwa 1e-12), damit kein Paar verloren geht. Reicht bis
# Koordinaten von etwa 1e9 px (N4 der Prüfung zu 47). check_wall prüft nur Endlichkeit, nicht
# Größe. So ferne Endpunkte entstehen im Spiel nicht und lägen weit außerhalb jeder Karte
BOX_PAD = 1e-6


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


def _pairs_point_box(points: np.ndarray, lo: np.ndarray, hi: np.ndarray, margin: float):
    """Paare (Punkt i, Strecke j), deren Punkt im um ``margin`` erweiterten Rahmen der
    Strecke liegt (B1 der Analyse 1). Sortiert nach i, dann j, wie ``np.nonzero`` auf der
    vollen Matrix, damit die Reihenfolge der Verbindungsstücke gleich bleibt."""
    order = np.argsort(lo[:, 0], kind="stable")
    lo_x = lo[order, 0] - margin
    rows, cols = [], []
    chunk = 512
    for start in range(0, len(points), chunk):
        p = points[start : start + chunk]
        x, y = p[:, 0:1], p[:, 1:2]
        # grob: nur Strecken, deren erweiterter linker Rand höchstens beim größten x liegt
        limit = np.searchsorted(lo_x, p[:, 0].max(), side="right")
        cand = order[:limit]
        inside = (
            (x >= lo[cand, 0] - margin)
            & (x <= hi[cand, 0] + margin)
            & (y >= lo[cand, 1] - margin)
            & (y <= hi[cand, 1] + margin)
        )
        r, c = np.nonzero(inside)
        rows.append(r + start)
        cols.append(cand[c])
    if not rows:
        return np.zeros(0, dtype=np.intp), np.zeros(0, dtype=np.intp)
    rows, cols = np.concatenate(rows), np.concatenate(cols)
    key = np.lexsort((cols, rows))
    return rows[key], cols[key]


def _connectors(a, b, door, width, height):
    """Verbindungsstücke (E-072, E-073). Rückgabe: Liste (Start, Ziel, Tür Start, Tür Ziel).

    Nur Paare, deren Endpunkt im um GAP_CLOSE + BOX_PAD erweiterten Rahmen der Strecke
    liegt: Alle anderen sind weiter als GAP_CLOSE entfernt. Formeln wie ``_point_segment``,
    paarweise, damit das Ergebnis bitgleich bleibt (Plan 47a)."""
    count = len(a)
    if count == 0:
        return []
    ends = np.concatenate([a, b])  # Endpunkt i gehört zu Strecke i % count
    owner = np.concatenate([np.arange(count), np.arange(count)])
    result = []
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    pi, si = _pairs_point_box(ends, lo, hi, GAP_CLOSE + BOX_PAD)
    if len(pi):
        p = ends[pi]
        sa, sb = a[si], b[si]
        d = sb - sa
        length2 = np.einsum("ij,ij->i", d, d)
        t = np.einsum("ij,ij->i", p - sa, d) / np.maximum(length2, 1e-300)
        t = np.clip(np.where(length2 > 0, t, 0.0), 0.0, 1.0)
        foot = sa + t[:, None] * d
        dist = np.hypot(*(foot - p).T)
        # Strecken, die den Endpunkt teilen, zählen nicht
        shares = np.all(np.abs(sa - p) <= LENGTH_EPS, axis=1) | np.all(
            np.abs(sb - p) <= LENGTH_EPS, axis=1
        )
        near = (dist <= GAP_CLOSE) & ~shares
        for k in np.flatnonzero(near):
            if dist[k] <= EPS:
                continue  # Länge null (E-073, N1)
            result.append((ends[pi[k]], foot[k], door[owner[pi[k]]], door[si[k]]))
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
    """Schnittpunkte aller Streckenpaare (auch an Endpunkten), als (K, 2).

    Nur Paare, deren um BOX_PAD erweiterte Rahmen sich berühren (B1 der Analyse 1).
    Formeln wie zuvor, paarweise (Plan 47a)."""
    count = len(a)
    if count == 0:
        return np.zeros((0, 2))
    found = []
    chunk = 256
    d = b - a
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    order = np.argsort(lo[:, 0], kind="stable")
    lo_x_sorted = lo[order, 0]
    for start in range(0, count, chunk):
        idx = np.arange(start, min(start + chunk, count))
        limit = np.searchsorted(lo_x_sorted, hi[idx, 0].max() + BOX_PAD, side="right")
        cand = np.sort(order[:limit])  # Spalten in ursprünglicher Reihenfolge
        box = (
            (lo[cand, 0][None, :] <= hi[idx, 0][:, None] + BOX_PAD)
            & (hi[cand, 0][None, :] >= lo[idx, 0][:, None] - BOX_PAD)
            & (lo[cand, 1][None, :] <= hi[idx, 1][:, None] + BOX_PAD)
            & (hi[cand, 1][None, :] >= lo[idx, 1][:, None] - BOX_PAD)
        )
        r, c = np.nonzero(box)
        if len(r) == 0:
            continue
        i, j = idx[r], cand[c]
        a1, d1, a2, d2 = a[i], d[i], a[j], d[j]
        denom = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        diff = a2 - a1
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (diff[:, 0] * d2[:, 1] - diff[:, 1] * d2[:, 0]) / denom
            u = (diff[:, 0] * d1[:, 1] - diff[:, 1] * d1[:, 0]) / denom
        ok = (np.abs(denom) > 1e-12) & (t >= 0) & (t <= 1) & (u >= 0) & (u <= 1)
        if ok.any():
            found.append(a1[ok] + t[ok][:, None] * d1[ok])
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
