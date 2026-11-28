"""Bereiche für Lichtbereiche (F6, E-132 bis E-135). Nur ``core`` und numpy.

Jede Zelle der Fog-Maske gehört zur Seite ihrer Mitte, nach derselben Regel wie die Sicht
(Maskenpunkte über ihre Mitte). Zwei Nachbarzellen (4er-Nachbarschaft) sind verbunden,
wenn keine Wand und keine Tür (auch offen, E-132) die Strecke zwischen ihren Mitten
schneidet oder berührt. Dazu zählen die Verbindungsstücke der Sicht (Lücken bis
GAP_CLOSE). Es gibt keine Wandzellen (E-135).

Beschriftet werden alle Bereiche auf einmal, einmal je Wandform (M-a der zweiten Prüfung):
Läufe je Zeile (zusammenhängende Zellen ohne trennende Wand), Verbindungen zwischen den
Läufen benachbarter Zeilen, Vereinigung der Läufe. Ein Klick schlägt danach nur nach.
"""

from __future__ import annotations

import numpy as np

from dnd_tool.core.scene import MASK_SCALE
from dnd_tool.vision.raster import mask_shape
from dnd_tool.vision.segments import Prepared

# Toleranz für "berührt": eine Wand, die eine Zellmitte genau trifft, trennt
_EPS = 1e-9


def blocked_edges(prepared: Prepared) -> tuple[np.ndarray, np.ndarray]:
    """Getrennte Verbindungen. ``right[r, c]``: Zelle (r, c) ist von (r, c + 1) getrennt,
    ``down[r, c]``: Zelle (r, c) ist von (r + 1, c) getrennt. Alle Strecken außer dem
    Kartenrand, Türzustand egal (E-132)."""
    rows, cols = mask_shape(prepared.width, prepared.height)
    right = np.zeros((rows, max(cols - 1, 0)), dtype=bool)
    down = np.zeros((max(rows - 1, 0), cols), dtype=bool)
    keep = ~prepared.is_border
    a, b = prepared.a[keep], prepared.b[keep]
    _mark(a, b, right, rows, cols, horizontal=True)
    _mark(a, b, down, rows, cols, horizontal=False)
    return right, down


def _mark(a, b, out, rows, cols, horizontal: bool) -> None:
    """Markiert die Verbindungen, die eine Strecke schneidet oder berührt.

    Waagerechte Verbindungen liegen auf der Zeilenmitte y = (r + 0,5) · S zwischen den
    Spaltenmitten, senkrechte auf der Spaltenmitte x = (c + 0,5) · S. Für senkrechte
    Verbindungen werden die Achsen getauscht."""
    if out.size == 0 or len(a) == 0:
        return
    s = MASK_SCALE
    # u: Achse entlang der Verbindung, v: Achse der Linie (Zeile oder Spalte)
    if horizontal:
        au, av, bu, bv = a[:, 0], a[:, 1], b[:, 0], b[:, 1]
        lines, steps = rows, cols - 1
    else:
        au, av, bu, bv = a[:, 1], a[:, 0], b[:, 1], b[:, 0]
        lines, steps = cols, rows - 1
    v_lo, v_hi = np.minimum(av, bv), np.maximum(av, bv)
    first = np.maximum(np.ceil(v_lo / s - 0.5 - _EPS), 0).astype(np.int64)
    last = np.minimum(np.floor(v_hi / s - 0.5 + _EPS), lines - 1).astype(np.int64)
    counts = np.maximum(last - first + 1, 0)
    if int(counts.sum()) == 0:
        return
    seg = np.repeat(np.arange(len(a)), counts)
    offsets = np.arange(int(counts.sum())) - np.repeat(np.cumsum(counts) - counts, counts)
    line = first[seg] + offsets
    v = (line + 0.5) * s
    dv = bv[seg] - av[seg]
    flat = np.abs(dv) <= _EPS
    # Schnittpunkt der Strecke mit der Linie; flache Strecken liegen ganz auf ihr
    t = np.where(flat, 0.0, (v - av[seg]) / np.where(flat, 1.0, dv))
    u = au[seg] + t * (bu[seg] - au[seg])
    u_lo = np.where(flat, np.minimum(au[seg], bu[seg]), u)
    u_hi = np.where(flat, np.maximum(au[seg], bu[seg]), u)
    # Verbindung k liegt zwischen (k + 0,5) · S und (k + 1,5) · S: getrennt, wenn sich das
    # Stück der Strecke auf der Linie damit überschneidet (Berührung zählt)
    k_lo = np.maximum(np.ceil(u_lo / s - 1.5 - _EPS), 0).astype(np.int64)
    k_hi = np.minimum(np.floor(u_hi / s - 0.5 + _EPS), steps - 1).astype(np.int64)
    span = np.maximum(k_hi - k_lo + 1, 0)
    if int(span.sum()) == 0:
        return
    hit = np.repeat(np.arange(len(line)), span)
    k = k_lo[hit] + np.arange(int(span.sum())) - np.repeat(np.cumsum(span) - span, span)
    if horizontal:
        out[line[hit], k] = True
    else:
        out[k, line[hit]] = True


def label_regions(prepared: Prepared) -> np.ndarray:
    """Bereichsnummer je Zelle (int32). Zellen mit gleicher Nummer sind ohne Wand und Tür
    verbunden."""
    rows, cols = mask_shape(prepared.width, prepared.height)
    right, down = blocked_edges(prepared)
    # Läufe je Zeile: ein neuer Lauf beginnt in Spalte 0 und hinter jeder getrennten
    # Verbindung
    starts = np.ones((rows, cols), dtype=bool)
    starts[:, 1:] = right
    run = np.cumsum(starts.ravel()).reshape(rows, cols) - 1
    count = int(run[-1, -1]) + 1 if run.size else 0
    parent = np.arange(count)
    if rows > 1:
        top, bottom = run[:-1], run[1:]
        open_ = ~down
        # Abschnitte gleicher Paarung (Lauf oben, Lauf unten): Anfang, wo einer der beiden
        # Läufe beginnt. Je Abschnitt genügt eine offene Verbindung
        seg_start = starts[:-1] | starts[1:]
        flat_start = np.flatnonzero(seg_start.ravel())
        any_open = np.logical_or.reduceat(open_.ravel(), flat_start)
        pairs_top = top.ravel()[flat_start][any_open]
        pairs_bottom = bottom.ravel()[flat_start][any_open]
        parent = _union(count, pairs_top, pairs_bottom)
    labels = parent[run]
    return labels.astype(np.int32)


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
