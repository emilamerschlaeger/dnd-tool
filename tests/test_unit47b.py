"""Tests für Plan 47b (B4 der Analyse 1): Die Maske "nah an einer Wand" der immer
sperrenden Strecken wird einmal je Wandform gerechnet, je Türzustand kommen nur die
türabhängigen Strecken dazu. Pflicht ist Bitgleichheit mit der Maske über alle sperrenden
Strecken, wie sie vor Plan 47b gerechnet wurde."""

import dataclasses
import math
import time

import numpy as np
import pytest

from dnd_tool.core.walls import DOOR, WALL, Wall
from dnd_tool.vision import party
from dnd_tool.vision.party import VisionCache
from dnd_tool.vision.raster import near_wall_mask


def reference_near(cache: VisionCache) -> np.ndarray:
    """Fassung vor Plan 47b: eine Maske über alle sperrenden Strecken ohne Kartenrand."""
    prepared = cache._prepared
    walls_only = cache._blocking & ~prepared.is_border
    return near_wall_mask(prepared.a[walls_only], prepared.b[walls_only], cache.width, cache.height)


def town_with_doors(pieces, width, height, seed, door_every=25):
    """Test-Stadt wie in test_vision.py, jedes ``door_every``-te Stück eine Tür."""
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
            n = len(walls)
            kind = DOOR if n % door_every == 0 else WALL
            walls.append(Wall(f"w{n}", *pts[i], *pts[(i + 1) % sides], kind, False))
            if len(walls) >= pieces:
                break
    return walls


def grid_rooms(seed, width=1200, height=900, n=300):
    """Raster-Räume mit Türen, Spalten bis 1,5 px (Verbindungsstücke zwischen Tür und Wand)
    und Wänden über den Kartenrand."""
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
        kind = DOOR if rng.random() < 0.15 else WALL
        walls.append(Wall(f"w{k}", x1, y1, x2, y2, kind, False))
    return walls


def with_open(walls, open_ids):
    return [dataclasses.replace(w, open=w.id in open_ids) if w.is_door else w for w in walls]


def door_states(walls, rng, count):
    doors = [w.id for w in walls if w.is_door]
    states = [set(), set(doors)]
    for _ in range(count):
        states.append({d for d in doors if rng.random() < 0.5})
    return states


@pytest.mark.parametrize("seed", range(12))
def test_b4_grid_rooms_bit_identical(seed):
    walls = grid_rooms(seed)
    cache = VisionCache(1200, 900)
    rng = np.random.default_rng(seed)
    for state in door_states(walls, rng, 8):
        cache._update_walls(with_open(walls, state))
        assert np.array_equal(cache.near, reference_near(cache))


@pytest.mark.parametrize(("width", "height", "seed"), [(4800, 4000, 1), (5800, 5800, 2)])
def test_b4_town_bit_identical(width, height, seed):
    walls = town_with_doors(1000, width, height, seed)
    cache = VisionCache(width, height)
    rng = np.random.default_rng(seed)
    for state in door_states(walls, rng, 10):
        cache._update_walls(with_open(walls, state))
        assert np.array_equal(cache.near, reference_near(cache))


def test_b4_without_doors_and_only_doors():
    for walls in (
        [Wall("a", 10, 10, 200, 10), Wall("b", 200, 10, 200, 150)],
        [Wall("d", 10, 10, 200, 10, DOOR, False), Wall("e", 200, 10.5, 200, 150, DOOR, True)],
        [],
    ):
        cache = VisionCache(300, 200)
        cache._update_walls(walls)
        assert np.array_equal(cache.near, reference_near(cache))


def test_b4_fixed_part_renewed_after_wall_change():
    """Neue Wandform: Der feste Teil wird neu gerechnet, die alte Wand verschwindet."""
    cache = VisionCache(600, 400)
    first = [Wall("a", 50, 50, 550, 50), Wall("d", 50, 200, 550, 200, DOOR, False)]
    cache._update_walls(first)
    moved = [Wall("a", 50, 300, 550, 300), Wall("d", 50, 200, 550, 200, DOOR, False)]
    cache._update_walls(moved)
    assert np.array_equal(cache.near, reference_near(cache))
    row_old = int(50 / 400 * cache.near.shape[0])
    assert not cache.near[row_old].any()


def test_b4_door_toggle_draws_only_door_dependent_segments(monkeypatch):
    """Türklick zeichnet nur noch Tür-Strecken und ihre Verbindungsstücke."""
    walls = town_with_doors(1000, 4800, 4000, seed=3)
    cache = VisionCache(4800, 4000)
    cache._update_walls(walls)
    drawn = []
    real = party.near_wall_mask

    def counting(a, b, width, height):
        drawn.append(len(a))
        return real(a, b, width, height)

    monkeypatch.setattr(party, "near_wall_mask", counting)
    door = next(w.id for w in walls if w.is_door)
    cache._update_walls(with_open(walls, {door}))
    assert len(drawn) == 1
    assert 0 < drawn[0] < 200  # 40 Türen samt Verbindungsstücken, nicht etwa 2000 Strecken
    assert np.array_equal(cache.near, reference_near(cache))


def test_b4_door_toggle_fast():
    """Türzustand wechseln, vorher etwa 22 ms für die Maske (Analyse 1). Bestes von fünf."""
    walls = town_with_doors(1000, 4800, 4000, seed=7)
    cache = VisionCache(4800, 4000)
    cache._update_walls(walls)
    doors = [w.id for w in walls if w.is_door]
    best = math.inf
    for k in range(5):
        state = with_open(walls, set(doors[: k + 1]))
        start = time.perf_counter()
        cache._update_walls(state)
        best = min(best, (time.perf_counter() - start) * 1000)
    print(f"Türwechsel: {best:.1f} ms")
    assert best <= 8, best
