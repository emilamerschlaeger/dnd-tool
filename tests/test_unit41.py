"""Tests für Plan 41 (Analyse 2026-11, Paket 1b): Lecks und Türen. Übernommen und erweitert
aus den Nachweisen der Analyse 2 und 2b (B-01, B-18, B-19, B-25)."""

import os
import random
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

import dnd_tool.vision.areas as areas  # noqa: E402
from dnd_tool.app import App, vision_provider  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.player_snapshot import PlayerFog, PlayerSnapshot, project  # noqa: E402
from dnd_tool.core.scene import LIGHT_AREA_CODES, MASK_SCALE, Scene, Token  # noqa: E402
from dnd_tool.core.walls import Wall  # noqa: E402
from dnd_tool.ui_player.renderer import TILE_SIZE, PlayerRenderer  # noqa: E402
from dnd_tool.vision.party import Figure, Light, VisionCache  # noqa: E402
from dnd_tool.vision.raster import mask_shape  # noqa: E402
from dnd_tool.vision.segments import prepare  # noqa: E402

K = Qt.Key
LEFT = Qt.MouseButton.LeftButton
NO = Qt.KeyboardModifier.NoModifier
CTRL = Qt.KeyboardModifier.ControlModifier
S = MASK_SCALE


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def make_map(folder: Path, name: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    image = QImage(400, 300, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = folder / name
    assert image.save(str(path))
    return path


@pytest.fixture
def app(qapp, tmp_path):
    a = App(make_map(tmp_path / "assets", "karte.png"), base_dir=tmp_path)
    a.dm_window.ask_scene_settings = lambda: ("hell", 5)
    a.dm_window.show_warning = lambda title, text: None
    a.ask_ambient_light_for_new_scene()
    a.scene.set_grid(Grid(0, 0, 50))
    a.dm_window.refresh_actions()
    a.dm_window.resize(800, 600)
    a.dm_window.show()
    QApplication.processEvents()
    a.dm_window.view.resetTransform()
    a.dm_window.view.centerOn(200, 150)
    yield a
    a.autosave_timer.stop()
    a.player_window.close()
    a.dm_window.hide()


def key(win, k, modifiers=NO):
    QTest.keyClick(win.view, k, modifiers)
    QApplication.processEvents()


def level_at(snapshot, x: float, y: float) -> int:
    fog = snapshot.fog
    col, row = int(x // fog.mask_scale), int(y // fog.mask_scale)
    return fog.levels[row * fog.mask_width + col]


# --- B-01 (E-151): Wand-Rückgängig ändert keinen Türzustand ---


def door_scene(scene) -> str:
    """Waagerechte Wand bei y = 150 mit Tür bei x 100 bis 150, Spielerfigur oben."""
    scene.add_wall_segments([(0, 150, 400, 150)])
    assert scene.add_door(100, 150, 150, 150)
    door = next(w.id for w in scene.walls.values() if w.is_door)
    figure = scene.create_token(125, 75, "#00ff00")
    scene.set_visibility(figure.id, True)
    scene.set_gives_vision(figure.id, True)
    scene.set_auto_vision(True)
    scene.release_to_players()
    return door


def draw_small_wall(win):
    key(win, K.Key_W)
    vp = win.view.viewport()
    for x in (300, 350):
        QTest.mouseClick(vp, LEFT, NO, win.view.mapFromScene(x, 30))
    QTest.mouseDClick(vp, LEFT, NO, win.view.mapFromScene(350, 30))
    key(win, K.Key_Escape)
    key(win, K.Key_Escape)
    assert win.mode() == "normal"


def test_b01_wall_undo_keeps_closed_door_closed(app):
    """Mit echten Tasten: Tür offen, Wand zeichnen, Tür im Spiel schließen, Strg+Z im
    Wand-Werkzeug. Die Tür bleibt zu, die Spieler sehen den Raum nicht."""
    scene, win = app.scene, app.dm_window
    door = door_scene(scene)
    win.set_door(door, True)
    assert level_at(project(scene), 125, 250) == 2
    draw_small_wall(win)
    win.set_door(door, False)
    key(win, K.Key_W)
    key(win, K.Key_Z, CTRL)
    assert not scene.walls[door].open
    assert level_at(project(scene), 125, 250) < 2


def test_b01_undo_and_redo_never_change_door_state(app):
    """Gegenrichtung: Rückgängig lässt die jetzt offene Tür offen, Wiederholen öffnet eine
    inzwischen geschlossene Tür nicht."""
    scene, win = app.scene, app.dm_window
    door = door_scene(scene)
    draw_small_wall(win)  # Verlauf mit geschlossener Tür
    win.set_door(door, True)
    key(win, K.Key_W)
    key(win, K.Key_Z, CTRL)
    assert scene.walls[door].open
    win.set_door(door, False)  # im Wand-Werkzeug per Menü geschlossen
    key(win, K.Key_Y, CTRL)  # Wiederholen: Verlauf kennt die Tür offen
    assert not scene.walls[door].open


def test_b01_door_returning_by_undo_comes_closed(app):
    scene = app.scene
    door = door_scene(scene)
    scene.toggle_door(door)
    before = dict(scene.walls)
    scene.remove_wall(door)  # Tür weg (Rückgängig-Schritt mit offener Tür im Verlauf)
    assert door not in scene.walls or not scene.walls[door].is_door
    scene.undo_walls()
    assert scene.walls[door].is_door and not scene.walls[door].open
    assert set(scene.walls) == set(before)


# --- B-18: im Zweifel zu ---


def failing_scene() -> tuple[Scene, str, dict]:
    scene = Scene(400, 300)
    scene.set_grid(Grid(0, 0, 50))
    real = vision_provider(scene)
    state = {"fail": False}

    def provider(target):
        if state["fail"]:
            raise MemoryError("simuliert")
        return real(target)

    scene.set_vision_provider(provider)
    scene.add_wall_segments([(0, 150, 400, 150)])
    assert scene.add_door(100, 150, 150, 150)
    door = next(w.id for w in scene.walls.values() if w.is_door)
    scene.add_token(Token("pc", 125, 75, "#00ff00", True, 50, gives_vision=True))
    scene.set_auto_vision(True)
    scene.release_to_players()
    scene.toggle_door(door)
    assert level_at(project(scene), 125, 250) == 2
    return scene, door, state


def test_b18_failed_vision_shows_no_vision_and_recomputes(qapp):
    scene, door, state = failing_scene()
    state["fail"] = True
    with pytest.raises(MemoryError):
        scene.toggle_door(door)  # Tür zu, Rechnung scheitert
    assert scene.vision is None
    assert level_at(project(scene), 125, 250) < 2  # nie der alte, offenere Stand
    state["fail"] = False
    scene.set_player_grid_visible(True)  # nächste Benachrichtigung rechnet neu
    assert scene.vision is not None
    assert level_at(project(scene), 125, 250) < 2  # Tür zu: Raum unten nicht sichtbar
    assert level_at(project(scene), 125, 75) == 2


W, H = 1100, 600  # 3 x 2 Kacheln
MW, MH = -(-W // 4), -(-H // 4)


def snapshot(levels: bytes, version: int) -> PlayerSnapshot:
    mask = bytes(1 if v else 0 for v in levels)
    return PlayerSnapshot(
        map_width=W,
        map_height=H,
        tokens=(),
        fog=PlayerFog(
            version=version,
            all_covered=not any(levels),
            all_revealed=all(v == 2 for v in levels),
            mask_width=MW,
            mask_height=MH,
            mask=mask,
            levels=levels,
        ),
    )


def test_b18_player_image_covers_on_abort_and_recovers(qapp, monkeypatch):
    """Bricht der Abgleich nach der ersten Kachel ab, deckt das Spielerbild zu."""
    pixmap = QPixmap(W, H)
    pixmap.fill(QColor("#808080"))
    renderer = PlayerRenderer(pixmap)
    renderer.apply(snapshot(bytes([2]) * (MW * MH), 1))
    renderer.finish_fades()
    levels = bytearray(MW * MH)
    for row in range(10):
        for col in range(10):
            levels[row * MW + col] = 2
    calls = {"n": 0}
    name = "_mix_tile"
    real = getattr(PlayerRenderer, name)

    def failing(self, *args, **kwargs):
        calls["n"] += 1
        if calls["n"] == 2:
            raise MemoryError("simuliert")
        return real(self, *args, **kwargs)

    monkeypatch.setattr(PlayerRenderer, name, failing)
    renderer.partial_updates = False
    with pytest.raises(MemoryError):
        renderer.apply(snapshot(bytes(levels), 2))
    assert renderer.covered  # nichts vom halben Stand sichtbar
    monkeypatch.setattr(PlayerRenderer, name, real)
    renderer.apply(snapshot(bytes(levels), 3))
    renderer.finish_fades()
    assert not renderer.covered
    tile = renderer._tiles[(1000 // TILE_SIZE, 500 // TILE_SIZE)]
    color = QColor(tile.pixmap().toImage().pixel(1000 % TILE_SIZE, 500 % TILE_SIZE))
    assert color.name() != "#808080"  # zugedeckt, nicht der alte sichtbare Stand


# --- B-19: Lichtbereich läuft nicht durch eine geschlossene Wandkette ---

CASE_68 = dict(
    W=80,
    H=110,
    walls=[
        Wall("w1", 30.0, 26.0, 70.0, 46.0),
        Wall("w2", 70.0, 46.0, 46.0, 94.0),
        Wall("w3", 46.0, 94.0, 6.893532763808916, 74.44676638190445),
        Wall("w4", 6.0, 74.0, 29.553233618095543, 26.893532763808917),
    ],
    inside=(30.0, 50.0),
    outside=(70.0, 90.0),
)


def cell(x, y):
    return int(y // S), int(x // S)


def blocked_brute(prepared):
    """Dieselbe Regel ``cuts`` mit denselben Strecken, aber jede Verbindung gegen jede
    Strecke, ohne Kandidatenauswahl und ohne Abkürzung der Diagonalen (Referenz). Mit allen
    Querstrichen ungefiltert (E-160, Plan 44)."""
    rows, cols = mask_shape(prepared.width, prepared.height)
    a, b, strokes = areas._parts(prepared)
    a = np.concatenate([a, strokes.mid - strokes.half])
    b = np.concatenate([b, strokes.mid + strokes.half])
    result = {}
    for dr, dc in areas.OFFSETS:
        blocked = np.ones((rows, cols), dtype=bool)
        r, c = np.mgrid[0:rows, 0:cols]
        ok = (r + dr < rows) & (c + dc >= 0) & (c + dc < cols)
        r, c = r[ok], c[ok]
        open_ = np.ones(len(r), dtype=bool)
        for i in range(len(a)):
            hit = areas.cuts(
                (c + 0.5) * S,
                (r + 0.5) * S,
                (c + dc + 0.5) * S,
                (r + dr + 0.5) * S,
                np.full(len(r), a[i, 0]),
                np.full(len(r), a[i, 1]),
                np.full(len(r), b[i, 0]),
                np.full(len(r), b[i, 1]),
            )
            open_ &= ~hit
        blocked[r, c] = ~open_
        result[(dr, dc)] = blocked
    return result


def labels_brute(prepared):
    rows, cols = mask_shape(prepared.width, prepared.height)
    blocked = blocked_brute(prepared)
    idx = np.arange(rows * cols).reshape(rows, cols)
    left, right = [], []
    for (dr, dc), m in blocked.items():
        r, c = np.nonzero(~m)
        left.append(idx[r, c])
        right.append(idx[r + dr, c + dc])
    return areas._union(rows * cols, np.concatenate(left), np.concatenate(right)).reshape(
        rows, cols
    )


def same_partition(x, y):
    pairs = set(zip(x.ravel().tolist(), y.ravel().tolist(), strict=True))
    return len(pairs) == len(set(x.ravel().tolist())) == len(set(y.ravel().tolist()))


def test_b19_room_closed_for_light_area():
    labels = areas.label_regions(prepare(CASE_68["walls"], CASE_68["W"], CASE_68["H"]))
    assert labels[cell(*CASE_68["inside"])] != labels[cell(*CASE_68["outside"])]


def test_b19_figure_outside_does_not_see_by_room_light():
    """Wirkung: Grundhelligkeit dunkel, Raum hell gefüllt. Eine Figur draußen ohne
    Dunkelsicht sieht nur ihr eigenes Feld."""
    case = CASE_68
    cache = VisionCache(case["W"], case["H"])
    labels = cache.area_labels(case["walls"])
    region = labels == labels[cell(*case["inside"])]
    mask = np.where(region, LIGHT_AREA_CODES["hell"], 0).astype(np.uint8)
    light = Light(
        ambient="dunkel",
        cell=16.0,
        feet_per_cell=5,
        sources=(),
        areas=mask,
        areas_version=1,
    )
    figure = Figure("f", *case["outside"], 8.0, True, None, 0)
    seen = cache.compute(case["walls"], [figure], light)
    assert int(np.asarray(seen.mask).sum()) <= 4


def knight_room(rng: random.Random):
    """Raum mit Wänden im Springerwinkel oder unter 45 Grad durch Zellmitten, Ecken auf
    Zellmitten, an einer oder zwei Ecken eine Lücke bis 1 px (geschlossen, E-072)."""
    cx, cy = (rng.randrange(8, 14) + 0.5) * S, (rng.randrange(8, 14) + 0.5) * S
    u = rng.choice([(1, 2), (2, 1), (1, 1), (2, -1), (1, -2)])
    k1, k2 = rng.randrange(3, 6), rng.randrange(3, 6)
    p0 = (cx, cy)
    p1 = (cx + u[0] * S * k1, cy + u[1] * S * k1)
    p2 = (p1[0] - u[1] * S * k2, p1[1] + u[0] * S * k2)
    p3 = (cx - u[1] * S * k2, cy + u[0] * S * k2)
    corners = [p0, p1, p2, p3]
    walls = []
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        if rng.random() < 0.5:
            gap = rng.choice([1e-4, 0.5, 0.999])
            length = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            b = (b[0] - (b[0] - a[0]) / length * gap, b[1] - (b[1] - a[1]) / length * gap)
        walls.append(Wall(f"w{i}", *a, *b))
    return walls


def test_b19_random_knight_rooms_match_full_check():
    """Zufallsräume: Beschriftung gleich der vollständigen Prüfung ohne Kandidatenauswahl
    (B-19 betraf nur die Auswahl, B-20 ist eine eigene Regelfrage und hier nicht geprüft)."""
    rng = random.Random(41)
    width, height = 120, 120
    for _ in range(60):
        prepared = prepare(knight_room(rng), width, height)
        assert same_partition(areas.label_regions(prepared), labels_brute(prepared))


def test_b19_town_labeling_still_under_limit():
    """E-138: Beschriftung der Test-Stadt auf der größten Karte bleibt unter 200 ms."""
    import time

    from tests.test_vision import town

    size = 5800
    prepared = prepare(town(1000, size, size, seed=7), size, size)
    best = float("inf")
    for _ in range(3):
        start = time.perf_counter()
        areas.label_regions(prepared)
        best = min(best, (time.perf_counter() - start) * 1000)
    print(f"Beschriftung Test-Stadt: {best:.0f} ms")
    assert best < 200


# --- B-25: Mausdruck aus der alten Szene wird kein Türklick in der neuen ---


def test_b25_press_before_scene_switch_is_no_door_click(app):
    scene, win = app.scene, app.dm_window
    scene.add_wall_segments([(0, 150, 400, 150)])
    assert scene.add_door(100, 150, 150, 150)
    door = next(w.id for w in scene.walls.values() if w.is_door)
    win.ask_scene_name = lambda s: "B"
    assert app.save_as()
    scene.remove_wall(door)  # in der aktuellen Szene A keine Tür mehr an der Stelle
    win.ask_scene_name = lambda s: "A"
    assert app.save_as()
    QApplication.processEvents()
    vp = win.view.viewport()
    point = win.view.mapFromScene(125, 150)
    QTest.mousePress(vp, LEFT, NO, point)
    app.load("B")  # Wechsel bei gehaltener Taste (Dialoge umgangen)
    win.view.resetTransform()
    win.view.centerOn(200, 150)
    QTest.mouseRelease(vp, LEFT, NO, win.view.mapFromScene(125, 150))
    assert win._pending_door is None
    QTest.qWait(QApplication.doubleClickInterval() + 150)
    assert not app.scene.walls[door].open
