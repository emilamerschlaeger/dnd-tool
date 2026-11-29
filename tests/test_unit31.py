"""Tests für Einheit 31 und 31b: Sichtweiten in Fuß, runder Bereich, Grundhelligkeit und
Fuß pro Feld (F5, E-109 bis E-113)."""

import json
import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import QEvent, QPoint, Qt  # noqa: E402
from PySide6.QtGui import QColor, QContextMenuEvent, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialog, QMenu  # noqa: E402

from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import FEET_PER_CELL_CHOICES, MASK_SCALE, Scene, Token  # noqa: E402
from dnd_tool.core.walls import Wall  # noqa: E402
from dnd_tool.storage.scene_file import (  # noqa: E402
    autosave_file,
    scene_file,
    scene_from_dict,
    scene_to_dict,
)
from dnd_tool.ui_dm import window as window_module  # noqa: E402
from dnd_tool.ui_dm.scene_settings_dialog import LOAD_TEXT, SceneSettingsDialog  # noqa: E402
from dnd_tool.ui_dm.window import NEW_SCENE, DmWindow, sight_label  # noqa: E402
from dnd_tool.vision.party import (  # noqa: E402
    BRIGHT_NO_GRID,
    Figure,
    Light,
    VisionCache,
    sight_area,
)

S = MASK_SCALE
W, H = 600, 400

# Echte Abfragen, bevor die automatischen Antworten aus conftest sie ersetzen (Import vor
# den Fixtures)
REAL_ASK_SCENE_SETTINGS = DmWindow.ask_scene_settings
REAL_ASK_LOAD_SETTINGS = DmWindow.ask_load_settings


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def light(ambient, cell, feet_per_cell=5):
    return Light(
        ambient=ambient,
        cell=cell,
        feet_per_cell=feet_per_cell,
        sources=(),
        areas=None,
        areas_version=0,
    )


def own_area(x, y, diameter, reach, shape):
    """Eigene Rechnung des Bereichs (E-113): Punktmitte im Fußabdruck (halboffen) oder
    Abstand zum Fußabdruck kleiner als ``reach`` Pixel. Abstand über das Klemmen auf das
    Rechteck, nicht wie im Code getrennt nach Seiten. Ohne Punkt der Punkt unter der Mitte."""
    rows, cols = shape
    half = diameter / 2
    cx = (np.arange(cols) + 0.5) * S
    cy = (np.arange(rows) + 0.5) * S
    in_x = (cx >= x - half) & (cx < x + half)
    in_y = (cy >= y - half) & (cy < y + half)
    dx = cx - np.clip(cx, x - half, x + half)
    dy = cy - np.clip(cy, y - half, y + half)
    inside = (in_y[:, None] & in_x[None, :]) | (dy[:, None] ** 2 + dx[None, :] ** 2 < reach**2)
    if not inside.any():
        mx, my = math.floor(x / S), math.floor(y / S)
        if 0 <= mx < cols and 0 <= my < rows:
            inside[my, mx] = True
    return inside


def fig(fid, x, y, diameter, dim=None, dark=None, visible=True):
    return Figure(fid, x, y, diameter, visible, dim, dark)


def full_mask(walls, figure, w=W, h=H):
    return VisionCache(w, h).compute(walls, [figure], BRIGHT_NO_GRID).mask.copy()


# --- Bereich der Sichtweite ---


@pytest.mark.parametrize("cell", [50.0, 70.0])
@pytest.mark.parametrize("size", [0.5, 1, 2, 3])
@pytest.mark.parametrize("feet", [0, 30, 60])
def test_area_is_round_around_footprint(cell, size, feet):
    """Rund um den Fußabdruck (E-113), um die Mitte, je Größe und Feldgröße. Zelle 70 mit
    Ursprung 0: Kanten treffen Maskenmitten genau (M-e)."""
    diameter = size * cell
    x = y = 3.5 * cell if size != 2 else 4 * cell
    reach = feet / 5 * cell
    f = fig("f", x, y, diameter, dark=feet)
    full = full_mask([], f, 1000, 1000)
    got = VisionCache(1000, 1000).compute([], [f], light("dunkel", cell)).mask
    assert np.array_equal(got, full & own_area(x, y, diameter, reach, full.shape))


def test_diagonal_shorter_than_straight():
    """Rund statt Quadrat (N9): gerade reicht die Sicht bis R hinter den Fußabdruck,
    diagonal nur bis R/√2 je Achse."""
    f = fig("f", 500, 500, 40, dark=60)  # 60 Fuß, 5 Fuß pro Feld, Feld 40: R = 480
    got = VisionCache(1200, 1200).compute([], [f], light("dunkel", 40.0)).mask
    assert got[125, 249]  # gerade: Mitte 998, Abstand 478
    assert not got[249, 249]  # Quadrat-Ecke: Abstand je Achse 478, zusammen 676
    assert got[214, 214]  # diagonal: je Achse 338, zusammen 478
    assert not got[215, 215]  # je Achse 342, zusammen 483,7


def test_point_exactly_on_reach_is_not_visible():
    """M1 zu Plan 31b: Ein Punkt genau im Abstand R zählt nicht (kleiner als R)."""
    f = fig("f", 301, 400, 50, dark=120)  # 120 Fuß, 10 Fuß pro Feld, Feld 50: R = 600
    got = VisionCache(1200, 800).compute([], [f], light("dunkel", 50.0, 10)).mask
    assert got[100, 230]  # Mitte 922, Abstand 596
    assert not got[100, 231]  # Mitte 926, Abstand genau 600


def test_zero_feet_shows_exactly_the_own_field():
    cell = 50.0
    f = fig("f", 175, 175, cell, dark=0)
    got = VisionCache(W, H).compute([], [f], light("dunkel", cell)).mask
    rows, cols = np.nonzero(got)
    assert (rows.min() * S, rows.max() * S + S, cols.min() * S, cols.max() * S + S) == (
        148,
        200,
        148,
        200,
    )  # Punkte mit Mitte in [150, 200): erster Punkt 148..152 (Mitte 150)
    assert got.sum() == 13 * 13


def test_tiny_figure_matches_reference():
    """Winzige Figur (halbes Feld), 30 Fuß bei 30 Fuß pro Feld: ein Feld (40 px)."""
    f = fig("f", 100, 100, 20, dark=30)
    got = VisionCache(W, H).compute([], [f], light("dunkel", 40.0, 30)).mask
    assert np.array_equal(got, full_mask([], f) & own_area(100, 100, 20, 40, got.shape))


def test_fallback_point_under_centre():
    """N7: Winzige Figur ohne Punktmitte im Fußabdruck: der Punkt unter der Mitte. Direkt
    am Bereich geprüft, denn eine so kleine Figur findet in der Sicht keinen Ursprung."""
    # Fußabdruck [98,4, 101,4): keine Mitte (98, 102), Reichweite 0
    r0, r1, c0, c1, inside = sight_area(99.9, 99.9, 3, 0.0, (100, 150))
    assert (r0, r1, c0, c1) == (24, 25, 24, 25) and inside.tolist() == [[True]]
    assert np.array_equal(own_area(99.9, 99.9, 3, 0.0, (100, 150)).nonzero(), ([24], [24]))
    # Mit Reichweite gibt es Punkte, der Rückfall greift nicht
    r0, r1, c0, c1, inside = sight_area(99.9, 99.9, 3, 6.0, (100, 150))
    assert inside.sum() > 1


@pytest.mark.parametrize("seed", range(12))
def test_matches_reference_with_random_values(seed):
    """Sichtbar genau dann, wenn ohne Sichtweite sichtbar und im Bereich einer Figur (je
    Figur, dann vereinigt). Zufällige Feldgröße, Fuß pro Feld und Sichtweiten."""
    rng = np.random.default_rng(seed)
    walls = []
    for i in range(10):
        x, y = rng.uniform(20, W - 20), rng.uniform(20, H - 20)
        a = rng.uniform(0, math.pi)
        walls.append(Wall(f"w{i}", x, y, x + 80 * math.cos(a), y + 80 * math.sin(a)))
    cell = float(rng.choice([40.0, 50.0, 70.0]))
    feet_per_cell = int(rng.choice(FEET_PER_CELL_CHOICES))
    ambient = str(rng.choice(["dämmrig", "dunkel"]))
    figures = []
    expected = np.zeros((math.ceil(H / S), math.ceil(W / S)), bool)
    for i in range(3):
        size = float(rng.choice([0.5, 1.0, 2.0]))
        dim, dark = (rng.choice([None, 0, 30, 60, 90, 120]) for _ in range(2))
        dim = None if dim is None else int(dim)
        dark = None if dark is None else int(dark)
        f = fig(f"f{i}", rng.uniform(40, W - 40), rng.uniform(40, H - 40), size * cell, dim, dark)
        figures.append(f)
        feet = dim if ambient == "dämmrig" else dark
        full = full_mask(walls, f)
        expected |= (
            full
            if feet is None
            else full & own_area(f.x, f.y, f.diameter, feet / feet_per_cell * cell, full.shape)
        )
    got = VisionCache(W, H).compute(walls, figures, light(ambient, cell, feet_per_cell)).mask
    assert np.array_equal(got, expected)


def test_area_around_centre_not_origin():
    """Mitte auf der Wand: Der Ursprung liegt daneben. Der Bereich gilt um die Mitte."""
    walls = [Wall("w", 201, 0, 201, 400)]  # Mitte 1 px vor der Wand: Ursprung weicht aus
    f = fig("f", 200, 200, 40, dark=30)
    result = VisionCache(W, H).compute(walls, [f], light("dunkel", 40.0, 30))
    ox, _ = result.figures["f"].origin
    assert ox != 200
    assert np.array_equal(
        result.mask, full_mask(walls, f) & own_area(200, 200, 40, 40, result.mask.shape)
    )


@pytest.mark.parametrize("corner", [(10, 10), (590, 10), (10, 390), (590, 390)])
def test_map_edges_point_by_point(corner):
    """M-b, M3 zu Plan 31b: Bereich an allen vier Rändern geklemmt, Punkt für Punkt gleich
    der Referenz (Versatz des Ausschnitts)."""
    f = fig("f", *corner, 40, dark=60)
    got = VisionCache(W, H).compute([], [f], light("dunkel", 40.0, 30)).mask
    assert np.array_equal(got, full_mask([], f) & own_area(*corner, 40, 80, got.shape))


def test_two_figures_same_place_different_reach():
    """Zwischenspeicher hält die unbeschnittene Maske, je Figur eigener Bereich (M-e)."""
    near, far = fig("a", 300, 200, 40, dark=0), fig("b", 300, 200, 40, dark=90)
    cache = VisionCache(W, H)
    got = cache.compute([], [near, far], light("dunkel", 40.0, 30)).mask
    expected = full_mask([], far) & own_area(300, 200, 40, 120, got.shape)
    assert np.array_equal(got, expected)
    only_near = cache.compute([], [near], light("dunkel", 40.0, 30)).mask
    assert only_near.sum() < got.sum()


def test_light_change_reuses_polygons_and_areas():
    """M3 zu Plan 31, M5 zu Plan 31b: Lichtwechsel rechnet kein Sichtpolygon neu, gleiche
    Bereiche kommen aus dem Zwischenspeicher, andere Fuß pro Feld rechnen nur Bereiche."""
    figures = [fig("a", 100, 100, 40, 60, 30), fig("b", 400, 300, 40, None, 0)]
    cache = VisionCache(W, H)
    bright = cache.compute([], figures, light("hell", 40.0)).mask
    computed = cache.computed
    dim = cache.compute([], figures, light("dämmrig", 40.0)).mask
    dark = cache.compute([], figures, light("dunkel", 40.0)).mask
    assert cache.computed == computed
    assert dark.sum() < dim.sum() <= bright.sum()
    areas = cache.areas_computed
    again = cache.compute([], figures, light("dunkel", 40.0)).mask
    assert cache.areas_computed == areas and np.array_equal(again, dark)
    wider = cache.compute([], figures, light("dunkel", 40.0, 10)).mask
    assert cache.areas_computed > areas and cache.computed == computed
    assert wider.sum() < dark.sum()  # 10 Fuß pro Feld: 30 Fuß sind 3 statt 6 Felder


def test_without_grid_field_is_figure_diameter():
    """E-111: Ohne Grid zählt ein Feld so viel wie der Durchmesser der Figur."""
    f = fig("f", 300, 200, 60, dark=30)
    got = VisionCache(W, H).compute([], [f], light("dunkel", None, 30)).mask
    assert np.array_equal(got, own_area(300, 200, 60, 60, got.shape))


@pytest.mark.parametrize(
    "kwargs",
    [
        {"ambient": "finster"},
        {"feet_per_cell": True},
        {"feet_per_cell": 10.0},
        {"feet_per_cell": "10"},
        {"feet_per_cell": 0},
        {"feet_per_cell": 15},
        {"feet_per_cell": -5},
        {"cell": 0},
        {"cell": -1.0},
        {"cell": True},
        {"cell": "50"},
    ],
)
def test_light_rejects_invalid(kwargs):
    values = {
        "ambient": "dunkel",
        "cell": 50.0,
        "feet_per_cell": 5,
        "sources": (),
        "areas": None,
        "areas_version": 0,
        **kwargs,
    }
    with pytest.raises(ValueError):
        Light(**values)


def test_light_needs_keywords():
    """M2 zu Plan 31b: Feldgröße und Fuß pro Feld nicht über die Reihenfolge."""
    with pytest.raises(TypeError):
        Light("dunkel", 50.0, 10)  # type: ignore[misc]


# --- Szene ---


def scene_with_vision(ambient="hell", width=W, height=H):
    scene = Scene(width, height)
    scene.set_grid(Grid(0, 0, 40))
    scene.set_vision_provider(vision_provider(scene))
    token = Token("p", 220, 220, "#d03030", True, gives_vision=True)
    scene.add_token(token)
    scene.set_ambient_light(ambient)
    return scene


@pytest.mark.parametrize("value", [False, True, 6, 12, 18, 24, 30.0, 7, -1, "30"])
def test_sight_setter_rejects_invalid(value):
    """Sichtweiten in Fuß: auch alte Feldwerte sind ungültig (E-113)."""
    scene = scene_with_vision()
    with pytest.raises(ValueError):
        scene.set_token_sight("p", value, None)


@pytest.mark.parametrize("value", [True, 10.0, "10", 0, 15, -5, None])
def test_feet_per_cell_setter_rejects_invalid(value):
    scene = scene_with_vision()
    with pytest.raises(ValueError):
        scene.set_feet_per_cell(value)
    with pytest.raises(ValueError):
        scene.set_ambient_light("finster")


def test_vision_recomputes_on_light_sight_grid_and_feet():
    """H-b zu Plan 31, E-113: Licht, Sichtweite, Feldgröße und Fuß pro Feld stehen im
    Schlüssel der Neuberechnung."""
    scene = scene_with_vision()
    full = scene.vision.mask.sum()
    scene.set_token_sight("p", None, 0)
    assert scene.vision.mask.sum() == full  # hell: unbegrenzt
    scene.set_ambient_light("dunkel")
    dark = scene.vision.mask.sum()
    assert dark < full
    scene.set_token_sight("p", None, 30)
    assert scene.vision.mask.sum() > dark
    thirty = scene.vision.mask.sum()
    scene.set_feet_per_cell(10)  # 30 Fuß sind jetzt 3 statt 6 Felder
    assert dark < scene.vision.mask.sum() < thirty
    ten = scene.vision.mask.sum()
    scene.set_grid(Grid(0, 0, 20))  # kleinere Felder, gleiche Figur in Feldern
    assert scene.vision.mask.sum() != ten


def test_first_calibration_recomputes_with_same_diameter():
    """H-b: Erstes Grid auf einer Karte ohne Grid. Der Durchmesser der Figur bleibt gleich
    (100 px, 0,5 Felder zu 200 px), nur das Feld der Sicht wechselt von 100 auf 200 px. Nur
    die Feldgröße im Schlüssel löst die Neuberechnung aus."""
    scene = Scene(3000, 3000)
    scene.set_vision_provider(vision_provider(scene))
    scene.add_token(
        Token("p", 1500, 1500, "#d03030", True, diameter=100, size_cells=0.5, gives_vision=True)
    )
    scene.set_ambient_light("dunkel")
    scene.set_token_sight("p", None, 30)
    before = scene.vision.mask.sum()
    scene.set_grid(Grid(0, 0, 200))
    assert scene.token_diameter(scene.tokens["p"]) == 100
    f = fig("p", 1500, 1500, 100, dark=30)
    expected = VisionCache(3000, 3000).compute([], [f], light("dunkel", 200.0)).mask
    assert np.array_equal(scene.vision.mask, expected) and expected.sum() > before


def test_area_follows_figure_off_grid():
    """M-f (E-111): Nach neuer Kalibrierung steht die Figur neben dem Raster. Der Bereich
    folgt der Figur (um ihre Mitte), nicht den Rasterfeldern."""
    scene = scene_with_vision("dunkel")
    scene.set_token_sight("p", None, 0)
    scene.set_grid(Grid(17, 9, 40))  # Raster verschoben, Figur bleibt bei 220, 220
    token = scene.tokens["p"]
    assert (token.x, token.y) == (220, 220)
    f = fig("p", 220, 220, 40, dark=0)
    expected = full_mask([], f) & own_area(220, 220, 40, 0, scene.vision.mask.shape)
    assert np.array_equal(scene.vision.mask, expected)
    rows, cols = np.nonzero(scene.vision.mask)
    assert cols.min() * S < 217 < cols.max() * S  # Bereich quer über die Rasterlinie


def test_changes_write_no_memory_until_next_event():
    """E-109, E-065: Licht, Sichtweite und Fuß pro Feld rechnen nur die aktuelle Sicht, das
    Gedächtnis entsteht beim nächsten Ereignis (Ablegen)."""
    scene = scene_with_vision("dunkel")
    scene.set_token_sight("p", None, 0)
    scene.release_to_players()
    scene.set_auto_vision(True)
    known = scene.fog.mask_copy().sum()
    scene.set_ambient_light("hell")
    assert scene.fog.mask_copy().sum() == known
    scene.set_ambient_light("dunkel")
    scene.set_token_sight("p", None, 30)
    assert scene.fog.mask_copy().sum() == known
    scene.set_feet_per_cell(10)
    assert scene.fog.mask_copy().sum() == known
    scene.begin_move(["p"])
    scene.move_token("p", 260, 220)
    scene.end_move()
    assert scene.fog.mask_copy().sum() > known


def test_dragging_uses_start_position():
    scene = scene_with_vision("dunkel")
    scene.set_token_sight("p", None, 0)
    before = scene.vision.mask.copy()
    scene.begin_move(["p"])
    scene.move_token("p", 500, 300)
    scene._refresh_vision()
    assert np.array_equal(scene.vision.mask, before)  # Bereich an der Startposition
    scene.end_move()
    assert not np.array_equal(scene.vision.mask, before)


def test_duplicate_copies_sight_and_unlimited_hint():
    scene = scene_with_vision()
    scene.set_token_sight("p", 30, None)
    copy = scene.duplicate_token("p")
    assert (copy.sight_dim, copy.sight_dark, copy.gives_vision) == (30, None, False)
    assert scene.figures_unlimited_in("dunkel") == ["p"]
    assert scene.figures_unlimited_in("dämmrig") == []
    assert scene.figures_unlimited_in("hell") == []


@pytest.mark.parametrize(
    ("mx", "my", "shown"),
    [(430, 430, False), (426, 426, True), (500, 220, False), (497, 220, True)],
    ids=["diagonal_aussen", "diagonal_innen", "gerade_aussen", "gerade_innen"],
)
def test_monster_outside_hidden_inside_shown(mx, my, shown):
    """Kennwort-Test diagonal (N2 zu Plan 31b) und gerade (N1 nach dem Bau): Figur p mit
    30 Fuß (6 Felder, 240 px), Fußabdruck [200, 240). Entscheidend ist die nächste
    Punktmitte im Feld des Monsters. Diagonal: Mitte 430 → (410, 410), Abstand 240,4
    (außerhalb), 426 → (406, 406), Abstand 234,8 (innerhalb). Gerade: Mitte 500 → 482,
    Abstand 242 (außerhalb), 497 → 478, Abstand 238 (innerhalb)."""
    scene = scene_with_vision("dunkel", 800, 800)
    scene.set_token_sight("p", None, 30)
    scene.reveal_all()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.add_token(Token("SECRET", mx, my, "#202020", True, size_cells=1.0))
    reference = own_area(220, 220, 40, 240, scene.vision.mask.shape)
    c0, r0 = math.ceil((mx - 20) / S - 0.5), math.ceil((my - 20) / S - 0.5)
    assert bool(reference[r0 : r0 + 10, c0 : c0 + 10].any()) is shown  # eigene Rechnung
    snapshot = project(scene)
    assert ("SECRET" in {t.id for t in snapshot.tokens}) is shown
    assert "p" in {t.id for t in snapshot.tokens}  # Spielerfigur immer (E-064)
    text = repr(snapshot)
    assert ("SECRET" in text) is shown  # auch nicht an anderer Stelle im Spielerbild
    assert "feet" not in text and "sight" not in text and "ambient" not in text


# --- Speichern und Laden ---


def roundtrip(scene, tmp_path):
    map_path = tmp_path / "karte.png"
    map_path.write_bytes(b"x")
    data = scene_to_dict(scene, map_path, tmp_path)
    return json.loads(json.dumps(data)), scene_from_dict(json.loads(json.dumps(data)), tmp_path)


def test_format2_scene_keeps_dark_and_feet(tmp_path):
    """H1 zu Plan 31: Szene ohne Wände und Figuren (Format 2) behält dunkel und Fuß pro Feld."""
    scene = Scene(W, H)
    scene.set_grid(Grid(0, 0, 40))
    scene.set_ambient_light("dunkel")
    scene.set_feet_per_cell(10)
    data, loaded = roundtrip(scene, tmp_path)
    assert data["format"] == 2 and data["ambient_light"] == "dunkel"
    assert data["feet_per_cell"] == 10
    assert loaded.scene.ambient_light == "dunkel" and loaded.scene.feet_per_cell == 10
    assert loaded.scene.feet_per_cell_known


def test_sight_roundtrip_and_defaults(tmp_path):
    scene = scene_with_vision("dämmrig")
    scene.set_token_sight("p", 60, 0)
    scene.set_feet_per_cell(20)
    scene.add_token(Token("m", 100, 100, "#202020", True))
    data, loaded = roundtrip(scene, tmp_path)
    tokens = {t["id"]: t for t in data["tokens"]}
    assert tokens["p"]["sight"] == {"dim": 60, "dark": 0} and "sight" not in tokens["m"]
    p = loaded.scene.tokens["p"]
    assert (p.sight_dim, p.sight_dark) == (60, 0)
    assert loaded.scene.ambient_light == "dämmrig" and loaded.scene.feet_per_cell == 20
    assert (loaded.scene.tokens["m"].sight_dim, loaded.scene.tokens["m"].sight_dark) == (None, None)


def test_feet_per_cell_always_written(tmp_path):
    """Auch 5 steht in der Datei, sonst fragte eine bestätigte 5 bei jedem Laden (H1)."""
    data, loaded = roundtrip(scene_with_vision(), tmp_path)
    assert data["feet_per_cell"] == 5 and "ambient_light" not in data
    assert loaded.scene.feet_per_cell_known and loaded.scene.ambient_light == "hell"


def test_unconfirmed_feet_per_cell_not_written(tmp_path):
    """M3 nach dem Bau (E-114): Ein unbestätigter Wert kommt nicht in die Datei, das nächste
    Laden fragt wieder."""
    scene = scene_with_vision()
    scene.feet_per_cell_known = False
    data, loaded = roundtrip(scene, tmp_path)
    assert "feet_per_cell" not in data and not loaded.scene.feet_per_cell_known


def test_missing_fields_load_bright_and_unconfirmed_five(tmp_path):
    """Datei ohne Grundhelligkeit und ohne Fuß pro Feld (älter oder vom älteren Stand
    gespeichert): hell, 5 Fuß, aber unbestätigt (H1 zu Plan 31b)."""
    scene = scene_with_vision("dunkel")
    scene.set_feet_per_cell(10)
    data, _ = roundtrip(scene, tmp_path)
    del data["ambient_light"], data["feet_per_cell"]
    loaded = scene_from_dict(data, tmp_path).scene
    assert loaded.ambient_light == "hell" and loaded.feet_per_cell == 5
    assert not loaded.feet_per_cell_known


@pytest.mark.parametrize(
    "sight",
    [
        [30, 30],
        {"dim": 30},
        {"dim": 30, "dark": 30, "dakr": 30},
        {"dim": 7, "dark": None},
        {"dim": 30.0, "dark": None},
        {"dim": True, "dark": None},
        {"dim": "30", "dark": None},
        {"dim": 6, "dark": None},
        {"dim": None, "dark": 12},
        {"dim": 18, "dark": 0},
        {"dim": 24, "dark": 24},
    ],
    ids=[
        "liste",
        "fehlt",
        "extra",
        "wert",
        "float",
        "bool",
        "text",
        "feld6",
        "feld12",
        "feld18",
        "feld24",
    ],
)
def test_broken_or_old_sight_aborts_loading(tmp_path, sight):
    """Kaputte Werte und alte Sichtweiten in Feldern brechen ab (E-113)."""
    scene = scene_with_vision()
    scene.set_token_sight("p", 30, 30)
    data, _ = roundtrip(scene, tmp_path)
    data["tokens"][0]["sight"] = sight
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


def test_old_sight_zero_still_loads(tmp_path):
    """N3 zu Plan 31b: 0 und null gelten in Feldern und Fuß gleich, sie laden weiter."""
    scene = scene_with_vision()
    scene.set_token_sight("p", 30, 30)
    data, _ = roundtrip(scene, tmp_path)
    data["tokens"][0]["sight"] = {"dim": 0, "dark": None}
    p = scene_from_dict(data, tmp_path).scene.tokens["p"]
    assert (p.sight_dim, p.sight_dark) == (0, None)


@pytest.mark.parametrize("value", [True, 10.0, "10", 0, 15, -5, None])
def test_broken_feet_per_cell_aborts_loading(tmp_path, value):
    data, _ = roundtrip(scene_with_vision(), tmp_path)
    data["feet_per_cell"] = value
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


def test_broken_light_aborts_loading(tmp_path):
    scene = scene_with_vision("dunkel")
    data, _ = roundtrip(scene, tmp_path)
    data["ambient_light"] = "dunkl"
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


# --- Abfragen beim Start, beim Öffnen und beim Laden, Werkzeugleiste, Menü ---


def make_map(folder, name, color="gray"):
    folder.mkdir(parents=True, exist_ok=True)
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor(color))
    path = folder / name
    image.save(str(path))
    return path


@pytest.fixture
def setup(qapp, tmp_path):
    base = tmp_path / "repo"
    goblin = make_map(base / "assets", "goblin.png")
    other = make_map(base / "assets", "andere.png", "green")
    apps = []

    def new_app(path=goblin):
        a = App(path, base_dir=base)
        apps.append(a)
        return a

    yield new_app, goblin, other, base
    for a in apps:
        a.player_window.close()
        a.dm_window.hide()


def saved_scene(new_app, goblin):
    a = new_app(goblin)
    a.scene.set_grid(Grid(0, 0, 50))
    a.dm_window.ask_scene_name = lambda s: "Hinterhalt"
    assert a.save()
    return a


def test_start_without_scenes_asks_and_stays_saved(setup, ambient_light_answer):
    new_app, goblin, _, _ = setup
    ambient_light_answer["level"] = "dunkel"
    ambient_light_answer["feet"] = 10
    a = new_app()
    a.offer_start_choices()
    assert ambient_light_answer["asked"] == 1 and a.scene.ambient_light == "dunkel"
    assert a.scene.feet_per_cell == 10 and a.scene.feet_per_cell_known
    assert not a.scene.has_unsaved_changes and a._autosaved_revision == a.scene.revision
    assert a.dm_window.light_button.text() == "Licht: dunkel"
    assert a.dm_window.feet_button.text() == "Feld: 10 Fuß"


@pytest.mark.parametrize(
    ("choice", "asks"), [(None, True), (NEW_SCENE, True), ("Hinterhalt", False)]
)
def test_start_with_scenes(setup, ambient_light_answer, choice, asks):
    new_app, goblin, _, _ = setup
    saved_scene(new_app, goblin)
    a = new_app()
    a.dm_window.ask_scene_for_map = lambda names: choice
    before = ambient_light_answer["asked"]
    a.offer_start_choices()
    assert (ambient_light_answer["asked"] - before == 1) is asks
    assert ambient_light_answer["feet_asked"] == 0  # gespeicherte Szene kennt den Wert


def test_start_load_fails_keeps_new_scene_and_asks(setup, ambient_light_answer, monkeypatch):
    new_app, goblin, _, _ = setup
    saved_scene(new_app, goblin)
    a = new_app()
    a.dm_window.ask_scene_for_map = lambda names: "Hinterhalt"
    monkeypatch.setattr(a, "load", lambda name: (_ for _ in ()).throw(ValueError("kaputt")))
    monkeypatch.setattr(a.dm_window, "show_error", lambda *args: None)
    before = ambient_light_answer["asked"]
    a.offer_start_choices()
    assert ambient_light_answer["asked"] - before == 1


@pytest.mark.parametrize(("restore", "asks"), [(True, False), (False, True)])
def test_start_after_backup(setup, ambient_light_answer, restore, asks):
    new_app, goblin, _, _ = setup
    a = new_app()
    a.scene.set_grid(Grid(0, 0, 50))
    a.autosave_tick()
    b = new_app()
    b.dm_window.ask_restore = lambda when, name: restore
    before = ambient_light_answer["asked"]
    b.offer_start_choices()
    assert (ambient_light_answer["asked"] - before == 1) is asks


@pytest.mark.parametrize(
    ("choice", "asks"), [(None, False), (NEW_SCENE, True), ("Hinterhalt", False)]
)
def test_open_map_with_scenes(setup, ambient_light_answer, choice, asks):
    new_app, goblin, other, _ = setup
    saved_scene(new_app, goblin)
    a = new_app(other)
    a.dm_window.ask_scene_for_map = lambda names: choice
    before = ambient_light_answer["asked"]
    a.open_map_interactive(goblin)
    assert (ambient_light_answer["asked"] - before == 1) is asks


def test_open_map_without_scenes_asks(setup, ambient_light_answer):
    new_app, goblin, other, _ = setup
    a = new_app(goblin)
    before = ambient_light_answer["asked"]
    a.open_map_interactive(other)
    assert ambient_light_answer["asked"] - before == 1
    assert not a.scene.has_unsaved_changes


def strip_feet(file):
    """Szenendatei wie vor 31b: ohne feet_per_cell."""
    data = json.loads(file.read_text(encoding="utf-8"))
    del data["feet_per_cell"]
    file.write_text(json.dumps(data), encoding="utf-8")


def test_load_without_feet_asks_once_and_marks_changed(setup, ambient_light_answer):
    """H1 zu Plan 31b: Szene ohne Fuß pro Feld fragt beim Laden einmal nach, gilt danach als
    geändert. Nach dem Speichern fragt sie nicht mehr."""
    new_app, goblin, _, base = setup
    a = saved_scene(new_app, goblin)
    strip_feet(scene_file(a.scenes_dir, "Hinterhalt"))
    ambient_light_answer["feet"] = 20
    b = new_app()
    b.load("Hinterhalt")
    assert ambient_light_answer["feet_asked"] == 1
    assert b.scene.feet_per_cell == 20 and b.scene.feet_per_cell_known
    assert b.scene.has_unsaved_changes
    assert b.dm_window.feet_button.text() == "Feld: 20 Fuß"
    assert b.save()
    c = new_app()
    c.load("Hinterhalt")
    assert ambient_light_answer["feet_asked"] == 1 and c.scene.feet_per_cell == 20


def test_load_without_feet_same_value_still_marks_changed(setup, ambient_light_answer):
    """Auch die Antwort 5 bestätigt den Wert und macht die Szene geändert (H1)."""
    new_app, goblin, _, base = setup
    a = saved_scene(new_app, goblin)
    strip_feet(scene_file(a.scenes_dir, "Hinterhalt"))
    b = new_app()
    b.load("Hinterhalt")
    assert ambient_light_answer["feet_asked"] == 1 and b.scene.has_unsaved_changes


def test_load_without_feet_cancel_stays_unconfirmed(setup, ambient_light_answer):
    """M3 nach dem Bau (E-114): Abbrechen im Ladedialog lässt den Wert unbestätigt. Die
    Szene bleibt gespeichert, der Knopf zeigt "?", die Statuszeile nennt die offene Angabe.
    Auch nach dem Speichern steht der Wert nicht in der Datei, das nächste Laden fragt."""
    new_app, goblin, _, base = setup
    a = saved_scene(new_app, goblin)
    strip_feet(scene_file(a.scenes_dir, "Hinterhalt"))
    ambient_light_answer["load_cancel"] = True
    b = new_app()
    b.load("Hinterhalt")
    assert ambient_light_answer["feet_asked"] == 1
    assert b.scene.feet_per_cell == 5 and not b.scene.feet_per_cell_known
    assert not b.scene.has_unsaved_changes
    assert b.dm_window.feet_button.text() == "Feld: 5 Fuß?"
    assert not any(action.isChecked() for action in b.dm_window.feet_actions.values())
    assert "Fuß pro Feld noch offen" in b.dm_window.statusBar().currentMessage()
    b.scene.set_ambient_light("dunkel")  # eine andere Änderung, dann speichern
    assert b.save()
    data = json.loads(scene_file(b.scenes_dir, "Hinterhalt").read_text(encoding="utf-8"))
    assert "feet_per_cell" not in data
    c = new_app()
    c.load("Hinterhalt")
    assert ambient_light_answer["feet_asked"] == 2
    b.dm_window.set_feet_per_cell(5)  # Knopf bestätigt
    assert b.scene.feet_per_cell_known and b.dm_window.feet_button.text() == "Feld: 5 Fuß"


def test_load_dialog_asks_light_preset_with_loaded_value(setup, ambient_light_answer):
    """M4 nach dem Bau (E-114): Der Ladedialog ist mit der geladenen Grundhelligkeit
    vorbelegt und setzt die gewählte Stufe."""
    new_app, goblin, _, base = setup
    a = saved_scene(new_app, goblin)
    a.scene.set_ambient_light("dämmrig")
    assert a.save()
    strip_feet(scene_file(a.scenes_dir, "Hinterhalt"))
    ambient_light_answer["load_level"] = "dunkel"
    ambient_light_answer["feet"] = 10
    b = new_app()
    b.load("Hinterhalt")
    assert ambient_light_answer["load_light"] == "dämmrig"
    assert (b.scene.ambient_light, b.scene.feet_per_cell) == ("dunkel", 10)
    assert b.dm_window.light_button.text() == "Licht: dunkel"


def test_hint_when_token_becomes_player_figure(setup):
    """M1 nach dem Bau (E-114): Im Dunkeln nennt die Statuszeile eine neue Spielerfigur mit
    unbegrenzter Sicht, im Hellen nicht. Seit E-143 haben neue Tokens im Dunkeln 0 Fuß: ohne
    Hinweis, erst mit ausdrücklich unbegrenzter Sicht."""
    new_app, goblin, _, _ = setup
    a = new_app()
    a.scene.set_grid(Grid(0, 0, 50))
    a.scene.set_walls([Wall("w", 0, 0, 1, 0)])  # Format 3: keine Rückfrage beim Markieren
    t = a.scene.create_token(125, 125, "#d03030")
    a.scene.set_ambient_light("dunkel")
    a.dm_window.statusBar().clearMessage()
    assert a.dm_window.set_player_figure(t.id, True)
    assert "unbegrenzt" not in a.dm_window.statusBar().currentMessage()  # Standard 0 Fuß
    a.dm_window.set_player_figure(t.id, False)
    a.scene.set_ambient_light("hell")
    a.scene.set_token_sight(t.id, None, None)
    a.dm_window.statusBar().clearMessage()
    assert a.dm_window.set_player_figure(t.id, True)
    assert "unbegrenzt" not in a.dm_window.statusBar().currentMessage()  # hell
    a.dm_window.set_player_figure(t.id, False)
    a.scene.set_ambient_light("dunkel")
    a.dm_window.statusBar().clearMessage()
    assert a.dm_window.set_player_figure(t.id, True)
    assert "1 Spielerfigur(en) sehen hier unbegrenzt" in a.dm_window.statusBar().currentMessage()


def test_hint_after_loading_dark_scene(setup, ambient_light_answer):
    """M1 nach dem Bau (E-114): Nach dem Laden einer dunklen Szene mit unbegrenzter
    Spielerfigur hängt der Hinweis an der Ladezeile."""
    new_app, goblin, _, _ = setup
    a = saved_scene(new_app, goblin)
    t = a.scene.create_token(125, 125, "#d03030")
    a.scene.set_gives_vision(t.id, True)
    a.scene.set_token_sight(t.id, None, None)  # ausdrücklich unbegrenzt (Standard 0, E-143)
    a.scene.set_ambient_light("dunkel")
    assert a.save()
    b = new_app()
    b.load("Hinterhalt")
    message = b.dm_window.statusBar().currentMessage()
    assert message.startswith("Szene geladen") and "sehen hier unbegrenzt" in message


def test_restore_without_feet_asks(setup, ambient_light_answer):
    """Auch die Wiederherstellung einer Sicherung ohne Fuß pro Feld fragt (H1)."""
    new_app, goblin, _, base = setup
    a = new_app()
    a.scene.set_grid(Grid(0, 0, 50))
    a.autosave_tick()
    strip_feet(autosave_file(a.scenes_dir, None))
    b = new_app()
    b.dm_window.ask_restore = lambda when, name: True
    ambient_light_answer["feet"] = 10
    assert b.offer_unsaved_restore()
    assert ambient_light_answer["feet_asked"] == 1 and b.scene.feet_per_cell == 10


def test_buttons_follow_loaded_scene_and_hint(setup, ambient_light_answer):
    new_app, goblin, _, _ = setup
    a = saved_scene(new_app, goblin)
    a.scene.set_ambient_light("dunkel")
    a.scene.set_feet_per_cell(50)
    assert a.save()
    b = new_app()
    b.load("Hinterhalt")
    assert b.dm_window.light_button.text() == "Licht: dunkel"
    assert b.dm_window.feet_button.text() == "Feld: 50 Fuß"
    assert b.dm_window.feet_actions[50].isChecked()
    t = b.scene.create_token(125, 125, "#d03030")
    b.scene.set_gives_vision(t.id, True)
    b.dm_window.set_ambient_light("dämmrig")
    assert b.scene.ambient_light == "dämmrig"
    assert "unbegrenzt" in b.dm_window.statusBar().currentMessage()


def test_feet_button_changes_scene_and_vision(setup):
    new_app, goblin, _, _ = setup
    a = new_app()
    a.scene.set_grid(Grid(0, 0, 50))
    t = a.scene.create_token(200, 150, "#d03030")
    a.scene.set_gives_vision(t.id, True)
    a.scene.set_visibility(t.id, True)  # versteckte Figuren sehen nicht
    a.scene.set_token_sight(t.id, None, 30)
    a.dm_window.set_ambient_light("dunkel")
    before = a.scene.vision.mask.sum()
    a.dm_window.feet_actions[10].trigger()
    assert a.scene.feet_per_cell == 10 and a.dm_window.feet_button.text() == "Feld: 10 Fuß"
    assert a.scene.vision.mask.sum() < before


def test_sight_menus_only_for_player_figures(setup):
    new_app, goblin, _, _ = setup
    a = new_app()
    a.scene.set_grid(Grid(0, 0, 50))
    t = a.scene.create_token(125, 125, "#d03030")
    titles = [x.text() for x in a.dm_window.token_menu(t.id).actions()]
    assert "Sicht dämmrig" not in titles
    a.scene.set_gives_vision(t.id, True)
    menu = a.dm_window.token_menu(t.id)
    sub = next(x.menu() for x in menu.actions() if x.text() == "Sicht dunkel")
    labels = [x.text() for x in sub.actions()]
    assert labels == [
        "unbegrenzt",
        "0 Fuß (0 Felder)",
        "30 Fuß (6 Felder)",
        "60 Fuß (12 Felder)",
        "90 Fuß (18 Felder)",
        "120 Fuß (24 Felder)",
    ]
    assert sub.actions()[1].isChecked()  # Standard neuer Tokens: dunkel 0 Fuß (E-143)
    next(x for x in sub.actions() if x.text() == "60 Fuß (12 Felder)").trigger()
    token = a.scene.tokens[t.id]
    assert (token.sight_dim, token.sight_dark) == (None, 60)
    a.scene.set_feet_per_cell(70)
    sub = next(
        x.menu() for x in a.dm_window.token_menu(t.id).actions() if x.text() == "Sicht dunkel"
    )
    labels = [x.text() for x in sub.actions()]
    assert "60 Fuß (0,9 Felder)" in labels
    assert next(x for x in sub.actions() if x.text() == "60 Fuß (0,9 Felder)").isChecked()
    # "Sicht dämmrig" setzt nur die dämmrige Sichtweite (N3 nach dem Bau)
    dim_menu = next(
        x.menu() for x in a.dm_window.token_menu(t.id).actions() if x.text() == "Sicht dämmrig"
    )
    assert dim_menu.actions()[0].isChecked()  # dämmrig noch unbegrenzt
    next(x for x in dim_menu.actions() if x.text().startswith("30 Fuß")).trigger()
    assert (token.sight_dim, token.sight_dark) == (30, 60)
    dim_menu = next(
        x.menu() for x in a.dm_window.token_menu(t.id).actions() if x.text() == "Sicht dämmrig"
    )
    assert next(x for x in dim_menu.actions() if x.text().startswith("30 Fuß")).isChecked()


@pytest.mark.parametrize(
    ("feet", "per_cell", "text"),
    [
        (60, 5, "60 Fuß (12 Felder)"),
        (30, 30, "30 Fuß (1 Feld)"),
        (60, 70, "60 Fuß (0,9 Felder)"),
        (90, 20, "90 Fuß (4,5 Felder)"),
        (0, 100, "0 Fuß (0 Felder)"),
        (90, 40, "90 Fuß (2,3 Felder)"),  # 2,25 kaufmännisch (N5 nach dem Bau)
        (30, 40, "30 Fuß (0,8 Felder)"),  # 0,75
        (120, 80, "120 Fuß (1,5 Felder)"),
    ],
)
def test_sight_label(feet, per_cell, text):
    """N1 zu Plan 31b: Umrechnung mit der aktuellen Angabe, Komma bei krummen Werten,
    kaufmännisch gerundet (N5 nach dem Bau)."""
    assert sight_label(feet, per_cell) == text


# --- Dialog (M6 zu Plan 31b) ---


def test_dialog_preselection_and_choice(qapp):
    dialog = SceneSettingsDialog(None, "Text")
    assert dialog.light_box.currentData() == "hell"
    assert dialog.feet_box.currentData() == 5
    assert [dialog.feet_box.itemData(i) for i in range(dialog.feet_box.count())] == [
        5,
        10,
        20,
        30,
        40,
        50,
        60,
        70,
        80,
        90,
        100,
    ]
    dialog.light_box.setCurrentText("dunkel")
    dialog.feet_box.setCurrentIndex(1)
    dialog.accept()
    assert dialog.chosen() == ("dunkel", 10)


@pytest.mark.parametrize("how", ["abbrechen", "esc", "kreuz"])
def test_dialog_cancel_gives_nothing(qapp, how):
    """Abbrechen, Esc und Kreuz: keine Werte (None). Die neue Szene macht daraus hell und
    5 Fuß, das Laden lässt den Wert unbestätigt (E-114)."""
    dialog = SceneSettingsDialog(None, "Text")
    dialog.light_box.setCurrentIndex(2)
    dialog.feet_box.setCurrentIndex(3)
    dialog.show()
    if how == "abbrechen":
        dialog.reject()
    elif how == "esc":
        QTest.keyClick(dialog, Qt.Key.Key_Escape)
    else:
        dialog.close()
    assert dialog.result() == QDialog.DialogCode.Rejected
    assert dialog.chosen() is None


@pytest.mark.parametrize("light", ["hell", "dämmrig", "dunkel"])
def test_dialog_preset_with_loaded_light(qapp, light):
    """M4 nach dem Bau: Beim Laden vorbelegt mit der geladenen Grundhelligkeit, Wert über
    itemData (N6)."""
    dialog = SceneSettingsDialog(None, "Text", light)
    assert dialog.light_box.currentData() == light
    assert dialog.feet_box.currentData() == 5
    dialog.accept()
    assert dialog.chosen() == (light, 5)


def test_load_text_names_older_version(qapp):
    """M4 nach dem Bau: Der Ladedialog nennt den vermutlichen Grund und die Folgen."""
    assert "älteren Stand" in LOAD_TEXT and "Sichtweiten" in LOAD_TEXT
    assert "Abbrechen" in LOAD_TEXT


@pytest.mark.parametrize(
    ("accept", "new_scene", "load"),
    [(True, ("dämmrig", 40), ("dämmrig", 40)), (False, ("hell", 5), None)],
)
def test_window_asks_with_real_dialog(setup, monkeypatch, accept, new_scene, load):
    """Die echten Abfragen des Fensters bedienen den Dialog (ohne die Antworten aus
    conftest). Abbrechen: neue Szene hell und 5 Fuß, Laden None (M3 nach dem Bau)."""
    new_app, _, _, _ = setup
    a = new_app()
    presets = []

    def exec_(dialog):
        presets.append(dialog.light_box.currentData())
        dialog.light_box.setCurrentIndex(1)
        dialog.feet_box.setCurrentIndex(4)
        dialog.accept() if accept else dialog.reject()
        return dialog.result()

    monkeypatch.setattr(window_module.SceneSettingsDialog, "exec", exec_)
    assert REAL_ASK_SCENE_SETTINGS(a.dm_window) == new_scene
    assert REAL_ASK_LOAD_SETTINGS(a.dm_window, "dunkel") == load
    assert presets == ["hell", "dunkel"]
    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    assert not a.dm_window.findChildren(SceneSettingsDialog)  # Dialoge abgeräumt


# --- Speicherleck Rechtsklick-Menü (Nacharbeit 31, Entscheidung Emil 2026-11-27) ---


@pytest.mark.parametrize("on_token", [True, False], ids=["token", "karte"])
def test_context_menu_is_removed_after_use(setup, monkeypatch, on_token):
    """Jedes Rechtsklick-Menü (etwa 160 KB) blieb am Fenster bis zum Programmende. Nach dem
    Schließen wird es abgeräumt, der gewählte Eintrag wirkt trotzdem (er löst noch während
    exec aus)."""
    new_app, _, _, _ = setup
    a = new_app()
    a.scene.set_grid(Grid(0, 0, 50))
    t = a.scene.create_token(125, 125, "#d03030")
    window = a.dm_window
    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    before = len(window.findChildren(QMenu))
    chosen = None  # erst Menüs ohne Auswahl schließen, beim letzten einen Eintrag wählen

    # Ersatz am erzeugten Menü: Ein Ersatz auf der Klasse QMenu greift bei PySide nicht
    original = window.context_menu

    def context_menu(*args):
        menu = original(*args)

        def fake_exec(*_):
            if chosen is None:
                return
            actions = [x for x in menu.actions() if x.text().startswith(chosen)]
            if actions and actions[0].menu() is None:
                actions[0].trigger()

        menu.exec = fake_exec
        return menu

    monkeypatch.setattr(window, "context_menu", context_menu)
    event = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, QPoint(5, 5), QPoint(5, 5))
    for i in range(5):
        if i == 4:
            chosen = "Löschen (Entf)" if on_token else "Token anlegen"
        window._show_context_menu(125, 125, t.id if on_token else None, event)
    # Die Ereignisschleife der App führt das verzögerte Löschen aus, im Test von Hand
    QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    assert len(window.findChildren(QMenu)) == before
    if on_token:
        assert t.id not in a.scene.tokens  # Eintrag hat gewirkt
