"""Tests für Einheit 31: Sichtweiten und Grundhelligkeit (F5, E-109 bis E-111)."""

import json
import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import project  # noqa: E402
from dnd_tool.core.scene import MASK_SCALE, Scene, Token  # noqa: E402
from dnd_tool.core.walls import Wall  # noqa: E402
from dnd_tool.storage.scene_file import scene_from_dict, scene_to_dict  # noqa: E402
from dnd_tool.ui_dm.window import NEW_SCENE  # noqa: E402
from dnd_tool.vision.party import Figure, Light, VisionCache  # noqa: E402

S = MASK_SCALE
W, H = 600, 400


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def own_area(x, y, diameter, reach, field, shape):
    """Eigene Rechnung: Maskenpunkte, deren Mitte im Quadrat (Fußabdruck um reach Felder
    erweitert) liegt, halboffen. Ohne Punkt der Punkt unter der Mitte."""
    rows, cols = shape
    half = diameter / 2 + reach * field
    cx = (np.arange(cols) + 0.5) * S
    cy = (np.arange(rows) + 0.5) * S
    inside = ((cy >= y - half) & (cy < y + half))[:, None] & ((cx >= x - half) & (cx < x + half))[
        None, :
    ]
    if not inside.any():
        mx, my = math.floor(x / S), math.floor(y / S)
        if 0 <= mx < cols and 0 <= my < rows:
            inside[my, mx] = True
    return inside


def fig(fid, x, y, diameter, dim=None, dark=None, visible=True):
    return Figure(fid, x, y, diameter, visible, dim, dark)


def full_mask(walls, figure, w=W, h=H):
    cache = VisionCache(w, h)
    return cache.compute(walls, [figure], Light("hell", None)).mask.copy()


# --- Bereich der Sichtweite ---


@pytest.mark.parametrize("cell", [50.0, 70.0])
@pytest.mark.parametrize("size", [0.5, 1, 2, 3])
@pytest.mark.parametrize("reach", [0, 1, 6])
def test_area_is_square_around_footprint(cell, size, reach):
    """Quadrat nach D&D-Rasterregel, um die Mitte, Diagonale gleich lang wie gerade.
    Zelle 70 mit Ursprung 0: Kanten treffen Maskenmitten genau (M-e)."""
    diameter = size * cell
    x = y = 3.5 * cell if size != 2 else 4 * cell  # Mitte der Figur auf dem Raster
    f = fig("f", x, y, diameter, dark=reach)
    full = full_mask([], f, 1000, 1000)
    got = VisionCache(1000, 1000).compute([], [f], Light("dunkel", cell)).mask
    expected = full & own_area(x, y, diameter, reach, cell, full.shape)
    assert np.array_equal(got, expected)
    # Diagonale: Ecke des Quadrats sichtbar, wenn im Bild (gleiche Weite wie gerade)
    half = diameter / 2 + reach * cell
    # letzter Punkt mit Mitte echt vor der Kante (halboffen)
    corner = (math.ceil((y + half) / S - 0.5) - 1, math.ceil((x + half) / S - 0.5) - 1)
    if corner[0] < got.shape[0] and corner[1] < got.shape[1]:
        assert got[corner]


def test_zero_reach_shows_exactly_the_own_field():
    cell = 50.0
    f = fig("f", 175, 175, cell, dark=0)
    got = VisionCache(W, H).compute([], [f], Light("dunkel", cell)).mask
    rows, cols = np.nonzero(got)
    assert (rows.min() * S, rows.max() * S + S, cols.min() * S, cols.max() * S + S) == (
        148,
        200,
        148,
        200,
    )  # Punkte mit Mitte in [150, 200): erster Punkt 148..152 (Mitte 150)


def test_tiny_figure_field_at_distance_three_quarters():
    """N-c: Winzige Figur (halbes Feld), Sichtweite 1: das Nachbarfeld liegt nur zu drei
    Vierteln im Bereich."""
    cell = 40.0
    f = fig("f", 100, 100, 20, dark=1)
    got = VisionCache(W, H).compute([], [f], Light("dunkel", cell)).mask
    neighbour = got[(80 // S) : (120 // S), (120 // S) : (160 // S)]  # Feld rechts daneben
    assert 0.6 < neighbour.mean() < 0.9


@pytest.mark.parametrize("seed", range(12))
def test_matches_reference_with_random_reaches(seed):
    """Sichtbar genau dann, wenn ohne Sichtweite sichtbar und Punktmitte im Quadrat einer
    Figur (je Figur, dann vereinigt)."""
    rng = np.random.default_rng(seed)
    walls = []
    for i in range(10):
        x, y = rng.uniform(20, W - 20), rng.uniform(20, H - 20)
        a = rng.uniform(0, math.pi)
        walls.append(Wall(f"w{i}", x, y, x + 80 * math.cos(a), y + 80 * math.sin(a)))
    cell = float(rng.choice([40.0, 50.0, 70.0]))
    ambient = str(rng.choice(["dämmrig", "dunkel"]))
    figures = []
    expected = np.zeros((math.ceil(H / S), math.ceil(W / S)), bool)
    for i in range(3):
        size = float(rng.choice([0.5, 1.0, 2.0]))
        dim, dark = (rng.choice([None, 0, 1, 2, 4]) for _ in range(2))
        dim = None if dim is None else int(dim)
        dark = None if dark is None else int(dark)
        f = fig(f"f{i}", rng.uniform(40, W - 40), rng.uniform(40, H - 40), size * cell, dim, dark)
        figures.append(f)
        reach = dim if ambient == "dämmrig" else dark
        full = full_mask(walls, f)
        expected |= (
            full
            if reach is None
            else full & own_area(f.x, f.y, f.diameter, reach, cell, full.shape)
        )
    got = VisionCache(W, H).compute(walls, figures, Light(ambient, cell)).mask
    assert np.array_equal(got, expected)


def test_area_around_centre_not_origin():
    """Mitte auf der Wand: Der Ursprung liegt daneben. Der Bereich gilt um die Mitte."""
    cell = 40.0
    walls = [Wall("w", 201, 0, 201, 400)]  # Mitte 1 px vor der Wand: Ursprung weicht aus
    f = fig("f", 200, 200, cell, dark=1)
    result = VisionCache(W, H).compute(walls, [f], Light("dunkel", cell))
    ox, _ = result.figures["f"].origin
    assert ox != 200
    rows, cols = np.nonzero(result.mask)
    assert np.array_equal(
        result.mask, full_mask(walls, f) & own_area(200, 200, cell, 1, cell, result.mask.shape)
    )


@pytest.mark.parametrize("corner", [(10, 10), (590, 10), (10, 390), (590, 390)])
def test_map_edges_do_not_wrap(corner):
    """M-b: Bereich an allen vier Rändern geklemmt, nichts erscheint am Gegenrand."""
    cell = 40.0
    f = fig("f", *corner, cell, dark=2)
    got = VisionCache(W, H).compute([], [f], Light("dunkel", cell)).mask
    assert np.array_equal(got, full_mask([], f) & own_area(*corner, cell, 2, cell, got.shape))


def test_two_figures_same_place_different_reach():
    """Zwischenspeicher hält die unbeschnittene Maske, je Figur eigener Bereich (M-e)."""
    cell = 40.0
    near, far = fig("a", 300, 200, cell, dark=0), fig("b", 300, 200, cell, dark=3)
    cache = VisionCache(W, H)
    got = cache.compute([], [near, far], Light("dunkel", cell)).mask
    expected = full_mask([], far) & own_area(300, 200, cell, 3, cell, got.shape)
    assert np.array_equal(got, expected)
    only_near = cache.compute([], [near], Light("dunkel", cell)).mask
    assert only_near.sum() < got.sum()


def test_light_change_reuses_polygons():
    """M3: Lichtwechsel rechnet kein Sichtpolygon neu."""
    cell = 40.0
    figures = [fig("a", 100, 100, cell, 2, 1), fig("b", 400, 300, cell, None, 0)]
    cache = VisionCache(W, H)
    bright = cache.compute([], figures, Light("hell", cell)).mask
    computed = cache.computed
    dim = cache.compute([], figures, Light("dämmrig", cell)).mask
    dark = cache.compute([], figures, Light("dunkel", cell)).mask
    assert cache.computed == computed
    assert dark.sum() < dim.sum() <= bright.sum()


def test_without_grid_field_is_figure_diameter():
    """E-111: Ohne Grid zählt ein Feld so viel wie der Durchmesser der Figur."""
    f = fig("f", 300, 200, 60, dark=1)
    got = VisionCache(W, H).compute([], [f], Light("dunkel", None)).mask
    assert np.array_equal(got, own_area(300, 200, 60, 1, 60, got.shape))


def test_light_rejects_unknown_level():
    with pytest.raises(ValueError):
        Light("finster", None)


# --- Szene ---


def scene_with_vision(ambient="hell"):
    scene = Scene(W, H)
    scene.set_grid(Grid(0, 0, 40))
    scene.set_vision_provider(vision_provider(scene))
    token = Token("p", 220, 220, "#d03030", True, gives_vision=True)
    scene.add_token(token)
    scene.set_ambient_light(ambient)
    return scene


@pytest.mark.parametrize("value", [False, True, 6.0, 7, -1, "6"])
def test_setters_reject_invalid(value):
    scene = scene_with_vision()
    with pytest.raises(ValueError):
        scene.set_token_sight("p", value, None)
    with pytest.raises(ValueError):
        scene.set_ambient_light("finster")


def test_vision_recomputes_on_light_sight_and_grid():
    """H-b: Licht, Sichtweite und Feldgröße stehen im Schlüssel der Neuberechnung."""
    scene = scene_with_vision()
    full = scene.vision.mask.sum()
    scene.set_token_sight("p", None, 0)
    assert scene.vision.mask.sum() == full  # hell: unbegrenzt
    scene.set_ambient_light("dunkel")
    dark = scene.vision.mask.sum()
    assert dark < full
    scene.set_token_sight("p", None, 6)
    assert scene.vision.mask.sum() > dark
    two = scene.vision.mask.sum()
    scene.set_grid(Grid(0, 0, 20))  # kleinere Felder, gleiche Figur in Feldern
    assert scene.vision.mask.sum() != two


def test_light_change_writes_no_memory_until_next_event():
    """E-109, E-065: Licht und Sichtweite rechnen nur die aktuelle Sicht, das Gedächtnis
    entsteht beim nächsten Ereignis (Ablegen)."""
    scene = scene_with_vision("dunkel")
    scene.set_token_sight("p", None, 0)
    scene.release_to_players()
    scene.set_auto_vision(True)
    known = scene.fog.mask_copy().sum()
    scene.set_ambient_light("hell")
    assert scene.fog.mask_copy().sum() == known
    scene.set_token_sight("p", None, 6)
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
    scene.set_token_sight("p", 6, None)
    copy = scene.duplicate_token("p")
    assert (copy.sight_dim, copy.sight_dark, copy.gives_vision) == (6, None, False)
    assert scene.figures_unlimited_in("dunkel") == ["p"]
    assert scene.figures_unlimited_in("dämmrig") == []
    assert scene.figures_unlimited_in("hell") == []


def test_monster_outside_area_hidden_inside_shown():
    """Kennwort-Test: Monster knapp außerhalb des Bereichs nicht im Spielerbild, knapp
    innerhalb schon (Positivkontrolle)."""
    scene = scene_with_vision("dunkel")
    scene.set_token_sight("p", None, 0)  # Figur und Bereich 200..240
    scene.reveal_all()
    scene.release_to_players()
    scene.set_auto_vision(True)
    scene.add_token(Token("SECRET", 310, 220, "#202020", True, size_cells=1.0))
    scene.add_token(Token("inside", 250, 220, "#202020", True, size_cells=1.0))  # Feld 230..270
    ids = {t.id for t in project(scene).tokens}
    assert "inside" in ids and "SECRET" not in ids
    assert "SECRET" not in repr(project(scene))


# --- Speichern und Laden ---


def roundtrip(scene, tmp_path):
    map_path = tmp_path / "karte.png"
    map_path.write_bytes(b"x")
    data = scene_to_dict(scene, map_path, tmp_path)
    return json.loads(json.dumps(data)), scene_from_dict(json.loads(json.dumps(data)), tmp_path)


def test_format2_scene_keeps_dark(tmp_path):
    """H1: Szene ohne Wände und Figuren (Format 2) behält dunkel."""
    scene = Scene(W, H)
    scene.set_grid(Grid(0, 0, 40))
    scene.set_ambient_light("dunkel")
    data, loaded = roundtrip(scene, tmp_path)
    assert data["format"] == 2 and data["ambient_light"] == "dunkel"
    assert loaded.scene.ambient_light == "dunkel"


def test_sight_roundtrip_and_defaults(tmp_path):
    scene = scene_with_vision("dämmrig")
    scene.set_token_sight("p", 12, 0)
    scene.add_token(Token("m", 100, 100, "#202020", True))
    data, loaded = roundtrip(scene, tmp_path)
    tokens = {t["id"]: t for t in data["tokens"]}
    assert tokens["p"]["sight"] == {"dim": 12, "dark": 0} and "sight" not in tokens["m"]
    p = loaded.scene.tokens["p"]
    assert (p.sight_dim, p.sight_dark) == (12, 0)
    assert loaded.scene.ambient_light == "dämmrig"
    assert (loaded.scene.tokens["m"].sight_dim, loaded.scene.tokens["m"].sight_dark) == (None, None)


@pytest.mark.parametrize(
    "sight",
    [
        [6, 6],
        {"dim": 6},
        {"dim": 6, "dark": 6, "dakr": 6},
        {"dim": 7, "dark": None},
        {"dim": 6.0, "dark": None},
        {"dim": True, "dark": None},
        {"dim": "6", "dark": None},
    ],
    ids=["liste", "fehlt", "extra", "wert", "float", "bool", "text"],
)
def test_broken_sight_aborts_loading(tmp_path, sight):
    scene = scene_with_vision()
    scene.set_token_sight("p", 6, 6)
    data, _ = roundtrip(scene, tmp_path)
    data["tokens"][0]["sight"] = sight
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


def test_broken_light_aborts_loading(tmp_path):
    scene = scene_with_vision("dunkel")
    data, _ = roundtrip(scene, tmp_path)
    data["ambient_light"] = "dunkl"
    with pytest.raises(ValueError):
        scene_from_dict(data, tmp_path)


# --- Abfrage beim Start und beim Öffnen, Werkzeugleiste, Menü ---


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
    a = new_app()
    a.offer_start_choices()
    assert ambient_light_answer["asked"] == 1 and a.scene.ambient_light == "dunkel"
    assert not a.scene.has_unsaved_changes and a._autosaved_revision == a.scene.revision
    assert a.dm_window.light_button.text() == "Licht: dunkel"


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


def test_light_button_follows_loaded_scene_and_hint(setup, ambient_light_answer):
    new_app, goblin, _, _ = setup
    ambient_light_answer["level"] = "dämmrig"
    a = saved_scene(new_app, goblin)
    a.scene.set_ambient_light("dunkel")
    assert a.save()
    b = new_app()
    b.load("Hinterhalt")
    assert b.dm_window.light_button.text() == "Licht: dunkel"
    t = b.scene.create_token(125, 125, "#d03030")
    b.scene.set_gives_vision(t.id, True)
    b.dm_window.set_ambient_light("dämmrig")
    assert b.scene.ambient_light == "dämmrig"
    assert "unbegrenzt" in b.dm_window.statusBar().currentMessage()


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
    assert labels[0] == "unbegrenzt" and labels[1] == "0 Felder (0 Fuß)"
    assert sub.actions()[0].isChecked()
    next(x for x in sub.actions() if x.text() == "12 Felder (60 Fuß)").trigger()
    token = a.scene.tokens[t.id]
    assert (token.sight_dim, token.sight_dark) == (None, 12)
