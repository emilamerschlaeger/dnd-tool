"""Tests für Einheit 27e: Winkelfilter der Strahlprüfung (F2, E-096).

Zwei Kriterien:
- Bitgleichheit: ``visibility_polygon`` mit Filter gleich ohne Filter (``np.array_equal``).
- Konservativität je Paar: Trifft ``ray_hits`` einen Strahl mit einer einzelnen Strecke,
  ist die Strecke Kandidat der Gruppe dieses Strahls. Das prüft alle Treffer, nicht nur
  den vordersten (Prüfbefund H2).
Gruppengröße 1 und 2 machen jeden Strahl zum Randstrahl einer Gruppe.
"""

import math
import time

import numpy as np
import pytest
from tests.test_vision import town

from dnd_tool.core.walls import DOOR, Wall
from dnd_tool.vision.polygon import (
    ARC_PAD,
    GROUP_SIZE,
    NEAR_ORIGIN,
    candidate_groups,
    ray_angles,
    ray_hits,
    visibility_polygon,
)
from dnd_tool.vision.segments import EPS, prepare

GROUP_SIZES = (1, 2, GROUP_SIZE)


def W(wall_id, x1, y1, x2, y2, door=False, is_open=False):  # noqa: N802
    return Wall(wall_id, x1, y1, x2, y2, DOOR if door else "wall", is_open)


def blocking_for(prepared, walls):
    return prepared.blocking([w.id for w in walls if w.is_door and w.open])


def assert_bit_equal(walls, origin, width, height, sizes=GROUP_SIZES):
    prepared = prepare(walls, width, height)
    blocking = blocking_for(prepared, walls)
    expected = visibility_polygon(origin, prepared, blocking, group_size=None)
    for size in sizes:
        got = visibility_polygon(origin, prepared, blocking, group_size=size)
        assert np.array_equal(got, expected), (origin, size)


def assert_conservative(walls, origin, width, height, sizes=GROUP_SIZES):
    """Jedes treffende Paar aus Strahl und Strecke ist Kandidat (H2). Gibt die Zahl der
    geprüften Treffer zurück, damit Tests sehen, dass wirklich etwas geprüft wurde."""
    prepared = prepare(walls, width, height)
    blocking = blocking_for(prepared, walls)
    a, b = prepared.a[blocking], prepared.b[blocking]
    angles = ray_angles(origin, prepared.targets)
    directions = np.stack([np.cos(angles), np.sin(angles)], axis=1)
    # hits[i, j]: Strahl i trifft Strecke j allein
    hits = np.stack(
        [
            np.isfinite(ray_hits(origin, directions, a[j : j + 1], b[j : j + 1]))
            for j in range(len(a))
        ],
        axis=1,
    )
    for size in sizes:
        groups = candidate_groups(origin, angles, a, b, size)
        allowed = np.zeros_like(hits)
        for g, index in enumerate(groups):
            allowed[g * size : (g + 1) * size, index] = True
        missing = np.argwhere(hits & ~allowed)
        assert len(missing) == 0, (origin, size, missing[:5].tolist())
    return int(hits.sum())


def random_scene(rng, width, height, count):
    """Zufällige Wände, ein Teil davon Türen (offen oder zu), dazu Wände, die an Türen
    stoßen (Verbindungsstücke an Türen, M2)."""
    walls = []
    for i in range(count):
        x, y = rng.uniform(5, width - 5), rng.uniform(5, height - 5)
        angle, length = rng.uniform(0, 2 * math.pi), rng.uniform(5, 150)
        door = rng.random() < 0.3
        walls.append(
            W(
                f"r{i}",
                x,
                y,
                x + length * math.cos(angle),
                y + length * math.sin(angle),
                door=door,
                is_open=door and rng.random() < 0.5,
            )
        )
        if door:  # Wand, die knapp vor dem Türende endet
            ex, ey = walls[-1].x2, walls[-1].y2
            walls.append(W(f"s{i}", ex + rng.uniform(0.2, 2), ey, ex + 40, ey + 30))
    return walls


def origins_for(rng, width, height, count):
    """Freie Ursprünge überall in der Karte, nicht nur solche, die VisionCache wählt."""
    return [(rng.uniform(0, width), rng.uniform(0, height)) for _ in range(count)]


# --- Zufallsszenen ---


@pytest.mark.parametrize("seed", range(200))
def test_bit_equal_on_small_random_scenes(seed):
    rng = np.random.default_rng(1000 + seed)
    width, height = 400, 300
    walls = random_scene(rng, width, height, int(rng.integers(3, 15)))
    for origin in origins_for(rng, width, height, 3):
        assert_bit_equal(walls, origin, width, height)


@pytest.mark.parametrize("seed", range(40))
def test_conservative_on_small_random_scenes(seed):
    rng = np.random.default_rng(5000 + seed)
    width, height = 400, 300
    walls = random_scene(rng, width, height, int(rng.integers(3, 12)))
    checked = 0
    for origin in origins_for(rng, width, height, 3):
        checked += assert_conservative(walls, origin, width, height)
    assert checked > 0


@pytest.mark.parametrize("pieces", [1000, 1500])
def test_bit_equal_in_town(pieces):
    width, height = 4800, 4000
    walls = town(pieces, width, height)
    prepared = prepare(walls, width, height)
    blocking = blocking_for(prepared, walls)
    rng = np.random.default_rng(pieces)
    for origin in origins_for(rng, width, height, 20):
        expected = visibility_polygon(origin, prepared, blocking, group_size=None)
        got = visibility_polygon(origin, prepared, blocking)
        assert np.array_equal(got, expected), origin


def test_doors_open_and_closed_bit_equal():
    """Auswahl rechnet auf den nach Türzustand gefilterten Strecken (M2)."""
    width, height = 400, 300
    base = [
        W("w1", 50, 100, 180, 100),
        W("d", 180, 100, 220, 100, door=True),
        W("w2", 220, 100, 350, 100),
        W("w3", 221, 100.5, 221, 250),  # stößt knapp an die Tür: Verbindungsstück
        W("d2", 100, 200, 100, 260, door=True),
    ]
    for open1 in (False, True):
        for open2 in (False, True):
            walls = [
                *base[:1],
                W("d", 180, 100, 220, 100, door=True, is_open=open1),
                *base[2:4],
                W("d2", 100, 200, 100, 260, door=True, is_open=open2),
            ]
            for origin in [(200, 50), (200, 150), (60, 230), (300, 280)]:
                assert_bit_equal(walls, origin, width, height)
                assert assert_conservative(walls, origin, width, height) > 0


# --- Naht bei ±180 Grad (H1) ---


def test_endpoint_exactly_at_pi_and_wall_across_negative_axis():
    origin = (300.0, 150.0)
    walls = [
        W("left", 100, 150, 100, 60),  # Endpunkt genau links auf Höhe des Ursprungs: π
        W("across", 50, 120, 50, 180),  # kreuzt die negative x-Achse
        W("below", 150, 170, 20, 170),
        # Endpunkt knapp unter der Achse: Winkel −π + 5,6e-7, Nebenstrahl unter −π
        W("low", 120, 149.9999, 120, 140),
    ]
    angles = ray_angles(origin, prepare(walls, 400, 300).targets)
    assert angles.max() > math.pi and angles.min() < -math.pi  # Nebenstrahlen über ±π
    assert_bit_equal(walls, origin, 400, 300)
    assert assert_conservative(walls, origin, 400, 300) > 0


def test_side_ray_beyond_pi_hits_wall_just_below_the_axis():
    """Ziel bei π − 5e-6: Sein Nebenstrahl π + 5e-6 zeigt knapp unter die negative
    x-Achse und trifft dort zuerst die Wand ``below``. Ohne die Kopien um ±2π fiele sie
    für diesen Strahl weg (Leck genau links vom Ursprung)."""
    origin = (300.0, 150.0)
    walls = [
        W("above", 100, 150.001, 100, 250),  # Ziel bei π − 5e-6
        W("below", 50, 149.999, 50, 50),  # Oberkante bei −π + 4e-6
    ]
    assert_bit_equal(walls, origin, 400, 300)
    assert assert_conservative(walls, origin, 400, 300) > 0
    prepared = prepare(walls, 400, 300)
    poly = visibility_polygon(origin, prepared, blocking_for(prepared, walls))
    angles = ray_angles(origin, prepared.targets)
    # Der Strahl über π endet an der Wand bei x = 50, nicht erst am Kartenrand
    beyond = np.flatnonzero((angles > math.pi) & (angles < math.pi + 1e-5))
    assert len(beyond) > 0
    assert np.all(np.abs(poly[beyond, 0] - 50) < 1e-6)


# --- Nahbereich und direkte Aufrufe (M1, N1) ---


@pytest.mark.parametrize("gap", [0.0, 1e-9, 1e-4, 0.9 * NEAR_ORIGIN, 1.1 * NEAR_ORIGIN, 0.5])
def test_origin_close_to_wall(gap):
    walls = [W("w", 100, 50, 300, 50), W("v", 200, 120, 200, 250)]
    for origin in [(200, 50 + gap), (200 - gap, 180), (100, 50 + gap), (300 + gap, 50)]:
        assert_bit_equal(walls, origin, 400, 300)
        assert_conservative(walls, origin, 400, 300)


@pytest.mark.parametrize(
    "origin",
    [(100, 50), (200, 50), (0, 150), (400, 150), (0, 0), (-50, 150), (450, 400)],
    ids=["endpunkt", "innen", "rand_links", "rand_rechts", "ecke", "aussen", "aussen_ecke"],
)
def test_origin_on_wall_edge_or_outside(origin):
    walls = [W("w", 100, 50, 300, 50), W("v", 200, 120, 200, 250)]
    assert_bit_equal(walls, origin, 400, 300)
    assert_conservative(walls, origin, 400, 300)


@pytest.mark.parametrize("seed", range(4))
def test_origin_few_ulps_beside_wall_line(seed):
    """Ursprung wenige ulp neben der Linie einer Wand, zwischen ihren Enden: Der Bogen ist
    bis auf Rundung π, der kürzere Bogen kann falsch gewählt werden. Abgesichert durch
    WIDE_ARC und NEAR_ORIGIN, jede Regel allein reicht (Sabotage-Gegenprobe 27e: ohne
    beide gingen in etwa 3 Prozent der Fälle Treffer verloren)."""
    rng = np.random.default_rng(700 + seed)
    for _ in range(150):
        y = rng.uniform(20, 280)
        x1, x2 = rng.uniform(10, 150), rng.uniform(250, 390)
        slope = rng.choice([0.0, rng.uniform(-0.5, 0.5)])
        walls = [W("w", x1, y, x2, y + slope * (x2 - x1))]
        ox = rng.uniform(x1 + 1, x2 - 1)
        oy = y + slope * (ox - x1)
        steps = int(rng.integers(-6, 7))
        for _ in range(abs(steps)):
            oy = np.nextafter(oy, np.inf if steps > 0 else -np.inf)
        assert_conservative(walls, (ox, float(oy)), 400, 300, sizes=(1,))


def test_closed_comparison_at_group_edge():
    """Strahl genau auf der gepolsterten Grenze des Winkelbereichs: Die Strecke bleibt
    Kandidat (Vergleiche geschlossen, E-096). Grenze mit denselben numpy-Schritten wie in
    ``candidate_groups`` gerechnet."""
    origin = (200.0, 150.0)
    a, b = np.array([[300.0, 100.0]]), np.array([[300.0, 200.0]])
    rel_a, rel_b = a - np.array(origin), b - np.array(origin)
    ang_a = np.arctan2(rel_a[:, 1], rel_a[:, 0])
    r_a, r_b = np.hypot(rel_a[:, 0], rel_a[:, 1]), np.hypot(rel_b[:, 0], rel_b[:, 1])
    low_edge = ang_a - (ARC_PAD + EPS / np.minimum(r_a, r_b))
    ang_b = np.arctan2(rel_b[:, 1], rel_b[:, 0])
    span = np.mod(ang_b - ang_a, 2 * np.pi)
    high_edge = ang_a + span + (ARC_PAD + EPS / np.minimum(r_a, r_b))
    for edge in (low_edge, high_edge):
        groups = candidate_groups(origin, edge, a, b, 1)
        assert groups[0].tolist() == [0]
        below = np.nextafter(edge, -np.inf) if edge is low_edge else np.nextafter(edge, np.inf)
        assert candidate_groups(origin, below, a, b, 1)[0].tolist() == []


def test_empty_groups_do_not_crash():
    """Keine sperrende Strecke: jede Gruppe leer, kein Fehler, alle Strahlen inf -> 0 (N1)."""
    walls = [W("w", 100, 50, 300, 50)]
    prepared = prepare(walls, 400, 300)
    blocking = np.zeros(len(prepared.a), dtype=bool)
    poly = visibility_polygon((200, 150), prepared, blocking)
    assert np.all(poly == (200, 150))
    groups = candidate_groups(
        (200, 150), np.array([0.0, 0.1]), np.zeros((0, 2)), np.zeros((0, 2)), 1
    )
    assert [len(g) for g in groups] == [0, 0]


def test_group_without_reachable_segment_stays_empty():
    """Strahlen nach rechts, einzige Strecke links: Die Gruppe hat keinen Kandidaten."""
    a, b = np.array([[50.0, 100.0]]), np.array([[50.0, 200.0]])
    groups = candidate_groups((200, 150), np.array([-0.1, 0.0, 0.1]), a, b, 3)
    assert len(groups) == 1 and len(groups[0]) == 0


# --- Besondere Strecken ---


def test_walls_pointing_at_origin_tiny_far_and_long_near():
    origin = (200.0, 150.0)
    walls = [
        W("ray1", 250, 150, 350, 150),  # zeigt genau auf den Ursprung
        W("ray2", 150, 100, 100, 50),  # Verlängerung trifft den Ursprung
        W("tiny", 380, 20, 380 + 1e-8, 20),  # 1e-8 px lang, weit weg
        W("long", 0.5, 152, 399.5, 152),  # über die ganze Karte, 2 px neben dem Ursprung
        W("long2", 0.5, 149.99, 399.5, 149.98),  # fast durch den Ursprung
    ]
    assert_bit_equal(walls, origin, 400, 300)
    assert assert_conservative(walls, origin, 400, 300) > 0


# --- Leistung (nur berichtet, Grenzen stehen in test_vision.py) ---


def test_report_group_sizes():
    width, height = 4800, 4000
    walls = town(1000, width, height)
    prepared = prepare(walls, width, height)
    blocking = blocking_for(prepared, walls)
    spots = [(1440, 1200), (3360, 1200), (1440, 2800), (3360, 2800)]
    lines = []
    for size in (64, 128, 256, None):
        for origin in spots:  # aufwärmen
            visibility_polygon(origin, prepared, blocking, group_size=size)
        start = time.perf_counter()
        for origin in spots:
            visibility_polygon(origin, prepared, blocking, group_size=size)
        lines.append(f"{size}: {(time.perf_counter() - start) * 1000 / len(spots):.1f} ms")
    print("Sicht je Figur, 1000 Stücke, Gruppengröße " + ", ".join(lines))
