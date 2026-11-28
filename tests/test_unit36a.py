"""Tests für Einheit 36a (F6 Lichtbereiche, E-132 bis E-135): Modell, Beschriftung, Sicht
und Speichern, ohne Oberfläche."""

import ast
import dataclasses
import json
import random
import time
from collections import deque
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
from dnd_tool.vision.areas import blocked_edges, label_regions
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


# --- Beschriftung: Verbindungen gegen eine geometrische Referenz (M-b) ---


def _touch(p1, p2, q1, q2, eps=1e-9):
    """Berühren oder schneiden sich die Strecken p1p2 und q1q2? Unabhängige Rechnung."""

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def on(o, a, p):
        return (
            min(o[0], a[0]) - eps <= p[0] <= max(o[0], a[0]) + eps
            and min(o[1], a[1]) - eps <= p[1] <= max(o[1], a[1]) + eps
        )

    d1, d2 = cross(q1, q2, p1), cross(q1, q2, p2)
    d3, d4 = cross(p1, p2, q1), cross(p1, p2, q2)
    if ((d1 > eps and d2 < -eps) or (d1 < -eps and d2 > eps)) and (
        (d3 > eps and d4 < -eps) or (d3 < -eps and d4 > eps)
    ):
        return True
    return (
        (abs(d1) <= eps and on(q1, q2, p1))
        or (abs(d2) <= eps and on(q1, q2, p2))
        or (abs(d3) <= eps and on(p1, p2, q1))
        or (abs(d4) <= eps and on(p1, p2, q2))
    )


def reference_edges(prepared):
    rows, cols = -(-prepared.height // S), -(-prepared.width // S)
    segs = [
        (tuple(a), tuple(b))
        for a, b, border in zip(prepared.a, prepared.b, prepared.is_border, strict=True)
        if not border
    ]
    right = np.zeros((rows, cols - 1), dtype=bool)
    down = np.zeros((rows - 1, cols), dtype=bool)
    for r in range(rows):
        for c in range(cols):
            p = ((c + 0.5) * S, (r + 0.5) * S)
            if c + 1 < cols:
                q = ((c + 1.5) * S, p[1])
                right[r, c] = any(_touch(p, q, a, b) for a, b in segs)
            if r + 1 < rows:
                q = (p[0], (r + 1.5) * S)
                down[r, c] = any(_touch(p, q, a, b) for a, b in segs)
    return right, down


def reference_labels(right, down):
    rows, cols = down.shape[0] + 1, right.shape[1] + 1
    labels = -np.ones((rows, cols), dtype=int)
    current = 0
    for r0 in range(rows):
        for c0 in range(cols):
            if labels[r0, c0] >= 0:
                continue
            labels[r0, c0] = current
            todo = deque([(r0, c0)])
            while todo:
                r, c = todo.popleft()
                steps = []
                if c + 1 < cols and not right[r, c]:
                    steps.append((r, c + 1))
                if c > 0 and not right[r, c - 1]:
                    steps.append((r, c - 1))
                if r + 1 < rows and not down[r, c]:
                    steps.append((r + 1, c))
                if r > 0 and not down[r - 1, c]:
                    steps.append((r - 1, c))
                for nr, nc in steps:
                    if labels[nr, nc] < 0:
                        labels[nr, nc] = current
                        todo.append((nr, nc))
            current += 1
    return labels


def same_partition(a, b):
    pairs = set(zip(a.ravel().tolist(), b.ravel().tolist(), strict=True))
    return len(pairs) == len(set(a.ravel().tolist())) == len(set(b.ravel().tolist()))


def random_walls(rng, width, height, count):
    walls = []
    for i in range(count):
        x1, y1 = rng.uniform(0, width), rng.uniform(0, height)
        if rng.random() < 0.3:  # auch genau auf Zellmitten und waagerecht/senkrecht
            x1 = (int(x1 // S) + 0.5) * S
        x2 = x1 + rng.uniform(-40, 40) if rng.random() < 0.7 else x1
        y2 = y1 + rng.uniform(-40, 40) if rng.random() < 0.7 else y1
        if (x1, y1) == (x2, y2):
            continue
        kind = DOOR if rng.random() < 0.2 else WALL
        walls.append(Wall(f"r{i}", x1, y1, x2, y2, kind, rng.random() < 0.5))
    return walls


@pytest.mark.parametrize("seed", range(6))
def test_edges_and_labels_match_reference(seed):
    rng = random.Random(seed)
    width, height = 120, 88
    prepared = prepare(random_walls(rng, width, height, 14), width, height)
    right, down = blocked_edges(prepared)
    ref_right, ref_down = reference_edges(prepared)
    assert np.array_equal(right, ref_right) and np.array_equal(down, ref_down)
    assert same_partition(label_regions(prepared), reference_labels(ref_right, ref_down))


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
    # Nachbarn über Eck auf beiden Seiten der Linie sind getrennt
    assert labels[10, 40] != labels[40, 10]


def test_gap_leaks_and_small_gap_closes():
    """Eine Lücke von 40 px läuft aus, eine von 3 px an fester Lage nicht (N7)."""

    def labels_for(gap_from, gap_to):
        walls = [
            Wall("a", 0, 200, gap_from, 200, WALL),
            Wall("b", gap_to, 200, 600, 200, WALL),
        ]
        return label_regions(prepare(walls, W, H))

    wide = labels_for(280, 320)
    assert wide[10, 10] == wide[90, 10]
    narrow = labels_for(286.5, 289.5)  # zwischen den Zellmitten 286 und 290
    assert narrow[10, 10] != narrow[90, 10]


def test_labels_cached_per_wall_shape_not_door_state():
    cache = VisionCache(W, H)
    walls = cave_walls(door_open=False)
    first = cache.area_labels(walls)
    again = cache.area_labels(cave_walls(door_open=True))  # nur Türzustand
    assert again is first and cache.labels_computed == 1
    cache.area_labels([*walls, Wall("x", 10, 10, 50, 10, WALL)])
    assert cache.labels_computed == 2


def test_labeling_large_serpentine_under_limit():
    """M-a: größte Karte (2,1 Mio. Zellen) mit 144 Kehren und schrägen Wänden. Die
    Vorschau ist Beschriftung plus Nachschlagen."""
    size = 5800
    walls = []
    for i, y in enumerate(range(40, size - 40, 40)):
        x1, x2 = (200, size) if i % 2 else (0, size - 200)
        walls.append(Wall(f"w{i}", x1, y, x2, y, WALL))
    for j in range(60):
        walls.append(Wall(f"s{j}", 100 + j * 90, 100, 300 + j * 90, 5700, WALL))
    # Neuer Zwischenspeicher je Lauf: Vorbereitung der Wände und Beschriftung, wie beim
    # ersten Klick nach einer Wandänderung, dazu das Nachschlagen
    best = min(
        _timed(lambda: VisionCache(size, size).area_labels(walls)[700, 700]) for _ in range(3)
    )
    print(f"Beschriftung 2,1 Mio. Zellen mit Vorbereitung: {best:.0f} ms")
    assert best < 200


def _timed(action):
    start = time.perf_counter()
    action()
    return (time.perf_counter() - start) * 1000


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
