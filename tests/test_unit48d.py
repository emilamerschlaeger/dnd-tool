"""Tests für Plan 48d (B7 der Analyse 1): ``polygon_mask`` rechnet Differenzen und Summe nur
im Rahmen des Polygons. Pflicht: gleiche Maske wie die alte Fassung."""

import math
import time

import numpy as np
import pytest

from dnd_tool.core.scene import MASK_SCALE
from dnd_tool.core.walls import Wall
from dnd_tool.vision import party, raster
from dnd_tool.vision.party import BRIGHT_NO_GRID, Figure, VisionCache
from dnd_tool.vision.raster import mask_shape


def old_polygon_mask(polygon, width, height):
    """Fassung vor Plan 48d, wörtlich."""
    rows, cols = mask_shape(width, height)
    mask = np.zeros((rows, cols), dtype=bool)
    if len(polygon) < 3:
        return mask
    s = MASK_SCALE
    x1, y1 = polygon[:, 0], polygon[:, 1]
    x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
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
    xa, xb, pair_row = xs[0::2], xs[1::2], row[0::2]
    c0 = np.clip(np.floor(xa / s - 0.5).astype(np.int64) + 1, 0, cols)
    c1 = np.clip(np.ceil(xb / s - 0.5).astype(np.int64) - 1, -1, cols - 1)
    good = c1 >= c0
    diff = np.zeros((rows, cols + 1), dtype=np.int32)
    np.add.at(diff, (pair_row[good], c0[good]), 1)
    np.add.at(diff, (pair_row[good], c1[good] + 1), -1)
    return np.cumsum(diff, axis=1)[:, :cols] > 0


def assert_same(polygon, width, height):
    new = raster.polygon_mask(polygon, width, height)
    old = old_polygon_mask(polygon, width, height)
    assert new.dtype == old.dtype and new.shape == old.shape
    assert np.array_equal(new, old)
    return new


def star(rng, width, height, spread=1.0):
    cx, cy = rng.uniform(-0.2 * width, 1.2 * width), rng.uniform(-0.2 * height, 1.2 * height)
    n = int(rng.integers(3, 80))
    angles = np.sort(rng.uniform(0, 2 * math.pi, n))
    radii = rng.uniform(5, 900 * spread, n)
    return np.stack([cx + radii * np.cos(angles), cy + radii * np.sin(angles)], axis=1)


@pytest.mark.parametrize("seed", range(40))
def test_b7_random_polygons_same(seed):
    """Sterne, auch über den Kartenrand und ganz außerhalb, Karten mit Rest am Rand."""
    rng = np.random.default_rng(seed)
    width, height = int(rng.integers(50, 3000)), int(rng.integers(50, 3000))
    for _ in range(5):
        assert_same(star(rng, width, height, rng.uniform(0.01, 2.0)), width, height)


def test_b7_degenerate_polygons_same():
    cases = [
        np.zeros((0, 2)),
        np.array([[10.0, 10.0], [50.0, 10.0]]),
        np.array([[10.0, 10.0], [50.0, 10.0], [90.0, 10.0]]),  # waagerecht, Fläche 0
        np.array([[10.0, 10.0], [10.0, 50.0], [10.0, 90.0]]),  # senkrecht, Fläche 0
        np.array([[0.0, 0.0], [400.0, 0.0], [400.0, 300.0], [0.0, 300.0]]),  # ganze Karte
        np.array([[-50.0, -50.0], [-10.0, -50.0], [-10.0, -10.0]]),  # ganz außerhalb
        np.array([[1.9, 1.9], [2.1, 1.9], [2.1, 2.1], [1.9, 2.1]]),  # kleiner als ein Punkt
        np.array([[2.0, 2.0], [6.0, 2.0], [6.0, 6.0], [2.0, 6.0]]),  # Kanten auf Mitten
        np.array([[396.0, 296.0], [500.0, 296.0], [500.0, 400.0]]),  # nur die Ecke
    ]
    for polygon in cases:
        assert_same(polygon, 400, 300)


def test_b7_real_sight_polygons_same(monkeypatch):
    """Echte Sichtpolygone aus einer Wandlage mit Räumen, abgefangen beim Aufruf aus der
    Sicht (party ruft polygon_mask je Figur)."""
    seen = []
    real = raster.polygon_mask

    def recording(polygon, width, height):
        seen.append((np.array(polygon, dtype=float), width, height))
        return real(polygon, width, height)

    monkeypatch.setattr(party, "polygon_mask", recording)
    walls = []
    for k in range(12):
        x, y = 100 + 300 * (k % 4), 100 + 300 * (k // 4)
        walls += [
            Wall(f"a{k}", x, y, x + 250, y),
            Wall(f"b{k}", x + 250, y, x + 250, y + 120),
            Wall(f"c{k}", x + 250, y + 170, x + 250, y + 250),
            Wall(f"d{k}", x + 250, y + 250, x, y + 250),
        ]
    cache = VisionCache(1300, 1000)
    rng = np.random.default_rng(3)
    figures = [
        Figure(
            f"f{k}", float(rng.uniform(0, 1300)), float(rng.uniform(0, 1000)), 40, True, None, None
        )
        for k in range(12)
    ]
    cache.compute(walls, figures, BRIGHT_NO_GRID)
    assert len(seen) >= 6
    for polygon, width, height in seen:
        assert_same(polygon, width, height)


def test_b7_equals_full_window():
    """Weiterhin gleich ``polygon_mask_window`` mit vollem Fenster (N2 zu Plan 33)."""
    rng = np.random.default_rng(11)
    rows, cols = mask_shape(900, 700)
    for _ in range(10):
        polygon = star(rng, 900, 700)
        full = raster.polygon_mask_window(polygon, 900, 700, (0, rows, 0, cols))
        assert np.array_equal(raster.polygon_mask(polygon, 900, 700), full)


def test_b7_small_polygon_on_large_map_fast():
    """Kleines Polygon auf 4800 x 4000: vorher etwa 4 ms (Summe über die ganze Karte)."""
    polygon = np.array([[2000.0, 2000.0], [2300.0, 2050.0], [2200.0, 2300.0], [1950.0, 2250.0]])
    best = math.inf
    for _ in range(10):
        start = time.perf_counter()
        raster.polygon_mask(polygon, 4800, 4000)
        best = min(best, (time.perf_counter() - start) * 1000)
    print(f"polygon_mask klein auf 4800 x 4000: {best:.2f} ms")
    assert best <= 1.5, best
