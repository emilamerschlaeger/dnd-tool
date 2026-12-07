"""Tests für Plan 47a (B1 der Analyse 1): Vorfilter über Begrenzungsrahmen in der
Wandvorbereitung. Pflicht ist Bitgleichheit: ``prepare`` liefert mit Vorfilter Byte für Byte
dasselbe ``Prepared`` wie die alte Fassung, die hier als Referenz steht."""

import json
import math
import time
from pathlib import Path

import numpy as np
import pytest

from dnd_tool.core.walls import DOOR, GAP_CLOSE, LENGTH_EPS, WALL, Wall
from dnd_tool.vision import segments as S

DATA = Path(__file__).parent / "data" / "b20_lagen.json"


# --- Alte Fassung vor Plan 47a, wörtlich, als Referenz ---


def old_connectors(a, b, door, width, height):
    count = len(a)
    if count == 0:
        return []
    ends = np.concatenate([a, b])
    owner = np.concatenate([np.arange(count), np.arange(count)])
    result = []
    chunk = 256
    for start in range(0, len(ends), chunk):
        points = ends[start : start + chunk]
        dist, foot = S._point_segment(points, a, b)
        shares = np.all(np.abs(a[None, :, :] - points[:, None, :]) <= LENGTH_EPS, axis=2) | np.all(
            np.abs(b[None, :, :] - points[:, None, :]) <= LENGTH_EPS, axis=2
        )
        near = (dist <= GAP_CLOSE) & ~shares
        for p_index, s_index in zip(*np.nonzero(near), strict=True):
            if dist[p_index, s_index] <= S.EPS:
                continue
            p = points[p_index]
            q = foot[p_index, s_index]
            result.append((p, q, door[owner[start + p_index]], door[s_index]))
    for p, own in zip(ends, owner, strict=True):
        x, y = float(p[0]), float(p[1])
        for qx, qy, gap in (
            (0.0, y, x),
            (float(width), y, width - x),
            (x, 0.0, y),
            (x, float(height), height - y),
        ):
            if S.EPS < gap <= GAP_CLOSE:
                result.append((p, np.array([qx, qy]), door[own], S.ALWAYS))
    return result


def old_intersections(a, b):
    count = len(a)
    found = []
    chunk = 256
    d = b - a
    for start in range(0, count, chunk):
        a1, d1 = a[start : start + chunk, None, :], d[start : start + chunk, None, :]
        a2, d2 = a[None, :, :], d[None, :, :]
        denom = d1[..., 0] * d2[..., 1] - d1[..., 1] * d2[..., 0]
        diff = a2 - a1
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (diff[..., 0] * d2[..., 1] - diff[..., 1] * d2[..., 0]) / denom
            u = (diff[..., 0] * d1[..., 1] - diff[..., 1] * d1[..., 0]) / denom
        ok = (np.abs(denom) > 1e-12) & (t >= 0) & (t <= 1) & (u >= 0) & (u <= 1)
        rows, cols = np.nonzero(ok)
        if len(rows):
            points = a1[rows, 0, :] + t[rows, cols][:, None] * d1[rows, 0, :]
            found.append(points)
    if not found:
        return np.zeros((0, 2))
    return np.concatenate(found)


def old_prepare(walls, width, height, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(S, "_connectors", old_connectors)
        m.setattr(S, "_intersections", old_intersections)
        return S.prepare(walls, width, height)


def assert_same(new, old):
    for name in ("a", "b", "door1", "door2", "targets", "is_border"):
        x, y = getattr(new, name), getattr(old, name)
        assert x.dtype == y.dtype, name
        assert x.shape == y.shape, name
        assert x.tobytes() == y.tobytes(), name
    assert new.door_ids == old.door_ids
    assert (new.width, new.height) == (old.width, old.height)


# --- Wandstände ---


def adversarial(seed, width=1200, height=900, n=400):
    """Raster-Räume wie in der Analyse: geteilte Endpunkte, T-Stöße, kollineare
    Überlappungen, Spalten 0 bis 1,5 px, Spalten um EPS und GAP_CLOSE, Türen, Wände über
    den Kartenrand."""
    rng = np.random.default_rng(seed)
    walls = []
    step = 50.0
    for k in range(n):
        x1 = float(rng.integers(-1, width // 50 + 2)) * step
        y1 = float(rng.integers(-1, height // 50 + 2)) * step
        if rng.random() < 0.5:
            x2, y2 = x1 + step * float(rng.integers(1, 4)), y1
        else:
            x2, y2 = x1, y1 + step * float(rng.integers(1, 4))
        if rng.random() < 0.3:
            x1 += float(rng.uniform(-1.5, 1.5))
            y1 += float(rng.choice([0.0, rng.uniform(-1.5, 1.5)]))
        if rng.random() < 0.1:
            x2 += float(rng.uniform(-80, 80))
        if rng.random() < 0.05:
            x1 += float(rng.choice([1e-10, 1e-7, 0.999999, 1.0, 1.000001]))
        kind = DOOR if rng.random() < 0.08 else WALL
        walls.append(Wall(f"w{k}", x1, y1, x2, y2, kind, bool(rng.random() < 0.5)))
    return walls


def town(pieces, width, height, seed=7):
    """Test-Stadt wie in test_vision.py."""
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


def collinear(seed, n=30):
    """Strecken hintereinander auf derselben schrägen Linie mit Lücken: Zähler und Nenner
    der Schnittformel sind dort nur Rundungsrauschen."""
    rng = np.random.default_rng(seed)
    angle = rng.uniform(0, math.pi)
    direction = np.array([math.cos(angle), math.sin(angle)])
    origin = rng.uniform(500, 4500, size=2)
    pos = np.sort(rng.uniform(-3000, 3000, size=2 * n)).reshape(n, 2)
    digits = int(rng.integers(0, 4))
    a = np.round(origin + pos[:, :1] * direction, digits)
    b = np.round(origin + pos[:, 1:] * direction, digits)
    return [
        Wall(f"w{i}", *map(float, a[i]), *map(float, b[i]))
        for i in range(n)
        if math.hypot(*(b[i] - a[i])) > 0.01
    ]


def near_parallel(seed, n=40):
    """Fast parallele, versetzte Strecken (gleiche Richtung, winzige Störung)."""
    rng = np.random.default_rng(seed)
    angle = rng.uniform(0, math.pi)
    d = np.array([math.cos(angle), math.sin(angle)]) * rng.uniform(1, 3000)
    a = np.round(rng.uniform(0, 5000, size=(n, 2)), int(rng.integers(0, 4)))
    b = a + d + rng.normal(scale=10.0 ** int(rng.integers(-15, -6)), size=(n, 2))
    return [Wall(f"w{i}", *map(float, a[i]), *map(float, b[i])) for i in range(n)]


def leak_layouts():
    """Die 20 Leck-Lagen aus Plan 44 (B-20)."""
    for entry in json.loads(DATA.read_text(encoding="utf-8")):
        walls = [
            Wall(i, x1, y1, x2, y2, kind, opened)
            for i, x1, y1, x2, y2, kind, opened in entry["walls"]
        ]
        yield entry["case"], walls, entry["W"], entry["H"]


@pytest.mark.parametrize("seed", range(40))
def test_b1_adversarial_bit_identical(seed, monkeypatch):
    walls = adversarial(seed)
    assert_same(S.prepare(walls, 1200, 900), old_prepare(walls, 1200, 900, monkeypatch))


@pytest.mark.parametrize(
    ("width", "height", "seed"),
    [(4800, 4000, 1), (4800, 4000, 2), (5800, 5800, 3), (5800, 5800, 4)],
)
def test_b1_town_bit_identical(width, height, seed, monkeypatch):
    walls = town(1000, width, height, seed=seed)
    assert_same(S.prepare(walls, width, height), old_prepare(walls, width, height, monkeypatch))


def test_b1_collinear_and_near_parallel_bit_identical(monkeypatch):
    for seed in range(60):
        for walls in (collinear(seed), near_parallel(seed)):
            assert_same(S.prepare(walls, 6000, 6000), old_prepare(walls, 6000, 6000, monkeypatch))


def test_b1_leak_layouts_bit_identical(monkeypatch):
    count = 0
    for case, walls, width, height in leak_layouts():
        new, old = S.prepare(walls, width, height), old_prepare(walls, width, height, monkeypatch)
        assert len(new.a) > len(walls), case  # Verbindungsstücke vorhanden
        assert_same(new, old)
        count += 1
    assert count == 20


def test_b1_gap_at_gap_close_keeps_connector(monkeypatch):
    """Spalt genau GAP_CLOSE und knapp darüber, waagerecht, senkrecht und schräg: der Rand
    des Rahmens darf kein Verbindungsstück abschneiden."""
    for gap in (GAP_CLOSE, GAP_CLOSE - 1e-9, GAP_CLOSE + 1e-9, 1e-9, 2e-9):
        for dx, dy in ((1.0, 0.0), (0.0, 1.0), (0.6, 0.8)):
            walls = [
                Wall("a", 100, 100, 200, 100),
                # T-Stoß: Endpunkt um gap über der Mitte von a
                Wall("b", 150, 100 + gap, 150, 300),
                # Ecke: Endpunkt um gap in Richtung (dx, dy) neben dem Ende von a
                Wall("c", 200 + gap * dx, 100 + gap * dy, 300, 250),
            ]
            assert_same(S.prepare(walls, 400, 400), old_prepare(walls, 400, 400, monkeypatch))


def test_b1_empty_and_single(monkeypatch):
    for walls in ([], [Wall("w", 1, 1, 50, 50)], [Wall("d", 0, 10, 0, 90, DOOR)]):
        assert_same(S.prepare(walls, 100, 100), old_prepare(walls, 100, 100, monkeypatch))


def test_b1_prepare_fast():
    """1000 Stücke vorher etwa 190 ms, 5000 etwa 3,8 s (Analyse 1). Bestes von drei."""
    for pieces, limit_ms in ((1000, 80), (5000, 900)):
        walls = town(pieces, 4800, 4000)
        best = math.inf
        for _ in range(3):
            start = time.perf_counter()
            S.prepare(walls, 4800, 4000)
            best = min(best, (time.perf_counter() - start) * 1000)
        print(f"prepare {pieces} Stücke: {best:.0f} ms")
        assert best <= limit_ms, (pieces, best)
