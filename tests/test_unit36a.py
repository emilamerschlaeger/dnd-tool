"""Tests für Einheit 36a (F6 Lichtbereiche, E-132 bis E-135): Modell, Beschriftung, Sicht
und Speichern, ohne Oberfläche."""

import ast
import dataclasses
import json
import random
import time
from collections import deque
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from dnd_tool.app import vision_provider
from dnd_tool.core.grid import Grid
from dnd_tool.core.player_snapshot import project
from dnd_tool.core.scene import (
    LIGHT_AREA_CODES,
    LIGHT_AREA_UNDO_STEPS,
    MASK_SCALE,
    Scene,
    Token,
)
from dnd_tool.core.walls import DOOR, WALL, Wall
from dnd_tool.storage import scene_file as sf
from dnd_tool.storage.scene_file import load_scene, save_scene, scene_from_dict, scene_to_dict
from dnd_tool.vision.areas import blocked_connections, label_regions
from dnd_tool.vision.party import VisionCache
from dnd_tool.vision.segments import prepare

S = MASK_SCALE
CELL = 40.0
W, H = 600, 400
SRC = Path(__file__).resolve().parents[1] / "src" / "dnd_tool"


# --- Hilfen ---


def make_scene(ambient="hell", walls=(), width=W, height=H):
    scene = Scene(width, height)
    scene.set_grid(Grid(0, 0, CELL))
    scene.set_vision_provider(vision_provider(scene))  # setzt auch die Beschriftung (H4)
    scene.set_walls(list(walls))
    scene.set_ambient_light(ambient)
    return scene


def show(scene):
    scene.reveal_all()
    scene.release_to_players()
    scene.set_auto_vision(True)


def add_figure(scene, token_id, x, y, dim=None, dark=0):
    scene.add_token(Token(token_id, x, y, "#d03030", True, gives_vision=True))
    scene.set_token_sight(token_id, dim, dark)


def shown_ids(scene):
    return {t.id for t in project(scene).tokens}


def cave_walls(door_open=True):
    """Höhle x 200 bis 400, y 100 bis 300, Tür links bei y 180 bis 220."""
    return [
        Wall("w1", 200, 100, 200, 180, WALL),
        Wall("d", 200, 180, 200, 220, DOOR, door_open),
        Wall("w2", 200, 220, 200, 300, WALL),
        Wall("w3", 200, 100, 400, 100, WALL),
        Wall("w4", 400, 100, 400, 300, WALL),
        Wall("w5", 200, 300, 400, 300, WALL),
    ]


def fill(scene, x, y, level):
    region = scene.area_region(x, y)
    assert region is not None
    return scene.apply_light_area(region, level)


# --- Beschriftung: exakte Regel gegen eine unabhängige Referenz (36c, E-137, E-138) ---

# Eigene Liste, nicht die aus areas.py: rechts, unten, beide Diagonalen, vier Springerzüge
REF_OFFSETS = ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (1, -2), (2, 1), (2, -1))


def _lex_sign(values):
    """Vorzeichen des ersten Werts ungleich null (Ausdruck o + k1·ε + k2·ε²)."""
    for value in values:
        if value != 0:
            return 1 if value > 0 else -1
    return 0


def reference_cut(p, q, a, b):
    """Definition aus E-137, direkt und exakt mit Brüchen: P und Q um e = (ε, ε²)
    verschoben. Die Strecke AB schneidet PQ, wenn P und Q auf verschiedenen Seiten von AB
    und A und B auf verschiedenen Seiten von PQ liegen."""
    px, py, qx, qy, ax, ay, bx, by = (Fraction(float(v)) for v in (*p, *q, *a, *b))

    def side_of_ab(x, y):  # cross(B − A, (x, y) + e − A)
        return _lex_sign(((bx - ax) * (y - ay) - (by - ay) * (x - ax), -(by - ay), bx - ax))

    def side_of_pq(x, y):  # cross(Q − P, (x, y) − P − e)
        return _lex_sign(((qx - px) * (y - py) - (qy - py) * (x - px), qy - py, -(qx - px)))

    s1, s2 = side_of_ab(px, py), side_of_ab(qx, qy)
    s3, s4 = side_of_pq(ax, ay), side_of_pq(bx, by)
    return s1 != 0 and s1 != s2 and s3 != s4


def reference_segments(prepared):
    """Trennende Strecken nach der Definition (E-137, E-140 bis E-142), eigenständig aufgebaut:
    Wände und Türen, Verbindungsstücke der Sicht am Fußpunkt um max(1e-6, 64·eps·Größe) px
    verlängert, Wandenden bis 1 px vor dem rechten oder unteren Rand (oder dahinter) senkrecht
    bis eine Zelle hinter den Rand verlängert.

    Die Schwellen sind dieselben wie im Code (N-d der Prüfung nach 36e): Die Referenz prüft
    damit Kandidatensuche, exakte Regel und Vereinigung, nicht ob diese Regeln richtig sind.
    Das prüfen die Vergleiche mit der Sicht und die Einzeltests. Mikro-Verbindungsstücke
    (Lücken bis EPS) fehlen hier: Wo Zufallswände sie erzeugen (random_free_walls), muss der
    Vergleich ohne sie aufgehen, sonst schlüge er fehl."""
    border_at = [i for i, flag in enumerate(prepared.is_border) if flag]
    first, last = border_at[0], border_at[-1]
    width, height = prepared.width, prepared.height
    coords = [abs(v) for i in range(first) for v in (*prepared.a[i], *prepared.b[i])]
    size = 2 * max(coords, default=0.0)
    reach = max(1e-6, 64 * np.finfo(float).eps * size)
    segs = []
    for i, (a, b) in enumerate(zip(prepared.a.tolist(), prepared.b.tolist(), strict=True)):
        if first <= i <= last:
            continue
        if i > last:  # Verbindungsstück: über den Fußpunkt b hinaus
            dx, dy = b[0] - a[0], b[1] - a[1]
            length = (dx * dx + dy * dy) ** 0.5
            b = [b[0] + dx / length * reach, b[1] + dy / length * reach]
        segs.append((tuple(a), tuple(b)))
    for i in range(first):
        for x, y in (prepared.a[i].tolist(), prepared.b[i].tolist()):
            if width - 1 <= x < width + S:
                segs.append(((x, y), (float(width + S), y)))
            if height - 1 <= y < height + S:
                segs.append(((x, y), (x, float(height + S))))
    return segs


def reference_labels(prepared):
    """Breitensuche über alle Versätze mit der exakten Regel, unabhängig von der
    Kandidatensuche und der Vereinigung über Läufe."""
    rows, cols = -(-prepared.height // S), -(-prepared.width // S)
    segs = reference_segments(prepared)

    def connected(r, c, r2, c2):
        p = ((c + 0.5) * S, (r + 0.5) * S)
        q = ((c2 + 0.5) * S, (r2 + 0.5) * S)
        lo_x, hi_x = min(p[0], q[0]) - 1, max(p[0], q[0]) + 1
        lo_y, hi_y = min(p[1], q[1]) - 1, max(p[1], q[1]) + 1
        for a, b in segs:
            if max(a[0], b[0]) < lo_x or min(a[0], b[0]) > hi_x:
                continue
            if max(a[1], b[1]) < lo_y or min(a[1], b[1]) > hi_y:
                continue
            if reference_cut(p, q, a, b):
                return False
        return True

    neighbors = {(r, c): [] for r in range(rows) for c in range(cols)}
    for r in range(rows):
        for c in range(cols):
            for dr, dc in REF_OFFSETS:
                r2, c2 = r + dr, c + dc
                if 0 <= r2 < rows and 0 <= c2 < cols and connected(r, c, r2, c2):
                    neighbors[(r, c)].append((r2, c2))
                    neighbors[(r2, c2)].append((r, c))
    labels = -np.ones((rows, cols), dtype=int)
    current = 0
    for start in neighbors:
        if labels[start] >= 0:
            continue
        labels[start] = current
        todo = deque([start])
        while todo:
            cell = todo.popleft()
            for nxt in neighbors[cell]:
                if labels[nxt] < 0:
                    labels[nxt] = current
                    todo.append(nxt)
        current += 1
    return labels


def reference_straight(prepared):
    """Getrennte gerade Verbindungen nach rechts und unten nach der Referenz."""
    rows, cols = -(-prepared.height // S), -(-prepared.width // S)
    segs = reference_segments(prepared)
    right = np.ones((rows, cols), dtype=bool)
    down = np.ones((rows, cols), dtype=bool)
    for r in range(rows):
        for c in range(cols):
            p = ((c + 0.5) * S, (r + 0.5) * S)
            if c + 1 < cols:
                q = ((c + 1.5) * S, p[1])
                right[r, c] = any(reference_cut(p, q, a, b) for a, b in segs)
            if r + 1 < rows:
                q = (p[0], (r + 1.5) * S)
                down[r, c] = any(reference_cut(p, q, a, b) for a, b in segs)
    return right, down


def same_partition(a, b):
    pairs = set(zip(a.ravel().tolist(), b.ravel().tolist(), strict=True))
    return len(pairs) == len(set(a.ravel().tolist())) == len(set(b.ravel().tolist()))


def random_walls(rng, width, height, count):
    """Zufallswände mit den schwierigen Lagen der Prüfungen: 45 Grad beider Richtungen durch
    Zellmitten, Endpunkte auf Mitten, L-Ecken auf Diagonalen, waagerecht und senkrecht auf
    Mittellinien, offene und geschlossene Türen (M-D)."""
    walls = []
    for i in range(count):
        kind = DOOR if rng.random() < 0.3 else WALL
        is_open = rng.random() < 0.5
        mode = rng.random()
        cx = (rng.randrange(width // S) + 0.5) * S
        cy = (rng.randrange(height // S) + 0.5) * S
        length = rng.choice([8, 12, 16, 24, 40])
        if mode < 0.25:  # 45 Grad durch Mitten
            sign = rng.choice([1, -1])
            pts = [(cx, cy, cx + length, cy + sign * length)]
        elif mode < 0.4:  # L-Ecke an einem Rasterpunkt, der auf Diagonalen liegt
            gx, gy = cx - 2, cy - 2
            pts = [(gx, gy, gx + length, gy), (gx, gy, gx, gy + length)]
        elif mode < 0.6:  # auf Mittellinien
            pts = [(cx, cy, cx + length, cy)] if rng.random() < 0.5 else [(cx, cy, cx, cy + length)]
        else:  # beliebig
            x1, y1 = rng.uniform(0, width), rng.uniform(0, height)
            pts = [(x1, y1, x1 + rng.uniform(-40, 40), y1 + rng.uniform(-40, 40))]
        for k, (x1, y1, x2, y2) in enumerate(pts):
            x1, x2 = min(max(x1, 0), width), min(max(x2, 0), width)
            y1, y2 = min(max(y1, 0), height), min(max(y2, 0), height)
            if (x1, y1) != (x2, y2):
                walls.append(Wall(f"r{i}_{k}", x1, y1, x2, y2, kind, is_open))
    return walls


@pytest.mark.parametrize("seed", range(6))
def test_labels_match_exact_reference(seed):
    """M1, M-D: Beschriftung gleich einer unabhängigen Referenz (Breitensuche, Brüche), auf
    einer Karte, deren Maße nicht durch 4 teilbar sind."""
    rng = random.Random(seed)
    width, height = 122, 90
    prepared = prepare(random_walls(rng, width, height, 12), width, height)
    blocked = blocked_connections(prepared)
    ref_right, ref_down = reference_straight(prepared)
    assert np.array_equal(blocked[(0, 1)], ref_right)
    assert np.array_equal(blocked[(1, 0)], ref_down)
    assert same_partition(label_regions(prepared), reference_labels(prepared))


def test_room_and_map_edge():
    labels = label_regions(prepare(cave_walls(door_open=False), W, H))
    inside, outside = labels[50, 75], labels[50, 25]  # (300, 200) und (100, 200)
    assert inside != outside
    region = labels == inside
    assert region[25:75, 50:100].all() and not region[:25].any() and not region[75:].any()


def test_open_door_still_separates():
    """E-132: Türen begrenzen immer, auch offen."""
    labels = label_regions(prepare(cave_walls(door_open=True), W, H))
    assert labels[50, 75] != labels[50, 25]


def test_slanted_wall_without_diagonal_leak():
    """Eine schräge Wand trennt, auch wo sich Zellen nur über Eck berühren (M-b)."""
    walls = [Wall("s", 0, 0, 600, 400, WALL)]
    labels = label_regions(prepare(walls, W, H))
    assert len(set(labels.ravel().tolist())) == 2
    assert labels[10, 40] != labels[40, 10]


@pytest.mark.parametrize("sign", [1, -1])
def test_diagonal_door_through_centers_no_islands(sign):
    """H-A: Eine geschlossene Raute mit offener 45-Grad-Tür durch Zellmitten ergibt genau
    zwei Bereiche, keine Einzelzellen."""
    c = 202.0  # Zellmitte
    top, right, bottom, left = (c, c - 80 * sign), (c + 80, c), (c, c + 80 * sign), (c - 80, c)
    walls = [
        Wall("a", *top, *right, DOOR, True),
        Wall("b", *right, *bottom, WALL),
        Wall("c", *bottom, *left, WALL),
        Wall("d", *left, *top, WALL),
    ]
    labels = label_regions(prepare(walls, W, H))
    assert len(set(labels.ravel().tolist())) == 2


def test_diagonal_corridor_connected_only_by_diagonals():
    """H2: Ein 45-Grad-Gang, so schmal, dass nur die Diagonale zwischen den Mitten frei ist
    (gerade Schritte und Springerzüge kreuzen eine Wand). Alle Zellen im Gang gehören zu
    einem Bereich."""
    walls = [
        Wall("a", 100, 97, 300, 297, WALL),  # x − y = 3
        Wall("b", 97, 100, 297, 300, WALL),  # x − y = −3
    ]
    labels = label_regions(prepare(walls, W, H))
    centers = [(102 + 4 * k, 102 + 4 * k) for k in range(45)]  # x − y = 0
    corridor = {int(labels[int(y // S), int(x // S)]) for x, y in centers}
    assert len(corridor) == 1


@pytest.mark.parametrize("seed", range(4))
def test_walls_through_centers_with_fractional_ends(seed):
    """Wände durch Zellmitten mit krummen Endpunkten: Gleitkomma-Rundung kann das Vorzeichen
    der Kreuzprodukte kippen, die exakte Nachrechnung muss greifen (Referenz mit Brüchen)."""
    rng = random.Random(100 + seed)
    width, height = 122, 90
    walls = []
    for i in range(10):
        cx = (rng.randrange(width // S) + 0.5) * S
        cy = (rng.randrange(height // S) + 0.5) * S
        sx, sy = rng.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, -2), (1, -2)])
        t1, t2 = rng.uniform(0.3, 2.7), rng.uniform(0.3, 2.7)
        a = (cx - t1 * sx * 1.1, cy - t1 * sy * 1.1)
        b = (cx + t2 * sx * 1.1, cy + t2 * sy * 1.1)
        kind = DOOR if rng.random() < 0.5 else WALL
        walls.append(Wall(f"f{i}", *a, *b, kind, True))
    prepared = prepare(walls, width, height)
    assert same_partition(label_regions(prepared), reference_labels(prepared))


def test_l_corner_on_diagonals_closes():
    """H-B: Ecken eines geschlossenen Raums genau auf Diagonalen zwischen Zellmitten
    (Rasterpunkte), keine Verbindung schlüpft durch."""
    walls = [
        Wall("a", 200, 200, 300, 200, WALL),
        Wall("b", 300, 200, 300, 300, WALL),
        Wall("c", 300, 300, 200, 300, WALL),
        Wall("d", 200, 300, 200, 200, WALL),
    ]
    labels = label_regions(prepare(walls, W, H))
    assert len(set(labels.ravel().tolist())) == 2
    assert labels[62, 62] != labels[49, 49]  # (250, 250) innen, (198, 198) außen


def test_gap_closed_only_like_sight():
    """Eine Lücke bis GAP_CLOSE (1 px) schließt wie in der Sicht, eine von 3 px bleibt offen
    wie in der Sicht (die Füllung läuft dann aus, die Vorschau zeigt es)."""

    def labels_for(gap_from, gap_to):
        walls = [
            Wall("a", 0, 200, gap_from, 200, WALL),
            Wall("b", gap_to, 200, 600, 200, WALL),
        ]
        return label_regions(prepare(walls, W, H))

    closed = labels_for(287.5, 288.5)
    assert closed[10, 10] != closed[90, 10]
    small = labels_for(286.5, 289.5)
    assert small[10, 10] == small[90, 10]


# --- Nacharbeit nach der Prüfung zu 36c (36d, E-140) ---


def sight_from(prepared, x, y):
    """Sichtmaske (alle Türen geschlossen) von einem Punkt aus, wie die Sicht sie rechnet."""
    from dnd_tool.vision.polygon import visibility_polygon
    from dnd_tool.vision.raster import polygon_mask

    polygon = visibility_polygon((x, y), prepared, prepared.blocking(()))
    return polygon_mask(polygon, prepared.width, prepared.height)


@pytest.mark.parametrize("gap", [1e-13, 1e-10, 1e-9])
def test_micro_gap_at_t_joint_separates_like_sight(gap):
    """M1: Eine T-Wand, die bis EPS vor einer Wand auf der Mittellinie endet. Die Sicht
    behandelt die Lücke als geschlossen, die Beschriftung jetzt auch."""
    walls = [Wall("h", 0, 202, 600, 202, WALL), Wall("t", 300, 202 + gap, 300, 400, WALL)]
    prepared = prepare(walls, W, H)
    labels = label_regions(prepared)
    assert not sight_from(prepared, 150, 300)[80, 140]  # Sicht trennt links und rechts
    assert labels[80, 10] != labels[80, 140]
    assert labels[40, 10] == labels[40, 140]  # oberhalb weiter ein Bereich


@pytest.mark.parametrize("gap", [1e-13, 1e-10, 1e-9, 1e-7])
def test_micro_gap_at_corner_closes(gap):
    """M1: Ecke genau auf einer Diagonale zwischen Zellmitten, Endpunkte um ``gap``
    versetzt (bis LENGTH_EPS gelten sie als gleich). Kein Bereich schlüpft hindurch."""
    walls = [
        Wall("a", 200, 200, 300, 200, WALL),
        Wall("b", 300 + gap, 200, 300 + gap, 300 - gap, WALL),
        Wall("c", 300, 300, 200, 300, WALL),
        Wall("d", 200, 300, 200, 200, WALL),
    ]
    labels = label_regions(prepare(walls, W, H))
    assert labels[62, 62] != labels[80, 80]  # (250, 250) innen, (322, 322) außen
    assert len(set(labels.ravel().tolist())) == 2


def random_free_walls(rng, width, height, count, reach):
    """Beliebige Wände ohne Mittellinien, teils weit über den Kartenrand hinaus, dazu
    T-Stöße mit Mikrolücken (M1, N5)."""
    walls = []
    for i in range(count):
        x1, y1 = rng.uniform(-reach, width + reach), rng.uniform(-reach, height + reach)
        x2, y2 = rng.uniform(-reach, width + reach), rng.uniform(-reach, height + reach)
        walls.append(Wall(f"z{i}", x1, y1, x2, y2, WALL))
        if i % 3 == 0:  # T-Stoß: von einem Punkt der Wand senkrecht weg, Lücke bis EPS
            t = rng.uniform(0.2, 0.8)
            fx, fy = x1 + t * (x2 - x1), y1 + t * (y2 - y1)
            length = float(np.hypot(x2 - x1, y2 - y1))
            nx, ny = -(y2 - y1) / length, (x2 - x1) / length
            gap = rng.choice([1e-13, 1e-11, 5e-10])
            sign = rng.choice([1, -1])
            walls.append(
                Wall(
                    f"t{i}",
                    fx + sign * nx * gap,
                    fy + sign * ny * gap,
                    fx + sign * nx * 60,
                    fy + sign * ny * 60,
                    WALL,
                )
            )
    return walls


def edge_walls(rng, width, height, count):
    """Wände quer über die Karte, die genau am rechten oder unteren Rand enden, 0,5 px davor
    oder dahinter (H1 der Prüfung nach 36d)."""
    walls = []
    for i in range(count):
        end = rng.choice([0.0, -0.5, 0.5])
        if rng.random() < 0.5:
            y = rng.uniform(5, height - 5)
            walls.append(Wall(f"er{i}", -10.0, y, width + end, y, WALL))
        else:
            x = rng.uniform(5, width - 5)
            walls.append(Wall(f"eb{i}", x, -10.0, x, height + end, WALL))
    return walls


def inside_polygon(polygon, x, y):
    """Gerade-ungerade-Regel für einen Punkt."""
    x1, y1 = polygon[:, 0], polygon[:, 1]
    x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
    crosses = (y1 <= y) != (y2 <= y)
    with np.errstate(divide="ignore", invalid="ignore"):
        at = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
    return bool(np.count_nonzero(crosses & (at > x)) % 2)


def sight_partition(prepared, rows, cols):
    """Bereiche nach der Sicht: Breitensuche über die Versätze, beide Zellmitten sehen sich.
    Nur Zellen mit Mitte echt in der Karte, Teilzellen am rechten und unteren Rand bleiben -1
    (ihre Mitte liegt auf oder hinter dem Rand, ein Sichtpunkt dort wäre willkürlich)."""
    from dnd_tool.vision.polygon import visibility_polygon

    width, height = prepared.width, prepared.height
    blocking = prepared.blocking(())

    def point(r, c):
        return (c + 0.5) * S, (r + 0.5) * S

    polygons = {
        (r, c): visibility_polygon(point(r, c), prepared, blocking)
        for r in range(rows)
        for c in range(cols)
        if point(r, c)[0] < width and point(r, c)[1] < height
    }

    def sees(cell, other):
        return inside_polygon(polygons[cell], *point(*other))

    labels = -np.ones((rows, cols), dtype=int)
    current = 0
    for start in polygons:
        if labels[start] >= 0:
            continue
        labels[start] = current
        todo = deque([start])
        while todo:
            r, c = todo.popleft()
            for dr, dc in REF_OFFSETS:
                for nxt in ((r + dr, c + dc), (r - dr, c - dc)):
                    if nxt not in polygons or labels[nxt] >= 0:
                        continue
                    if sees((r, c), nxt) and sees(nxt, (r, c)):
                        labels[nxt] = current
                        todo.append(nxt)
        current += 1
    return labels


@pytest.mark.parametrize("size", [(120, 88), (121, 90), (122, 89), (123, 91)])
@pytest.mark.parametrize("seed", range(3))
def test_no_leak_compared_with_sight(seed, size):
    """N5, H1 nach 36d: Leck-Richtung gegen die Sicht. Zwei Zellen im selben Bereich müssen
    über eine Kette gegenseitiger Sicht zwischen benachbarten Zellen verbunden sein. Wände
    beliebig, teils über den Kartenrand, T-Stöße mit Mikrolücken, Wände bis genau an den
    rechten und unteren Rand, Breiten und Höhen mit jedem Rest 0 bis 3 beim Teilen durch 4.
    Teilzellen am Rand zählen in der Beschriftung mit (sie könnten eine Gasse bilden), im
    Vergleich
    nicht. Die beliebigen Wände enden deshalb nicht in den Randstreifen, sonst gäbe es dort
    echte Wege, die keine Zellmitte sieht."""
    rng = random.Random(500 + seed)
    width, height = size

    def clear_of_edge(wall):
        return all(
            not (width - 8 <= x <= width + 8) and not (height - 8 <= y <= height + 8)
            for x, y in ((wall.x1, wall.y1), (wall.x2, wall.y2))
        )

    free = [w for w in random_free_walls(rng, width, height, 8, 40) if clear_of_edge(w)]
    prepared = prepare(free + edge_walls(rng, width, height, 4), width, height)
    labels = label_regions(prepared)
    sight_labels = sight_partition(prepared, *labels.shape)
    for label in np.unique(labels):
        found = np.unique(sight_labels[(labels == label) & (sight_labels >= 0)])
        assert len(found) <= 1


@pytest.mark.parametrize("width", [120, 121, 122, 123])
@pytest.mark.parametrize("end", [0.0, -0.5, 0.5])
def test_wall_to_edge_separates_for_every_size(width, end):
    """H1 nach 36d: Eine Wand bis zum rechten bzw. unteren Rand trennt bei jeder Breite und
    Höhe, auch wenn sie 0,5 px davor oder dahinter endet (die Sicht schließt bis GAP_CLOSE)."""
    height = width - 30
    across = label_regions(prepare([Wall("h", 0, 41.3, width + end, 41.3, WALL)], width, height))
    down = label_regions(prepare([Wall("v", 50.3, 0, 50.3, height + end, WALL)], width, height))
    assert len(set(across.ravel().tolist())) == 2
    assert len(set(down.ravel().tolist())) == 2


def test_wall_two_px_before_edge_stays_open():
    """H1 nach 36d, Gegenrichtung: Endet die Wand 2 px vor dem Rand, bleibt die Lücke offen
    wie in der Sicht, auch bei einer Breite mit Teilzellen."""
    labels = label_regions(prepare([Wall("h", 0, 41.3, 120, 41.3, WALL)], 122, 90))
    assert len(set(labels.ravel().tolist())) == 1


def t_joint_on_diagonal(rng, width, height, far=1000.0):
    """45-Grad-Wand durch Zellmitten über die ganze Karte mit krummen Enden weit draußen (der
    Fußpunkt wird dann gerundet), davor eine Wand, die 0,1 bis 0,9 px vor ihr beginnt
    (Verbindungsstück der Sicht) und schräg weit über den Rand läuft. Richtig sind drei
    Bereiche."""
    off = 4 * rng.randrange(-8, 8)  # y = x + off läuft durch Zellmitten
    x1, x2 = rng.uniform(-far, -100), rng.uniform(width + 100, 2 * far)
    diagonal = Wall("d", x1, x1 + off, x2, x2 + off, WALL)
    t = rng.uniform(0.3, 0.7)
    fx = 10 + t * (width - 20)
    fy = fx + off
    if not (10 < fy < height - 10):
        return None
    side = rng.choice([1, -1])
    nx, ny = side / np.sqrt(2), -side / np.sqrt(2)  # senkrecht zur Diagonale
    gap = rng.uniform(0.1, 0.9)
    angle = rng.uniform(-0.6, 0.6)  # schräg, bleibt auf ihrer Seite
    dx = nx * np.cos(angle) - ny * np.sin(angle)
    dy = nx * np.sin(angle) + ny * np.cos(angle)
    start = (fx + nx * gap, fy + ny * gap)
    stem = Wall("t", *start, start[0] + dx * 2000, start[1] + dy * 2000, WALL)
    return [diagonal, stem]


def test_connector_foot_on_diagonal_through_centers():
    """M1 nach 36d: Der gerundete Fußpunkt eines Verbindungsstücks lag knapp vor der
    45-Grad-Wand, die Diagonale zwischen Zellmitten lief durch die Mikrolücke. Jetzt drei
    Bereiche in jeder Lage."""
    rng = random.Random(4)
    width, height = 120, 120
    wrong, tried = [], 0
    while tried < 800:
        walls = t_joint_on_diagonal(rng, width, height)
        if walls is None:
            continue
        tried += 1
        labels = label_regions(prepare(walls, width, height))
        if len(set(labels.ravel().tolist())) != 3:
            wrong.append(walls[1])
    assert not wrong, wrong[:3]


@pytest.mark.parametrize("far", [1e10, 1e12])
def test_connector_foot_with_far_diagonal(far):
    """N-b nach 36e (E-142): Ferne Enden der 45-Grad-Wand runden den Fußpunkt stärker, die
    Verlängerung wächst mit. Schutz vor Rückschritt: Auch ohne mitwachsende Reichweite fand
    die Prüfung hier kein falsches Ergebnis (der Rest muss zusätzlich auf einer
    Verbindungslinie liegen)."""
    rng = random.Random(6)
    width, height = 120, 120
    wrong, tried = [], 0
    while tried < 300:
        walls = t_joint_on_diagonal(rng, width, height, far)
        if walls is None:
            continue
        tried += 1
        labels = label_regions(prepare(walls, width, height))
        if len(set(labels.ravel().tolist())) != 3:
            wrong.append(walls[1])
    assert not wrong, wrong[:3]


def test_cross_stroke_on_center_line_separates_corridor():
    """N1 nach 36d, dokumentierte Grenze (E-141): Ein Gang von genau einer Zelle Höhe, Wand
    auf der Mittellinie, T-Wand von oben mit Mikrolücke. Der Querstrich ragt über die Wand
    und sperrt die Verbindungen genau auf der Wandlinie: Der Gang wird getrennt, obwohl er
    offen ist. Falsche Trennung, kein Leck. Ohne Lücke bleibt er offen."""

    def corridor(gap):
        walls = [
            Wall("top", 0, 200, 600, 200, WALL),
            Wall("mid", 0, 202, 600, 202, WALL),  # Mittellinie der Gangzellen
            Wall("bottom", 0, 204, 600, 204, WALL),
            Wall("t", 300, 100, 300, 202 - gap, WALL),
        ]
        labels = label_regions(prepare(walls, W, H))
        return labels[50, 10] == labels[50, 140]  # Zellen auf y = 202 links und rechts

    assert corridor(0.0)
    assert not corridor(1e-10)


@pytest.mark.parametrize("seed", range(3))
def test_walls_beyond_map_match_reference(seed):
    """N5, M2: Wände weit über den Kartenrand hinaus (ungeklemmt) gegen die Referenz. Die
    Zufallswände enthalten T-Stöße mit Mikrolücken, die die Referenz nicht schließt: Der
    Vergleich geht nur auf, weil keine Verbindung durch diese Lücken läuft (N-d nach 36e)."""
    rng = random.Random(700 + seed)
    width, height = 122, 90
    prepared = prepare(random_free_walls(rng, width, height, 8, 300), width, height)
    assert same_partition(label_regions(prepared), reference_labels(prepared))


@pytest.mark.parametrize("far", [1e6, 1e9, 1e12])
def test_far_walls_with_fractional_ends_match_reference(far):
    """M2: Krumme Wandenden weit außerhalb, die Wände laufen flach durch Zellmitten. Die
    Schwelle der exakten Nachrechnung wächst mit den Koordinaten."""
    width, height = 122, 90
    walls = [
        Wall("a", -far + 0.3, 42.0 - 1e-7, far + 0.7, 42.0 + 1e-7, WALL),
        Wall("b", 62.0 - 3e-7, -far + 0.1, 62.0 + 3e-7, far + 0.9, WALL),
        Wall("c", -far / 3 + 0.37, -far / 3 + 0.21, far / 3 + 0.37, far / 3 + 0.21, WALL),
    ]
    prepared = prepare(walls, width, height)
    assert same_partition(label_regions(prepared), reference_labels(prepared))


@pytest.mark.parametrize("seed", range(4))
def test_far_wall_nearly_through_centers_matches_reference(seed):
    """M2: Ferne Wände mit krummen Enden (bis 2e9 px), die fast genau durch eine Zellmitte
    laufen. Gleitkomma rundet die Kreuzprodukte dort um viel mehr als 1e-6 und kippt das
    Vorzeichen, nur die mitwachsende Schwelle schickt sie in die exakte Nachrechnung."""
    rng = random.Random(900 + seed)
    width, height = 122, 90
    walls = []
    for i in range(6):
        u, v = rng.uniform(-1, 1), rng.uniform(-1, 1)
        cx, cy = (rng.randrange(30) + 0.5) * S, (rng.randrange(22) + 0.5) * S
        k1, k2 = rng.uniform(1e9, 2e9), rng.uniform(1e6, 2e6)
        walls.append(Wall(f"e{i}", cx - k1 * u, cy - k1 * v, cx + k2 * u, cy + k2 * v, WALL))
    prepared = prepare(walls, width, height)
    assert same_partition(label_regions(prepared), reference_labels(prepared))


def test_far_wall_click_is_fast():
    """M2: Eine Wand bei 1e9 px lässt sich laden, die Beschriftung bleibt schnell und klein
    (vorher Kandidaten über die ganze Länge, Speicherüberlauf)."""
    scene = make_scene(walls=[Wall("f", -1e9, 200.3, 1e9, 201.7, WALL), *cave_walls()])
    start = time.perf_counter()
    region = scene.area_region(300, 200)
    elapsed = (time.perf_counter() - start) * 1000
    assert region is not None and elapsed < 500


@pytest.mark.parametrize("size", [(4, 90), (90, 4), (3, 3), (4, 4)])
def test_one_cell_wide_maps(size):
    """N5: Karten mit einer Zelle Breite oder Höhe."""
    width, height = size
    walls = [Wall("x", 0, height / 2 + 0.3, width, height / 2 - 0.2, WALL)]
    prepared = prepare(walls, width, height)
    labels = label_regions(prepared)
    assert labels.shape == (-(-height // S), -(-width // S))
    assert same_partition(labels, reference_labels(prepared))


def test_slanted_gap_of_two_px_never_separates():
    """N1 (E-140): Schräge Lücken zwischen 1 und 2 px trennen manchmal, obwohl die Sicht
    hindurchsieht. Das ist eine dokumentierte Grenze des Rasters mit acht Versätzen (falsche
    Trennung, kein Leck). Ab 2 px trennt keine Lage."""
    step = 2.0 / np.sqrt(2) * 1.0001  # Lücke 2 px entlang der 45-Grad-Wand
    for k in range(40):
        offset = -20 + k * 0.37  # Wand auf y = x + offset, durch die ganze Karte
        start = 150.0 + k * 0.13
        walls = [
            Wall("a", -50, -50 + offset, start, start + offset, WALL),
            Wall("b", start + step, start + step + offset, 650, 650 + offset, WALL),
        ]
        labels = label_regions(prepare(walls, W, H))
        assert len(set(labels.ravel().tolist())) == 1, k


def test_labels_cached_per_wall_shape_not_door_state():
    cache = VisionCache(W, H)
    walls = cave_walls(door_open=False)
    first = cache.area_labels(walls)
    again = cache.area_labels(cave_walls(door_open=True))  # nur Türzustand
    assert again is first and cache.labels_computed == 1
    cache.area_labels([*walls, Wall("x", 10, 10, 50, 10, WALL)])
    assert cache.labels_computed == 2


def test_labeling_town_largest_map_under_limit():
    """E-138: Grenze 200 ms für die Beschriftung auf der Test-Stadt (1000 Stücke) auf der
    größten Karte. Die Vorbereitung der Wände macht die Sicht bei jeder Wandänderung ohnehin.
    Die Extrem-Serpentine wird nur berichtet."""
    from tests.test_vision import town

    size = 5800
    prepared = prepare(town(1000, size, size, seed=7), size, size)
    best = min(_timed(lambda: label_regions(prepared)) for _ in range(3))
    walls = []
    for i, y in enumerate(range(40, size - 40, 40)):
        x1, x2 = (200, size) if i % 2 else (0, size - 200)
        walls.append(Wall(f"w{i}", x1, y, x2, y, WALL))
    for j in range(60):
        walls.append(Wall(f"s{j}", 100 + j * 90, 100, 300 + j * 90, 5700, WALL))
    serpentine = prepare(walls, size, size)
    extreme = min(_timed(lambda: label_regions(serpentine)) for _ in range(2))
    print(
        f"Beschriftung Test-Stadt 5800 x 5800: {best:.0f} ms, Extrem-Serpentine: {extreme:.0f} ms"
    )
    assert best < 200


def test_no_false_separations_on_town():
    """M-B: Auf der Test-Stadt gibt es keine zwei verschiedenen Bereiche, deren Mitten bis 3
    Zellen auseinanderliegen und eine gerade Strecke ohne Wand und Tür verbindet. Der
    Kartenrand-Streifen zählt nicht (N-E)."""
    from tests.test_vision import town

    width, height = 4800, 4000
    prepared = prepare(town(1000, width, height, seed=14), width, height)
    labels = label_regions(prepared)
    rows, cols = labels.shape
    keep = ~prepared.is_border
    a, b = prepared.a[keep], prepared.b[keep]
    found = []
    for dr in range(4):
        for dc in range(-3, 4):
            if (dr, dc) <= (0, 0) or dr * dr + dc * dc > 9:
                continue
            r1, c0, c1 = rows - 1 - dr, max(1, 1 - dc), min(cols - 1, cols - 1 - dc)
            p = labels[1:r1, c0:c1]
            q = labels[1 + dr : r1 + dr, c0 + dc : c1 + dc]
            for rr, cc in zip(*np.nonzero(p != q), strict=True):
                pr, pc = int(rr) + 1, int(cc) + c0
                pp = ((pc + 0.5) * S, (pr + 0.5) * S)
                qq = ((pc + dc + 0.5) * S, (pr + dr + 0.5) * S)
                near = (
                    (np.maximum(a[:, 0], b[:, 0]) >= min(pp[0], qq[0]) - 1)
                    & (np.minimum(a[:, 0], b[:, 0]) <= max(pp[0], qq[0]) + 1)
                    & (np.maximum(a[:, 1], b[:, 1]) >= min(pp[1], qq[1]) - 1)
                    & (np.minimum(a[:, 1], b[:, 1]) <= max(pp[1], qq[1]) + 1)
                )
                if not any(reference_cut(pp, qq, a[k], b[k]) for k in np.flatnonzero(near)):
                    found.append((pr, pc, dr, dc))
    assert found == []


def _timed(action):
    start = time.perf_counter()
    action()
    return (time.perf_counter() - start) * 1000


# --- Tür über eine ganze Maskenperiode (H1, M-F) ---


def door_scene(offset, cave_side, door_open=True, ambient="hell", vertical=True):
    """Höhle an einer Tür bei 200 + offset (senkrecht) oder 200 + offset (waagerecht, Achsen
    getauscht). ``cave_side`` +1: Höhle rechts bzw. unten, −1: links bzw. oben. Figur ohne
    Dunkelsicht auf der anderen Seite, Monster bündig auf beiden Seiten der Tür."""
    d = 200.0 + offset

    def pt(u, v):  # u entlang der Tür-Normalen, v entlang der Tür
        return (u, v) if vertical else (v, u)

    def wall(wid, u1, v1, u2, v2, kind=WALL, is_open=False):
        return Wall(wid, *pt(u1, v1), *pt(u2, v2), kind, is_open)

    far = d + 160 * cave_side
    walls = [
        wall("w1", d, 60, d, 160),
        wall("door", d, 160, d, 240, DOOR, door_open),
        wall("w2", d, 240, d, 340),
        wall("w3", d, 60, far, 60),
        wall("w4", far, 60, far, 340),
        wall("w5", d, 340, far, 340),
    ]
    scene = make_scene(ambient, walls, width=600, height=600)
    fx, fy = pt(d - 120 * cave_side, 200)
    add_figure(scene, "p", fx, fy, None, 0)
    cx, cy = pt(d + 80 * cave_side, 200)
    fill(scene, cx, cy, "dunkel" if ambient == "hell" else "hell")
    half = 20.0
    mx, my = pt(d + half * cave_side, 200)  # Feld bündig an der Türlinie, Höhlenseite
    scene.add_token(Token("hoehle", mx, my, "#202020", True))
    ox, oy = pt(d - half * cave_side, 200)  # Feld bündig an der Türlinie, andere Seite
    scene.add_token(Token("draussen", ox, oy, "#202020", True))
    show(scene)
    return scene


OFFSETS_PERIOD = [k * 0.5 for k in range(9)] + [2 - 1e-7, 2 + 1e-7]


@pytest.mark.parametrize("vertical", [True, False], ids=["senkrecht", "waagerecht"])
@pytest.mark.parametrize("cave_side", [1, -1], ids=["hoehle_plus", "hoehle_minus"])
@pytest.mark.parametrize("offset", OFFSETS_PERIOD)
def test_door_over_mask_period(offset, cave_side, vertical):
    """H1: Helle Grundhelligkeit, dunkle Höhle, offene Tür an jeder Lage innerhalb einer
    Maskenperiode: Monster bündig in der Höhle unsichtbar, Monster bündig draußen sichtbar
    (Positivkontrolle)."""
    ids = shown_ids(door_scene(offset, cave_side, vertical=vertical))
    assert "hoehle" not in ids and "draussen" in ids


@pytest.mark.parametrize("cave_side", [1, -1])
@pytest.mark.parametrize("offset", [0.0, 2.0, 3.5])
def test_door_over_mask_period_reverse(offset, cave_side):
    """Umgekehrt: dunkle Grundhelligkeit, heller Raum. Das Monster bündig auf der dunklen
    Seite (bei der Figur) bleibt unsichtbar, das im hellen Raum wird gesehen."""
    ids = shown_ids(door_scene(offset, cave_side, ambient="dunkel"))
    assert "hoehle" in ids and "draussen" not in ids


@pytest.mark.parametrize("offset", [0.0, 2.0, 3.5])
def test_door_over_mask_period_closed(offset):
    ids = shown_ids(door_scene(offset, 1, door_open=False))
    assert "hoehle" not in ids


def test_practice_grid_70():
    """M-F: Grid 70 px wie auf einer echten Karte, Wände, Tür und Tokens eingerastet. 210 und
    280 liegen auf Zellmitten der Maske (≡ 2 mod 4 bzw. 0 mod 4)."""
    scene = Scene(700, 700)
    scene.set_grid(Grid(0, 0, 70.0))
    scene.set_vision_provider(vision_provider(scene))
    scene.set_walls(
        [
            Wall("w1", 210, 70, 210, 210, WALL),
            Wall("door", 210, 210, 210, 280, DOOR, True),
            Wall("w2", 210, 280, 210, 420, WALL),
            Wall("w3", 210, 70, 490, 70, WALL),
            Wall("w4", 490, 70, 490, 420, WALL),
            Wall("w5", 210, 420, 490, 420, WALL),
        ]
    )
    scene.add_token(Token("p", 105, 245, "#d03030", True, gives_vision=True))
    scene.set_token_sight("p", None, 0)
    fill(scene, 350, 245, "dunkel")
    scene.add_token(Token("hoehle", 245, 245, "#202020", True))  # Feld 210 bis 280
    scene.add_token(Token("draussen", 175, 245, "#202020", True))  # Feld 140 bis 210
    show(scene)
    ids = shown_ids(scene)
    assert "hoehle" not in ids and "draussen" in ids


# --- Modell: setzen, entfernen, Rückgängig ---


def test_apply_and_remove_area():
    scene = make_scene(walls=cave_walls())
    assert not scene.has_light_areas
    assert fill(scene, 300, 200, "dunkel")
    code = LIGHT_AREA_CODES["dunkel"]
    assert scene.light_areas[50, 75] == code and scene.light_areas[50, 25] == 0
    assert not fill(scene, 300, 200, "dunkel")  # nichts ändert sich
    assert fill(scene, 300, 200, None)  # zurück auf Grundhelligkeit
    assert not scene.has_light_areas


def test_refill_brighter_replaces_whole_area():
    """H-b: erneutes Füllen mit einem helleren Wert ersetzt den ganzen Bereich, ohne Rest
    an den Wänden."""
    scene = make_scene(walls=cave_walls())
    fill(scene, 300, 200, "dunkel")
    fill(scene, 300, 200, "hell")
    region = scene.area_region(300, 200)
    assert (scene.light_areas[region] == LIGHT_AREA_CODES["hell"]).all()


def test_undo_own_history_not_fog():
    scene = make_scene(walls=cave_walls())
    scene.reveal_all()
    fog_before = scene.fog.mask_copy()
    fill(scene, 300, 200, "dunkel")
    fill(scene, 100, 200, "dämmrig")
    assert scene.undo_light_area()
    assert scene.light_areas[50, 25] == 0 and scene.light_areas[50, 75] == 3
    assert scene.undo_light_area() and not scene.has_light_areas
    assert not scene.undo_light_area()
    assert np.array_equal(scene.fog.mask_copy(), fog_before)


def test_undo_limited_and_compressed():
    scene = make_scene(walls=cave_walls())
    levels = ["hell", "dunkel"]
    for i in range(LIGHT_AREA_UNDO_STEPS + 5):
        fill(scene, 100, 200, levels[i % 2])
    assert len(scene._area_undo) == LIGHT_AREA_UNDO_STEPS
    full = scene.light_areas.nbytes
    assert all(len(step[4]) < full / 20 for step in scene._area_undo)  # komprimiert (M-c)


def test_area_change_marks_unsaved_without_memory_event():
    scene = make_scene(walls=cave_walls())
    scene.mark_saved()
    events = []
    scene._remember = lambda event: events.append(event)
    fill(scene, 300, 200, "dunkel")
    assert scene.has_unsaved_changes and events == []
    scene.mark_saved()
    scene.undo_light_area()
    assert scene.has_unsaved_changes and events == []


def test_area_region_none_outside_and_without_labeler():
    scene = make_scene(walls=cave_walls())
    assert scene.area_region(-1, 10) is None and scene.area_region(10, H) is None
    bare = Scene(W, H)
    assert bare.area_region(10, 10) is None


# --- Sicht ---


@pytest.mark.parametrize("door_open", [True, False])
def test_dark_cave_in_bright_map_hides_monsters_at_walls(door_open):
    """H1, H-c, M-f: Helle Grundhelligkeit, dunkle Höhle. Eine Figur ohne Dunkelsicht sieht
    kein Monster in der Höhle, auch nicht bündig an der Wand oder ganz auf der Höhlenseite
    bündig an der offenen Tür."""
    scene = make_scene("hell", cave_walls(door_open))
    add_figure(scene, "p", 100, 200, None, 0)
    fill(scene, 300, 200, "dunkel")
    for token_id, x, y in (("tuer", 220, 200), ("wand", 220, 140), ("ecke", 380, 120)):
        scene.add_token(Token(token_id, x, y, "#202020", True))
    show(scene)
    assert not {"tuer", "wand", "ecke"} & shown_ids(scene)


def test_dark_cave_control_without_area_shows_monster_in_door():
    scene = make_scene("hell", cave_walls(True))
    add_figure(scene, "p", 100, 200, None, 0)
    scene.add_token(Token("tuer", 220, 200, "#202020", True))
    show(scene)
    assert "tuer" in shown_ids(scene)


def test_bright_room_in_dark_map_reverse_direction():
    """H-a: Dunkle Grundhelligkeit, heller Raum. Ein Monster im dunklen Gang bündig an der
    Raumwand bleibt unsichtbar, ein Monster im hellen Raum mit Sichtlinie durch die Tür ist
    zu sehen."""
    scene = make_scene("dunkel", cave_walls(True))
    add_figure(scene, "p", 60, 200, None, 0)
    fill(scene, 300, 200, "hell")
    scene.add_token(Token("gang", 180, 140, "#202020", True))
    scene.add_token(Token("raum", 300, 200, "#202020", True))
    show(scene)
    ids = shown_ids(scene)
    assert "raum" in ids and "gang" not in ids


def test_ambient_change_after_fill():
    """Wechsel der Grundhelligkeit nach dem Füllen: Der Bereich behält seine Stufe."""
    scene = make_scene("hell", cave_walls(True))
    add_figure(scene, "p", 100, 200, 60, 0)
    fill(scene, 300, 200, "dämmrig")
    scene.add_token(Token("gang", 180, 140, "#202020", True))
    show(scene)
    scene.set_ambient_light("dunkel")
    assert "gang" not in shown_ids(scene)  # dunkler Gang, Sicht dunkel 0 Fuß


def test_area_with_ambient_value_changes_nothing():
    """F5 unverändert: Ein Bereich mit dem Wert der Grundhelligkeit ändert die Sicht nicht."""
    for ambient in ("hell", "dämmrig", "dunkel"):
        plain = make_scene(ambient, cave_walls(True))
        filled = make_scene(ambient, cave_walls(True))
        for scene in (plain, filled):
            add_figure(scene, "p", 100, 200, 30, 0)
            add_figure(scene, "q", 300, 160, None, 30)
        fill(filled, 300, 200, ambient)
        fill(filled, 100, 200, ambient)
        assert np.array_equal(plain.vision.mask, filled.vision.mask), ambient


def test_light_source_in_dark_area_and_brightest_wins():
    scene = make_scene("hell", cave_walls(True))
    add_figure(scene, "p", 100, 200, None, 0)
    fill(scene, 300, 200, "dunkel")
    scene.add_token(Token("m", 300, 200, "#202020", True))
    show(scene)
    assert "m" not in shown_ids(scene)
    scene.add_light("torch", 260, 200)
    assert "m" in shown_ids(scene)


def test_sight_without_grid():
    """N6: Bereiche wirken auch ohne Grid."""
    scene = Scene(W, H)
    scene.set_vision_provider(vision_provider(scene))
    scene.set_walls(cave_walls(True))
    scene.add_token(Token("p", 100, 200, "#d03030", True, gives_vision=True))
    scene.set_token_sight("p", None, 0)
    fill(scene, 300, 200, "dunkel")
    assert not scene.vision.mask[50, 60:95].any()  # Höhle dunkel
    assert scene.vision.mask[50, 10]


def own_allowed(level, figures, cell, feet_per_cell):
    """Referenz: Erlaubt ist hell überall, dämmrig und dunkel im eigenen Bereich jeder Figur
    (Rechnung aus test_unit31)."""
    from tests.test_unit31 import own_area

    result = []
    for x, y, diameter, dim, dark in figures:
        allowed = level == 2
        for stage, feet in ((1, dim), (0, dark)):
            if feet is None:
                allowed |= level == stage
            else:
                reach = feet / feet_per_cell * cell
                allowed |= (level == stage) & own_area(x, y, diameter, reach, level.shape)
        result.append(allowed)
    return result


@pytest.mark.parametrize("seed", range(4))
def test_vision_matches_reference_with_random_areas(seed):
    rng = np.random.default_rng(seed)
    ambient = ["hell", "dämmrig", "dunkel"][seed % 3]
    scene = make_scene(ambient, [])
    rows, cols = scene.light_areas.shape
    areas = rng.integers(0, 4, size=(rows, cols), dtype=np.uint8)
    areas[0, 0] = 1
    scene.set_light_areas_loaded(areas)
    figures = [(100.0, 200.0, 40.0, 30, 0), (420.0, 120.0, 40.0, None, 30)]
    for i, (x, y, _d, dim, dark) in enumerate(figures):
        add_figure(scene, f"p{i}", x, y, dim, dark)
    table = np.array([{"hell": 2, "dämmrig": 1, "dunkel": 0}[ambient], 2, 1, 0], dtype=np.uint8)
    level = table[areas]
    expected = np.zeros_like(level, dtype=bool)
    for allowed in own_allowed(level, figures, CELL, 5):
        expected |= allowed
    assert np.array_equal(scene.vision.mask, expected)


def test_caches_with_areas_in_bright_light():
    """M-e: Bei heller Grundhelligkeit mit Bereichen wirken Lichtquellen (Lichtkarte),
    ohne Bereiche werden die Zwischenspeicher wieder geleert."""
    scene = make_scene("hell", cave_walls(True))
    add_figure(scene, "p", 100, 200, None, 0)
    fill(scene, 300, 200, "dunkel")
    scene.add_light("torch", 260, 200)
    cache = scene._vision_provider.__closure__  # Zugriff nur für den Test
    vc = next(c.cell_contents for c in cache if isinstance(c.cell_contents, VisionCache))
    assert vc._light_values and vc._base is not None
    scene.undo_light_area()
    scene.set_light_on(next(iter(scene.lights)), False)
    assert not vc._light_values and vc._base is None


def test_area_change_updates_vision_key():
    scene = make_scene("hell", cave_walls(True))
    add_figure(scene, "p", 100, 200, None, 0)
    before = scene.vision
    fill(scene, 300, 200, "dunkel")
    assert scene.vision is not before
    assert ("areas_version", scene.light_areas_version) in scene._vision_key[2][0]


# --- Speichern (H2, M7, M-d) ---


def roundtrip(scene, tmp_path):
    map_path = tmp_path / "karte.png"
    if not map_path.exists():
        map_path.write_bytes(b"x")
    data = json.loads(json.dumps(scene_to_dict(scene, map_path, tmp_path)))
    return data, scene_from_dict(json.loads(json.dumps(data)), tmp_path)


def test_formats_with_and_without_areas(tmp_path):
    scene = make_scene(walls=cave_walls())
    data, loaded = roundtrip(scene, tmp_path)
    assert data["format"] == 3 and "light_areas" not in data
    assert set(loaded.scene.walls) == set(scene.walls)  # Format 3 lädt mit Wänden (H2)
    fill(scene, 300, 200, "dunkel")
    data, loaded = roundtrip(scene, tmp_path)
    assert data["format"] == 4 and "walls" in data
    assert np.array_equal(loaded.scene.light_areas, scene.light_areas)
    assert set(loaded.scene.walls) == set(scene.walls)
    scene.undo_light_area()
    data, _ = roundtrip(scene, tmp_path)
    assert data["format"] == 3 and "light_areas" not in data


def test_format4_without_walls_and_back_to_format2(tmp_path):
    scene = make_scene()
    scene.keeps_format3 = False
    scene.set_area_labeler(lambda walls: np.zeros(scene.light_areas.shape, dtype=np.int32))
    fill(scene, 10, 10, "dunkel")
    data, loaded = roundtrip(scene, tmp_path)
    assert data["format"] == 4 and data["walls"] == []
    assert loaded.scene.has_light_areas
    scene.undo_light_area()
    data, _ = roundtrip(scene, tmp_path)
    assert data["format"] == 2


def test_loaded_areas_without_undo(tmp_path):
    """M4: Nach dem Laden nimmt Strg+Z keinen Bereich zurück."""
    scene = make_scene(walls=cave_walls())
    fill(scene, 300, 200, "dunkel")
    _, loaded = roundtrip(scene, tmp_path)
    assert not loaded.scene.undo_light_area() and loaded.scene.has_light_areas
    assert not loaded.scene.has_unsaved_changes


def _broken_areas(data):
    return data["light_areas"]


@pytest.mark.parametrize(
    "breaker",
    [
        lambda d: d.pop("light_areas"),
        lambda d: d["light_areas"].update(extra=1),
        lambda d: d["light_areas"].pop("data"),
        lambda d: d["light_areas"].update(scale=8),
        lambda d: d["light_areas"].update(width=1),
        lambda d: d["light_areas"].update(height=True),
        lambda d: d["light_areas"].update(encoding="bits"),
        lambda d: d["light_areas"].update(data="kaputt!"),
        lambda d: d["light_areas"].update(
            data=sf.base64.b64encode(sf.zlib.compress(b"\x01")).decode()
        ),
        lambda d: d["light_areas"].update(
            data=sf.base64.b64encode(
                sf.zlib.compress(
                    bytes([4]) * (d["light_areas"]["width"] * d["light_areas"]["height"])
                )
            ).decode()
        ),
        lambda d: d["light_areas"].update(
            data=sf.base64.b64encode(
                sf.zlib.compress(bytes(d["light_areas"]["width"] * d["light_areas"]["height"]))
            ).decode()
        ),
        lambda d: d.update(format=3),
        lambda d: d["light_areas"].update(  # Bytes hinter dem Ende des Stroms (N3)
            data=sf.base64.b64encode(sf.base64.b64decode(d["light_areas"]["data"]) + b"x").decode()
        ),
    ],
    ids=[
        "fehlt",
        "fremd",
        "ohne_daten",
        "skalierung",
        "breite",
        "hoehe_bool",
        "kodierung",
        "base64",
        "laenge",
        "wert_4",
        "nur_null",
        "feld_in_format3",
        "rest_hinter_strom",
    ],
)
def test_broken_areas_abort_loading(tmp_path, breaker):
    """M7, M-d: Jeder Fehler bricht ab, nie still ohne Bereiche laden."""
    scene = make_scene(walls=cave_walls())
    fill(scene, 300, 200, "dunkel")
    data, _ = roundtrip(scene, tmp_path)
    breaker(data)
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


def test_save_with_areas_under_limit(tmp_path):
    """M-d: Speichern mit Bereichen auf der größten Karte unter 200 ms (Grenze für Speichern
    und Autosave)."""
    size = 5800
    scene = Scene(size, size)
    rng = np.random.default_rng(1)
    areas = np.zeros(scene.light_areas.shape, dtype=np.uint8)
    # Echte Bereiche sind Flächen, dazu ein Achtel der Karte als Rauschen (ungünstiger Fall)
    areas[200:700, 50:900] = 3
    areas[800:1400, 200:1300] = 1
    rows = areas.shape[0] // 8
    areas[:rows] = rng.integers(0, 4, size=(rows, areas.shape[1]), dtype=np.uint8)
    scene.set_light_areas_loaded(areas)
    map_path = tmp_path / "karte.png"
    map_path.write_bytes(b"x")
    best = min(
        _timed(lambda: save_scene(scene, map_path, tmp_path / "s.json", tmp_path)) for _ in range(3)
    )
    print(f"Speichern mit Bereichen: {best:.0f} ms")
    assert best < 200
    loaded = load_scene(tmp_path / "s.json", tmp_path)
    assert np.array_equal(loaded.scene.light_areas, areas)


# --- Spielerbild und Architektur ---


def test_areas_never_in_snapshot():
    scene = make_scene("hell", cave_walls(True))
    add_figure(scene, "p", 100, 200, None, 0)
    fill(scene, 300, 200, "dunkel")
    show(scene)
    snapshot = project(scene)
    areas = scene.light_areas
    for item in dataclasses.fields(snapshot):
        value = getattr(snapshot, item.name)
        assert value is not areas
    assert "light_areas" not in repr(snapshot) and "areas" not in repr(snapshot)


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


@pytest.mark.parametrize(
    ("folder", "forbidden"),
    [
        ("vision", ("PySide6", "dnd_tool.ui_", "dnd_tool.storage")),
        ("core", ("PySide6", "dnd_tool.vision", "dnd_tool.ui_", "dnd_tool.storage")),
        ("ui_dm", ("dnd_tool.vision", "dnd_tool.storage", "dnd_tool.app")),
    ],
)
def test_import_rules(folder, forbidden):
    """M-h: vision ohne Qt, core ohne vision, ui_dm ohne vision."""
    for path in sorted((SRC / folder).glob("*.py")):
        for name in _imports(path):
            assert not name.startswith(forbidden), f"{path.name}: {name}"
