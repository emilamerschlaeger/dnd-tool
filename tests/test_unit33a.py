"""Tests für Einheit 33a: Lichtquellen in Sicht und Speicher (F6, E-116 bis E-118)."""

import dataclasses
import json
import math

import numpy as np
import pytest

from dnd_tool.app import vision_provider
from dnd_tool.core.grid import Grid
from dnd_tool.core.player_snapshot import project
from dnd_tool.core.scene import MASK_SCALE, LightSource, Scene, Token
from dnd_tool.core.walls import DOOR, Wall
from dnd_tool.storage import scene_file as sf
from dnd_tool.storage.scene_file import scene_from_dict, scene_to_dict
from dnd_tool.vision.party import (
    BRIGHT_NO_GRID,
    LIGHT_AT_WALL,
    LIGHT_HIDDEN,
    LIGHT_NO_CARRIER_ORIGIN,
    LIGHT_OFF,
    LIGHT_SHINES,
    Figure,
    VisionCache,
    light_area_window,
    light_rect,
)
from dnd_tool.vision.polygon import visibility_polygon
from dnd_tool.vision.raster import mask_shape, polygon_mask, polygon_mask_window

S = MASK_SCALE
W, H = 600, 400
CELL = 40.0


# --- eigene Rechnung (Referenz) ---


def own_area(x, y, diameter, reach, shape, fallback):
    """Punktmitte im Fußabdruck (halboffen) oder Abstand kleiner reach. Abstand über das
    Klemmen auf das Rechteck. Licht: ohne Rückfall, reach 0 heißt leer."""
    rows, cols = shape
    if reach <= 0 and not fallback:
        return np.zeros(shape, dtype=bool)
    half = diameter / 2
    cx = (np.arange(cols) + 0.5) * S
    cy = (np.arange(rows) + 0.5) * S
    in_x = (cx >= x - half) & (cx < x + half)
    in_y = (cy >= y - half) & (cy < y + half)
    dx = cx - np.clip(cx, x - half, x + half)
    dy = cy - np.clip(cy, y - half, y + half)
    inside = (in_y[:, None] & in_x[None, :]) | (dy[:, None] ** 2 + dx[None, :] ** 2 < reach**2)
    if fallback and not inside.any():
        mx, my = math.floor(x / S), math.floor(y / S)
        if 0 <= mx < cols and 0 <= my < rows:
            inside[my, mx] = True
    return inside


def own_distance(x, y, a, b):
    """Abstand eines Punkts zur nächsten Strecke, eigene Schleife."""
    best = math.inf
    for (ax, ay), (bx, by) in zip(a, b, strict=True):
        dx, dy = bx - ax, by - ay
        length2 = dx * dx + dy * dy
        t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / length2))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def reference(scene):
    """Sicht nach Formel und Lichtkarte, aus Szene und Tokens direkt gelesen."""
    walls = list(scene.walls.values())
    cache = VisionCache(scene.map_width, scene.map_height)
    cache.compute(walls, [], BRIGHT_NO_GRID)
    a, b = cache.blocking_segments()
    shape = mask_shape(scene.map_width, scene.map_height)
    level = np.full(shape, {"dunkel": 0, "dämmrig": 1, "hell": 2}[scene.ambient_light])
    moving = scene.moving or {}
    light_moving = scene.light_moving or {}
    cell, fpc = scene.grid.cell_size, scene.feet_per_cell
    for light in scene.lights.values():
        if not light.on:
            continue
        if light.token_id is not None:
            token = scene.tokens[light.token_id]
            if not token.visible_to_players:
                continue
            x, y = moving.get(token.id, (token.x, token.y))
            diameter = scene.token_diameter(token)
            placement = cache.locate(x, y, diameter, True)
            if placement.origin is None or placement.status != "sieht":
                continue
            origin = placement.origin
        else:
            x, y = light_moving.get(light.id, (light.x, light.y))
            diameter = 0.0
            if own_distance(x, y, a, b) < 2.0:
                continue
            origin = (x, y)
        polygon = visibility_polygon(origin, cache._prepared, cache._blocking, group_size=None)
        lit = polygon_mask(polygon, scene.map_width, scene.map_height) & ~cache.near
        r_bright = light.bright / fpc * cell
        r_dim = (light.bright + light.dim) / fpc * cell
        bright = lit & own_area(x, y, diameter, r_bright, shape, False)
        dim = lit & own_area(x, y, diameter, r_dim, shape, False)
        level = np.maximum(level, np.where(bright, 2, np.where(dim, 1, 0)))
    union = np.zeros(shape, dtype=bool)
    for token in scene.tokens.values():
        if not token.gives_vision:
            continue
        x, y = moving.get(token.id, (token.x, token.y))
        diameter = scene.token_diameter(token)
        figure = Figure(
            token.id, x, y, diameter, token.visible_to_players, token.sight_dim, token.sight_dark
        )
        full = VisionCache(scene.map_width, scene.map_height).compute(
            walls, [figure], BRIGHT_NO_GRID
        )
        allowed = level == 2
        for stage, feet in ((1, token.sight_dim), (0, token.sight_dark)):
            if feet is None:
                allowed |= level == stage
            else:
                area = own_area(x, y, diameter, feet / fpc * cell, shape, True)
                allowed |= (level == stage) & area
        union |= full.mask & allowed
    return union


# --- Aufbau ---


def make_scene(ambient="dunkel", width=W, height=H):
    scene = Scene(width, height)
    scene.set_grid(Grid(0, 0, CELL))
    scene.set_vision_provider(vision_provider(scene))
    scene.set_ambient_light(ambient)
    return scene


def add_figure(scene, token_id, x, y, dim=None, dark=0):
    scene.add_token(Token(token_id, x, y, "#d03030", True, gives_vision=True))
    scene.set_token_sight(token_id, dim, dark)


def seen(scene, x, y):
    return bool(scene.vision.mask[int(y // S), int(x // S)])


def status(scene, light_id):
    return scene.vision.lights[light_id].status


# --- Maske im Fenster, Lichtbereich ---


@pytest.mark.parametrize("seed", range(10))
def test_polygon_mask_window_equals_full(seed):
    """N2 der zweiten Prüfung: gleich polygon_mask(...)[Fenster], auch am Rand."""
    rng = np.random.default_rng(seed)
    cache = VisionCache(W, H)
    walls = []
    for i in range(8):
        x, y = rng.uniform(20, W - 20), rng.uniform(20, H - 20)
        a = rng.uniform(0, math.pi)
        walls.append(Wall(f"w{i}", x, y, x + 90 * math.cos(a), y + 90 * math.sin(a)))
    cache.compute(walls, [], BRIGHT_NO_GRID)
    origin = (float(rng.uniform(5, W - 5)), float(rng.uniform(5, H - 5)))
    polygon = visibility_polygon(origin, cache._prepared, cache._blocking)
    full = polygon_mask(polygon, W, H)
    rows, cols = full.shape
    for _ in range(20):
        r0, c0 = int(rng.integers(0, rows)), int(rng.integers(0, cols))
        r1, c1 = int(rng.integers(r0 + 1, rows + 1)), int(rng.integers(c0 + 1, cols + 1))
        window = (r0, r1, c0, c1)
        assert np.array_equal(polygon_mask_window(polygon, W, H, window), full[r0:r1, c0:c1])


def test_light_area_zero_means_nothing_and_border_excluded():
    """H5 der Prüfung: R = 0 heißt nichts (auch kein Fußabdruck), kein Rückfall. Grenze
    genau R zählt nicht (E-113)."""
    assert light_rect(100, 100, 40, 0.0, (100, 150)) is None
    window = (0, 100, 0, 150)
    assert not light_area_window(100, 100, 40, 0.0, window).any()
    # Punktquelle bei x = 301, R = 600: Spalte 231 (Mitte 926) liegt genau auf R... hier
    # kleiner: Quelle (101, 200), R = 21: Mitte 122 Abstand 21 (nicht), 118 Abstand 17 (ja)
    area = light_area_window(101, 202, 0, 21.0, window)
    assert area[50, 29] and not area[50, 30]  # Mitten (118, 202) und (122, 202)
    carried = light_area_window(100, 100, 40, 4.0, window)
    assert carried[20:30, 20:30].all()  # Fußabdruck des Trägers voll


# --- Lichtkarte gegen eigene Rechnung ---


@pytest.mark.parametrize("seed", range(15))
def test_matches_reference_with_random_lights(seed):
    rng = np.random.default_rng(seed)
    scene = make_scene(str(rng.choice(["dämmrig", "dunkel"])))
    scene.set_feet_per_cell(int(rng.choice([5, 10])))
    walls = []
    for i in range(10):
        x, y = rng.uniform(20, W - 20), rng.uniform(20, H - 20)
        a = rng.uniform(0, math.pi)
        kind = DOOR if i < 2 else "wall"
        walls.append(
            Wall(f"w{i}", x, y, x + 90 * math.cos(a), y + 90 * math.sin(a), kind, bool(i == 0))
        )
    scene.set_walls(walls)
    sights = [None, 0, 30, 60]
    for i in range(2):
        add_figure(
            scene,
            f"p{i}",
            float(rng.uniform(60, W - 60)),
            float(rng.uniform(60, H - 60)),
            sights[int(rng.integers(4))],
            sights[int(rng.integers(4))],
        )
    for i in range(3):
        kind = str(rng.choice(["candle", "lamp", "lantern_hooded", "lantern_hood_down", "torch"]))
        if rng.random() < 0.5:
            light = scene.add_light(kind, float(rng.uniform(0, W)), float(rng.uniform(0, H)))
        else:
            token = Token(
                f"m{i}",
                float(rng.uniform(40, W - 40)),
                float(rng.uniform(40, H - 40)),
                "#202020",
                bool(rng.random() < 0.8),
                size_cells=float(rng.choice([0.5, 1.0, 2.0])),
            )
            scene.add_token(token)
            light = scene.carry_light(token.id, kind)
        if rng.random() < 0.2:
            scene.set_light_on(light.id, False)
    assert np.array_equal(scene.vision.mask, reference(scene))


def test_without_shining_lights_unchanged_and_bright_skips():
    """Ohne leuchtende Quellen gleich wie ohne Lichter. Bei hell keine Lichtrechnung."""
    scene = make_scene("dunkel")
    scene.set_walls([Wall("w", 200, 150, 400, 150)])
    add_figure(scene, "p", 300, 300, None, 30)
    before = scene.vision.mask.copy()
    light = scene.add_light("torch", 300, 100)
    scene.set_light_on(light.id, False)
    assert np.array_equal(scene.vision.mask, before)
    assert status(scene, light.id) == LIGHT_OFF
    scene.set_ambient_light("hell")
    scene.set_light_on(light.id, True)
    bright = scene.vision.mask.copy()
    scene.remove_light(light.id)
    assert np.array_equal(scene.vision.mask, bright)
    # Bei hell und ohne Spielerfiguren rechnet die Sicht keine Lichtkarte (M5, N8)
    from dnd_tool.vision.party import Light, LightInput

    source = LightInput(
        id="l1",
        x=300.0,
        y=100.0,
        diameter=0.0,
        visible=True,
        carried=False,
        bright=20,
        dim=20,
        on=True,
    )
    cache = VisionCache(W, H)
    figure = Figure("p", 300.0, 300.0, 40.0, True, None, 30)
    hell = Light(
        ambient="hell", cell=CELL, feet_per_cell=5, sources=(source,), areas=None, areas_version=0
    )
    dark = Light(
        ambient="dunkel", cell=CELL, feet_per_cell=5, sources=(source,), areas=None, areas_version=0
    )
    cache.compute([], [figure], hell)
    cache.compute([], [], dark)
    assert cache.light_values_computed == 0 and cache.light_polygons_computed == 0
    cache.compute([], [figure], dark)
    assert cache.light_values_computed == 1  # Gegenprobe


def test_status_also_without_figures_and_when_bright():
    """M6 der zweiten Prüfung: Status stimmt auch bei hell und ohne Spielerfiguren."""
    scene = make_scene("hell")
    scene.set_walls([Wall("w", 100, 200, 500, 200)])
    on_wall = scene.add_light("torch", 300, 200)
    free = scene.add_light("torch", 300, 300)
    assert status(scene, on_wall.id) == LIGHT_AT_WALL
    assert status(scene, free.id) == LIGHT_SHINES


# --- Lecktests (Pflicht, H2, H3, M7) ---


def test_wall_blocks_light():
    """Schatten hinter einer Wand bleibt dunkel, Licht mit Sichtlinie sichtbar, Licht
    hinter der Wand der Figur unsichtbar."""
    scene = make_scene()
    scene.set_walls([Wall("w", 200, 150, 400, 150)])
    add_figure(scene, "p", 300, 350, None, 0)
    scene.add_light("torch", 300, 100)
    assert not seen(scene, 300, 170)  # im Schatten der Wand
    assert seen(scene, 150, 100)  # beleuchtet, Sichtlinie frei
    assert not seen(scene, 300, 120)  # beleuchtet, aber hinter der Wand für die Figur


def test_closed_door_blocks_light_open_lets_it_in():
    scene = make_scene()
    scene.set_walls(
        [
            Wall("a", 300, 0, 300, 150),
            Wall("d", 300, 150, 300, 250, DOOR, False),
            Wall("b", 300, 250, 300, 400),
        ]
    )
    add_figure(scene, "p", 150, 200, None, 0)
    scene.add_light("torch", 450, 200)
    assert not seen(scene, 250, 200)
    scene.toggle_door("d")
    assert seen(scene, 250, 200)


def test_light_out_of_sight_lights_visible_area():
    """M7: Die Quelle selbst liegt außerhalb der Sichtlinie, ihr beleuchteter Bereich in
    der Sichtlinie ist sichtbar (erwartet)."""
    scene = make_scene()
    scene.set_walls([Wall("w", 300, 0, 300, 120)])
    add_figure(scene, "p", 100, 200, None, 0)
    scene.add_light("torch", 350, 50)
    assert seen(scene, 350, 250)
    assert not seen(scene, 350, 50)


def test_thin_wall_light_only_on_its_side():
    scene = make_scene()
    scene.set_walls([Wall("w", 300, 0, 300, 400)])
    add_figure(scene, "p", 150, 200, None, 0)
    scene.add_light("torch", 310, 200)
    assert not seen(scene, 290, 200)


@pytest.mark.parametrize(
    ("x", "y", "shines"),
    [
        (300, 200, False),  # auf der Wand
        (300, 201.999, False),  # knapp unter 2 px
        (300, 202.0, True),  # genau 2 px
        (100, 200, False),  # Endpunkt
        (90, 200, True),  # Verlängerung, 10 px
        (2.0, 2.0, True),  # Ecke der Karte (geklemmt)
    ],
)
def test_free_light_near_wall(x, y, shines):
    """H2 der Prüfung, M7 der zweiten Prüfung."""
    scene = make_scene()
    scene.set_walls([Wall("w", 100, 200, 500, 200)])
    add_figure(scene, "p", 300, 100, None, 0)
    light = scene.add_light("torch", x, y)
    assert (status(scene, light.id) == LIGHT_SHINES) is shines
    if x == 300 and shines:  # direkt unter der Wand: oben bleibt dunkel (kein Leck)
        assert not seen(scene, 300, 150)
    if (x, y) == (300, 202.0):  # Gegenprobe: unten ist es hell
        assert status(scene, light.id) == LIGHT_SHINES


def test_light_on_door_closed_and_open():
    scene = make_scene()
    scene.set_walls([Wall("d", 100, 200, 500, 200, DOOR, False)])
    light = scene.add_light("torch", 300, 200)
    assert status(scene, light.id) == LIGHT_AT_WALL
    scene.toggle_door("d")
    assert status(scene, light.id) == LIGHT_SHINES


def test_wall_drawn_later_over_light():
    scene = make_scene()
    light = scene.add_light("torch", 300, 300)
    assert status(scene, light.id) == LIGHT_SHINES
    scene.set_walls([Wall("w", 100, 300, 500, 300)])
    assert status(scene, light.id) == LIGHT_AT_WALL


def test_edge_clamping():
    """H1 der zweiten Prüfung: freie Quellen 2 px vom Rand."""
    scene = make_scene()
    light = scene.add_light("torch", -50, 9999)
    assert (light.x, light.y) == (2.0, H - 2.0)
    scene.move_light(light.id, W + 5, -1)
    assert (light.x, light.y) == (W - 2.0, 2.0)
    assert status(scene, light.id) == LIGHT_SHINES


def test_hidden_carrier_gives_no_light():
    """H3 b: Das Licht eines versteckten Tokens wirkt nicht."""
    scene = make_scene()
    add_figure(scene, "p", 100, 200, None, 0)
    scene.add_token(Token("m", 300, 200, "#202020", False))
    light = scene.carry_light("m", "torch")
    assert status(scene, light.id) == LIGHT_HIDDEN
    assert not seen(scene, 260, 200)
    scene.set_visibility("m", True)
    assert status(scene, light.id) == LIGHT_SHINES and seen(scene, 260, 200)


def test_carrier_without_origin_gives_no_light():
    """H3 c: Träger halbiert (Mitte auf der Wand, gleiche Hälften): Licht wirkt nicht."""
    scene = make_scene()
    scene.set_walls([Wall("w", 0, 200, 600, 200)])
    scene.add_token(Token("m", 300, 200, "#202020", True))
    light = scene.carry_light("m", "torch")
    assert status(scene, light.id) == LIGHT_NO_CARRIER_ORIGIN


# --- Gedächtnis, Benachrichtigung, Schlüssel ---


def released(scene):
    scene.reveal_all()
    scene.cover_all()
    scene.release_to_players()
    scene.set_auto_vision(True)
    return scene


def test_dropping_monster_with_torch_writes_no_memory_but_notifies():
    """H1 der Prüfung, M1 der zweiten Prüfung."""
    scene = released(make_scene())
    add_figure(scene, "p", 100, 200, None, 0)
    scene.add_token(Token("m", 300, 200, "#202020", True))
    scene.carry_light("m", "torch")
    known = scene.fog.mask_copy().sum()
    calls = []
    scene.subscribe(lambda: calls.append(1))
    before = scene.vision.mask.copy()
    scene.begin_move(["m"])
    scene.move_token("m", 400, 200)
    assert np.array_equal(scene.vision.mask, before)  # Licht an der Startposition
    count = len(calls)
    scene.end_move()
    assert len(calls) == count + 1  # Spielerbild wird neu gezeichnet
    assert not np.array_equal(scene.vision.mask, before)
    assert scene.fog.mask_copy().sum() == known  # kein Gedächtnis
    # Gegenprobe: Spielerfigur ablegen schreibt Gedächtnis
    scene.begin_move(["p"])
    scene.move_token("p", 140, 200)
    scene.end_move()
    assert scene.fog.mask_copy().sum() > known


def test_light_changes_write_no_memory():
    scene = released(make_scene())
    add_figure(scene, "p", 100, 200, None, 0)
    known = scene.fog.mask_copy().sum()
    light = scene.add_light("torch", 250, 200)
    scene.set_light_values(light.id, 30, 30)
    scene.set_light_on(light.id, False)
    scene.set_light_on(light.id, True)
    scene.begin_light_move([light.id])
    scene.move_light(light.id, 300, 250)
    scene.end_light_move()
    assert scene.fog.mask_copy().sum() == known


def test_light_drag_uses_start_position_until_release():
    scene = make_scene()
    add_figure(scene, "p", 100, 200, None, 0)
    light = scene.add_light("torch", 250, 200)
    before = scene.vision.mask.copy()
    scene.begin_light_move([light.id])
    scene.move_light(light.id, 450, 300)
    assert np.array_equal(scene.vision.mask, before)
    scene.end_light_move()
    assert not np.array_equal(scene.vision.mask, before)


@pytest.mark.parametrize("change", ["position", "size", "visibility", "values", "feet", "grid"])
def test_carried_light_recomputes_on_every_resolved_value(change):
    """H4 der Prüfung: Schlüssel mit aufgelösten Werten des Trägers. Träger in der Mitte
    eines Felds: Ein Größenwechsel (1 zu 3) rastet nicht um und ändert nur den Durchmesser."""
    scene = make_scene()
    add_figure(scene, "p", 100, 220, None, 0)
    scene.add_token(Token("m", 300, 220, "#202020", True))
    light = scene.carry_light("m", "torch")
    before = scene.vision.mask.copy()
    if change == "size":
        scene.set_token_size("m", 3.0)
        assert (scene.tokens["m"].x, scene.tokens["m"].y) == (300, 220)  # nur der Durchmesser
    elif change == "position":
        scene.move_token("m", 330, 220)
    elif change == "visibility":
        scene.set_visibility("m", False)
    elif change == "values":
        scene.set_light_values(light.id, 5, 5)
    elif change == "feet":
        scene.set_feet_per_cell(10)
    else:
        scene.set_grid(Grid(0, 0, 20))
    assert not np.array_equal(scene.vision.mask, before)
    assert np.array_equal(scene.vision.mask, reference(scene))


def test_switching_and_values_do_not_recompute_polygon():
    """M5 der zweiten Prüfung: Polygon je Ursprung, Werte und An/Aus rechnen es nicht neu.
    Türwechsel leert, Zwischenspeicher hält nur aktuelle Quellen (N5)."""
    cache = VisionCache(W, H)
    from dnd_tool.vision.party import Light, LightInput

    def light(on=True, bright=20, x=300.0):
        source = LightInput(
            id="l1",
            x=x,
            y=100.0,
            diameter=0.0,
            visible=True,
            carried=False,
            bright=bright,
            dim=20,
            on=on,
        )
        return Light(
            ambient="dunkel",
            cell=CELL,
            feet_per_cell=5,
            sources=(source,),
            areas=None,
            areas_version=0,
        )

    figure = Figure("p", 300.0, 300.0, 40.0, True, None, 0)
    walls = [Wall("d", 0, 200, 250, 200, DOOR, False)]
    cache.compute(walls, [figure], light())
    polygons = cache.light_polygons_computed
    cache.compute(walls, [figure], light(on=False))
    cache.compute(walls, [figure], light(bright=30))
    assert cache.light_polygons_computed == polygons
    for step in range(20):
        cache.compute(walls, [figure], light(x=200.0 + step))
        assert len(cache._light_polygons) <= 1 and len(cache._light_values) <= 1
    walls = [Wall("d", 0, 200, 250, 200, DOOR, True)]
    count = cache.light_polygons_computed
    cache.compute(walls, [figure], light(x=219.0))
    assert cache.light_polygons_computed == count + 1  # Tür offen: neu


# --- Löschen, Ablegen, Tragen, Duplizieren, Grid ---


def test_remove_token_removes_light_in_one_change():
    scene = make_scene()
    scene.add_token(Token("m", 300, 200, "#202020", True))
    light = scene.carry_light("m", "torch")
    calls = []
    scene.subscribe(lambda: calls.append(1))
    scene.remove_token("m")
    assert light.id not in scene.lights and len(calls) == 1


def test_duplicate_does_not_copy_light():
    scene = make_scene()
    scene.add_token(Token("m", 300, 200, "#202020", True))
    scene.carry_light("m", "torch")
    copy = scene.duplicate_token("m")
    assert scene.carried_light(copy.id) is None and len(scene.lights) == 1


def test_drop_light_at_carrier_origin_and_carry_replace():
    scene = make_scene()
    scene.add_token(Token("m", 300, 200, "#202020", True))
    light = scene.carry_light("m", "candle")
    with pytest.raises(ValueError):
        scene.carry_light("m", "torch")  # trägt schon eins: nur mit Rückfrage
    light = scene.carry_light("m", "torch", replace=True)
    assert len(scene.lights) == 1 and scene.lights[light.id].kind == "torch"
    origin = scene.vision.lights[light.id].origin
    scene.drop_light(light.id)
    dropped = scene.lights[light.id]
    assert dropped.token_id is None and (dropped.x, dropped.y) == origin
    assert status(scene, light.id) == LIGHT_SHINES


def test_lights_need_grid_and_grid_cannot_be_removed():
    scene = Scene(W, H)
    with pytest.raises(ValueError):
        scene.add_light("torch", 100, 100)
    scene.set_grid(Grid(0, 0, CELL))
    scene.add_light("torch", 100, 100)
    with pytest.raises(ValueError):
        scene.set_grid(None)
    with pytest.raises(ValueError):
        scene.add_light("bonfire", 100, 100)


@pytest.mark.parametrize("values", [(0, 0), (7, 5), (125, 0), (True, 5), (20.0, 5), (-5, 5)])
def test_light_values_rejected(values):
    scene = make_scene()
    light = scene.add_light("torch", 100, 100)
    with pytest.raises(ValueError):
        scene.set_light_values(light.id, *values)


# --- Kennwort-Test ---


@pytest.mark.parametrize(("mx", "visible"), [(450, False), (150, True)])
def test_secret_monster_in_light(mx, visible):
    """Monster im Licht hinter der Wand unsichtbar, im Licht mit Sichtlinie sichtbar. Art
    und ID der Lichtquelle nie im Spielerbild (N5)."""
    scene = make_scene()
    scene.set_walls([Wall("w", 300, 0, 300, 400)])
    add_figure(scene, "p", 100, 200, None, 0)
    scene.reveal_all()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.add_light("torch", 450, 200)
    scene.add_light("lantern_hooded", 150, 300)
    scene.add_token(Token("SECRET", mx, 200, "#202020", True))
    snapshot = project(scene)
    assert ("SECRET" in {t.id for t in snapshot.tokens}) is visible
    text = repr(snapshot)
    for word in ("torch", "lantern", "l1", "l2", "bright", "LightSource"):
        assert word not in text


# --- Speichern und Laden ---


def roundtrip(scene, tmp_path):
    map_path = tmp_path / "karte.png"
    map_path.write_bytes(b"x")
    data = json.loads(json.dumps(scene_to_dict(scene, map_path, tmp_path)))
    return data, scene_from_dict(json.loads(json.dumps(data)), tmp_path)


def light_scene():
    scene = make_scene()
    scene.add_token(Token("m", 300, 200, "#202020", True))
    scene.add_light("lamp", 100.5, 50.25)
    carried = scene.carry_light("m", "torch")
    scene.set_light_values(carried.id, 25, 10)
    scene.set_light_on(carried.id, False)
    return scene


def test_lights_roundtrip_in_format2(tmp_path):
    data, loaded = roundtrip(light_scene(), tmp_path)
    assert data["format"] == 2 and data["next_light_number"] == 3
    assert data["lights"] == [
        {"id": "l1", "kind": "lamp", "bright": 15, "dim": 30, "on": True, "x": 100.5, "y": 50.25},
        {"id": "l2", "kind": "torch", "bright": 25, "dim": 10, "on": False, "token": "m"},
    ]
    lights = loaded.scene.lights
    assert lights["l1"] == LightSource("l1", "lamp", 15, 30, True, 100.5, 50.25, None)
    assert lights["l2"] == LightSource("l2", "torch", 25, 10, False, None, None, "m")
    assert loaded.scene.next_light_number == 3


def test_no_lights_no_field(tmp_path):
    data, loaded = roundtrip(make_scene(), tmp_path)
    assert "lights" not in data and loaded.scene.lights == {}


@pytest.mark.parametrize(
    "broken",
    [
        lambda d: d["lights"][0].update(extra=1),
        lambda d: d["lights"][0].pop("on"),
        lambda d: d["lights"][0].update(kind="bonfire"),
        lambda d: d["lights"][0].update(bright=0, dim=0),
        lambda d: d["lights"][0].update(bright=7),
        lambda d: d["lights"][0].update(bright=True),
        lambda d: d["lights"][0].update(bright=15.0),
        lambda d: d["lights"][0].update(on=1),
        lambda d: d["lights"][0].update(x=1.0),
        lambda d: d["lights"][0].update(y=float("nan")),
        lambda d: d["lights"][0].update(x="100"),
        lambda d: d["lights"][1].update(token="unbekannt"),
        lambda d: d["lights"].append(dict(d["lights"][1], id="l9")),
        lambda d: d["lights"][1].update(id="l1"),
        lambda d: d["lights"][1].update(x=5.0),
        lambda d: d.pop("next_light_number"),
        lambda d: d.update(grid=None),
    ],
    ids=[
        "extra",
        "fehlt",
        "art",
        "null",
        "wert",
        "bool",
        "float",
        "on",
        "rand",
        "nan",
        "text",
        "token",
        "zwei_am_token",
        "doppelt",
        "beides",
        "zaehler",
        "ohne_grid",
    ],
)
def test_broken_lights_abort_loading(tmp_path, broken):
    data, _ = roundtrip(light_scene(), tmp_path)
    broken(data)
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


def test_every_light_field_is_saved():
    assert {f.name for f in dataclasses.fields(LightSource)} == sf.LIGHT_SAVED


@pytest.mark.parametrize(
    "broken",
    [
        lambda d: d.update(lights={"l1": 1}),
        lambda d: d["lights"].__setitem__(0, "Fackel"),
        lambda d: d.update(next_light_number=0),
        lambda d: d.update(next_light_number=True),
        lambda d: d.update(next_light_number="3"),
    ],
    ids=["kein_array", "kein_objekt", "zaehler_null", "zaehler_bool", "zaehler_text"],
)
def test_more_broken_light_files(tmp_path, broken):
    """N5 der Prüfung nach dem Bau 33."""
    data, _ = roundtrip(light_scene(), tmp_path)
    broken(data)
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


def test_light_counter_alone_is_checked(tmp_path):
    """N5: next_light_number ohne Lichter wird geprüft und übernommen, nicht still
    übergangen."""
    data, _ = roundtrip(make_scene(), tmp_path)
    data["next_light_number"] = 7
    assert scene_from_dict(data, tmp_path).scene.next_light_number == 7
    data["next_light_number"] = -1
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


# --- Nacharbeit nach der Prüfung nach dem Bau 33 ---


@pytest.mark.parametrize("case", ["aus", "versteckt"])
def test_drop_uses_carrier_origin_when_off_or_hidden(case):
    """M1: Großes Token (2 Felder), Wand bis zu seiner Mitte: Der Ursprung liegt neben der
    Mitte. Auch bei ausgeschaltetem Licht oder verstecktem Träger landet die Quelle dort und
    nicht auf der Wand."""
    scene = make_scene()
    scene.set_walls([Wall("w", 200, 100, 200, 200)])
    scene.add_token(Token("m", 200, 200, "#202020", True, size_cells=2.0))
    light = scene.carry_light("m", "torch")
    origin_on = scene.vision.lights[light.id].origin
    assert origin_on is not None and origin_on != (200.0, 200.0)
    if case == "aus":
        scene.set_light_on(light.id, False)
    else:
        scene.set_visibility("m", False)
    assert scene.vision.lights[light.id].origin == origin_on
    scene.drop_light(light.id)
    dropped = scene.lights[light.id]
    assert (dropped.x, dropped.y) == origin_on
    scene.set_light_on(light.id, True)
    assert status(scene, light.id) == LIGHT_SHINES


def test_carried_origin_beside_centre_by_hand():
    """M6: Erwartung von Hand, unabhängig von den Vergleichsrechnungen. Token (1 Feld) mit
    Mitte (300, 220) genau am Anfang einer Wand (300, 220)-(600, 220). Ursprung ist der
    nächste freie Maskenpunkt mit 2 px Abstand: (298, 218) (Gleichstand: kleineres y, dann
    kleineres x). Fackel 20/20 bei 5 Fuß pro Feld und Feld 40: hell bis 160 px ab dem Feld.
    Figur bei (200, 220) sieht im Dunkeln nichts außer Licht:
    - (400, 180): über der Wand, beleuchtet, Sichtlinie frei: sichtbar
    - (400, 260): unter der Wand, vom Ursprung aus im Schatten: nicht sichtbar
    - (250, 260): links unten, beleuchtet, Sichtlinie frei: sichtbar"""
    scene = make_scene()
    scene.set_walls([Wall("w", 300, 220, 600, 220)])
    add_figure(scene, "p", 200, 220, None, 0)
    scene.add_token(Token("m", 300, 220, "#202020", True))
    light = scene.carry_light("m", "torch")
    assert scene.vision.lights[light.id].origin == (298.0, 218.0)
    assert seen(scene, 400, 180)
    assert not seen(scene, 400, 260)
    assert seen(scene, 250, 260)


def test_no_light_through_wall_at_map_edge():
    """N4: Wand bis zum Kartenrand, Licht 3 px darunter am Rand: oben bleibt es dunkel,
    unten ist es hell (Positivkontrolle)."""
    scene = make_scene()
    scene.set_walls([Wall("w", 0, 200, 300, 200)])
    add_figure(scene, "oben", 100, 100, None, 0)
    add_figure(scene, "unten", 100, 300, None, 0)
    light = scene.add_light("torch", 2, 203)
    assert status(scene, light.id) == LIGHT_SHINES
    assert not seen(scene, 50, 150)
    assert seen(scene, 50, 250)


def test_caches_emptied_when_bright():
    """N7: Ohne Lichtkarte (hell) hält der Zwischenspeicher keine alten Lichtpolygone."""
    from dnd_tool.vision.party import Light, LightInput

    source = LightInput(
        id="l1",
        x=300.0,
        y=100.0,
        diameter=0.0,
        visible=True,
        carried=False,
        bright=20,
        dim=20,
        on=True,
    )
    figure = Figure("p", 300.0, 300.0, 40.0, True, None, 0)
    cache = VisionCache(W, H)
    cache.compute(
        [],
        [figure],
        Light(
            ambient="dunkel",
            cell=CELL,
            feet_per_cell=5,
            sources=(source,),
            areas=None,
            areas_version=0,
        ),
    )
    assert cache._light_polygons and cache._light_values
    cache.compute(
        [],
        [figure],
        Light(
            ambient="hell",
            cell=CELL,
            feet_per_cell=5,
            sources=(source,),
            areas=None,
            areas_version=0,
        ),
    )
    assert not cache._light_polygons and not cache._light_values
