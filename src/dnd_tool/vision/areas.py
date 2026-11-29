"""Bereiche für Lichtbereiche (F6, E-132 bis E-137). Nur ``core`` und numpy.

Jede Zelle der Fog-Maske gehört zur Seite ihrer Mitte. Regel (E-137): Jede Zellmitte gilt
als um einen unendlich kleinen Schritt nach rechts und, noch kleiner, nach unten verschoben.
Damit liegt jede Mitte eindeutig auf einer Seite jeder Strecke, auch genau auf einer Tür
(dann rechts bzw. unten, wie beim halboffenen Token-Feld) oder auf einer 45-Grad-Wand.

Zwei Zellen sind verbunden, wenn sie über einen der Versätze in ``OFFSETS`` benachbart sind
und die (verschobene) Strecke zwischen ihren Mitten keine Wand und keine Tür schneidet,
Türzustand egal (E-132). Dazu zählen die Verbindungsstücke der Sicht, der Kartenrand nicht.
Weil keine Mitte auf einer Strecke liegt, gibt es keine Berührungen, nur echte Schnitte.
Gerechnet über die Vorzeichen der vier Kreuzprodukte, bei Gleichstand entscheidet die
Verschiebung. Werte nahe null werden exakt mit Brüchen nachgerechnet (Rundung).

Beschriftet werden alle Bereiche auf einmal, einmal je Wandform: Läufe je Zeile
(Versatz rechts), Verbindungen zwischen Läufen benachbarter Zeilen je Versatz, Vereinigung.
"""

from __future__ import annotations

from fractions import Fraction

import numpy as np

from dnd_tool.core.scene import MASK_SCALE
from dnd_tool.vision.raster import mask_shape
from dnd_tool.vision.segments import Prepared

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


def blocked_connections(prepared: Prepared) -> dict[tuple[int, int], np.ndarray]:
    """Je Versatz eine Maske über die Zellen P: True, wenn P von P + Versatz getrennt ist.
    Zellen, deren Nachbar außerhalb der Karte liegt, sind getrennt."""
    rows, cols = mask_shape(prepared.width, prepared.height)
    keep = ~prepared.is_border
    a, b = prepared.a[keep], prepared.b[keep]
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
        _mark(a, b, dr, dc, blocked, needed)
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
    parallel = fa == fb  # liegt nie auf einer verschobenen Verbindung derselben Richtung
    # Nur Linien, die die Strecke erreicht (ein Endpunkt genau auf der Linie zählt mit)
    lo = np.floor(np.minimum(fa, fb)).astype(np.int64)
    hi = np.ceil(np.maximum(fa, fb)).astype(np.int64)
    counts = np.where(parallel, 0, hi - lo + 1)
    total = int(counts.sum())
    if total == 0:
        return
    seg = np.repeat(np.arange(len(a)), counts)
    j = lo[seg] + np.arange(total) - np.repeat(np.cumsum(counts) - counts, counts)
    n = dc * dc + dr * dr
    base_c, base_r = _base(dr, dc)
    # Lage entlang der Linie ist linear im Streckenparameter t: direkt aus den Endpunkten
    ga, gb = dc * ac + dr * ar, dc * bc + dr * br
    fa_s, ga_s = fa[seg], ga[seg]
    t = np.clip((j - fa_s) / (fb[seg] - fa_s), 0.0, 1.0)
    position = (ga_s + t * (gb[seg] - ga_s) - (dc * base_c + dr * base_r) * j) / n
    m = np.floor(position).astype(np.int64)
    frac = position - m
    # Die Verbindung m enthält den Schnittpunkt. Liegt er nahe an einer Mitte (Gleichstand
    # oder Rundung), zusätzlich die Nachbarverbindung davor oder dahinter
    near_start = frac < 1e-6
    near_end = frac > 1 - 1e-6
    extra = near_start | near_end
    seg_all = np.concatenate([seg, seg[extra]])
    m_all = np.concatenate([m, m[extra] + np.where(near_start[extra], -1, 1)])
    j_all = np.concatenate([j, j[extra]])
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


def _sign_with_tie(o: np.ndarray, tie: np.ndarray) -> np.ndarray:
    return np.where(o > 0, 1, np.where(o < 0, -1, tie))


def cuts(px, py, qx, qy, ax, ay, bx, by) -> np.ndarray:
    """Schneidet die Strecke AB die Verbindung PQ, wenn P und Q unendlich wenig nach rechts
    und noch weniger nach unten verschoben sind (E-137)? Vektorisiert, exakt."""
    o1 = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    o2 = (bx - ax) * (qy - ay) - (by - ay) * (qx - ax)
    o3 = (qx - px) * (ay - py) - (qy - py) * (ax - px)
    o4 = (qx - px) * (by - py) - (qy - py) * (bx - px)
    uncertain = np.flatnonzero(
        (np.abs(o1) <= EXACT_BELOW)
        | (np.abs(o2) <= EXACT_BELOW)
        | (np.abs(o3) <= EXACT_BELOW)
        | (np.abs(o4) <= EXACT_BELOW)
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
        top = run[:-dr, c_lo:c_hi]
        bottom = run[dr:, c_lo + dc : c_hi + dc]
        open_ = ~mask[:-dr, c_lo:c_hi]
        # Abschnitte gleicher Paarung: Anfang, wo einer der beiden Läufe beginnt, und am
        # Anfang jeder Zeile (sonst liefe reduceat über die Zeilengrenze, M-D)
        seg_start = starts[:-dr, c_lo:c_hi] | starts[dr:, c_lo + dc : c_hi + dc]
        seg_start[:, 0] = True
        flat_start = np.flatnonzero(seg_start.ravel())
        any_open = np.logical_or.reduceat(open_.ravel(), flat_start)
        lefts.append(top.ravel()[flat_start][any_open])
        rights.append(bottom.ravel()[flat_start][any_open])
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
