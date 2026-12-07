"""Tests für Plan 47c (B21 der Analyse 1): Schlüssel der offenen Enden mit numpy. Pflicht:
dieselbe Liste wie die alte Fassung, gleiche Reihenfolge, gleiche Werte und Zahlentypen."""

import math
import time

import numpy as np
import pytest

from dnd_tool.core.walls import DOOR, GAP_CLOSE, LENGTH_EPS, WALL, Wall, WallIndex, open_ends


def old_open_ends(walls, width=None, height=None):
    """Fassung vor Plan 47c, wörtlich."""
    walls = list(walls)
    if not walls:
        return []

    def key(x, y):
        return (round(x / LENGTH_EPS), round(y / LENGTH_EPS))

    count = {}
    for w in walls:
        for point in ((w.x1, w.y1), (w.x2, w.y2)):
            count[key(*point)] = count.get(key(*point), 0) + 1
    index = WallIndex(walls)
    result = []
    for position, w in enumerate(walls):
        for point in ((w.x1, w.y1), (w.x2, w.y2)):
            if count[key(*point)] > 1:
                continue
            if width is not None and height is not None:
                x, y = point
                if min(x, y, width - x, height - y) <= GAP_CLOSE:
                    continue
            dist, _ = index._distances(*point)
            dist[position] = np.inf
            if float(dist.min()) > GAP_CLOSE:
                result.append(point)
    return result


def assert_same(walls, width=None, height=None):
    new, old = open_ends(walls, width, height), old_open_ends(walls, width, height)
    assert new == old
    assert [tuple(map(type, p)) for p in new] == [tuple(map(type, p)) for p in old]
    return new


def adversarial(seed, width=1200, height=900, n=300):
    rng = np.random.default_rng(seed)
    walls = []
    for k in range(n):
        x1 = float(rng.integers(-1, width // 50 + 2)) * 50
        y1 = float(rng.integers(-1, height // 50 + 2)) * 50
        if rng.random() < 0.5:
            x2, y2 = x1 + 50 * float(rng.integers(1, 4)), y1
        else:
            x2, y2 = x1, y1 + 50 * float(rng.integers(1, 4))
        if rng.random() < 0.3:
            x1 += float(rng.uniform(-1.5, 1.5))
        if rng.random() < 0.1:
            # knapp neben einem Endpunkt: gleicher oder anderer Schlüssel
            x2 += float(rng.choice([1e-7, 4.9e-7, 5e-7, 5.1e-7, 1.5e-6, -5e-7]))
        kind = DOOR if rng.random() < 0.08 else WALL
        walls.append(Wall(f"w{k}", x1, y1, x2, y2, kind, bool(rng.random() < 0.5)))
    return walls


def town(pieces, width, height, seed=7):
    rng = np.random.default_rng(seed)
    walls = []
    while len(walls) < pieces:
        cx, cy = rng.uniform(200, width - 200), rng.uniform(200, height - 200)
        sides = int(rng.integers(6, 14))
        angles = np.sort(rng.uniform(0, 2 * math.pi, sides))
        radii = rng.uniform(40, 160) * rng.uniform(0.7, 1.3, sides)
        pts = [
            (cx + r * math.cos(t), cy + r * math.sin(t)) for r, t in zip(radii, angles, strict=True)
        ]
        for i in range(sides):
            walls.append(Wall(f"w{len(walls)}", *pts[i], *pts[(i + 1) % sides]))
            if len(walls) >= pieces:
                break
        # offene Enden: einzelne Stücke ohne Anschluss
        if rng.random() < 0.3:
            walls.append(Wall(f"w{len(walls)}", cx, cy, cx + 30, cy + 7))
    return walls


@pytest.mark.parametrize("seed", range(30))
def test_b21_adversarial_same_list(seed):
    walls = adversarial(seed)
    assert_same(walls, 1200, 900)
    assert_same(walls)


@pytest.mark.parametrize("seed", [1, 7])
def test_b21_town_same_list(seed):
    walls = town(1000, 4800, 4000, seed)
    assert assert_same(walls, 4800, 4000)  # die Stadt hat offene Enden
    assert_same(walls)


def test_b21_half_way_keys_round_half_to_even():
    """Endpunkte genau auf halbem Rasterschritt: round() und np.round runden beide halb
    auf gerade, die Paare werden gleich zusammengelegt."""
    walls = []
    for k, base in enumerate((0.5, 1.5, 2.5, 3.5, 1000.5, 4095.5)):
        x = base * LENGTH_EPS + 100.0 * k
        walls.append(Wall(f"a{k}", x, 50.0, x + 40.0, 90.0))
        walls.append(Wall(f"b{k}", x + 0.6 * LENGTH_EPS, 50.0, x - 40.0, 10.0))
    assert_same(walls, 1000, 200)


def exact_offset(target: float) -> float:
    """Koordinate nahe 100 px, für die x / LENGTH_EPS im Gleitkomma genau auf ``target``
    hinter einem geraden Rasterschritt endet (0.5 heißt genau halb)."""
    n = round(100.0 / LENGTH_EPS)
    n -= n % 2
    for step in range(0, 2000, 2):
        x = (n + step + target) * LENGTH_EPS
        if x / LENGTH_EPS == n + step + target:
            return x
    raise AssertionError("keine passende Koordinate")


def test_b21_tiny_wall_across_rounding_boundary():
    """Nur hier entscheidet die Rundung: Eine winzige Wand allein, deren zwei Endpunkte
    knapp verschiedene Schlüssel haben. Gleicher Schlüssel: kein offenes Ende, sonst zwei.
    Genau halb rundet auf die gerade Zahl (wie round())."""
    for start, end in ((0.3, 0.9), (0.5, 0.9), (0.1, 0.45)):
        x1, x2 = exact_offset(start), exact_offset(end)
        walls = [Wall("t", x1, 50.0, x2, 50.0)]
        result = assert_same(walls, 400, 400)
        same_key = round(x1 / LENGTH_EPS) == round(x2 / LENGTH_EPS)
        assert len(result) == (0 if same_key else 2), (start, end)


def test_b21_negative_zero_and_tiny_negative():
    """-0.0 und winzige negative Werte haben den Schlüssel 0 wie 0.0."""
    walls = [
        Wall("a", 0.0, 0.0, 300.0, 300.0),
        Wall("b", -0.0, -0.0, 300.0, 0.0),
        Wall("c", -1e-7, 2e-7, 0.0, 300.0),
        Wall("d", -0.0, 500.0, 300.0, 500.0),
    ]
    assert_same(walls, 400, 600)
    assert_same(walls)


def test_b21_int_coordinates_keep_type():
    walls = [Wall("a", 10, 10, 100, 10), Wall("b", 100, 10, 100, 80), Wall("c", 300, 300, 350, 350)]
    result = assert_same(walls, 500, 500)
    assert result and all(isinstance(v, int) for point in result for v in point)


def test_b21_empty_and_single():
    assert_same([])
    assert_same([Wall("a", 10.0, 10.0, 50.0, 50.0)], 100, 100)


def test_b21_open_ends_fast():
    """1000 Wände vorher etwa 16 ms (Analyse 1). Bestes von fünf."""
    walls = town(1000, 4800, 4000)
    best = math.inf
    for _ in range(5):
        start = time.perf_counter()
        open_ends(walls, 4800, 4000)
        best = min(best, (time.perf_counter() - start) * 1000)
    print(f"open_ends 1000 Wände: {best:.1f} ms")
    assert best <= 8, best
