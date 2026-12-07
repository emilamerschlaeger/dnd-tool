"""Tests für Plan 44 (Analyse 2026-11, Paket 1b+): B-20, Querstriche der Verbindungsstücke in
der Beschriftung der Lichtbereiche (E-160, E-161).

Jeder Leckfall wird zweimal geprüft: mit Querstrichen dicht, ohne Querstriche undicht. Der
zweite Teil belegt, dass der Fall B-20 wirklich trifft (Prüfung zu 44, M1)."""

import json
import time
from pathlib import Path

import numpy as np
import pytest
from tests.test_vision import town

import dnd_tool.vision.areas as areas
from dnd_tool.core.scene import MASK_SCALE
from dnd_tool.core.walls import Wall
from dnd_tool.vision.raster import mask_shape
from dnd_tool.vision.segments import MICRO_REACH, prepare

S = MASK_SCALE
DATA = Path(__file__).parent / "data" / "b20_lagen.json"

# Feste Fälle (Analyse 2b und Prüfung zu 44): Wände, Kartenmaß, Zelle innen, Zelle außen
# (Zeile, Spalte), die ohne Querstriche dieselbe Nummer haben
FIXED = {
    # Springer, Lücke 1e-4, Ecke auf Zellmitte (Fall 2-231 der Analyse)
    "2-231": (
        [
            (10.0, 38.0, 7.026648617357493, 39.48667569132125),
            (7.026648617357493, 39.48667569132125, 0.3788343099375062, 42.81058284503125),
            (0.3788343099375062, 42.81058284503125, -14.0, 50.0),
            (-14.0, 50.0, -10.0, 58.0),
            (-10.0, 58.0, 13.9999105572809, 46.00004472135955),
            (14.0, 46.0, 10.0, 38.0),
        ],
        (36, 128),
        (11, 1),
        (25, 7),
    ),
    # 45 Grad, Zellmitte (50, 42) in der Lücke
    "5460": (
        [
            (50.000000070710676, 42.000000070710676, 65.64644660933601, 57.64644660933601),
            (65.64644660940672, 57.64644660940672, 88.7520194184068, 46.09366020490668),
            (89.64644660940672, 45.64644660940672, 74.0, 29.999999999999996),
            (73.64644660940672, 29.646446609406723, 50.31726700265666, 41.31103641278175),
        ],
        (140, 140),
        (8, 17),
        (0, 0),
    ),
    # Springer und 45 Grad, Lücke 2e-6
    "11314": (
        [
            (58.0, 42.0, 65.77639320225002, 26.447213595499957),
            (66.0, 26.0, 77.99999858578644, 14.000001414213562),
            (78.0, 14.0, 70.22360679774998, 29.552786404500043),
            (70.0, 30.0, 58.53033008588991, 41.46966991411009),
        ],
        (140, 140),
        (6, 17),
        (0, 0),
    ),
    # Lücke etwa 1e-9 an (66, 58)
    "13385": (
        [
            (50.0, 42.0, 65.9999999992929, 57.999999999292896),
            (66.0, 58.0, 98.0, 42.0),
            (98.0, 42.0, 82.35355339059328, 26.353553390593273),
            (82.0, 26.0, 50.89353276380891, 41.55323361809554),
        ],
        (140, 140),
        (7, 19),
        (0, 0),
    ),
    # Springer, Ecken verschoben, Zellmitte in der Lücke
    "13863": (
        [
            (46.22360679774998, 42.11180339887498, 61.77630375953092, 49.88815187976545),
            (61.77639320225002, 49.888196601125, 77.77639320225002, 17.88819660112501),
            (77.77639320225002, 17.88819660112501, 62.44721359549996, 10.223606797749978),
            (61.77639320225002, 9.88819660112501, 45.77639320225002, 41.888196601125),
        ],
        (140, 140),
        (3, 15),
        (0, 0),
    ),
}
FAR_WALL = Wall("fern", 3e8, 3e8, 3e8 + 10, 3e8)


def fixed_layout(name, far=False):
    segs, (width, height), inside, outside = FIXED[name]
    walls = [Wall(f"w{i}", *s) for i, s in enumerate(segs)]
    if far:
        walls.append(FAR_WALL)
    return prepare(walls, width, height), inside, outside


def random_layouts():
    """Leck-Lagen des Zufallstests der Analyse (Seeds 101 bis 606, ohne den Generatorfehler
    202-857), Zellen nahe den Kanten ausgenommen."""
    result = {}
    for entry in json.loads(DATA.read_text(encoding="utf-8")):
        walls = [
            Wall(i, x1, y1, x2, y2, kind, opened)
            for i, x1, y1, x2, y2, kind, opened in entry["walls"]
        ]
        result[entry["case"]] = (
            prepare(walls, entry["W"], entry["H"]),
            tuple(entry["inside"]),
            tuple(entry["outside"]),
        )
    return result


RANDOM = random_layouts()
ALL = {**{n: fixed_layout(n) for n in FIXED}, "11314-fern": fixed_layout("11314", True), **RANDOM}


def no_strokes(strokes, dr, dc):
    empty = np.zeros((0, 2))
    return empty, empty


@pytest.mark.parametrize("name", sorted(ALL))
def test_b20_closed_with_strokes(name):
    prepared, inside, outside = ALL[name]
    labels = areas.label_regions(prepared)
    assert labels[inside] != labels[outside]


@pytest.mark.parametrize("name", sorted(ALL))
def test_b20_leaks_without_strokes(name, monkeypatch):
    """Selbstprüfung: Ohne Querstriche ist jeder Fall undicht (Stand vor Plan 44)."""
    monkeypatch.setattr(areas, "_strokes_for", no_strokes)
    prepared, inside, outside = ALL[name]
    labels = areas.label_regions(prepared)
    assert labels[inside] == labels[outside]


def test_b20_far_wall_lengthens_strokes_like_extension():
    """Querstrich und Verlängerung der Verbindungsstücke nutzen dieselbe Reichweite, auch
    bei fernen Wänden (Prüfung zu 44, N5 und Prüfung zu 44b, N3)."""
    prepared, _, _ = fixed_layout("11314", far=True)
    _, _, strokes = areas._parts(prepared)
    expected = max(MICRO_REACH, 64 * np.finfo(float).eps * 2 * (3e8 + 10))
    assert strokes.reach == expected > MICRO_REACH
    assert np.allclose(np.hypot(strokes.half[:, 0], strokes.half[:, 1]), expected)


def test_b20_reach_without_vision_connectors():
    """Nur Mikro-Ecke (Lücke unter EPS, kein Verbindungsstück der Sicht): Querstrich da und
    so lang wie die Reichweite."""
    walls = [Wall("a", 10.0, 10.0, 30.0, 10.0), Wall("b", 30.0 + 1e-10, 10.0, 30.0, 30.0)]
    prepared = prepare(walls, 40, 40)
    _, _, strokes = areas._parts(prepared)
    assert len(strokes.mid) >= 1
    assert strokes.reach == MICRO_REACH


def test_b20_filter_keeps_only_nearly_parallel():
    """Ein Verbindungsstück von 0,5 px in Richtung (2, -1): Querstrich nur für den
    Springerzug (1, -2) in Zellen, nicht für die anderen Versätze."""
    unit = np.array([[2.0, -1.0]]) / np.sqrt(5)
    strokes = areas._Strokes(
        np.array([[10.0, 10.0]]),
        np.array([[1.0, 2.0]]) / np.sqrt(5) * MICRO_REACH,
        unit,
        np.array([0.5]),
        MICRO_REACH,
    )
    kept = {off: len(areas._strokes_for(strokes, *off)[0]) for off in areas.OFFSETS}
    assert kept == {off: int(off == (1, -2)) for off in areas.OFFSETS}


@pytest.mark.parametrize(("factor", "kept"), [(3.0, 1), (5.0, 0)])
def test_b20_filter_bound(factor, kept):
    """Schranke |sin| <= 4·reach/L (2·reach/L aus der Herleitung, Faktor 2 für Rundung):
    bei 3·reach/L behalten, bei 5·reach/L verworfen. Feste Lagen liegen alle bei sin unter
    1,6e-11 und können eine zu enge Schranke nicht zeigen (Prüfung zu 44b, M2)."""
    length = 0.01
    sin = factor * MICRO_REACH / length
    unit = np.array([[np.sqrt(1 - sin * sin), sin]])  # fast parallel zu (0, 1)
    strokes = areas._Strokes(
        np.array([[10.0, 10.0]]),
        np.array([[0.0, MICRO_REACH]]),
        unit,
        np.array([length]),
        MICRO_REACH,
    )
    assert len(areas._strokes_for(strokes, 0, 1)[0]) == kept


def test_b20_short_connectors_keep_all_strokes():
    """Mikro-Ecke mit Länge 1e-9: Schranke 4·reach/L über 1, Querstrich in jedem Versatz."""
    strokes = areas._Strokes(
        np.array([[10.0, 10.0]]),
        np.array([[0.0, MICRO_REACH]]),
        np.array([[1.0, 0.0]]),
        np.array([1e-9]),
        MICRO_REACH,
    )
    assert all(len(areas._strokes_for(strokes, *off)[0]) == 1 for off in areas.OFFSETS)


# --- Gleichheit mit ungefilterten Querstrichen (Prüfung zu 44b, H1) ---


def labels_full(prepared, with_strokes=True):
    """Vollständige Prüfung: jede Verbindung gegen jede Strecke mit ``cuts``, ohne
    Kandidatenauswahl, mit allen Querstrichen ungefiltert (Regel A aus E-160)."""
    rows, cols = mask_shape(prepared.width, prepared.height)
    a, b, strokes = areas._parts(prepared)
    if with_strokes:
        a = np.concatenate([a, strokes.mid - strokes.half])
        b = np.concatenate([b, strokes.mid + strokes.half])
    idx = np.arange(rows * cols).reshape(rows, cols)
    left, right = [], []
    for dr, dc in areas.OFFSETS:
        r, c = np.mgrid[0:rows, 0:cols]
        ok = (r + dr < rows) & (c + dc >= 0) & (c + dc < cols)
        r, c = r[ok], c[ok]
        open_ = np.ones(len(r), dtype=bool)
        for i in range(len(a)):
            open_ &= ~areas.cuts(
                (c + 0.5) * S,
                (r + 0.5) * S,
                (c + dc + 0.5) * S,
                (r + dr + 0.5) * S,
                np.full(len(r), a[i, 0]),
                np.full(len(r), a[i, 1]),
                np.full(len(r), b[i, 0]),
                np.full(len(r), b[i, 1]),
            )
        left.append(idx[r[open_], c[open_]])
        right.append(idx[r[open_] + dr, c[open_] + dc])
    parent = areas._union(rows * cols, np.concatenate(left), np.concatenate(right))
    return parent.reshape(rows, cols)


def same_partition(x, y):
    pairs = set(zip(x.ravel().tolist(), y.ravel().tolist(), strict=True))
    return len(pairs) == len(set(x.ravel().tolist())) == len(set(y.ravel().tolist()))


def test_b20_filter_changes_no_area_on_leak_layouts():
    """Auf allen Leck-Lagen: Beschriftung mit gefilterten Querstrichen gleich der
    vollständigen Prüfung mit allen Querstrichen. Selbstprüfung: Ohne Querstriche weicht die
    vollständige Prüfung auf jeder Lage ab, die Lagen treffen also die Querstriche."""
    for name, (prepared, _, _) in ALL.items():
        labels = areas.label_regions(prepared)
        assert same_partition(labels, labels_full(prepared)), name
        assert not same_partition(labels, labels_full(prepared, with_strokes=False)), name


# --- Laufzeit (Prüfung zu 44, H1) ---


def shortened(walls, gap):
    """Jede Wand an beiden Enden um ``gap`` gekürzt: viele Verbindungsstücke."""
    out = []
    for w in walls:
        dx, dy = w.x2 - w.x1, w.y2 - w.y1
        length = float(np.hypot(dx, dy))
        if length <= 2 * gap + 1:
            out.append(w)
            continue
        ux, uy = dx / length * gap, dy / length * gap
        out.append(Wall(w.id, w.x1 + ux, w.y1 + uy, w.x2 - ux, w.y2 - uy, w.kind, w.open))
    return out


def test_b20_town_with_gaps_under_limit():
    """E-138: Test-Stadt 5800 x 5800 mit 0,3-px-Lücken an allen Wandenden (rund 2000
    Verbindungsstücke) bleibt unter 200 ms."""
    size = 5800
    prepared = prepare(shortened(town(1000, size, size, seed=7), 0.3), size, size)
    best = float("inf")
    for _ in range(3):
        start = time.perf_counter()
        areas.label_regions(prepared)
        best = min(best, (time.perf_counter() - start) * 1000)
    print(f"Beschriftung Test-Stadt mit Lücken: {best:.0f} ms")
    assert best < 200
