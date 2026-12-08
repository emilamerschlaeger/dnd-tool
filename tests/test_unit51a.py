"""Tests zu Plan 51a: Testlücken aus der Prüfung nach dem Bau zu Plan 47 (vision).

M1: kollineare Strecken mit krummen Gleitkommazahlen (Strahlziele Teilmenge, E-165).
N1: Wand der Länge null von (-0.0, y) nach (0.0, y) in ``open_ends``.
N6: schmale Karten mit Wänden in ``label_regions``."""

import math

import numpy as np
import pytest

from dnd_tool.core.scene import MASK_SCALE
from dnd_tool.core.walls import DOOR, WALL, Wall, open_ends
from dnd_tool.vision import segments as S
from dnd_tool.vision.polygon import visibility_polygon
from dnd_tool.vision.raster import polygon_mask
from test_unit47a import old_prepare
from test_unit47c import old_open_ends
from test_unit47d import assert_same as assert_same_labels

# --- M1 ---

# Beispiel aus der Prüfung (Karte 6000 x 6000, Lücke 11 px): nur die alte Fassung findet den
# Scheinschnittpunkt (3964.915587872, 1995.957429546)
REPORT_WALLS = [
    Wall("w1", 4151.971715791996, 1812.119702545268, 3944.131573658133, 2016.383843657214),
    Wall("w2", 3936.312563042508, 2024.0683240051787, 3275.034767148723, 2673.9684810578383),
]


def crooked_collinear(seed):
    """Zwei Strecken auf derselben schrägen Linie mit Lücke, ungerundet: der Nenner der
    Schnittformel ist nur Rundungsrauschen."""
    rng = np.random.default_rng(seed)
    angle = rng.uniform(0, math.pi)
    d = np.array([math.cos(angle), math.sin(angle)])
    origin = rng.uniform(1500, 4500, size=2)
    s = np.sort(rng.uniform(-1200, 1200, size=4))
    return [
        Wall("w1", *map(float, origin + s[0] * d), *map(float, origin + s[1] * d)),
        Wall("w2", *map(float, origin + s[2] * d), *map(float, origin + s[3] * d)),
    ]


def point_set(points):
    return {(float(x), float(y)) for x, y in points}


def walls_at(point, walls, tol=1e-6):
    """Richtungen (normiert) aller Wände, auf denen der Punkt liegt."""
    p = np.asarray(point)
    found = []
    for w in walls:
        a, b = np.array([w.x1, w.y1]), np.array([w.x2, w.y2])
        t = np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0.0, 1.0)
        if np.linalg.norm(p - (a + t * (b - a))) <= tol:
            found.append((b - a) / np.linalg.norm(b - a))
    return found


def only_collinear_noise(point, walls):
    """Der Punkt liegt auf mindestens einer Wand, und alle Wände dort sind parallel: kein
    echter Schnittpunkt zweier Wände, keine echte Ecke."""
    directions = walls_at(point, walls)
    if not directions:
        return False
    d0 = directions[0]
    return all(abs(d0[0] * d[1] - d0[1] * d[0]) < 1e-9 for d in directions)


def check_subset(walls, size, monkeypatch):
    """Gleiche Strecken, Ziele Teilmenge, jeder Endpunkt bleibt Ziel, fehlende Ziele sind
    keine Endpunkte und keine echten Schnittpunkte. Rückgabe: neue, alte Fassung, Zahl der
    fehlenden Ziele."""
    new = S.prepare(walls, size, size)
    old = old_prepare(walls, size, size, monkeypatch)
    for name in ("a", "b", "door1", "door2", "is_border"):
        assert getattr(new, name).tobytes() == getattr(old, name).tobytes(), name
    new_t, old_t = point_set(new.targets), point_set(old.targets)
    assert new_t <= old_t
    # Ziele sind auf 9 Stellen gerundet (prepare)
    ends = point_set(np.round(np.concatenate([new.a, new.b]), 9))
    assert ends <= new_t
    missing = old_t - new_t
    for point in missing:
        assert point not in ends
        assert only_collinear_noise(point, walls), point
    return new, old, len(missing)


def test_m1_real_crossing_stays_target(monkeypatch):
    """Beispiel der Prüfung plus eine Wand, die beide kreuzt: Der echte Schnittpunkt bleibt
    Ziel, nur der Scheinschnittpunkt fällt weg."""
    walls = [*REPORT_WALLS, Wall("x", 3500.0, 1900.0, 4100.0, 2700.0)]
    new, _, missing = check_subset(walls, 6000, monkeypatch)
    assert missing == 1
    crossings = [p for p in point_set(new.targets) if len(walls_at(p, walls)) >= 2]
    assert crossings  # die Kreuzung ist da


def test_m1_report_example_subset_and_same_mask(monkeypatch):
    new, old, missing = check_subset(REPORT_WALLS, 6000, monkeypatch)
    assert missing == 1  # die Lage zeigt die Abweichung wirklich
    rng = np.random.default_rng(51)
    blocking = np.ones(len(new.a), bool)
    for origin in rng.uniform(3000, 5000, size=(40, 2)):
        o = (float(origin[0]), float(origin[1]))
        m_new = polygon_mask(visibility_polygon(o, new, blocking, group_size=None), 6000, 6000)
        m_old = polygon_mask(visibility_polygon(o, old, blocking, group_size=None), 6000, 6000)
        assert np.array_equal(m_new, m_old), o


def test_m1_crooked_collinear_always_subset(monkeypatch):
    """3000 Lagen wie in der Prüfung: immer Teilmenge, einige Lagen weichen wirklich ab."""
    differing = 0
    for seed in range(3000):
        _, _, missing = check_subset(crooked_collinear(seed), 6000, monkeypatch)
        differing += missing > 0
    assert differing >= 1


# --- N1 ---


@pytest.mark.parametrize(
    "walls",
    [
        [Wall("z", -0.0, 50.0, 0.0, 50.0)],
        [Wall("z", 0.0, 50.0, -0.0, 50.0)],
        [Wall("z", 70.0, -0.0, 70.0, 0.0)],
        [Wall("z", -0.0, -0.0, 0.0, 0.0), Wall("a", 300.0, 300.0, 600.0, 300.0)],
    ],
)
def test_n1_zero_length_wall_with_signed_zero(walls):
    """-0.0 und 0.0 sind derselbe Punkt: Die Wand der Länge null hat kein offenes Ende,
    gleich der Fassung vor 47c."""
    result = open_ends(walls)
    assert result == old_open_ends(walls)
    assert all(not math.isclose(x + y, walls[0].x1 + walls[0].y1) for x, y in result)


# --- N6 ---


def narrow_walls(rng, width, height, n):
    """Waagerechte, senkrechte und schräge Wände, auch über den Rand, einige Türen."""
    walls = []
    for k in range(n):
        x1, y1 = rng.uniform(-5, width + 5), rng.uniform(-5, height + 5)
        shape = rng.random()
        if shape < 0.4:
            x2, y2 = x1 + rng.uniform(-60, 60), y1
        elif shape < 0.8:
            x2, y2 = x1, y1 + rng.uniform(-60, 60)
        else:
            x2, y2 = x1 + rng.uniform(-30, 30), y1 + rng.uniform(-30, 30)
        kind = DOOR if rng.random() < 0.15 else WALL
        walls.append(Wall(f"w{k}", float(x1), float(y1), float(x2), float(y2), kind))
    return walls


@pytest.mark.parametrize("seed", range(20))
@pytest.mark.parametrize("cells", [1, 2, 3])
@pytest.mark.parametrize("tall", [False, True])
def test_n6_narrow_maps_with_walls(seed, cells, tall):
    """1 bis 3 Zellen breit oder hoch, Seite auch kein Vielfaches der Zelle."""
    rng = np.random.default_rng(seed)
    side = cells * MASK_SCALE - int(rng.integers(0, MASK_SCALE))
    width, height = (side, 400) if tall else (400, side)
    walls = narrow_walls(rng, width, height, int(rng.integers(1, 15)))
    assert_same_labels(S.prepare(walls, width, height))
