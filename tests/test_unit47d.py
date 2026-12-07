"""Tests für Plan 47d (B11 der Analyse 1): Beschriftung der Lichtbereiche ohne große Kopien.
Pflicht: ``label_regions`` liefert Byte für Byte dieselben Nummern wie die alte Fassung."""

import json
import math
from pathlib import Path

import numpy as np
import pytest

from dnd_tool.core.walls import DOOR, WALL, Wall
from dnd_tool.vision import areas as A
from dnd_tool.vision.raster import mask_shape
from dnd_tool.vision.segments import prepare

DATA = Path(__file__).parent / "data" / "b20_lagen.json"


def old_label_regions(prepared):
    """Fassung vor Plan 47d, wörtlich."""
    rows, cols = mask_shape(prepared.width, prepared.height)
    blocked = A.blocked_connections(prepared)
    starts = np.ones((rows, cols), dtype=bool)
    starts[:, 1:] = blocked[(0, 1)][:, :-1]
    run = np.cumsum(starts.ravel()).reshape(rows, cols) - 1
    count = int(run[-1, -1]) + 1 if run.size else 0
    lefts, rights = [], []
    for (dr, dc), mask in blocked.items():
        if dr == 0 or rows <= dr:
            continue
        c_lo, c_hi = max(0, -dc), cols - max(0, dc)
        if c_lo >= c_hi:
            continue
        top = run[:-dr, c_lo:c_hi]
        bottom = run[dr:, c_lo + dc : c_hi + dc]
        open_ = ~mask[:-dr, c_lo:c_hi]
        seg_start = starts[:-dr, c_lo:c_hi] | starts[dr:, c_lo + dc : c_hi + dc]
        seg_start[:, 0] = True
        flat_start = np.flatnonzero(seg_start.ravel())
        any_open = np.logical_or.reduceat(open_.ravel(), flat_start)
        lefts.append(top.ravel()[flat_start][any_open])
        rights.append(bottom.ravel()[flat_start][any_open])
    if lefts:
        parent = A._union(count, np.concatenate(lefts), np.concatenate(rights))
    else:
        parent = np.arange(count)
    return parent[run].astype(np.int32)


def assert_same(prepared):
    new, old = A.label_regions(prepared), old_label_regions(prepared)
    assert new.dtype == old.dtype
    assert new.shape == old.shape
    assert new.tobytes() == old.tobytes()
    return new


def town(pieces, width, height, seed):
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
    return walls


def grid_rooms(seed, width=1200, height=900, n=300):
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
            x2 += float(rng.uniform(-80, 80))
        kind = DOOR if rng.random() < 0.1 else WALL
        walls.append(Wall(f"w{k}", x1, y1, x2, y2, kind, bool(rng.random() < 0.5)))
    return walls


@pytest.mark.parametrize("seed", range(10))
def test_b11_grid_rooms_same_labels(seed):
    labels = assert_same(prepare(grid_rooms(seed), 1200, 900))
    assert len(np.unique(labels)) > 1  # Räume getrennt, der Test sieht etwas


@pytest.mark.parametrize(("width", "height", "seed"), [(4800, 4000, 7), (5800, 5800, 3)])
def test_b11_town_same_labels(width, height, seed):
    assert_same(prepare(town(1000, width, height, seed), width, height))


def test_b11_leak_layouts_same_labels():
    count = 0
    for entry in json.loads(DATA.read_text(encoding="utf-8")):
        walls = [
            Wall(i, x1, y1, x2, y2, kind, opened)
            for i, x1, y1, x2, y2, kind, opened in entry["walls"]
        ]
        assert_same(prepare(walls, entry["W"], entry["H"]))
        count += 1
    assert count == 20


@pytest.mark.parametrize(("width", "height"), [(1, 1), (3, 200), (200, 3), (7, 7), (13, 5)])
def test_b11_tiny_maps(width, height):
    """Schmale Karten: wenige Zeilen oder Spalten, Richtungen ohne gültige Spalten."""
    walls = [Wall("w", 0, height / 2, width, height / 2)] if width > 2 and height > 2 else []
    assert_same(prepare(walls, width, height))


def test_b11_empty_map():
    labels = assert_same(prepare([], 300, 200))
    assert (labels == 0).all()
