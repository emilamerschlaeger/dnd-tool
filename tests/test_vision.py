"""Tests für das Paket vision (Einheit 23, F2a, E-062 bis E-074). Ohne Qt."""

import ast
import math
import time
from pathlib import Path

import numpy as np
import pytest

from dnd_tool.core.scene import MASK_SCALE
from dnd_tool.core.walls import DOOR, Wall, open_ends
from dnd_tool.vision.footprint import (
    HALVED,
    HIDDEN,
    NO_ORIGIN,
    OUTSIDE,
    SEES,
    field_points,
    token_visible,
)
from dnd_tool.vision.party import Figure, VisionCache
from dnd_tool.vision.polygon import ray_hits
from dnd_tool.vision.raster import ON_WALL, mask_shape
from dnd_tool.vision.segments import prepare

VISION_DIR = Path(__file__).resolve().parents[1] / "src" / "dnd_tool" / "vision"
S = MASK_SCALE


def W(wall_id, x1, y1, x2, y2, door=False, is_open=False):  # noqa: N802
    return Wall(wall_id, x1, y1, x2, y2, DOOR if door else "wall", is_open)


def sight(walls, origin, width=400, height=300, diameter=40):
    cache = VisionCache(width, height)
    result = cache.compute(walls, [Figure("f", *origin, diameter, True)])
    return result.mask, result.figures["f"], cache


def seen(mask, x, y):
    """Ist der Maskenpunkt, in dem (x, y) liegt, sichtbar?"""
    return bool(mask[int(y // S), int(x // S)])


def centers(width, height):
    rows, cols = mask_shape(width, height)
    yy, xx = np.mgrid[0:rows, 0:cols]
    return (xx + 0.5) * S, (yy + 0.5) * S


# --- Modulregel ---


@pytest.mark.parametrize("path", sorted(VISION_DIR.glob("*.py")), ids=lambda p: p.name)
def test_vision_imports_only_core_and_numpy(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module]
        for name in names:
            assert not name.startswith(("PySide6", "shiboken", "dnd_tool.ui", "dnd_tool.storage"))
            if name.startswith("dnd_tool"):
                assert name.startswith(("dnd_tool.core", "dnd_tool.vision")), name


# --- Leck-Sammlung ---

ROOM = [
    W("a", 100, 100, 300, 100),
    W("b", 300, 100, 300, 250),
    W("c", 300, 250, 100, 250),
    W("d", 100, 250, 100, 100),
]


def test_closed_room_sees_exactly_inside():
    mask, vision, _ = sight(ROOM, (200, 175))
    assert vision.status == SEES
    xs, ys = centers(400, 300)
    inside = (xs > 100) & (xs < 300) & (ys > 100) & (ys < 250)
    assert (mask == inside).all()


def test_l_corner_hides_behind_corner():
    walls = [
        W("1", 50, 50, 250, 50),
        W("2", 250, 50, 250, 150),
        W("3", 250, 150, 150, 150),
        W("4", 150, 150, 150, 280),
        W("5", 150, 280, 50, 280),
        W("6", 50, 280, 50, 50),
    ]
    mask, _, _ = sight(walls, (220, 100))
    assert seen(mask, 100, 100) and not seen(mask, 200, 200)  # 200,200 liegt außerhalb
    # (100, 160): Linie kreuzt y = 150 bei x = 120, links am Wandende 150 vorbei
    assert seen(mask, 100, 160)
    # (100, 250): Linie kreuzt y = 150 bei x = 172, auf der Wand 3: verdeckt
    assert not seen(mask, 100, 250)


def test_ray_through_endpoint_blocks_behind_corner():
    """Strahl genau durch den Eckpunkt zweier Wände: dahinter nichts (im Zweifel blockieren)."""
    walls = [W("1", 100, 100, 200, 100), W("2", 100, 100, 100, 200)]
    mask, _, _ = sight(walls, (50, 50), diameter=10)
    for t in np.linspace(105, 290, 30):
        assert not seen(mask, t, t), t


def test_collinear_walls_block_like_one():
    walls = [W("1", 0, 150, 200, 150), W("2", 200, 150, 400, 150)]
    mask, _, _ = sight(walls, (200, 50))
    xs, ys = centers(400, 300)
    assert not mask[ys > 150].any()


def test_t_junction_without_split_is_closed():
    """Endpunkt genau im Inneren einer anderen Wand, ohne Teilung."""
    walls = [*ROOM, W("t", 200, 100, 200, 250)]  # Trennwand ohne gemeinsame Punkte
    mask, _, _ = sight(walls, (150, 175))
    assert seen(mask, 150, 120) and not seen(mask, 250, 175)


def test_crossing_without_shared_point():
    walls = [*ROOM, W("x1", 120, 110, 280, 240), W("x2", 120, 240, 280, 110)]
    mask, _, _ = sight(walls, (200, 230))  # unterer Keil des X
    assert seen(mask, 200, 220)
    assert not seen(mask, 200, 120)  # oberer Keil
    assert not seen(mask, 130, 175) and not seen(mask, 270, 175)  # Seiten-Keile


@pytest.mark.parametrize(("gap", "leaks"), [(0.3, False), (0.9, False), (1.5, True)])
def test_gap_at_corner(gap, leaks):
    walls = [
        W("a", 100, 100, 300, 100),
        W("b", 300, 100 + gap, 300, 250),  # Spalt an der Ecke oben rechts
        W("c", 300, 250, 100, 250),
        W("d", 100, 250, 100, 100),
    ]
    mask, _, _ = sight(walls, (120, 240), diameter=10)
    xs, ys = centers(400, 300)
    outside = (xs > 302) | (ys < 98)
    assert bool((mask & outside).any()) is leaks


def test_sharp_corner_gap_is_closed():
    """Befund H1 der ersten Prüfung: spitze Ecke mit 0,9 px Spalt."""
    tip = (380.0, 150.0)
    walls = [
        W("u", 20, 100, *tip),
        W("l", 20, 200, tip[0] - 0.9, tip[1] + 0.02),  # endet 0,9 px vor der Spitze
        W("back", 20, 100, 20, 200),
    ]
    mask, _, _ = sight(walls, (60, 150), width=400, height=300, diameter=10)
    xs, ys = centers(400, 300)
    beyond = xs > tip[0] + 1
    assert not (mask & beyond).any()


def test_closed_door_blocks_open_door_passes():
    walls = [
        W("a", 100, 100, 300, 100),
        W("b", 300, 100, 300, 150),
        W("t", 300, 150, 300, 200, door=True),
        W("c", 300, 200, 300, 250),
        W("d", 300, 250, 100, 250),
        W("e", 100, 250, 100, 100),
    ]
    mask, _, _ = sight(walls, (200, 175))
    assert not seen(mask, 350, 175)
    opened = [w if w.id != "t" else W("t", 300, 150, 300, 200, True, True) for w in walls]
    mask, _, _ = sight(opened, (200, 175))
    assert seen(mask, 350, 175)


def test_open_door_between_two_rooms():
    """Zwei Rechteck-Räume mit gemeinsamer Wand und offener Tür darin."""
    walls = [
        *ROOM[:1],
        W("b1", 300, 100, 300, 150),
        W("t", 300, 150, 300, 200, door=True, is_open=True),
        W("b2", 300, 200, 300, 250),
        *ROOM[2:],
        W("r1", 300, 100, 390, 100),
        W("r2", 390, 100, 390, 250),
        W("r3", 390, 250, 300, 250),
    ]
    mask, _, _ = sight(walls, (200, 175))
    assert seen(mask, 340, 175)  # durch die offene Tür
    assert not seen(mask, 395, 175)  # hinter dem zweiten Raum


def test_open_door_over_t_junction_keeps_gap_closed():
    """Prüfbefund H1 (E-073): Tür über einem T-Stoß, Trennwand 0,5 px neben dem Rahmen."""
    walls = [
        W("A", 0, 100, 100, 100),
        W("D", 100, 100, 130, 100, door=True, is_open=True),
        W("B", 130, 100, 400, 100),
        W("C", 100.5, 100, 100.5, 300),  # Trennwand unter der Tür
    ]
    mask, _, _ = sight(walls, (50, 200), diameter=10)
    xs, ys = centers(400, 300)
    assert not (mask & (ys < 100)).any()  # oben nichts: Spalt zwischen A und C ist zu
    assert not (mask & (xs > 102)).any()  # rechter Raum nichts


def test_connector_between_wall_and_door_blocks_when_door_open():
    """Prüfbefund H2 (E-073): Verbindungsstück Wand an Tür sperrt immer."""
    walls = [W("w", 0, 100, 99.5, 100), W("d", 100, 100, 200, 100, door=True)]
    prepared = prepare(walls, 400, 300)
    blocking = prepared.blocking(["d"])
    connectors = range(len(walls) + 4, len(prepared.a))
    assert connectors and all(blocking[i] for i in connectors)
    assert not blocking[1]  # die offene Tür selbst sperrt nicht


def test_wall_end_before_map_edge_is_closed():
    walls = [W("w", 0.5, 100, 400, 100)]
    prepared = prepare(walls, 400, 300)
    starts = prepared.a[len(walls) + 4 :]
    ends = prepared.b[len(walls) + 4 :]
    assert any(
        abs(e[0]) < 1e-12 and abs(s[0] - 0.5) < 1e-12 for s, e in zip(starts, ends, strict=True)
    )
    mask, _, _ = sight(walls, (10, 140), diameter=10)
    xs, ys = centers(400, 300)
    assert not (mask & (ys < 100)).any()
    assert open_ends(walls, 400, 300) == [(400, 100)] or open_ends(walls, 400, 300) == []


def test_open_ends_know_the_map_edge():
    walls = [W("w", 0.5, 100, 200, 100)]
    assert open_ends(walls) == [(0.5, 100), (200, 100)]  # ohne Kartengröße wie bisher
    assert open_ends(walls, 400, 300) == [(200, 100)]


def test_cell_size_70_wall_through_mask_centers():
    """Wand genau durch Maskenmitten (z. B. Gitter 70): Punkte auf der Wand nicht sichtbar."""
    walls = [W("w", 0, 142, 400, 142)]  # 142 = 35 * 4 + 2: Mittenzeile
    mask, _, _ = sight(walls, (200, 50))
    assert not mask[35].any() and not mask[36:].any()


# --- Referenz (gleiche Trefferprüfung, unabhängige Punkt-für-Punkt-Rechnung) ---


def reference(walls, origin, width, height):
    prepared = prepare(walls, width, height)
    blocking = prepared.blocking([w.id for w in walls if w.is_door and w.open])
    a, b = prepared.a[blocking], prepared.b[blocking]
    xs, ys = centers(width, height)
    pts = np.stack([xs.ravel(), ys.ravel()], axis=1)
    ox, oy = origin
    vec = pts - np.array([ox, oy])
    dist = np.hypot(vec[:, 0], vec[:, 1])
    dirs = vec / np.maximum(dist, 1e-12)[:, None]
    hit = ray_hits(origin, dirs, a, b)
    visible = hit > dist
    walls_only = blocking & ~prepared.is_border
    near = _near(pts, prepared.a[walls_only], prepared.b[walls_only])
    visible &= ~near
    return visible.reshape(xs.shape), prepared, pts


def _near(pts, a, b, limit=ON_WALL):
    if len(a) == 0:
        return np.zeros(len(pts), dtype=bool)
    d = b - a
    length2 = np.einsum("ij,ij->i", d, d)
    rel = pts[:, None, :] - a[None, :, :]
    t = np.clip(np.einsum("psk,sk->ps", rel, d) / np.maximum(length2, 1e-300), 0, 1)
    foot = a[None] + t[..., None] * d[None]
    return (np.hypot(*(pts[:, None, :] - foot).transpose(2, 0, 1)) <= limit).any(axis=1)


def _near_rays(pts, origin, targets, limit=S):
    """Punkte höchstens ``limit`` von einem Strahl Ursprung -> Ziel (Halbgerade)."""
    ox, oy = origin
    d = targets - np.array([ox, oy])
    d = d / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-12)[:, None]
    rel = pts[:, None, :] - np.array([ox, oy])
    along = np.einsum("psk,sk->ps", rel, d)
    perp = np.abs(rel[..., 0] * d[None, :, 1] - rel[..., 1] * d[None, :, 0])
    return ((along > 0) & (perp <= limit)).any(axis=1)


def random_walls(rng, width, height, count):
    walls = []
    for i in range(count):
        x, y = rng.uniform(10, width - 10), rng.uniform(10, height - 10)
        angle, length = rng.uniform(0, math.pi), rng.uniform(20, 120)
        walls.append(W(f"r{i}", x, y, x + length * math.cos(angle), y + length * math.sin(angle)))
    return walls


@pytest.mark.parametrize("seed", range(25))
def test_matches_reference_on_random_walls(seed):
    rng = np.random.default_rng(seed)
    width, height = 400, 300
    walls = random_walls(rng, width, height, 15)
    cache = VisionCache(width, height)
    cache.compute(walls, [])
    for _ in range(20):
        origin = (rng.uniform(20, width - 20), rng.uniform(20, height - 20))
        if cache.locate(*origin, 10).status == SEES:
            break
    result = cache.compute(walls, [Figure("f", *origin, 10, True)])
    vision = result.figures["f"]
    if vision.status != SEES:
        pytest.skip("kein freier Ursprung gefunden")
    ref, prepared, pts = reference(walls, vision.origin, width, height)
    mask = result.mask
    assert not (mask & ~ref).any(), "Punkt sichtbar, den die Referenz nicht sieht"
    missing = (ref & ~mask).ravel()
    if missing.any():
        blocking = prepared.blocking([])
        allowed = _near(pts[missing], prepared.a[blocking], prepared.b[blocking], limit=S)
        allowed |= _near_rays(pts[missing], vision.origin, prepared.targets)
        assert allowed.all(), "fehlender Punkt weit weg von Wand und Endpunkt-Strahl"


# --- Unabhängig von der Referenz (Prüfbefund M1) ---


def star_room(rng, cx, cy, sides=12):
    angles = np.sort(rng.uniform(0, 2 * math.pi, sides))
    radii = rng.uniform(60, 130, sides)
    return [
        (cx + r * math.cos(t), cy + r * math.sin(t)) for r, t in zip(radii, angles, strict=True)
    ]


def inside_polygon(xs, ys, poly):
    inside = np.zeros(xs.shape, dtype=bool)
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        crosses = (y1 <= ys) != (y2 <= ys)
        with np.errstate(divide="ignore", invalid="ignore"):
            xc = x1 + (ys - y1) * (x2 - x1) / (y2 - y1)
        inside ^= crosses & (xs < xc)
    return inside


def distance_to_polygon(xs, ys, poly):
    pts = np.stack([xs.ravel(), ys.ravel()], axis=1)
    a = np.array(poly)
    b = np.roll(a, -1, axis=0)
    d = b - a
    rel = pts[:, None, :] - a[None]
    t = np.clip(np.einsum("psk,sk->ps", rel, d) / np.einsum("ij,ij->i", d, d), 0, 1)
    foot = a[None] + t[..., None] * d[None]
    return np.hypot(*(pts[:, None, :] - foot).transpose(2, 0, 1)).min(axis=1).reshape(xs.shape)


@pytest.mark.parametrize("seed", range(20))
def test_closed_random_room_with_small_gaps_shows_nothing_outside(seed):
    rng = np.random.default_rng(100 + seed)
    width, height = 400, 300
    poly = star_room(rng, 200, 150)
    walls = []
    for i, (p, q) in enumerate(zip(poly, poly[1:] + poly[:1], strict=True)):
        # Jedes Stück beginnt bis 0,9 px neben dem Endpunkt des vorigen: Spalten unter 1 px
        angle = rng.uniform(0, 2 * math.pi)
        gap = rng.uniform(0.1, 0.9)
        start = (p[0] + gap * math.cos(angle), p[1] + gap * math.sin(angle))
        walls.append(W(f"s{i}", *start, *q))
    mask, vision, _ = sight(walls, (200, 150), width, height, diameter=10)
    assert vision.status == SEES
    xs, ys = centers(width, height)
    outside = ~inside_polygon(xs, ys, poly) & (distance_to_polygon(xs, ys, poly) > 1.5)
    assert not (mask & outside).any()


@pytest.mark.parametrize("seed", range(15))
def test_extra_wall_never_increases_sight(seed):
    rng = np.random.default_rng(200 + seed)
    walls = random_walls(rng, 400, 300, 10)
    origin = (200.3, 150.7)
    before, v1, _ = sight(walls, origin, diameter=10)
    after, v2, _ = sight([*walls, *random_walls(rng, 400, 300, 1)], origin, diameter=10)
    if v1.status == SEES and v2.status == SEES and v1.origin == v2.origin:
        assert not (after & ~before).any()


@pytest.mark.parametrize("seed", range(10))
def test_rotation_by_90_degrees(seed):
    rng = np.random.default_rng(300 + seed)
    size = 400
    walls = random_walls(rng, size, size, 10)
    origin = (201.3, 187.1)
    mask, v1, _ = sight(walls, origin, size, size, diameter=10)
    rotated = [W(w.id, size - w.y1, w.x1, size - w.y2, w.x2) for w in walls]
    mask_r, v2, _ = sight(rotated, (size - origin[1], origin[0]), size, size, diameter=10)
    if v1.status != SEES or v2.status != SEES:
        pytest.skip("Ursprung auf einer Wand")
    # Punkt (Zeile r, Spalte c) -> (Zeile c, Spalte n-1-r)
    assert (np.rot90(mask, k=-1) == mask_r).all()


# --- Fußabdruck, Standort, Ursprung, Token-Regel ---


@pytest.mark.parametrize("cells", [0.5, 1, 2, 3, 4])
def test_footprint_size_in_free_space(cells):
    cache = VisionCache(800, 800)
    cache.compute([], [])
    diameter = 50 * cells
    placement = cache.locate(401, 401, diameter)
    side = round(diameter / S)
    assert placement.status == SEES and abs(len(placement.part) - side * side) <= 2 * side + 1


@pytest.mark.parametrize("offset", [0.6, 1.2, 2.0, 2.8])
def test_standort_on_the_right_side_close_to_wall(offset):
    """Prüfbefund H2: Mitte 0,6 bis 2,8 px vor einer Wand liegt auf der richtigen Seite."""
    wall_x = 201.0
    cache = VisionCache(400, 300)
    cache.compute([W("w", wall_x, 0, wall_x, 300)], [])
    placement = cache.locate(wall_x - offset, 150, 50)
    assert placement.status == SEES
    assert (placement.part[:, 1] * S + S / 2 < wall_x).all()
    assert placement.origin[0] < wall_x - 2


def test_center_on_wall_takes_larger_part_or_halved():
    cache = VisionCache(400, 300)
    cache.compute([W("w", 200, 0, 200, 300)], [])
    assert cache.locate(200, 150, 50).status == HALVED  # gerade Wand durch die Mitte
    # Ecke mit Spitze in der Mitte: links ein Keil (ein Viertel), rechts drei Viertel
    corner = [W("a", 175, 125, 200, 150), W("b", 200, 150, 175, 175)]
    cache.compute(corner, [])
    placement = cache.locate(200, 150, 50)
    assert placement.status == SEES
    assert len(placement.part) > 0.6 * (50 / S) ** 2
    assert placement.origin[0] > 200  # Ursprung im großen Teil rechts


def test_no_reachable_point_is_no_origin():
    """Mitte frei zwischen zwei Wänden unter 4 px: kein Punkt erreichbar."""
    cache = VisionCache(400, 300)
    cache.compute([W("l", 198.6, 0, 198.6, 300), W("r", 201.4, 0, 201.4, 300)], [])
    assert cache.locate(200, 150, 4).status == NO_ORIGIN


def test_status_precedence():
    cache = VisionCache(400, 300)
    cache.compute([W("w", 200, 0, 200, 300)], [])
    assert cache.locate(-10, 150, 50, visible=False).status == HIDDEN
    assert cache.locate(-10, 150, 50).status == OUTSIDE
    assert cache.locate(200, 150, 50).status == HALVED


def test_origin_in_non_convex_part():
    walls = [W("a", 180, 140, 240, 140), W("b", 180, 140, 180, 220)]  # Ecke im Fußabdruck
    cache = VisionCache(400, 300)
    cache.compute(walls, [])
    placement = cache.locate(185, 145, 100)
    assert placement.status == SEES
    ox, oy = placement.origin
    assert ox > 182 and oy > 142  # im Inneren der Ecke, auf der Seite der Mitte


def test_token_rule():
    room = [
        W("a", 100, 100, 300, 100),
        W("b", 300, 100, 300, 150),
        W("t", 300, 150, 300, 200, door=True),
        W("c", 300, 200, 300, 250),
        W("d", 300, 250, 100, 250),
        W("e", 100, 250, 100, 100),
    ]
    # Seit E-078 Halbe-Felder-Regel statt Standort-Regel (Wunsch Emil, 25a-Praxischeck)
    cache = VisionCache(400, 300)
    result = cache.compute(room, [Figure("f", 200, 175, 40, True)])
    mask = result.mask

    def field(x, y, d):
        return field_points(x, y, d, cache.near, 400, 300)

    assert token_visible(field(250, 175, 50), mask)  # im Raum
    assert not token_visible(field(325, 175, 50), mask)  # hinter geschlossener Tür
    assert not token_visible(field(330, 175, 200), mask)  # groß, nur etwa ein Drittel sichtbar
    assert token_visible(field(297, 175, 50), mask)  # Wand am Feldrand: über die Hälfte im Raum
    assert not token_visible(field(310, 175, 50), mask)  # in der Tür, nur ein Drittel im Raum


def test_half_field_rule_thresholds():
    """E-078: mindestens die Hälfte der Punkte des Felds muss sichtbar sein."""
    near = np.zeros(mask_shape(400, 300), dtype=bool)
    points = field_points(200, 150, 40, near, 400, 300)  # 10 x 10 Punkte, Spalten 45 bis 54
    assert len(points[0]) == 100 and set(points[1]) == set(range(45, 55))
    for visible_cols, expected in [(49, False), (50, True), (51, True)]:
        vision = np.zeros(mask_shape(400, 300), dtype=bool)
        vision[:, :visible_cols] = True  # 40, 50 und 60 Prozent des Felds
        assert token_visible(points, vision) is expected, visible_cols
    assert not token_visible((np.zeros(0, int), np.zeros(0, int)), vision)  # leeres Feld


# --- Zwischenspeicher und Vereinigung ---


def test_cache_recomputes_only_what_changed():
    cache = VisionCache(400, 300)
    walls = list(ROOM)
    figs = [Figure("a", 150, 150, 40, True), Figure("b", 250, 200, 40, True)]
    cache.compute(walls, figs)
    assert cache.computed == 2
    prepared = cache._prepared
    cache.compute(walls, [figs[0], Figure("b", 260, 200, 40, True)])
    assert cache.computed == 3  # nur b neu
    door_walls = [*walls, W("t", 150, 100, 200, 100, door=True)]
    cache.compute(door_walls, figs)
    prepared2 = cache._prepared
    opened = [*walls, W("t", 150, 100, 200, 100, door=True, is_open=True)]
    cache.compute(opened, figs)
    assert (
        cache._prepared is prepared2 and prepared2 is not prepared
    )  # Türklick: keine neue Vorbereitung
    assert cache.computed == 7  # beide Figuren nach Formänderung und nach Türklick neu


def test_union_and_hidden_figure_and_readonly():
    cache = VisionCache(400, 300)
    left = [W("m", 200, 0, 200, 300)]
    result = cache.compute(
        left,
        [
            Figure("l", 100, 150, 40, True),
            Figure("r", 300, 150, 40, True),
            Figure("h", 350, 50, 40, False),
        ],
    )
    assert seen(result.mask, 50, 150) and seen(result.mask, 350, 150)
    assert result.figures["h"].status == HIDDEN
    with pytest.raises(ValueError):
        result.mask[0, 0] = True
    only_left = cache.compute(left, [Figure("l", 100, 150, 40, True)])
    assert not seen(only_left.mask, 350, 150)


def test_hidden_figure_contributes_nothing():
    cache = VisionCache(400, 300)
    result = cache.compute([], [Figure("h", 200, 150, 40, False)])
    assert not result.mask.any()


# --- Leistung (E-074: Grenzen bei 1000 Wandstücken) ---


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
            walls.append(W(f"w{len(walls)}", *pts[i], *pts[(i + 1) % sides]))
            if len(walls) >= pieces:
                break
    return walls


def test_performance_1000_pieces():
    width, height = 4800, 4000
    walls = town(1000, width, height)
    spots = [(1440, 1200), (3360, 1200), (1440, 2800), (3360, 2800)]
    cache = VisionCache(width, height)
    start = time.perf_counter()
    cache.compute(walls, [])
    prep_ms = (time.perf_counter() - start) * 1000
    figures = [Figure(f"f{i}", x, y, 100, True) for i, (x, y) in enumerate(spots)]
    start = time.perf_counter()
    cache.compute(walls, figures)
    all_ms = (time.perf_counter() - start) * 1000
    moved = [*figures[:3], Figure("f3", 3300, 2800, 100, True)]
    start = time.perf_counter()
    cache.compute(walls, moved)
    one_ms = (time.perf_counter() - start) * 1000
    print(f"Vorbereitung {prep_ms:.0f} ms, alle {all_ms:.0f} ms, eine {one_ms:.0f} ms")
    assert prep_ms <= 300
    assert all_ms <= 250
    assert one_ms <= 120


# --- Gezielte Fälle aus der Sabotage-Gegenprobe ---


def test_ray_exactly_through_single_wall_end_blocks_behind():
    """Linie Ursprung -> Wandende läuft genau durch Maskenmitten (4k+2). Ohne den Strahl
    auf den Endpunkt selbst entsteht dahinter ein schmaler Keil (Leck)."""
    walls = [W("w", 150, 150, 250, 50)]  # endet in (150, 150), Diagonale y = x
    mask, vision, _ = sight(walls, (50, 50), diameter=8)
    assert vision.origin == (50.0, 50.0)
    for k in range(38, 70):  # Punkte (4k+2, 4k+2) hinter dem Wandende
        assert not seen(mask, 4 * k + 2, 4 * k + 2), k


def test_origin_keeps_two_pixels_from_wall():
    cache = VisionCache(400, 300)
    cache.compute([W("w", 199.0, 0, 199.0, 300)], [])
    placement = cache.locate(197.5, 150, 30)  # nächster Punkt 198 liegt 1 px vor der Wand
    assert placement.status == SEES
    assert placement.origin[0] <= 197 and abs(placement.origin[0] - 194) < 1e-9


def test_field_points_skip_walls_and_map_outside():
    """E-078: Punkte auf einer Wand und außerhalb der Karte zählen nicht zum Feld."""
    cache = VisionCache(400, 300)
    cache.compute([W("w", 202, 0, 202, 300)], [])  # Wand genau durch Mittenspalte 202
    rows, cols = field_points(200, 150, 40, cache.near, 400, 300)
    assert 50 not in set(cols) and len(rows) == 90
    rows, cols = field_points(395, 150, 40, cache.near, 400, 300)  # ragt über den Rand
    assert cols.max() == 99 and len(set(cols)) == 6


def test_map_edge_is_no_wall_for_standort():
    """Mitte 0,3 px vor dem Kartenrand ist nicht "auf der Wand" (E-072, N1): Es gilt der
    Teil, den die Mitte erreicht, nicht der größte."""
    cache = VisionCache(400, 300)
    cache.compute([W("w", 6, 0, 6, 300)], [])
    placement = cache.locate(0.3, 150, 50)
    assert placement.status == SEES
    assert (placement.part[:, 1] * S + S / 2 < 6).all()  # kleiner Teil links der Wand


def test_field_points_exclude_centers_outside_odd_map_width():
    """E-078: Bei 402 px Breite liegt die Mitte der letzten Spalte (402) außerhalb."""
    near = np.zeros(mask_shape(402, 300), dtype=bool)
    rows, cols = field_points(395, 150, 40, near, 402, 300)
    assert cols.max() == 99  # Spalte 100 (Mitte 402) gehört nicht dazu


def test_field_cache_refreshed_when_door_toggles():
    """E-078, H1: Das Feld hängt an der Tür, wenn sie genau durch Punktmitten läuft."""
    closed = [W("t", 302, 100, 302, 200, door=True)]
    opened = [W("t", 302, 100, 302, 200, door=True, is_open=True)]
    cache = VisionCache(400, 300)
    vision = cache.compute(closed, [Figure("f", 200, 150, 40, True)])
    cache.visible_tokens(closed, [("orc", 300, 150, 40)], vision)
    vision = cache.compute(opened, [Figure("f", 200, 150, 40, True)])
    cache.visible_tokens(opened, [("orc", 300, 150, 40)], vision)
    stored = cache._tokens[(300, 150, 40)]
    fresh = field_points(300, 150, 40, cache.near, 400, 300)
    assert len(stored[0]) == len(fresh[0]) == 100  # offen: Mittenspalte 302 zählt wieder
