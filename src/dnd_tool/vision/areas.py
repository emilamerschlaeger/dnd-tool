"""Bereiche für Lichtbereiche (F6, E-132 bis E-137). Nur ``core`` und numpy.

Jede Zelle der Fog-Maske gehört zur Seite ihrer Mitte. Regel (E-137): Jede Zellmitte gilt
als um einen unendlich kleinen Schritt nach rechts und, noch kleiner, nach unten verschoben.
Damit liegt jede Mitte eindeutig auf einer Seite jeder Strecke, auch genau auf einer Tür
(dann rechts bzw. unten, wie beim halboffenen Token-Feld) oder auf einer 45-Grad-Wand.

Zwei Zellen sind verbunden, wenn sie über einen der Versätze in ``OFFSETS`` benachbart sind
und die (verschobene) Strecke zwischen ihren Mitten keine Wand und keine Tür schneidet,
Türzustand egal (E-132). Dazu zählen die Verbindungsstücke der Sicht und für Lücken bis EPS
eigene Mikro-Verbindungsstücke (E-140), der Kartenrand nicht. Jedes Verbindungsstück
bekommt dazu einen kurzen Querstrich durch die Mitte, damit eine Verbindung genau entlang
eines Verbindungsstücks nicht durch die Lücke läuft (E-160, B-20). Je Versatz werden nur
die Querstriche geprüft, die dort etwas trennen können (E-161).
Weil keine Mitte auf einer Strecke liegt, gibt es keine Berührungen, nur echte Schnitte.
Gerechnet über die Vorzeichen der vier Kreuzprodukte, bei Gleichstand entscheidet die
Verschiebung. Werte nahe null werden exakt mit Brüchen nachgerechnet (Rundung).

Beschriftet werden alle Bereiche auf einmal, einmal je Wandform: Läufe je Zeile
(Versatz rechts), Verbindungen zwischen Läufen benachbarter Zeilen je Versatz, Vereinigung.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import NamedTuple

import numpy as np

from dnd_tool.core.scene import MASK_SCALE
from dnd_tool.core.walls import GAP_CLOSE
from dnd_tool.vision.raster import mask_shape
from dnd_tool.vision.segments import MICRO_REACH, Prepared, micro_closures

# Versätze (Zeilen, Spalten) von der Zelle P zur Nachbarzelle Q: rechts, unten, beide
# Diagonalen, dazu die vier Springerzüge (E-138: ohne sie blieben auf der Test-Stadt Bereiche
# getrennt, deren Mitten eine wandfreie gerade Strecke verbindet). Die geraden Versätze
# zuerst, die Diagonalen nutzen sie
OFFSETS: tuple[tuple[int, int], ...] = (
    (0, 1),
    (1, 0),
    (1, 1),
    (1, -1),
    (1, 2),
    (1, -2),
    (2, 1),
    (2, -1),
)
# Kreuzprodukte bis zu diesem Betrag (Kartenpixel zum Quadrat) werden exakt nachgerechnet:
# Die Rundung liegt bei Karten bis 10000 px weit darunter
EXACT_BELOW = 1e-6


class _Strokes(NamedTuple):
    """Querstriche der Verbindungsstücke (E-160, E-161): je Verbindungsstück die Mitte, der
    halbe Querstrich (senkrecht, Länge ``reach``), die Einheitsrichtung und die Länge."""

    mid: np.ndarray
    half: np.ndarray
    unit: np.ndarray
    length: np.ndarray
    reach: float


def _segments(prepared: Prepared) -> tuple[np.ndarray, np.ndarray]:
    """Alle trennenden Strecken außer den Querstrichen (ohne Kartenrand):
    - Wände und Türen,
    - Verbindungsstücke der Sicht, am Fußpunkt um mindestens MICRO_REACH über die Zielwand
      verlängert (E-141, E-142, M1 der Prüfung nach 36d: der gerundete Fußpunkt läge sonst
      knapp davor),
    - Mikro-Verbindungsstücke für Lücken bis EPS (E-140),
    - Verlängerungen über den rechten und unteren Rand (E-141, H1).
    Die Querstriche (E-160) kommen je Versatz dazu, siehe ``_parts`` und ``_strokes_for``."""
    a, b, _ = _parts(prepared)
    return a, b


def _parts(prepared: Prepared) -> tuple[np.ndarray, np.ndarray, _Strokes]:
    """Strecken wie ``_segments`` und die Querstriche aller Verbindungsstücke (Sicht und
    alle Strecken aus ``micro_closures``)."""
    border = np.flatnonzero(prepared.is_border)
    walls = int(border[0]) if len(border) else len(prepared.a)  # Wände stehen vorne
    wall_a, wall_b = prepared.a[:walls], prepared.b[:walls]
    con_a, con_b = prepared.a[walls + len(border) :], prepared.b[walls + len(border) :]
    # Die Rundung des Fußpunkts wächst mit den Koordinaten der Zielwand: Reichweite wie die
    # Toleranz in _mark, über die größte Wandkoordinate (N-b der Prüfung nach 36e). Gilt für
    # die Verlängerung und für die Querstriche, auch ohne Verbindungsstücke der Sicht
    size = 2 * float(max(np.abs(wall_a).max(initial=0.0), np.abs(wall_b).max(initial=0.0)))
    reach = max(MICRO_REACH, 64 * np.finfo(float).eps * size)
    if len(con_a):
        d = con_b - con_a
        length = np.hypot(d[:, 0], d[:, 1])[:, None]
        con_b = con_b + d / np.maximum(length, 1e-300) * reach
    micro_a, micro_b = micro_closures(wall_a, wall_b)
    edge_a, edge_b = _edge_extensions(wall_a, wall_b, prepared.width, prepared.height)
    a = np.concatenate([wall_a, con_a, micro_a, edge_a])
    b = np.concatenate([wall_b, con_b, micro_b, edge_b])
    stroke_a = np.concatenate([con_a, micro_a])
    stroke_b = np.concatenate([con_b, micro_b])
    return a, b, _cross_strokes(stroke_a, stroke_b, reach)


def _cross_strokes(a: np.ndarray, b: np.ndarray, reach: float) -> _Strokes:
    """Querstrich durch die Mitte jedes Verbindungsstücks, senkrecht dazu, nach beiden Seiten
    ``reach`` lang (E-160, B-20 der Analyse 2b).

    Läuft eine Verbindung genau entlang eines Verbindungsstücks, schneidet sie es nie (nach
    E-137 liegt sie unendlich wenig daneben). Liegt eine Zellmitte auf einer Ecke mit Lücke
    unter 1 px oder in der Lücke selbst, verband sie so innen und außen. Der Querstrich
    trennt sie. Bei Lücken unter ``reach`` liegt die Mitte des verlängerten Stücks hinter
    der Ecke, dicht bleibt es über das gegenläufige Verbindungsstück derselben Ecke."""
    d = b - a
    length = np.hypot(d[:, 0], d[:, 1])
    ok = length > 0
    a, b, d, length = a[ok], b[ok], d[ok], length[ok]
    unit = d / length[:, None]
    normal = np.stack([-unit[:, 1], unit[:, 0]], axis=1)
    return _Strokes((a + b) / 2, normal * reach, unit, length, reach)


def _strokes_for(strokes: _Strokes, dr: int, dc: int) -> tuple[np.ndarray, np.ndarray]:
    """Nur die Querstriche, die für den Versatz (dr, dc) etwas trennen können (E-161).

    Trifft eine Verbindung den Querstrich im Abstand s <= reach von der Linie des
    Verbindungsstücks, ohne das Stück selbst zu schneiden, gilt für ihren Winkel θ zum
    Stück |sin θ| <= |tan θ| < 2·s/L <= 2·reach/L. Alle anderen Querstriche schneiden nur
    Verbindungen, die das Verbindungsstück ohnehin schneidet, oder solche, die vor seiner
    Linie enden (echte Verbindungen, Prüfung zu 44b N1). Faktor 2 Reserve für die Rundung.
    Ohne Filter fielen die kurzen Querstriche fast immer in die exakte Nachrechnung (H1 der
    Prüfung zu 44: Test-Stadt mit 0,3-px-Lücken 98 → 289 ms)."""
    sin = np.abs(strokes.unit[:, 0] * dr - strokes.unit[:, 1] * dc) / math.hypot(dr, dc)
    keep = sin <= 4 * strokes.reach / strokes.length
    mid, half = strokes.mid[keep], strokes.half[keep]
    return mid - half, mid + half


def _edge_extensions(a, b, width: int, height: int) -> tuple[np.ndarray, np.ndarray]:
    """Verlängerungen der Wandenden über den rechten und unteren Rand (E-141, H1).

    Die letzte Spalte und Zeile der Maske ragt über den Rand, wenn die Breite oder Höhe nicht
    durch MASK_SCALE teilbar ist. Ihre Mitten liegen dann auf oder hinter dem Rand und bilden
    eine Gasse um ein Wandende am Rand. Jedes Wandende höchstens GAP_CLOSE vor dem Rand oder
    dahinter bekommt deshalb eine Strecke senkrecht bis eine Zelle hinter den Rand. Die Sicht
    schließt diese Lücke über das Verbindungsstück zum Rand ohnehin. Links und oben beginnen
    die Zellen am Rand, dort ist nichts nötig."""
    ends = np.concatenate([a, b]).reshape(-1, 2)
    x, y = ends[:, 0], ends[:, 1]
    right_x, bottom_y = float(width + MASK_SCALE), float(height + MASK_SCALE)
    right = (x >= width - GAP_CLOSE) & (x < right_x)
    bottom = (y >= height - GAP_CLOSE) & (y < bottom_y)
    out_a = np.concatenate([ends[right], ends[bottom]])
    out_b = np.concatenate(
        [
            np.stack([np.full(right.sum(), right_x), y[right]], axis=1),
            np.stack([x[bottom], np.full(bottom.sum(), bottom_y)], axis=1),
        ]
    )
    return out_a.reshape(-1, 2), out_b.reshape(-1, 2)


def blocked_connections(prepared: Prepared) -> dict[tuple[int, int], np.ndarray]:
    """Je Versatz eine Maske über die Zellen P: True, wenn P von P + Versatz getrennt ist.
    Zellen, deren Nachbar außerhalb der Karte liegt, sind getrennt. Ausnahme Diagonalen
    (N4 der Prüfung nach 36c): Dort wird nur geprüft, wo beide Wege über zwei gerade Schritte
    getrennt sind. Sonst bleibt die Diagonale offen, auch wenn eine Wand sie schneidet. Für
    die Bereiche ist das gleichwertig, als Aussage über einzelne Verbindungen nicht.
    Je Versatz kommen die passenden Querstriche der Verbindungsstücke dazu (E-160, E-161)."""
    rows, cols = mask_shape(prepared.width, prepared.height)
    a, b, strokes = _parts(prepared)
    result = {}
    for dr, dc in OFFSETS:  # gerade Versätze zuerst, die Diagonalen brauchen sie
        blocked = np.zeros((rows, cols), dtype=bool)
        # Nachbar außerhalb: getrennt
        if dr:
            blocked[rows - dr :, :] = True
        if dc > 0:
            blocked[:, cols - dc :] = True
        elif dc < 0:
            blocked[:, :-dc] = True
        needed = None
        if dr == 1 and abs(dc) == 1:  # nur die Diagonalen, nie weitere Versätze
            needed = _diagonal_needed(result[(0, 1)], result[(1, 0)], dc)
        stroke_a, stroke_b = _strokes_for(strokes, dr, dc)
        _mark(np.concatenate([a, stroke_a]), np.concatenate([b, stroke_b]), dr, dc, blocked, needed)
        result[(dr, dc)] = blocked
    return result


def _diagonal_needed(right: np.ndarray, down: np.ndarray, dc: int) -> np.ndarray:
    """Wo eine Diagonale P → P + (1, dc) etwas ändern kann: nur wenn beide Wege über zwei
    gerade Schritte getrennt sind. Ist einer offen, sind P und Q ohnehin verbunden, die
    Diagonale darf dann ungeprüft offen bleiben (gleiche Bereiche, M-C der Prüfung)."""
    rows, cols = right.shape
    needed = np.zeros((rows, cols), dtype=bool)
    if rows < 2 or cols < 2:
        return needed
    if dc == 1:  # P = (r, c), Q = (r + 1, c + 1)
        via_right = ~right[:-1, :-1] & ~down[:-1, 1:]
        via_down = ~down[:-1, :-1] & ~right[1:, :-1]
        needed[:-1, :-1] = ~via_right & ~via_down
    else:  # P = (r, c), Q = (r + 1, c − 1)
        via_left = ~right[:-1, :-1] & ~down[:-1, :-1]  # über (r, c − 1)
        via_down = ~down[:-1, 1:] & ~right[1:, :-1]  # über (r + 1, c)
        needed[:-1, 1:] = ~via_left & ~via_down
    return needed


def _base(dr: int, dc: int) -> tuple[int, int]:
    """Ganzzahlige Lösung (c, r) von dc·r − dr·c = 1 (Gitterpunkt auf Linie 1)."""
    for c in range(-2, 3):
        for r in range(-2, 3):
            if dc * r - dr * c == 1:
                return c, r
    raise ValueError(f"Versatz ohne Gitterlinien: {(dr, dc)}")


def _mark(
    a: np.ndarray,
    b: np.ndarray,
    dr: int,
    dc: int,
    blocked: np.ndarray,
    needed: np.ndarray | None = None,
) -> None:
    """Markiert die Verbindungen P → P + (dr, dc), die eine Strecke schneidet.

    Kandidaten über die Gitterlinien in Richtung des Versatzes: Linie j enthält die Mitten
    mit dc·r − dr·c = j. Je Strecke und Linie der Schnittpunkt, dazu die Verbindung, in der
    er liegt, und nahe an einer Mitte auch die benachbarte. Entschieden wird mit der
    exakten Regel. ``needed``: nur diese Verbindungen prüfen (Diagonalen)."""
    if len(a) == 0:
        return
    rows, cols = blocked.shape
    s = MASK_SCALE
    # Endpunkte in Zellkoordinaten (Mitte der Zelle (c, r) liegt bei (c, r))
    ac, ar = a[:, 0] / s - 0.5, a[:, 1] / s - 0.5
    bc, br = b[:, 0] / s - 0.5, b[:, 1] / s - 0.5
    fa, fb = dc * ar - dr * ac, dc * br - dr * bc
    ga, gb = dc * ac + dr * ar, dc * bc + dr * br
    n = dc * dc + dr * dr
    # Schranke der Rundung für die Lage des Schnittpunkts entlang der Linie (in
    # Verbindungen). Die Toleranz wächst mit der Größe der Koordinaten (M2 der Prüfung nach
    # 36c: Wände weit außerhalb der Karte) und mit der Länge geteilt durch den Abstand der
    # Endpunkte quer zur Richtung: Fast parallele Strecken bestimmen den Schnittpunkt nur
    # ungenau (M1 der Prüfung nach dem Bau zu 41)
    size = np.abs(fa) + np.abs(fb) + np.abs(ga) + np.abs(gb)
    spread = np.abs(fb - fa)
    with np.errstate(divide="ignore", invalid="ignore"):
        conditioning = np.where(spread > 0, np.abs(gb - ga) / (n * spread), np.inf)
    error = 64 * np.finfo(float).eps * (size + 1) * (1 + conditioning)
    tolerance = np.maximum(1e-6, error)
    # Parallel zur Richtung des Versatzes: liegt nie auf einer verschobenen Verbindung
    # derselben Richtung. In Gleitkomma gleich heißt aber nicht exakt parallel (B-19 der
    # Analyse: gerundete Verbindungsstücke an Ecken auf Zellmitten), und fast parallel heißt
    # unsicherer Schnittpunkt (M1). Beide bekommen unten eigene Kandidaten über alle
    # Verbindungen der erreichten Linien
    parallel = fa == fb
    unstable = ~parallel & (tolerance >= 0.25)
    nearly = np.union1d(
        _not_exactly_parallel(a, b, np.flatnonzero(parallel), dr, dc), np.flatnonzero(unstable)
    ).astype(np.int64)
    # Nur Linien, die die Strecke erreicht (ein Endpunkt genau auf der Linie zählt mit) und
    # die eine Zelle P auf der Karte enthalten (M2 der Prüfung nach 36c: sonst wachsen Zeit
    # und Speicher mit der Länge einer Wand weit außerhalb). Geklemmt wird über ganze Zahlen,
    # die Strecke selbst bleibt unverändert
    line_min = min(0, dc * (rows - 1)) - dr * (cols - 1)
    line_max = max(0, dc * (rows - 1))
    lo = np.clip(np.floor(np.minimum(fa, fb)), line_min, line_max + 1).astype(np.int64)
    hi = np.clip(np.ceil(np.maximum(fa, fb)), line_min - 1, line_max).astype(np.int64)
    counts = np.where(parallel | unstable | (hi < lo), 0, hi - lo + 1)
    total = int(counts.sum())
    base_c, base_r = _base(dr, dc)
    extra = _nearly_parallel_candidates(
        nearly, lo, hi, ga, gb, dr, dc, n, base_c, base_r, rows, cols
    )
    if total == 0 and len(extra[0]) == 0:
        return
    seg = np.repeat(np.arange(len(a)), counts)
    j = lo[seg] + np.arange(total) - np.repeat(np.cumsum(counts) - counts, counts)
    # Lage entlang der Linie ist linear im Streckenparameter t: direkt aus den Endpunkten
    fa_s, ga_s = fa[seg], ga[seg]
    t = np.clip((j - fa_s) / (fb[seg] - fa_s), 0.0, 1.0)
    position = (ga_s + t * (gb[seg] - ga_s) - (dc * base_c + dr * base_r) * j) / n
    m = np.floor(position).astype(np.int64)
    frac = position - m
    # Die Verbindung m enthält den Schnittpunkt. Liegt er nahe an einer Mitte (Gleichstand
    # oder Rundung), zusätzlich die Nachbarverbindung davor oder dahinter (Toleranz oben)
    tol = tolerance[seg]
    near_start = frac < tol
    near_end = frac > 1 - tol
    seg_all = np.concatenate([seg, seg[near_start], seg[near_end], extra[0]])
    m_all = np.concatenate([m, m[near_start] - 1, m[near_end] + 1, extra[2]])
    j_all = np.concatenate([j, j[near_start], j[near_end], extra[1]])
    pc = base_c * j_all + m_all * dc
    pr = base_r * j_all + m_all * dr
    inside = (pr >= 0) & (pr < rows) & (pc >= 0) & (pc < cols)
    qc, qr = pc + dc, pr + dr
    inside &= (qr >= 0) & (qr < rows) & (qc >= 0) & (qc < cols)
    if needed is not None:
        inside[inside] &= needed[pr[inside], pc[inside]]
    if not inside.any():
        return
    seg3, pc, pr = seg_all[inside], pc[inside], pr[inside]
    hit = cuts(
        (pc + 0.5) * s,
        (pr + 0.5) * s,
        (pc + dc + 0.5) * s,
        (pr + dr + 0.5) * s,
        a[seg3, 0],
        a[seg3, 1],
        b[seg3, 0],
        b[seg3, 1],
    )
    blocked[pr[hit], pc[hit]] = True


def _not_exactly_parallel(
    a: np.ndarray, b: np.ndarray, candidates: np.ndarray, dr: int, dc: int
) -> np.ndarray:
    """Von den in Gleitkomma parallelen Strecken ``candidates`` die, die es exakt nicht
    sind (Brüche, B-19). Exakt parallel heißt: dc·(by − ay) − dr·(bx − ax) = 0."""
    if len(candidates) == 0:
        return candidates
    # Ganzzahlige Koordinaten unter 2^24 (N4 der Prüfung nach dem Bau zu 41): Gleitkomma
    # rechnet hier exakt, keine Brüche nötig. Das ist der Normalfall (Wandenden auf Rasterpunkten)
    coords = np.stack([a[candidates, 0], a[candidates, 1], b[candidates, 0], b[candidates, 1]])
    integral = np.all((coords == np.round(coords)) & (np.abs(coords) < 2**24), axis=0)
    ax, ay, bx, by = coords[:, integral]
    keep = candidates[integral][dc * (by - ay) - dr * (bx - ax) != 0].tolist()
    for i in candidates[~integral].tolist():
        ax, ay, bx, by = (Fraction(float(v)) for v in (a[i, 0], a[i, 1], b[i, 0], b[i, 1]))
        if dc * (by - ay) - dr * (bx - ax) != 0:
            keep.append(i)
    return np.array(keep, dtype=np.int64)


def _nearly_parallel_candidates(
    nearly: np.ndarray,
    lo: np.ndarray,
    hi: np.ndarray,
    ga: np.ndarray,
    gb: np.ndarray,
    dr: int,
    dc: int,
    n: int,
    base_c: int,
    base_r: int,
    rows: int,
    cols: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Kandidaten (Strecke, Linie, Verbindung) für fast parallele Strecken: alle
    Verbindungen der erreichten Linien, die entlang der Linie neben der Strecke liegen, mit
    einer Verbindung Rand je Seite. Selten (B-19), deshalb ohne Vektorisierung über Linien.
    Nur Verbindungen, deren Zelle P auf der Karte liegt: Sonst wachsen Zeit und Speicher mit
    der Länge einer Wand weit außerhalb (wie M2 der Prüfung nach 36c für die Linien)."""
    segs: list[int] = []
    lines: list[int] = []
    conns: list[int] = []
    for i in nearly.tolist():
        for line in range(int(lo[i]), int(hi[i]) + 1):
            offset = (dc * base_c + dr * base_r) * line
            on_map = _on_map_range(base_c * line, base_r * line, dc, dr, cols, rows)
            if on_map is None:
                continue
            first = max(math.floor((min(ga[i], gb[i]) - offset) / n) - 1, on_map[0])
            last = min(math.floor((max(ga[i], gb[i]) - offset) / n) + 1, on_map[1])
            for conn in range(first, last + 1):
                segs.append(i)
                lines.append(line)
                conns.append(conn)
    return (
        np.array(segs, dtype=np.int64),
        np.array(lines, dtype=np.int64),
        np.array(conns, dtype=np.int64),
    )


def _on_map_range(
    c0: int, r0: int, dc: int, dr: int, cols: int, rows: int
) -> tuple[int, int] | None:
    """Bereich der ganzen Zahlen m mit 0 ≤ c0 + m·dc < cols und 0 ≤ r0 + m·dr < rows, oder
    None, wenn es keins gibt."""
    lo, hi = -(2**62), 2**62
    for start, step, size in ((c0, dc, cols), (r0, dr, rows)):
        if step == 0:
            if not 0 <= start < size:
                return None
            continue
        a, b = -start / step, (size - 1 - start) / step
        lo = max(lo, math.ceil(min(a, b)))
        hi = min(hi, math.floor(max(a, b)))
    return (lo, hi) if lo <= hi else None


def _sign_with_tie(o: np.ndarray, tie: np.ndarray) -> np.ndarray:
    return np.where(o > 0, 1, np.where(o < 0, -1, tie))


def cuts(px, py, qx, qy, ax, ay, bx, by) -> np.ndarray:
    """Schneidet die Strecke AB die Verbindung PQ, wenn P und Q unendlich wenig nach rechts
    und noch weniger nach unten verschoben sind (E-137)? Vektorisiert, exakt."""
    o1 = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    o2 = (bx - ax) * (qy - ay) - (by - ay) * (qx - ax)
    o3 = (qx - px) * (ay - py) - (qy - py) * (ax - px)
    o4 = (qx - px) * (by - py) - (qy - py) * (bx - px)
    # Schranke der Rundung wächst mit dem Quadrat der Koordinaten (M2 der Prüfung nach 36c:
    # krumme Wandenden weit außerhalb der Karte). Auf Karten bis 10000 px bleibt EXACT_BELOW
    big = np.max(np.abs(np.stack(np.broadcast_arrays(px, py, qx, qy, ax, ay, bx, by))), axis=0)
    bound = np.maximum(EXACT_BELOW, 32 * np.finfo(float).eps * big * big)
    uncertain = np.flatnonzero(
        (np.abs(o1) <= bound)
        | (np.abs(o2) <= bound)
        | (np.abs(o3) <= bound)
        | (np.abs(o4) <= bound)
    )
    if len(uncertain):
        # Ganzzahlige Koordinaten unter 2^24: Gleitkomma rechnet Differenzen und Produkte
        # dann exakt, keine Brüche nötig (Wandenden auf Vielfachen von 4, Zellmitten)
        coords = np.stack([px, py, qx, qy, ax, ay, bx, by])[:, uncertain]
        exact_float = np.all((coords == np.round(coords)) & (np.abs(coords) < 2**24), axis=0)
        uncertain = uncertain[~exact_float]
    if len(uncertain):
        o1, o2, o3, o4 = o1.copy(), o2.copy(), o3.copy(), o4.copy()
        for i in uncertain:
            exact = _exact_orients(px[i], py[i], qx[i], qy[i], ax[i], ay[i], bx[i], by[i])
            o1[i], o2[i], o3[i], o4[i] = (float(np.sign(float(v))) for v in exact)
    # Gleichstand: Verschiebung e = (ε, ε²). Für P + e gegen AB: Vorzeichen von
    # −(by − ay), sonst von (bx − ax). Für A gegen (P + e)(Q + e): von (qy − py), sonst
    # von −(qx − px)
    dy_ab, dx_ab = by - ay, bx - ax
    tie_ab = np.where(dy_ab != 0, -np.sign(dy_ab), np.sign(dx_ab))
    dy_pq, dx_pq = qy - py, qx - px
    tie_pq = np.where(dy_pq != 0, np.sign(dy_pq), -np.sign(dx_pq))
    s1 = _sign_with_tie(o1, tie_ab)
    s2 = _sign_with_tie(o2, tie_ab)
    s3 = _sign_with_tie(o3, tie_pq)
    s4 = _sign_with_tie(o4, tie_pq)
    # Eine Strecke der Länge null (A = B) trennt nie: beide Vorzeichen gleich null
    return (s1 != s2) & (s3 != s4) & (s1 != 0) & (s2 != 0)


def _exact_orients(px, py, qx, qy, ax, ay, bx, by) -> tuple[Fraction, ...]:
    """Die vier Kreuzprodukte exakt (Brüche aus den Gleitkommazahlen)."""
    px, py, qx, qy, ax, ay, bx, by = (Fraction(float(v)) for v in (px, py, qx, qy, ax, ay, bx, by))
    return (
        (bx - ax) * (py - ay) - (by - ay) * (px - ax),
        (bx - ax) * (qy - ay) - (by - ay) * (qx - ax),
        (qx - px) * (ay - py) - (qy - py) * (ax - px),
        (qx - px) * (by - py) - (qy - py) * (bx - px),
    )


def label_regions(prepared: Prepared) -> np.ndarray:
    """Bereichsnummer je Zelle (int32). Zellen mit gleicher Nummer sind ohne Wand und Tür
    verbunden."""
    rows, cols = mask_shape(prepared.width, prepared.height)
    blocked = blocked_connections(prepared)
    # Läufe je Zeile: ein neuer Lauf beginnt in Spalte 0 und hinter jeder getrennten
    # Verbindung nach rechts
    starts = np.ones((rows, cols), dtype=bool)
    starts[:, 1:] = blocked[(0, 1)][:, :-1]
    run = np.cumsum(starts.ravel()).reshape(rows, cols) - 1
    count = int(run[-1, -1]) + 1 if run.size else 0
    lefts, rights = [], []
    for (dr, dc), mask in blocked.items():
        if dr == 0 or rows <= dr:
            continue
        c_lo, c_hi = max(0, -dc), cols - max(0, dc)  # gültige Spalten von P: [c_lo, c_hi)
        if c_lo >= c_hi:
            continue
        open_ = ~mask[:-dr, c_lo:c_hi]
        # Abschnitte gleicher Paarung: Anfang, wo einer der beiden Läufe beginnt, und am
        # Anfang jeder Zeile (sonst liefe reduceat über die Zeilengrenze, M-D)
        seg_start = starts[:-dr, c_lo:c_hi] | starts[dr:, c_lo + dc : c_hi + dc]
        seg_start[:, 0] = True
        flat_start = np.flatnonzero(seg_start)  # neues, zusammenhängendes Feld
        any_open = np.logical_or.reduceat(open_.ravel(), flat_start)
        # Läufe nur an den offenen Abschnittsanfängen lesen, ohne die Teilmatrizen von
        # ``run`` ganz zu kopieren (B11 der Analyse 1, Plan 47d)
        r, c = np.divmod(flat_start[any_open], c_hi - c_lo)
        lefts.append(run[r, c + c_lo])
        rights.append(run[r + dr, c + c_lo + dc])
    if lefts:
        parent = _union(count, np.concatenate(lefts), np.concatenate(rights))
    else:
        parent = np.arange(count)
    return parent[run].astype(np.int32)


def _union(count: int, left: np.ndarray, right: np.ndarray) -> np.ndarray:
    """Vereinigung der Läufe (Zusammenhangskomponenten), Wurzel je Lauf. Vektorisiert:
    kleinste Nummer wandert über die Paare, Zeiger springen, bis nichts mehr ändert."""
    labels = np.arange(count)
    if len(left) == 0:
        return labels
    while True:
        low = np.minimum(labels[left], labels[right])
        before = labels.copy()
        np.minimum.at(labels, labels[left], low)
        np.minimum.at(labels, labels[right], low)
        labels = labels[labels]
        while True:  # Zeigersprung bis zur Wurzel
            nxt = labels[labels]
            if np.array_equal(nxt, labels):
                break
            labels = nxt
        if np.array_equal(labels, before):
            return labels
